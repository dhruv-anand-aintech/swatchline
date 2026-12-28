import json, re, zipfile
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.colorLib.builder import buildCOLR, buildCPAL

out = Path('worker/public')
out.mkdir(exist_ok=True)
data = json.loads(Path('package/dist/pantone-table.json').read_text())
codes = {}
for key, color in data.items():
    if re.fullmatch('pantone_[0-9]+_[cu]', key):
        _, number, stock = key.split('_')
        codes[number + stock.upper()] = color
(out/'colors.json').write_text(json.dumps(codes))

font = instantiateVariableFont(TTFont('package/Inter.ttf'), {'wght': 400, 'opsz': 14})
del font['GSUB']
cmap = font.getBestCmap()
metrics = font['hmtx'].metrics
glyf = font['glyf']
unit = font['head'].unitsPerEm
font['post'].isFixedPitch = 0
def names(s):
    return ' '.join(cmap[ord(c)] for c in s)

def glyph(name, pen, width):
    glyf[name] = pen.glyph()
    metrics[name] = (width, getattr(glyf[name], 'xMin', 0))

def background(prefix, width):
    name = prefix + str(width)
    if name not in metrics:
        bottom, top = (-.14,-.075) if prefix == 'bar' else (-.15,.82)
        inset = round(.015 * unit)
        pen = TTGlyphPen(None)
        pen.moveTo((inset, round(bottom*unit)))
        pen.lineTo((width-inset, round(bottom*unit)))
        pen.lineTo((width-inset, round(top*unit)))
        pen.lineTo((inset, round(top*unit)))
        pen.closePath()
        glyph(name,pen,width)
    return name

rules = ['@word = ['+names('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_')+'];']
palette = [(0,0,0,1),(1,1,1,1)]
layers = {mode:{} for mode in ('Underline','Ink','Highlight')}
for digit in '123456789':
    for length in (4,5):
        group = [s for s in codes if s.startswith(digit) and len(s)==length]
        if not group:
            continue
        lookup = 'Code'+digit+str(length)
        rules.append('lookup '+lookup+' useExtension {')
        for code in group:
            rgb = tuple(v/255 for v in bytes.fromhex(codes[code][1:]))
            light = sum(w*((v+.055)/1.055)**2.4 for w,v in zip((.2126,.7152,.0722),rgb))
            index = len(palette)
            palette.append((*rgb,1))
            for label in (code,code[:-1]+' '+code[-1]):
                name = 'sw'+label.replace(' ','_')
                pen = TTGlyphPen(glyf)
                width = 0
                for ch in label:
                    pen.addComponent(cmap[ord(ch)],(1,0,0,1,width,0))
                    width += metrics[cmap[ord(ch)]][0]
                glyph(name,pen,width)
                rules.append(f'sub {names(label)} by {name};')
                layers['Ink'][name] = [(name,index)]
                layers['Underline'][name] = [(name,65535),(background('bar',width),index)]
                layers['Highlight'][name] = [(background('paper',width),index),(name,int(light<.179))]
        rules.append('} '+lookup+';')
# The textile and paper suffixes share the same approximate RGB reference.
textiles = json.loads(Path('package/tcx/colors.json').read_text())
for suffix in ('TCX','TPG','TPX'):
    for first in '1':
        lookup = 'Fabric'+suffix+first
        rules.append('lookup '+lookup+' useExtension {')
        for number,color in textiles.items():
            if not number.startswith(first):
                continue
            rgb = tuple(v/255 for v in bytes.fromhex(color[1:]))
            light = sum(w*((v+.055)/1.055)**2.4 for w,v in zip((.2126,.7152,.0722),rgb))
            index = len(palette)
            palette.append((*rgb,1))
            for digits in ((number,number.replace('-','')) if suffix=='TCX' else (number,)):
                for gap in ('',' '):
                    label=digits+gap+suffix
                    name='sw'+label.replace(' ','_').replace('-','hyphen')
                    pen=TTGlyphPen(glyf)
                    width=0
                    for ch in label:
                        pen.addComponent(cmap[ord(ch)],(1,0,0,1,width,0))
                        width+=metrics[cmap[ord(ch)]][0]
                    glyph(name,pen,width)
                    rules.append(f'sub {names(label)} by {name};')
                    layers['Ink'][name]=[(name,index)]
                    layers['Underline'][name]=[(name,65535),(background('bar',width),index)]
                    layers['Highlight'][name]=[(background('paper',width),index),(name,int(light<.179))]
        rules.append('} '+lookup+';')
rules.append('feature calt {')
digits=' [zero one two three four five six seven eight nine]'
for suffix in ('TCX','TPG','TPX'):
    for first in '1':
        for dash in (('',' hyphen') if suffix=='TCX' else (' hyphen',)):
            for gap in ('',' space'):
                tail=digits+dash+digits*4+gap+' '+names(suffix)
                start=names(first)+"'"
                rules.extend([f'ignore sub @word {start}{tail}, {start}{tail} @word;',
                              f'sub {start} lookup Fabric{suffix}{first}{tail};'])
for digit in '123456789':
    for length in (4,5):
        lookup = 'Code'+digit+str(length)
        if 'lookup '+lookup+' useExtension {' not in rules:
            continue
        for gap in ('',' space'):
            tail = ' [zero one two three four five six seven eight nine]'*(length-2)+gap+' [C U]'
            start = names(digit)+"'"
            rules.extend([f'ignore sub @word {start}{tail}, {start}{tail} @word;',
                          f'sub {start} lookup {lookup}{tail};'])
rules.append('} calt;')
font.setGlyphOrder(glyf.glyphOrder)
print(len(glyf.glyphOrder),'glyphs',flush=True)
addOpenTypeFeaturesFromString(font,'\n'.join(rules))
font['CPAL'] = buildCPAL([palette])
for mode, mapping in layers.items():
    family = 'Swatchline '+mode
    post = family.replace(' ','')+'-Regular'
    font['head'].fontRevision = 3.0
    table = font['name']
    table.names = [r for r in table.names if r.nameID not in (1,2,3,4,5,6,16,17,18,21,22)]
    for key, value in {1:family,2:'Regular',3:post+' 3.0',4:family,5:"Version 3.000",6:post}.items():
        table.setName(value,key,3,1,1033)
        table.setName(value,key,1,0,0)
    font['COLR'] = buildCOLR(mapping,version=0,glyphMap=font.getReverseGlyphMap())
    for ext, flavor in [('ttf',None),('woff2','woff2')]:
        font.flavor = flavor
        font.save(out/(mode+'.'+ext))
with zipfile.ZipFile(out/'Swatchline.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for mode in layers:
        archive.write(out/(mode+'.ttf'),mode+'.ttf')
    archive.write('package/Inter-OFL.txt','OFL.txt')
    archive.write('package/tcx/LICENSE','TCX-license.txt')
    archive.write('package/LICENSE','Palette-license.txt')
print(len(codes))
