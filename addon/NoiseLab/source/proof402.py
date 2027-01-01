"""Render matched camera, bare shader and complete modifier test swatches."""
import bpy,sys,math,time,json
from pathlib import Path
assert bpy.app.background
lib=Path(__file__).resolve().parents[1]
work=lib.parent/'work'
out=work/'swatches';out.mkdir(exist_ok=True,parents=True)
def setup(s):
    s.render.engine='CYCLES'
    s.render.resolution_x=s.render.resolution_y=512
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.camera.data.ortho_scale=2
    s.cycles.max_bounces=0;s.cycles.samples=7
    s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
    s.cycles.use_light_tree=False;s.render.use_persistent_data=True
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='OPTIX';p.get_devices()
        for dev in p.devices:dev.use=dev.type=='OPTIX'
        if any(d.use for d in p.devices):s.cycles.device='GPU'
    except Exception as e:print(e)
    for material in bpy.data.materials:material.cycles.emission_sampling='NONE'
    s.world.cycles.sampling_method='NONE'
def series(root,version,i):
    file=root/('E.blend' if i<173 else 'F.blend')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=bpy.context.scene;setup(s)
    obj=next(ob for ob in s.objects if ob.get('编号')==i)
    for o in s.objects:
        if o.type not in ('CAMERA','LIGHT') and o!=obj:o.hide_render=True
    md=obj.modifiers[0];grp=md.node_group
    def update(k,v):
        socket=grp.interface.items_tree[k]
        getattr(md.properties.inputs,socket.identifier).value=v
        n=next(n for n in obj.active_material.node_tree.nodes if n.label==k and n.type=='VALUE')
        n.outputs[0].default_value=v
    obj.location=(0,0,0);s.camera.location=(0,0,18)
    for idx,(scale,seed,frm) in enumerate([(1,0,62),(.73,-2.25,36),(1.55,4.25,87)]):
        update('尺度',scale);update('种子',seed)
        for tag in ['mat','fx']:
            md.show_render=tag=='fx'
            obj.update_tag();s.frame_set(frm);bpy.context.view_layer.update()
            s.render.filepath=str(out/f'{i}_{version}_{tag}_{idx}.png')
            bpy.ops.render.render(write_still=True)
    print('COMPLETE',file,i,flush=True)
families=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for k in (143,147,151,167,170,188,203):
    if not families or ('E' if k<173 else 'F') in families:series(lib,'402',k)
