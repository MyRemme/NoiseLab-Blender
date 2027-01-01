"""Blender 5.2 background verification of impact stop and the ring cycle.
Default writes QA/timing.json. Pass -- baseline <directory-of-v3> to record old controls.
The production .blend files are never saved from this script.
"""
from pathlib import Path
import bpy, sys, math, json
import numpy as np

assert bpy.app.background
base=Path(__file__).resolve().parents[1]
OUT=base if (base/'A.blend').is_file() else base/'NoiseLab'
qa=OUT/'QA'
qa.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
baseline=bool(args and args[0]=='baseline')
source=Path(args[1]).resolve() if baseline else OUT
probe=[40,48,55,60,61,62,63,72,76,84]
result={'blender':bpy.app.version_string,'source':'v3' if baseline else 'v3.1',
        'units':'field normalized, coordinates in Blender units, velocity in radians per frame',
        'sample_frames':probe,'failures':[]}
def require(ok,context):
    if not ok:result['failures'].append(context)

def connected(group,key):
    """Require a complete path to an output, not merely an attached wire."""
    graph={}
    for link in group.links:
        if link.is_valid:graph.setdefault(link.from_socket,[]).append(link.to_node)
    st=[g.outputs[key] for g in group.nodes if g.type=='GROUP_INPUT']
    seen=set()
    while st:
        s=st.pop()
        if s in seen:continue
        seen.add(s)
        for n in graph.get(s,[]):
            if n.type=='GROUP_OUTPUT':return True
            st.extend(n.outputs)
    return False

def load(i,letter,key):
    global ob,scene,knob,origin
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(source/(letter+'.blend')),link=False) as (db,to):
        to.objects=[n for n in db.objects if n.startswith(f'{i:03} ')]
    ob,=to.objects
    scene=bpy.context.scene
    scene.collection.objects.link(ob)
    scene.frame_set(1)
    origin=np.array(ob.matrix_world.translation,dtype='f8')
    md=ob.modifiers[0]
    sockets={s.name:s.identifier for s in md.node_group.interface.items_tree if getattr(s,'in_out','')=='INPUT'}
    knob=getattr(md.properties.inputs,sockets[key])
    links={prefix:connected(next(g for g in bpy.data.node_groups if g.name.startswith(prefix+f' {i:03} ')),key)
           for prefix in ('LOOK','FIELD','FX')}
    if not baseline:require(all(links.values()),f'{i} disconnected control')
    return {'name':ob.name,'control':key,'paths_to_outputs':links}

def setknob(x):
    knob.value=float(x)
    ob.update_tag()

def sample(fr):
    scene.frame_set(int(fr),subframe=float(fr-int(fr)))
    dep=bpy.context.evaluated_depsgraph_get()
    dep.update()
    me=ob.evaluated_get(dep).data
    a=np.empty(len(me.vertices),dtype='f')
    b=np.empty(len(a)*3,dtype='f')
    me.attributes['nl_field'].data.foreach_get('value',a)
    me.vertices.foreach_get('co',b)
    records=sorted((tuple(it.persistent_id),np.array(it.matrix_world,dtype='f8')) for it in dep.object_instances
                   if it.is_instance and it.parent and it.parent.original==ob)
    keys=tuple(k for k,v in records)
    assert (keys or ob.name.startswith('009 ')) and len(set(keys))==len(keys)
    mat=np.stack([v for k,v in records]) if records else np.empty((0,4,4),dtype='f8')
    pos=mat[:,:2,3]-origin[:2]
    assert np.isfinite(mat).all() and np.isfinite(a).all() and np.isfinite(b).all()
    return (a.astype('f8'),b.astype('f8'),keys,mat,pos)

def mx(x):return float(np.max(np.abs(x)))
def norm(x):return float(np.linalg.norm(x))
def diff(a,b):
    same=a[2]==b[2]
    # 010 clips individual rays at the edge. For transitions with a different
    # instance count match the surviving trajectories by their invariant,
    # individually randomized world Z, independent of renumbered Blender IDs.
    if same:
        common=len(a[2])
        shift=mx(a[3]-b[3]) if common else 0.
    else:
        assert len(set(a[3][:,2,3]))==len(a[2]) and len(set(b[3][:,2,3]))==len(b[2])
        keys,prev,now=np.intersect1d(a[3][:,2,3],b[3][:,2,3],return_indices=True)
        common=len(keys)
        shift=mx(a[3][prev]-b[3][now]) if common else None
    return {'field':mx(a[0]-b[0]),'mesh':mx(a[1]-b[1]),'ids_equal':same,
            'matrix':shift if same else None,'common_count':common,'common_matrix_delta':shift}

def identical(d):
    return d['ids_equal'] and max(d['field'],d['mesh'],d['matrix'])<1e-7

def speed(a,b):
    assert a[2]==b[2]
    u,v=a[4],b[4]
    return np.arctan2(u[:,0]*v[:,1]-u[:,1]*v[:,0],(u*v).sum(axis=1))

def radial(a):return float(np.median(np.linalg.norm(a[4],axis=1))) if len(a[2]) else 0.

def timeseries(seq,angular):
    rows=[]
    for f,a in seq.items():
        row=[f,len(a[2]),round(float(a[0].mean()),9),round(radial(a),8)]
        if f>1:
            d=diff(seq[f-1],a)
            row += [round(d['field'],9),round(d['mesh'],10),d['ids_equal'],
                    round(d['matrix'],9) if d['ids_equal'] else None]
            if angular:row.append(round(float(speed(seq[f-1],a).mean()),10))
        else:row += [None]*(4+int(angular))
        rows.append(row)
    return rows

def compare(i,key,record):
    a,b=record[.5],record[2]
    checks={str(f):diff(a[f],b[f]) for f in probe}
    if not baseline:
        require(any(d['field']>1e-4 and d['mesh']>1e-7 and
                    (not d['ids_equal'] or d['matrix']>1e-4) for d in checks.values()),f'{i} ineffective {key}')
    return checks

def hold_check(d,seq):
    expected=list(range(61,61+round(d*2)))
    end=expected[-1]
    hits=[f for f in seq if identical(diff(seq[f],seq[61]))]
    require(hits==expected,f'010/{d} peak drawings {hits} expected {expected}')
    pre=diff(seq[60],seq[61])
    post=diff(seq[end],seq[end+1])
    radii=[radial(seq[f]) for f in (60,61,end,end+1)]
    require(radii[0]<radii[1] and radii[2]>radii[3],f'010/{d} missing radial recoil')
    for phase,x in [('before',pre),('after',post)]:
        require(x['field']>1e-5 and x['mesh']>1e-6 and (not x['ids_equal'] or x['matrix']>.0001),
                f'010/{d} no motion {phase} peak')
    return {'peak_frames':hits,'enter':pre,'exit':post,'median_radius_before_peak_last_next':radii,
            'instance_count_at_peak':len(seq[61][2])}

def loop_check(d,seq):
    p=int(120*d)
    target=math.tau/p
    seam=diff(seq[1],seq[p+1])
    require(identical(seam),f'012/{d} first seam')
    # Compare every corresponding frame in two complete turns.
    gaps=[diff(seq[f],seq[f+p]) for f in range(1,p+2)]
    worst={k:max(g[k] for g in gaps) for k in ['field','mesh','matrix']}
    require(worst['field']<.002 and worst['mesh']<.00003 and worst['matrix']<.00001,
            f'012/{d} consecutive revolutions differ')
    angles=np.stack([speed(seq[f-1],seq[f]) for f in range(2,2*p+2)])
    angular_error=mx(angles-target)
    require(angular_error<.00001,f'012/{d} angular velocity deviation')
    # Second-order, one-sided velocity estimates at the join. The star-shaped
    # mask and 32 angular ticks have high curvature, so use fractional frames.
    eps=1/65536
    fr=p+1
    step=p*eps
    before,center,after=sample(fr-step),seq[fr],sample(fr+step)
    earlier,later=sample(fr-2*step),sample(fr+2*step)
    speeds={}
    for label,k in [('field',0),('mesh',1),('matrices',3)]:
        v1=(3*center[k]-4*before[k]+earlier[k])/(2*step)
        v2=(-3*center[k]+4*after[k]-later[k])/(2*step)
        speeds[label]={'left_l2':norm(v1),'right_l2':norm(v2),
                       'relative_mismatch':norm(v2-v1)/max(norm(v2),norm(v1),1e-12)}
        require(max(norm(v1),norm(v2))>1e-5 and speeds[label]['relative_mismatch']<.05,
                f'012/{d} {label} derivative jump')
    jump=diff(seq[1],sample(1+2*p))
    require(identical(jump),f'012/{d} second seam')
    return {'period_frames':p,'frames_1_and_period_plus_1':seam,'frames_1_and_two_periods_plus_1':jump,
            'worst_matching_phase_difference':worst,'count':len(seq[1][2]),'target_rad_per_frame':target,
            'mean_angular_velocity_into_seam':float(angles[p-1].mean()),
            'mean_angular_velocity_out_of_seam':float(angles[p].mean()),
            'max_angular_error_every_instance_every_step':angular_error,
            'subframe_step_in_frames':step,'seam_one_sided_derivatives':speeds}

def pose_check(d,seq):
    # Consecutive holds apply to both the stepped flame and its detached tips.
    interval=round(2*d)
    steps=[(f,diff(seq[f-1],seq[f])) for f in range(2,121)]
    active=[(f,x) for f,x in steps if (f-1)%interval==0 and 30<=f<=92]
    held=[(f,x) for f,x in steps if (f-1)%interval]
    violations=[f for f,x in held if not identical(x)]
    require(not violations,f'009/{d} moving inside a held pose')
    changed=[f for f,x in active if x['field']>1e-4 and x['mesh']>1e-6 and
             (not x['ids_equal'] or x['matrix']>1e-5)]
    require(len(changed)==len(active),f'009/{d} no movement between active drawings')
    return {'drawing_interval':interval,'total_drawings':120//interval,
            'held_frame_transitions':len(held),'violating_frames':violations,
            'expected_active_releases':len(active),'verified_active_release_frames':changed}


def extra_loop(i,d,seq):
    p=int(120*d)
    first=diff(seq[1],seq[p+1])
    second=diff(seq[1],seq[2*p+1])
    require(identical(first) and identical(second),f'{i}/{d} cycle seam')
    gaps=[diff(seq[f],seq[p+f]) for f in range(1,p+2)]
    worst={k:max(x[k] for x in gaps) for k in ['field','mesh','common_matrix_delta']}
    changing=[j+1 for j,x in enumerate(gaps) if not x['ids_equal']]
    require(not changing and worst['field']<.002 and worst['mesh']<.00003 and
            worst['common_matrix_delta']<.00001,f'{i}/{d} shifted phase between turns')
    # Directly test an instance against the intended analytic path. Persistent
    # IDs can be renumbered on edge clipping. Random Z remains invariant.
    xy=seq[1][4]
    seed=int(np.argmin(np.linalg.norm(xy-[0,.37 if i==72 else 0],axis=1)))
    z=seq[1][3][seed,2,3]
    vals=[]
    for f,x in seq.items():
        matches=np.flatnonzero(x[3][:,2,3]==z)
        assert len(matches)<=1
        if i==72:
            assert len(matches)==1
            vals.append(x[4][matches[0]])
        else:
            vals.append(x[3][matches[0],0,0] if len(matches) else 0.)
    vals=np.asarray(vals)
    phase=np.arange(len(vals))*math.tau/p
    if i==72:
        pred=vals[0]+np.stack([.64*np.sin(phase),.37*(np.cos(phase)-1)],axis=1)
        error=mx(pred-vals)
        require(error<.00001,f'{i}/{d} ellipse motion')
        trace={'expected_ellipse_axes':[.64,.37],'max_position_error':error}
    else:
        # At the field center the full scale is 0.00175*(1+sin(theta+phase)).
        # Read the actual instance matrices, fitting only the unknown phase.
        seen=vals>0
        basis=np.stack([np.sin(phase),np.cos(phase)],axis=1)
        sincos=np.linalg.lstsq(basis[seen],vals[seen]/.00175-1,rcond=None)[0]
        pred=.00175*(1+basis@sincos)
        error=mx(vals[seen]-pred[seen])
        hidden=mx(pred[~seen]) if (~seen).any() else 0.
        require(abs(norm(sincos)-1)<.00001 and error<1e-7 and hidden<.000201,
                f'{i}/{d} scale not following the specified harmonic')
        trace={'max_scale_error_when_visible':error,'harmonic_amplitude_ratio':norm(sincos),
               'hidden_count':int((~seen).sum()),'max_predicted_size_when_hidden':hidden}
    # A control period of 60 or 240 must match the 120-frame reference at
    # identical quarter-turn phases. This checks both meshes and particles.
    trace['sample_z']=float(z)
    trace['frames_1_quarter_half_threequarters_end']=[vals[j*p//4].tolist() for j in range(5)]
    return {'period_frames':p,'first_seam':first,'second_seam':second,
            'worst_matching_phase_difference':worst,'id_set_differences':changing,
            'measured_auxiliary_motion':trace}


def phase_check(i,seqs):
    result={}
    for d in (.5,2):
        report={}
        for j in range(5):
            a=seqs[1][j]
            b=seqs[d][j]
            x=diff(a,b)
            require(identical(x),f'{i}/{d} raw frame drift at quarter {j}')
            report[str(j/4)]=x
        result[str(d)]=report
    return result



targets=[(10,'C','停帧'),(12,'D','周期')]
if not baseline:
    targets.extend([(9,'C','姿势保持帧数'),(60,'B','周期'),(72,'B','脉动周期')])
for i,letter,key in targets:
    record=load(i,letter,key)
    result[f'{i:03}']=record
    values={}
    quarters={}
    for d in ([.5,2] if baseline else [.5,1,2]):
        setknob(d)
        last=120 if i in (9,10) else 1+int(240*d)
        seq={f:sample(f) for f in (probe if baseline else range(1,last+1))}
        values[d]={f:seq[f] for f in probe}
        if baseline:continue
        if i in (12,60,72):
            quarters[d]=[seq[1+int(30*d)*j] for j in range(5)]
        if i==9:report=pose_check(d,seq)
        elif i==10:report=hold_check(d,seq)
        elif i==12:report=loop_check(d,seq)
        else:report=extra_loop(i,d,seq)
        skips=[61,last,84,55,63,40,48,1,62,72,60,76]
        report['jump_checks']={str(f):diff(seq[f],sample(f)) for f in skips}
        require(all(identical(x) for x in report['jump_checks'].values()),f'{i}/{d} random access')
        print(i,d,{k:v for k,v in report.items() if k!='jump_checks'},flush=True)
        report['frame_columns']=['frame','instance_count','mean_field','median_radius','field_delta_max',
                                  'mesh_delta_max','ids_equal','matrix_delta_max_if_ids_equal']
        if i==12:report['frame_columns'].append('mean_radians_per_frame')
        report['frames']=timeseries(seq,i==12)
        record[str(d)]=report
    record['same_frame_differences_0.5_vs_2']=compare(i,key,values)
    if quarters:record['same_phase_comparison_to_default']=phase_check(i,quarters)
    print(i,record['paths_to_outputs'],record['same_frame_differences_0.5_vs_2']['63'],flush=True)
path=qa/('timing_v3_baseline.json' if baseline else 'timing.json')
path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(path,'failures:',result['failures'],flush=True)
assert not result['failures']

