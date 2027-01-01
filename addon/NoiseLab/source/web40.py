"""Generate NoiseLab 4.0.2's self-contained offline gallery. Requires Python 3.9+ only.

Run python source/web40.py after adding the .blend libraries, previews and movies.
All CSS and JS are embedded, and local resources use paths relative to index.html.
"""
from pathlib import Path
from collections import Counter
import html
import json

BASE = Path(__file__).resolve().parents[1]


def esc(value):
    return html.escape(str(value), quote=True)


def link(path, label):
    return f'<a href="{esc(path)}">{esc(label)}</a>'


def choices(pairs):
    return ''.join(f'<option value="{esc(k)}">{esc(v)}</option>' for k, v in pairs)


def card(row, aliases):
    n, family, category, mat, fx, numbers, modules, desc, controls, test = map(str, row[:10])
    code = family[0]
    label = f'{mat} · {fx}'
    tags = numbers.split('+')
    keywords = ' '.join([*map(str, row[1:10]), *(aliases.get(x, '') for x in tags)])
    if code in 'GH':
        keywords += ' NPR 非写实渲染'
    if int(n) > 140:
        keywords += ' 新增'
    jump = f'<a class="proofjump" href="#proof-{n}">双档实渲对照 ↗</a>' if n in ('010', '012') else ''
    badge = 'NPR' if code in 'GH' else '新增' if int(n) > 140 else ''
    flag = f'<span class="badge">{badge}</span>' if badge else ''
    return f'''<article id="asset-{n}" data-no="{n}" data-key="{code}" data-class="{esc(category)}" data-mod="{esc(numbers)}" data-q="{esc(keywords)}">
<a class="tile" href="Previews/{n}.png" target="_blank" rel="noopener" aria-label="放大 {n} {esc(label)}">
<img alt="{esc(label)}" width="512" height="512" loading="lazy" decoding="async" src="Previews/{n}.png">{flag}</a>
<div class="body"><div class="meta"><b>{n}</b>　{esc(category)}</div>
<h3>{esc(label)}</h3><div class="blocks">{esc(' + '.join(tags))}　{esc(modules)}</div>
{jump}<details><summary>制作与调节</summary>
<p>{esc(desc)}</p><p><b>控制</b>　{esc(controls)}</p><p><b>观察</b>　{esc(test)}</p>
<a href="{code}.blend">{esc(family)}　{code}.blend ↗</a></details></div></article>'''


def feature_strip(rows):
    npr = [r for r in rows if r[1][0] in 'GH']
    if not npr:
        return ''
    picks = [npr[i*len(npr)//6] for i in range(6)]
    tiles = ''.join(
        f'<a href="#asset-{n}" data-pick="{n}" title="{n}　{esc(mat)} · {esc(fx)}">'
        f'<img src="Previews/{n}.png" decoding="async" width="512" height="512" alt="{esc(mat)} · {esc(fx)}">'
        f'<span>{n}</span></a>'
        for n, _, _, mat, fx, *_ in picks)
    return '<div class="strip" aria-label="NPR 精选预设">'+tiles+'</div>'


def demo_links(base):
    options = [('Previews/Demo_NPR.png', '同一模型的 6 种 NPR 效果 ↗'),
               ('Demo_NPR.blend', '打开对照工程 ↗')]
    found = ''.join(link(k,v) for k,v in options if (base/k).is_file())
    return f'<p class="links">{found}</p>' if found else ''


def module_guide(modules, rows):
    uses = Counter(code for row in rows for code in row[5].split('+'))
    items = []
    for n, name, alias, note, controls, *_ in modules:
        items.append(f'''<div class="module">
<h3><span>{esc(n)}</span>　{esc(name)}</h3>
<p>{esc(alias)}　{esc(note)}</p><p>调节　{esc(controls)}</p>
<button data-module="{esc(n)}">查看关联预设　{uses[n]} ↗</button></div>''')
    return f'''<details id="noise"><summary>16 组噪波　/　查看功能、参数与关联预设</summary>
<p>每个模块提供着色器节点组 SN 和几何节点组 GN 两种版本。选择下方模块可筛选出调用它的所有预设。</p>
<div class="links"><a href="01_Noise.blend">打开噪波工程 ↗</a><a href="01_Noise.png">查看 16 组预览 ↗</a></div>
<div class="modules">{''.join(items)}</div></details>'''


def movies(base, families):
    entries = []
    for key, frame, name in [('001', '048', '黑曜石熔解'), ('005', '120', '山行 · 水墨洇染'),
                             ('009', '080', '火焰爆燃'), ('001', None, '火星暂停与恢复')]:
        movie = f'Movies/Shot_{key}.mp4' if frame else 'QA/Pause_001.mp4'
        poster = f'Keyframes/{key}_{frame or "080"}.png'
        project = f'Shot_{key}.blend'
        entries.append(
            f'<div class="shot"><video controls playsinline preload="none" aria-label="{key} {name}" '
            f'poster="{poster}" src="{movie}"></video><h3>{key}　{name}</h3>'
            f'{link(project, "镜头工程 ↗")}　{link(movie, "单独播放 ↗")}</div>')
    reels = []
    for family in families:
        k = family[0]
        url = f'Movies/Reel_{k}.mp4'
        atlas = f'Previews/Atlas_{k}.png'
        poster = f' poster="{atlas}"' if (base/atlas).is_file() else ''
        graphic = f'<video controls playsinline preload="none" aria-label="{esc(family)}动效合集"{poster} src="{url}"></video>' if (base/url).is_file() else ''
        more = link(url, '动效合集 ↗') if graphic else f'<a href="#browse" data-show-family="{k}">筛选此大类 ↑</a>'
        if not graphic and poster:
            graphic = f'<a href="{atlas}"><img loading="lazy" decoding="async" src="{atlas}" alt="{esc(family)}图集"></a>'
        reels.append(f'<div class="shot">{graphic}<h3>{link(k+".blend",family+" ↗")}</h3>{more}</div>')
    return f'''<section id="movies">
<div class="heading"><h2>镜头与动画</h2><a href="#browse">返回预设 ↑</a></div>
<div class="movies">{''.join(entries)}</div>
<div class="heading"><h2>分类工程与动效合集</h2><span>点击分类名称可打开对应的 .blend 文件</span></div>
<div class="movies">{''.join(reels)}</div></section>'''


def proofs():
    entries = []
    for n, stem, title, desc, code, steps in [
        ('010', '010_Hold', '网点冲击 · 峰值停帧', '左侧在第 62 帧回弹。右侧保持到第 64 帧，第 65 帧回弹。', 'C',
         [(f'第 {f} 帧', f-60+.5) for f in range(60,66)]),
        ('012', '012_Loop', '星环脉冲 · 周期', '第 16 帧的相位分别为 90° 和 22.5°。后半段对齐两档接缝，金色三角跟随同一光点。', 'D',
         [('第 16 帧',1.93), ('接缝前',6.45), ('接缝 · 61 / 241 帧',6.78), ('接缝后',7.12)])]:
        stops = ''.join(f'<button type="button" data-time="{tm}" aria-controls="movie-{n}" aria-pressed="false">{s}</button>' for s,tm in steps)
        entries.append(f'''<div class="proof-item" id="proof-{n}">
<video id="movie-{n}" controls playsinline preload="metadata" aria-label="{n} {title}双档对照"
poster="TimingProof/{stem}.jpg" src="TimingProof/{stem}.mp4"></video>
<div class="body"><h3>{n}　{title}</h3><p>{desc}</p><div class="stops">{stops}</div>
<a href="TimingProof/{stem}.mp4">单独播放 ↗</a>　<a href="{code}.blend">打开 {code}.blend ↗</a>　<a href="TimingProof/实渲对照.md">对照说明</a></div></div>''')
    return f'''<section id="proof"><div class="heading"><h2>双档实渲对照</h2><a href="#browse">返回预设 ↑</a></div>
<p>左侧 0.5 倍，右侧 2 倍。点击下方按钮，暂停在指定帧。</p>
<div class="proofs">{''.join(entries)}</div></section>'''


def records(base):
    groups = [
        ('4.0.2 · 七套修正', [('QA/EF_402/README.md','复测说明'),('QA/EF_402/E_compare.jpg','五套材质对照'),('QA/EF_402/F_compare.jpg','焦外与扭摆对照'),('QA/EF_402/167_frames.png','167 蜜脾'),('QA/EF_402/170_frames.png','170 流挂'),('QA/EF_402/188_frames.png','188 拉焦'),('QA/EF_402/203_frames.png','203 扭摆')]),
        ('4.0.1 · NPR 对照', [('QA/NPR_401/211_compare.png','211 月盘实渲'),('QA/NPR_401/247_compare.png','247 粉彩实渲'),('QA/NPR_401/211_frames.png','211 动画逐帧'),('QA/NPR_401/247_frames.png','247 动画逐帧'),('QA/NPR_401/211_sweep.png','211 多档测试'),('QA/NPR_401/247_sweep.png','247 多档测试'),('QA/NPR_401/README.md','复测说明')]),
        ('V4.0 新增预设', [('QA/验收记录_40.md', '4.0 验收记录'), ('QA/controls_40.json', '新增预设参数检查'),
                           ('source/catalog.json', '完整预设目录'), ('source/extra_ef.py', '地表、造物与流体配方'),
                           ('source/extra_npr.py', 'NPR 配方'), ('source/web40.py', '离线目录生成脚本')]),
        ('010 与 012 实渲对照', [('TimingProof/实渲对照.md', '实渲记录'), ('TimingProof/measurements.json', '逐帧数据'),
                           ('TimingProof/pixel_check.json', '像素检查'), ('TimingProof/render.py', '渲染源码'),
                           ('TimingProof/encode.py', '编码源码')]),
        ('原 140 套复测', [('QA/验收记录.md', '验收记录'), ('QA/embers.json', '火星计数'), ('QA/timing.json', '节奏与循环'),
                          ('QA/audit_v31.json', '参数检查'), ('QA/verified.json', '140 组场值')]),
        ('源码与校验', [('source/README.md', '源码与重建说明'), ('source/rebuild.py', '重建脚本'),
                       ('QA/SHA256SUMS.txt', '文件校验清单')])]
    old = {k for _, links in groups for k, _ in links}
    for folder in ('QA', 'source'):
        for file in sorted((base/folder).glob('*')):
            rel = file.relative_to(base).as_posix()
            if not file.is_file() or rel in old:
                continue
            if folder=='QA' and file.suffix.lower() in {'.md','.txt','.json','.csv'} and not any(v in rel.lower() for v in ('v3','baseline','实测日志')):
                groups[0][1].append((rel, file.name))
            if folder=='source' and ('40' in rel or 'npr' in rel) and file.suffix in {'.md','.py'}:
                groups[0][1].append((rel, file.name))
    body = ''
    for name, links in groups:
        joined = ''.join(link(k,v) for k,v in links if k=='QA/SHA256SUMS.txt' or (base/k).is_file())
        if joined:
            body += f'<h3>{name}</h3><div class="links">{joined}</div>'
    return '<details id="records"><summary>验收数据与源码</summary>'+body+'</details>'

CSS = """
:root{color-scheme:dark;--bg:#0a1013;--ink:#f6f8f3;--mint:#d0ff57;--link:#a6e2d8;--line:#304044;--soft:#a9bdc1;--panel:#121c20;--mono:Consolas,'Microsoft YaHei',sans-serif}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{background:var(--bg);margin:0;color:var(--ink);font:15px/1.62 'Microsoft YaHei','PingFang SC',system-ui,sans-serif}
main{max-width:1790px;width:93%;margin:auto;padding-bottom:55px}
a{color:var(--link);text-decoration:none}
a:hover,summary:hover{color:var(--mint)}
a:focus-visible,button:focus-visible,input:focus-visible,summary:focus-visible,select:focus-visible{outline:2px solid var(--mint);outline-offset:3px}
nav,.links,.heading,.stops,header,.brand,.search,.choices,footer,.tools{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header,footer,.heading,.choices{justify-content:space-between}
header{padding:20px 0 17px;border-bottom:1px solid var(--line)}
.brand{font:bold 26px Arial,sans-serif;letter-spacing:-1.4px;color:var(--ink)}
.brand i{font-style:normal;color:var(--mint)}
.brand small{padding-left:8px;font:600 13px var(--mono);letter-spacing:1px;color:var(--soft)}
nav,.links{gap:8px 23px}
nav a{font-size:14px;color:#d7e3e1}
h1,h2,h3,p{margin:0}
h1{font-size:clamp(26px,3vw,49px);line-height:1.3;letter-spacing:.018em}
h2{font-size:23px}
h3{font-size:17px;line-height:1.5;margin:6px 0}
p{color:var(--soft);margin:7px 0 14px}
b{color:var(--ink)}
.hero{display:grid;grid-template-columns:1fr 1.3fr;align-items:center;gap:3%;padding:32px 0 27px}
.hero p{font-size:14px;margin:12px 0 0}
.hero strong{color:var(--ink);font:600 19px var(--mono)}
.strip{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px}
.strip a,.tile{position:relative;overflow:hidden;display:block;background:#1d292c}
.strip a:first-child{border-radius:9px 0 0 9px}
.strip a:last-child{border-radius:0 9px 9px 0}
img{display:block;width:100%;height:auto;object-fit:cover}
.strip img,.tile img{aspect-ratio:1}
.strip span,.badge{position:absolute;color:var(--ink);background:#0a1013dc;font:600 12px var(--mono);letter-spacing:1px;padding:4px 8px;border-radius:4px;bottom:7px;left:7px}
.badge{background:var(--mint);color:#0a1013;bottom:auto;top:12px;left:12px}
#browse{padding:12px 0 14px;position:sticky;top:0;z-index:3;background:#0a1013fa;border-block:1px solid var(--line);margin-bottom:17px}
input,select,button{font:inherit;line-height:1.5;color:var(--ink);border:1px solid #344449;border-radius:6px;background:#152126;max-width:100%;padding:8px 13px;min-height:40px}
button,summary,select{cursor:pointer}
button:hover,select:hover,input:hover{border-color:var(--link)}
button[aria-pressed=true]{color:#0a1013;background:var(--mint);border-color:var(--mint);font-weight:700}
button span{font:inherit;margin-left:10px;font-family:var(--mono);font-variant-numeric:tabular-nums}
#term{min-width:210px;flex:1;background:#0c1518}
#term::placeholder{color:#9db3b7}
#results{font:600 15px var(--mono);color:var(--link);white-space:nowrap;min-width:72px;text-align:right}
.search{margin-top:10px}
.sub{font-size:13px;color:var(--soft)}
#gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,246px),1fr));gap:17px;align-items:start}
#gallery.compact{grid-template-columns:repeat(auto-fill,minmax(min(100%,170px),1fr));gap:10px}
article,.proof-item{min-width:0;background:var(--panel);border-radius:9px;overflow:hidden}
article{scroll-margin-top:155px}
article:target{outline:2px solid var(--mint);outline-offset:3px}
.tile{cursor:zoom-in}
.body{padding:13px 16px 15px}
.meta{font:13px/1.6 var(--mono);color:var(--soft)}
.meta b{color:var(--mint);font-size:15px;letter-spacing:.05em}
.blocks{font-size:12px;line-height:1.65;min-height:39px;color:#9eb3b8;overflow-wrap:anywhere}
details{border-top:1px solid var(--line);margin-top:11px;padding-top:8px;font-size:14px}
summary{color:#d2e4e2}
details p{margin:8px 0}
.proofjump{display:inline-block;font-size:14px;margin-top:4px}
#gallery.compact .body{padding:9px}
#gallery.compact h3{font-size:14px}
#gallery.compact .blocks{display:none}
#gallery.compact .meta{font-size:11px}
#empty{padding:24px 0;text-align:center}
#empty button{margin-left:12px}
#more{display:block;margin:24px auto;padding:10px 28px}
section{border-top:1px solid var(--line);margin-top:36px}
section,.proof-item,#records,#page-top{scroll-margin-top:20px}
.heading{margin:22px 0 18px}
.heading span,.shot{font-size:14px;color:var(--soft)}
.movies,.proofs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px 16px}
.shot h3{margin-top:10px}
video,.shot img{display:block;width:100%;aspect-ratio:16/9;background:#131e22;border-radius:7px;object-fit:contain}
.proofs{grid-template-columns:repeat(2,minmax(0,1fr))}
.proof-item video{aspect-ratio:1280/854;border-radius:0}
.proof-item .body{padding:17px 21px 21px}
.stops{gap:6px;margin-bottom:12px}
.stops button{font-size:13px;padding:5px 10px;min-height:33px}
#records,#noise{margin-top:29px;padding:18px;border:1px solid var(--line);border-radius:8px;scroll-margin-top:20px}
#records summary,#noise summary{font-size:17px}
.modules{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,272px),1fr));gap:12px;margin-top:17px}
.module{padding:15px;background:var(--panel);border-radius:7px;display:flex;flex-direction:column}
.module p{margin:4px 0 9px}
.module h3 span{color:var(--mint);font-family:var(--mono)}
.module button{margin-top:auto;align-self:start}
#records h3{font-size:14px;margin-top:21px}
footer{margin-top:32px;color:var(--soft)}
dialog{color:var(--ink);background:var(--panel);border:1px solid #435459;padding:0;width:min(90vw,630px);max-height:94dvh;border-radius:11px}
dialog::backdrop{background:#020809dc}
dialog .tools{padding:9px 13px;justify-content:space-between}
dialog .tools button{font-size:14px;min-height:34px;padding:5px 10px}
dialog img{background:#0d1418;object-fit:contain;width:100%;max-height:57vh}
dialog h3{margin-top:1px}
dialog p{margin-bottom:0}
@media(prefers-reduced-motion:no-preference){
.tile img,.strip img{transition:transform .22s ease}
.tile:hover img,.strip a:hover img{transform:scale(1.045)}}
@media(max-width:1250px){.hero{grid-template-columns:1fr 1.22fr}.hero p{font-size:13px}.hero strong{font-size:16px}.sub{display:none}}
@media(max-width:1050px){.hero{display:block;padding:20px 0}.strip{margin-top:17px}.movies{grid-template-columns:repeat(2,minmax(0,1fr))}#browse{position:static}article{scroll-margin-top:12px}#term{flex-basis:100%}.proofs{grid-template-columns:1fr}header{padding-top:15px}}
@media(max-width:690px){#gallery,#gallery.compact{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.heading{margin:15px 0 12px}button,select,input{font-size:13px;padding:7px 9px}select{flex:1;min-width:120px}.body{padding:9px}article h3{font-size:14px}.meta,.blocks{font-size:11px}.badge{top:7px;left:6px}.search,.choices,.tools{gap:6px}nav{gap:6px 14px}nav a{font-size:13px}.strip span{display:none}.strip{gap:3px}button span{margin-left:4px}.movies{grid-template-columns:1fr}#results{margin-left:auto}.hero p{max-width:31em}.proof-item .body{padding:12px}h2{font-size:20px}#gallery.compact .body{padding:8px}.proofs{gap:12px}footer{font-size:13px}}
@media(max-width:359px){#gallery{grid-template-columns:1fr}}
"""

SCRIPT = r"""
'use strict';
const q=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const articles=all('#gallery article'), term=q('#term'), family=q('#family'), cat=q('#category'), moduleChoice=q('#module'),
      filters=all('[data-filter]'), options=[...cat.options], more=q('#more'), results=q('#results');
const normalize=s=>String(s).normalize('NFKC').toLowerCase().trim();
const entries=articles.map(el=>({
  el, n:el.dataset.no, family:el.dataset.key, cat:el.dataset.class,
  key:normalize(el.dataset.q), mods:el.dataset.mod.split('+')
}));
let mode='all', matching=[], limit=32, previewAt=-1;
function inMode(letter){
  return mode==='all'||(mode==='new'&&'EFGH'.includes(letter))||(mode==='NPR'&&'GH'.includes(letter));
}
function restrict(){
  for(const op of family.options)op.disabled=op.hidden=!!op.value&&!inMode(op.value);
  if(family.selectedOptions[0]?.disabled)family.value='';
  for(const op of options)op.disabled=op.hidden=!!op.value&&(!inMode(op.value[0])||!!family.value&&family.value!==op.value[0]);
  if(cat.selectedOptions[0]?.disabled)cat.value='';
}
function isMatch(r,words){
  return inMode(r.family)&&(!family.value||r.family===family.value)&&(!cat.value||r.cat===cat.value)
    &&(!moduleChoice.value||r.mods.includes(moduleChoice.value))
    &&words.every(w=>/^#?\d{1,3}$/.test(w)?r.n===w.replace('#','').padStart(3,'0'):r.key.includes(w));
}
function render(){
  const shown=new Set(matching.slice(0,limit));
  entries.forEach(r=>r.el.hidden=!shown.has(r));
  results.textContent=matching.length+' / '+entries.length;
  q('#empty').hidden=matching.length!==0;
  more.hidden=matching.length<=limit;
  more.textContent='再显示 '+Math.max(0,Math.min(matching.length-limit,32))+' 套　·　已显示 '+shown.size+' 套';
  q('#showAll').hidden=more.hidden;
  filters.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter===mode)));
}
function update(){
  restrict();
  const words=normalize(term.value).split(/\s+/).filter(Boolean);
  matching=entries.filter(r=>isMatch(r,words));limit=32;render();
}
function reset(next='all'){
  mode=next;term.value='';family.value='';cat.value='';moduleChoice.value='';update();
}
function goTop(){q('#browse').scrollIntoView({block:'start'})}
function reveal(){
  if(location.hash==='#records')q('#records').open=true;
  if(location.hash==='#noise')q('#noise').open=true;
  if(location.hash==='#npr'){reset('NPR');goTop()}
  if(location.hash==='#new'){reset('new');goTop()}
  if(location.hash.startsWith('#asset-')){
    const r=entries.find(row=>'#asset-'+row.n===location.hash);
    if(r){reset('all');term.value=r.n;update();r.el.querySelector('details').open=true;goTop()}
  }
}
filters.forEach(b=>b.onclick=()=>{reset(b.dataset.filter);goTop()});
family.onchange=()=>{cat.value='';update();goTop()};
cat.onchange=moduleChoice.onchange=()=>{update();goTop()};
term.oninput=()=>{update();if(q('#browse').getBoundingClientRect().top<0)goTop()};
term.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();goTop()}});
q('#clear').onclick=q('#retry').onclick=()=>{reset();goTop()};
q('#showAll').onclick=()=>{limit=entries.length;render()};
more.onclick=()=>{const first=matching[limit];limit+=32;render();if(first)first.el.querySelector('a').focus({preventScroll:true})};
q('#compact').onclick=e=>{
  const dense=q('#gallery').classList.toggle('compact');
  e.currentTarget.setAttribute('aria-pressed',String(dense));goTop();
};
q('#records-link').addEventListener('click',()=>q('#records').open=true);
q('#noise-link').addEventListener('click',()=>q('#noise').open=true);
all('[data-module]').forEach(b=>b.onclick=()=>{reset();moduleChoice.value=b.dataset.module;update();goTop()});
all('[data-show-family]').forEach(a=>a.onclick=()=>{reset();family.value=a.dataset.showFamily;update();goTop()});
all('[data-pick]').forEach(a=>a.addEventListener('click',e=>{
  if(a.hash===location.hash){e.preventDefault();reveal()}
}));
addEventListener('hashchange',reveal);
update();reveal();

const modal=q('#preview'), userTitle=q('#preview-title'), large=q('#preview-photo');
function show(index){
  previewAt=(index+matching.length)%matching.length;
  const card=matching[previewAt].el, photo=card.querySelector('img');
  large.src=photo.getAttribute('src');large.alt=photo.alt;
  userTitle.textContent=card.dataset.no+'　'+photo.alt;
  q('#original').href=large.src;
  q('#preview-notes').textContent=card.querySelector('details p').textContent;
  q('#step').textContent=(previewAt+1)+' / '+matching.length;
  q('#prev').disabled=q('#next').disabled=matching.length<2;
  if(!modal.open)modal.showModal();
}
q('#gallery').addEventListener('click',e=>{
  const tile=e.target.closest('a.tile');
  if(!tile||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||!modal.showModal)return;
  const i=matching.findIndex(r=>r.el===tile.closest('article'));
  if(i>=0){e.preventDefault();show(i)}
});
q('#prev').onclick=()=>show(previewAt-1);
q('#next').onclick=()=>show(previewAt+1);
q('#close').onclick=()=>modal.close();
modal.addEventListener('keydown',e=>{
  if(e.key==='ArrowLeft')show(previewAt-1);
  if(e.key==='ArrowRight')show(previewAt+1);
});
modal.onclick=e=>{if(e.target===modal)modal.close()};
all('.proof-item').forEach(panel=>{
  const player=panel.querySelector('video'),keys=[...panel.querySelectorAll('[data-time]')];
  const clear=()=>keys.forEach(k=>k.setAttribute('aria-pressed','false'));
  player.addEventListener('play',clear);
  player.addEventListener('timeupdate',()=>keys.forEach(k=>{
    if(Math.abs(player.currentTime-Number(k.dataset.time))>.07)k.setAttribute('aria-pressed','false');
  }));
  keys.forEach(key=>key.addEventListener('click',()=>{
    all('video').forEach(v=>v.pause());
    const seek=()=>{player.currentTime=Number(key.dataset.time);clear();key.setAttribute('aria-pressed','true')};
    if(player.readyState>=1)seek();
    else{player.addEventListener('loadedmetadata',seek,{once:true});player.load()}
  }));
});
document.addEventListener('play',e=>all('video').forEach(v=>{if(v!==e.target)v.pause()}),true);
"""


def build(base=BASE):
    base = Path(base)
    library = json.loads((base/'source'/'catalog.json').read_text(encoding='utf8'))
    rows = sorted(library['rows'], key=lambda row:int(row[0]))
    modules = library['modules']
    numbers = [row[0] for row in rows]
    if numbers != [f'{i:03}' for i in range(1, len(rows)+1)]:
        raise ValueError('目录含有缺号、重复编号或非三位编号')
    groups = Counter(r[1] for r in rows)
    families = sorted(groups)
    categories = Counter(r[2] for r in rows)
    npr_count = sum(groups[f] for f in families if f[0] in 'GH')
    added_count = sum(int(n) > 140 for n in numbers)
    aliases = {str(m[0]):m[2] for m in modules}
    group_options = choices((f[0],f'{f}　{groups[f]}') for f in families)
    cat_options = choices((c,f'{c}　{categories[c]}') for c in sorted(categories))
    module_options = choices((n,f'{n} {name} · {alias}') for n,name,alias,*_ in modules)
    cards = '\n'.join(card(r,aliases) for r in rows)
    total = len(rows)
    native = len(modules)*2+total*3
    if total == 268:
        assert len(families)==8 and npr_count==64 and len(modules)==16
    page = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NoiseLab 4.0.2　/　{total} 套程序化材质与特效</title>
<style>{CSS}</style></head>
<body><main id="page-top">
<header>
<a class="brand" href="#page-top">
<svg width="37" height="32" viewBox="0 0 37 32" fill="none" stroke="#d0ff57" stroke-width="3.2" aria-hidden="true"><path d="M1 9 C13 23 23 -5 36 9 M1 16 C13 30 23 2 36 16 M1 23 C13 37 23 9 36 23"/></svg>
<span>Noise<i>Lab</i></span><small>4.0.2　/　BLENDER</small></a>
<nav aria-label="预览导航"><a href="#browse">预设库</a><a href="#movies">分类工程与视频</a>
<a href="#proof">实渲对照</a><a href="#noise" id="noise-link">噪波模块</a><a href="01_Noise.blend">噪波工程 ↗</a>
<a href="使用说明.md">使用说明</a><a href="#records" id="records-link">验收与源码</a></nav></header>
<div class="hero"><div>
<h1>程序化材质与特效</h1>
<p><strong>{total}</strong> 套预设　·　<strong>{len(modules)}</strong> 组双版本噪波　·　<strong>{native}</strong> 个原生资产</p>
<p>新增 <b>{npr_count} 套 NPR</b> 非写实渲染预设，涵盖卡通光影、笔触与版画。</p>
{demo_links(base)}
</div>{feature_strip(rows)}</div>
<div id="catalog"><div id="browse" role="search" aria-label="筛选预设">
<div class="choices">
<div class="tools"><button type="button" data-filter="all" aria-pressed="true">全部<span>{total}</span></button>
<button type="button" id="new" data-filter="new" aria-pressed="false">本次新增<span>{added_count}</span></button>
<button type="button" id="npr" data-filter="NPR" aria-pressed="false">NPR 专区<span>{npr_count}</span></button>
<span class="sub">点击图片放大，用 ← → 切换预设。</span></div>
<div class="tools"><button id="compact" aria-pressed="false">紧凑视图</button>
<button id="clear">清空筛选</button><output id="results" aria-live="polite">{total} / {total}</output></div></div>
<div class="search"><input id="term" type="search" aria-label="搜索" placeholder="输入编号、名称、模块或动作，空格组合搜索" autocomplete="off">
<select id="family" aria-label="大类"><option value="">全部大类</option>{group_options}</select>
<select id="category" aria-label="小类"><option value="">全部小类</option>{cat_options}</select>
<select id="module" aria-label="核心噪波模块"><option value="">全部噪波模块</option>{module_options}</select></div></div>
<noscript><p>请启用 JavaScript 以使用搜索、筛选、放大和对照定位。下方仍可浏览全库与视频。</p></noscript>
<div id="gallery">{cards}</div>
<p hidden id="empty">没有匹配项，请换用其他条件。<button id="retry">查看全部</button></p>
<div class="tools"><button hidden id="more">显示更多</button><button hidden id="showAll">一次显示全部结果</button></div></div>
{module_guide(modules,rows)}{movies(base,families)}{proofs()}{records(base)}
<footer><span>NoiseLab 4.0.2　/　{len(families)} 个大类　·　{len(categories)} 个小类</span>
<div class="links"><a href="QA/Pause_001.mp4">001 暂停与恢复 ↗</a><a href="#page-top">回到顶部 ↑</a></div></footer>
</main>
<dialog id="preview" aria-labelledby="preview-title">
<div class="tools"><button id="prev" aria-label="上一个预设">←</button><span id="step"></span><button id="next" aria-label="下一个预设">→</button>
<a id="original" target="_blank" rel="noopener">打开原图 ↗</a><button id="close">关闭</button></div>
<img id="preview-photo" alt=""><div class="body"><h3 id="preview-title"></h3><p id="preview-notes"></p></div>
</dialog>
<script>{SCRIPT}</script></body></html>'''
    (base/'index.html').write_text(page, encoding='utf8')
    print(f'NoiseLab 4.0.2 · {total} presets · {npr_count} NPR · {native} assets · {page.count("<video ")} videos')


if __name__=='__main__':
    build()

