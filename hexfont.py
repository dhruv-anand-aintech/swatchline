"""Generate the three Swatchline Hex fonts with contextual OpenType lookups."""
import itertools
import zipfile
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib import builder as otl
from fontTools.ttLib.tables import otTables as ot

out=Path('worker/public')
font=instantiateVariableFont(TTFont('base.ttf'),{'wght':400})
del font['GSUB']
cmap=font.getBestCmap()
glyf=font['glyf']
metrics=font['hmtx'].metrics
units=font['head'].unitsPerEm
digits='0123456789abcdef'
alphabet=digits+'ABCDEF'
def glyph(ch):
    return cmap[ord(ch)]

cell=round(units*.67)
def duplicate(name,base):
    pen=TTGlyphPen(glyf)
    advance,lsb=metrics[base]
    shift=(cell-advance)//2
    pen.addComponent(base,(1,0,0,1,shift,0))
    glyf[name]=pen.glyph()
    metrics[name]=(cell,lsb+shift)

def rectangle(width,kind):
    name=f'{kind}{width}'
    if name not in metrics:
        lo,hi=(-.14,-.075) if kind=='bar' else (-.15,.82)
        pen=TTGlyphPen(None)
        pen.moveTo((0,round(lo*units)))
        pen.lineTo((width,round(lo*units)))
        pen.lineTo((width,round(hi*units)))
        pen.lineTo((0,round(hi*units)))
        pen.closePath()
        glyf[name]=pen.glyph()
        metrics[name]=(width,0)
    return name

def group(chars):
    return '['+' '.join(map(glyph,chars))+']'

# Reject incomplete or longer tokens before choosing any palette entries.
for name in ('shortHash','longHash'):
    duplicate(name,glyph('#'))
font.setGlyphOrder(glyf.glyphOrder)
addOpenTypeFeaturesFromString(font,f"""
@hex = {group(alphabet)};
@word = {group('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_')};
feature calt {{
    ignore sub numbersign' @hex @hex @hex @hex @hex @hex @word;
    sub numbersign' @hex @hex @hex @hex @hex @hex by longHash;
    ignore sub numbersign' @hex @hex @hex @word;
    sub numbersign' @hex @hex @hex by shortHash;
}} calt;
""")
gsub=font['GSUB'].table
lookups=gsub.LookupList.Lookup
feature=gsub.FeatureList.FeatureRecord[0].Feature
pal=[(0,0,0,1),(1,1,1,1)]
paint={}
color_maps=[]
selectors=[]
def variant(ch,index):
    base=glyph(ch)
    name=f'x{index}_{base}'
    if name not in paint:
        duplicate(name,base)
        paint[name]=(base,index)
    return name

# Short codes retain their three nibbles. Full codes use a smaller palette
# so the original uppercase/lowercase letters can each retain their shape.
for length,levels in ((3,16),(6,11)):
    bins=[[] for _ in range(levels)]
    for n,ch in enumerate(digits):
        bins[round(n*(levels-1)/15)].extend(set((glyph(ch),glyph(ch.upper()))))
    for rgb in itertools.product(range(levels),repeat=3):
        index=len(pal)
        pal.append(tuple(v/(levels-1) for v in rgb)+(1,))
        prefix=variant('#',index)
        letters=alphabet if length==6 else ''.join(digits[v] for v in rgb)
        mapping={glyph(ch):variant(ch,index) for ch in letters+letters.upper()}
        color_maps.append(mapping)
        selectors.append((length,tuple(bins[v] for v in rgb),prefix))
# Two passes keep lookup offsets below the OpenType 16-bit limit.
# First select red and green. Then resolve blue across the entire token.
groups={}
for (length,channels,prefix),mapping in zip(selectors,color_maps):
    key=(length,tuple(channels[0]),tuple(channels[1]))
    groups.setdefault(key,[]).append((channels[2],prefix,mapping))
intermediates={}
for n,(key,rows) in enumerate(groups.items()):
    bases={glyph('#')}
    for _,_,mapping in rows:
        bases.update(mapping)
    intermediate={}
    for base in sorted(bases):
        name=f't{n}_{base}'
        duplicate(name,base)
        intermediate[base]=name
    intermediates[key]=intermediate
font.setGlyphOrder(glyf.glyphOrder)
glyph_map=font.getReverseGlyphMap()
def single(mapping):
    idx=len(lookups)
    lookups.append(otl.buildLookup([otl.buildSingleSubstSubtable(mapping)],table='GSUB'))
    return idx

def contextual(rules):
    subtables=[]
    for inputs,actions in rules:
        st=ot.ChainContextSubst()
        st.Format=3
        st.BacktrackGlyphCount=st.LookAheadGlyphCount=0
        st.BacktrackCoverage=st.LookAheadCoverage=[]
        st.InputCoverage=[otl.buildCoverage(chars,glyph_map) for chars in inputs]
        st.InputGlyphCount=len(inputs)
        st.SubstLookupRecord=[]
        for position,lookup in actions:
            rec=ot.SubstLookupRecord()
            rec.SequenceIndex=position
            rec.LookupListIndex=lookup
            st.SubstLookupRecord.append(rec)
        st.SubstCount=len(actions)
        subtables.append(st)
    feature.LookupListIndex.append(len(lookups))
    lookups.append(otl.buildLookup(subtables,table='GSUB',extension=True))

# Apply one color to every character without changing its advance or case.
any_hex=list(map(glyph,alphabet))
rules=[]
blue_maps={}
blue_inputs={}
for key,rows in groups.items():
    length,r,g=key
    marker='shortHash' if length==3 else 'longHash'
    middle=intermediates[key]
    first={marker:middle[glyph('#')]}
    first.update({base:name for base,name in middle.items() if base!=glyph('#')})
    inputs=[[marker],r,g,any_hex] if length==3 else [[marker],r,any_hex,g,any_hex,any_hex,any_hex]
    lookup=single(first)
    rules.append((inputs,[(i,lookup) for i in range(length+1)]))
    for blue,prefix,mapping in rows:
        tag=(length,tuple(blue))
        resolved=blue_maps.setdefault(tag,{})
        resolved[middle[glyph('#')]]=prefix
        resolved.update({middle[base]:name for base,name in mapping.items()})
        blue_inputs.setdefault(tag,[]).extend(middle[base] for base in blue)
contextual(rules)
rules=[]
for tag,mapping in blue_maps.items():
    length=tag[0]
    lookup=single(mapping)
    values=list(mapping)
    inputs=[values]*(length+1)
    inputs[3 if length==3 else 5]=blue_inputs[tag]
    rules.append((inputs,[(i,lookup) for i in range(length+1)]))
contextual(rules)
gsub.LookupList.LookupCount=len(lookups)
feature.LookupCount=len(feature.LookupListIndex)
font['CPAL']=buildCPAL([pal])
for length in (3,6):
    for kind in ('bar','paper'):
        rectangle((length+1)*cell,kind)
for ch in '#'+alphabet:
    duplicate('mono'+glyph(ch),glyph(ch))
font.setGlyphOrder(glyf.glyphOrder)
print(len(glyf.glyphOrder),'glyphs',flush=True)
for mode in ('Underline','Ink','Highlight'):
    layers={}
    for name,(base,index) in paint.items():
        if mode=='Underline' and base!=glyph('#'):
            continue
        width=cell*(4 if index<4098 else 7)
        ink='mono'+base
        if mode=='Underline':
            layers[name]=[(ink,65535),(f'bar{width}',index)]
        elif mode=='Ink':
            layers[name]=[(ink,index)]
        else:
            rgb=pal[index][:3]
            luminance=sum(w*((v+.055)/1.055)**2.4 for w,v in zip((.2126,.7152,.0722),rgb))
            layers[name]=[(ink,int(luminance<.179))]
            if base==glyph('#'):
                layers[name].insert(0,(f'paper{width}',index))
    family='Swatchline Hex '+mode
    post=family.replace(' ','')+'-Regular'
    table=font['name']
    table.names=[r for r in table.names if r.nameID not in (1,2,3,4,5,6,16,17,18,21,22)]
    for key,value in {1:family,2:'Regular',3:post+' 1.0',4:family,5:'Version 1.000',6:post}.items():
        table.setName(value,key,3,1,1033)
        table.setName(value,key,1,0,0)
    font['COLR']=buildCOLR(layers,version=0,glyphMap=font.getReverseGlyphMap())
    font.flavor=None
    font.save(out/f'Hex{mode}.ttf')
    print(mode,flush=True)
with zipfile.ZipFile(out/'Swatchline-Hex.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for mode in ('Underline','Ink','Highlight'):
        archive.write(out/f'Hex{mode}.ttf',f'Swatchline Hex {mode}.ttf')
    archive.write('OFL.txt')
