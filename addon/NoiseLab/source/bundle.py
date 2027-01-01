"""Build and verify a portable NoiseLab distribution using only local files."""
from pathlib import Path
import argparse, hashlib, subprocess, zipfile, json, re
from html.parser import HTMLParser

base=Path(__file__).resolve().parents[1]
out=base if (base/'A.blend').is_file() else base/'NoiseLab'
manifest=out/'QA/SHA256SUMS.txt'
def files():
    return sorted(f for f in out.rglob('*') if f.is_file() and not f.is_symlink() and f!=manifest and f.suffix.lower() in {'.blend','.txt','.md','.py','.json','.mp4','.html','.jpg','.png'} and not any(s.startswith('.') or s=='__pycache__' for s in f.relative_to(out).parts))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sums():
    return {p.relative_to(out).as_posix():digest(p) for p in files()}
def save():
    manifest.write_text(''.join(f'{v}  {k}\n' for k,v in sums().items()),encoding='utf8')
def posters(ff):
    for stem,frame in [('010_Hold',75),('012_Loop',45)]:
        p=out/'TimingProof'/stem
        subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-i',str(p.with_suffix('.mp4')),'-vf',f"select='eq(n,{frame})'",'-frames:v','1','-q:v','2',str(p.with_suffix('.jpg'))],check=True)
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.links=[];self.videos=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:
            assert d['id'] not in self.ids,d['id']
            self.ids.add(d['id'])
        self.links.extend(d[k] for k in ('src','href','poster') if k in d)
        if tag=='video':self.videos.append(d['src'])
def check():
    recorded={k:v for v,k in (l.split('  ',1) for l in manifest.read_text(encoding='utf8').splitlines())}
    current=sums()
    assert current==recorded,sorted(k for k in set(current)|set(recorded) if current.get(k)!=recorded.get(k))
    pages=Links();pages.feed((out/'index.html').read_text(encoding='utf8'))
    assert all(f'TimingProof/{tag}.mp4' in pages.videos for tag in ('010_Hold','012_Loop'))
    def local(parent,url):
        path=(parent/url).resolve()
        assert path.is_relative_to(out.resolve()) and path.is_file() and (path==manifest or path.relative_to(out).as_posix() in recorded),url
    for url in pages.links:
        if url.startswith('#'):assert url[1:] in pages.ids,url
        else:local(out,url)
    for f in files():
        if f.suffix=='.md':
            for rel in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):local(f.parent,rel.split('#')[0])
        if f.suffix=='.py':compile(f.read_bytes(),str(f),'exec')
        if f.suffix=='.json':json.loads(f.read_text(encoding='utf8'))
    for ext,expected in [('.mp4',10),('.blend',8),('.png',157)]:
        assert sum(p.endswith(ext) for p in current)==expected,ext
    evidence=json.loads((out/'TimingProof/measurements.json').read_text(encoding='utf8'))
    timing=json.loads((out/'QA/timing.json').read_text(encoding='utf8'))
    assert all(current[key]==d for key,d in evidence['source_sha256'].items())
    for no,expected in [('010',6),('012',50)]:
        for rate in ('0.5','2'):
            rows=evidence[no][rate]
            assert len(rows)==expected
            for row in rows:
                ref=timing[no][rate]['frames'][row['frame']-1]
                assert row['frame']==ref[0] and row['count']==ref[1] and abs(row['mean_field']-ref[2])<1e-7 and abs(row['median']-ref[3])<1e-7
    print('OK:',len(current),'digests,',len(pages.links),'local HTML references, 112 proof frames')
def pack(target):
    assert not target.exists() and not target.resolve().is_relative_to(out.resolve())
    save();check()
    with zipfile.ZipFile(target,'x') as z:
        for p in files()+[manifest]:
            name='NoiseLab/'+p.relative_to(out).as_posix()
            z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix in {'.blend','.mp4','.png','.jpg'} else zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        assert all(z.read('NoiseLab/'+p.relative_to(out).as_posix())==p.read_bytes() for p in files()+[manifest])
        print(target.name,len(z.namelist()),'files',target.stat().st_size,'bytes')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['posters','manifest','check','pack'])
    ap.add_argument('--ffmpeg',default='ffmpeg')
    ap.add_argument('--zip',type=Path)
    args=ap.parse_args()
    if args.action=='posters':posters(args.ffmpeg)
    if args.action=='manifest':save()
    if args.action=='check':check()
    if args.action=='pack':
        if not args.zip:ap.error('Provide --zip with a new output filename')
        pack(args.zip)
