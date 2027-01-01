"""Verify the packed images, drivers, format and node links in the finished shots."""
import bpy
from pathlib import Path
assert bpy.app.background
base=Path(__file__).resolve().parents[1]
out=base if (base/'A.blend').is_file() else base/'NoiseLab'
for i in [1,5,9]:
    bpy.ops.wm.open_mainfile(filepath=str(out/f'Shot_{i:03}.blend'))
    s=bpy.context.scene
    assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1,120,24,1920,1080,100)
    assert not len(bpy.data.libraries) and s.camera
    assert all(im.packed_file or im.type not in {'IMAGE','MULTILAYER'} for im in bpy.data.images)
    assert any(im.packed_file and tuple(im.size)==(1920,1080) for im in bpy.data.images)
    trees=list(bpy.data.node_groups)+[m.node_tree for m in bpy.data.materials if m.node_tree]
    assert all(l.is_valid for t in trees for l in t.links)
    assert all(g.node_tree for t in trees for g in t.nodes if g.type=='GROUP')
    for f in (1,48,80,120):
        s.frame_set(f)
        bpy.context.evaluated_depsgraph_get().update()
        for block in [*trees,*s.objects,s]:
            if block.animation_data:
                for driver in block.animation_data.drivers:
                    assert driver.driver.is_valid,(block.name,driver.data_path)
    print('OK',i,len(trees),'node trees',len(s.objects),'objects',s.render.filepath)

