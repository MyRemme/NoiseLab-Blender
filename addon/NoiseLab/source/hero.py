"""Three standalone, five-second procedural studies, no images or caches."""
import sys,random,math,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from assemble import *
from mathutils import Vector,noise as mno
import sparks
opts=sys.argv[sys.argv.index('--')+1:]
i=int(opts[0]);test=opts[1]=='test'
s=start();s.name=label(i);engine(s);s.cycles.samples=6 if i==1 else 3
s.cycles.max_bounces=1 if i==1 else 0
s.cycles.transparent_max_bounces=32
s.cycles.use_denoising=i==1
s.cycles.samples=12 if i==1 else 3
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.fps=24
s.world.color=(.004,.006,.017)
s.view_settings.view_transform='AgX' if i==1 else 'Standard'
s.view_settings.look='AgX - Medium High Contrast' if i==1 else 'None'
X=1.777778
camera(s,2*X)
def instant(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;use(m.node_tree);m.node_tree.nodes.clear()
    return m
def plane(name,mat,z=0):
    bpy.ops.mesh.primitive_plane_add(size=4.02,location=(0,0,z));o=bpy.context.object
    o.name=name;o.data.materials.append(mat);return o
def surface(color,power=1,alpha=None):
    sh=node('ShaderNodeEmission',{0:color,1:power}).outputs[0]
    if alpha is not None:sh=node('ShaderNodeMixShader',{0:alpha,1:node('ShaderNodeBsdfTransparent').outputs[0],2:sh}).outputs[0]
    node('ShaderNodeOutputMaterial',{0:sh});layout()
def time():
    v=node('ShaderNodeValue',lab='五秒 · 时间')
    driver(v.outputs[0]);return F(v.outputs[0])
def coords():return sep(node('ShaderNodeTexCoord').outputs['Object'])
def tint(base,top,fac):
    n=node('ShaderNodeMixRGB',{0:fac,1:base,2:top},blend_type='MIX')
    return n.outputs[0]
def glow(amount=1,cut=1):
    g=bpy.data.node_groups.new('NL · 辉光','CompositorNodeTree');use(g);s.compositing_node_group=g
    outp('Image','NodeSocketColor')
    a=node('CompositorNodeRLayers')
    n=node('CompositorNodeGlare',{0:a.outputs[0],1:'Fog Glow','Threshold':cut,'Strength':amount,'Size':.54},'光晕')
    node('NodeGroupOutput',{0:n.outputs[0]});layout()
def area(name,pos,col,power,size):
    data=bpy.data.lights.new(name,'AREA');data.shape='DISK';data.size=size;data.color=col;data.energy=power
    o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def key(o,path,points):
    for frame,value in points:setattr(o,path,value);o.keyframe_insert(data_path=path,frame=frame)
def burn():
    global primary
    material,fx=generate(1)
    spec=next(n for n in material.node_tree.nodes if n.type=='BUMP')
    spec.inputs['Strength'].default_value=.13
    spec.inputs['Distance'].default_value=.018
    picker=next(n for n in material.node_tree.nodes if n.type=='VALTORGB')
    picker.color_ramp.elements[-1].color=rgb('ffb329')
    picker.color_ramp.elements[-2].color=rgb('ed4b0f')
    # A physically displaced irregular stone. Surface and particles sample identical local coordinates.
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=.724)
    rock=bpy.context.object;rock.name='001  黑曜石  /  临界';primary=rock
    mno.seed_set(14)
    for vert in rock.data.vertices:
        u=vert.co.copy()
        a=mno.fractal(u*2.15,.93,2.09,4,noise_basis='PERLIN_ORIGINAL')
        b=mno.fractal(u*11,.83,2.46,3,noise_basis='PERLIN_ORIGINAL')
        vert.co*=1+.19*a+.034*b
        vert.co.y*=1.045
    rock.data.update()
    for p in rock.data.polygons:p.use_smooth=True
    rock.data.materials.append(material)
    fx.interface.items_tree['细分'].default_value=0
    fx.interface.items_tree['起伏'].default_value=0.
    md=rock.modifiers.new('001 · 岩面和火星共用控制','NODES')
    md.node_group=fx
    rock['编号']=1
    bpy.data.texts.new('START · 暂停与恢复').write('选中黑曜石，在扳手面板统一调整。自动播放打开时，设置暂停起帧 61，暂停帧数 36。第 61 至 96 帧熔解不再前进，余烬继续飞行，第 97 帧恢复。关闭自动播放可拖动手动进度定位全部运动。')
    key(rock,'rotation_euler',[(1,(-.18,.17,-.18)),(62,(.01,.07,.063)),(120,(.18,-.08,.164))])
    area('北光',(-2.8,2.4,1.4),(.71,.79,1),140,2.2)
    area('边缘灯',(2.1,.84,-1.2),(.29,.52,1.),235,1.8)
    area('余温',(-.4,-1.8,-.43),(1.,.21,.036),132,1.57)
    bg=instant('001 · 烟尘背景')
    x,y,z=coords();t=time();r=hyp(x+.4,y-.17)
    grain=no(x,y,166,1)
    f=.12+.37*sat(1-.59*r)+.12*(no(x,y,3)-.45)+.13*(grain-.5)
    heat=sin(t*math.pi)**3*sat(1-r*.62)
    c=tint(ramp(f,'03050c 0d1524 21364c 607897'.split()),rgb('79230b'),heat*.28)
    surface(c);plane('余光',bg,-2.5)
    glow(.54,1.5)
def ink():
    global primary
    tree=recipe_tree(5,False);orig=make_mat(5,tree)
    m=instant('005 · 云山水墨 / 宣纸与群山')
    x,y,z=coords();t=time();u=x/X
    g=node('ShaderNodeGroup',{0:vec(u,y),1:t},lab='水墨洇染 · 湿边',node_tree=tree)
    wet=1-F(g.outputs[0]);grain=no(x,y,179,2)-.5
    paper=.91+.16*grain+.048*(no(x,y,11)-.5)
    fibre=no(x*.38,y*4,49,2)-.5
    dry=no(x,y,39,4)-.5
    level=t*2.17-u*.80-.20-.24*(no(x,y,4)-.5)+.17*wet
    paint=paper+.08*fibre
    for j in range(4):
        off=j*4.83
        ridge=no(x*.84,off,2.45+.35*j,6)-.5
        form=sin(3*x+1.12*j)*.118+ridge*(1.48-.14*j)+.124*abs(x)
        horizon=.31-.19*j+form+.021*dry
        sepia=.65-.144*j
        d=horizon-y
        cliffs=no(x*4,y*.9+off,2.3,5)-.5
        plume=no(x*2,y*7+off,2.8,4)-.5
        fog=.15+.6*smooth(.20,.68,d+.27*plume)
        h=sepia+.061*dry+cliffs*.28+grain*.094+fog*.21-.084*wet
        edge=1-smooth(.0,.017+.022*fog,abs(d))
        h=h-.076*edge
        reveal=smooth(-.04,.18,level-.18*j+.15*cliffs+.16*dry)
        top=smooth(-.015,.012,d)*smooth(-.47,-.27,y+.18*plume)
        paint=lerp(paint,h,sat(top*reveal))
    # Broken horizontal reflections on the river.
    river=no(x*.22,y*9,17,2)
    stroke=(river>.58)*smooth(-.29,-.52,y)*smooth(.0,.24,level-.67)
    paint=paint-stroke*(.19+.31*abs(u))+.03*grain
    near=no(x,37,2.6,5)-.5
    shore=smooth(-.011,.012,-.94+near*.58+.52*abs(u)-y-.21*sin(x*2.2))
    paint=lerp(paint,.102+.27*dry+.15*grain+.1*(1-qabs(x)),shore*smooth(.08,.39,level-.86))
    base=ramp(sat(paint),'10161e 29343a 637275 a6b0a6 d8d2bc f3e8d2 fff7e4'.split())
    sun=hyp(x-.68,y-.608)
    scar=(1-smooth(.136,.14,sun+.004*dry))*smooth(.28,.63,t)*smooth(.28,.61,paint)
    red=ramp(sat(.42+.5*dry+.25*grain+.28*y),'9b2617 c33920 ed6239'.split())
    base=tint(base,red,scar)
    # A carmine seal, interrupted by a worn edge and a small geometric cut.
    px=(x-1.42)*12;py=(y+.72)*10
    stamp=maxi(abs(px),abs(py));cut=abs(maxi(abs(px),abs(py))-.8)
    mark=(stamp<1+.14*dry)*(cut>.051)*(abs(sin(7*px+floor(4*py)*1.42))>.16)*(grain>-.24)*smooth(.82,.95,t)
    surface(tint(base,red,mark*.89));primary=plane('005  ·  山行',m)
    # A flock of tapered brush strokes, three-dimensional paths in front of the moving wash.
    bird=instant('005  ·  雁影');surface(rgb('263137'))
    rng=random.Random(119)
    for j in range(8):
        path=bpy.data.curves.new('归雁','CURVE');path.dimensions='3D';path.resolution_u=5;path.bevel_depth=.005;path.bevel_resolution=1
        spline=path.splines.new('BEZIER');spline.bezier_points.add(4)
        for a1,(px,py,rr) in zip(spline.bezier_points,[(-1,.22,.04),(-.43,.19,.62),(0,-.06,.82),(.42,.26,.6),(1,.31,.02)]):
            a1.co=(px*.062,py*.083,0);a1.radius=rr;a1.handle_left_type='AUTO';a1.handle_right_type='AUTO'
        path.materials.append(bird);o=bpy.data.objects.new('雁 '+str(j),path);s.collection.objects.link(o)
        sx=-.79+.136*j;sy=.60-.094*abs(j-3)+rng.random()*.137
        o.rotation_euler.z=rng.uniform(-.28,.35);sz=rng.uniform(.46,1.04)
        key(o,'scale',[(41+j*3,(0,0,0)),(52+j*3,(sz,sz,sz))])
        key(o,'location',[(1,(sx-.19,sy-.06,.3)),(120,(sx+.13,sy+.09,.3))])
def qabs(x):return sat(abs(x))
def fire():
    global primary
    tree=recipe_tree(9,False);orig=make_mat(9,tree)
    bg=instant('009  ·  蓝焰之夜')
    x,y,z=coords();tm=time();t=timing.retime(9,tm,1.)
    tt=sat(1.03*t)
    punch=smooth(.04,.43,t)*(1-smooth(.71,.99,t))
    # The core shader is also used for the outline. Layer the two-tone outer halo behind it.
    u=x*.89+.065*sin(8*y-11*t);v=(y+.78)*1.22-.844
    g=node('ShaderNodeGroup',{0:vec(u,v),1:tt},lab='赛璐璐 · 焰舌',node_tree=tree)
    tone=F(g.outputs[0]);n=no(x,y,38,1)-.5
    rad=hyp(x*.84,y+.69)
    floorY=-.747-.075*x*x+.02*sin(9*x)
    under=smooth(floorY,floorY-.008,y)
    sky=sat(.19+.23*(1-y)*.5+.31*punch*sat(1.1-rad*.75)+.032*n)
    base=ramp(sky,'080b1f 131137 282055 49205a a03742'.split())
    core=ramp(tone,tree['palette'].split())
    firemask=smooth(.005,.036,tone)*smooth(-.84,-.79,y)
    fall=1-smooth(.32,.69,rad)
    halo=fall*(.05+.39*punch)
    base=tint(base,rgb('f33316'),halo)
    backdrop=tint(base,core,firemask)
    floorTex=.06+.16*punch*sat(1-abs(x)*.85)+.021*n+.105*band(sin(95*y+no(x,y,7)),.5)
    backdrop=tint(backdrop,ramp(floorTex,'070919 251942 542139 f5632b'.split()),under)
    # Angular silhouette rocks frame the base of the flame.
    for j in range(2):
        R=3.7+1.7*j
        tile=floor((x+.16*j)*R)
        rand=hashv(vec(tile,4+j))
        center=(tile+.5)/R-.16*j
        Y=-.798-.053*j+.041*abs(x)
        apex=Y+.057*rand+.017
        line=apex-abs(x-center)*(.15+.64*rand)+.015*sin(tile*3.21)
        rock=(y<line)*(abs(x-center)<.50/R)*(y>Y-.043)*(abs(x)<1.18+.062*rand)
        warm=sat(.15+(.57+.23*rand)*punch*sat(1.43-abs(x)))
        color=ramp(warm,'0b0b21 2e1835 752239 e04a20 ffab28'.split())
        stone=tint(rgb('090a1e'),color,sat(.26+.78*(y>line-.016)+.2*(x<center)))
        backdrop=tint(backdrop,stone,rock)
    surface(backdrop,.92+.21*firemask)
    primary=plane('009  ·  燃起',bg)
    ember=instant('009 · 飞火')
    surface(rgb('ff7a1c'),1.51)
    # Mesh diamonds with stepped key times, analytic drift and shrinking angular profiles.
    rng=random.Random(902)
    mesh=bpy.data.meshes.new('火花棱片')
    mesh.from_pydata([(0,.041,0),(-.011,-.005,0),(0,-.024,0),(.012,.004,0)],[],[(0,1,2,3)])
    mesh.materials.append(ember)
    for j in range(94):
        ob=bpy.data.objects.new('余焰 %02d'%j,mesh);s.collection.objects.link(ob)
        birth=rng.randrange(7,88,2);life=rng.randrange(16,34,2)
        xx=rng.uniform(-.79,.79);yy=rng.uniform(-.69,-.38)
        h=rng.uniform(.48,1.24);dr=xx*rng.uniform(.28,1.12);sc=rng.uniform(.28,1.25)
        poses=[];scales=[]
        for fr in range(0,life+2,2):
            phase=fr/life;size=max(0,math.sin(phase*math.pi))*sc
            poses.append((birth+fr,(xx+dr*phase+.066*math.sin(phase*8+j),yy+phase*h,.03+.001*j)))
            scales.append((birth+fr,(size,size,size)))
        key(ob,'location',poses);key(ob,'scale',scales)
        ob.rotation_euler[2]=-dr
        for layer in ob.animation_data.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        for keyp in fc.keyframe_points:keyp.interpolation='CONSTANT'
def band(x,w):return 1-smooth(.24*w,w,abs(x))
def skiff():
    # A small ink silhouette over the water. All coordinates are in the camera plane.
    mat=instant('005 · 舟墨');surface(rgb('252d2a'))
    haze=instant('005 · 波痕');surface(rgb('818980'))
    anchor=bpy.data.objects.new('泛舟',None);s.collection.objects.link(anchor)
    def stroke(pts,front=.26,ink=None):
        mesh=bpy.data.meshes.new('笔锋')
        mesh.from_pydata([(u,v,front) for u,v in pts],[],[list(range(len(pts)))])
        mesh.materials.append(ink or mat)
        piece=bpy.data.objects.new('江面笔触',mesh);s.collection.objects.link(piece);piece.parent=anchor
        return piece
    stroke([(-.148,.033),(-.107,.017),(.084,.012),(.15,.035),(.105,-.004),(-.076,-.008),(-.122,.005)])
    stroke([(-.027,.015),(-.018,.080),(-.028,.113),(-.012,.121),(.003,.108),(.010,.07),(.025,.021),(.013,.014),(-.005,.067),(-.014,.015)],.267)
    stroke([(-.061,.105),(-.031,.135),(.011,.108)],.271)
    stroke([(-.003,.09),(-.057,.071),(-.056,.065),(-.002,.077)],.268)
    stroke([(.004,.16),(-.127,-.027),(-.129,-.027),(.000,.16)],.264)
    stroke([(-.077,.014),(-.06,.033),(-.042,.022),(-.037,.011)],.266)
    rng=random.Random(5)
    for j in range(14):
        u=rng.uniform(-.16,.16);v=-.011-rng.random()*.044
        w=rng.uniform(.017,.098)
        stroke([(u-w,v),(u+.008,v-.0021),(u+w,v),(u,v+.0015)],.12+j*.0003,haze)
    key(anchor,'location',[(1,(.61,-.58,0)),(65,(.47,-.59,0)),(120,(.26,-.615,0))])
    key(anchor,'scale',[(59,(0,0,0)),(77,(.94,.94,.94))])
{1:burn,5:ink,9:fire}[i]()
if i==5:skiff()
ui(s)
for ob in s.objects:ob.select_set(False)
primary.select_set(True);bpy.context.view_layer.objects.active=primary
s.frame_set({1:53,5:108,9:68}[i]);s.render.filepath=f'//Movies/{i:03}_'
s.render.use_persistent_data=True
if test:
    s.cycles.samples=4 if i==1 else 2;s.render.resolution_percentage=38
    for fr in {1:[23,51,75],5:[22,69,110],9:[9,46,75,115]}[i]:
        s.frame_set(fr);s.render.filepath=str(ROOT/'work'/f'hero{i}_{fr}.png');bpy.ops.render.render(write_still=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'Shot_{i:03}.blend'),compress=True)
    dest=ROOT/'work'/f'shot{i}';dest.mkdir(exist_ok=True)
    pr=bpy.context.preferences.addons.get('cycles').preferences
    pr.compute_device_type='OPTIX';pr.get_devices()
    for dev in pr.devices:dev.use=dev.type=='OPTIX'
    if any(d.use for d in pr.devices):s.cycles.device='GPU'
    s.render.filepath=str(dest/'f_')
    s.render.use_overwrite=False
    bpy.ops.render.render(animation=True)

