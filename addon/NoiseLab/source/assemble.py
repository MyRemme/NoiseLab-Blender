"""Shared shader/geometry compiler for the 140 paired assets. Blender 5.2 LTS."""
from core import *
import importlib
import timing,sparks
import numpy as np
def load_kernels():
    with bpy.data.libraries.load(str(OUT/'01_Noise.blend'),link=False) as (db,to):
        to.node_groups=list(db.node_groups)
    for g in to.node_groups:g.use_fake_user=True
def label(i):
    r=CAT['rows'][i-1];return f'{i:03}  '+r[3]+' · '+r[4]
def title(i,geo):return ('FIELD ' if geo else 'LOOK ')+label(i)
def knobs(i):return CAT['rows'][i-1][8].split('、')
def labasset(item,desc,*tags):
    item.asset_mark();item.asset_data.description=desc[:450]
    for tagname in tags:item.asset_data.tags.new(tagname)
def recipe_tree(i,geo):
    row=CAT['rows'][i-1];g=bpy.data.node_groups.new(title(i,geo),'GeometryNodeTree' if geo else 'ShaderNodeTree')
    use(g);g.description=row[7]
    inp('坐标',(0,0,0),-1e5,1e5,'物体局部坐标','NodeSocketVector')
    inp('进度',.52,0,100000 if i in (12,60,72) else 1,'帧 1 到 121 对应 0 到 1')
    inp('尺度',1,.01,50,'整体纹理密度');inp('种子',0,-100,100,'更换噪波分布')
    for key in knobs(i):inp(key,1.,.10,2.,'相对默认值的倍率')
    for s in ['色阶','发光','高度','金属度','粗糙度','到达时刻','可见度']:outp(s)
    if i==1:outp('寿命帧数')
    gg=node('NodeGroupInput',lab=label(i))
    pos=gg.outputs[0];t,k,sd,*ct=[F(v) for v in list(gg.outputs)[1:-1]]
    coord=vs(pos,k)
    u,v,w=sep(coord)
    # Subtle projection of the third dimension for irregular and natural materials.
    if i<5 or 13<=i<=44:
        u=u+.169*w;v=v-.247*w
    if i in (9,10,12,60,72):t=timing.retime(i,t,ct[-1])
    timeline=t
    mods={};sample=coord
    for j in map(int,row[5].split('+')):
        n=node('GeometryNodeGroup' if geo else 'ShaderNodeGroup',node_tree=bpy.data.node_groups[name(j,geo)],lab=CAT['modules'][j-1][1])
        setin(n.inputs[0],sample);setin(n.inputs[2],sd);setin(n.inputs[3],timeline*5)
        n.use_custom_color=True;n.color=(.09,.27,.25)
        mods[j]=F(n.outputs[0])
        if j==2 and i==1:sample=n.outputs[1]
    package='focus' if i<13 else 'earth' if i<45 else 'air' if i<77 else 'arts' if i<109 else 'future'
    fun=importlib.import_module(package).recipe
    if i<=12:res=fun(i,u,v,t,*ct[:3],mods,*ct[3:])
    else:res=fun(i,u,v,t,*ct[:3],mods)
    f,col,em,he,me,ro,*more=res
    birth=1
    if i==1:
        # Recover the actual arrival field that drives the luminous edge.
        birth=F(next(n for n in g.nodes if 'arrival' in n.label).outputs[0])
    outs={0:sat(f),1:maxi(0,em),2:sat(he),3:sat(me),4:sat(ro),5:birth,6:more[0] if more else 1.}
    if i==1:outs[7]=ct[3]*(7.44+16.32*hashv(shift(pos,8,21.856,-6)))
    node('NodeGroupOutput',outs,'材质与特效输出')
    g['palette']=col;g['motion']=row[7];g['acceptance']=row[9];g.use_fake_user=True
    assert all(l.is_valid for l in g.links)
    layout()
    return g
def rgb(h):
    a=bytes.fromhex(h.strip('#'));assert len(a)==3,h
    return tuple((v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in a)+(1,)
def ramp(val,colors):
    a=node('ShaderNodeValToRGB',{0:val},'色板 · sRGB')
    c=a.color_ramp
    for j,h in enumerate(colors):
        t=j/(len(colors)-1)
        e=c.elements[j] if j<2 else c.elements.new(t)
        e.position=t;e.color=rgb(h)
    a.width=245
    return a.outputs[0]
def attr(k,vecout=False):
    n=node('ShaderNodeAttribute',attribute_name=k)
    return n.outputs['Vector'] if vecout else F(n.outputs['Fac'])
def driver(sock,expr='min(1,max(0,(frame-1)/120))'):
    fc=sock.driver_add('default_value');fc.driver.expression=expr
def make_mat(i,g):
    row=CAT['rows'][i-1];m=bpy.data.materials.new(label(i));m.use_nodes=True
    tree=m.node_tree;use(tree);tree.nodes.clear()
    group=node('ShaderNodeGroup',node_tree=g,lab=label(i));group.use_custom_color=True;group.color=(.07,.30,.34)
    pos=node('ShaderNodeTexCoord').outputs['Object']
    linked=attr('nl_link')
    rest=attr('nl_rest',True)
    setin(group.inputs[0],plus(vs(pos,1-linked),vs(rest,linked)))
    # Standalone material fallback and matching GN modifier controls.
    for k,default in enumerate([.5,1.,0.]+[1.]*len(knobs(i))):
        tagname=group.inputs[k+1].name
        value=node('ShaderNodeValue',lab=tagname)
        value.outputs[0].default_value=default
        if k==0:
            if i in (12,60,72):driver(value.outputs[0],'max(0,(frame-1)/120)')
            else:driver(value.outputs[0])
        value.use_custom_color=True;value.color=(.34,.16,.085)
        setin(group.inputs[k+1],lerp(F(value.outputs[0]),attr('nl_'+str(k)),linked))
    f,em,height,metal,rough,arr,alpha,*_=[F(s) for s in group.outputs]
    colors=g['palette'].split();color=ramp(f,colors)
    m.diffuse_color=rgb(colors[len(colors)//2]);m['instructions']=row[7]
    relief=(.08 if i<=4 or 13<=i<45 or i in [77,78,81,102,104,108,133,140] else .018)
    norm=node('ShaderNodeBump',{'Height':height,'Strength':.37,'Distance':relief},'微表面').outputs[0]
    stylized=i in (5,7,8,9,10,11,12) or 45<=i<=76 or i>=85
    illum=em+(.50 if stylized else .115)
    if i in (5,8,9,10):illum=em*.82
    base=node('ShaderNodeBsdfPrincipled',{'Base Color':color,'Metallic':metal,'Roughness':rough,'Normal':norm,'Emission Color':color,'Emission Strength':illum,'Alpha':alpha},'材质 · 颜色与光')
    node('ShaderNodeOutputMaterial',{0:base.outputs[0]})
    layout()
    labasset(m,row[7]+' '+row[9],row[1],row[2],row[3],row[4])
    return m
def setattrnode(geom,key,val,typ='FLOAT'):
    return node('GeometryNodeStoreNamedAttribute',{'Geometry':geom,'Name':key,'Value':val},lab=key,domain='POINT',data_type=typ).outputs[0]
def make_fx(i,g,m):
    row=CAT['rows'][i-1];fx=bpy.data.node_groups.new('FX '+label(i),'GeometryNodeTree')
    use(fx);fx.is_modifier=True;fx.use_fake_user=True
    inp('几何',typ='NodeSocketGeometry');outp('几何','NodeSocketGeometry')
    inp('自动播放',True,typ='NodeSocketBool')
    inp('手动进度',.5,0,1);inp('时长（帧）',120,1,5000)
    inp('尺度',1,.01,50);inp('种子',0,-100,100)
    for key in knobs(i):inp(key,1,.1,2,'相对默认值的倍率')
    inp('细分',5,0,7,'高密模型请设为 0','NodeSocketInt')
    inp('起伏',.11 if i in [3,7,14,15,17,20,29,30,32,37,72,79,81,88,92,104,105,111,121,127,133] else .034 if (i<5 or 13<=i<45) else .009,-2,2)
    if i==1:sparks.ports()
    g0=node('NodeGroupInput',lab='动画与材质统一控制')
    n=node('GeometryNodeGroup',node_tree=g,lab=label(i))
    geom=g0.outputs[0];position=node('GeometryNodeInputPosition').outputs[0]
    frame=F(node('GeometryNodeInputSceneTime').outputs['Frame'])
    if i==1:p,clocks=sparks.clocks(g0.outputs,frame)
    elif i in (9,10,12,60,72):
        raw=maxi(0,frame-1)/F(g0.outputs[3])
        p=F(node('GeometryNodeSwitch',{'Switch':g0.outputs[1],'False':g0.outputs[2],'True':raw if i in (12,60,72) else sat(raw)},input_type='FLOAT').outputs[0])
    else:p=lerp(F(g0.outputs[2]),sat((frame-1)/F(g0.outputs[3])),F(g0.outputs[1]))
    params=[p]+[F(o) for o in list(g0.outputs)[4:6+len(knobs(i))]]
    geom=node('GeometryNodeSubdivideMesh',{'Mesh':geom,'Level':g0.outputs['细分']}).outputs[0]
    raw_surface=geom
    setin(n.inputs[0],position)
    for k,control in enumerate(params):setin(n.inputs[k+1],control)
    geom=setattrnode(geom,'nl_rest',position,'FLOAT_VECTOR')
    geom=setattrnode(geom,'nl_link',1.)
    for k,value in enumerate(params):geom=setattrnode(geom,'nl_'+str(k),value)
    field=F(n.outputs[0]);height=F(n.outputs[2])
    geom=setattrnode(geom,'nl_field',field)
    geom=setattrnode(geom,'NL_RGB',ramp(field,g['palette'].split()),'FLOAT_COLOR')
    if i==1:geom=setattrnode(geom,'arrival',n.outputs[5])
    normal=node('GeometryNodeInputNormal').outputs[0]
    offset=vs(normal,(height-.5)*F(g0.outputs['起伏']))
    geom=node('GeometryNodeSetPosition',{'Geometry':geom,'Offset':offset},'法向起伏').outputs[0]
    geom=node('GeometryNodeSetShadeSmooth',{'Geometry':geom},domain='FACE').outputs[0]
    geom=node('GeometryNodeSetMaterial',{'Geometry':geom,'Material':m},'绑定配套材质').outputs[0]
    layer='earth_fx' if 13<=i<45 else 'arts_fx' if 77<=i<=108 else 'future_fx' if i>=109 else 'air_fx'
    if i==1:geom=sparks.attach(raw_surface,geom,g,g0.outputs,clocks)
    else:
        motion=timing.retime(i,p,params[-1]) if i in (9,10,12,60,72) else p
        geom=importlib.import_module(layer).enhance(i,geom,n,motion,params,m)
    node('NodeGroupOutput',{0:geom})
    layout();labasset(fx,row[7]+' 使用平面或表面模型。',row[1],row[2],'FX')
    return fx
def generate(i):
    sn=recipe_tree(i,False);gn=recipe_tree(i,True)
    m=make_mat(i,sn);fx=make_fx(i,gn,m)
    return m,fx
def engine(s,gpu=False):
    s.render.engine='CYCLES'
    s.cycles.samples=8;s.cycles.max_bounces=1;s.cycles.transparent_max_bounces=4;s.cycles.use_denoising=False
    s.cycles.use_adaptive_sampling=False;s.cycles.use_light_tree=False
    s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=120
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('NL / Ambient');s.world.color=(.005,.008,.016);s.world.use_nodes=True
    next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND').inputs['Color'].default_value=(.008,.012,.026,1)
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
    if gpu:
        pr=bpy.context.preferences.addons.get('cycles').preferences
        pr.compute_device_type='OPTIX';pr.get_devices()
        for d in pr.devices:d.use=d.type=='OPTIX'
        if any(d.use for d in pr.devices):s.cycles.device='GPU'
def camera(s,sz):
    data=bpy.data.cameras.new('ORTHO');data.type='ORTHO';data.ortho_scale=sz
    o=bpy.data.objects.new('Camera · Atlas',data);s.collection.objects.link(o);o.location.z=19;s.camera=o
    return o
def lights(s):
    for i,(rot,en,col) in enumerate([((-.47,-.65,0),1.85,(1,.96,.9)),((.67,.51,.2),.56,(.70,.85,1))]):
        li=bpy.data.lights.new('Key' if i==0 else 'Fill','SUN');li.energy=en;li.color=col;li.angle=.11;li.use_shadow=False
        obj=bpy.data.objects.new(li.name,li);s.collection.objects.link(obj);obj.rotation_euler=rot;obj.location=(0,0,10.)
def tile(i,mat,fx,coll,loc):
    mesh=bpy.data.meshes.new('Surface '+str(i))
    mesh.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)])
    mesh.materials.append(mat)
    mesh.color_attributes.new(name='NL_RGB',type='FLOAT_COLOR',domain='POINT')
    obj=bpy.data.objects.new(label(i),mesh);coll.objects.link(obj);obj.location=loc
    md=obj.modifiers.new('NoiseLab · '+label(i),'NODES');md.node_group=fx
    obj['编号']=i;obj['操作']=CAT['rows'][i-1][7]
    labasset(obj,obj['操作'],CAT['rows'][i-1][2])
    return obj
def ui(s):
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10
            sp.shading.color_type='VERTEX';sp.shading.light='FLAT'
        if area.type=='PROPERTIES':area.spaces.active.context='MODIFIER'
def start():
    if not bpy.app.background:raise RuntimeError('Use --background.')
    bpy.ops.wm.read_factory_settings(use_empty=True);load_kernels()
    bpy.context.preferences.filepaths.save_version=0
    return bpy.context.scene

