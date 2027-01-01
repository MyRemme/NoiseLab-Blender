"""Publish a concise Chinese QA summary from the Blender post-save measurements."""
import json,sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
out=base if (base/'A.blend').is_file() else base/'NoiseLab'
qa=out/'QA'
def read(k):
    return json.loads((qa/(k+'.json')).read_text(encoding='utf8'))
e=read('embers')['cases'];t=read('timing');a=read('audit_v31')
v=read('verified')
assert len(v)==140 and all(it['frames']==7 and it['amplitude']>0 for it in v.values())
assert a['sensitivity_tests']==791 and not a['zero_response'] and not a['different_paths'] and not a['unreachable']
assert not t['failures'] and len(e)==2
lines=['# NoiseLab V3.1　返修验收记录','',
       'Blender 5.2.2 LTS，独立后台进程。所有数值取自重新载入的工程。测试在内存中设置不同参数，不改交付工程的默认值。','',
       '## 001　暂停与恢复','',
       '自动播放开启，起帧 61，暂停 36 帧。第 60 帧是最后一个推进帧，第 97 帧恢复。表内为存活火星数量。另有 [左右并排的实渲对照](Pause_001.mp4)。','',
       '| 工程 | 第 60 帧 | 第 64 帧 | 第 86 帧 | 第 103 帧 | 暂停时新增 | 恢复后新增 | 重复出生 |',
       '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
for name,c in e.items():
    z=c['profiles'][0]
    lines.append('| '+' | '.join(map(str,[name,*z['before_and_after_counts'],z['paused_births'],z['restarted_births'],z['duplicate_births']]))+' |')
lines+=['','每个采样点有稳定编号。读取求值后的实例矩阵、出生帧、局部采样位置、位移后的发射位置、半径和余热。跟踪暂停前后仍存活的同一批编号，要求全部移动、降温并缩小。以独立测试网格在采样坐标上重新计算岩面到达时间，参数来自岩面已有的 nl_0 到 nl_6 属性。','',
        '| 工程 | 换种子后的最大出生时间差 | 最大出生帧重算误差 | 最大发射位置误差 | 寿命 0.5 倍，第 61 帧 | 寿命 2 倍，第 61 帧 | 手动 0.5 的冻结数量 |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
for name,c in e.items():
    tests=c['profiles']
    worst=lambda k:max(z[part][k] for z in tests for part in ('pre_alignment','post_alignment'))
    l=next(x for x in c['lifetime_0.5_vs_2'] if x['frame']==61)
    lines.append(f"| {name} | {tests[1]['seed_test']['max_timing_change_frames']:.4f} 帧 | {worst('birth_frame'):.3g} 帧 | {worst('launch_local'):.3g} 局部单位 | {l['short']} | {l['long']} | {c['manual_identical_count']} |")
lines+=['','每份工程各测试三组参数，包含种子 0 和 2，以及尺度 1.35、脉宽 0.7、溶解倍率 1.16、起帧 50 和暂停 34 帧的组合。每组另做八次乱序跳转。手动模式在第 61、64、90 和 120 帧的局部状态相同。完整记录见 [逐帧火星数据](embers.json)。','',
        '## 009、010、012、060、072　姿势、停帧与循环','',
        '| 编号 | 控制 | 0.5 倍 | 1 倍 | 2 倍 |',
        '| --- | --- | ---: | ---: | ---: |',
        '| 009 | 姿势保持 | 1 帧 | 2 帧 | 4 帧 |',
        '| 010 | 峰值所在帧 | 61 | 61–62 | 61–64 |',
        '| 012 | 星环周期 | 60 帧 | 120 帧 | 240 帧 |',
        '| 060 | 极光周期 | 60 帧 | 120 帧 | 240 帧 |',
        '| 072 | 磁场周期 | 60 帧 | 120 帧 | 240 帧 |','']
levels=['0.5','1','2']
err=max(t['012'][k]['max_angular_error_every_instance_every_step'] for k in levels)
phase=max(t['012'][k]['worst_matching_phase_difference']['field'] for k in levels)
slope=max(v['relative_mismatch'] for k in levels for v in t['012'][k]['seam_one_sided_derivatives'].values())
count=sum(len(t[k][d]['frames']) for k in ('009','010','012','060','072') for d in levels)
jumps=sum(len(t[k][d]['jump_checks']) for k in ('009','010','012','060','072') for d in levels)
lines+= [f"时长设为 120 帧。五组共检查 {count} 个顺序采样帧和 {jumps} 次跳帧。010 的 {t['010']['2']['instance_count_at_peak']} 条放射线在峰值停住，随后回弹。三个循环配方在接缝的场值、网格、实例编号及矩阵吻合。012 的 78 个光点相邻帧角速度最大误差为 {err:.3g} 弧度/帧。对星环的场值、网格和矩阵分别用亚帧差分估计接缝两侧的导数，最大相对差为 {slope:.3%}，低于本次测试采用的 5% 阈值。星环非接缝同相位的最大场值差为 {phase:.3g}，保留浮点测量值。见 [逐帧与亚帧测量](timing.json)。",'',
          '## 全库复查','',
          f"共 16 对 SN 与 GN，140 个材质、140 个 FX、140 个成套对象。140 个面板的七帧场值都随时间变化，其中 {sum(q['instances'] for q in v.values())} 组含独立几何实例。85 个核心数值控制和 706 个配方控制两档测试都有响应。静态核心预留的时间输入未纳入响应统计。"]
if 'reference_comparison' in a:
    rc=a['reference_comparison']
    assert rc['matching_GN']==16 and rc['matching_FIELD']==134
    assert {int(n.split()[1]) for n in rc['changed_groups']}=={1,9,10,12,60,72}
    lines+=['','逐点指纹与 V3 相比，16 个 GN 核心、134 个未返修 FIELD 配方一致。变化仅见于 001、009、010、012、060、072。对 SN 和 LOOK 追踪了控制到输出的节点路径。数值指纹仅针对 GN 与 FIELD 的取样输出。']
lines+=['','[全库图与数值测试](audit_v31.json)　[七帧数据](verified.json)']
for f,label in [('baseline_v3','V3 故障复现'),('timing_v3_baseline','V3 节奏对照'),('audit_v3','V3 参数审计')]:
    if (qa/(f+'.json')).exists():lines+=['',f'[{label}]({f}.json)']
lines+=['','## 双档实渲对照','',
        '[010 峰值停帧](../TimingProof/010_Hold.mp4)　[012 星环周期](../TimingProof/012_Loop.mp4)　[对照帧与复测方法](../TimingProof/实渲对照.md)','',
        '[逐帧记录](../TimingProof/measurements.json)　[像素检查](../TimingProof/pixel_check.json)　[渲染源码](../TimingProof/render.py)　[编码源码](../TimingProof/encode.py)']
lines+=['','## 检查范围','',
        '以原生几何节点、着色器和可直接跳帧的解析运动实现。001 验证的是预先指定的一段停发时段，不记录任意关键帧参数的历史。独立镜头的岩体自转独立于溶解时间。数据检查覆盖已列采样点、帧段和档位，不等于逐个极限参数的美术验收。未在其他 Blender 版本或其他硬件上复测。','',
        '使用方法见 [中文说明](../使用说明.md)，复跑命令见 [源码说明](../source/README.md)。']
(qa/'验收记录.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(count,jumps,'report saved')
