"""Decode and compare actual 4.0.1/4.0.2 H.264 reel images. No 3D render required.

Python 3.10+, Pillow, NumPy and FFmpeg with showinfo. Run from scripts/ or source/:
    python -B movieproof402.py --old PATH_TO_4.0.1_NoiseLab --new PATH_TO_4.0.2_NoiseLab
Use --ffmpeg and --font/--bold/--mono to override local executables and fonts.
Source movie numbers in this report are one-based. Frame PTS values are decoded,
not guessed using wall-clock seeks. The Blender frame conversion mirrors render40.py.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import argparse, hashlib, json, re, subprocess

HERE = Path(__file__).resolve()
NEW = HERE.parents[1] if HERE.parent.name=='source' else HERE.parents[1]/'NoiseLab'
OLD = NEW.parents[1]/'R401'/'NoiseLab'
MATRIX = {
    143:('E',[1,18,19,36]), 147:('E',[1,18,19,36]),
    151:('E',[37,54,55,72]), 167:('E',[109,117,126,127,134,144]),
    170:('E',[109,117,126,127,134,144]), 188:('F',[37,45,54,55,62,72]),
    203:('F',[111,112,113,114,115,116]),
}
CUES = {
    143:'观察大八角、小菱形和砖缝的交界',
    147:'观察玻璃砖的圆角、边框与折射光带',
    151:'观察触点轮廓与上下排间隙的变化',
    167:'观察蜂巢蜡边拼接和蜜面回填',
    170:'观察融化过程中边角与沟槽的变化',
    188:'观察焦外光斑的轮廓与景深变化',
    203:'观察相邻帧中摆锤和悬线的连续性',
}
W,H,FPS,PER = 1280,720,12,36

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def decoder(ff,path,num,key,frames,tag,work,crop,start):
    log=work/f'{num}_{tag}_decode.log'
    movie='Movies/Reel_'+key+'.mp4'
    source=path/movie
    meta=dict(path=movie,sha256=digest(source),bytes=source.stat().st_size,
              width=W,height=H,fps=FPS,seconds=12,frames=144)
    cmd=[ff,'-nostdin','-xerror','-hide_banner','-threads','2','-i',str(source),
         '-an','-vf','showinfo,scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24',
         '-vsync','0','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']
    patches={};full={}
    # Decode from the start, preserving presentation order through B-frames.
    with log.open('wb') as err, subprocess.Popen(cmd,stderr=err,stdout=subprocess.PIPE) as p:
        for n in range(1,145):
            buf=p.stdout.read(W*H*3)
            assert len(buf)==W*H*3,(source,n)
            if start<=n<start+PER:
                img=Image.frombytes('RGB',(W,H),buf)
                patches[n]=np.asarray(img.crop(crop)).copy()
                if n in frames:
                    dest=work/f'{num}_{tag}_Reel_{key}_F{n:03}.png'
                    img.save(dest,compress_level=3)
                    full[n]=dict(filename=dest.name,sha256=digest(dest))
        assert p.stdout.read(1)==b''
        assert p.wait()==0,log
    info=log.read_text(encoding='utf-8',errors='replace')
    assert re.search(r'Video: h264 .*1280x720.* 12 fps',info),log
    assert 'Duration: 00:00:12.00' in info
    pts={int(n)+1:float(sec) for n,sec in re.findall(
        r'\bn:\s*(\d+)\s+pts:\s*-?\d+\s+pts_time:\s*([-+.\deE]+)',info)}
    assert len(pts)==144 and max(abs(pts[n]-(n-1)/FPS) for n in pts)<.0001,log
    meta['pts_verified']=True
    sample=np.stack([patches[n][26:246,26:246] for n in sorted(patches)]).astype('f')
    core=sample.reshape(PER,44,5,44,5,3).mean(axis=(2,4))
    mad=np.abs(np.diff(core,axis=0)).mean(axis=(1,2,3))
    meta.update(mean_range=round(float(np.ptp(core,axis=0).mean()),5),
                adjacent_mae=[round(float(v),5) for v in mad],
                mean_motion=round(float(mad.mean()),5))
    assert meta['mean_range']>1 and meta['mean_motion']>0
    return meta,patches,full


def poster(opts,num,row,frames,pairs,key,out,trial):
    cw=340 if len(frames)==4 else 272
    gutter=16
    left=149
    top=216
    w=left+len(frames)*(cw+gutter)+20
    h=top+2*cw+128
    title='#F5F7F8';lime='#CEFF60';soft='#ABBDC6';line='#304049'
    sheet=Image.new('RGB',(w,h),'#0A1219')
    d=ImageDraw.Draw(sheet)
    @lru_cache(None)
    def face(kind,size):return ImageFont.truetype(getattr(opts,kind),size)
    def text(x,y,s,size=22,col=title,kind='font',anchor='lm'):
        d.text((x,y),s,font=face(kind,size),fill=col,anchor=anchor)
    text(34,40,'NoiseLab',30,title,'bold')
    text(206,40,'E / F     动画同帧对照',22,lime,'bold')
    text(w-34,40,f'Movies/Reel_{key}.mp4     /     12 fps',21,soft,'mono','rm')
    text(33,101,f'{num}   {row[3]} · {row[4]}',36,title,'bold')
    cue=CUES[num]
    text(w-34,102,cue,22,soft,'font','rm')
    d.line((34,139,w-34,139),fill=line,width=1)
    for col,n in enumerate(frames):
        x=left+col*(cw+gutter)
        t=(n-1)/FPS
        f=1+round(((n-1)%PER)*119/(PER-1))
        text(x+cw/2,162,f'视频第 {n} 帧',22,title,'bold','mm')
        text(x+cw/2,194,f'{t:.3f} s   /   Blender F{f:03}',17,soft,'mono','mm')
        for j,clips in enumerate(pairs):
            pic=Image.fromarray(clips[n])
            if pic.width!=cw:pic=pic.resize((cw,cw),Image.Resampling.LANCZOS)
            y=top+j*(cw+22)
            d.rectangle((x-1,y-1,x+cw,y+cw),outline=line)
            sheet.paste(pic,(x,y))
    for j,ver in enumerate(('4.0.1','4.0.1' if trial else '4.0.2')):
        y=top+j*(cw+22)+cw/2
        c=lime if j else soft
        text(83,y-22,'校准' if trial else ('新版' if j else '旧版'),24,c,'bold','mm')
        text(83,y+20,ver,25,c,'mono','mm')
    d.line((34,h-79,w-34,h-79),fill=line,width=1)
    text(34,h-44,'视频帧从 1 开始计数，同列取自相同时间点。每页 36 帧，对应 Blender 第 1 至 120 帧。',19,soft)
    text(w-34,h-44,'等比放大 1.25 倍' if len(frames)==4 else '按视频原始像素显示',19,lime,'font','rm')
    sheet.save(out/f'{num}_frames.png',compress_level=6)


def update_summary(new,work,reports):
    dest=new/'QA/reel_summary.json'
    existing=load(dest)
    for k in 'EFGH':
        rec=existing[k];movie=new/f'Movies/Reel_{k}.mp4'
        if k in 'EF':
            meta=reports['143' if k=='E' else '188']['new']
            checks=work.parent/'movie40'/f'{k}_audit.json'
            if checks.is_file():
                audit=load(checks)
                assert audit['bytes']==meta['bytes'] and len(audit['tiles'])==32,checks
                rec={name:val for name,val in audit.items() if name!='tiles'}
                rec.update(min_range=min(x['mean_range'] for x in audit['tiles']),
                           min_mean_motion=min(x['mean_motion'] for x in audit['tiles']),
                           count=len(audit['tiles']),sha256=meta['sha256'])
                existing[k]=rec
        assert rec['sha256']==digest(movie) and rec['bytes']==movie.stat().st_size,k
    save(dest,existing)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--old',type=Path,default=OLD)
    ap.add_argument('--new',type=Path,default=NEW)
    ap.add_argument('--ffmpeg',default='ffmpeg')
    ap.add_argument('--font',default='C:/Windows/Fonts/msyh.ttc')
    ap.add_argument('--bold',default='C:/Windows/Fonts/msyhbd.ttc')
    ap.add_argument('--mono',default='C:/Windows/Fonts/consolab.ttf')
    ap.add_argument('--trial',action='store_true',help='Reference-only crop alignment. Only writes work/keyframes/trial.')
    opt=ap.parse_args()
    new,old=opt.new.resolve(),opt.old.resolve()
    work=new.parent/'work/keyframes'
    out=new/'QA/EF_402'
    if opt.trial:work=out=work/'trial'
    for p in (work,out):p.mkdir(parents=True,exist_ok=True)
    reports={}
    for num,(key,frames) in MATRIX.items():
        rows=[r for r in load(new/'source/catalog.json')['rows'] if r[1][0]==key]
        rows.sort(key=lambda r:int(r[0]))
        ix=next(i for i,r in enumerate(rows) if int(r[0])==num)
        row=rows[ix]
        slot=ix%8;start=(ix//8)*PER+1
        assert all(start<=n<start+PER for n in frames)
        cx=160+320*(slot%4)
        cy=172+335*(slot//4)
        crop=(cx-136,cy-136,cx+136,cy+136)
        oldrow=load(old/'source/catalog.json')['rows'][num-1]
        assert oldrow[:5]==row[:5]
        near=sorted({f+q for f in frames for q in [-1,0,1] if start<=f+q<start+PER})
        info0,a,full0=decoder(opt.ffmpeg,old,num,key,near,'v401',work,crop,start)
        info1,b,full1=(info0,a,full0) if opt.trial else decoder(opt.ffmpeg,new,num,key,near,'v402',work,crop,start)
        if not opt.trial:assert info0['sha256']!=info1['sha256'],key
        checks=[]
        for n in range(start,start+PER):
            delta=np.abs(a[n].astype('f')-b[n].astype('f'))
            check=dict(video_frame=n,pts_seconds=round((n-1)/FPS,6),
                       page_frame=n-start+1,blender_frame=1+round((n-start)*119/(PER-1)),
                       on_board=n in frames,old_new_rgb_mae=round(float(delta.mean()),4),
                       fraction_pixels_delta_over_12=round(float((delta.mean(axis=-1)>12).mean()),6))
            if n in near:
                check.update(old_full_png=full0[n],new_full_png=full1[n])
            if n>start:
                check.update(old_prev_mae=info0['adjacent_mae'][n-start-1],
                             new_prev_mae=info1['adjacent_mae'][n-start-1])
            checks.append(check)
        if not opt.trial:assert max(v['old_new_rgb_mae'] for v in checks)>.2,num
        poster(opt,num,row,frames,(a,b),key,out,opt.trial)
        reports[str(num)]=dict(name=row[3]+' · '+row[4],series=row[1],page=ix//8+1,
             grid_row=slot//4+1,grid_column=slot%4+1,box_xyxy_exclusive=crop,page_start=start,page_end=start+PER-1,
             old=info0,new=info1,board_frames=frames,full_png_frames=near,samples=[v for v in checks if v['on_board']],page_samples=checks,comparison_sha256=digest(out/f'{num}_frames.png'))
        print(num,key,crop,'frames',frames,'differences',[v['old_new_rgb_mae'] for v in checks if v['on_board']],flush=True)
    if not opt.trial:update_summary(new,work,reports)
    summary=dict(versions=['4.0.1','4.0.1' if opt.trial else '4.0.2'],trial=opt.trial,frame_base=1,
        mapping='Presentation frame n has PTS (n - 1) / 12 s. Blender frame = 1 + round(((n - 1) % 36) * 119 / 35).',
        pixel_units='8-bit RGB from H.264, BT.709. Paired MAE compares the full 272 px crop. Within-reel motion compares adjacent 220 px central crops after 5x5 block means, in page order.',
        raw_frames='work/keyframes, external to the library. Source reels can regenerate them.',
        presets=reports)
    save(out/'frames.json',summary)
    print('ALIGNMENT_ONLY' if opt.trial else 'VIDEO_PROOF_OK',out)


if __name__=='__main__':main()

