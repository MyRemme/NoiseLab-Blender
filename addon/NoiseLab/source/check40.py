"""Blender 5.2+ native control sweep, no saves to source .blend.
blender -b -t 3 --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 --python source/check40.py
Inputs: E/F/G/H.blend and source/catalog.json in the release folder.
Output: QA/controls_40.json. This checks native geometry data, not rendered pixels.
"""
import bpy,sys,time,json,hashlib
from pathlib import Path
import numpy as np
assert bpy.app.background
base=Path(__file__).resolve().parents[1]
catalog=json.loads((base/'source'/'catalog.json').read_text(encoding='utf8'))['rows']
output=base/'QA'/'controls_40.json'
output.parent.mkdir(exist_ok=True)
report={'blender':bpy.app.version_string,'tested_ids':[141,268],
        'methods':{'timing':'Auto 1, 31, 37, 61, 83, 97, 121 at 120-frame duration. Auto 61 at 240 must equal normal 31. Manual .5 at 18 and 97 must equal auto 61. Manual .25 at 97 must equal auto 31.',
                   'controls':'Change one input per object. Compare all vertices at frames 37, 61 and 83 against same-frame defaults. Peak is the largest individual absolute scalar or XYZ component. Values include maximum frame mean as well. Different gauges use input units.',
                   'bounds':'Finite nl_field, NL_RGB and evaluated mesh coordinates. Require max field delta >1e-6 for movement and each control, and max coordinate delta >1e-7 for automatic movement. Maximum matching error allowed 2e-5. Changes of geometry which do not affect nl_field are reported separately.',
                   'scope':'Original asset panels, native modifiers. No rendering, no external objects, no scripts from .blend files. Coordinates are in object space.'},
        'checks':{},'families':{},'failed':[]}
started=time.time()
def compare(ref,test):
    f=abs(ref[0]-test[0])
    d=abs(ref[1]-test[1])
    return [float(f.max()),float(f.mean()),float(d.max()),float(d.mean())]
def values(seq):
    v=np.asarray(seq).max(axis=0)
    return {k:float('%.8g'%n) for k,n in zip(('field_max','field_mean','xyz_max','xyz_mean'),v)}
def check(family):
    file=base/(family+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    objects={int(ob['编号']):ob for ob in scene.objects if '编号' in ob}
    ids=sorted(objects)
    assert len(ids)==32 and ids==[int(r[0]) for r in catalog if r[1][0]==family]
    npr=family in 'GH'
    info=report['checks']
    def fail(i,label):
        report['failed'].append([i,label])
        print('FAIL',i,label,flush=True)
    fields={}
    states={}
    controls={}
    for i in ids:
        ob=objects[i];mod=ob.modifiers[0]
        assert mod.type=='NODES' and mod.node_group.name.startswith('FX '+str(i))
        fields[i]={p.name:getattr(mod.properties.inputs,p.identifier) for p in mod.node_group.interface.items_tree
                   if getattr(p,'in_out',None)=='INPUT' and p.name!='几何'}
        states[i]={key:v.value for key,v in fields[i].items()}
        knobs=catalog[i-1][8].split('、')
        assert len(set(knobs))==3
        controls[i]=[(key,v) for key in knobs for v in (.5,1.5)]
        controls[i]+=[('种子',2.37),('尺度',.73)]
        if npr:controls[i]+=[('光向角',17.),('光源仰角',-26.),('描边宽度',.0),('描边宽度',.32)]
        assert states[i]['自动播放'] and states[i]['时长（帧）']==120
        assert all(states[i][knob]==1 for knob in knobs)
        info[i]={'name':ob.name,'controls':{},'timing':{},'finite':True}
    def sample(frame,fn=None):
        for i in ids:
            selected=fn(i) if fn else {}
            changed=False
            for name,sock in fields[i].items():
                val=selected.get(name,states[i][name])
                if abs(float(sock.value)-float(val))>1e-7:
                    sock.value=val;changed=True
            if changed:objects[i].update_tag()
        scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get();dg.update()
        result={}
        for i in ids:
            mesh=objects[i].evaluated_get(dg).data
            n=len(mesh.vertices);assert n>400
            assert any(m and m.name.startswith(str(i)) for m in mesh.materials),i
            f=np.empty(n,'f');co=np.empty(n*3,'f');rgb=np.empty(4*n,'f')
            mesh.attributes['nl_field'].data.foreach_get('value',f)
            mesh.vertices.foreach_get('co',co)
            mesh.attributes['NL_RGB'].data.foreach_get('color',rgb)
            if not (np.isfinite(co).all() and np.isfinite(f).all() and np.isfinite(rgb).all()):
                info[i]['finite']=False
                raise ArithmeticError((i,frame))
            result[i]=(f,co)
        return result
    frames=(37,61,83)
    original={fr:sample(fr) for fr in (1,31,37,61,83,97,121)}
    long=sample(61,lambda i:{'时长（帧）':240.})
    hold1=sample(18,lambda i:{'自动播放':False,'手动进度':.5})
    hold2=sample(97,lambda i:{'自动播放':False,'手动进度':.5})
    seek=sample(97,lambda i:{'自动播放':False,'手动进度':.25})
    for i in ids:
        f=original[61][i][0]
        info[i]['vertices']=len(f)
        info[i]['field_61']={key:float('%.7g'%func(f)) for key,func in [('min',np.min),('max',np.max),('std',np.std)]}
        motion=values([compare(original[61][i],original[fr][i]) for fr in original if fr!=61])
        timings=info[i]['timing']
        timings['auto']=motion
        if motion['field_max']<=1.e-6 or motion['xyz_max']<=1.e-7:fail(i,'auto')
        for name,ref,got in [('duration_match',original[31],long),('manual_match',original[61],hold1),('manual_hold',hold1,hold2),('manual_seek',original[31],seek)]:
            d=values([compare(ref[i],got[i])]);timings[name]=d
            if max(d.values())>2.e-5:fail(i,name)
    for k in range(len(controls[ids[0]])):
        def select(i):
            name,current=controls[i][k]
            return {name:current}
        probes={fr:sample(fr,select) for fr in frames}
        for i in ids:
            key,current=controls[i][k]
            diffs=[compare(original[fr][i],probes[fr][i]) for fr in frames]
            item=values(diffs)
            item['field_by_frame']=[float('%.7g'%row[0]) for row in diffs]
            info[i]['controls'].setdefault(key,{})[str(current)]=item
            if item['field_max']<=1.e-6:fail(i,key+'='+str(current))
    report['families'][family]={'size':len(ids),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'evaluations_per_asset':11+3*len(controls[ids[0]])}
    print('Family',family,len(ids),'checked in',round(time.time()-started,1),'s total',flush=True)

for family in 'EFGH':
    check(family)
assert sorted(report['checks'])==list(range(141,269))
report['summary']={'panels':len(report['checks']),'evaluated_meshes':sum(a['size']*a['evaluations_per_asset'] for a in report['families'].values()),'failed_checks':len(report['failed']),'passed':not report['failed']}
output.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
print('SUMMARY',report['summary'],flush=True)
assert not report['failed'],report['failed']
