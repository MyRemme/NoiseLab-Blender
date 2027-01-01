"""Encode the numbered Blender PNG sequences. Run in a separate Python process."""
import argparse, json, shutil, subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
work=root/'work'
out=root/'NoiseLab'
rows=json.loads((Path(__file__).parent/'catalog.json').read_text(encoding='utf8'))['rows']

def filters(key,font):
    face=Path(font).resolve().as_posix().replace(':',r'\:')
    if not Path(font).is_file():
        raise FileNotFoundError('Choose a Simplified Chinese font using --font')
    group=[r for r in rows if r[1].startswith(key)]
    labels=[]
    for page in range((len(group)+7)//8):
        subset=group[8*page:8*page+8]
        interval=f"enable='between(n,{36*page},{36*page+35})'"
        for j,r in enumerate(subset):
            x=round(640+(j%4-(min(len(subset),4)-1)/2)*2.31*1280/9.43-136)
            y=(318+330*(j//4)) if len(subset)>4 else 482
            labels.append(f'drawbox=x={x}:y={y}:w=272:h=35:c=0x161d2c:t=fill:{interval}')
            for col,dx,text in [('77ddce',4,r[0]),('eef2ff',50,r[3]+' · '+r[4])]:
                labels.append(f"drawtext=fontfile='{face}':fontsize=19:fontcolor=0x{col}:x={x+dx}:y={y+17}-text_h/2:text='{text}':{interval}")
    return ','.join(labels)

def run(ff,font,key,proof=False):
    base=[ff,'-nostdin','-loglevel','error','-y']
    if key in ['A','B','C','D']:
        path=work/('reel'+key)/'%04d.png'
        tag='Reel_'+key
        args=['-framerate','12','-start_number','1','-i',str(path),'-vf',filters(key,font)]
    else:
        i=int(key)
        path=work/f'shot{i}'/'f_%04d.png'
        tag=f'Shot_{i:03}'
        args=['-framerate','24','-start_number','1','-i',str(path)]
        (out/'Keyframes').mkdir(exist_ok=True)
        for frame in (1,48,80,120):
            shutil.copy2(str(path)%frame,out/'Keyframes'/f'{i:03}_{frame:03}.png')
    if proof:
        subprocess.run(base+args+['-frames:v','1',str(work/(tag+'_proof.png'))],check=True)
        return
    (out/'Movies').mkdir(exist_ok=True)
    movie=out/'Movies'/(tag+'.mp4')
    tmp=work/(tag+'.mp4')
    subprocess.run(base+args+['-an','-c:v','libx264','-threads','5','-preset','fast','-crf','17' if tag.startswith('Reel') else '16','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],check=True)
    subprocess.run(base+['-i',str(tmp),'-f','null','-'],check=True)
    tmp.replace(movie)
    print(movie.name,movie.stat().st_size,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ffmpeg',default='ffmpeg')
    p.add_argument('--font',default='C:/Windows/Fonts/msyh.ttc')
    p.add_argument('--proof',action='store_true')
    p.add_argument('keys',nargs='*',default=['A','B','C','D','1','5','9'])
    opts=p.parse_args()
    for key in opts.keys:run(opts.ffmpeg,opts.font,key,opts.proof)

