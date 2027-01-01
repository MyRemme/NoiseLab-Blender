"""Annotate the 60 actual Cycles frames with measured living-particle counts."""
from pathlib import Path
import json,sys,subprocess
root=Path(__file__).resolve().parents[1];out=root/'NoiseLab'
w=root/'work'/'pause'
ff=sys.argv[1] if len(sys.argv)>1 else 'ffmpeg'
rows=json.loads((w/'counts.json').read_text(encoding='utf8'))
qa=out/'QA';qa.mkdir(exist_ok=True)
if (qa/'embers.json').is_file():
    checks=json.loads((qa/'embers.json').read_text(encoding='utf8'))['cases']
    for j,case in enumerate(['A','Shot_001']):
        ref={r[0]:r[2] for r in checks[case]['profiles'][0]['series']}
        assert all(r[j+1]==ref[r[0]] for r in rows),case
lines=["""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Microsoft YaHei,29,&H00FFF7F1,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
def stamp(t):
    return f'0:00:{t:05.2f}'
def label(x,y,size,text,ink='EFF5FF',a=0,b=5):
    bgr=''.join(reversed([ink[0:2],ink[2:4],ink[4:6]]))
    lines.append(f'Dialogue: 0,{stamp(a)},{stamp(b)},Main,,0,0,0,,{{\\pos({x},{y})\\fs{size}\\c&H{bgr}&}}{text}')
label(320,40,31,'001    /    黑曜石面板')
label(960,40,31,'001    /    独立镜头')
label(640,694,20,'溶解暂停  61–96 帧      ·      第 97 帧恢复      ·      每两帧采样一次      ·      固定岩体朝向','9DABBF')
for j,(f,a,b) in enumerate(rows):
    start=max(0,(j-.5)/12);end=(j+.5)/12 if j!=59 else 5
    stage='熔解' if f<61 else ('停发 · 冷却' if a+b else '停发 · 已熄灭') if f<97 else ('恢复熔解' if f<128 else '残焰冷却' if a+b else '结束')
    for x,c in [(320,a),(960,b)]:
        label(x,79,22,f'存活火星   {c:03d}','89E3CF',start,end)
    label(640,640,30,f'第 {f:03d} 帧     /     {stage}','FFC687' if 61<=f<97 else '8BE6D0',start,end)
(w/'timings.ass').write_text('\n'.join(lines)+'\n',encoding='utf-8-sig')
movie=qa/'Pause_001.mp4'
args=[ff,'-nostdin','-loglevel','error','-y','-framerate','12','-start_number','0','-i','%03d.png','-vf','pad=1280:720:0:100:color=0x0B111C,drawbox=x=639:y=100:w=2:h=520:c=0x202A37:t=fill,ass=timings.ass','-an','-c:v','libx264','-threads','3','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)]
assert len(rows)==60 and [r[0] for r in rows]==list(range(36,156,2))
subprocess.run(args,cwd=w,check=True)
p=subprocess.run([ff,'-loglevel','error','-i',str(movie),'-pix_fmt','gray','-vf','scale=160:90','-f','rawvideo','-'],capture_output=True,check=True)
assert len(p.stdout)==60*160*90
print('Verified 60 rendered frames with paired counts.')
