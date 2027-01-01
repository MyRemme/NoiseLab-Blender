"""Create unretouched real-render comparison boards (Windows font paths)."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np,json,hashlib
lib=Path(__file__).resolve().parents[1];base=lib.parent
old=base.parent/'R401'/'NoiseLab'
dst=lib/'QA/EF_402';work=base/'work/swatches'
db=json.loads((lib/'source/catalog.json').read_text(encoding='utf8'))['rows']
font=lambda sz,b=True:ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def paste(board,im,x,y,size=512):
    if im.size!=(size,size):im=im.resize((size,size),Image.Resampling.LANCZOS)
    board.paste(im,(x,y))
def draw(width,h,t0,t1):
    board=Image.new('RGB',(width,h),'#0e141e');d=ImageDraw.Draw(board)
    d.text((28,22),t0,fill='#edf1f9',font=font(32))
    d.text((30,75),t1,fill='#aebed3',font=font(22,False))
    return board,d
metrics={}
for k,ids in [('E',[143,147,151,167,170]),('F',[188,203])]:
    board,d=draw(1116,126+598*len(ids),'NoiseLab    /    '+k+'     ·     原尺寸实渲','左侧 4.0.1     /     右侧 4.0.2            Cycles     ·     512 × 512 像素     ·     第 62 帧')
    for row,i in enumerate(ids):
        stats=metrics[str(i)]={}
        y=124+598*row
        title=str(i)+'    '+db[i-1][3]+'   ·   '+db[i-1][4]
        d.text((32,y),title,font=font(25),fill='#94ecd7')
        for col,root in enumerate([old,lib]):
            p=root/'Previews'/f'{i}.png'
            im=Image.open(p).convert('RGB')
            paste(board,im,32+536*col,y+48)
            stats[['before','after'][col]]=sha(p)
        if not (work/f'{i}_402_fx_2.png').exists():continue
        sweep,dd=draw(1116,1910,title,'左侧单独材质    /    右侧完整 FX         同机位、同照明与控制参数')
        for t,(sc,seed,fr) in enumerate([(1,0,62),(.73,-2.25,36),(1.55,4.25,87)]):
            y=125+593*t
            dd.text((32,y),f'F{fr:03}       尺度  {sc:g}       种子  {seed:g}',font=font(24),fill='#94ecd7')
            item=stats[str(t)]=dict(scale=sc,seed=seed,frame=fr)
            for col,tag in enumerate(['mat','fx']):
                p=work/f'{i}_402_{tag}_{t}.png'
                im=Image.open(p).convert('RGB')
                paste(sweep,im,32+536*col,y+50)
                pixels=np.asarray(im).astype('f')
                assert pixels.std()>3
                item[tag]=dict(sha256=sha(p),std=round(float(pixels.std()),4))
            assert item['fx']['sha256']!=item['mat']['sha256']
        sweep.save(dst/f'{i}_sweep.jpg',quality=96,subsampling=0)
        sweep.resize((335,573),Image.Resampling.LANCZOS).save(base/f'work/{i}-test.jpg',quality=94)
    board.save(dst/f'{k}_compare.jpg',quality=97,subsampling=0)
assert all('2' in v for v in metrics.values())
(dst/'renders.json').write_text(json.dumps(metrics,indent=1),encoding='utf8')
print('PASS',len(metrics),'pairs',len(metrics)*6,'renders')
