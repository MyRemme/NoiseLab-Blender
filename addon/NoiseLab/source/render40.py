"""Cycles / OptiX in background. 8 elements per exposure, camera aligned pixel for pixel."""
import bpy,sys,time,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
work=root.parent/'work'
assert bpy.app.background
st=time.time()
def shot(s,path):
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
def render(k,mode):
    bpy.ops.wm.open_mainfile(filepath=str(root/(k+'.blend')))
    s=bpy.context.scene
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='OPTIX';p.get_devices()
        for dev in p.devices:dev.use=dev.type=='OPTIX'
        if any(d.use for d in p.devices):s.cycles.device='GPU'
    except Exception as e:print('CPU fallback',str(e))
    s.render.engine='CYCLES'
    s.cycles.max_bounces=0;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
    s.cycles.use_light_tree=False;s.render.use_persistent_data=True
    s.world.cycles.sampling_method='NONE'
    for m in bpy.data.materials:
        m.cycles.emission_sampling='NONE'
    s.render.image_settings.compression=4
    tiles=sorted([ob for ob in s.objects if '编号' in ob],key=lambda o:o['编号'])
    assert len(tiles)==32
    cam=s.camera;cam.location=(0,0,18)
    dest=work/('v'+k);dest.mkdir(exist_ok=True,parents=True)
    still=mode in ('stills','test')
    if still:
        s.cycles.samples=7 if k in 'EF' else 5
        w,h=2048,1024
        cam.data.ortho_scale=8
        step=2
    else:
        s.cycles.samples=2 if k in 'EF' else 1
        w,h=1280,720
        cam.data.ortho_scale=9.46
        step=2.365
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    print('DEVICE',k,mode,s.cycles.device,flush=True)
    for block in range(4):
        for idx,ob in enumerate(tiles):ob.hide_render=ob.hide_viewport=not (idx//8==block)
        obs=tiles[block*8:block*8+8]
        for j,ob in enumerate(obs):
            x=(j%4-1.5)*step
            y=(.5-j//4)*(2 if still else 2.48)+(0 if still else .15)
            ob.location=(x,y,0)
        if still:
            s.frame_set(62)
            shot(s,dest/('still%d.png'%block))
            if mode=='test':break
        else:
            frames=36
            for j in range(frames):
                s.frame_set(1+int(round(j*119/(frames-1))))
                shot(s,dest/('%04d.png'%(block*frames+j+1)))
        print('PAGE',k,block,round(time.time()-st,1),flush=True)
    print('RENDER_OK',k,mode,round(time.time()-st,1),flush=True)
args=sys.argv[sys.argv.index('--')+1:]
for k in args[1:]:render(k,args[0])
