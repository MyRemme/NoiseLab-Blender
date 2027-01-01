"""Reopen every library and run Blender-side procedural field, animation, and asset validation."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from assemble import *
assert bpy.app.background
if (ROOT/'A.blend').is_file():OUT=ROOT
(OUT/'QA').mkdir(exist_ok=True)
seen=set();dyn=[];extra=[];counters={}
for stem in ['01_Noise','A','B','C','D']:
    bpy.ops.wm.open_mainfile(filepath=str(OUT/(stem+'.blend')))
    s=bpy.context.scene
    assets=[id for id in [*bpy.data.node_groups,*bpy.data.materials,*s.objects] if id.asset_data]
    print(stem,len(assets),'previews',sum(bool(id.preview and id.preview.image_size[0]) for id in assets),flush=True)
    assert all(id.preview and id.preview.image_size[0] for id in assets)
    assert all(im.packed_file or im.type not in {'IMAGE','MULTILAYER'} for im in bpy.data.images)
    assert all(k.is_valid for g in bpy.data.node_groups for k in g.links)
    if stem.startswith('01'):
        assert len(assets)==32
        continue
    objects={o['编号']:o for o in s.objects if '编号' in o}
    assert len(assets)==3*len(objects)
    byid={}
    for i,o in objects.items():
        assert i not in seen
        seen.add(i)
        r=CAT['rows'][i-1]
        m=o.data.materials[0]
        assert m.asset_data and o.asset_data and o.modifiers[0].node_group.asset_data
        assert all(k.is_valid for k in m.node_tree.links)
        assert not any(k.type=='TEX_IMAGE' for k in m.node_tree.nodes)
        for geo in [False,True]:
            g=bpy.data.node_groups[title(i,geo)]
            mods={n.node_tree.name for n in g.nodes if n.type=='GROUP'}
            assert all(name(j,geo) in mods for j in map(int,r[5].split('+'))),(i,mods)
        fx=o.modifiers[0].node_group
        if any(n.bl_idname=='GeometryNodeInstanceOnPoints' for n in fx.nodes):extra.append(i)
    for frame in (1,18,45,62,83,110,121):
        s.frame_set(frame)
        dep=bpy.context.evaluated_depsgraph_get();dep.update()
        for i,o in objects.items():
            ev=o.evaluated_get(dep);me=ev.data
            assert len(me.vertices)>0 and 'nl_field' in me.attributes and 'NL_RGB' in me.color_attributes
            vals=np.empty(len(me.vertices),'f');me.attributes['nl_field'].data.foreach_get('value',vals)
            assert np.isfinite(vals).all() and min(vals)>-.001 and max(vals)<1.001
            byid.setdefault(i,[]).append(vals)
    for i,li in byid.items():
        delta=float(np.mean(np.ptp(np.array(li),axis=0)))
        if delta<.0001:print('NO MOTION',i)
        else:dyn.append(i)
        counters[str(i)]={'frames':len(li),'amplitude':round(delta,6),'instances':i in extra}
        if i==12:print('Loop',float(abs(li[-1]-li[0]).max()))
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data:
            for d in m.node_tree.animation_data.drivers:
                assert d.driver.is_valid,m.name
    print('scene',stem,'checked',len(objects),'total',len(seen),flush=True)
assert seen==set(range(1,141))
print('Verified',len(seen),len(dyn),len(extra))
assert len(dyn)==140
(OUT/'QA'/'verified.json').write_text(json.dumps(counters),encoding='utf8')

