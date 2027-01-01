"""Small parametric embellishments for studies 077–108, in panel coordinates.
Each instance is keyed by point index, never by the evaluation frame.
"""
import core as C
from core import (F, TAU, bpy, cos, sin, sat, mini, maxi, smooth, fract, floor, hashv,
                  vec, node, setin, lerp, use, layout, sqrt)


def _finish(i, color, strength, metal):
    """Build a local accessory finish and restore the modifier's node context."""
    prev=C.T
    try:
        mat=bpy.data.materials.new(f'NL · {i:03} · '+C.CAT['rows'][i-1][4]+'细节')
        rgba=tuple((v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4)
                   for v in bytes.fromhex(color))+(1.,)
        mat.diffuse_color=rgba
        mat.use_nodes=True
        use(mat.node_tree)
        C.T.nodes.clear()
        bs=node('ShaderNodeBsdfPrincipled',{'Base Color':rgba,'Metallic':metal,
                'Roughness':.30,'Emission Color':rgba,'Emission Strength':strength},'点缀材质')
        node('ShaderNodeOutputMaterial',{'Surface':bs.outputs[0]})
        layout()
        return mat
    finally:
        use(prev)


def enhance(i,geom,group,p,params,m):
    if not 77<=i<=108:
        return geom
    _,k,seed,a,b,c=params
    # The position field entering the paired FIELD graph is evaluated on the
    # independent moving sites. Masks can thus follow painted highlights.
    tone=F(group.outputs[0])
    index=F(node('GeometryNodeInputIndex',lab='稳定编号').outputs[0])
    def rand(n):
        return hashv(vec(index,n,seed))
    u,v,w=rand(1),rand(2),rand(3)
    angle=u*TAU
    tilt=0.
    z=.074
    glint=.28
    metal=.05
    fade=1.
    # Set radial length L and half-width W in local pattern space.
    if i==77:  # Iridescent glints restricted to bright shell fragments.
        count=530
        x,y=1.94*u-.97,1.94*v-.97
        fade=smooth(.61,.93,tone)*(.5+.5*cos(TAU*(p+w*b)))**4
        L,W=.029,.006
        tilt=.53+.34*w
        color='c5fff8';glint=1.65;metal=.67
    elif i==78:  # Rolled copper wire catches an advancing furnace glint.
        count=710
        x,y=1.97*u-.985,1.97*v-.985
        fade=smooth(.76,.91,tone)*sat(1-abs(x+.28*y+1.31-p*b*2.62)*1.45)
        L,W=.015*a,.008*a
        tilt=w*TAU
        color='ffdc87';glint=1.2;metal=.82
    elif i==79:  # Red chips peeled off the advancing tool edge.
        count=105
        age=fract(w+p*5)
        y=1.91*v-.95-.088*age*age
        x=2.65*p-1.32+.16*(u-.5)*c-.15*age
        z=.07+.14*age*(1-age)*b
        L,W=.018*(.65+u),.006
        tilt=v*TAU+7*age
        fade=sin(age*3.14159)*(.4+.6*b)
        color='eb763c'
    elif i==80:  # Vermilion pigment crumbs near the paper lift line.
        count=172
        x=u*1.59-.795
        y=2.65*p-1.32+.56*(c-.7)*x-.26*v
        L,W=.0075,.006
        fade=(1-smooth(.22,.62,tone))*smooth(.03,.12,v)*sat(1-v)
        color='ae251a'
    elif i==81:  # A single curved line of raised filaments at each active weave tip.
        count=55
        row=floor(index/5)-5
        y=(row+.28*(u-.5))/5.5
        x=2.95*p*c-1.18-.096*(row+5)-.024*w
        z=.079+.021*b*sin(11*x)
        L,W=.038,.006
        tilt=.3*(v-.5)
        fade=.65+.35*u
        color='f1c67d'
    elif i==82:  # Gilding grains converge on the six-lobed leaf rim.
        count=355
        tight=smooth(0,1,p*c)
        d=.48+.248*cos(6*angle+.47)+.017+.57*b*(v-.5)*(1-tight)+.041*(w-.5)
        x,y=d*cos(angle),d*sin(angle)
        z=.036+.09*(1-tight)*w
        L,W=.012*a,.006*a
        tilt=angle+4*(1-tight)
        fade=(.25+.75*tight)*(.45+.55*w)
        color='ffcd4a';glint=1.13;metal=.82
    elif i==83:  # Small hinge studs follow the swinging shadow puppet's rim.
        count=10
        swing=sin(TAU*p)*.30*c
        phi=index*TAU/10-.44*swing
        x=.73*cos(phi)/(.64+.34*b)+swing
        y=.73*sin(phi)/(.64+.34*b)-.12*cos(TAU*p)
        L,W=.018,.018
        color='ffc774';metal=.64
    elif i==84:  # Foil is attached to an individual angular position on the paper.
        count=160
        aperture=.09+1.03*sat(p*1.38)*b
        phi=(u*1.9-.95)*aperture
        r=.59+.82*v
        x,y=r*sin(phi),r*cos(phi)-.70
        fade=smooth(.12,.45,aperture)*sat(4*(c*.82-w))*(.68+.32*cos(phi*14))
        tilt=phi
        L,W=.016,.008
        color='ffda79';glint=1.05;metal=.89
    elif i==85:  # Streaks run outwards with a clear central focus.
        count=71
        age=fract(2.75*p+v)
        r=.39*c+.26*w+.93*age
        x=.31*a*sin(TAU*p)+r*cos(angle)
        y=.15*cos(TAU*p)+r*sin(angle)
        L,W=.068*b,.004
        tilt=angle
        fade=sin(age*3.14159)
        color='f5ffff';glint=1.42
    elif i==86:  # Cat whiskers redraw on the same stepped clock as the outlines.
        count=6
        frame=floor(30*p/c)
        side=2*floor(index/3)-1
        slope=(fract(index/3)*3-1)*.146
        x=side*.602
        y=-.12+.097*sin(frame*.38)+slope*.41+.021*a*cos(frame+index)
        L,W=.185,.005*b
        tilt=side*slope
        color='1e1834'
    elif i==87:  # Orthogonal star streaks share each fixed lattice position.
        count=200
        j=floor(index*.5)
        iu=j-10*floor(j/10)-5
        iv=floor(j/10)-5
        key=hashv(vec(iu,iv))
        x=(iu+.22+.54*key)/(2.5+2*b)
        y=(iv+.22+.54*hashv(vec(iv,iu+29)))/(2.5+2*b)
        pulse=(.5+.5*cos(TAU*(p*2/c-.059*iu+key*.19)))**4
        fade=pulse
        long=2*fract(index*.5)
        L,W=.057*(1+long*(a-1)),.005
        tilt=long*1.570796
        color='fff6c6';glint=3.
    elif i==88:  # Detached scalloped smoke puffs rise and disappear.
        count=29
        age=sat((p*b-.09-.51*v)*2.3)
        r=.17+.72*(p*b)+.064+.32*age
        x,y=r*cos(angle),r*sin(angle)+.083*age*age
        z=.071+.055*age
        L,W=.036+.028*w,.03+.024*w
        fade=sin(age*3.14159)*sat(c)
        color='ffc795'
    elif i==89:  # Five separate letter landings, five timed bursts.
        count=85
        j=floor(index/17)
        age=sat((p-.14-.054*a*j)*6.1)
        x=.40*j-.78+.44*(u-.5)*age
        y=-.416+.15*v*age*4*(1-age)-.12*age*age
        L,W=.027,.006
        tilt=angle+age*4
        fade=sin(age*3.14159)
        color='fff09d';glint=.68
    elif i==90:  # Small moving highlights restricted to the swept light band.
        count=330
        x,y=1.92*u-.96,1.28*v-.64
        tilt=1.49-.44*sin(TAU*p+2*y)
        fade=smooth(.68,.87,tone)*(.5+.5*sin(TAU*(p+w)))**2
        L,W=.029*b,.004
        color='ffeabf';glint=1.36
    elif i==91:  # A compact moving specular hatch bundle.
        count=12
        x=.51*cos(TAU*p)+.097*(u-.5)
        y=.51*sin(TAU*p)+.092*(v-.5)
        L,W=.042,.004
        tilt=1.57-.80*a
        fade=smooth(.6,.9,tone)
        color='fff3d0';glint=.94
    elif i==92:  # Beads of sugar ejected on recoil decay with the jelly spring.
        count=30
        age=fract(2.68*p+w)
        side=2*(u>.5)-1
        x=side*(.56+.36*age+.04*v)
        y=-.58+1.3*age*(1-age)*v-.12*age
        L,W=.023,.017
        fade=sin(age*3.14159)*sat(1-.94*p*c)**2
        color='ffa587';glint=.8
    elif i==93:  # Paint ridges immediately in front of the palette knife.
        count=47
        x0=2.35*p-1.18
        y=(u-.5)*.55*a+.19*sin(3*x0)
        x=x0-.16*y+.05*(v-.5)
        z=.026+.035*w*c
        L,W=.046*b,.009
        tilt=.19*cos(3*x0)
        fade=.55+.43*w
        color='ffd196';metal=.17
    elif i==94:  # Chalk dust starting on the same curve or axis that was erased.
        count=585
        x0=1.96*u-.98
        y0=lerp(.48*sin(6*x0+.3),.58*cos(5*x0),v>.5)
        y0=lerp(y0,0,w>.77)
        age=sat((2.64*p-1.32-x0)/.63)
        x=x0+.16*(v-.5)*age
        y=y0-.61*c*age*age+.07*age
        z=.037+.065*age*w
        L,W=.009,.006
        tilt=-1.39
        fade=sat(b)*sin(3.14159*age)*(.56+.44*w)
        color='fff4c5';glint=.54
    elif i==95:  # Short loose pigment slivers accumulate at the active hatch.
        count=119
        y=v*1.54-.70
        x=2.55*p-1.31-.19*sin(22*y)-.12*u
        L,W=.019*a,.004
        tilt=-1.03
        fade=(1-smooth(.62,.91,tone))*(1-u)
        color='cf6130'
    elif i==96:  # Brass registration pins over the four corners of each ink plate.
        count=12
        layer=floor(index/4)
        lag=1-smooth(.02+.14*c*layer,.35+.14*c*layer,p)
        dx=lerp(-.61,lerp(.54,.13,layer>1.5),layer>.5)
        dy=lerp(.06,lerp(-.33,.56,layer>1.5),layer>.5)
        x=.8*(4*fract(index/2)-1)+dx*b*lag
        y=.8*(2*(fract(index/4)>.4)-1)+dy*b*lag
        L,W=.016,.016
        fade=sat(3*a-1.07*layer)
        color='9e5d39';metal=.62
    elif i==97:  # Conical airbrush spray narrows along Z toward the panel.
        count=202
        age=fract(5*p+w)
        r=sqrt(v)*.77*a*age
        x,y=r*cos(angle)-.095,r*sin(angle)+.073
        z=.036+.29*(1-age)
        L,W=.012*b,.006*b
        tilt=angle
        fade=sin(3.14159*age)*sat(c)*smooth(0,.08,p)*(1-smooth(.82,1,p))
        color='434fb1'
    elif i==98:  # Detached paper fibers lift at the ragged tear and drift away.
        count=144
        age=fract(4.5*p+w)
        y=1.87*v-.94-.22*age*age
        x=1.08-2.26*p+.12*sin(y*6)-.48*(a-1)*y+.33*age*u
        z=.032+.14*c*age
        L,W=.023*b,.006
        tilt=angle*.21+age*4.55
        fade=sin(3.14159*age)
        color='fff1c9'
    elif i==99:  # Chips skip off the tip travelling around the wax spiral.
        count=57
        age=fract(7*p+w)
        r=.085+.98*p-.075*age
        phi=(3.9*r+.5)*TAU
        x,y=r*cos(phi)+.19*age*(u-.5),r*sin(phi)-.16*age*age
        L,W=.012*b,.006
        tilt=angle+7*age
        fade=sin(age*3.14159)*sat(c)
        color='ffb661'
    elif i==100:  # Pointillist highlights settle at individual landscape samples.
        count=256
        cellx=floor(u*30)-15
        celly=floor(v*30)-15
        key=hashv(vec(cellx,celly))
        shift=(1-smooth(c*.17*key,.63+c*.17*key,p))*b
        x=(cellx+.5+.36*shift*cos(key*TAU))/16
        y=(celly+.5+.36*shift*sin(key*TAU))/16
        z=.021+.15*shift
        L,W=.017*a,.013*a
        fade=smooth(.58,.84,tone)*sat(shift+.22)
        color='ffe5a5'
    elif i==101:  # Discrete overlapping segments pull a single dropped yarn sideways.
        count=64
        q=index/63
        y0=1.14-2.29*p*c
        x=.57*q
        y=y0-.074*sin(q*4.2)+.14*q*sin(17*p+q*4)
        z=.036+.045*sin(3.14*q)
        L,W=.015,.007
        tilt=-.54*cos(q*4.2)+.52*q*cos(17*p+q*4)
        fade=smooth(-.97,-.75,y0)*(1-smooth(.75,.97,y0))
        color='e16c58'
    elif i==102:  # Velvet pile tilts as the brush passes, then recovers.
        count=292
        x,y=1.87*u-.935,1.74*v-.87
        age=2.9*p-1.16-x
        fade=smooth(-.08,.04,age)*(1-smooth(.07,.91*c+.1,age))*(1-smooth(.28,.41,abs(y-.19*sin(3*x))))
        L,W=.017*a,.0032
        tilt=1.35-.93*b*fade
        color='f985a6';metal=.22
    elif i==103:  # Frayed yarns on opposite sides of the growing denim opening.
        count=80
        side=2*(index>39)-1
        y=(fract(index/40)*40-20)/21
        r=1.12*p*b-.40-.084*v
        x=side*sqrt(maxi(0,r*r-1.56*y*y))/.79
        fade=smooth(.01,.12,r-abs(1.25*y))
        tilt=side*(.192+.25*u)
        L,W=.048*c,.005
        color='f1ebcc'
    elif i==104:  # A satin needle tracks the actual radial stitch order.
        count=1
        q=1.06*p/c
        phi=(q-.5)*TAU
        leaf=.60+.215*cos(7*TAU*q)
        stroke=TAU*q*floor(78*a+21)
        r=.14+(leaf-.15)*(.5+.43*cos(stroke))
        x,y=r*cos(phi),r*sin(phi)
        z=.095+.085*(.5+.5*sin(stroke))
        L,W=.102,.0095*b
        tilt=phi
        fade=sat(45*q)*sat(45*(1-q))
        color='e9f4ff';glint=.82;metal=.85
    elif i==105:  # Pearl knots ride the repeating flex of the lace.
        count=228
        pull=.22*c*sin(TAU*p)
        x=(1+pull)*(1.73*u-.865)
        y=(1.72*v-.86)/(1+.53*pull)
        L,W=.013*b,.013*b
        fade=smooth(.60,.82,tone)*(.72+.28*w)
        color='fff9d5';glint=.61
    elif i==106:  # Each felt dimple gets one timed descending needle point.
        count=144
        j=index-12*floor(index/12)-6
        r=floor(index/12)-6
        key=hashv(vec(j,r))
        x=(j+.25+.48*key)/6.6
        y=(r+.24+.5*hashv(vec(j+4,r)))/6.6
        # Same site and pressure front as the felt field.
        h=smooth(-.36,.36,(x+y)*1.02)
        age=1.56*p*a-key-.25*h
        fade=sat(1-abs(age)*10)
        z=.028+.14*(1-fade)
        tilt=1.23
        L,W=.035,.007
        color='e5c9a9';metal=.68
    elif i==107:  # Beads attached to individual tassel endpoints share the travelling wave.
        count=17
        q=(index-8)/8.55
        strand=q*floor(8*a+5)
        tuft=hashv(vec(floor(strand),0))
        y=-.67-.22*tuft
        length=sat((.79-y)/1.54)
        swing=.29*c*length*sin(TAU*(p-.38*b*length))
        x=q*(.093+.39*length)+swing
        L,W=.021,.012
        tilt=1.57+.28*sin(TAU*p+q)
        color='ffd375';metal=.42
    else:  # Hemp flyaways track the untwisting outer cable.
        count=85
        y=1.88*v-.94
        q=(1-y)*.5
        loose=smooth(0,.57,q-1.05+.88*p*c)
        n=floor(2+2*a)
        cell=floor(u*n)
        x=((cell+.5)/n*2-1)*(.22+.58*loose)+.075*(w-.5)
        fade=loose*(.37+.63*w)
        L,W=.036,.004
        tilt=1.57+.35*sin(y*6/b+angle)
        color='fbd5a2'
    # The source mesh is untouched. Secondary geometry remains instanced.
    size=maxi(k,.01)
    origin=vec(x/size,y/size,z)
    seeds=node('GeometryNodeMeshLine',{'Count':count},'独立细节采样点').outputs[0]
    points=node('GeometryNodeSetPosition',{'Geometry':seeds,'Position':origin},'局部运动与景深').outputs[0]
    amp=sat(fade)/maxi(k,.75)
    extent=maxi(L,W)*amp
    visible=(maxi(abs(x),abs(y))/size+extent<.994)*(extent>.001)
    material=_finish(i,color,glint,metal)
    proto=node('GeometryNodeMeshIcoSphere',{'Radius':1,'Subdivisions':1},'轻量点缀原型').outputs[0]
    proto=node('GeometryNodeSetMaterial',{'Geometry':proto,'Material':material},'细节着色').outputs[0]
    orient=node('FunctionNodeAlignRotationToVector',{'Vector':vec(cos(tilt),sin(tilt),0)},'笔触方向',axis='X').outputs[0]
    inst=node('GeometryNodeInstanceOnPoints',{'Points':points,'Instance':proto,'Selection':visible,
              'Scale':vec(amp*L,amp*W,amp*W*.84),'Rotation':orient},C.CAT['rows'][i-1][4]+' · 立体点缀').outputs[0]
    join=node('GeometryNodeJoinGeometry',lab='保留原始属性 / 独立实例')
    setin(join.inputs[0],geom)
    setin(join.inputs[0],inst)
    return join.outputs[0]
