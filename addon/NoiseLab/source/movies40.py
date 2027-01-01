"""Caption and validate the four NoiseLab 4.0 reels from render40.py frames.

Run from any directory with Python, Pillow, NumPy and FFmpeg:
    python source/movies40.py --ffmpeg /path/to/ffmpeg E F G H
Input:  ../work/vE/0001.png ... 0144.png relative to the library.
Output: Movies/Reel_E.mp4. Per-page inspection images and numerical QA go to
        ../work/movie40. No Blender installation or network service is used.
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import os
import re
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent/'work'
QA = WORK/'movie40'
WIDTH, HEIGHT, STEP, PAGES, RATE = 1280, 720, 36, 4, 12
LENGTH = STEP*PAGES
CENTERS = [(160+320*(i % 4), 172+335*(i//4)) for i in range(8)]
LIME = '#D0FF57'
INK = '#101E28'
TEXT = '#F0F6F8'
SUBTLE = '#AEC4CD'
TINT = {'E':'#ACF2B8','F':'#76E3F1','G':'#FFD785','H':'#F5B1CE'}


def load_rows(key):
    rows = json.loads((ROOT/'source'/'catalog.json').read_text(encoding='utf-8'))['rows']
    selected = sorted([r for r in rows if r[1][0]==key],key=lambda row:int(row[0]))
    start = 141+'EFGH'.index(key)*32
    assert [int(r[0]) for r in selected]==list(range(start,start+32)), key
    for j in range(PAGES):
        assert len({r[2] for r in selected[8*j:8*j+8]})==1, (key,j)
    return selected


def labels(rows, page, opts):
    """2x supersampled text. Layout leaves both 271-pixel image rows untouched."""
    scale = 2
    layer = Image.new('RGBA',(WIDTH*scale,HEIGHT*scale))
    draw = ImageDraw.Draw(layer)
    def coords(box):
        return tuple(round(x*scale) for x in box)
    @lru_cache(None)
    def font(path,size):
        return ImageFont.truetype(path,size*scale)
    def write(x,y,content,path,size,color,anchor='lm',maxwidth=None):
        face = font(path,size)
        if maxwidth:
            while size>15 and draw.textlength(content,font=face)>maxwidth*scale:
                size-=1
                face=font(path,size)
            assert draw.textlength(content,font=face)<=maxwidth*scale,content
        box=draw.textbbox(coords((x,y)),content,font=face,anchor=anchor)
        draw.text(coords((x,y+(y-(box[1]+box[3])/(scale*2)))),content,font=face,
                  fill=color,anchor=anchor)
    first=rows[page*8]
    k=first[1][0]
    tint=TINT[k]
    # Align the two title rails and asset labels to the rendered tile edges.
    for y in (12,17,22):
        pts=[coords((24+j,y+2.5*np.sin(2*np.pi*j/23))) for j in range(24)]
        draw.line(pts,fill=LIME,width=4,joint='curve')
    write(58,17,'NoiseLab',opts.bold,17,TEXT)
    write(148,17,'4.0',opts.mono,15,SUBTLE)
    write(640,17,first[1]+'     /     '+first[2],opts.bold,17,TEXT,'mm',745)
    write(1254,17,f'{page+1:02}  /  04',opts.mono,16,tint,'rm')
    for j,(cx,cy) in enumerate(CENTERS):
        r=rows[page*8+j]
        top=cy+143
        x=cx-136
        draw.rounded_rectangle(coords((x,top,x+272,top+36)),radius=7,fill=INK)
        draw.rectangle(coords((x,top+6,x+2,top+30)),fill=tint)
        write(x+24,top+18,r[0],opts.mono,18,tint,'mm')
        draw.line(coords((x+47,top+10,x+47,top+26)),fill='#3B4F5B',width=2)
        name=r[3]+' · '+r[4]
        write(x+56,top+18,name,opts.font,19,TEXT,'lm',209)
    draw.line(coords((24,704,1255,704)),fill='#30404A',width=4)
    return layer.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)


def compose(im,layer,key,n):
    assert im.size==(WIDTH,HEIGHT) and im.mode in ('RGB','RGBA'), (im.size,im.mode)
    result=im.convert('RGB')
    result.paste(layer,(0,0),layer.getchannel('A'))
    d=ImageDraw.Draw(result)
    d.line((24,704,24+round((n+1)*1231/LENGTH),704),fill=TINT[key],width=2)
    for j in (1,2,3):
        x=24+round(j*1231/4)
        d.rectangle((x-2,701,x+1,708),fill='#0D1523')
    return result


def samples(frame):
    """Spatial averages per patch suppress codec and path-tracing sample noise."""
    out=[]
    for cx,cy in CENTERS:
        a=frame[cy-110:cy+110,cx-110:cx+110].astype(np.float32)
        out.append(a.reshape(44,5,44,5,3).mean(axis=(1,3)))
    return np.stack(out)


def strips(frame):
    return np.stack([frame[cy+144:cy+177,cx-135:cx+135] for cx,cy in CENTERS]).astype(np.float32)


def encode(ff,key,rows,path,opts):
    seq=WORK/('v'+key)
    files=[seq/f'{i:04}.png' for i in range(1,LENGTH+1)]
    missing=[str(fn) for fn in files if not fn.is_file()]
    if missing:
        raise FileNotFoundError(f'{key} requires {LENGTH} frames. Missing {len(missing)} including {missing[0]}')
    args=[ff,'-nostdin','-y','-hide_banner','-loglevel','error',
          '-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(RATE),'-i','pipe:0',
          '-an','-c:v','libx264','-threads',str(opts.threads),'-preset','fast','-crf','18',
          '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
          '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
          '-g',str(STEP),'-keyint_min',str(STEP),'-sc_threshold','0','-movflags','+faststart',
          '-metadata','title=NoiseLab 4.0 / '+rows[0][1],str(path)]
    reference=[]
    captions=[]
    with (QA/f'encode_{key}.log').open('wb') as log:
        with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log) as proc:
            try:
                for i,fn in enumerate(files):
                    if i%STEP==0:
                        lay=labels(rows,i//STEP,opts)
                    with Image.open(fn) as source:
                        pic=compose(source,lay,key,i)
                        arr=np.asarray(pic)
                        reference.append(samples(arr))
                        if i%STEP==0:captions.append(strips(arr))
                        proc.stdin.write(pic.tobytes())
            finally:
                proc.stdin.close()
                status=proc.wait()
            if status:raise RuntimeError(f'{key} encoding failed, see {log.name}')
    return np.stack(reference),np.stack(captions)


def audit(ff,key,rows,path,reference,captions,opts):
    args=[ff,'-nostdin','-xerror','-hide_banner','-threads',str(opts.threads),'-i',str(path),
          '-an','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24',
          '-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1']
    actual=[];differences=[];max_caption=0
    board=Image.new('RGB',(1280,720))
    logs=QA/f'decode_{key}.log'
    size=WIDTH*HEIGHT*3
    with logs.open('wb') as output:
        with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=output) as proc:
            for i in range(LENGTH):
                data=proc.stdout.read(size)
                if len(data)!=size:raise RuntimeError(f'{key} failed to decode at frame {i+1}')
                arr=np.frombuffer(data,dtype=np.uint8).reshape(HEIGHT,WIDTH,3)
                current=samples(arr)
                actual.append(current)
                differences.append(np.abs(current-reference[i]).mean(axis=(1,2,3)))
                delta=np.abs(strips(arr)-captions[i//STEP]).mean(axis=(1,2,3))
                max_caption=max(max_caption,float(delta.max()))
                if i%STEP==18:
                    thumb=Image.fromarray(arr)
                    page=i//STEP
                    thumb.save(QA/f'{key}_{page+1}.png',compress_level=3)
                    board.paste(thumb.resize((640,360),Image.Resampling.LANCZOS),
                                (page%2*640,page//2*360))
            assert proc.stdout.read(1)==b'',f'Unexpected additional frames for {key}'
            if proc.wait()!=0:raise RuntimeError(f'Decoder failed, see {logs}')
    record=logs.read_text(encoding='utf8',errors='ignore')
    assert re.search(r'Video: h264 .*1280x720.* 12 fps',record),record[:800]
    assert 'Duration: 00:00:12.00' in record
    board.save(QA/f'overview_{key}.jpg',quality=94,subsampling=0)
    encoded=np.stack(actual)
    stats=[]
    for j,row in enumerate(rows):
        start=(j//8)*STEP
        area=encoded[start:start+STEP,j%8]
        change=np.abs(area[1:]-area[:-1]).mean(axis=(1,2,3))
        span=np.abs(area.max(axis=0)-area.min(axis=0)).mean()
        stats.append(dict(number=row[0],labels=[row[3],row[4]],start=start+1,
                          mean_motion=round(float(change.mean()),4),
                          mean_range=round(float(span),4),
                          mean_contrast=round(float(area.std(axis=(1,2)).mean()),4)))
    report=dict(series=rows[0][1],width=WIDTH,height=HEIGHT,fps=RATE,frames=LENGTH,seconds=LENGTH/RATE,
                bytes=path.stat().st_size,max_caption_mae=round(max_caption,3),
                max_patch_mae=round(float(np.max(differences)),3),tiles=stats)
    (QA/f'{key}_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    assert max_caption<10 and np.max(differences)<8,(key,max_caption,np.max(differences))
    assert all(r['mean_range']>0 and r['mean_contrast']>0 for r in stats),key
    print('VERIFIED',key,'144 frames at 12 fps, 32 captions, max tile MAE',report['max_patch_mae'],
          'max label MAE',report['max_caption_mae'],'min range',min(v['mean_range'] for v in stats),
          'file bytes',report['bytes'],flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('keys',nargs='*',help='E F G H (default: all)')
    p.add_argument('--ffmpeg',default='ffmpeg')
    p.add_argument('--font',default='C:/Windows/Fonts/msyh.ttc')
    p.add_argument('--bold',default='C:/Windows/Fonts/msyhbd.ttc')
    p.add_argument('--mono',default='C:/Windows/Fonts/consolab.ttf')
    p.add_argument('--threads',type=int,default=3)
    args=p.parse_args()
    assert 1<=args.threads<=16 and all(k in list('EFGH') for k in args.keys)
    QA.mkdir(exist_ok=True,parents=True)
    (ROOT/'Movies').mkdir(exist_ok=True)
    for key in args.keys or 'EFGH':
        t0=time.time()
        rows=load_rows(key)
        tmp=QA/f'Reel_{key}.mp4'
        reference,captions=encode(args.ffmpeg,key,rows,tmp,args)
        audit(args.ffmpeg,key,rows,tmp,reference,captions,args)
        tmp.replace(ROOT/'Movies'/tmp.name)
        print('REEL_OK',key,round(time.time()-t0,2),'s',flush=True)


if __name__=='__main__':main()

