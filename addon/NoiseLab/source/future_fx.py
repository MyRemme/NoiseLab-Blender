"""Small local-space accents. The panel remains the only realized mesh."""
from core import *
import core as C
from future import _rnd, _near


def _light(i, rgb, power):
    # Separate shader so satellite meshes never need the surface's nl_* attributes.
    old=C.T
    try:
        m=bpy.data.materials.new(f'NL {i:03} · {CAT["rows"][i-1][4]} / 空间细节')
        m.use_nodes=True
        color=tuple((v/255.)**2.2 for v in bytes.fromhex(rgb))+(1.,)
        m.diffuse_color=color
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for key,v in [('Base Color',color),('Emission Color',color),('Emission Strength',power),
                      ('Metallic',.36),('Roughness',.23)]:
            bs.inputs[key].default_value=v
        return m
    finally:
        use(old)


def enhance(i,geom,group,p,params,m):
    if i not in (*range(109,125),127,130,133,134,135,136,137,138,139,140):
        return geom
    t,k,seed,a,b,c=params
    idx=F(node('GeometryNodeInputIndex',lab='稳定编号').outputs[0])
    u=hashv(vec(idx,seed,3.093))
    v=hashv(vec(idx,seed,5.287))
    w=hashv(vec(idx,seed,7.849))
    z=.028+.048*w
    power=1.35
    rx=ry=rz=0;ex=ey=ez=1;cube=False
    # All coordinates below follow the 2D sampling space in future.recipe.
    if i==109:  # dash fragments skim the hologram equator before settling
        n=22; color='8cefff'
        phase=idx*TAU/n-.7*t;gate=smooth(.02,.21,t)*(1-smooth(.26,.3+.33*c,t))
        r=.89+.02*sin(6*phase);x=r*cos(phase)+.066*gate*b*(v-.5);y=r*sin(phase)
        rad=.007+.007*gate;ey=2.7;rz=phase;cube=True
    elif i==110:  # runner nodes on the horizontal bus, no diagonal shortcuts
        n=14;color='b2ffd5';cube=True
        lane=floor(idx/2)-3
        x=(idx-2*floor(idx/2))*3-4+13*c*t
        x=(fract((x+3)/6)*6-3)/3.5;y=lane/3.5
        rad=.012*a;ex=2.27;ez=1.4
    elif i==111:  # outgoing elliptical shock front
        n=78;color='a4ffff'
        theta=idx*TAU/n; r=(t-.022*c)*b/.29
        x=r*cos(theta)-.22;y=r*sin(theta)+.14
        gate=smooth(.005,.09,r)*(1-smooth(.76,1.38,r))
        z=.069+.23*gate*(.47+.53*w);rad=(.006+.009*v)*gate;ey=2.6;rz=theta
    elif i==112:  # spinning hinges mirror the individual flap clocks
        n=225;color='fed27a';cube=True;power=.43
        iy=floor(idx/15)-7;ix=idx-floor(idx/15)*15-7
        x=ix*a/7;y=iy/7
        turn=smooth(0,.31*b,t-(1-y)*.18*c-.18*_rnd(ix,iy))
        rx=turn*TAU*.5;gate=sin(rx)
        z=.018+.04*gate;rad=.004*gate;ex=12*a;ey=2.3
    elif i==113:  # sparse lifted echoes trailing the scanner
        n=132;color='88eaff'
        ang=TAU*u;r=.36+.44*v
        x=r*cos(ang);y=(r*sin(ang)-.19*sin(4*x))/1.34
        age=(2.32*t-1.17-y)/c;gate=smooth(-.028,.02,age)*(1-smooth(.03,.72,age))
        z=.026+.24*w*gate;rad=(.006+.009*v)*gate;ez=1.9
    elif i==114:  # an aperture peg on each blade
        n=14;color='f7d594';power=.55
        count=floor(4+5*a);phase=.5-.5*cos(TAU*t)
        ang=TAU*idx/count-.75*c*phase
        r=.74-.083*phase;x=r*cos(ang);y=r*sin(ang)
        rad=.022*(idx<count);z=.039+.02*phase;ez=.68
    elif i==115:  # solve the same implicit fiber centerline as the shader
        n=17;color='93f5ff'
        lane=idx-8;q=_rnd(lane)
        x=(fract(3.2*t*(.74+.46*q)/(1.46*c)-q+.5)-.5)*1.46*c
        base=.29*sin(3*x+.08)+lane/(12*a)
        y=base+.095*sin(5*x+4*base);y=base+.095*sin(5*x+4*y)
        rz=atan(.87*cos(3*x+.08)+.475*cos(5*x+4*y),1-.38*cos(5*x+4*y))
        rad=.014*b*(1-smooth(.39,.5,abs(x/(1.46*c))));ex=2.35
    elif i==116:  # raised wedge of contacts on the radial write head
        n=48;color='ffe2b2';cube=True;power=.82
        ang=(t*c-.5)*TAU;r=(idx+3)/maxi(1,21*a)
        x=r*cos(ang);y=r*sin(ang);rz=ang
        rad=.013*(r>.16)*(r<.94);ey=1.2+.68*r;ez=1.6
    elif i==117:  # tiny ejected keys only at a live unlocking event
        n=56;color='ffc371';cube=True
        j=floor(idx/8)-3
        age=sat((t-(j+3.7)*.088*b-.028*_rnd(j)-.066)*3.55)
        x=j/3.6-.06+.075+age*(u-.5)*.31
        y=-.1*sin(j*2.8)+age*(.4+.56*v)-.73*age*age
        gate=sin(TAU*.5*age);z=.04+.29*w*gate
        rx=age*9;rz=TAU*(u+age);ey=2.2;rad=.013*gate
    elif i==118:  # beads on the rim of the divination mirror
        n=20;color='ffcab8'
        angle=TAU*(idx/n+.093*t);r=.93+.027*sin(4*angle+TAU*t)
        x=r*cos(angle)/1.23;y=r*sin(angle)
        z=.028+.065*(1+cos(angle*3+TAU*t));rad=.008+.006*(1+sin(angle*2+TAU*t))
    elif i==119:  # same analytic, reversible trajectory on both legs
        n=84;color='ffdd8d'
        phase=.5-.5*cos(TAU*sat(t/c));q=fract(u+phase)
        y=1.48*(.5-q);x=(v-.5)*(.034+abs(y)*.91)+.087*b*y*sin(8*y-phase*TAU)
        z=.019+.18*abs(y)*w
        rad=.009*a*smooth(0,.12,q)*(1-smooth(.88,1,q));ey=1.57
    elif i==120:
        n=22;color='fff1ad'
        x=-1.2+2.5*t*c-idx*.023
        y=.48*sin(4*x)+.19*cos(7*x)
        z=.026+.083*(1-idx/n);rad=.023*(1-idx/n)
        rz=atan(1.92*cos(4*x)-1.33*sin(7*x),1);ex=1.5
    elif i==121:  # tiny keystones hinge back into the assembling sigil
        n=24;color='91cddd';cube=True;power=.39
        phase=1-smooth(.0,.64*c,t-.25*v)
        rot=phase*(u-.5)*b*4+idx*TAU/n
        r=.38+.46*phase
        x=r*cos(rot);y=.13+r*sin(rot);z=.073+.36*phase*w
        rad=.031*phase;rz=rot;rx=5*phase;ey=1.7
    elif i==122:
        n=96;color='ff904a'
        ang=u*TAU;r=.72*sqrt(v)
        x=r*cos(ang);y=r*sin(ang)
        d,_,_=_near(x*2.56*a,y*2.56*a)
        age=sat((1.19*t*b-.15-d)*3.8)
        gate=sin(age*TAU*.5);y=y+.31*age*w
        z=.05+.3*gate*v;rad=.016*gate;ey=1.68
    elif i==123:
        n=45;color='c0f3ff'
        tip=2.28*t*b-1.1
        age=fract(t*5+u)
        x=(v-.5)*(.39+.43*age);y=tip+age*(.25*w-.26)
        gate=sin(age*TAU*.5)*(1-smooth(.47,.92,tip))
        z=.04+.18*gate;rad=.009*c*gate;ey=3.6;rz=(v-.5)*2.3
    elif i==124:  # cabochons hover just over the outer tip of each card
        n=18;color='efc7ff'
        count=floor(4+a*7);j=idx-floor(count*.5)
        rise=smooth(0,.355,t-_rnd(j)*.54*c)
        ang=TAU*j/count;r=.677+.225*b*rise
        x=r*cos(ang);y=r*sin(ang);rad=.021*rise*(idx<count)
        z=.04+.16*rise;rz=ang;ex=1.63
    elif i==127:  # top markers, held for the exact shader release interval
        n=72;color='fffde1';cube=True
        count=floor(4+12*a);j=idx-36
        q=t*3.8+_rnd(j);u0=fract(q)
        amp=.3+.68*sat((no(j,3.28,1.18,2,floor(q))-.27)*2.4)
        peak=amp*smooth(0,.17,u0)*(1-smooth(.17+.29*b,.17+.29*b+.48/c,u0))
        x=j/count;y=peak*2-1;z=.063+.024*peak
        rad=.012*smooth(.016,.1,peak);ex=.26/count/.012
    elif i==130:  # silver keys trace the centre of each opening
        n=7;color='b2ffc3'
        r=idx+1;angle=TAU*(_rnd(r)-.5)*c*(1-smooth(.07,.83,t-.011*r))
        x=r*cos(angle)*.125;y=r*sin(angle)*.125
        rad=.012+.004*sin(t*TAU+idx);ez=2.34;z=.08+.035*cos(t*TAU+idx)
    elif i==133:
        n=96;color='69dad7';power=.45
        row=floor(idx/8)-6;j=idx-8*floor(idx/8)-4
        x=(j-.5*row+floor(.5*row)+.4)/5.3;y=(row+.652)*a/4.7
        crest=sat(1-abs(y+1.18-2.64*c*t)*1.78)
        rad=.011*crest*b;z=.07+.068*crest;ex=1.93;rz=-.66
    elif i==134:
        n=9;color='fffbd3'
        ang=TAU*(.348+.025*w+.018*sin(TAU*t))
        r=.51+.24*v
        x=cos(ang)*r;y=sin(ang)*r
        z=.022+.198*(1-r);rad=.006+.014*u*u
    elif i==135:
        n=33;color='87f2ff'
        age=fract(t*2/b+u)
        y=-.835+1.71*age
        x=(.665+.23*v+.04*sin(age*TAU*c+idx))*(1-2*(w>.5))
        z=.027+.28*v*age;rad=(.007+.014*w)*sin(age*TAU*.5)
    elif i==136:  # paired pollen lifted off the forewings
        n=36;color='ffcd97'
        j=floor(idx*.5);phase=fract(_rnd(j,8)+t/c)
        x=(1-2*fract(idx*.5)*2)*(.43+.39*_rnd(j,2)+phase*.09)
        y=.28+.22*_rnd(j,5)+.43*phase
        z=.02+.21*phase;rad=.013*sin(TAU*.5*phase)
    elif i==137:
        n=136;color='9df9bd'
        d,cx,cy=_near((u-.5)*10.6*a,(v-.5)*10.6*a)
        x=cx/(5.3*a);y=cy/(5.3*a)
        nearby=1-smooth(.1*b,.72*b,hyp(x+1.45-2.9*t,y-.17))
        z=.035+.066*nearby;rad=.012*nearby*(.73+.27*cos(TAU*t*3.1*c))
    elif i==138:
        n=9;color='f5eb9a';power=.56
        j=idx-4;theta=j*(.095+.16*b*smooth(.04,.76,t))
        opened=smooth(0,.33,t-.098*abs(j)*c)
        r=(1.57-.126*abs(j))*(.49+.51*opened)
        x=r*sin(theta);y=r*cos(theta)-.78;rz=-theta
        z=.03+.1*opened;rad=.017*opened;ey=2.13
    elif i==139:
        n=107;color='d2dba2';power=.34
        d,cx,cy=_near((u-.5)*21.7,(v-.5)*21.7)
        x=cx/12;y=cy/12
        trigger=.61*_rnd(cx,cy)
        open_=smooth(trigger,trigger+.31/b,t)
        z=.026+.038*open_;rad=.013*a*sin(TAU*.5*open_)
    else:  # 140, mineral grains peel off at the advancing horn tip
        n=43;color='d8b6ff'
        age=fract(3.15*t+u)
        h=.087+.92*c*t;axis=.092-.23*sin(h*3.25)
        x=axis+(v-.5)*(.11+.81*(1-h)+.45*age)
        y=2*h-1+.22*age*w;z=.052+.17*age
        rad=.014*sin(age*TAU*.5);rx=age*5;rz=(v-.5)*2.1;ey=2.37;cube=True
    # Instances stay separate from nl_field. Use the same FIELD again at their
    # animated position to modulate the specular highlights without baking.
    x=x/k;y=y/k
    inside=sat((.982-maxi(abs(x),abs(y)))*22)
    rad=mini(.042,maxi(0,rad)*inside/maxi(k,.55))*(.78+.28*F(group.outputs[0]))
    dots=node('GeometryNodeMeshLine',{'Count':n},'稳定采样点',mode='OFFSET').outputs[0]
    dots=node('GeometryNodeSetPosition',{'Geometry':dots,'Position':vec(x,y,z)},CAT['rows'][i-1][4]).outputs[0]
    if cube:
        shape=node('GeometryNodeMeshCube',{'Size':(2,2,2)},'切面').outputs[0]
    else:
        shape=node('GeometryNodeMeshIcoSphere',{'Radius':1,'Subdivisions':1},'晶粒').outputs[0]
    shade=_light(i,color,power)
    proto=node('GeometryNodeSetMaterial',{'Geometry':shape,'Material':shade},'细节材质').outputs[0]
    satel=node('GeometryNodeInstanceOnPoints',{'Points':dots,'Selection':rad>.0003,'Instance':proto,
               'Rotation':vec(rx,ry,rz),'Scale':vec(rad*ex,rad*ey,rad*ez)},'悬空细节').outputs[0]
    join=node('GeometryNodeJoinGeometry',lab='保留主表面与实例')
    setin(join.inputs[0],geom);setin(join.inputs[0],satel)
    return join.outputs[0]

