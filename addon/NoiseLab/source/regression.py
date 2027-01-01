"""Independent control and geometry regression for the G/H NPR panels.
Run in an isolated Blender 5.2.2 profile, from the same unpacked project root:
blender -b --factory-startup --offline-mode --disable-autoexec -t 3 --python-exit-code 1 --python R401/verify/regression.py -- old oldall split all
Only files in this verification directory are written, never a .blend file.
old     R40/NoiseLab/G.blend and H.blend establish reference arrays and controls.
oldall  R40/All/NoiseLab_268.blend is checked against old.
split   R401/NoiseLab/G.blend and H.blend are checked against old.
all     R401/All/NoiseLab_268.blend is checked against old and split.
"""
import json,sys,time,hashlib,bpy
import numpy as np
from pathlib import Path

assert bpy.app.background
HERE=Path(__file__).resolve().parent
assert HERE in Path(bpy.utils.user_resource('CONFIG')).resolve().parents
ROOT=HERE.parents[1]
OLD=ROOT/'R40';NEW=ROOT/'R401'
TARGETS={211,247}
start=time.monotonic()
def say(*args):print(round(time.monotonic()-start,2),*args,flush=True)
def sha(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(file):return json.loads(file.read_text(encoding='utf8'))
def write(file,val):file.write_text(json.dumps(val,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
def encode(arr):return hashlib.sha256(arr.tobytes()).hexdigest()
def snap_text(folder):
    p=folder/'blender_assets.cats.txt'
    lines=[line.split(':',2) for line in p.read_text(encoding='utf8').splitlines() if ':' in line]
    return {x[0]:x[1] for x in lines},sha(p)
def delta(ar,br):
    assert ar.shape==br.shape
    d=np.abs(ar-br)
    return {'field_peak':float(d[...,0].max()),'xyz_peak':float(d[...,1:].max()),
            'field_mean':float(d[...,0].mean()),'xyz_mean':float(d[...,1:].mean())}
def peak(d):return max(d['field_peak'],d['xyz_peak'])
def to_array(dg,obj):
    me=obj.evaluated_get(dg).data
    n=len(me.vertices)
    assert n>400 and me.attributes['nl_field'].domain=='POINT'
    f=np.empty(n,np.float32);xyz=np.empty((n,3),np.float32)
    me.vertices.foreach_get('co',xyz.reshape(-1));me.attributes['nl_field'].data.foreach_get('value',f)
    assert np.isfinite(xyz).all() and np.isfinite(f).all(),obj.name
    assert any(m and m.name.startswith(str(obj['编号'])) for m in me.materials)
    return np.column_stack((f,xyz))
def tests():
    q=[(f'auto_{n}',n,None,None) for n in [1,22,31,37,61,83,98,120]]
    q.extend([('duration_240',61,'时长（帧）',240.),('manual_25',83,'手动进度',.25),
              ('hold_a',19,'手动进度',.50),('hold_b',119,'手动进度',.50)])
    for nm,vals in [('种子',[2.37]),('尺度',[.73]),(0,[.5,1.5]),(1,[.5,1.5]),(2,[.5,1.5]),
                    ('光向角',[17.]),('光源仰角',[-26.]),('描边宽度',[0.,.32])]:
        for v in vals:
            for n in (37,61,83):q.append((str(nm)+'='+str(v)+'@'+str(n),n,nm,v))
    return q
CASES=tests()

def inspect(s,family,rows,cats):
    bpy.context.window.scene=s
    objs={ob['编号']:ob for ob in s.objects if ob.asset_data}
    assert len(objs)==32 and set(objs)=={int(r[0]) for r in rows if r[1][0]==family}
    meta={};sockets={};defaults={};knobs={}
    for i,ob in objs.items():
        mod=ob.modifiers[0];grp=mod.node_group;mat=ob.active_material
        assert ob.name==mat.name==str(i)+'  '+rows[i-1][3]+' · '+rows[i-1][4]
        assert grp.name=='FX '+ob.name
        assets={}
        for role,idb in [('02 材质',mat),('03 几何特效',grp),('04 成套面板',ob)]:
            uid=idb.asset_data.catalog_id
            expected='/'.join((role,rows[i-1][1],rows[i-1][2]))
            assert cats[uid]==expected,(i,idb.name,uid,expected)
            assert idb.preview and min(idb.preview.image_size)>0,(i,idb.name)
            assets[role]=[uid,cats[uid],idb.name]
        items=[p for p in grp.interface.items_tree if getattr(p,'in_out',None)=='INPUT' and p.name!='几何']
        controls=[(p.name,p.socket_type,p.identifier,p.default_value,getattr(p,'min_value',None),getattr(p,'max_value',None)) for p in items]
        sockets[i]={p.name:getattr(mod.properties.inputs,p.identifier) for p in items}
        defaults[i]={key:sock.value for key,sock in sockets[i].items()}
        knobs[i]=rows[i-1][8].split('、')
        assert len(knobs[i])==3 and all(k in sockets[i] for k in knobs[i])
        assert defaults[i]['自动播放'] and defaults[i]['时长（帧）']==120
        meta[str(i)]={'assets':assets,'parameters':[list(c) for c in controls],'panel_defaults':defaults[i],
            'knobs':knobs[i],'world_matrix':[list(v) for v in ob.matrix_world]}
    n=len(next(iter(objs.values())).data.vertices)
    shapes={}
    for j,(lbl,fr,knob,target) in enumerate(CASES):
        for i,ob in objs.items():
            override={}
            if knob is not None:
                key=knobs[i][knob] if isinstance(knob,int) else knob
                override[key]=target
                if key=='手动进度':override['自动播放']=False
            changed=False
            for name,socket in sockets[i].items():
                val=override.get(name,defaults[i][name])
                if abs(float(socket.value)-float(val))>1.e-7:
                    socket.value=val;changed=True
            if changed:ob.update_tag()
        s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get();dg.update()
        for i,ob in objs.items():
            arr=to_array(dg,ob)
            if not j:shapes[i]=np.empty((len(CASES),*arr.shape),np.float32)
            shapes[i][j]=arr
    return meta,shapes

def assess(mode):
    assert mode in ['old','oldall','split','all']
    baseline=mode=='old';combined=mode.endswith('all')
    root=OLD if mode.startswith('old') else NEW
    folder=root/('All' if combined else 'NoiseLab')
    rows=read(root/'NoiseLab/source/catalog.json')['rows']
    cats,catsha=snap_text(folder)
    report={'blender':bpy.app.version_string,'target':mode,'files':{'blender_assets.cats.txt':catsha},
            'scope':'Native evaluated meshes on all NPR panels, object coordinates, modifier socket order, types, identifiers, limits and values, names, asset IDs and catalog paths, thumbnail presence. No material appearance comparison.',
            'values':'Exactly equal floats required across versions for 62 non-targets, and across split and combined for all 64. Intended edit IDs 211 and 247 may differ only between versions.',
            'cases':CASES,'panels':{},'failures':[]}
    def fail(i,what):
        report['failures'].append([i,what]);say('FAIL',i,what)
    for fam in 'GH':
        path=folder/('NoiseLab_268.blend' if combined else fam+'.blend')
        if not combined or fam=='G':
            report['files'][path.name]=sha(path)
            bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
            assert not bpy.data.libraries
            if combined:
                marked=[x for ids in (bpy.data.objects,bpy.data.node_groups,bpy.data.materials) for x in ids if x.asset_data]
                assert len(marked)==836
                assert all(m.asset_data.catalog_id in cats for m in marked)
                report['combined_asset_count']=len(marked)
        scene=next(s for s in bpy.data.scenes if s.name.startswith(fam)) if combined else bpy.context.scene
        metadata,arrays=inspect(scene,fam,rows,cats)
        refs=[] if baseline else (['old','split'] if mode=='all' else ['old'])
        cached={ref:read(HERE/f'{ref}_{fam}.json') for ref in refs}
        if mode in ('old','split'):write(HERE/f'{mode}_{fam}.json',metadata)
        for i,arr in sorted(arrays.items()):
            key=str(i)
            panel={'name':metadata[key]['assets']['04 成套面板'][2],'finite':True,'vertices':arr.shape[1],
                   'array_sha256':encode(arr),'parameter_count':len(metadata[key]['parameters']),'checks':{}}
            if mode in ('old','split'):np.save(HERE/f'{mode}_{i}.npy',arr,allow_pickle=False)
            panel['timing_errors']={a:peak(delta(arr[j],arr[ref])) for a,j,ref in (
                  ('duration',8,2),('manual',9,2),('hold',10,11),('hold_vs_frame61',10,4))}
            if max(panel['timing_errors'].values())>2.e-5:fail(i,'timing')
            panel['control_response']={}
            for j in range(12,len(CASES),3):
                d=delta(arr[j:j+3],arr[3:6]);label=CASES[j][0].split('@')[0]
                panel['control_response'][label]=d['field_peak']
                if d['field_peak']<=1.e-6:fail(i,'inactive '+label)
            for ref in refs:
                before=np.load(HERE/f'{ref}_{i}.npy',allow_pickle=False)
                m0=cached[ref][key];m1=metadata[key]
                changed=[k for k in m0 if m0[k]!=m1[k]]
                d=delta(before,arr)
                d['unequal_cases']=[CASES[j][0] for j in range(len(CASES)) if not np.array_equal(before[j],arr[j])]
                d['metadata_differences']=changed
                d['exact']=not (d['unequal_cases'] or changed)
                panel['checks'][ref]=d
                if changed:fail(i,'metadata '+ref+' '+str(changed))
                if not d['exact'] and not (mode in ('split','all') and ref=='old' and i in TARGETS):fail(i,'numeric '+ref)
            report['panels'][key]=panel
        say(mode,fam,len(arrays),'checked')
    summary={'panels':len(report['panels']),'mesh_evaluations':len(report['panels'])*len(CASES),
             'parameters':sum(i['parameter_count'] for i in report['panels'].values()),
             'control_tests':sum(len(i['control_response']) for i in report['panels'].values()),
             'max_timing_error':max(max(i['timing_errors'].values()) for i in report['panels'].values()),
             'passed':not report['failures']}
    for ref in refs:
        summary['different_from_'+ref]=[int(i) for i,v in report['panels'].items() if not v['checks'][ref]['exact']]
    report['summary']=summary
    write(HERE/('regression_'+mode+'.json'),report)
    say(mode,summary)
    assert summary['passed'],report['failures']
for mode in sys.argv[sys.argv.index('--')+1:] or ['old','oldall','split','all']:assess(mode)
