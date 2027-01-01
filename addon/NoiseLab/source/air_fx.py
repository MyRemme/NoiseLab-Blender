from core import *
def enhance(i,geom,group,p,params,m):
    if i not in (1,3,4,5,6,7,9,10,11,12,45,47,48,49,51,52,53,54,55,57,58,59,60,61,62,64,65,66,67,68,69,72,73,76):return geom
    k,sd,a,b,c=params[1:6]
    ix=F(node('GeometryNodeInputIndex').outputs[0])
    def rnd(n):return hashv(vec(ix,sd,n))
    u,v,g,z=rnd(1),rnd(2),rnd(3),rnd(4)
    t=p;ang=u*TAU
    age=fract(t+g);env=sin(age*math.pi)
    f=F(group.outputs[0])
    x=u*1.91-.955;y=v*1.91-.955
    sz=.011*(.27+z)*env
    radius=.79
    hue='a3ebff';emit=1.35;n=125;box=False;asp=1;tilt=0
    if i==3:
        n=170;sz=sz*(f>.76);asp=2.2;tilt=ang
    if i==4:
        y=y+.12*sin(4*x+t*a*TAU);sz=sz*smooth(.75,.94,f);n=500;hue='d9ffff'
    if i==5:
        hue='422d26';emit=.015;sz=sz*(f>.63)*(f<.75);asp=1.8;tilt=.32;n=220
    if i==6:
        sz=sz*(f>.67);hue='ffc536';emit=3.5;n=410
    if i==7:
        y=1-2*age;x=x+.13*sin(age*9+v*6);sz=sz*.74;tilt=ang+age*4;box=True;asp=1.4;n=32;hue='fcb25c';emit=.25
    if i==9:
        age=fract(t*1.7+v)
        x=.65*(2*u-1)+.08*sin(age*7+5*z);y=age*1.75-.8
        sz=.015*sin(age*math.pi)*smooth(.0,.31,t)*(1-smooth(.69,.98,t))
        hue='ff7725';emit=1.61;n=53;asp=1.88;tilt=1.48+g*.6
    if i in (10,54,55,59,65,72,73):
        n=310;hue='ffe782';emit=1.62
        if i==10:radius=.16+1.37*t+.18*v;asp=3.3;box=True;tilt=ang
        if i==54:
            radius=.035+.88*v;ang=floor(g*3)*TAU/3-2.8*radius-1.38*t/(radius+.29)+.58*(u-.5);sz=sz*.54
        if i==55:
            n=123;radius=t*(.81+.24*g);y=y-.23*t*t;hue='dec6b1';emit=.29;sz=sz*(1-smooth(.53,.82,t))
        if i==59:radius=.34+.62*v;ang=ang+t*1.53/(radius+.16);sz=sz*(abs(radius-.66*c)>.095*t*b);box=True
        if i==65:
            n=530;radius=t*(.29+.65*v);hue='ff9542';emit=3.8;asp=1.8;tilt=ang;sz=.009*(1-smooth(.58,1,t))*(.31+g)*smooth(.03,.17,t)
        if i==72:radius=.28*v;sz=.007*z;hue='89cafa'
        if i==73:radius=.88*v;ang=ang+.92*t/(radius+.15);hue='ffc688';sz=sz*.56
        x=radius*cos(ang);y=radius*sin(ang)
        if i==59:y=y*.60
        if i==65:y=y-.76*t*t+.43*t
        if i==72:x=x+.64*sin(TAU*t);y=y+.37*cos(TAU*t)
    if i==11:
        n=204;box=True;hue='18f5fa';emit=1.5
        x=-1.+2*(1-abs(t*2-1))-.67*g;sz=sz*(.61+1.2*z)
    if i==12:
        n=78;ang=ang+t*TAU;radius=.77+.063*(z-.5);x=radius*cos(ang);y=radius*sin(ang)
        sz=.007*(.55+.45*cos(age*TAU));hue='a986ff';emit=2.
    if i==45:
        x=x+.21*t;y=.32+.55*v;sz=sz*.5;hue='fff8ce';emit=.8
    if i in (47,51,67):
        y=1-2*fract(t*(.67+1.2*u)+v);asp=1.37;tilt=1.55
        if i==47:sz=sz*.57;asp=2.71
        if i==51:x=x+.17*sin(5*t*b+g);hue='eff7ff'
        if i==67:y=.23-1.32*age*age;hue='ffac52';n=10
    if i in (48,53,58,60,62):
        sz=sz*sat((f-.44)*2.3);n=410
        if i in (53,62):hue='ff6018';y=y+.12*t;emit=2.
        if i==60:sz=.0035*(.5+.5*sin(ang+t*TAU))
    if i in (49,52,66,68):
        x=2*age-1;y=y*.69-.23;asp=2;sz=sz*.57;hue='eaaf6c';emit=.44
        if i==52:x=.34*sin(t*14+ang)*(1+y*.53);y=2*age-1
        if i in (66,68):y=age*1.62-.93;x=x*(.14+.45*age)+.055*sin(t*18+y*4);hue='f2b383';n=49
    if i==57:
        x=-.46+.92*t+age*1.2;y=.12-.26*t-.49*age*age+.21*(g-.45);sz=sz*.57
    if i in (61,64):
        x=2.81*t*b-1.32-.52*age;y=y+.28*age;sz=sz*.65;hue='ff9a32';emit=2.74
        if i==64:x=2*age-1;y=(u-.5)*.31;hue='689bff';asp=3.
    if i==69:
        radius=1.46*smooth(.27,.98,t*c);x=radius*cos(ang)-.2;y=radius*sin(ang)+.13;sz=sz*smooth(.24,.48,t)
    if i==76:
        y=2*fract(t*(1+u)+v)-1;x=x+.13*sin(g*7+t*5)
        n=77;sz=sz*1.18
    x=x/k;y=y/k
    sz=sz*(1-smooth(.88,.965,maxi(abs(x),abs(y))))
    mesh=node('GeometryNodePoints',{'Count':n,'Position':vec(x,y,.086+.093*z)},'独立轨迹').outputs[0]
    matname='NL Glow '+hue+' '+str(emit)
    mat=bpy.data.materials.get(matname)
    if not mat:
        mat=bpy.data.materials.new(matname);mat.use_nodes=True;mat.diffuse_color=tuple((x/255.)**2.2 for x in bytes.fromhex(hue))+(1,)
        sh=next(h for h in mat.node_tree.nodes if h.type=='BSDF_PRINCIPLED')
        for a1,b1 in [('Base Color',mat.diffuse_color),('Emission Color',mat.diffuse_color),('Emission Strength',emit)]:sh.inputs[a1].default_value=b1
    raw=node('GeometryNodeMeshCube').outputs[0] if box else node('GeometryNodeMeshIcoSphere',{'Subdivisions':1}).outputs[0]
    obj=node('GeometryNodeSetMaterial',{0:raw,'Material':mat}).outputs[0]
    inst=node('GeometryNodeInstanceOnPoints',{'Points':mesh,'Selection':sz>.0002,'Instance':obj,'Rotation':node('FunctionNodeEulerToRotation',{0:vec(0,0,tilt)}).outputs[0],'Scale':vec(sz*asp,sz,sz)},'几何粒子').outputs[0]
    join=node('GeometryNodeJoinGeometry',{0:geom})
    setin(join.inputs[0],inst)
    return join.outputs[0]

