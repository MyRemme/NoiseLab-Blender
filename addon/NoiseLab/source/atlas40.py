"""Extract native 512-pixel crops and contact sheets from the real Cycles passes."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import json,sys
import numpy as np
root=Path(__file__).resolve().parents[1];work=root.parent/'work'
db=json.loads((root/'source'/'catalog.json').read_text(encoding='utf8'))['rows']
bold=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',34)
caption=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
small=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',23)
output=root/'Previews'
targets='--targeted' in sys.argv
for family in [a for a in sys.argv[1:] if a!='--targeted'] or 'EFGH':
    rows=[r for r in db if r[1].startswith(family)]
    meta=[]
    board=Image.new('RGB',(2280,1460),'#0c121c')
    draw=ImageDraw.Draw(board)
    draw.text((38,29),'NoiseLab  /  4.0.2     '+rows[0][1],font=bold,fill='#edf7f3')
    draw.text((2240,57),f'{rows[0][0]} — {rows[-1][0]}    /    32',font=small,anchor='rm',fill='#a0efd2')
    for j in range(4):
        with Image.open(work/('v'+family)/('still%d.png'%j)) as im:
            assert im.size==(2048,1024)
            for m in range(8):
                x=m%4*512;y=m//4*512
                tile=im.crop((x,y,x+512,y+512)).convert('RGB')
                r=rows[j*8+m]
                v=np.array(tile).astype('f')
                meta.append([round(float(v.mean()),2),round(float(v.std((0,1)).max()),2),r[0]])
                if not targets or r[0] in ('143','147','151','167','170','188','203','211','247'):
                    tile.save(output/(r[0]+'.png'),compress_level=4)
                else:
                    tile=Image.open(output/(r[0]+'.png')).convert('RGB')
                l,t=35+278*m,103+j*337
                board.paste(tile.resize((262,262),Image.Resampling.LANCZOS),(l,t))
                draw.text((l,t+276),r[0],font=small,fill='#8fe8cb')
                text=r[3]+' · '+r[4]
                sz=21
                while True:
                    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',sz)
                    if draw.textlength(text,font=font)<212 or sz==14:break
                    sz-=1
                draw.text((l+48,t+287),text,anchor='lm',fill='#e1ebf7',font=font)
    board.save(output/('Atlas_'+family+'.png'),compress_level=3)
    board.resize((1140,730),Image.Resampling.LANCZOS).save(work/(family+'.jpg'),quality=93)
    print(family,'dimmest',sorted(meta)[:2],'least varying',sorted(meta,key=lambda e:e[1])[:3])