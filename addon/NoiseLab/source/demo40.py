"""Build the NoiseLab 4.0 NPR comparative study with actual appended FX.
Use Blender 5.2.2 --background --factory-startup --offline-mode -t 4 -P demo40.py
A local Chinese font is used for the captions at build time only; glyphs are
converted to outlines before saving. The resulting project has no linked IDs.
"""
import bpy, bmesh, json, math, sys, time
from pathlib import Path
from mathutils import Matrix
import numpy as np
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
work=root.parent/'work'/'demo40'
work.mkdir(parents=True,exist_ok=True)
quick='--preview' in sys.argv
dest=work/'draft.blend' if quick else root/'Demo_NPR.blend'
poster=work/'draft.png' if quick else root/'Previews'/'Demo_NPR.png'
poster.parent.mkdir(parents=True,exist_ok=True)
rows=json.loads((root/'source'/'catalog.json').read_text(encoding='utf8'))['rows']
items=(205,213,220,237,245,254)
def title(i):
    row=rows[i-1]
    return f'{i:03}  '+row[3]+' · '+row[4]
def rgb(h):
    def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(linear(v/255.) for v in bytes.fromhex(h))+(1.,)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.name='NoiseLab 4.0   /   NPR'
s.frame_start=1;s.frame_end=120
s.render.resolution_x=2160;s.render.resolution_y=1620
s.render.resolution_percentage=50 if quick else 100
s.render.engine='CYCLES';s.render.fps=24
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath='//Previews/Demo_NPR.png'
s.cycles.samples=4 if quick else 18
s.cycles.max_bounces=0;s.cycles.use_light_tree=False
s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('Midnight')
s.world.color=rgb('10151f')[:3]
s.world.cycles.sampling_method='NONE'
def coll(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
G=coll('G   /   NPR 卡通光影')
H=coll('H   /   NPR 笔触与版画')
stage=coll('排版与背景');stage.hide_select=True
cd=bpy.data.cameras.new('同机位正交对比');cd.type='ORTHO';cd.ortho_scale=11.2
cam=bpy.data.objects.new(cd.name,cd);stage.objects.link(cam)
cam.location.z=18.;s.camera=cam
def newmat(nam):
    mat=bpy.data.materials.new(nam);mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission')
    e.location=(150,0);out.location=(390,0)
    nt.links.new(e.outputs[0],out.inputs[0])
    return mat,nt,e
def solid(nam,h):
    mat,_,em=newmat(nam);mat.diffuse_color=rgb(h)
    em.inputs[0].default_value=rgb(h)
    return mat
white=solid('标题 · 月白','F1F6F6')
mint=solid('编号 · 薄荷','76E8C6')
muted=solid('副标题 · 冰蓝','B9C9D8')
line=solid('分隔线','354351')
def backdrop():
    mat,nt,em=newmat('柔光 · 底色')
    ntp=nt.nodes.new('ShaderNodeTexCoord');ntp.location=(-1030,0)
    q=nt.nodes.new('ShaderNodeVectorMath');q.operation='MULTIPLY';q.location=(-817,0)
    nt.links.new(ntp.outputs['Object'],q.inputs[0]);q.inputs[1].default_value=(.51,.58,0)
    dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='LENGTH';dist.location=(-602,0)
    nt.links.new(q.outputs[0],dist.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-367,0)
    nt.links.new(dist.outputs['Value'],ramp.inputs[0])
    ramp.color_ramp.interpolation='EASE'
    ramp.color_ramp.elements[0].color=rgb('354155')
    ramp.color_ramp.elements[1].position=.87
    ramp.color_ramp.elements[1].color=rgb('10151f')
    nt.links.new(ramp.outputs[0],em.inputs[0]);return mat
def rect(n,x,y,w,h,z,mat):
    me=bpy.data.meshes.new(n)
    me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    me.materials.append(mat)
    ob=bpy.data.objects.new(n,me);stage.objects.link(ob);ob.location=(x,y,z);ob.hide_select=True
    return ob
def font(*choices):
    for path in choices:
        if Path(path).is_file():return bpy.data.fonts.load(path)
    raise FileNotFoundError('Set a Chinese font path in demo40.py to regenerate the labels.')
fonts=[font('C:/Windows/Fonts/msyhbd.ttc','C:/Windows/Fonts/Dengb.ttf','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/System/Library/Fonts/PingFang.ttc'),
       font('C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/System/Library/Fonts/Helvetica.ttc')]
def caption(name,x,y,height,mat,align='CENTER',face=0,spacing=1.):
    cu=bpy.data.curves.new(name,'FONT')
    cu.body=name;cu.font=fonts[face];cu.size=1.;cu.align_x='CENTER';cu.align_y='CENTER'
    cu.space_character=spacing;cu.resolution_u=7;cu.materials.append(mat)
    obj=bpy.data.objects.new(name,cu);stage.objects.link(obj)
    deps=bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(deps),depsgraph=deps)
    assert mesh.polygons and len(mesh.vertices)>2
    p=np.zeros((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',p.ravel())
    p[:,1]-=(p[:,1].min()+p[:,1].max())*.5
    anchor={'LEFT':p[:,0].min(),'CENTER':(p[:,0].min()+p[:,0].max())*.5,'RIGHT':p[:,0].max()}[align]
    p[:,0]-=anchor
    p*=height/np.ptp(p[:,1])
    mesh.vertices.foreach_set('co',p.ravel());mesh.update()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(cu)
    ob=bpy.data.objects.new(name,mesh);stage.objects.link(ob);ob.location=(x,y,.01);ob.hide_select=True
    return float(np.ptp(p[:,0]))
back=backdrop()
rect('底板',0.,0.,12,9,-2.1,solid('底板 · 深蓝','10151f'))
rect('页眉分隔',0,3.165,10.34,.009,-1.75,line)
rect('行间分隔',0,-.36,10.34,.006,-1.75,line)
rect('强调线',-5.108,3.601,.115,.355,0,mint)
ident=caption('NoiseLab',-4.827,3.6,.324,white,'LEFT',1)
caption('NPR',-4.827+ident+.178,3.6,.324,mint,'LEFT',1)
caption('非写实渲染   /   材质对比',5.155,3.59,.190,muted,'RIGHT',0,1.042)
# Rotate the mesh data, not the object, so the screen-space view and the
# +Z reference used by the geometry field agree for every object.
ax=lambda a,axis: Matrix.Rotation(math.radians(a),4,axis)
rotation=ax(-5,'Z') @ ax(-22,'Y') @ ax(7,'X') @ ax(-90,'X')
groups={}
for key,ids in [('G',items[:3]),('H',items[3:])]:
    with bpy.data.libraries.load(str(root/(key+'.blend')),link=False,assets_only=True) as (db,to):
        tags=['FX '+title(i) for i in ids]
        assert all(n in db.node_groups for n in tags)
        to.node_groups=tags
    groups.update(zip(ids,to.node_groups))
def input_socket(m,k):
    return getattr(m.properties.inputs,m.node_group.interface.items_tree[k].identifier)
objects=[]
for j,i in enumerate(items):
    x=(j%3-1)*3.48
    y=1.704-3.54*(j//3)
    rect('光晕 '+str(i),x,y,3.474,3.41,-2.0,back)
    g=groups[i]
    mat=next(n.inputs['Material'].default_value for n in g.nodes if n.bl_idname=='GeometryNodeSetMaterial')
    assert mat.name==title(i)
    bm=bmesh.new();bmesh.ops.create_monkey(bm)
    bmesh.ops.transform(bm,matrix=rotation,verts=bm.verts[:])
    bm.normal_update()
    me=bpy.data.meshes.new('Suzanne  '+str(i));bm.to_mesh(me);bm.free()
    me.update()
    for poly in me.polygons:poly.use_smooth=True
    me.materials.append(mat)
    me.color_attributes.new(name='NL_RGB',type='FLOAT_COLOR',domain='POINT')
    ob=bpy.data.objects.new(title(i),me)
    (G if j<3 else H).objects.link(ob)
    ob.location=(x-.202,y+.08,0.);ob.scale=(1.129,)*3
    sub=ob.modifiers.new('头雕平滑 · 细分曲面','SUBSURF')
    sub.levels=2;sub.render_levels=2;sub.show_expanded=False
    mod=ob.modifiers.new('NPR · '+title(i),'NODES');mod.node_group=g
    input_socket(mod,'细分').value=0
    input_socket(mod,'自动播放').value=True
    input_socket(mod,'起伏').value=.004
    mod.show_expanded=True
    objects.append(ob)
    ob['预设']=i
    ob['说明']=rows[i-1][7]
    caption(f'{i:03}',x-.33,y-1.349,.138,mint,'RIGHT',1,1.09)
    caption(rows[i-1][3],x-.157,y-1.345,.175,white,'LEFT',0,1.05)
for fontdata in fonts:
    if not fontdata.users:bpy.data.fonts.remove(fontdata)
for mat in bpy.data.materials:mat.cycles.emission_sampling='NONE'
for db in list(bpy.data.user_map().keys()):
    if db.asset_data:db.asset_clear()
for area in bpy.context.screen.areas:
    if area.type=='PROPERTIES':area.spaces.active.context='MODIFIER'
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.overlay.show_overlays=False;sp.show_gizmo=False
        sp.shading.type='MATERIAL';sp.shading.use_scene_world=True;sp.shading.use_scene_lights=True
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=11
s.frame_set(61)
bpy.context.view_layer.objects.active=objects[0];objects[0].select_set(True)
readme=bpy.data.texts.new('START · NPR 示范')
readme.write('NoiseLab 4.0    /    NPR\n\n六个 Suzanne 头雕均使用相同的机位、曲面细分与平滑设置。\n在材质预览中按空格播放，选择头雕并打开扳手面板调节。光向角和仰角在节点内控制光向，描边宽度控制内轮廓。\n独立特效与配套材质均追加到本文件，不需要额外安装插件。\n\n')
for i in items:
    row=rows[i-1]
    readme.write(title(i)+'\n'+row[7]+'\n'+row[8]+'\n\n')
assert not any(i.asset_data or i.library for i in bpy.data.user_map())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False)

# Reopen before verification so missing dependencies cannot hide in memory.
bpy.ops.wm.open_mainfile(filepath=str(dest))
s=bpy.context.scene
assert not bpy.data.libraries
assert not any(i.library or i.asset_data for i in bpy.data.user_map())
assert not any(getattr(i,'filepath','') for i in bpy.data.fonts if i.name!='Bfont' and not i.is_builtin)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(dest),assets_only=True) as (db,to):
    total=sum(len(getattr(db,p)) for p in dir(db) if not p.startswith('_') and isinstance(getattr(db,p),list))
    print('ASSETS',total,flush=True)
    assert total==0
bpy.ops.wm.open_mainfile(filepath=str(dest))
s=bpy.context.scene
objects=[bpy.data.objects[title(i)] for i in items]
def sample(f):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    result=[]
    for o in objects:
        mod=o.modifiers[1]
        assert o.modifiers[0].type=='SUBSURF' and mod.type=='NODES' and input_socket(mod,'自动播放').value
        me=o.evaluated_get(dg).data
        assert len(me.vertices)>3000 and all(p.use_smooth for p in me.polygons)
        vals=np.zeros(len(me.vertices),'f')
        me.attributes['nl_field'].data.foreach_get('value',vals)
        assert np.isfinite(vals).all()
        result.append(vals)
    return np.asarray(result)
def change(key,v):
    for ob in objects:
        input_socket(ob.modifiers[1],key).value=v
        ob.update_tag()
prev=sample(21)
ref=sample(61)
later=sample(104)
assert np.max(abs(sample(61)-ref))<1e-5
motion=(abs(prev-ref)+abs(later-ref)).mean(axis=1)
print('MOTION',motion,flush=True)
assert motion.min()>1e-4
for key,val in [('光向角',-48.),('光源仰角',53.),('描边宽度',.43),('种子',2.5)]:
    old=[input_socket(ob.modifiers[1],key).value for ob in objects]
    change(key,val);test=sample(61)
    delta=abs(ref-test).mean(axis=1)
    print('CONTROL',key,delta,flush=True)
    assert delta.min()>1e-5
    for ob,default in zip(objects,old):
        input_socket(ob.modifiers[1],key).value=default
        ob.update_tag()
assert np.max(abs(sample(61)-ref))<1e-5
try:
    import os
    os.environ.setdefault("OPTIX_CACHE_PATH",str(work))
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX';pref.get_devices()
    for device in pref.devices:device.use=device.type=='OPTIX'
    if any(dev.use for dev in pref.devices):s.cycles.device='GPU'
except Exception as error:
    print('CPU fallback',error,flush=True)
s.render.filepath=str(poster)
assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
print('DEMO_OK',items,poster.stat().st_size,flush=True)
