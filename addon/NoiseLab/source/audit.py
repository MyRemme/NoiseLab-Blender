"""Audit actual .blend graphs without writing to them. Blender 5.2.2 background mode.
    blender -b --factory-startup --python-exit-code 1 --python src/audit.py
Optionally run first with -- --baseline PATH_TO_OLD_NOISELAB to establish a V3 reference.
"""
import bpy,sys,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
root=Path(__file__).resolve().parents[1]
flags=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
old='--baseline' in flags
current=root if (root/'01_Noise.blend').is_file() else root/'NoiseLab'
folder=(root.parent/'NoiseLab') if old else current
if old and len(flags)>flags.index('--baseline')+1:
    folder=Path(flags[flags.index('--baseline')+1]).resolve(strict=True)
if old and folder.resolve()==current.resolve():
    raise ValueError('Supply --baseline PATH_TO_OLD_NOISELAB separately from the new library')
qa=current/'QA';qa.mkdir(parents=True,exist_ok=True)
tag='v3' if old else 'v31'
assert bpy.app.background
hashes={}
stems=['01_Noise','A','B','C','D','Shot_001','Shot_005','Shot_009']
def reachable(tree,cache):
    """Follow active links backwards. For nested groups, use dependencies of the particular output."""
    if tree in cache:return cache[tree]
    sources=defaultdict(list)
    for edge in tree.links:
        if edge.is_valid and not edge.is_muted and edge.to_socket.enabled and edge.from_socket.enabled:
            sources[edge.to_socket].append(edge.from_socket)
    memo={}
    def visit(sock):
        if sock in memo:return memo[sock]
        memo[sock]=set()
        if not sock.is_output:
            for parent in sources[sock]:memo[sock].update(visit(parent))
        elif sock.node.type=='GROUP_INPUT':
            memo[sock].add(sock.identifier)
        else:
            n=sock.node
            if n.type=='GROUP' and n.node_tree:
                deps=reachable(n.node_tree,cache).get(sock.identifier,())
                inputs=[x for x in n.inputs if x.identifier in deps]
            else:inputs=n.inputs
            for x in inputs:memo[sock].update(visit(x))
        return memo[sock]
    active=next((n for n in tree.nodes if n.type=='GROUP_OUTPUT' and n.is_active_output),None)
    result={out.identifier:visit(out) for out in active.inputs if out.bl_idname!='NodeSocketVirtual'} if active else {}
    cache[tree]=result
    return result

def scan(tree,cache):
    routes=reachable(tree,cache)
    names={p.identifier:p.name for p in tree.interface.items_tree if p.item_type=='SOCKET' and p.in_out=='OUTPUT'}
    pins=[p for p in tree.interface.items_tree if p.item_type=='SOCKET' and p.in_out=='INPUT']
    raw={e.from_socket.identifier for e in tree.links if e.from_node.type=='GROUP_INPUT'}
    hits={p.name:[names[o] for o,inputs in routes.items() if p.identifier in inputs] for p in pins}
    reserved=[p.name for p in pins if p.name=='时间' and '静态组' in p.description and not hits[p.name]]
    broken=[p.name for p in pins if not hits[p.name] and p.name not in reserved]
    return dict(links=len(tree.links),inputs=len(pins),outputs_by_input=hits,
        unlinked=[p.name for p in pins if p.identifier not in raw],reserved_time=reserved,unreachable=broken)

def inspect(stem):
    cache={};report={}
    for tree in sorted(bpy.data.node_groups,key=lambda n:n.name):
        if stem=='01_Noise':
            if not tree.name.startswith(('SN ','GN ')):continue
        elif len(stem)==1:
            if not tree.name.startswith(('LOOK ','FIELD ','FX ')):continue
        else:
            if not any(n.type=='GROUP_INPUT' for n in tree.nodes):continue
        report[tree.name]=scan(tree,cache)
    broken={n:g['unreachable'] for n,g in report.items() if g['unreachable']}
    print(stem,len(report),sum(g['inputs'] for g in report.values()),'broken',broken,flush=True)
    return report

frames=[7,21,40,48,55,60,61,62,63,72,76,84,101,115]
count=192
def probe(tree):
    # Bind each input to a POINT attribute on a fresh mesh. Test both settings at
    # the same positions and times, independently of all other input parameters.
    kind=tree.name.startswith('GN ')
    pins=[p for p in tree.interface.items_tree if p.item_type=='SOCKET' and p.in_out=='INPUT']
    vals={p.name:p.default_value for p in pins if p.socket_type=='NodeSocketFloat'}
    settings={}
    for p in pins:
        if p.name not in vals or p.name in ('时间','进度'):continue
        if kind and p.name=='中心值':
            # Probe in the active ridge band. Outside it, both masks can be zero.
            a,b=.50,.62
        elif kind and p.name not in ('种子',):
            x=p.default_value
            if x:
                a=max(p.min_value,min(p.max_value,x*.5))
                b=max(p.min_value,min(p.max_value,x*2))
            else:
                a=max(p.min_value,-.25);b=min(p.max_value,.25)
        else:a,b=.5,2.
        assert a!=b,p.name
        settings[p.name]=[float(a),float(b)]
    shape=(len(settings),2,len(frames),count)
    total=int(np.prod(shape))
    coords=np.zeros((count,3),np.float32)
    coords[:,:2]=np.random.default_rng(3917).uniform(-.997,.997,(count,2))
    coords[-24:,2]=np.random.default_rng(8193).uniform(-.5,.5,24)
    me=bpy.data.meshes.new('Probe')
    me.vertices.add(total);me.vertices.foreach_set('co',np.tile(coords,(total//count,1)).ravel());me.update()
    ob=bpy.data.objects.new('Probe',me);bpy.context.scene.collection.objects.link(ob)
    wrapper=bpy.data.node_groups.new('Audit temp','GeometryNodeTree')
    wrapper.interface.new_socket(name='Mesh',in_out='INPUT',socket_type='NodeSocketGeometry')
    wrapper.interface.new_socket(name='Result',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    add=wrapper.nodes.new;link=wrapper.links.new
    geo=add('NodeGroupInput').outputs[0];n=add('GeometryNodeGroup')
    n.node_tree=tree
    link(add('GeometryNodeInputPosition').outputs[0],n.inputs['坐标'])
    for j,(name,defval) in enumerate(vals.items()):
        x=np.full(shape,defval,np.float32)
        if name in ('时间','进度'):x[:]=(np.asarray(frames)[:,None]-1)/(24 if kind else 120)
        else:
            k=list(settings).index(name)
            x[k,0]=settings[name][0];x[k,1]=settings[name][1]
        src='src'+str(j)
        me.attributes.new(src,'FLOAT','POINT').data.foreach_set('value',x.ravel())
        read=add('GeometryNodeInputNamedAttribute');read.data_type='FLOAT';read.inputs['Name'].default_value=src
        link(read.outputs[0],n.inputs[name])
    outputs={}
    for j,s in enumerate(n.outputs):
        if s.type not in ('VALUE','VECTOR','RGBA'):continue
        typ,prop,dims={'VALUE':('FLOAT','value',1),'VECTOR':('FLOAT_VECTOR','vector',3),'RGBA':('FLOAT_COLOR','color',4)}[s.type]
        write=add('GeometryNodeStoreNamedAttribute')
        write.data_type=typ;write.domain='POINT';key='dst'+str(j);write.inputs['Name'].default_value=key
        link(geo,write.inputs['Geometry']);link(s,write.inputs['Value']);geo=write.outputs[0]
        outputs[s.name]=(key,prop,dims)
    link(geo,add('NodeGroupOutput').inputs[0])
    ob.modifiers.new('Probe','NODES').node_group=wrapper
    dep=bpy.context.evaluated_depsgraph_get();dep.update()
    evalme=ob.evaluated_get(dep).data
    report={name:{'values':ab,'max_delta':{},'peak':0.} for name,ab in settings.items()}
    digest=hashlib.sha256()
    for out,(key,prop,dims) in outputs.items():
        x=np.empty(total*dims,np.float32)
        evalme.attributes[key].data.foreach_get(prop,x)
        assert np.isfinite(x).all(),(tree.name,out)
        digest.update(out.encode('utf8'))
        digest.update(x.astype('<f4',copy=False).tobytes())
        x=x.reshape(*shape,dims)
        d=abs(x[:,0]-x[:,1]).max(axis=(1,2,3))
        for k,entry in enumerate(report.values()):
            val=round(float(d[k]),9);entry['max_delta'][out]=val;entry['peak']=max(val,entry['peak'])
    hashes[tree.name]=digest.hexdigest()
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me);bpy.data.node_groups.remove(wrapper)
    return report
def sensitivity(stem):
    if stem not in stems[:5]:return {}
    for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    tests={}
    for tree in sorted(bpy.data.node_groups,key=lambda t:t.name):
        if not tree.name.startswith('GN ' if stem=='01_Noise' else 'FIELD '):continue
        result=probe(tree)
        tests[tree.name]=result
        weak=[p for p,val in result.items() if val['peak']<1e-6]
        if weak:print('ZERO',tree.name,weak,flush=True)
    print('Measured',stem,len(tests),sum(len(t) for t in tests.values()),flush=True)
    return tests

def run():
    result=dict(folder='NoiseLab',tag=tag,blender=bpy.app.version_string,graphs={},measurements={},probe_sha256=hashes)
    for stem in stems:
        bpy.ops.wm.open_mainfile(filepath=str(folder/(stem+'.blend')),load_ui=False,use_scripts=False)
        result['graphs'][stem]=inspect(stem)
        if '--graph-only' not in flags:result['measurements'][stem]=sensitivity(stem)
    result['probe_conditions']={'frames':frames,'points':count,'xy_distribution':'uniform[-.997,.997], PCG64 seed 3917; last 24 points vary in Z, seed 8193','note':'Raw node group outputs measured inside Geometry Nodes. Shader trees audited via active paths. Changes in specific trajectories and final renders require separate verification.'}
    result['zero_response']=[(s,n,p) for s,m in result['measurements'].items() for n,r in m.items() for p,v in r.items() if v['peak']<1e-6]
    result['sensitivity_tests']=sum(len(r) for m in result['measurements'].values() for r in m.values())
    graph_counts=Counter(n.split()[0] for s in stems[:5] for n in result['graphs'][s])
    assert graph_counts=={'SN':16,'GN':16,'LOOK':140,'FIELD':140,'FX':140},graph_counts
    result['graph_counts']=graph_counts
    result['different_paths']=[]
    for stem in stems[:5]:
        grp=result['graphs'][stem]
        for name,tree in grp.items():
            pair='LOOK '+name[6:] if name.startswith('FIELD ') else 'SN '+name[3:] if name.startswith('GN ') else None
            if pair and tree['outputs_by_input']!=grp[pair]['outputs_by_input']:
                result['different_paths'].append([stem,name,pair])
    result['reserved_time_inputs']=sum(len(x['reserved_time']) for x in result['graphs']['01_Noise'].values())
    result['unreachable']=[(s,n,p) for s,gr in result['graphs'].items() for n,fields in gr.items() for p in fields['unreachable']]
    baseline=qa/'audit_v3.json'
    if not old and baseline.is_file() and hashes:
        ref=json.loads(baseline.read_text(encoding='utf8'))
        previous=ref.get('probe_sha256',{})
        if previous and ref.get('probe_conditions')==result['probe_conditions']:
            changed=sorted(k for k in set(hashes)|set(previous) if hashes.get(k)!=previous.get(k))
            result['reference_comparison']=dict(
                matching_GN=sum(k.startswith('GN ') and k not in changed for k in hashes),
                matching_FIELD=sum(k.startswith('FIELD ') and k not in changed for k in hashes),
                changed_groups=changed,
                method='SHA-256 of output names and all float32 values in socket order. Input pairs and frames follow the probe configuration. This test covers GN and FIELD outputs, not rendered images.')
            print('Changed vs baseline',changed,flush=True)
    if '--graph-only' not in flags:assert len(hashes)==156
    (qa/('audit_'+tag+('_graphs' if '--graph-only' in flags else '')+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
    print('Summary',graph_counts,'issues',len(result['unreachable']),'different paths',len(result['different_paths']),'two-setting tests',result['sensitivity_tests'],'zero responses',len(result['zero_response']),flush=True)
run()

