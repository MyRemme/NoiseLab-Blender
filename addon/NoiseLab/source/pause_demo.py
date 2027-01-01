"""Side-by-side Cycles verification. Operates on a disposable copy in memory."""
import bpy,sys,json
from pathlib import Path
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
out=root/'NoiseLab';dest=root/'work'/'pause'
dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(out/'Shot_001.blend'))
s=bpy.context.scene
s.frame_set(60)
rock=next(o for o in s.objects if o.get('编号')==1)
# Hold the hero's independent turntable motion for a fixed-camera comparison.
pose=rock.matrix_world.copy()
rock.animation_data_clear()
rock.matrix_world=pose
for ob in s.objects:
    if ob.type=='MESH' and ob!=rock:ob.hide_render=True
with bpy.data.libraries.load(str(out/'A.blend'),link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n.startswith('001 ')]
tile,=dst.objects
s.collection.objects.link(tile)
tile.location=(-2.62,0,0)
for ob in (tile,rock):
    mod=ob.modifiers[0]
    for key,val in [('暂停起帧',61),('暂停帧数',36)]:
        getattr(mod.properties.inputs,mod.node_group.interface.items_tree[key].identifier).value=val
    ob.update_tag()
s.camera.data.ortho_scale=5.24
s.camera.location.x=-1.31
s.render.resolution_x=1280;s.render.resolution_y=520;s.render.resolution_percentage=100
s.render.use_compositing=False
s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.use_light_tree=False;s.cycles.use_animated_seed=False;s.cycles.samples=4;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=32
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=8
for ma in bpy.data.materials:
    if hasattr(ma.cycles,'emission_sampling'):ma.cycles.emission_sampling='NONE'
pr=bpy.context.preferences.addons.get('cycles').preferences
pr.compute_device_type='OPTIX';pr.get_devices()
for d in pr.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU' if '--gpu' in sys.argv and any(d.use for d in pr.devices) else 'CPU'
frames=[]
def counts(o,dep):
    e=o.evaluated_get(dep)
    gs=e.evaluated_geometry()
    pc=gs.instances_pointcloud()
    return len(pc.points) if pc else 0
for j,f in enumerate(range(36,156,2)):
    s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get();dep.update()
    ca,cr=counts(tile,dep),counts(rock,dep)
    frames.append([f,ca,cr])
    if f in (60,64,86):print('MEASURED',f,ca,cr,flush=True)
    s.render.filepath=str(dest/f'{j:03}.png')
    bpy.ops.render.render(write_still=True)
    if '--test' in sys.argv and j==0:break
(dest/'counts.json').write_text(json.dumps(frames),encoding='utf8')
