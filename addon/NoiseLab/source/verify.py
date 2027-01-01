from pathlib import Path
import sys,os,subprocess,json,re,collections
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parents[1]
out=root if (root/'A.blend').is_file() else root/'NoiseLab'
rows=json.loads((Path(__file__).resolve().parent/'catalog.json').read_text(encoding='utf8'))['rows']
ff=sys.argv[1]
for file in sorted((out/'Movies').glob('*.mp4')):
    hero=file.stem.startswith('Shot')
    x=subprocess.run([ff,'-loglevel','error','-threads','4','-i',file.as_posix(),'-vf','scale=160:90','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True,check=True)
    pix=np.frombuffer(x.stdout,dtype='uint8').reshape(-1,90,160,3).astype('f')
    n=len(pix);fam=file.stem[-1];print(file.name,n,'frames / visual motion',round(float(np.std(pix,axis=0).mean()),3))
    if hero:
        assert n==120 and np.std(pix,axis=0).mean()>4
        continue
    group=[r for r in rows if r[1][0]==fam]
    assert n==((len(group)+7)//8)*36
    for z in range(n//36):
        items=group[z*8:z*8+8];stats=[]
        for j,member in enumerate(items):
            x0=int(80+(j%4-(min(len(items),4)-1)*.5)*2.31*160/9.43)
            y0=int(45-(((.5-j//4)*2.43+.13) if len(items)>4 else .14)*160/9.43)
            cell=pix[z*36:(z+1)*36,y0-15:y0+15,x0-15:x0+15,:]
            var=cell.std(axis=0).mean();ran=cell.std()
            assert ran>2 and var>.05,(file,member[0],var,ran)
            stats.append(round(float(var),2))
        print('    ',items[0][0],items[-1][0],min(stats))
for r in rows:
    with Image.open(out/'Previews'/(r[0]+'.png')) as img:
        assert img.size==(512,512)
        assert np.asarray(img).astype('f').std()>3
doc=(out/'index.html').read_text(encoding='utf8')
assert doc.count('<article ')==140
links=[z for z in re.findall(r'(?:poster|src|href)="(.+?)"',doc) if not z.startswith('#')]
missing=sorted(set(z for z in links if not (out/z).exists()))
print('Gallery',len(links),'references;',len(missing),'absent',missing)
if 'strict' in sys.argv:
    assert not missing and len(list((out/'Movies').glob('*.mp4')))==7
    assert len(list((out/'Keyframes').glob('*.png')))==12
    for file in (out/'Keyframes').glob('*.png'):
        with Image.open(file) as img:assert img.size==(1920,1080)
    assert len(list(out.glob('*.blend')))==8
    for relative,nframes,w,h in [('QA/Pause_001.mp4',60,1280,720),('TimingProof/010_Hold.mp4',144,1280,854),('TimingProof/012_Loop.mp4',215,1280,854)]:
        encoded=out/relative
        p=subprocess.run([ff,'-v','error','-xerror','-i',str(encoded),'-vf','scale=160:90','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True,check=True)
        pix=np.frombuffer(p.stdout,dtype=np.uint8).reshape(-1,90,160)
        assert len(pix)==nframes and pix.std(axis=0).mean()>1.0,relative
        if relative.startswith('TimingProof/'):
            with Image.open(encoded.with_suffix('.jpg')) as img:
                assert img.size==(w,h)
        print('Verified',encoded.name,len(pix),'frames')
    print('Final validation OK')

