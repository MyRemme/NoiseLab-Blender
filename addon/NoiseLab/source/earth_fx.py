"""Sparse secondary debris on the procedural panels, in local panel coordinates."""
import core as C
from core import (F, bpy, node, setin, hashv, sin, cos, vec, sep, TAU, floor, fract,
                  maxi, mini, sat, smooth, hyp, atan, no, lerp)

# Values are linear. The same palette can be shared by several particle systems.
LOOKS={
    '砂砾':((.69,.35,.11),.04,.74,.005),
    '矿屑':((.35,.24,.13),.15,.74,.035),
    '矿晶':((.78,.96,.92),.36,.18,.48),
    '水珠':((.30,.72,.96),.35,.105,.39),
    '焊花':((1,.37,.048),.13,.29,5.5),
    '卷屑':((1,.59,.165),.72,.22,.38),
    '钢屑':((.65,.78,.91),.68,.30,.26),
    '灰尘':((.56,.42,.28),.03,.89,.07),
    '雪粒':((.84,.93,1),.02,.51,.31),
    '冰屑':((.43,.86,1),.32,.19,.51),
    '冠毛':((1,.95,.73),.07,.56,.47),
    '孢子':((.96,.57,.24),.12,.53,.44),
    '精油':((1,.53,.045),.28,.13,.54),
    '露水':((1,.75,.78),.39,.11,.32),
}
ACTIVE={13,15,16,17,18,19,23,24,27,28,29,30,31,32,34,36,40,41,42,44}


def _material(key):
    name='NL  ·  '+key+' / 粒子'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    color,metal,rough,emit=LOOKS[key]
    mat.diffuse_color=(*color,1)
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for socket,value in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough),
                         ('Emission Color',(*color,1)),('Emission Strength',emit)]:
        shader.inputs[socket].default_value=value
    return mat


def _join(*parts):
    merge=node('GeometryNodeJoinGeometry',lab='保留面板 / 叠加独立实例')
    for part in parts:
        C.T.links.new(part,merge.inputs[0])
    return merge.outputs[0]


def _prototype(key):
    smooth=key in ('露水','精油','水珠','雪粒','孢子','冠毛')
    seed=node('GeometryNodeMeshIcoSphere',{'Radius':1,'Subdivisions':2 if smooth else 1},key).outputs[0]
    if smooth:
        seed=node('GeometryNodeSetShadeSmooth',{'Geometry':seed},domain='FACE').outputs[0]
    seed=node('GeometryNodeSetMaterial',{'Geometry':seed,'Material':_material(key)},key+'材质').outputs[0]
    if key!='冠毛':
        return seed
    # A tiny tapered seed and its open crown, oriented in +X.
    def piece(dx,dy,sx,sy,angle):
        return node('GeometryNodeTransform',{'Geometry':seed,'Translation':(dx,dy,0),
                    'Rotation':(0,0,angle),'Scale':(sx,sy,.135)}).outputs[0]
    return _join(piece(-1.2,0,.72,.25,0),piece(.02,0,.76,.087,0),piece(1.21,.0,.73,.087,0),
                 piece(1,.52,.79,.094,.87),piece(1,-.52,.79,.094,-.87),
                 piece(.56,.71,.75,.097,1.69),piece(.56,-.71,.75,.097,-1.69))


def enhance(i,geom,group,p,params,m):
    if i not in ACTIVE:
        return geom
    _,scale,seed,a,b,c=params
    index=F(node('GeometryNodeInputIndex',lab='稳定粒子编号').outputs[0])
    def rnd(k):
        return hashv(vec(index,seed,k+.53*i))
    r,s,z=rnd(1),rnd(2),rnd(3)
    def pulse(t):
        return smooth(.001,.075,t)*(1-smooth(.61,1,t))
    def add(n,key,x,y,h,rad,aspect=1,rot=0):
        # Evaluate every expression on an immutable count, then mask at instancing.
        x=x/scale
        y=y/scale
        rad=rad*(1-smooth(.89,.942,maxi(abs(x),abs(y))))
        base=node('GeometryNodePoints',{'Count':n,'Position':vec(x,y,.082+.025*z+h)},
                  key+' / 解析位置').outputs[0]
        rot=node('FunctionNodeEulerToRotation',{'Euler':vec(0,0,rot)},'朝向').outputs[0]
        inst=node('GeometryNodeInstanceOnPoints',{'Points':base,'Selection':rad>.00065,
                  'Instance':_prototype(key),'Rotation':rot,'Scale':vec(rad*aspect,rad,rad)},
                  key+' / 尺度与寿命').outputs[0]
        return _join(geom,inst)
    if i==13:
        x=1.62*r-.81
        y=1.48*s-.74
        age=(p*c-.43-.25*x-.20*(z-.5)*b)*3.7
        return add(76,'矿屑',x+.22*(z-.5)*age,y-.6*age*age,.13*age,
                   (.004+.009*z)*pulse(age),1.7,z*5+age*8)
    if i==15:
        theta=r*TAU
        age=fract(5*p*c+z)
        radius=.94-.93*sat(p*c)+.039*(s-.5)
        x=radius*cos(theta)/.93-.21*b
        y=radius*sin(theta)-.12*sin(3*x)*b
        return add(34,'矿晶',x,y,.026*age,(.003+.007*s)*pulse(age),1.55,theta)
    if i==16:
        th=.58+(a-1)*2
        age=fract(3.2*p+s)
        u=1.7*r-.85+.51*(age-.5)
        v=1.64*z-.82+.031*sin(TAU*age)
        return add(118,'砂砾',u*cos(th)-v*sin(th),u*sin(th)+v*cos(th),
                   .12*sin(3.14*age),(.0035+.003*z)*pulse(age),1.47,th)
    if i in (17,31):
        # Match the individual tips and the release times in earth.recipe.
        if i==17:
            k=hashv(vec(index,8))
            x=(index+.5)/(2.75*a)-.88
            age=fract(4*p/b+k)
            tip=.34-.69*k-.27*p*c
            y=tip-.038-1.35*age*age
            size=.019
        else:
            k=hashv(vec(index,4))
            x=(index+.5)/2.42-1.03
            age=fract(3*p*b+k)
            tip=-.86+.67*k+.17*floor(p*3*b+k)
            y=tip-.02-1.68*age*age
            size=.018*c
        return add(12 if i==17 else 5,'水珠',x,y,.047*age,
                   size*(.5+.5*z)*pulse(age),1+.44*age,1.5708)
    if i==18:
        vor=node('ShaderNodeTexVoronoi',{'Vector':vec((r-.5)*8.1,(s-.5)*8,0),
                 'Scale':1,'Randomness':.88},feature='F1',voronoi_dimensions='2D')
        pos=vor.outputs['Position']
        k=hashv(pos)
        u,v,_=sep(pos)
        age=fract(2.8*p/c+k)
        return add(45,'水珠',u/4.6+.015*sin(age*8),v/4.6+.38*age*age,
                   .14*age,(.008+.011*k)*b*pulse(age))
    if i==19:
        run=smooth(.12*b,.49+.38*c,p)
        d=sat(run*.98-.19*r+.1*s)
        x=-.84+.88*d
        y=.58*abs(x)-.32+.035*s+.11*abs(sin(13*d+4*z))
        return add(18,'矿屑',x,y,.032+.05*abs(sin(9*d)),(.008+.01*z)*a*pulse(d),
                   1.13,r*TAU-11*d)
    if i==23:
        # The exact in-plane welding path, evaluated at emission time.
        age=fract(p*(6.6+3.1*z)+r)
        root=2.58*sat((p-age/(6.6+3.1*z))*c)-1.27
        y=.09*sin(root*4)
        tx=node('GeometryNodeGroup',lab='焊头路径扰动',node_tree=bpy.data.node_groups[C.name(2,True)])
        setin(tx.inputs[0],vec(root,y,0))
        setin(tx.inputs[2],seed)
        y=y+.21*(F(tx.outputs[0])-.5)
        vx=.79*(s-.53)
        vy=.78*rnd(5)-.21
        size=(.003+.005*z)*pulse(age)*(1-age*.53)
        return add(54,'焊花',root+vx*age,y+vy*age-.35*age*age,.14*age,size,
                   1.7+1.7*z,atan(vy-.7*age,vx))
    if i==24:
        age=fract(p*4.1+r)
        origin=1.13-.95*sat((p-age/4.1)*a)
        reach=(.07+.13*s)*c
        theta=age*(5+2*z)
        return add(27,'卷屑',origin+reach*sin(theta),reach*(1-cos(theta))-.21*age*age,
                   .1*age,(.003+.006*b)*pulse(age),2.5,theta)
    if i==27:
        age=(p-.245-.072*z)*2.25
        vx=.94*(r-.5)
        vy=-.66*s+.13
        root=(b-1)*.78
        return add(58,'钢屑',root+vx*age,.27*root-.19+vy*age-.35*age*age,
                   .17*age,(.004+.008*z)*c*pulse(age),1.66,5*r+11*age)
    if i==28:
        j=floor(8*s)
        x=(floor(8*r)-3.5-.5*j+floor(.5*j))*a/4
        y=(j-3.5)*a/4
        phase=p*c*4-.92*hyp(x,y)
        age=fract(phase+.08*z)
        return add(108,'灰尘',x+.077*a*cos(z*TAU)+.061*age,y+.077*a*sin(z*TAU)-.24*age*age,
                   .07*age,(.003+.005*r)*b*pulse(age)*smooth(-.22,.11,phase),1.15,s*5)
    if i==29:
        j=floor(index/22)
        age=(p-.18*j-.041*r)*5
        theta=s*TAU
        y=(j+.5)/2.1-1
        x=.225*cos(j*3.141593)-.09*sin(y*5)
        return add(110,'雪粒',x+(.13+.11*age*c)*sin(theta),y+(.17+.12*age*c)*cos(theta),
                   .13*sin(3.14*age),(.004+.009*z)*a*pulse(age),1.24,theta)
    if i==30:
        x=(r-.5)*1.87
        age=fract(p*2.7+s)
        reach=1.84*smooth(.12,.95,p*c)*b
        front=.23+.19*b*x-reach-.37*a
        return add(91,'雪粒',x+.12*age*(z-.5),front-.38*age*age+.057*s,.12*age,
                   (.004+.011*z)*pulse(age)*smooth(0,.29,reach),1.39,8*age)
    if i==32:
        age=(p*b-.55-r*.05)*3
        side=2*(r>.5)-1
        return add(73,'冰屑',side*(.015+age*(.09+.34*z)*c),1.51*(s-.5)+.31*age-.54*age*age,
                   .23*sin(age*3.14),(.004+.009*z)*a*pulse(age),1.42,8*age+s)
    if i==34:
        j=floor(index/13)
        left=(j<1)+(j>2)
        bottom=(j>0)*(j<2)+(j>2)
        px=lerp(lerp(.23,.43,bottom),lerp(-.38,-.63,bottom),left)
        py=lerp(lerp(.62,-.32,bottom),lerp(.28,-.64,bottom),left)
        delay=lerp(lerp(.77,.32,bottom),lerp(.04,.56,bottom),left)
        age=fract(1.8*a*p+delay)*3.5
        reach=age*(.076+.19*b)*(.51+.49*z)
        return add(52,'水珠',px+cos(r*TAU)*reach,py+sin(r*TAU)*reach,.13*sin(3.14*age),
                   (.005+.009*s)*pulse(age),1.27,TAU*r)
    if i==36:
        age=fract(p*2.425*b+s)
        x=1.69*(r-.5)+.056*sin(z*TAU+age*4)
        y=.92-age*1.85
        return add(115,'水珠',x,y,.13*z,(.003+.006*z)*pulse(age)*smooth(.08,.75,age),
                   1.2+.94*z,-1.5+.14*sin(age*5))
    if i==40:
        # Detach the crown at the same angular threshold as the radial fibres.
        ticks=floor(63*a)
        j=floor(index*ticks/44)
        theta=((j+.5)/ticks-.5)*TAU
        k=hashv(vec(j,.2))
        released=.72*c*k+.24+.11*cos(theta)
        age=(p*b-released)*1.56
        x=-.17+.62*cos(theta)+age*(.43+.61*r)
        y=.10+.62*sin(theta)+age*(.26+.24*s)+.041*sin(7*age+8*z)
        return add(44,'冠毛',x,y,.17*age,(.010+.008*z)*pulse(age),
                   1,theta+.86*sin(r*TAU+age*5))
    if i==41:
        x=.8*(r*2-1)
        y=.35-.45*C.sqrt(maxi(0,.85*.85-x*x))
        age=fract(3*p/b+.2*s)
        return add(126,'孢子',x+.07*sin(6*age+TAU*z)*age,y-.87*age-.11*age*age,
                   .08*age,(.003+.005*z)*pulse(age)*(s<.73*c),1.25,1.15+z)
    if i==42:
        age=fract(2.3*p+.14*z)
        x=1.55*(r-.5)
        y=.39-.43*x*x*p*b
        strength=smooth(.24,.65,p*b+.16*x)
        return add(83,'精油',x+(x*.27+.19*(s-.5))*age*c,y+.73*age*c-.17*age*age,
                   .15*age,(.004+.009*z)*pulse(age)*strength,1.25,1.57-x*.4)
    if i==44:
        # Beads rolling along the petal striations and joining the larger drop.
        sign=2*(index>.5)-1
        y=.65-1.56*sat(p*c)
        u=.47*(1-smooth(.12,.62,p*c))
        x=sign*u-.43*(a-1)*y-.18*sin(2.3*y)
        merging=smooth(.45,.62,p*c)
        show=1-(index>.5)*merging
        return add(2,'露水',x-.023,y+.031,.024,.019*show*(.76+.24*b),1.15,-.43)
    return geom

