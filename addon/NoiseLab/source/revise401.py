"""Targeted revision only. Use on a separate copy of 4.0."""
from pathlib import Path
import sys,bpy
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from build40 import make_field,label,OUT
assert bpy.app.background
bpy.context.preferences.filepaths.save_version=0
for k,i in [('G',211),('H',247)]:
    dest=OUT/(k+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=True,use_scripts=False)
    groups=bpy.data.node_groups
    for isgeo in [False,True]:
        name=('FIELD ' if isgeo else 'LOOK ')+label(i)
        old=groups[name]; old.name='old '+name
        spec=lambda tree:[(n.name,n.in_out,n.identifier,n.socket_type) for n in tree.interface.items_tree]
        fresh=make_field(i,isgeo)
        assert spec(old)==spec(fresh)
        old.user_remap(fresh)
        old.use_fake_user=False
        assert old.users==0,(old.name,old.users)
        groups.remove(old)
        print('SWAP',name,len(fresh.nodes))
    obj=next(o for o in bpy.context.scene.objects if o.get('编号')==i)
    trees=[obj.active_material.node_tree,obj.modifiers[0].node_group]
    for tree in trees:
        assert all(link.is_valid for link in tree.links)
        sub=next(n for n in tree.nodes if n.type=='GROUP' and n.node_tree.name.endswith(label(i)))
        missing=[s.name for s in sub.inputs if s.enabled and not s.is_linked]
        assert missing==(['观察方向'] if tree==trees[1] else []),missing
        if missing:assert tuple(sub.inputs['观察方向'].default_value)==(0,0,1)
    bpy.context.scene.frame_set(61)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('SWAP_OK')