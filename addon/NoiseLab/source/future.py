from core import *
import core as _core


def _edge(value, cut, feather=.006):
    return 1 - smooth(cut-feather, cut+feather, value)


def _line(value, width=.015, feather=.006):
    return _edge(abs(value), width, feather)


def _cell(v):
    return fract(v+.5)-.5


def _rnd(u, v=0):
    return hashv(vec(u, v, 8.123))


def _near(u, v):
    n=node('ShaderNodeTexVoronoi', {'Vector':vec(u,v),'Scale':1}, feature='F1',voronoi_dimensions='2D')
    a,b,_=sep(n.outputs['Position'])
    return F(n.outputs[0]),a,b


def _result(f, colors, emission=0, h=None, m=0, rough=.49):
    f=sat(f)
    return f,colors,emission,f if h is None else sat(h),m,rough


def recipe(i,x,y,t,a,b,c,M):
    # D01 • technology
    if i==109:  # Synthetic globe with per-scanline phase errors.
        line=y*32/a; band=floor(line*.26)
        burst=smooth(.04,.23,t)*(1-smooth(.26,.3+.33*c,t))
        dx=(_rnd(band)-.5)*b*burst*(.32+.15*sin(53*t+band))
        u=x+dx; r=hyp(u,y); lon=atan(y,u)
        ring=_line(r-.68,.018)+.55*_line(r-.77,.008)
        core=_edge(r,.65)*(.28+.4*no(u+.55*t,y,4,2)+.22*sin(23*u+7*y+TAU*t))
        ticks=_line(r-.82,.03)*smooth(.45,.9,cos(60*lon))
        raster=.32+.68*smooth(.05,.48,abs(_cell(line)))
        f=(ring+core+ticks)*raster+.07*M[13]+.22*(M[10]-.3)+M[15]*burst*.19
        return _result(f,'020514 081b42 096d99 16dfeb c5ffff',2.25*sat(f),raster*.24)
    if i==110:  # Manhattan bus and paired branches.
        u=x*3.5; v=y*3.5; dx=abs(_cell(u)); dy=abs(_cell(v))
        branch=_rnd(floor(u+.5))<sat(.59*b)
        trace=maxi(_line(dy,.041*a,.016),_line(dx,.041*a,.016)*branch)
        joint=_line(hyp(dx,dy)-.124,.031*a,.013)
        packet=_line(_cell((u+4-13*c*t)/3),.054,.025)*_line(dy,.076*a,.015)
        fork=_line(_cell((floor(u+.5)+dy+4-13*c*t)/3),.054,.02)*_line(dx,.066*a,.015)*branch
        flux=maxi(packet,fork)
        f=.12*M[8]+.12*M[15]+.39*trace+.39*joint+.75*flux+.4*M[12]
        return _result(f,'021519 073f3f 209782 aee69c fffdd6',flux*3+M[12],trace+.6*joint,.51,.28)
    if i==111:  # Hexagonal lattice, delayed damped impact.
        u=x*5/a;v=y*5/a
        def hexrad(u,v):
            p=abs(_cell(u));q=abs(_cell(v/1.732))*1.732
            return maxi(p,.5*p+.866*q)
        edge=smooth(.435,.494,mini(hexrad(u,v),hexrad(u-.5,v-.866)))
        r=hyp(x+.22,y-.14); age=(t-.29*r/b)/c
        hit=smooth(-.08,.03,age)*(1-smooth(.05,.62,age))*sat(1-.53*r/b)
        f=.04+.08*M[16]+.12*M[4]+edge*(.42+.25*M[14])+.78*hit
        return _result(f,'030d2e 142c67 147cc7 25ecff efffff',hit*2.5+edge*.55,.61-.16*edge-.53*hit*cos(14*age),.28,.24)
    if i==112:  # Flip tiles show a diamond and then an illuminated cross.
        u=x*7/a;v=y*7;ix=floor(u+.5);iy=floor(v+.5)
        px=ix*a/7;py=iy/7
        age=smooth(0,.31*b,t-(1-py)*.18*c-.18*_rnd(ix,iy))
        rot=cos(age*3.14159)
        tile=_edge(abs(_cell(u)),.46,.02)*_edge(abs(_cell(v)),.45*abs(rot),.019)
        old=_line(abs(px)+abs(py)-.68,.13,.025)
        new=_edge(mini(abs(px),abs(py)),.169,.03)*_edge(maxi(abs(px),abs(py)),.8)
        code=lerp(old,new,rot<0)
        f=.045+tile*(.11+.11*M[15]+.12*M[8]+.61*code+.09*M[16])*(.55+.45*abs(rot))
        return _result(f,'131619 303637 627266 f2b742 fff4be',code*.46*tile,.48+tile*_cell(v)*sin(age*3.14159),.28)
    if i==113:  # Scanning a torus, sampling fixed scattered measurement points.
        d,px,py=_near(x*28*a,y*28*a)
        cx=px/(28*a);cy=py/(28*a)
        dist=hyp(cx,1.34*cy+.19*sin(4*cx))
        shape=_line(dist-.6,.29)
        age=2.32*t-1.17-cy
        point=_edge(d,.235,.061)*shape*smooth(-.04,.01,age)
        fade=1-smooth(0,1.16*c,age)
        beam=_line(2.32*t-1.17-y,.024*b)
        f=.035+.075*M[13]+.12*M[12]+beam*(.44+.23*M[16])+point*(.26+.66*fade)
        return _result(f,'06071a 142444 025ba0 26fabb ddffff',2*beam+point*(1+fade*2),.42*point)
    if i==114:  # Tangent blades cut a polygonal pupil.
        n=floor(4+5*a); rad=hyp(x,y); phi=atan(y,x)
        phase=.5-.5*cos(t*TAU)
        u=(phi+.75*c*phase)/TAU*n
        aperture=b*(.52-.42*phase)
        k=_cell(u)*TAU/n
        r=rad*cos(k)
        blade=.26+.44*(k*n/TAU+.5)+.08*M[8]+.075*M[15]
        seam=_line(abs(_cell(u))-.49,.015,.014)
        housing=_line(rad-.87,.027)+.4*_line(rad-.945,.009)
        f=.045+_edge(rad,.84)*smooth(aperture-.006,aperture+.006,r)*(blade-.17*seam)+.25*M[14]*_edge(r,aperture)+.8*housing
        return _result(f,'090814 182139 34516c 82b4c8 fee2ae',.31*housing+.14*M[14],f,.78,.22)
    if i==115:  # Independent packets travelling down bent fibers.
        s=(y-.29*sin(3*x+.08)-.095*sin(5*x+y*4))*12*a
        lane=floor(s+.5);du=abs(_cell(s));seed=_rnd(lane)
        fiber=_edge(du,.155,.055);halo=_edge(du,.37,.12)
        age=abs(_cell((x-3.2*t*(.74+.46*seed))/(1.46*c)+seed))
        pulse=_edge(age,.047*b,.026)
        f=.024+halo*.11+fiber*(.36+.22*M[5]+.26*M[10])+.64*pulse*halo+.4*M[12]
        return _result(f,'030719 152345 6d3ed9 39d6ff f1ffff',fiber*(.58+3.6*pulse)+M[12],halo,.3,.24)
    if i==116:  # Concentric data tracks with a moving write head.
        r=hyp(x,y);u=fract(atan(y,x)/TAU+.5);s=r*21*a; ang=u*floor(38*b+4)
        mask=_line(r-.55,.395)*_edge(abs(_cell(s)),.354,.038)*_edge(abs(_cell(ang)),.44,.04)
        old=_rnd(floor(ang+.5),floor(s+.5));new=_rnd(floor(ang+.5)+3.7,floor(s+.5))
        head=t*c;written=smooth(-.01,.01,head-u)
        data=lerp(old,new,written)
        ray=_line(_cell(u-head),.009,.005)*_line(r-.55,.413)
        f=.04+.13*M[14]+mask*(.09+.56*data+.14*written+.08*M[15]+.12*M[8])+.83*ray+.58*_line(r-.11,.009)
        return _result(f,'100b22 331748 844085 e57568 fde788',3.8*ray+.17*mask,mask*.4,.65,.22)
    # D02 • enchantments
    if i==117:
        u=(x+.06)*3.6; k=floor(u+.5)
        unlock=smooth(.01,.23,t-(k+3.7)*.088*b-.028*_rnd(k))
        p=_cell(u);q=y+.1*sin(k*2.8)-unlock*.24*sin(k*4.4)
        th=unlock*1.2*c*cos(k*2.1)
        h=cos(th)*p+sin(th)*q*2;v=cos(th)*q-sin(th)*p*.5
        r=hyp(h,v*(1.2+1.24*fract(k*.5)))
        metal=_line(r-.39,.093,.012)*(1-_line(atan(v,h)-.4,.74*unlock))
        sparks=4*unlock*(1-unlock)
        f=.06+.13*M[15]+metal*(.85-.28*M[3]*a-.28*unlock)+sparks*(.3+M[12])
        return _result(f,'090a18 302035 85574d e0b558 fff6dc',sparks*(1.2*metal+M[12]*3),metal*(1-.42*M[3]*a),.72,.28)
    if i==118:
        r=hyp(x*1.23,y)
        rim=_line(r-.9,.029)+.7*_line(r-.965,.011)
        warp=(M[2]-.5)*a
        reveal=smooth(-.1*c,.1*c,1.7*t-r+warp+.25*(M[7]-.5)-.32*b)
        peak=abs(x+.05)*.73+.15*sin(10*x)+warp*.4-.34
        moon=_edge(hyp(x-.12,y-.26),.236)
        valley=.16+.42*(y+1)*.5+.42*moon+.13*(M[7]-.5)-.31*_edge(y,peak)
        reflection=.14+.22*M[16]+.27*_line(x-.51*y+.12,.13,.065)
        f=.05+.85*rim+_edge(r,.862)*lerp(reflection,valley,reveal)
        return _result(f,'100d25 443675 8468b0 fbb082 fff7da',.65*rim+moon*reveal,.35*rim+.18*r,1-reveal,.13+.19*reveal)
    if i==119:  # Fixed grain IDs follow exactly the same time path on the return trip.
        phase=.5-.5*cos(TAU*sat(t/c))
        bound=.027+.76*abs(y); inside=_edge(abs(x),bound)*_edge(abs(y),.823)
        wall=(_line(abs(x)-bound,.022)*_edge(abs(y),.82)+_line(abs(y)-.86,.039)*_edge(abs(x),.73))
        level=lerp(.66,.02,phase)
        fill=maxi(_line(y-level*.5,.5*level),_edge(y,-.8+.62*phase))
        wobble=.075*b*sin(y*11-TAU*phase)*(.4+M[6])
        d,_,_=_near((x+wobble)*27*a,(y+phase*1.65)*27*a)
        grains=_edge(d,.23,.065)
        stream=_line(x+wobble,.049)*sin(3.14159*phase)
        f=.032+.68*wall+inside*(.1+.14*M[9]+maxi(fill,stream)*(.43+.45*grains)+.34*M[12])
        return _result(f,'100927 2d1957 7348bb f0ae6c fffff0',inside*(2*grains*maxi(fill,stream)+M[12]),.6*wall+.3*grains*inside,.28,.24)
    if i==120:
        h=.62*M[1]+.26*no(x,y,5*a,4)+.12*M[16]
        lines=_line(_cell(h*14*a),.046,.023)
        path=.48*sin(4*x)+.19*cos(7*x); delta=abs(y-path)
        head=-1.2+2.5*t*c
        reveal=_edge(delta,.35*b,.17)*_edge(x,head,.23)
        land=.37+.47*h+.24*M[3]-.32*lines
        route=_line(delta,.026)*_edge(x,head)
        cursor=_edge(hyp(delta,x-head),.07,.026)
        f=.08+.13*M[1]+reveal*land-.55*route+.8*cursor
        return _result(f,'081f29 154448 387369 cabc78 fff3b6',cursor*3.4,.25*lines+.61*h,.08,.66)
    if i==121:
        k=2.8*a;d,cx,cy=_near(x*k,y*k)
        ident=_rnd(cx,cy);loose=1-smooth(0,.64*c,t-.25*ident)
        phi=(ident-.5)*3*b*loose
        u=(x-cx/k)*cos(phi)-(y-cy/k)*sin(phi)+cx/k
        v=(x-cx/k)*sin(phi)+(y-cy/k)*cos(phi)+cy/k
        stone=_edge(abs(u)+maxi(0,v-.57)*.73,.56)*_edge(abs(v),.91)
        rune=maxi(_line(abs(u)+abs(v-.13)-.38,.021),_line(u,.018)*_edge(abs(v+.1),.66))
        rune=maxi(rune,_line(abs(v+.05)-.17,.015)*_edge(abs(u),.22))
        slab=stone*_edge(d,.97-.47*loose,.024)
        f=.04+.14*M[12]+slab*(.35+.21*M[15]-.18*M[4]+.58*rune)
        return _result(f,'090d17 1b283a 506878 62dacc f7ffc7',slab*rune*(1.9-loose)+M[12],slab*(.8-.19*rune-.17*M[4]),.24,.52)
    if i==122:
        wax=hyp(x,y)+.24*(M[1]-.5)
        seal=_edge(wax,.83)
        sigil=_line(wax-.62,.024)+_line(abs(x)+abs(y)-.44,.026)
        d,_,_=_near(x*2.56*a,y*2.56*a)
        front=d+.35*c*(M[1]-.5)+.052*M[11]-(1.19*t*b-.15)
        rim=_line(front,.044,.023)
        f=.052+seal*(smooth(0,.032,front)*(.39+.24*M[1]+.22*sigil)+.68*rim+.3*M[12])
        return _result(f,'110914 3d0719 981327 d53c31 ffd27c',seal*rim*1.8,seal*smooth(0,.032,front)*(.72+.18*sigil+.07*M[11]),.09,.36)
    if i==123:
        blade=_edge(abs(x)+maxi(0,y-.4)*.84,.44)*_edge(y,.93)
        v=_cell(y*2.55)
        rune=maxi(_line(abs(x)*1.42+abs(v)-.28,.035,.015),_line(x,.014)*_edge(abs(v),.41))
        engraved=rune*smooth(-.014,.014,2.28*t*b-1.1-y)
        flare=_line(y+1.1-2.28*t*b,.065*c,.065)*(.22+.78*rune)
        polish=.24+.27*M[5]+.14*M[16]+.23*(x>0)+.18*_line(abs(x)-.39,.047)
        f=.053+blade*(polish-.24*a*engraved+.57*flare+.14*M[12])
        return _result(f,'050c18 152b48 3989ac b1e5ed fffff5',flare*blade*3.7,blade*(.62-.28*a*engraved+.18*M[5]),.82,.2)
    if i==124:
        n=floor(4+a*7);theta=atan(y,x)/TAU*n
        slot=floor(theta+.5);seed=_rnd(slot)
        rise=smooth(0,.355,t-seed*.54*c)
        p=_cell(theta);q=(hyp(x,y)-.47-.225*b*rise)*4.2
        dist=maxi(abs(p)*1.17,abs(q)*.49)
        tile=_edge(dist,.46,.012)
        icon=_line(abs(p)+abs(q)*(.22+.39*seed)-.217,.021)*tile
        frame=_line(dist-.38,.015)
        f=.033+.12*M[14]+tile*(.16+.12*M[15]+.32*M[9]+.42*rise*icon)+.58*frame
        return _result(f,'130b2a 462575 8146bc d891fa fff8d6',rise*(icon*2+frame),tile*(.2+.32*rise*b),.36,.29)
    # D03 • motion graphics
    if i==125:
        wave=(x+.32*y+.093*(M[2]-.5))*21/a
        phase=sin(TAU*t/c)*1.49
        shifted=wave+(y-.26*x)*2.9*b+phase+.55*(M[9]-.5)
        layer1=smooth(-.25,.25,cos(TAU*wave))
        layer2=smooth(-.25,.25,cos(TAU*shifted))
        cross=abs(layer1-layer2)
        f=.035+.31*layer1+.66*cross+.085*M[13]
        return _result(f,'100d2a 3947be cb2465 ff6535 fff4d3',.19*cross,.36*layer1+.45*layer2)
    if i==126:
        z=.45*M[1]+.4*no(x-.62*t*c,y,2.1,4,t*1.36*c)+.15*M[7]
        levels=(z-.5)*18/a
        contour=_line(_cell(levels),.041*b,.018)
        altitude=.53+floor(levels)*a*.16
        f=lerp(altitude+.17*(M[8]-.5),.03,contour)
        return _result(f,'062331 085167 148c86 93bc85 f8d783 fe863a 9c2339',0,.54+levels*.083,.02,.68)
    if i==127:
        u=x*floor(4+12*a); lane=floor(u+.5)
        col=_edge(abs(_cell(u)),.365,.036)
        age=fract(t*3.8+_rnd(lane))
        amp=.3+.68*sat((no(lane,3.28,1.18,2,floor(t*3.8+_rnd(lane)))-.27)*2.4)
        top=amp*smooth(0,.17,age)*(1-smooth(.17,.94,age))
        peak=maxi(top,amp*smooth(0,.17,age)*(1-smooth(.17+.29*b,.17+.29*b+.48/c,age)))
        q=.5*y+.5;bar=_edge(q,top)*_edge(abs(_cell(q*26)),.405,.044)
        marker=_line(q-peak,.014,.005)
        f=.043+col*(bar*(.14+.52*q+.22*M[7]+.12*M[8]+.11*M[15])+.95*marker)
        return _result(f,'070919 133c61 0bcd95 b6f843 ff9048 fffbce',col*(bar*.58+marker*2),col*bar*.37)
    if i==128:  # Two open counters, bevels and a travelling extrusion.
        px=abs(x)-.439
        d=hyp(px,maxi(abs(y)-.27,0))-.285
        warp=b*(.056*(M[1]-.5)+.069*(M[10]-.5))
        sdf=abs(d+warp)-.111*a
        ty=smooth(-.36,.21,1.37*t-.43-.37*x-.24*y-.23*M[16])
        face=_edge(sdf,0)
        shadow=_edge(abs(d+warp+.06*c*ty),.111*a)
        bevel=_line(sdf+.019,.012)
        f=.055+.14*shadow+face*(.24+.31*ty*c+.15*M[10])+.24*bevel
        return _result(f,'18112d 522056 a52158 fd735e ffe4a3',.14*bevel,face*(.18+.41*c*ty-.09*bevel),.36,.28)
    if i==129:
        u=x*17;lane=floor(u+.5)
        phase=TAU*t+x*.05+_rnd(lane)*TAU*c
        gap=.05+.086*b
        base=.09*a+.01
        width=lerp(base,.5-gap,.5+.5*sin(phase))
        stripe=_edge(abs(_cell(u)),width,.026)*_edge(abs(y),.75-.18*_rnd(lane,6))
        f=.045+stripe*(.55+.18*M[9]+.14*M[10]+.18*M[15])
        return _result(f,'101327 18555b 4dba91 f1ec9d fff9e5',.29*stripe,.42*stripe)
    if i==130:
        u=hyp(x,y)*8; r=floor(u+.5)
        offset=(_rnd(r)-.5)*c*(1-smooth(.07,.83,t-.011*r))
        angle=_cell(atan(y,x)/TAU-offset)
        wall=_edge(abs(_cell(u)),.142*a,.025)*(r>0)*(r<8)
        arch=_edge(abs(angle),.047*b,.009)
        trim=_line(abs(angle)-.047*b,.006,.004)*wall
        f=.047+wall*(1-arch)*(.49+.18*M[15]+.16*M[13]+.11*M[14])+.51*trim
        return _result(f,'091129 142c48 0f836d 8ceab1 fffbba',1.77*trim,wall*(1-arch),.48,.29)
    if i==131:
        u=x*4.5*a;v=y*4.5*a
        k=floor(u);j=floor(v)
        du=abs(fract(u)-.5);dv=abs(fract(v)-.5)
        tile=_edge(maxi(du,dv),.476,.016)
        pair=floor(k*.5)
        p=_rnd(pair,j)
        tau=sin((t/b+p)*TAU)
        blend=smooth(-.44*c,.44*c,tau)
        switch=lerp(blend,1-blend,fract(k*.5)>.1)
        stamp=_line(hyp(du,dv)-.304,.023,.013)
        f=.035+tile*(lerp(.14+.29*p,.91-.29*p,switch)+.06*M[15]+.11*(M[9]-.5)-.09*M[4]+.09*stamp)
        return _result(f,'161c31 3b47a4 10bcab fed673 f7794a c62756',.04*stamp,tile*(.61+.16*stamp),.2,.33)
    if i==132:
        rx=x*36/a
        ridges=abs(_cell(rx))*2
        view=sin(TAU*t)*.55
        if _core.T.bl_idname=='ShaderNodeTree':
            vx,_,_=sep(node('ShaderNodeCameraData').outputs[0])
            view=view+vx
        shift=smooth(-.044,.044,view-.18*(c-1))
        sun=_edge(hyp(x+.05,y-.22),.51)
        first=.15+.67*sun+.12*M[5]-.19*_edge(y,-.34+.21*sin(x*5))
        second=.22+.57*_line(abs(x)+abs(y)-.635,.19)+.17*M[13]
        f=lerp(first,second,shift)+.11*b*(ridges-.5)+.14*(M[8]-.5)
        return _result(f,'100f2d 432468 994397 eb5a65 ffcf71 fff7bd',.15,ridges*(.46*b),.23,.32)
    # D04 • creatures
    if i==133:
        v=y*4.7/a; row=floor(v)
        p=_cell(x*5.3+row*.5)
        q=fract(v)-.64+.93*p*p
        plate=_edge(q,.155,.035)
        scale=maxi(.14,1-1.87*abs(p))*sat(.77-q)
        crest=sat(1-abs(y+1.18-2.64*c*t+.19*M[16])*1.78)
        tilt=b*crest*scale
        rim=_line(q-.135,.038,.026)
        f=.095+plate*(.16+.22*M[10]+.15*scale-.15*M[4]+.36*tilt)+.32*rim
        return _result(f,'070e19 102e43 165d68 2d9e87 d4d782 fff5d6',.22*rim,plate*(.12+.27*scale+.31*tilt),.61,.25)
    if i==134:
        r=hyp(x,y); theta=atan(y,x)
        width=lerp(.36,.081,smooth(.06,.62*c,t))*b
        pupil=hyp(x/width,y/.4)
        threads=.5+.5*sin(theta*floor(101*a)+11*M[5]+4*sin(9*r))
        iris=_edge(r,.807)*smooth(.94,1.02,pupil)
        corona=_line(pupil-1.12,.066,.052)
        shine=_edge(hyp(x+.23,y-.28),.073)+_edge(hyp(x+.32,y-.172),.029)
        f=.032+iris*(.29+.23*threads+.21*M[14]+.1*M[16]+.28*corona-.21*r)+.98*shine+.19*_line(r-.84,.02)
        return _result(f,'06081b 291333 742f35 d77c32 fde887 fffffc',.82*corona+shine,.35*iris+.14*threads*iris,.05,.14)
    if i==135:
        phase=t*TAU*2/b; pulse=sin(phase)
        u=x/(.64+.116*pulse); v=(y-.165-.047*pulse)/.525
        r=hyp(u,v)
        ribs=.5+.5*cos(atan(v,u)*floor(15*a)+2.8*M[2])
        dome=_edge(r,1)*smooth(-.18,-.1,v+.19*ribs)
        sway=.095*sin(phase+c*(y-.17)*6)+.054*(M[9]-.5)
        tent=_line(_cell((x-sway)*9),.073,.034)*_edge(abs(x-sway),.56)*_edge(y,.16+.05*ribs)
        f=.038+.091*M[13]+dome*(.29+.21*ribs+.16*M[2]+.35*_line(r-.935,.031))+.65*tent
        return _result(f,'040b2a 122469 2b75b8 3deacb f4d4fa ffffff',dome*ribs*1.47+tent*1.98,dome*.47+.23*tent,.09,.26)
    if i==136:
        p=abs(x); q=y+.07
        wing=mini(hyp((p-.49-.43*q)/.406,(q-.29)/.52),hyp((p-.37)/.322,(q+.29)/.458))
        d,cx,cy=_near(p*3.82*a,q*3.82*a)
        blink=smooth(-.69,.06,cos(TAU*2*t/c+2*_rnd(cx,cy)))
        spot=_edge(d,.28*b)*_edge(abs(q*3.82*a-cy),.31*b*blink)
        body=_edge(hyp(x/.052,q/.55),1)
        iris=spot*(.59+.29*sin(31*d/b))
        f=.033+_edge(wing,1)*(.31+.18*M[14]+.11*M[15]-.19*M[4]+iris-.25*_line(wing-.89,.04))+.49*body
        return _result(f,'0a0824 311759 7141ae e86d97 f8bc80 fff49f',spot*.38,.48*_edge(wing,1)+.24*body,.3,.33)
    if i==137:
        k=5.3*a; d,u,v=_near(x*k,y*k)
        dist=hyp(u/k+1.45-2.9*t,v/k-.17)
        danger=1-smooth(.12*b,.8*b,dist)
        blink=.5+.5*cos(TAU*(1.64*t+_rnd(u,v)+3.1*c*smooth(-.7,.7,2.9*t-1.45-u/k)*_edge(abs(v/k-.17),.8*b)))
        light=_edge(d,.174,.047)*(.22+.78*blink)
        halo=_edge(d,.452,.11)*(.22+.78*danger)
        f=.035+.15*M[7]+.078*M[16]+.3*halo+.73*light+.27*M[12]
        return _result(f,'040718 101537 135778 1fdbcf ebff71 ffffd6',light*(.85+3.9*danger)+halo*.38,.37*halo+.49*light,.21,.35)
    if i==138:
        r=hyp(x,y+.78);theta=atan(x,y+.78)
        q=theta/(.095+.16*b*smooth(.04,.76,t));j=floor(q+.5)
        pulse=smooth(.0,.33,t-.098*abs(j)*c)
        length=(1.57-.126*abs(j))*(.49+.51*pulse)
        v=r/maxi(.09,length)
        p=abs(_cell(q))
        blade=_edge(p,.442*sin(v*3.14159),.034)*_edge(v,1)*(abs(j)<5)
        barbs=.5+.5*sin((v-.139*p)*142*a+M[5]*3.8)
        f=.042+blade*(.27+.17*M[10]+.093*M[15]+.22*barbs+.35*_edge(p,.037)+.24*_line(v-.76,.049))
        return _result(f,'060d1f 0e3449 0c6e75 5bb394 e6c55e fff7c2',barbs*blade*.23,.67*blade,.38,.32)
    if i==139:
        d,cx,cy=_near(x*12,y*12)
        trigger=.61*_rnd(cx,cy)
        radius=.75*a*smooth(trigger,trigger+.31/b,t)
        skin=no(x,y,2.43*c,4)
        warm=sat(.34+.64*(M[1]-.51)+.049*M[7])
        cool=sat(.72+1.36*(skin-.5)+.09*M[4])
        spot=_edge(d,radius,.041)
        f=lerp(warm,cool,spot)-.17*_line(d-radius,.034,.027)
        return _result(f,'140f22 662c34 c75d36 edba79 86cec0 187488 132b50',.05*spot,.4*skin+.25*spot+.14*M[4],.15,.31)
    if i==140:
        z=.5+.5*y
        axis=x+.23*sin(3.25*z)-.092
        width=.065+.5*(1-z)
        radial=axis/width
        blade=_edge(abs(radial),1,.009)*_edge(z,.087+.92*c*t,.018)
        spiral=.5+.5*cos(z*43/a+3.1*radial+.35*M[3])
        gleam=_line(radial+.39,.086,.065)*spiral
        f=.031+blade*(.13+.24*spiral+.13*M[16]+.14*M[13]+.19*M[3]+.47*gleam+.11*radial)
        return _result(f,'090822 20205b 474d9e af83e6 99fcee fffeff',blade*(gleam+.34*M[3]),blade*(.32+.32*b*spiral),.49,.19)
    raise ValueError(i)

