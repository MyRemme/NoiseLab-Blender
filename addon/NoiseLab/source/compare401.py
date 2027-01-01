"""Make matched contact sheets from unretouched renders. Requires Python, NumPy and Pillow."""
from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
root=Path(__file__).resolve().parents[1];base=root.parent
old=base.parent/'R40/NoiseLab'
out=root/'QA/NPR_401';out.mkdir(exist_ok=True)
sw=base/'work/swatches'
font=lambda sz,b=False:ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def pic(p):
    with Image.open(p) as im:
        assert im.size==(512,512)
        return im.convert('RGB')
def moon(im):
    # Enclosed, small, 8-connected dark components below green-channel threshold.
    from collections import deque
    a=np.asarray(im)
    mask=a[:,:,1]<160
    # Flood background in vectorized runs, then count the isolated interiors.
    prev=np.zeros_like(mask)
    prev[0,:]=True
    while True:
        up=np.pad(prev,1,constant_values=False)
        v=mask & np.logical_or.reduce([up[j:j+512,k:k+512] for j in range(3) for k in range(3)])
        if np.array_equal(v,prev):break
        prev=v
    mask &= ~prev
    island=[]
    for y,x in zip(*np.nonzero(mask)):
        if not mask[y,x]:continue
        st=deque([(y,x)])
        mask[y,x]=False
        px=[]
        while st:
            j,k=st.popleft();px.append((int(k),int(j)))
            for q in range(j-1,j+2):
                for p in range(k-1,k+2):
                    if mask[q,p]:st.append((q,p));mask[q,p]=False
        if len(px)>=3:
            island.append(dict(count=len(px),bbox=[*np.min(px,0).tolist(),*np.max(px,0).tolist()]))
    return dict(islands=island,at_218_252=a[252,218].tolist(),at_339_122=a[122,339].tolist())
def rub(im):
    a=np.asarray(im).astype('f')[:,:,1]
    def metrics(u):
        dx=np.diff(u,axis=1);dy=np.diff(u,axis=0)
        return dict(peak_line=round(float(max(np.abs(dx).mean(0).max(),np.abs(dy).mean(1).max())),3),
                    mean_neighbor_delta=round(float((np.abs(dx).mean()+np.abs(dy).mean())/2),3),
                    mean_green=round(float(u.mean()),3))
    return dict(loose=metrics(a[72:155,130:382]),pressed=metrics(a[285:371,177:308]))
params=[(1,0,62),(.65,-2.25,62),(1,4.25,62),(1.55,0,62),(1.55,4.25,62),(1,0,36),(1,0,87)]
report={}
def panel(title,sub,w,h):
    global draw
    board=Image.new('RGB',(w,h),'#0d1420')
    draw=ImageDraw.Draw(board)
    draw.text((30,18),title,fill='#f1f4fc',font=font(35,True))
    draw.text((32,73),sub,fill='#afbece',font=font(21))
    return board
def label(t,x,y,current=False):
    draw.text((x,y),t,font=font(24,True),fill='#94ecd7' if current else '#c4cada')
for i,name in [(211,'午夜剪影  ·  月盘掠影'),(247,'粉彩粉尘  ·  揉擦显色')]:
    title=f'{i}    {name}'
    shelf=panel(title,'同编号预览图     /     Cycles     ·     512 × 512 原像素     ·     左旧右新',1104,711)
    stats={}
    for x,(ver,lib) in enumerate([('4.0',old),('4.0.1',root)]):
        path=lib/'Previews'/f'{i}.png'
        tile=pic(path)
        l=30+532*x
        label(ver+'     /     '+('原版' if x==0 else '返修版'),l,125,x)
        shelf.paste(tile,(l,168))
        stats[ver]=dict(sha256=sha(path),measures=(moon if i==211 else rub)(tile))
    shelf.save(out/f'{i}_compare.png')
    print(i,stats)
    report[str(i)]=dict(previews=stats,tests=[])
    board=panel(title,'从左至右依次为独立材质、完整特效的两版实渲。每格 512 × 512 像素，使用同一相机与照明。',2156,4205)
    for idx,(sc,sd,fr) in enumerate(params):
        y=125+idx*581
        draw.text((30,y),f'F{fr:03}    尺度 {sc:g}     种子 {sd:g}',fill='#b0c4e1',font=font(21))
        case=dict(scale=sc,seed=sd,frame=fr,images={})
        for j,(kind,ver) in enumerate([('mat','40'),('mat','401'),('fx','40'),('fx','401')]):
            p=sw/f'{i}_{ver}_{kind}_{idx}.png'
            x=30+528*j
            label(('材质' if kind=='mat' else '完整 FX')+'    '+('4.0' if ver=='40' else '4.0.1'),x+320,y-3,j%2)
            tile=pic(p)
            board.paste(tile,(x,y+45))
            data=dict(sha256=sha(p))
            if i==211:data.update(moon(tile))
            elif idx in [0,2]:data.update(rub(tile))
            case['images'][kind+'_'+ver]=data
        report[str(i)]['tests'].append(case)
    board.save(out/f'{i}_sweep.png',compress_level=5)
(out/'pixels.json').write_text(json.dumps(report,indent=1),encoding='utf8')