import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from assemble import *
from mathutils import Vector
opts=sys.argv[sys.argv.index('--')+1:]
letter=opts[0]
indices=[i for i,r in enumerate(CAT['rows'],1) if r[1][0]==letter] if letter in 'ABCD' else [int(s) for s in opts]
if letter not in 'ABCD':letter='TEST'
scene=start();scene.name='NoiseLab · '+letter;engine(scene);lights(scene)
cols={'A':6,'B':8,'C':8,'D':7}.get(letter,6);nrows=math.ceil(len(indices)/cols)
cam=camera(scene,cols*2.27)
scene.render.resolution_x=cols*372;scene.render.resolution_y=nrows*372
cols_by_tag={}
beg=time.time()
objects=[]
for idx,i in enumerate(indices):
    print('Build',label(i),round(time.time()-beg,2),flush=True)
    kind=CAT['rows'][i-1][2]
    if kind not in cols_by_tag:
        col=bpy.data.collections.new(kind);scene.collection.children.link(col);cols_by_tag[kind]=col
    x=(idx%cols-(cols-1)*.5)*2.245;y=((nrows-1)*.5-idx//cols)*2.245
    m,fx=generate(i)
    obj=tile(i,m,fx,cols_by_tag[kind],(x,y,0));objects.append(obj)
    font=bpy.data.curves.new('ID'+str(i),'FONT')
    if 'NL captions' not in bpy.data.materials:
        capmat=bpy.data.materials.new('NL captions');capmat.use_nodes=True
        use(capmat.node_tree);capmat.node_tree.nodes.clear()
        node('ShaderNodeOutputMaterial',{0:node('ShaderNodeEmission',{0:(.54,.73,.83,1)}).outputs[0]})
    font.materials.append(bpy.data.materials['NL captions'])
    font.body=f'{i:03d}    /    '+kind[:3];font.size=.148;font.align_x='LEFT';font.offset=0
    cap=bpy.data.objects.new('ID '+str(i),font);cols_by_tag[kind].objects.link(cap);cap.location=(x-.973,y-1.16,.01)
scene.frame_set(62);ui(scene);bpy.context.view_layer.objects.active=objects[0];objects[0].select_set(True)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_camera_zoom=4
guide=bpy.data.texts.new('START · 使用说明')
guide.write('NoiseLab   /   '+letter+'\nF12 渲染整页。材质预览模式查看每个色块，空格播放 1–120 帧。\n选中面板，再到扳手图标下改参数。高面数模型请将细分设为 0。\n关闭自动播放后可以调节手动进度。双击材质组进入编辑。\n\n')
for i in indices:
    r=CAT['rows'][i-1];guide.write(label(i)+'    '+r[2]+'\n'+r[7]+'\n'+r[8]+'\n\n')
scene.render.filepath='//Previews/Atlas_'+letter+'.png'
def test(fr):
    scene.frame_set(fr)
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    fields={}
    for obj in objects:
        e=obj.evaluated_get(dg);me=e.data;i=obj['编号'];assert 'nl_field' in me.attributes,(i,list(me.attributes))
        ar=np.empty(len(me.vertices),np.float32)
        me.attributes['nl_field'].data.foreach_get('value',ar);assert np.isfinite(ar).all()
        fields[i]=ar.copy()
    return fields
a=test(18);b=test(62);c=test(96)
for i in indices:
    print('QA',i,*(round(float(k),5) for k in (np.min(b[i]),np.max(b[i]),np.std(b[i]),np.mean(abs(a[i]-b[i]))+np.mean(abs(c[i]-b[i])))))
scene.frame_set(62)
print('Time',time.time()-beg)
bpy.ops.wm.save_as_mainfile(filepath=str((OUT if letter!='TEST' else ROOT/'work')/(letter+'.blend')),compress=True)

