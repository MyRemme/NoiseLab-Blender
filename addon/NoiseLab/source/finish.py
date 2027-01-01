"""Embed native asset previews and categories. Does not install the library in preferences."""
from pathlib import Path
import sys,uuid,bpy
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from assemble import *
assert bpy.app.background
args=sys.argv[sys.argv.index('--')+1:]
catalogs={}
def uid(path):
    if path not in catalogs:
        catalogs[path]=str(uuid.uuid5(uuid.NAMESPACE_URL,'NoiseLab 3/'+path))
    return catalogs[path]
for q in ['01 噪波','01 噪波/着色器','01 噪波/几何节点']:
    uid(q)
for sub in ['02 材质','03 几何特效','04 成套面板']:
    uid(sub)
    for r in CAT['rows']:
        uid(sub+'/'+r[1]);uid(sub+'/'+r[1]+'/'+r[2])
(OUT/'blender_assets.cats.txt').write_text('VERSION 1\n\n'+''.join(k+':'+p+':'+p.split('/')[-1]+'\n' for p,k in catalogs.items()),encoding='utf8')
def icon(idblock,preview,path):
    assert idblock.asset_data,idblock.name
    idblock.asset_data.catalog_id=uid(path)
    with bpy.context.temp_override(id=idblock):
        rv=bpy.ops.ed.lib_id_load_custom_preview(filepath=str(preview))
        assert rv=={'FINISHED'},(idblock.name,rv)
    assert idblock.preview.image_size[0]>0
def pack(still,s):
    im=bpy.data.images.load(str(still));im.name='NoiseLab · 预览  /  '+s.name;im.pack();im.filepath='//'+still.relative_to(OUT).as_posix();im.use_fake_user=True
    for screen in bpy.data.screens:
        if screen.name.startswith(('Render','渲染')):
            for area in screen.areas:
                if area.type=='IMAGE_EDITOR':area.spaces.active.image=im
def save(f):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
def finish(file,real):
    f=OUT/(file+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(f))
    s=bpy.context.scene
    if len(file)==1:
        obs=sorted([o for o in s.objects if '编号' in o],key=lambda o:o['编号'])
        for g in bpy.data.node_groups:
            if g.name.startswith(('SN ','GN ')) and g.asset_data:g.asset_clear();g.use_fake_user=False
        for ob in obs:
            i=ob['编号'];row=CAT['rows'][i-1]
            m=ob.data.materials[0];fx=ob.modifiers[0].node_group
            assert m.name==label(i) and fx.name=='FX '+label(i)
            path='/'+row[1]+'/'+row[2]
            preview=OUT/'Previews'/f'{i:03}.png'
            for item,kind in [(m,'02 材质'),(fx,'03 几何特效'),(ob,'04 成套面板')]:
                icon(item,preview,kind+path)
            for n in m.node_tree.nodes:
                if n.type=='BUMP' and i in (1,2,4,21,24,32,35,36):n.inputs['Strength'].default_value=.15
            assert 'nl_field' in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.attributes
        pack(OUT/'Previews'/('Atlas_'+file+'.png'),s)
        print(file,'Verified',len(obs),'panels,',len(obs)*3,'native asset previews.')
    elif file.startswith('Shot'):
        for block in [*bpy.data.objects,*bpy.data.materials,*bpy.data.node_groups]:
            if block.asset_data:block.asset_clear()
        i=int(file[-3:])
        shot=OUT/'Keyframes'/f'{i:03}_{ {1:48,5:120,9:80}[i]:03}.png'
        pack(shot,s)
        s.render.filepath='//Movies/'+file+'_'
        for ar in bpy.context.screen.areas:
            if ar.type=='VIEW_3D':ar.spaces.active.shading.color_type='MATERIAL'
    else:
        for ob in list(s.objects):
            if ob.type!='MESH' or not ob.name.startswith('SN '):continue
            i=int(ob.name[3:5])
            if ob.modifiers:continue
            ob.data.color_attributes.new(name='NL_RGB',type='FLOAT_COLOR',domain='POINT')
            fx=bpy.data.node_groups.new(f'Preview {i:02}','GeometryNodeTree');use(fx)
            fx.is_modifier=True
            inp('网格',typ='NodeSocketGeometry');outp('网格','NodeSocketGeometry')
            geo=node('GeometryNodeSubdivideMesh',{0:node('NodeGroupInput').outputs[0],'Level':6}).outputs[0]
            coord=node('GeometryNodeInputPosition').outputs[0];tempo=F(node('GeometryNodeInputSceneTime').outputs['Seconds'])-1/24
            val=node('GeometryNodeGroup',{0:coord,3:tempo},node_tree=bpy.data.node_groups[name(i,True)]).outputs[0]
            geo=setattrnode(geo,'NL_RGB',ramp(val,['040920','2f9fbc','f3fffc']),'FLOAT_COLOR')
            node('NodeGroupOutput',{0:geo});layout()
            ob.modifiers.new('工作台预览','NODES').node_group=fx
        ui(s)
        cam=s.camera;cam.data.ortho_scale=1.93
        s.render.resolution_x=s.render.resolution_y=224;s.cycles.samples=2
        s.render.use_persistent_data=True
        for i in range(1,17):
            ob=bpy.data.objects[name(i)]
            cam.location.x=ob.location.x;cam.location.y=ob.location.y
            prev=ROOT/'work'/f'mod{i}.png'
            s.render.filepath=str(prev)
            bpy.ops.render.render(write_still=True)
            for geo in [False,True]:icon(bpy.data.node_groups[name(i,geo)],prev,'01 噪波/'+('几何节点' if geo else '着色器'))
        cam.location=(0,0,12);cam.data.ortho_scale=8.32
        s.render.resolution_x=s.render.resolution_y=1200;s.cycles.samples=5;s.render.filepath='//01_Noise.png'
        s.render.use_persistent_data=False;pack(OUT/'01_Noise.png',s)
        a=bpy.data.objects[name(1)];bpy.context.view_layer.objects.active=a;a.select_set(True)
        bpy.data.texts.new('START  ·  使用说明').write('16 套程序化核。左上开始，逐行编号 01–16。\nSN 供着色器使用，GN 供几何节点使用。请连接局部位置或 Object 坐标。\n自动时间示例见每块平面的材质或工作台预览修改器。\n')
    if real:save(f)
for key in args:finish(key,True)

