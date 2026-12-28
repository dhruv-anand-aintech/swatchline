import json
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont

root = Path('worker/public')
colors = json.loads((root/'colors.json').read_text())
for mode in ('Underline','Ink','Highlight'):
    path = root/(mode+'.ttf')
    font = hb.Font(hb.Face(path.read_bytes()))
    tables = TTFont(path)
    for code, expected in colors.items():
        for label in (code,code[:-1]+' '+code[-1]):
            buf = hb.Buffer()
            buf.add_str(label)
            buf.guess_segment_properties()
            hb.shape(font,buf)
            name = 'sw'+label.replace(' ','_')
            assert len(buf.glyph_infos)==1 and font.glyph_to_string(buf.glyph_infos[0].codepoint)==name, label
            expected_width = sum(tables["hmtx"][tables.getBestCmap()[ord(c)]][0] for c in label)
            assert buf.glyph_positions[0].x_advance == expected_width
            layer = tables['COLR'].ColorLayers[name][int(mode=='Underline')]
            color = tables['CPAL'].palettes[0][layer.colorID]
            assert bytes([color.red,color.green,color.blue]).hex()==expected[1:]
    textiles=json.loads(Path('package/tcx/colors.json').read_text())
    checked=0
    for number,expected in textiles.items():
        for suffix in ('TCX','TPG','TPX'):
            for digits in ((number,number.replace('-','')) if suffix=='TCX' else (number,)):
                for gap in ('',' '):
                    label=digits+gap+suffix
                    buf=hb.Buffer()
                    buf.add_str(label)
                    buf.guess_segment_properties()
                    hb.shape(font,buf)
                    name='sw'+label.replace(' ','_').replace('-','hyphen')
                    assert len(buf.glyph_infos)==1 and font.glyph_to_string(buf.glyph_infos[0].codepoint)==name,label
                    layer=tables['COLR'].ColorLayers[name][int(mode=='Underline')]
                    color=tables['CPAL'].palettes[0][layer.colorID]
                    assert bytes([color.red,color.green,color.blue]).hex()==expected[1:]
                    checked+=1
    print(mode,checked,'textile variants passed')
    for label in ('14-4812 TCXX','114-4812 TCX','14-4812','14-4812 TC','X186C','186 CAT','9999 C','186','186 c','186C2'):
        buf = hb.Buffer()
        buf.add_str(label)
        buf.guess_segment_properties()
        hb.shape(font,buf)
        assert len(buf.glyph_infos)==len(label), label
    print(mode,len(colors)*2,'passed')
