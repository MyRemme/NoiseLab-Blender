"""Geometry Nodes embers for 001. Deterministic, random-access ballistic motion."""
import bpy
import core as C
from core import (F, node, inp, outp, tag, setin, vec, plus, vo, vs, shift,
                  sat, smooth, hashv, sin, cos, mini, maxi, TAU)


def _emissive():
    mat=bpy.data.materials.new('001  ·  余烬 / 黑体冷却')
    mat.use_nodes=True
    mat.diffuse_color=(1,.24,.02,1)
    tree=mat.node_tree
    tree.nodes.clear()
    C.use(tree)
    age=F(node('ShaderNodeAttribute',attribute_name='NL_ember_heat',attribute_type='INSTANCER',lab='剩余热量').outputs['Fac'])
    n=node('ShaderNodeValToRGB',{0:age},'焰白 → 橙红 → 暗烬')
    ramp=n.color_ramp
    ramp.elements[0].color=(.32,.003,.0003,1)
    ramp.elements[1].color=(1,.86,.43,1)
    for u,rgba in ((.24,(.84,.041,.001,1)),(.57,(1,.186,.008,1)),(.85,(1,.52,.081,1))):
        ramp.elements.new(u).color=rgba
    light=node('ShaderNodeEmission',{'Color':n.outputs[0],'Strength':age*(6+age*8)},'热量衰减')
    node('ShaderNodeOutputMaterial',{'Surface':light.outputs[0]})
    C.layout(tree)
    return mat


def _store(geo,key,kind,value):
    return node('GeometryNodeStoreNamedAttribute',
                {'Geometry':geo,'Name':key,'Value':value},key,
                data_type=kind,domain='POINT').outputs[0]


def _read(key,kind):
    return node('GeometryNodeInputNamedAttribute',{'Name':key},key,data_type=kind).outputs[0]


def ports():
    inp('暂停起帧',61,1,100000,'自动播放时，第一帧暂停。前沿取上一帧状态。','NodeSocketInt')
    inp('暂停帧数',0,0,100000,'默认 0。停发期间旧火星仍飞行。设为 36 时，第 97 帧恢复。','NodeSocketInt')
    inp('采样密度',172,0,2200,'每平方米的出生候选数量')
    inp('初速',1,.02,4,'法向初速倍率')
    inp('重力',1.48,0,9.81,'局部负 Y 方向加速度')
    inp('侧风',.23,-2,2,'局部 X 方向漂移速度')

def clocks(g,frame):
    manual=F(g['手动进度'])
    duration=F(g['时长（帧）'])
    auto=F(g['自动播放'])
    # Frame P freezes the state at P-1. Count elapsed frames from frame 1.
    stop=tag(maxi(0,F(g['暂停起帧'])-2),'暂停前的最后一个有效时刻')
    hold=tag(F(g['暂停帧数'])*auto,'手动定位绕过排定的暂停')
    wall=tag(F(node('GeometryNodeSwitch',{'Switch':auto,'False':manual*duration,'True':maxi(frame-1,0)},input_type='FLOAT').outputs[0]),'弹道时钟 · 已过帧数')
    elapsed=wall-mini(hold,maxi(wall-stop,0))
    return tag(sat(elapsed/duration),'前沿时钟 · 已扣除暂停时间'),(wall,stop,hold,duration)

def attach(surface,geom,recipe,g,clocks):
    """Both FX 001 and the hero shot use this same modifier. All coordinates
    and emission times are sampled on the unmodified local surface."""
    old=C.T
    mat=_emissive()
    C.use(old)
    wall,stop,hold,duration=clocks
    dist=node('GeometryNodeDistributePointsOnFaces',{'Mesh':surface,'Density':g['采样密度'],'Seed':71},'稳定的表面采样',distribute_method='RANDOM')
    points=_store(dist.outputs['Points'],'NL_birth_position','FLOAT_VECTOR',node('GeometryNodeInputPosition').outputs[0])
    points=_store(points,'NL_birth_normal','FLOAT_VECTOR',dist.outputs['Normal'])
    points=_store(points,'NL_ember_id','INT',node('GeometryNodeInputIndex').outputs[0])
    points=node('GeometryNodeSetID',{'Geometry':points,'ID':_read('NL_ember_id','INT')},'稳定的出生点编号').outputs[0]
    pos=_read('NL_birth_position','FLOAT_VECTOR')
    normal=_read('NL_birth_normal','FLOAT_VECTOR')
    def arg(name):return F(g[name])
    def rng(seed):return hashv(shift(pos,seed,2.732*seed,-.75*seed))
    fields={'坐标':pos,'进度':0.}
    for pin in ('尺度','种子','脉宽','热度','溶解进度','火星寿命'):
        fields[pin]=g[pin]
    src=node('GeometryNodeGroup',fields,lab='同一岩面 · 静态到达时间图',node_tree=recipe)
    arrival=F(src.outputs['到达时刻'])
    crossing=tag(arrival/arg('溶解进度'),'出生时的前沿进度')
    natural=crossing*duration
    # Invert the front clock once per candidate. No re-emission at resume.
    birth=tag(natural+hold*(natural>stop),'真实出生时刻 · 暂停后的点顺延')
    age=tag(wall-birth,'火星年龄 · 单位帧')
    life=F(src.outputs['寿命帧数'])
    living=(1-(crossing>1))*(1-(age<0))*(age<life)
    points=node('GeometryNodeDeleteGeometry',{'Geometry':points,'Selection':1-living},'保留已出生且仍在燃烧的点',domain='POINT').outputs[0]
    seconds=age/24
    cooling=tag(1-sat(age/life),'归一化余热')
    heat=cooling*(.59+.40*rng(19))*arg('热度')
    # Evaluate the normal displacement at the actual crossing, not the current frame.
    fields['进度']=crossing
    at_birth=node('GeometryNodeGroup',fields,lab='出生帧岩面起伏',node_tree=recipe)
    origin=plus(pos,vs(normal,(F(at_birth.outputs['高度'])-.5)*arg('起伏')))
    initial=vs(normal,(.25+.59*rng(9))*arg('初速'))
    drift=vec(.34*(rng(12)-.5)+arg('侧风'),.21+.47*rng(24),.09+.16*rng(30))
    v=plus(initial,drift)
    phase=rng(34)*TAU
    wiggle=sin(phase+seconds*8)-sin(phase)
    grav=arg('重力')
    disp=shift(vs(v,seconds),.017*wiggle,-.5*grav*seconds*seconds,0)
    velocity=shift(v,.136*cos(phase+seconds*8),-grav*seconds,0)
    radius=tag((.0024+.0073*rng(11)**2)*(.16+.84*cooling),'余烬半径')
    stretch=1+.98*sat(vo('LENGTH',velocity))+.93*rng(3)
    for name,val in [('NL_arrival',arrival),('NL_birth_frame',birth+1),('NL_life_frames',life),('NL_age_frames',age),('NL_ember_heat',heat),('NL_radius',radius)]:
        points=_store(points,name,'FLOAT',val)
    points=_store(points,'NL_launch_position','FLOAT_VECTOR',origin)
    moved=node('GeometryNodeSetPosition',{'Geometry':points,'Position':plus(origin,disp)},'解析弹道 · 任意跳帧').outputs[0]
    orient=node('FunctionNodeAlignRotationToVector',{'Vector':velocity},'速度轴',axis='Z').outputs[0]
    proto=node('GeometryNodeMeshIcoSphere',{'Radius':1,'Subdivisions':1},'低面数火星').outputs[0]
    proto=node('GeometryNodeSetMaterial',{'Geometry':proto,'Material':mat},'冷却发光').outputs[0]
    inst=node('GeometryNodeInstanceOnPoints',{'Points':moved,'Instance':proto,'Rotation':orient,'Scale':vec(radius,radius,radius*stretch)},'带稳定编号和温度的实例').outputs[0]
    join=node('GeometryNodeJoinGeometry',{0:geom})
    setin(join.inputs[0],inst)
    return join.outputs[0]

