"""Render Cycles contact sheets, actual material stills, and indexed motion panels."""
import sys,time,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from assemble import *
args=sys.argv[sys.argv.index('--')+1:]
assert bpy.app.background
def configure(s):
    s.render.use_persistent_data=True
    pr=bpy.context.preferences.addons.get('cycles').preferences
    pr.compute_device_type='OPTIX';pr.get_devices()
    for d in pr.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in pr.devices):s.cycles.device='GPU'
    for ma in bpy.data.materials:
        if hasattr(ma.cycles,'emission_sampling'):ma.cycles.emission_sampling='NONE'
    if hasattr(s.world.cycles,'sampling_method'):s.world.cycles.sampling_method='NONE'
    s.cycles.use_light_tree=True
    s.cycles.max_bounces=0;s.cycles.samples=3
def go(s,file):
    s.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
def main(letter,mode):
    bpy.ops.wm.open_mainfile(filepath=str(OUT/(letter+'.blend')))
    s=bpy.context.scene;configure(s)
    tiles=sorted([o for o in s.objects if o.get('编号') is not None],key=lambda o:o['编号'])
    cam=s.camera
    if mode in ['atlas','all','test']:
        s.render.resolution_x=s.render.resolution_x//372*324;s.render.resolution_y=s.render.resolution_y//372*324
        s.cycles.samples=12;s.world.color=(.011,.014,.022)
        go(s,OUT/'Previews'/('Atlas_'+letter+'.png'))
    if mode in ['stills','all','test']:
        s.render.resolution_x=s.render.resolution_y=512
        cam.data.ortho_scale=1.994;s.cycles.samples=10
        for ii,o in enumerate(tiles):
            ident=o['编号'];cam.location.x=o.location.x;cam.location.y=o.location.y
            if ident in (1,11,65,113):s.frame_set({1:44,11:32,65:87,113:78}[ident])
            else:s.frame_set(62)
            go(s,OUT/'Previews'/f'{ident:03}.png')
            if mode=='test' and ii==2:break
    if mode in ['movie','all','timing']:
        s.world.color=(.011,.014,.022)
        s.render.resolution_x=1280;s.render.resolution_y=720
        for ma in bpy.data.materials:
            if not ma.node_tree:continue
            for nn in ma.node_tree.nodes:
                if nn.type=='BUMP':nn.inputs['Strength'].default_value=.068
        cam.location=(0,0,19);cam.data.ortho_scale=9.43;s.cycles.samples=3
        # 8 simultaneously animated samples per shot.
        dest=ROOT/'work'/('reel'+letter);dest.mkdir(exist_ok=True)
        cap={int(ob.name[3:6]):ob for ob in s.objects if ob.name.startswith('ID ') and ob.type=='FONT'}
        count=math.ceil(len(tiles)/8)
        for block in range(count):
            items=tiles[block*8:block*8+8]
            if len(items)==1 and block:
                items=tiles[block*8-3:block*8+8]
            for j,o in enumerate(tiles):
                o.hide_render=o not in items;txt=cap[o['编号']];txt.hide_render=o.hide_render
                if o.hide_render:continue
                j=items.index(o)
                dx=(j%4-(min(len(items),4)-1)*.5)*2.31;dy=(.5-j//4)*2.43+.13 if len(items)>4 else .14
                o.location=(dx,dy,0)
                txt.location=(dx-.975,dy-1.21,.02);txt.data.size=.175
            for step in range(36):
                s.frame_set(1+round(118*step/35))
                go(s,dest/f'{block*36+step+1:04}.png')
                if mode=='timing' and step==3:return
for k in args[0]:main(k,args[1])

