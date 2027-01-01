"""NoiseLab 4.0. Native paired materials, animated modifiers and NPR shading.
Run with Blender --background --factory-startup --python build40.py -- E F G H
Only builds the requested new families. Original A-D files stay immutable.
"""
from pathlib import Path
import sys,time,importlib,math
import numpy as np
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import core as C
C.OUT=src.parent
C.ROOT=C.OUT.parent
from core import *
from assemble import label,knobs,labasset,load_kernels,ramp,rgb,driver,attr,setattrnode,lights,camera,engine,ui
def settings(i):
    fields=[('尺度',1.,.01,50.,'调节局部坐标尺度'),('种子',0.,-100.,100.,'固定空间种子')]
    fields.extend((nm,1.,.1,2.,'相对于默认的倍率') for nm in knobs(i))
    if i>=205:
        fields.extend([('光向角',129.,-360.,360.,'相对 X 轴的方位角，单位为度'),('光源仰角',28.,-89.,89.,'相对 XY 平面的仰角，单位为度'),('描边宽度',.155 if i<237 else .115,0.,.9,'基于视线夹角的内轮廓，0 关闭')])
    return fields

def make_field(i,geo):
    npr=i>=205
    r=CAT['rows'][i-1]
    g=bpy.data.node_groups.new(('FIELD ' if geo else 'LOOK ')+label(i),'GeometryNodeTree' if geo else 'ShaderNodeTree')
    use(g);g.description=r[7];g.use_fake_user=True
    inp('坐标',(0,0,0),-1e5,1e5,'未形变的局部坐标','NodeSocketVector')
    inp('进度',.5,0,1,'自动为第 1 帧到第 121 帧')
    for arg in settings(i):inp(*arg)
    if npr:
        inp('法线',(0,0,1),-1,1,'表面单位法线','NodeSocketVector')
        inp('观察方向',(0,0,1),-1,1,'指向观察者的方向','NodeSocketVector')
    for key in ['色阶','发光','高度','金属度','粗糙度']:outp(key)
    g0=node('NodeGroupInput',lab=label(i)).outputs
    t,k,sd,a,b,c=[F(g0[j]) for j in range(1,7)]
    v=vs(g0[0],k)
    u,y,z=sep(v)
    if i<=172:u=u+.119*z;y=y-.175*z
    mod={}
    for j in map(int,r[5].split('+')):
        group=bpy.data.node_groups[name(j,geo)]
        sample=v
        # BEGIN E402 site sampling
        if j==15 and i==143:
            # One glaze bias per octagon. Joined diamond corners never use it.
            sample=vec(.383*floor(2.65*u)+.09,.361*floor(2.65*y)+.08,.121)
        if j==15 and i==147:
            sample=vec(.383*floor(2.25*u/a)+.09,.361*floor(2.25*y/a)+.08,.121)
        if i==151 and j in (8,15):
            # Quantization applies to the pin finish, not a screen-space grid.
            sample=vec(.383*floor(5.75*u)+.09,.378,.121)
        if j==15 and i==167:
            hx,hy,cx,cy=importlib.import_module('extra_ef').wax_site(u,y,a)
            sample=vec(.391*cx+.091,.321*cy+.081,.121)
            mod['wax_site']=(hx,hy,cx,cy)
        if j==15 and i==170:
            # The liquid has no independent cells. 15 chooses one phase per
            # seed; its modulation by the smooth field 01 stays continuous.
            sample=vec(.329,.72,.113)
        # END E402 site sampling
        # 211 uses the stepped module to choose a seed-dependent value for
        # the whole silhouette. A stepped spatial field made isolated tiles.
        if i==188 and j==15:
            # The depth randomizer must remain constant over an entire emitter.
            sample=vec(floor(2.83*u)+.37,floor(2.83*y)+.61,.193)
        if i==203 and j==15:
            # One background bias for the array, without spatial tiling.
            sample=vec(.329,.72,.113)
        if i==211 and j==8:sample=vec(.317,.731,.281)
        if i==247 and j==15:
            # Jittered pigment sites in a rotated, slightly warped domain.
            # Evaluate 15 per *site*, never directly per shading pixel.
            kf=26+20*a
            warp=mod[7]-.5
            plane=vec(.845*u+.535*y+.042*warp+.219*sd,
                      .845*y-.535*u-.033*warp+.173*sd)
            scatter=node('ShaderNodeTexVoronoi',{'Vector':plane,'Scale':kf,'Randomness':1.0},
                         lab='粉尘散点 · 不规则中心',feature='F1',voronoi_dimensions='2D')
            sample=vs(scatter.outputs['Position'],kf*1.171)
            mod['radius']=F(scatter.outputs['Distance'])
            mod['grain']=noise(shift(v,.121*sd,.361*sd,.21),kf*1.56,2,.64)[0]
            mod['fibre']=noise(shift(v,.07*sd,.31*sd,.47),19,2,.57)[0]
        noisetree=node('GeometryNodeGroup' if geo else 'ShaderNodeGroup',{0:sample,2:sd,3:t*5},lab=CAT['modules'][j-1][1],node_tree=group)
        noisetree.use_custom_color=True;noisetree.color=(.055,.26,.29)
        mod[j]=F(noisetree.outputs[0])
    if npr:
        az=F(g0['光向角'])*(TAU/360)
        el=F(g0['光源仰角'])*(TAU/360)
        direction=tag(vec(cos(az)*cos(el),sin(az)*cos(el),sin(el)),'光源方向 · 角度制')
        normal=vo('NORMALIZE',g0['法线'])
        eye=vo('NORMALIZE',g0['观察方向'])
        lit=tag(sat(.5+.5*vo('DOT_PRODUCT',direction,normal)),'半兰伯特明暗')
        rim=tag(1-sat(abs(vo('DOT_PRODUCT',normal,eye))),'视线边缘')
        width=F(g0['描边宽度'])
        edge=tag(smooth(1-width,1.016-width,rim)*sat(width*60),'内轮廓遮罩')
        res=importlib.import_module('extra_npr').recipe(i,u,y,t,a,b,c,mod,lit,rim)
    else:
        res=importlib.import_module('extra_ef').recipe(i,u,y,t,a,b,c,mod)
    tone,pal,emit,height,metal,rough=res[:6]
    if npr:
        tone=lerp(sat(tone),.002,edge)
        emit=emit*(1-edge)
    # The companion modifier can always use the relief, even in flat color palettes.
    relief=sat(.64*height+.36*tone)
    node('NodeGroupOutput',{0:sat(tone),1:maxi(emit,0),2:relief,3:sat(metal),4:sat(rough)},'色阶与表面')
    assert all(l.is_valid for l in g.links)
    g['palette']=pal;g['motion']=r[7];g['acceptance']=r[9]
    layout()
    return g
def make_material(i,g):
    npr=i>=205
    r=CAT['rows'][i-1]
    m=bpy.data.materials.new(label(i));m.use_nodes=True
    use(m.node_tree);m.node_tree.nodes.clear()
    group=node('ShaderNodeGroup',node_tree=g,lab=label(i))
    group.use_custom_color=True;group.color=(.04,.26,.30)
    linked=attr('nl_link')
    pos=node('ShaderNodeTexCoord').outputs['Object']
    setin(group.inputs[0],plus(vs(pos,1-linked),vs(attr('nl_rest',True),linked)))
    for j,default in enumerate([.5]+[spec[1] for spec in settings(i)]):
        val=node('ShaderNodeValue',lab=group.inputs[j+1].name)
        val.outputs[0].default_value=default
        val.use_custom_color=True;val.color=(.30,.17,.085)
        if j==0:driver(val.outputs[0])
        setin(group.inputs[j+1],lerp(F(val.outputs[0]),attr(f'nl_{j}'),linked))
    if npr:
        geom=node('ShaderNodeNewGeometry',lab='实际曲面与观察方向')
        setin(group.inputs['法线'],geom.outputs['Normal'])
        setin(group.inputs['观察方向'],geom.outputs['Incoming'])
    f,em,h,metal,rough=(F(s) for s in group.outputs)
    colors=g['palette'].split()
    color=ramp(f,colors)
    m.diffuse_color=rgb(colors[len(colors)//2])
    if npr:
        sh=node('ShaderNodeEmission',{'Color':color,'Strength':1.+em},'NPR · 纯色分层')
    else:
        bm=node('ShaderNodeBump',{'Height':h,'Strength':.19 if i<173 else .068,'Distance':.024},'表面纹理')
        sh=node('ShaderNodeBsdfPrincipled',{'Base Color':color,'Roughness':rough,'Metallic':metal,'Emission Color':color,'Emission Strength':em+(.16 if i<=172 else .47),'Normal':bm.outputs[0]},'材质与光泽')
    node('ShaderNodeOutputMaterial',{0:sh.outputs[0]})
    m['instructions']=r[7]
    labasset(m,r[7]+' '+r[9],r[1],r[2],r[3],r[4],*(['NPR'] if npr else []))
    layout();return m
def pulse_shape(i,position,p,params,f,h):
    # Surface animation is evaluated on the target geometry itself, so the
    # strokes also conform to curved or deformed objects and new topologies.
    k,seed,a,b,c=params[:5]
    x,y,z=sep(vs(position,k))
    rad=hyp(x,y)
    phase=p*TAU;phi=atan(y,x)
    wave=(seed*.19)+phase
    section=(i-141)//8
    if section==0:effect=(.5-h)*cos((y+.32*x)*6-wave+f*4)
    elif section==1:effect=(f-.5)*sin(phi*5+rad*9-wave+3*h)
    elif section==2:effect=(f-.35)*cos(y*7+3*h-wave)
    elif section==3:effect=(.5+sin(rad*13-wave)*.5)*(f-.55)
    elif section==4:effect=(.16+h)*sin(y*12+x*3-wave+3*f)
    elif section==5:effect=(.14+f)*cos(18*rad+wave-h*3)
    elif section==6:effect=(f-.5)*cos(5*x+y*2-wave*2+h*3)
    elif section==7:effect=(h-.32)*cos(rad*18+phi*3-wave)
    elif section==8:effect=(f-.5)*cos(wave+5*y)
    elif section==9:effect=(.3+h)*sin(phi*4+wave)*.5
    elif section==10:effect=(h-.5)*sin(wave+5*(x+y))
    elif section==11:effect=(f-.5)*cos(phi*6-wave+5*rad)
    elif section==12:effect=(h-.25)*sin(13*y+4*x+wave)
    elif section==13:effect=(.5-f)*cos(wave-13*rad)
    elif section==14:effect=(.7-h)*cos(13*x+y*3+wave)
    else:effect=(f-.5)*cos(wave+8*rad+phi)
    return tag((h-.5)*.85+effect*.43,'表面随动 · '+CAT['rows'][i-1][4])
def make_modifier(i,g,m):
    r=CAT['rows'][i-1];npr=i>=205
    fx=bpy.data.node_groups.new('FX '+label(i),'GeometryNodeTree');use(fx)
    fx.is_modifier=True;fx.use_fake_user=True
    inp('几何',typ='NodeSocketGeometry');outp('几何','NodeSocketGeometry')
    inp('自动播放',True,typ='NodeSocketBool');inp('手动进度',.5,0,1);inp('时长（帧）',120,1,5000)
    for arg in settings(i):inp(*arg)
    inp('细分',0,0,7,'默认保护高面数模型，低面平面可逐步上调','NodeSocketInt')
    inp('起伏',.008 if npr else (.069 if i<173 else .041),-2,2,'沿目标物体法线的位移')
    g0=node('NodeGroupInput',lab='统一材质与几何控制').outputs
    position=node('GeometryNodeInputPosition').outputs[0]
    normal=node('GeometryNodeInputNormal').outputs[0]
    frame=F(node('GeometryNodeInputSceneTime').outputs['Frame'])
    auto=sat((frame-1)/F(g0['时长（帧）']))
    p=F(node('GeometryNodeSwitch',{'Switch':g0['自动播放'],'False':g0['手动进度'],'True':auto},input_type='FLOAT').outputs[0])
    params=[F(g0[s[0]]) for s in settings(i)]
    field=node('GeometryNodeGroup',{0:position,1:p},lab=label(i),node_tree=g)
    for j,v in enumerate(params,2):setin(field.inputs[j],v)
    if npr:
        setin(field.inputs['法线'],normal)
        setin(field.inputs['观察方向'],(0,0,1))
    geom=node('GeometryNodeSubdivideMesh',{'Mesh':g0[0],'Level':g0['细分']}).outputs[0]
    geom=node('GeometryNodeSetShadeSmooth',{'Geometry':geom},domain='FACE').outputs[0]
    geom=setattrnode(geom,'nl_rest',position,'FLOAT_VECTOR')
    geom=setattrnode(geom,'nl_link',1.)
    for j,v in enumerate([p]+params):geom=setattrnode(geom,'nl_'+str(j),v)
    f,h=F(field.outputs[0]),F(field.outputs[2])
    geom=setattrnode(geom,'nl_field',f)
    geom=setattrnode(geom,'NL_RGB',ramp(f,g['palette'].split()),'FLOAT_COLOR')
    relief=pulse_shape(i,position,p,params,f,h)
    geom=node('GeometryNodeSetPosition',{'Geometry':geom,'Offset':vs(normal,relief*F(g0['起伏']))},'表面形变').outputs[0]
    geom=node('GeometryNodeSetMaterial',{'Geometry':geom,'Material':m},'绑定配套材质').outputs[0]
    node('NodeGroupOutput',{0:geom})
    layout();labasset(fx,r[7],r[1],r[2],'FX',*(['NPR'] if npr else []));return fx
def make_mesh(i):
    if i<=204:
        mesh=bpy.data.meshes.new('Surface '+str(i))
        mesh.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)])
    else:
        import bmesh
        mesh=bpy.data.meshes.new('NPR · '+str(i));bm=bmesh.new()
        bmesh.ops.create_uvsphere(bm,u_segments=72,v_segments=40,radius=.938)
        if i>=237:
            # Rounded relief tablet. Rays from the origin intersect a superellipsoid.
            for vert in bm.verts:
                q=vert.co.normalized();r=.934/(abs(q.x)**4+abs(q.y)**4+abs(q.z)**4)**.25
                vert.co=(r*q.x,r*q.y,.79*r*q.z)
        bm.to_mesh(mesh);bm.free()
        for f in mesh.polygons:f.use_smooth=True
    mesh.update();return mesh
def add_item(i,co,loc):
    r=CAT['rows'][i-1]
    sg=make_field(i,False);gg=make_field(i,True)
    assert sg['palette']==gg['palette']
    m=make_material(i,sg);fx=make_modifier(i,gg,m)
    me=make_mesh(i);me.materials.append(m)
    me.color_attributes.new(name='NL_RGB',type='FLOAT_COLOR',domain='POINT')
    ob=bpy.data.objects.new(label(i),me);co.objects.link(ob);ob.location=loc
    md=ob.modifiers.new('NoiseLab · '+label(i),'NODES');md.node_group=fx
    if i<=204:getattr(md.properties.inputs,fx.interface.items_tree['细分'].identifier).value=5
    ob['编号']=i;ob['操作']=r[7]+' '+r[9]
    labasset(ob,ob['操作'],r[1],r[2],*(['NPR'] if i>=205 else []))
    return ob
def build(family):
    start=time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True);load_kernels()
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name='NoiseLab 4.0 · '+family
    objs=[];cols={};engine(s);lights(s)
    ids=[int(r[0]) for r in CAT['rows'] if r[1].startswith(family)] if len(family)==1 else [int(v) for v in family.split(',')]
    cols_n=8 if len(ids)>8 else 4
    rows=(len(ids)+cols_n-1)//cols_n
    assert ids
    if len(family)==1:assert len(ids)==32
    for k,i in enumerate(ids):
        print('Build',i,label(i),round(time.time()-start,2),flush=True)
        cat=CAT['rows'][i-1][2]
        if cat not in cols:
            co=bpy.data.collections.new(cat);s.collection.children.link(co);cols[cat]=co
        x=(k%cols_n-(cols_n-1)*.5)*2.19
        y=((rows-1)*.5-k//cols_n)*2.19
        ob=add_item(i,cols[cat],(x,y,0))
        objs.append(ob)
    cam=camera(s,cols_n*2.19)
    s.render.resolution_x=cols_n*360;s.render.resolution_y=rows*360
    ui(s);s.frame_set(61);bpy.context.view_layer.objects.active=objs[0];objs[0].select_set(True)
    s.render.filepath='//Previews/Atlas_'+family+'.png'
    guide=bpy.data.texts.new('START · 使用说明')
    guide.write('NoiseLab 4.0   /   '+family+'\n切换材质预览，选择对象，在修改器统一控制材质和形变。1–120 帧自动播放。\nNPR 光源为内置方向，不依赖场景灯光。光向角绕 Z 轴旋转，描边宽度为 0 时关闭视角内描边。\n\n')
    for i in ids:
        r=CAT['rows'][i-1];guide.write(label(i)+'   /   '+r[2]+'\n'+r[7]+'\n'+r[8]+'\n\n')
    samples=[]
    for f in (18,98,61):
        s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();dg.update()
        vals=[]
        for ob in objs:
            me=ob.evaluated_get(dg).data
            v=np.empty(len(me.vertices),dtype='f')
            me.attributes['nl_field'].data.foreach_get('value',v)
            assert len(v)>400 and np.all(np.isfinite(v)),(f,ob.name)
            vals.append(v.copy())
        samples.append(vals)
    for i,a,b,c in zip(ids,*samples):print('TEST',i,round(float(c.std()),5),round(float(abs(a-c).mean()+abs(b-c).mean()),6))
    dst=OUT/(family+'.blend') if len(family)==1 else ROOT/'work'/'trial.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
    print('BUILD_OK',family,len(ids),round(time.time()-start,2),flush=True)
if __name__=='__main__':
    assert bpy.app.background
    for s in sys.argv[sys.argv.index('--')+1:]:build(s)
