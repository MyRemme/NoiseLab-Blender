"""Regenerate the asset library in a NEW directory. Not required to open the .blend files."""
import argparse,shutil,subprocess,sys,os
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('target',type=Path,help='New output directory (must not exist)')
    ap.add_argument('--blender',default='blender')
    ap.add_argument('--ffmpeg',default='ffmpeg')
    ap.add_argument('--font',default='C:/Windows/Fonts/msyh.ttc')
    ap.add_argument('--core-only',action='store_true')
    args=ap.parse_args()
    src=Path(__file__).resolve().parent
    base=args.target.resolve()
    if base.exists():
        ap.error('Please choose a new output directory')
    blender=shutil.which(args.blender)
    if not blender:ap.error('Specify a Blender executable with --blender')
    if not args.core_only:
        import numpy,PIL
        ff=shutil.which(args.ffmpeg)
        if not ff:ap.error('Specify FFmpeg with --ffmpeg')
        face=Path(args.font).resolve()
        if not face.is_file():ap.error('Specify a Chinese font with --font')
    base.mkdir(parents=True,exist_ok=False)
    for name in ['work','work/config','src','NoiseLab','NoiseLab/Movies','NoiseLab/Previews','NoiseLab/Keyframes']:
        (base/name).mkdir()
    for file in [*src.glob('*.py'),src/'catalog.json']:
        shutil.copy2(file,base/'src'/file.name)
    guide=src.parent/'使用说明.md'
    if not guide.exists():guide=src.parent/'NoiseLab'/'使用说明.md'
    if guide.exists():shutil.copy2(guide,base/'NoiseLab'/'使用说明.md')
    env=os.environ.copy()
    env['BLENDER_USER_CONFIG']=str(base/'work/config')
    env['OPTIX_CACHE_PATH']=str(base/'work/config')
    env['PYTHONIOENCODING']='utf-8'
    def launch(exe,*arguments):
        subprocess.run([exe,*arguments],cwd=base/'work',env=env,check=True)
    def bl(script,*arguments):
        launch(blender,'-b','--factory-startup','--python-exit-code','1','--python',base/'src'/(script+'.py'),'--',*arguments)
    def py(script,*arguments):
        launch(sys.executable,base/'src'/(script+'.py'),*arguments)
    bl('build_core')
    if args.core_only:
        bl('finish','01_Noise')
        return
    for key in 'ABCD':bl('build',key)
    bl('render','ABCD','all')
    for key in '159':bl('hero',key,'final')
    py('movies','--ffmpeg',ff,'--font',face)
    bl('finish','01_Noise',*'ABCD','Shot_001','Shot_005','Shot_009')
    (base/'NoiseLab/QA').mkdir(exist_ok=True)
    for old in ['baseline_v3.json','audit_v3.json','timing_v3_baseline.json']:
        ref=guide.parent/'QA'/old
        if ref.exists():shutil.copy2(ref,base/'NoiseLab/QA'/old)
    py('gallery')
    bl('check')
    bl('check_shots')
    bl('check_reuse')
    bl('check_embers')
    bl('check_timing')
    bl('audit')
    bl('pause_demo','--gpu')
    py('encode_demo',ff)
    py('release_report')
    comparison=base/'NoiseLab/TimingProof'
    comparison.mkdir(exist_ok=True)
    for filename in ('render.py','encode.py','实渲对照.md'):
        shutil.copy2(guide.parent/'TimingProof'/filename,comparison/filename)
    py('bundle','manifest')
    launch(blender,'-b','--factory-startup','--python-exit-code','1','--python',comparison/'render.py')
    launch(sys.executable,comparison/'encode.py',ff)
    py('bundle','posters','--ffmpeg',ff)
    shutil.copytree(base/'src',base/'NoiseLab'/'source',ignore=shutil.ignore_patterns('__pycache__'))
    if (src/'README.md').exists():shutil.copy2(src/'README.md',base/'NoiseLab/source/README.md')
    py('bundle','manifest')
    py('bundle','check')
    py('verify',ff,'strict')
    print('Complete',base/'NoiseLab')
if __name__=='__main__':main()

