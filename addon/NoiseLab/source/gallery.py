from pathlib import Path
import json,html
root=Path(__file__).resolve().parents[1]
rows=json.loads((Path(__file__).resolve().parent/'catalog.json').read_text(encoding='utf8'))['rows']
out=root if (root/'C.blend').is_file() else root/'NoiseLab'
categories=sorted(set(r[2] for r in rows))
def esc(t):return html.escape(str(t))
def item(r):
    number,family,category,mat,fx,blocks,mods,desc,params,test,page,ver=r
    jump=f'<a class="proofjump" href="#proof-{number}">查看双档实渲对照 ↑</a>' if number in ('010','012') else ''
    return f'''<article data-key="{family[0]}" data-class="{category}" data-q="{esc(' '.join(map(str,r)))}">
    <a class="tile" href="Previews/{number}.png" target="_blank"><img alt="{mat} · {fx}" loading="lazy" width="512" height="512" src="Previews/{number}.png"></a>
    <div class="body"><div class="mono">{number}　/　{category}</div><h3>{mat} · {fx}</h3>
    <div class="tag">{blocks.replace('+',' + ')}　{mods}</div>
    {jump}<details><summary>制作与调节</summary><p>{desc}</p><p><b>控制</b>　{params}</p><p><b>观察</b>　{test}</p><a href="{family[0]}.blend">{family[0]}.blend　↗</a></details></div></article>'''
doc="""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NoiseLab V3.1 完整版 / 程序化材质与特效</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0c1017;color:#f6f7f8;font:15px/1.68 "Microsoft YaHei",sans-serif}main{max-width:1600px;width:92%;margin:0 auto;padding:45px 0 68px}header{display:flex;align-items:baseline;justify-content:space-between;gap:10px;flex-wrap:wrap}header span,.mono,small{color:#85d3ce;font:600 12px/1.7 Consolas,"Microsoft YaHei",sans-serif;letter-spacing:.06em}
a{color:#9de9de;text-decoration:none}a:hover,summary:hover{color:#fff}h1{font-size:clamp(22px,3.5vw,44px);letter-spacing:.02em;line-height:1.32;margin:8px 0 14px}h2{margin:42px 0 18px;font-size:20px}p{color:#bdc6d3;margin:6px 0 14px}nav{display:flex;gap:12px 25px;flex-wrap:wrap;margin:10px 0 20px}
section{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px}video{display:block;width:100%;background:#171f2b;aspect-ratio:16/9;border-radius:6px}section div{min-width:0}section a{display:inline-block;margin:9px 0}.filter{display:flex;align-items:center;gap:9px;flex-wrap:wrap;background:#0c1017ee;padding:15px 0;position:sticky;top:0;z-index:1;border-top:1px solid #303c48}
input,button,select{font:inherit;color:#dae3ec;border:1px solid #3a4556;padding:8px 13px;border-radius:5px;background:#171f2b;max-width:100%}input{flex:1;min-width:165px}button{cursor:pointer}button[aria-pressed=true]{color:#0c161d;background:#97e0d2;border-color:#97e0d2}#results{font-variant-numeric:tabular-nums;text-align:right;min-width:80px}
#gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,242px),1fr));align-items:start;gap:17px}article{min-width:0;background:#161d27;border-radius:7px;overflow:hidden}
img{width:100%;height:auto;display:block;transition:transform .3s}a.tile{display:block;overflow:hidden}a.tile:hover img{transform:scale(1.035)}
.body{padding:15px 17px}h3{font-size:18px;margin:4px 0 12px;letter-spacing:.01em}.tag{font-size:12px;color:#a7b7c4;min-height:40px}details{border-top:1px solid #34404e;margin-top:13px;padding-top:9px;font-size:13px}
summary{cursor:pointer;color:#adbccc;padding:3px 0}b{color:#f3f5f7}
@media(max-width:740px){main{padding-top:20px}section{grid-template-columns:1fr}.filter{position:relative}button{padding:7px 9px}#gallery{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.body{padding:10px}h3{font-size:15px}.tag{min-height:0}}

#proof,.proof-item,#records{scroll-margin-top:20px}
.proof-title{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:0 20px;margin:30px 0 14px;padding-top:20px;border-top:1px solid #34404e}
.proof-title h2,.proof-title p{margin:0}
.proofs{grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}
.proof-item{background:#151d29;border:1px solid #2d394b;border-radius:9px;overflow:hidden}
.proof-item video{aspect-ratio:1280/854;object-fit:contain;border-radius:0;background:#0e1420}
.proof-item .body{padding:16px 21px 18px}
.proof-item h3{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:0 0 6px}
.proof-item .body p{margin:4px 0 12px}
.proof-item .body a{margin:0;font-size:14px}
.stops{display:flex;gap:7px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
.stops button{font-size:13px;line-height:1.6;padding:5px 10px;border-radius:5px;background:#222f40}
.stops button:hover,.stops button:focus-visible{border-color:#92dacc;color:#bef8ea}
.stops button[aria-pressed=true]{background:#9de9de;color:#121a22}
.proofjump{display:inline-block;padding:6px 0;font-size:14px}
#records{margin:20px 0 28px;padding:12px 18px;border:1px solid #34404e;border-radius:7px}
#records summary{color:#a8e6de}#records p{margin:14px 0 5px}#records a{white-space:nowrap;display:inline-block;margin-right:17px;line-height:2.1}
@media(max-width:830px){.proofs{grid-template-columns:1fr}.proof-item .body{padding:14px}.proof-title{gap:5px}.proof-title p{font-size:14px}.filter{position:relative}}
</style>
<main><header><div><span>NOISELAB　 /　 BLENDER 5.2　 ·　 V3.1 完整版</span>
<h1>程序化材质与特效</h1></div><small>16 个核心模块　/　140 套可编辑资产</small></header>
<nav><a href="#proof">实渲对照 ↓</a><a href="01_Noise.blend">噪波节点组 ↗</a><a href="01_Noise.png">模块预览</a><a href="使用说明.md">使用说明</a><a href="QA/Pause_001.mp4">▷ 001 暂停与恢复</a><a href="#records">验收数据与源码 ↓</a><a href="#browse">查看全部材质 ↓</a></nav>

<section>"""
for key,frame,title in [('001','048','黑曜石熔解'),('005','120','山行 · 水墨洇染'),('009','080','赛璐璐火焰')]:
    doc+=f'<div><video controls playsinline preload="none" poster="Keyframes/{key}_{frame}.png" src="Movies/Shot_{key}.mp4"></video><a href="Shot_{key}.blend">{key}　{title}　·　镜头工程 ↗</a></div>'
doc+='''</section>
<div class="proof-title" id="proof"><h2>实渲对照</h2><p>左侧 0.5 倍，右侧 2 倍。点下方按钮可暂停在指定帧。</p></div>
<section class="proofs" aria-label="双档实渲对照">'''
for no,stem,name,desc,project,steps in [
    ('010','010_Hold','网点冲击 · 峰值停帧','左侧在第 62 帧回弹，右侧保持到第 64 帧，下一帧回弹。','C',[(f'第 {f} 帧',f-60+.5) for f in range(60,66)]),
    ('012','012_Loop','星环脉冲 · 周期','第 16 帧相位分别为 90° 和 22.5°。后半段对齐两档接缝，金色三角跟随同一光点。','D',[('第 16 帧',1.93),('接缝前',6.45),('接缝 · 61 / 241 帧',6.78),('接缝后',7.12)])]:
    jumps=''.join(f'<button type="button" data-time="{tm}" aria-controls="movie-{no}" aria-pressed="false">{label}</button>' for label,tm in steps)
    doc+=f'''<div class="proof-item" id="proof-{no}">
    <video id="movie-{no}" controls playsinline preload="metadata" aria-label="{no} {name}双档对照" poster="TimingProof/{stem}.jpg" src="TimingProof/{stem}.mp4"></video>
    <div class="body"><h3><span class="mono">{no}</span>{name}</h3>
    <p>{desc}</p><div class="stops">{jumps}</div>
    <a href="TimingProof/{stem}.mp4">单独播放 ↗</a>　<a href="{project}.blend">打开 {project}.blend ↗</a>　<a href="TimingProof/实渲对照.md">对照说明</a>
    </div></div>'''
doc+='''</section>
<details id="records"><summary>验收数据与源码</summary>
<p>010 和 012 双档对照</p>
<a href="TimingProof/实渲对照.md">实渲记录</a><a href="TimingProof/measurements.json">逐帧数据</a><a href="TimingProof/pixel_check.json">像素检查</a><a href="TimingProof/render.py">渲染源码</a><a href="TimingProof/encode.py">编码源码</a>
<p>全库复测</p>
<a href="QA/验收记录.md">验收记录</a><a href="QA/embers.json">火星计数</a><a href="QA/timing.json">节奏与循环</a><a href="QA/audit_v31.json">参数检查</a><a href="QA/verified.json">140 组场值</a><a href="source/README.md">源码与重建说明</a><a href="source/rebuild.py">重建脚本</a><a href="QA/SHA256SUMS.txt">文件校验清单</a>
</details><h2>分类工程与动效合集</h2><nav>'''
for family in sorted(set(r[1] for r in rows)):
    k=family[0]
    doc+=f'<span><a href="{k}.blend">{family} ↗</a>　<a href="Movies/Reel_{k}.mp4">▷ 合集</a></span>'
doc+='</nav><p>缩略图均由 Blender 渲染。点击图片可查看单张，展开下方说明可核对节点和操作参数。</p><div class="filter" id="browse">'
for key in ['全部','A 实体','B 环境','C 艺术','D 幻想']:
    doc+=f'<button data-filter="{key[0]}" aria-pressed="{str(key=="全部").lower()}">{key}</button>'
doc+='<select id="category" aria-label="小类"><option value="">全部小类</option>'+''.join(f'<option>{kind}</option>' for kind in categories)+'</select>'
doc+='<input id="term" type="search" aria-label="搜索" placeholder="搜索编号、材质、模块或动作"><output id="results" aria-live="polite">140 / 140</output></div><div id="gallery">'
doc+=''.join(item(r) for r in rows)
doc+='''</div><p hidden id="empty">找不到符合条件的组合。请更换关键词或类别。</p></main>
<script>
const rows=[...document.querySelectorAll('article')],buttons=[...document.querySelectorAll('button[data-filter]')],term=document.querySelector('#term'),cat=document.querySelector('#category');
let selected='全';
const records=document.querySelector('#records');
function reveal(){if(location.hash==='#records')records.open=true}
addEventListener('hashchange',reveal);reveal();
document.querySelector('a[href="#records"]').addEventListener('click',()=>records.open=true);
document.querySelectorAll('.proof-item').forEach(panel=>{
 const player=panel.querySelector('video'), keys=panel.querySelectorAll('button');
 const clear=()=>keys.forEach(key=>key.setAttribute('aria-pressed','false'));
 player.addEventListener('play',clear);
 player.addEventListener('timeupdate',()=>keys.forEach(key=>{
   if(Math.abs(player.currentTime-Number(key.dataset.time))>.07)key.setAttribute('aria-pressed','false');
 }));
 keys.forEach(key=>key.addEventListener('click',()=>{
    document.querySelectorAll('video').forEach(v=>v.pause());
    const seek=()=>{player.currentTime=Number(key.dataset.time);clear();key.setAttribute('aria-pressed','true')};
    if(player.readyState>=1)seek();else{player.addEventListener('loadedmetadata',seek,{once:true});player.load()}
 }));
});
function update(){
 const words=term.value.toLowerCase().trim().split(/ +/);
 let n=0;
 rows.forEach(el=>{el.hidden=!(selected==='全'||el.dataset.key===selected)||!!(cat.value&&cat.value!==el.dataset.class)||!words.every(t=>el.dataset.q.toLowerCase().includes(t));if(!el.hidden)n++});
 buttons.forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.filter===selected)));
 document.querySelector('#results').textContent=n+' / 140';
 document.querySelector('#empty').hidden=!!n;
}
buttons.forEach(b=>b.onclick=()=>{selected=b.dataset.filter;cat.value='';update()});cat.onchange=()=>{selected=cat.value?cat.value[0]:'全';update()};term.oninput=update;
document.addEventListener('play',ev=>document.querySelectorAll('video').forEach(v=>{if(v!==ev.target)v.pause()}),true);
</script></html>'''
(out/'index.html').write_text(doc,encoding='utf8')

