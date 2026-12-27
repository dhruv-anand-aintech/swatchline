import random
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont

root=Path('worker/public')
rng=random.Random(42)
short=[f'#{i:03x}' for i in range(4096)]
long=[f'#{rng.randrange(1<<24):06x}' for _ in range(1024)]
for mode in ('Underline','Ink','Highlight'):
    path=root/f'Hex{mode}.ttf'
    tables=TTFont(path)
    face=hb.Font(hb.Face(path.read_bytes()))
    def shape(text):
        buf=hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(face,buf)
        return [face.glyph_to_string(g.codepoint) for g in buf.glyph_infos]
    for token in short+long:
        label=''.join(c.upper() if rng.randrange(2) else c for c in token)
        names=shape(label)
        assert len(names)==len(label)
        index=names[0].split('_')[0]
        assert names==[index+'_'+tables.getBestCmap()[ord(c)] for c in label],label
        layer=tables['COLR'].ColorLayers[names[0]][int(mode=='Underline')]
        color=tables['CPAL'].palettes[0][layer.colorID]
        rgb=(color.red,color.green,color.blue)
        if len(token)==4:
            assert rgb==tuple(int(c,16)*17 for c in token[1:]),label
        else:
            assert rgb==tuple(round(round(int(c,16)*10/15)*25.5) for c in token[1::2]),label
    for bad in ('#12','#ffff','#12345','#1234567','#12345678','#f30z','#abz','#abc_','#123456x','fff'):
        assert all(not (n.startswith('x') and n[1:2].isdigit()) for n in shape(bad)),bad
    print(mode,len(short),'exact short,',len(long),'long, malformed tokens passed')
