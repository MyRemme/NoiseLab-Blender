"""Post-save QA of real instance-domain attributes, transient identity and field agreement."""
import bpy, sys, json, math
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
assert bpy.app.background
base=Path(__file__).resolve().parents[1]
out=base if (base/'A.blend').is_file() else base/'NoiseLab'
qa=out/'QA';qa.mkdir(exist_ok=True)
results={'Blender':bpy.app.version_string,
    'method':'Read the instance pointcloud and transform matrices on the evaluated modifier. Local coordinates, frame 1 starts at t=0. No caching or in-memory alteration of the tested node groups.',
    'time_unit':'frame at 24 fps','cases':{}}
def read(a,key='value',count=1,dtype=np.float32):
    ar=np.empty(len(a.data)*count,dtype=dtype)
    a.data.foreach_get(key,ar)
    return ar if count==1 else ar.reshape(-1,count)
def maxdiff(a,b):
    return float(np.max(np.abs(a-b),initial=0))
def load(case):
    global obj,mod,fx,s,keys,tree,raw_bvh
    if case=='A':
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(out/'A.blend'),link=False) as (src,dst):
            dst.objects=[n for n in src.objects if n.startswith('001 ')]
        obj,=dst.objects
        bpy.context.scene.collection.objects.link(obj)
    else:
        bpy.ops.wm.open_mainfile(filepath=str(out/'Shot_001.blend'))
        obj=next(o for o in bpy.context.scene.objects if o.get('编号')==1)
    mod=obj.modifiers[0];fx=mod.node_group
    s=bpy.context.scene
    keys={pin.name:getattr(mod.properties.inputs,pin.identifier) for pin in fx.interface.items_tree
          if getattr(pin,'in_out','')=='INPUT' and pin.name!='几何'}
    tree=next(n.node_tree for n in fx.nodes if n.type=='GROUP' and n.node_tree.name.startswith('FIELD 001'))
    raw_bvh=BVHTree.FromPolygons([v.co for v in obj.data.vertices],[tuple(p.vertices) for p in obj.data.polygons])
    assert keys['暂停帧数'].value==0 and keys['自动播放'].value
    assert all(n.inputs[x].is_linked for n in fx.nodes if n.type=='GROUP' and n.node_tree==tree for x in ['尺度','种子','脉宽','溶解进度','火星寿命','热度'])
    ma=obj.data.materials[0]
    look=next(n for n in ma.node_tree.nodes if n.type=='GROUP' and n.node_tree.name.startswith('LOOK 001'))
    assert all(look.inputs[x].is_linked for x in ['尺度','种子','脉宽','溶解进度','火星寿命','热度'])
    assert any(n.type=='ATTRIBUTE' and n.attribute_name=='NL_ember_heat' and n.attribute_type=='INSTANCER' for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes)
def setp(**kw):
    for name,val in kw.items():keys[name].value=val
    obj.update_tag()
def take(fr):
    s.frame_set(fr)
    dep=bpy.context.evaluated_depsgraph_get();dep.update()
    e=obj.evaluated_get(dep)
    gs=e.evaluated_geometry();pc=gs.instances_pointcloud()
    mesh=e.data
    d={'f':fr,'field':read(mesh.attributes['nl_field']),'rock':read(mesh.attributes['arrival']),
       'surface':np.asarray([mesh.attributes['nl_'+str(j)].data[0].value for j in range(7)]),
       'front':float(mesh.attributes['nl_0'].data[0].value)}
    assert np.allclose(d['surface'][1:],[keys[k].value for k in ['尺度','种子','脉宽','热度','溶解进度','火星寿命']],atol=1e-6)
    if not pc or len(pc.points)==0:
        d.update(ids=np.array([],np.int32),n=0)
        return d
    a=pc.attributes
    ids=read(a['NL_ember_id'],dtype=np.int32)
    assert np.array_equal(ids,read(a['id'],dtype=np.int32)) and len(np.unique(ids))==len(ids)
    ix=np.argsort(ids);d.update(ids=ids[ix],n=len(ix))
    for short,k in [('age','age_frames'),('life','life_frames'),('heat','ember_heat'),('birth','birth_frame'),('rad','radius'),('arrival','arrival')]:
        d[short]=read(a['NL_'+k])[ix]
    for short,k in [('site','birth_position'),('normal','birth_normal'),('launch','launch_position')]:
        d[short]=read(a['NL_'+k],'vector',3)[ix]
    m=read(a['instance_transform'],'value',16)[ix].reshape(-1,4,4).transpose(0,2,1)
    d['m']=m;d['pos']=m[:,:3,3]
    assert np.isfinite(m).all()
    assert maxdiff(np.linalg.norm(m[:,:3,0],axis=1),d['rad'])<1e-6
    assert np.all((d['age']>=0)&(d['age']<d['life'])&(d['heat']>0))
    if keys['自动播放'].value:assert maxdiff(d['age']+d['birth'],fr)<.00003
    return d
def eq(a,b):
    assert np.array_equal(a['ids'],b['ids']),(a['f'],b['f'])
    for k in ['field','rock','surface']+(['m','age','heat','birth','life','site','launch'] if a['n'] else []):
        assert maxdiff(a[k],b[k])<1e-6,(a['f'],b['f'],k,maxdiff(a[k],b[k]))
def overlap(a,b):
    _,x,y=np.intersect1d(a['ids'],b['ids'],return_indices=True)
    assert len(x)
    return x,y
def align(d):
    # Re-evaluate the ROCK group independently on an isolated vertex mesh at
    # the measured birth coordinates. Controls come from the published nl_*
    # attributes of the rock surface, not the parameters on the emitter.
    probes=bpy.data.meshes.new('reference')
    probes.from_pydata(d['site'].tolist(),[],[])
    ob=bpy.data.objects.new('reference',probes);s.collection.objects.link(ob)
    grp=bpy.data.node_groups.new('reference','GeometryNodeTree')
    for side in ('INPUT','OUTPUT'):grp.interface.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
    n=grp.nodes.new('NodeGroupInput');geo=n.outputs[0]
    pos=grp.nodes.new('GeometryNodeInputPosition').outputs[0]
    def evaluator():
        g=grp.nodes.new('GeometryNodeGroup');g.node_tree=tree
        grp.links.new(pos,g.inputs[0])
        for j,x in enumerate(d['surface']):g.inputs[j+1].default_value=float(x)
        return g
    first=evaluator()
    progress=grp.nodes.new('ShaderNodeMath');progress.operation='DIVIDE'
    grp.links.new(first.outputs['到达时刻'],progress.inputs[0]);progress.inputs[1].default_value=float(d['surface'][5])
    second=evaluator();grp.links.new(progress.outputs[0],second.inputs[1])
    for label,socket in [('arr',first.outputs['到达时刻']),('height',second.outputs['高度']),('opacity',second.outputs['可见度']),('life',first.outputs['寿命帧数'])]:
        store=grp.nodes.new('GeometryNodeStoreNamedAttribute');store.domain='POINT';store.data_type='FLOAT'
        store.inputs['Name'].default_value=label
        grp.links.new(geo,store.inputs[0]);grp.links.new(socket,store.inputs['Value']);geo=store.outputs[0]
    grp.links.new(geo,grp.nodes.new('NodeGroupOutput').inputs[0])
    ob.modifiers.new('reference','NODES').node_group=grp
    dep=bpy.context.evaluated_depsgraph_get();dep.update()
    attrs=ob.evaluated_get(dep).data.attributes
    arr=read(attrs['arr']);h=read(attrs['height']);life=read(attrs['life']);alpha=read(attrs['opacity'])
    origin=d['site']+d['normal']*((h-.5)*keys['起伏'].value)[:,None]
    raw=arr/d['surface'][5]*keys['时长（帧）'].value
    born=1+raw+np.where(raw>keys['暂停起帧'].value-2,keys['暂停帧数'].value,0.)
    err={'arrival':maxdiff(arr,d['arrival']),'life_frames':maxdiff(life,d['life']),'birth_frame':maxdiff(born,d['birth']),
         'launch_local':maxdiff(origin,d['launch']),'site_to_mesh':max(raw_bvh.find_nearest(p)[3] for p in d['site']),
         'alpha_at_crossing_range':[float(alpha.min()),float(alpha.max())]}
    assert max(err[k] for k in ('arrival','life_frames','birth_frame','launch_local','site_to_mesh'))<.0001,err
    assert alpha.min()>.40 and alpha.max()<.44,err
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(probes);bpy.data.node_groups.remove(grp)
    return err
def run(case):
    load(case)
    report={'name':obj.name,'control':mod.name,'profiles':[]}
    for seed,scale,width,speed,stop,hold in [(0.,1.,1.,1.,61,36),(2.,1.,1.,1.,61,36),(2.,1.35,.7,1.16,50,34)]:
        print(case,seed,scale,stop,flush=True)
        setp(种子=seed,尺度=scale,脉宽=width,溶解进度=speed,暂停起帧=stop,暂停帧数=hold,火星寿命=1.)
        # Include all scheduled emission frames, not only snapshots of a pause.
        end=120+hold
        frames=list(range(30 if speed==1 else 25,end+1))
        summary=[];seen=set();last=set();snaps={}
        active_at_stop=set();new_after=set()
        keep={stop-1,stop,stop+3,stop+12,stop+25,stop+hold-1,stop+hold,stop+hold+6,stop+hold+11}
        for f in frames:
            d=take(f);ids=set(d['ids'].tolist());born=ids-last
            assert not (born & seen),('repeat',f,case)
            if d['n']:
                assert not np.any((d['birth']>stop-1)&(d['birth']<=stop+hold-1))
                assert np.all(d['birth']<=f+.00001)
            if f==stop-1:active_at_stop=set(ids);front=d
            if stop<=f<stop+hold:
                assert not born and ids<=last and maxdiff(d['field'],front['field'])==0 and d['front']==front['front']
                if f>=stop+24:assert not ids
            if f>=stop+hold:new_after.update(born)
            if f in keep:snaps[f]=d
            summary.append([f,round(d['front'],7),len(ids),len(born),round(float(d['heat'].sum()),6) if ids else 0])
            seen.update(ids);last=ids
        assert not last and active_at_stop and new_after and not (new_after & active_at_stop)
        a,b=snaps[stop-1],snaps[stop+3]
        x,y=overlap(a,b)
        motion=np.linalg.norm(a['pos'][x]-b['pos'][y],axis=1)
        assert np.all(motion>0) and np.all(b['heat'][y]<a['heat'][x]) and np.all(b['rad'][y]<a['rad'][x])
        assert maxdiff(a['site'][x],b['site'][y])<1.e-6
        assert maxdiff(a['birth'][x],b['birth'][y])<1.e-6
        order=[stop+hold+6,stop+3,stop-1,stop+hold-1,stop,stop+hold,stop+25,stop+hold+11]
        for f in order:eq(snaps[f],take(f))
        tail=snaps[stop+hold+6]
        assert tail['n'] and tail['front']>a['front']
        def rec(s,j):
            return {key:np.asarray(s[key][j]).tolist() for key in ('ids','site','launch','birth','age','heat','rad','m')}
        line=dict(seed=seed,scale=scale,width=width,speed=speed,pause=[stop,stop+hold-1],resume=stop+hold,
                  series_columns=['frame','front','active','new','total_heat'],series=summary,
                  distinct_births=len(seen),duplicate_births=0,paused_births=0,restarted_births=len(new_after),
                  before_and_after_counts=[a['n'],b['n'],snaps[stop+25]['n'],tail['n']],
                  moving_cooling_shrinking=len(x),min_local_motion=float(motion.min()),
                  sample=[rec(a,x[0]),rec(b,y[0])],jump_frames=order,jumps_reproducible=True,
                  pre_alignment=align(a),post_alignment=align(tail))
        if seed==0:initial=a
        elif scale==1:
            x,y=overlap(initial,a)
            changed=maxdiff(initial['birth'][x],a['birth'][y]);rockdelta=maxdiff(initial['rock'],a['rock'])
            assert rockdelta>.001 and changed>.001 and maxdiff(initial['site'][x],a['site'][y])<1.e-6
            line['seed_test']={'shared_sites':len(x),'max_timing_change_frames':changed,'max_surface_arrival_change':rockdelta}
        report['profiles'].append(line)
    setp(种子=0.,尺度=1.,脉宽=1.,溶解进度=1.,暂停起帧=61,暂停帧数=0)
    probe=[40,48,55,60,61,62,63,72,76,84]
    comp=[]
    for f in probe:
        setp(火星寿命=.5);a=take(f)
        setp(火星寿命=2.);b=take(f)
        x,y=overlap(a,b)
        assert len(y)==a['n']<=b['n'] and maxdiff(b['life'][y],4*a['life'][x])<1.e-5,(f,len(y),a['n'],b['n'],maxdiff(b['life'][y],4*a['life'][x]))
        assert maxdiff(a['birth'][x],b['birth'][y])==0 and np.all(b['heat'][y]>a['heat'][x])
        comp.append(dict(frame=f,short=a['n'],long=b['n'],max_field_delta=maxdiff(a['field'],b['field']),
                        max_matrix_delta=maxdiff(a['m'][x],b['m'][y]),max_heat_delta=maxdiff(a['heat'][x],b['heat'][y])))
    assert sum(c['long']>c['short'] for c in comp)>=8 and all(c['max_matrix_delta']>0 for c in comp),comp
    report['lifetime_0.5_vs_2']=comp
    setp(火星寿命=1.)
    assert not take(120)['n']
    at61=take(61)
    setp(自动播放=False,手动进度=.5,暂停帧数=36)
    for f in (61,64,90,120):eq(at61,take(f))
    report['manual_freeze_frames']=[61,64,90,120]
    report['manual_identical_count']=at61['n']
    print('PASS',case,report['profiles'][0]['before_and_after_counts'],flush=True)
    return report
for tag in ('A','Shot_001'):
    results['cases'][tag]=run(tag)
    (qa/'embers.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),encoding='utf8')
