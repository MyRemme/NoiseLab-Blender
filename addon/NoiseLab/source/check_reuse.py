"""Append FX groups into fresh scenes and test them on a new curved mesh."""
import bpy,numpy as np
from pathlib import Path
assert bpy.app.background
base=Path(__file__).resolve().parents[1]
out=base if (base/'A.blend').is_file() else base/'NoiseLab'
done=set()
for cat in 'ABCD':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(out/(cat+'.blend')),link=False) as (src,to):
        to.node_groups=[n for n in src.node_groups if n.startswith('FX ')]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.9)
    ob=bpy.context.object
    scene=bpy.context.scene
    for fx in to.node_groups:
        i=int(fx.name.split()[1])
        assert i not in done
        mod=ob.modifiers.new('Test','NODES')
        mod.node_group=fx
        sockets={s.name:s.identifier for s in fx.interface.items_tree if getattr(s,'in_out','')=='INPUT'}
        def adjust(name,value):
            getattr(mod.properties.inputs,sockets[name]).value=value
        adjust('细分',0)
        def field(f):
            ob.update_tag()
            scene.frame_set(f)
            dep=bpy.context.evaluated_depsgraph_get()
            dep.update()
            me=ob.evaluated_get(dep).data
            assert any(m and m.name.startswith(f'{i:03}') for m in me.materials),i
            ar=np.empty(len(me.vertices),np.float32)
            me.attributes['nl_field'].data.foreach_get('value',ar)
            assert np.isfinite(ar).all() and ar.size>0
            return ar
        a=field(48)
        if i in (1,5,9,12):
            adjust('自动播放',False)
            adjust('手动进度',.4)
            b=field(28)
            c=field(64)
            assert np.allclose(b,c,atol=.00001),i
            adjust('种子',2.)
            d=field(64)
            print('Control test',i,'manual hold',np.max(abs(b-c)),'seed response',round(float(np.mean(abs(c-d))),5))
        done.add(i)
        ob.modifiers.remove(mod)
    print(cat,len(to.node_groups),'appended FX groups OK',flush=True)
assert done==set(range(1,141))
print('Verified',len(done),'FX on new geometry')

