"""Read-only regression witness for the original V3 release.
Run blender -b --factory-startup --python-exit-code 1 --python check_baseline.py -- PATH_TO_ORIGINAL_NOISELAB
The original .blend projects are never saved. The report is for V3 only.
"""
import bpy
import numpy as np
import hashlib
import json
from pathlib import Path
import sys

assert bpy.app.background
library = Path(sys.argv[sys.argv.index('--') + 1]).resolve(strict=True)
base = Path(__file__).resolve().parents[1]
output = (base if (base/'A.blend').is_file() else base/'NoiseLab') / 'QA'
output.mkdir(parents=True, exist_ok=True)
frames = [40, 48, 55, 60, 61, 62, 63, 72, 76, 84]
levels = [0.5, 2.0]
manual_frames = [61, 64, 90, 120]
report = dict(release='V3', blender=bpy.app.version_string, frames=frames,
              tested_values=levels, cases={},
              comparison='Pair by full persistent_id and random_id in each frame. Compare all 16 world matrix elements. IDs describe evaluated instances, not source particle identities across time.')

def sample(obj, frame):
    obj.update_tag()
    bpy.context.scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    graph.update()
    mesh = obj.evaluated_get(graph).data
    field = np.empty(len(mesh.vertices), dtype=np.float32)
    coords = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.attributes['nl_field'].data.foreach_get('value', field)
    mesh.vertices.foreach_get('co', coords)
    records = []
    for item in graph.object_instances:
        if item.is_instance and item.parent and item.parent.original == obj:
            records.append((tuple(item.persistent_id) + (item.random_id,), tuple(tuple(r) for r in item.matrix_world)))
    records.sort()
    ids = [r[0] for r in records]
    matrices = np.asarray([r[1] for r in records], dtype=np.float32).reshape((-1,4,4))
    assert len(ids) == len(set(ids))
    assert field.size and all(np.isfinite(a).all() for a in [field, coords, matrices])
    return field, coords, ids, matrices

def compare(a, b):
    def delta(x,y):
        return float(np.abs(x-y).max(initial=0)) if x.shape == y.shape else None
    return {'nl_field_max_abs': delta(a[0],b[0]),
            'vertices_max_abs': delta(a[1],b[1]),
            'id_sets_equal': a[2]==b[2],
            'matrix_max_abs': delta(a[3],b[3]) if a[2]==b[2] else None}

def unchanged(diff):
    return diff['id_sets_equal'] and all(diff[key]==0 for key in ['nl_field_max_abs','vertices_max_abs','matrix_max_abs'])

def linked(name, param):
    g = next(g for g in bpy.data.node_groups if g.name.startswith(name+' '))
    sockets = [s for n in g.nodes if n.type=='GROUP_INPUT' for s in n.outputs if s.name==param]
    assert sockets
    return any(s.is_linked for s in sockets)

for cat, i, param in [('A',1,'火星寿命'),('C',10,'停帧'),('D',12,'周期')]:
    path = library / (cat+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    obj = next(o for o in bpy.context.scene.objects if o.get('编号')==i)
    mod = obj.modifiers[0]
    sockets = {s.name:s.identifier for s in mod.node_group.interface.items_tree if getattr(s,'in_out','')=='INPUT'}
    def set_input(key, value):
        cell = getattr(mod.properties.inputs, sockets[key])
        cell.value = value
        obj.update_tag()
        assert abs(cell.value-value) < 1e-6
    def sequence(value):
        set_input(param, value)
        return [sample(obj,f) for f in frames]
    low, high = [sequence(x) for x in levels]
    diff = {f:compare(a,b) for f,a,b in zip(frames, low, high)}
    moving = sum(a[2]!=b[2] or not np.array_equal(a[3],b[3]) for a,b in zip(low,low[1:]))
    key = f'{i:03}'
    case = report['cases'][key] = dict(project=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        control=param,field_linked=linked('FIELD '+key,param),look_linked=linked('LOOK '+key,param),
        n_instances_by_level=[[len(x[2]) for x in batch] for batch in (low,high)],
        comparisons=diff, identical_frames=sum(unchanged(x) for x in diff.values()),
        auto_instance_changes_of_9=moving)
    print('V3',key,'identical frames',case['identical_frames'],'of',len(frames),'auto movement',moving,flush=True)
    if i==1:
        set_input(param,1.)
        set_input('自动播放',False)
        set_input('手动进度',.5)
        data=[sample(obj,f) for f in manual_frames]
        manual=case['manual_at_0.5']=dict(frames=manual_frames,n_instances=[len(x[2]) for x in data],
            comparisons_to_61={f:compare(data[0],x) for f,x in zip(manual_frames,data)})
        print('V3 001 manual',manual['n_instances'],flush=True)
report['all_v3_symptoms_reproduced']=all(c['identical_frames']==len(frames) and not c['field_linked'] and c['auto_instance_changes_of_9']>0 for c in report['cases'].values()) and manual['n_instances']==[154]*4 and all(unchanged(x) for x in manual['comparisons_to_61'].values())
(output/'baseline_v3.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
assert report['all_v3_symptoms_reproduced']
print('V3 baseline reproduced.')

