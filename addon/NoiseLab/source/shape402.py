"""Sample each production FIELD node directly in an isolated in-memory GN modifier.
The 188 radius is recovered from sampled radial profiles, independent of the depth hash.
The 203 comparison treats every pendulum as an independent disk plus a straight strand.
Blender 5.2.2: -b --factory-startup --offline-mode --disable-autoexec -t 3 --python-exit-code 1 --python R402/verify/shape.py
"""
import bpy,numpy as np,time,json,hashlib,math
from pathlib import Path
assert bpy.app.background
folder=Path(__file__).resolve().parent
assert folder in Path(bpy.utils.user_resource('CONFIG')).resolve().parents
src=folder.parent/'NoiseLab'/'F.blend'
begin=time.monotonic()
def log(*x):print(round(time.monotonic()-begin,1),*x,flush=True)
def digest():
    with src.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
B=bpy.data
scene=bpy.context.scene
cases=[(1.,0.),(1.,2.37),(.73,0.),(1.35,-1.37)]
output={'blender':bpy.app.version_string,'source':src.name,'sha256':digest(),
    'scope':'Actual paired FIELD 188/203 in temporary GN point-sampler. Each configuration plays all 120 frames. Progress = (frame - 1)/120. No material render. Samples use the emitted weight output before palette mapping, avoiding color noise. Local test positions are divided by the input scale to track the same emitters.',
    '188_method':'For each of 16 emitters, use 24 spokes at 93 radial positions. Infer focus from center emission. Use the descending half-core/full-rim threshold to recover the edge radius on every spoke. Test angular variation across whole radial profile, edge spread, peak strength, zero weight near the lattice border, inferred radius bounds.',
    '203_method':'At twelve analytic centers, sample 24 directions and 13 radii including 0.045. Also sample 49 axial positions at 7 horizontal offsets on each wire. Compare the measured emitted weights with a reference using every adjacent and non-adjacent pendulum. Wire center must stay continuously lit through to the cap. Detect boundary crossing explicitly.',
    'runs':[]}
with B.libraries.load(str(src),link=False) as (source,dst):
    dst.node_groups=[g for g in source.node_groups if g.startswith(('FIELD 188 ','FIELD 203 '))]
groups={int(g.name.split()[1]):g for g in dst.node_groups}
assert set(groups)=={188,203}
def make(i,count):
    mesh=B.meshes.new('qa');mesh.vertices.add(count)
    obj=B.objects.new('qa',mesh);scene.collection.objects.link(obj)
    group=B.node_groups.new('sampler','GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):group.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    nn=group.nodes.new;link=group.links.new
    gi=nn('NodeGroupInput');go=nn('NodeGroupOutput')
    nd=nn('GeometryNodeGroup');nd.node_tree=groups[i]
    link(nn('GeometryNodeInputPosition').outputs[0],nd.inputs[0])
    for name in ('尺度','种子'):
        read=nn('GeometryNodeInputNamedAttribute');read.data_type='FLOAT';read.inputs['Name'].default_value=name
        link(read.outputs['Attribute'],nd.inputs[name])
        att=mesh.attributes.new(name=name,type='FLOAT',domain='POINT')
        vals=np.repeat(np.array([s if name=='尺度' else k for s,k in cases],np.float32),count//len(cases))
        att.data.foreach_set('value',vals)
    store=nn('GeometryNodeStoreNamedAttribute');store.domain='POINT';store.data_type='FLOAT'
    store.inputs['Name'].default_value='qa_value'
    link(gi.outputs[0],store.inputs['Geometry']);link(nd.outputs['发光'],store.inputs['Value']);link(store.outputs[0],go.inputs[0])
    assert all(l.is_valid for l in group.links)
    mod=obj.modifiers.new('probe','NODES');mod.node_group=group
    coords=np.zeros((len(cases),count//len(cases),3),'f')
    vals=np.empty(count,'f')
    def run(frame,points=None):
        if points is not None:
            for j,(scale,seed) in enumerate(cases):coords[j,:,:2]=points/scale
            mesh.vertices.foreach_set('co',coords.flatten());mesh.update()
        nd.inputs['进度'].default_value=(frame-1)/120.
        group.update_tag();obj.update_tag();scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get();dg.update()
        m=obj.evaluated_get(dg).data
        assert len(m.vertices)==count
        m.attributes['qa_value'].data.foreach_get('value',vals)
        assert np.isfinite(vals).all()
        return vals.reshape(len(cases),-1).copy()
    return run,obj

def metrics188():
    u,v=np.meshgrid(np.arange(-2,2),np.arange(-2,2))
    cx=u+.5+.035*np.sin(u*5.37+v*1.76);cy=v+.5+.035*np.sin(v*4.13-u*2.37)
    centers=np.column_stack((cx.flatten(),cy.flatten()))
    radii=np.arange(93)*.005
    angles=np.arange(24)*math.tau/24.
    spokes=np.column_stack((np.cos(angles),np.sin(angles)))
    points=(centers[:,None,None,:]+spokes[None,:,None,:]*radii[None,None,:,None])/2.83
    pts=points.reshape(-1,2)
    ev,obj=make(188,len(pts)*len(cases))
    rows=[[] for _ in cases]
    for f in range(1,121):
        data=ev(f,pts if f==1 else None).reshape(len(cases),16,24,93)/1.18
        focus=np.clip((data[:,:,:,0]-.46)/.47,0,1)
        edge=.5*(.46+.47*focus)+(.51-.33*focus)
        idx=np.max(np.where(data>=edge[...,None],np.arange(93),-1),axis=-1)
        idx=np.clip(idx,0,91)
        def take(ind):return np.take_along_axis(data,ind[...,None],axis=-1)[...,0]
        a,b=take(idx),take(idx+1)
        bound=(idx+np.clip((a-edge)/np.maximum(1.e-8,a-b),0,1))*.005
        for j in range(len(cases)):
            peak=float(data[j].max(axis=-1).min())
            variation=float(np.ptp(data[j],axis=1).max())
            spread=float(np.ptp(bound[j],axis=1).max())
            rows[j].append(dict(frame=f,radial_spread=spread,angular_delta=variation,
                min_edge=float(bound[j].min()),max_edge=float(bound[j].max()),
                min_peak=peak,border_max=float(abs(data[j,:,:,-1]).max())))
        if f%40==0:log(188,f,rows[0][-1])
    B.objects.remove(obj,do_unlink=True)
    for (scale,seed),frames in zip(cases,rows):
        stats={k:(min if k.startswith('min_') else max)(d[k] for d in frames) for k in frames[0] if k!='frame'}
        good=stats['radial_spread']<.00025 and stats['angular_delta']<.001 and stats['min_edge']>.032 and stats['max_edge']<.406 and stats['min_peak']>.6 and stats['border_max']<1.e-5
        output['runs'].append(dict(id=188,scale=scale,seed=seed,summary=stats,samples=len(pts)*120,frames=frames,passed=good))

def ss(a,b,x):
    v=np.clip((x-a)/(b-a),0.,1.);return v*v*(3-2*v)
def centers203(js,z):
    origin=(js+.5)/6.43;length=np.maximum(.29,1.11+.047*js)
    shift=.075/1.34*np.sin(math.tau*z*(1.97+.09*js))
    return origin,length,shift
def metrics203():
    js=np.arange(-6,6)
    ang=np.arange(24)*math.tau/24
    r=np.array([0.,.016,.029,.033,.036,.039,.042,.045,.048,.051,.054,.057,.064])
    offsets=np.stack((np.cos(ang),np.sin(ang)),axis=-1)[:,None,:]*r[None,:,None]
    ts=np.linspace(0.,1.,49)
    dx=np.array([-.009,-.0065,-.003,0,.003,.0065,.009])
    def prepare(z):
        x,L,sh=centers203(js,z)
        centers=np.column_stack((x+sh,.8-L))
        points=centers[:,None,None,:]+offsets[None,:,:,:]
        u=x[:,None,None]+sh[:,None,None]*ts[None,:,None]+dx[None,None,:]
        v=np.broadcast_to(.8-L[:,None,None]*ts[None,:,None],u.shape)
        wires=np.stack((u,v),axis=-1)
        return np.concatenate((points.reshape(-1,2),wires.reshape(-1,2))),points
    initial,_=prepare(0.)
    ev,obj=make(203,len(cases)*len(initial))
    rows=[[] for _ in cases]
    for f in range(1,121):
        z=(f-1)/120.
        points,disks=prepare(z);u,v=points.T
        actual=ev(f,points)
        # Reference uses the independent union of all 16 plausible contributors.
        line=np.zeros(len(u));weight=line.copy()
        for cx,L,shift in zip(*centers203(np.arange(-8,8),z)):
            h=np.clip((.8-v)/L,0.,1.)
            dist=np.hypot(u-cx-shift*h,v-.8+L*h)
            line=np.maximum(line,1-ss(.0065*.48,.0065,dist))
            d=np.hypot(u-cx-shift,v-.8+L)
            weight=np.maximum(weight,1-ss(.033,.057,d))
        expected=.47*weight+.14*line*(1-weight)
        nd=disks.shape[0]*disks.shape[1]*disks.shape[2]
        across=np.floor(disks[...,0]*6.43)!=js[:,None,None]
        for j in range(len(cases)):
            a=actual[j];delta=abs(a-expected)
            wt=(a-.14*line)/(.47-.14*line)
            field=wt[:nd].reshape(disks.shape[:-1])
            cross=delta[:nd].reshape(disks.shape[:-1])[across]
            wires=a[nd:].reshape(len(js),len(ts),len(dx))
            rows[j].append(dict(frame=f,delta_max=float(delta.max()),delta_mean=float(delta.mean()),
                    center_min=float(wires[:,:,3].min()),radius_mid_error=float(abs(field[:,:,7]-.50).max()),
                    angular_delta=float(np.ptp(field,axis=1).max()),crossing_count=int(cross.size),
                    crossing_error=float(cross.max()) if cross.size else 0.))
        if f%40==0:log(203,f,rows[0][-1])
    B.objects.remove(obj,do_unlink=True)
    for (scale,seed),frames in zip(cases,rows):
        stats={k:(min if k=='center_min' else sum if k=='crossing_count' else max)(d[k] for d in frames) for k in frames[0] if k!='frame'}
        good=stats['delta_max']<.0002 and stats['center_min']>.139 and stats['radius_mid_error']<.001 and stats['angular_delta']<.001 and stats['crossing_count']>0
        output['runs'].append(dict(id=203,scale=scale,seed=seed,summary=stats,samples=len(initial)*120,frames=frames,passed=good))

metrics188();metrics203()
output['passed']=all(r['passed'] for r in output['runs'])
output['total_samples']=sum(r['samples'] for r in output['runs'])
assert digest()==output['sha256']
(folder/'shapes.json').write_text(json.dumps(output,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
log(output['passed'],output['total_samples'])
assert output['passed']
