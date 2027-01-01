import sys,bpy,math,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from core import *
if not bpy.app.background:raise RuntimeError('Run in a separate background process.')
bpy.ops.wm.read_factory_settings(use_empty=True)
for geo in [False,True]:
    for i in range(1,17):
        tree=kernel(i,geo);assert all(l.is_valid for l in tree.links)
        print(tree.name,len(tree.nodes))
# Numeric validation of every field with a temporary evaluation modifier
s=bpy.context.scene
bpy.ops.mesh.primitive_grid_add(x_subdivisions=80,y_subdivisions=80,size=2)
o=bpy.context.object
test=bpy.data.node_groups.new('Numeric audit','GeometryNodeTree');use(test)
inp('Geometry',typ='NodeSocketGeometry');outp('Geometry','NodeSocketGeometry')
geom=node('NodeGroupInput').outputs[0]
pos=node('GeometryNodeInputPosition').outputs[0]
nn=[]
for i in range(1,17):
    a=node('GeometryNodeGroup',node_tree=bpy.data.node_groups[name(i,True)])
    setin(a.inputs[0],pos);nn.append(a)
    geom=node('GeometryNodeStoreNamedAttribute',{'Geometry':geom,'Name':str(i),'Value':a.outputs[0]},data_type='FLOAT',domain='POINT').outputs[0]
node('NodeGroupOutput',{0:geom})
mod=o.modifiers.new('check','NODES');mod.node_group=test
def get(t):
    for n in nn:n.inputs[3].default_value=t
    test.interface_update(bpy.context);o.update_tag()
    deps=bpy.context.evaluated_depsgraph_get();deps.update()
    mesh=o.evaluated_get(deps).data
    r=np.empty((16,len(mesh.vertices)),np.float32)
    for j in range(16):mesh.attributes[str(j+1)].data.foreach_get('value',r[j])
    return r
a=get(0);b=get(1);c=get(5)
print('ranges',[(j+1,round(float(x.min()),3),round(float(x.max()),3)) for j,x in enumerate(a)])
print('loop',np.max(abs(c[8]-a[8])), 'motion',np.mean(abs(b[8]-a[8])))
assert np.isfinite(a).all() and np.ptp(a,axis=1).min()>.03
assert np.max(abs(c[8]-a[8]))<1e-4 and np.mean(abs(b[8]-a[8]))>.01
o.modifiers.remove(mod);bpy.data.node_groups.remove(test);bpy.data.objects.remove(o,do_unlink=True)
# Full procedural contact sheet, coordinate per tile
for i in range(1,17):
    bpy.ops.mesh.primitive_plane_add(size=1.94,location=(((i-1)%4-1.5)*2.04,(1.5-(i-1)//4)*2.04,0))
    obj=bpy.context.object;obj.name=name(i)
    mat=bpy.data.materials.new('DEMO '+name(i));mat.use_nodes=True
    t=mat.node_tree;use(t);t.nodes.clear()
    g=node('ShaderNodeGroup',node_tree=bpy.data.node_groups[name(i)])
    setin(g.inputs[0],node('ShaderNodeTexCoord').outputs['Object'])
    setin(g.inputs[3],0)
    dr=g.inputs[3].driver_add('default_value');dr.driver.expression='(frame-1)/24'
    c=node('ShaderNodeValToRGB',{0:g.outputs[0]})
    cr=c.color_ramp;cr.elements[0].position=.16;cr.elements[0].color=(.004,.009,.024,1);cr.elements[1].position=.84;cr.elements[1].color=(.89,1,.98,1);cr.elements.new(.53).color=(.095,.4,.47,1)
    node('ShaderNodeOutputMaterial',{0:node('ShaderNodeEmission',{0:c.outputs[0]}).outputs[0]})
    layout();obj.data.materials.append(mat)
bpy.ops.object.camera_add(location=(0,0,12));s.camera=bpy.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=8.32
s.render.engine='CYCLES';s.cycles.samples=2;s.cycles.use_denoising=False
s.render.resolution_x=s.render.resolution_y=1200;s.render.resolution_percentage=100;s.render.fps=24;s.frame_end=120
s.view_settings.view_transform='Standard';s.render.filepath='//01_Noise.png'
s.world=bpy.data.worlds.new('Ink');s.world.color=(.003,.006,.014)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=15
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'01_Noise.blend'),compress=True)
bpy.ops.render.render(write_still=True)

