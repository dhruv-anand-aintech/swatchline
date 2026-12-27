import json, re, zipfile
from pathlib import Path
from fontTools.ttLib import TTFont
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

font = TTFont('base.ttf')
del font['GSUB']
cmap = font.getBestCmap()
metrics = font['hmtx'].metrics
glyf = font['glyf']
cell = metrics['zero'][0]
def names(s):
    return ' '.join(cmap[ord(c)] for c in s)

def glyph(name, pen, width):
    glyf[name] = pen.glyph()
    metrics[name] = (width, getattr(glyf[name], 'xMin', 0))

for n in range(4,7):
    for prefix, bottom, top in [('bar',-158,-82),('paper',-165,835)]:
        pen = TTGlyphPen(None)
        right = n*cell-12
        pen.moveTo((12,bottom))
        pen.lineTo((right,bottom))
        pen.lineTo((right,top))
        pen.lineTo((12,top))
        pen.closePath()
        glyph(prefix+str(n),pen,n*cell)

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
                for i, ch in enumerate(label):
                    pen.addComponent(cmap[ord(ch)],(1,0,0,1,i*cell,0))
                glyph(name,pen,len(label)*cell)
                rules.append(f'sub {names(label)} by {name};')
                layers['Ink'][name] = [(name,index)]
                layers['Underline'][name] = [(name,65535),('bar'+str(len(label)),index)]
                layers['Highlight'][name] = [('paper'+str(len(label)),index),(name,int(light<.179))]
        rules.append('} '+lookup+';')
rules.append('feature calt {')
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
addOpenTypeFeaturesFromString(font,'\n'.join(rules))
font['CPAL'] = buildCPAL([palette])
for mode, mapping in layers.items():
    family = 'Swatchline '+mode
    post = family.replace(' ','')+'-Regular'
    table = font['name']
    table.names = [r for r in table.names if r.nameID not in (1,2,3,4,6,16,17,18,21,22)]
    for key, value in {1:family,2:'Regular',3:post+' 1.0',4:family,6:post}.items():
        table.setName(value,key,3,1,1033)
        table.setName(value,key,1,0,0)
    font['COLR'] = buildCOLR(mapping,version=0,glyphMap=font.getReverseGlyphMap())
    for ext, flavor in [('ttf',None),('woff2','woff2')]:
        font.flavor = flavor
        font.save(out/(mode+'.'+ext))
with zipfile.ZipFile(out/'Swatchline.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for mode in layers:
        archive.write(out/(mode+'.ttf'),mode+'.ttf')
    archive.write('OFL.txt')
    archive.write('package/LICENSE','Palette-license.txt')
print(len(codes))
