"""Validate the saved all-in-one library and pack its standalone ZIP."""
import bpy,json,sys,time,hashlib,zipfile
import numpy as np
from pathlib import Path
assert bpy.app.background
HERE=Path(__file__).resolve().parent;B=bpy.data
out=HERE/'NoiseLab_268.blend';cats=HERE/'blender_assets.cats.txt'
bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=True,use_scripts=False)
assert len(B.scenes)==9 and not B.libraries
assert not [o.name for o in B.user_map() if o.library is not None]
assets=[x for arr in (B.node_groups,B.objects,B.materials) for x in arr if x.asset_data]
paths={l.split(':')[0]:l.split(':')[1] for l in cats.read_text(encoding='utf8').splitlines() if ':' in l}
assert len(assets)==836,len(assets)
assert len([g for g in B.node_groups if g.name.startswith(('SN ','GN '))])==32
for x in assets:
    assert x.asset_data.catalog_id in paths,x.name
    assert x.preview and min(x.preview.image_size)>0,x.name
print('asset counts and thumbnails OK',flush=True)
result={'version':bpy.app.version_string,'assets':len(assets),'scenes':{},'external_libraries':len(B.libraries),'catalog_paths':len(paths)}
ids=set();sub=set()
for sc in B.scenes:
    family=sc.name[0]
    if family=='N':continue
    bpy.context.window.scene=sc
    obs={int(o['编号']):o for o in sc.objects if o.asset_data}
    for i,obj in obs.items():
        assert i not in ids;ids.add(i)
        for v in (obj,obj.modifiers[0].node_group,obj.active_material):
            name=paths[v.asset_data.catalog_id].split('/')[-1];sub.add(name)
            assert name.startswith(family),name
        assert obj.modifiers[0].node_group.name=='FX '+obj.name
        assert obj.active_material.name==obj.name
    def read(f):
        sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();dg.update()
        data={}
        for i,obj in obs.items():
            mesh=obj.evaluated_get(dg).data
            v=np.empty(len(mesh.vertices),'f')
            mesh.attributes['nl_field'].data.foreach_get('value',v)
            assert len(v)>0 and np.isfinite(v).all()
            data[i]=v
        return data
    va=read(22);vb=read(61);vc=read(98)
    changes={str(i):round(float(max(abs(va[i]-vb[i]).max(),abs(vc[i]-vb[i]).max())),8) for i in obs}
    print('CHECK',family,len(obs),min(changes.values()),flush=True)
    result['scenes'][sc.name]={'count':len(obs),'field_max_motion_22_61_98':changes}
assert ids==set(range(1,269)) and len(sub)==32
result['subgroups']=len(sub);result['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
verify=HERE/'verification.json';verify.write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
archive=HERE/'NoiseLab_All_268.zip'
with zipfile.ZipFile(archive,'w') as z:
    for f in [out,cats,verify,HERE/'使用说明.txt']:
        z.write(f,'NoiseLab_All_268/'+f.name)
with zipfile.ZipFile(archive) as z:assert not z.testzip()
print('ALL_VALIDATED',archive,archive.stat().st_size,flush=True)
