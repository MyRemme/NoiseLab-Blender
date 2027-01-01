"""Atmosphere, space, heat, and fluid surface studies."""
from core import *
def band(x,w):return 1-smooth(.36*w,w,abs(x))
def disc(x,y,r):return 1-smooth(.86*r,r,hyp(x,y))
def tiles(x,y):return hashv(vec(floor(x),floor(y)))
def turb(x,y,t,k=3):return no(x,y,k,4,t)-.5
def voro(x,y,k):
    grid=vec(x,y)
    n=node('ShaderNodeTexVoronoi',{'Vector':grid,'Scale':k},voronoi_dimensions='2D')
    u,v,_=sep(n.outputs['Position'])
    return F(n.outputs[0]),hashv(n.outputs['Position']),u,v
def recipe(i,x,y,t,a,b,c,M):
    r=hyp(x,y);th=atan(y,x);q=.5+.5*y;p=.5+.5*x
    sky='0a1b36 174773 5688ad 9ec4de fff3d3 fffdf3'
    night='03051a 0f1650 442884 9f48a8 fca89c fff3c4 ffffff'
    flame='070617 59121e bc2211 fb6113 ffc646 ffffda'
    aqua='011124 023458 015d78 0f97af 8beadb e9ffff'
    steel='020614 15253c 536579 8da6b9 ddecfd ffffff'
    if i==45:
        w=turb(x-t*.4,y,t,3*b)
        H=.53+.24*y+.14*w
        clouds=smooth(.58,.81,.50+1.6*(M[7]-.5)+M[1]*.43-.21*M[4]-y*.24+(a-1)*.26+.28*w)
        sun=disc(x-.39,y-.47,.125)
        shaft=.17*c*band(sin((x-.39-.28*y)*7+M[1]),.86)
        f=.25-.12*y+.54*sun+.56*clouds+.19*w+shaft*(1-clouds)
        return sat(f),sky,.25+sun*(1-clouds),clouds,0,.82
    if i==46:
        h=no(x*.6,0,4,4)
        ridge=(y<.39*.5+1.36*(h-.50))
        foreground=(y<-.42+.68*(no(x,5,4)-.5)-.32*x)
        cloud=.23*(M[1]-.5)+.27*(M[10]-.5)+.08*sin(13*y+b*TAU*t)
        fog=1-smooth(-.22,.17,y-.12-(t*a-.43)*1.4-cloud)
        f=.63+.13*M[16]+.13*y-.33*ridge+.33*fog*c-.54*foreground
        return sat(f),'0a1220 202842 405675 77899f c3898f ffdda9 fff1db',.39,.12+ridge*.36+.36*foreground,0,.81
    if i==47:
        u=x*5.5*a;v=(y+1.58*t*b)*3.7
        m=tiles(u,v);dx=fract(u)-.5+.18*(m-.5);dy=fract(v)-.43
        rr=hyp(dx,dy*1.45);bead=disc(dx,dy*1.45,.045+.21*m)
        trail=band(dx,.066*c)*smooth(0,.23,dy)
        skyref=no(x+(dx*.42)*bead,y*1.4,2.2)
        f=.13+.50*skyref+.19*M[10]+.29*M[12]+.13*M[16]+bead*(-.15+2.35*dy)+.53*band(rr-.17,.025)*bead-.21*trail
        return sat(f),steel,.13,bead+.17*trail,0,.11
    if i==48:
        flash=sat(.5+.5*sin(11*TAU*t*b))**8 * (.45+.55*cos(8*t)**2)
        pulse=fract(t*4*b)
        bend=turb(y*1.44,0,floor(t*4*b),4)
        u=x-.24*y-.67*bend
        main=band(u,.026)+.32*band(u,.124)
        branches=M[3]*smooth(-.44,.58,y)*band(u,.74)*.93*a
        glow=main+branches+M[12]*.49
        f=.12+.72*(M[7]-.46)+glow*(.56+.37*flash)+flash*.18*c
        return sat(f),'03061a 151d44 2e436c 6e94ef aecbff fffaff',.51+glow*(.39+flash*3.3),M[7],0,.70
    if i==49:
        front=smooth(.03,.20,2.52*t*a-1.27-x+.29*(M[2]-.5)+.20*y+.14*M[11])
        roll=turb(x-.67*t,y*.68,t,6)
        dust=smooth(-.22,.23,.42*b-y+roll+.35*M[11])
        body=dust*front
        f=.96-.23*q-body*(.58-.87*roll)+.28*(M[10]-.55)+.19*c*(no(x,y,79,1)-.47)
        return sat(f),'24131c 763826 b6682f dfa35b ffd498 9db5b2 668aa9',.4,body,0,.87
    if i==50:
        w=.56*turb(x-.2*t,y,t,1.75)+.31*(M[16]-.5)
        cloud=band(y+.18+.58*x+w,.67)
        hue=.5+.39*sin(11*w*a+5*y+3*t*c+M[5]+M[13]*.45)
        f=lerp(.08+.13*q, .3+.59*hue*b,cloud)+.08*M[5]
        return sat(f),'19365c 4993c1 afcef5 e4e2fa e8a8d0 efd295 b5ffef ffffff',.38,cloud,0,.72
    if i==51:
        f=.06+.43*M[7]+.25*q
        for j in range(3):
            k=(24-j*8)*a;u=(x-.64*sin(5*t)*b-.23*y)*k;v=(y+t*(.66+j*.82))*k
            g=tiles(u,v);dx=fract(u)-.5;dy=fract(v)-.48
            f=f+disc(dx,dy/(1+c*.4),.045+.123*g)*(.47+.21*j)
        f=f+.13*M[10]+.57*M[12]
        return sat(f),sky,.26,sat(f),0,.58
    if i==52:
        u=x+.21*sin(3*y-4*t)+.48*(M[2]-.5)
        rad=.071+.53*q*q*a+.12*band(y+.86,.25)
        cone=1-smooth(rad-.08,rad+.12,abs(u)+.08*M[6]+.05*M[14])
        helical=.5+.5*cos(26*y+u*7+TAU*4*t*b+M[6])
        ground=smooth(-.55,-.87,y)*smooth(.04,.64,t*c)
        f=.72+.25*turb(x,y,t)-cone*(.44+.10*helical)-ground*(.35+.13*no(x,y,18))
        return sat(f),'17121f 39354b 526683 8e9eb1 d8cbb3 fff4d7',.45,cone,0,.67
    if i==53:
        dx=x+.16*turb(x,y,t*c,4)
        d,h,_,_=voro(dx,y,7*a)
        edge=.47*M[4]+.34*band(d-.52,.092*b)
        f=.82-.64*d-edge+.64*(M[7]-.5)+.13*M[16]+.18*no(x,y,113)
        return sat(f),flame, .18+.89*sat(f)**3,1-edge,.18,.63
    if i==54:
        phase=th*floor(3*a)+8.5*r*b+t*4/(r+.29)
        arc=(.5+.5*cos(phase+1.44*M[6]+.20*M[14]))**2
        dust=no(x+t*.2,y,18,3)
        stars=hashv(vec(floor(x*196),floor(y*196)))>.996
        f=.054+(.41*arc+.34*dust+.39*M[12])*(1-smooth(.23,1.25,r))+.91*disc(x,y,.27)+stars*.59*c
        return sat(f),night,.29+f*f*1.7,sat(f),0,.34
    if i==55:
        k=3/a;d,seed,u,v=voro(x,y,k)
        dist=d-.22-.09*seed
        lift=band(dist,.086)*b
        state=smooth(.0,.18,t-.5*seed)
        eject=band(dist-.49*fract((t+.35*seed)*c),.027)*state
        f=.41+.22*no(x,y,38,3)+state*(.37*lift-.23*(dist<0))+.25*eject+.09*M[14]+.08*M[16]+.21*M[12]
        return sat(f),'121118 272831 5a5961 938b84 e4d8c3 fffddd',.06,sat(f),.18,.83
    if i==56:
        R=hyp(x-.23,(y+.12)*1.42);theta=atan(y+.12,x-.23)
        eye=1-smooth(.10,.52*b,R)
        curl=sin(theta+8*R+TAU*t*c)
        field=y+eye*.31*curl+.18*(M[2]-.5)+.047*M[6]
        f=.52+.25*cos(field*23*a+.53*M[13])+.12*sin(field*53)+.36*turb(x-t*.71,y*3,t,4)-.32*eye
        return sat(f),'50232e 9a4540 d48953 ecbe80 f7e5bb fff3d8',.39,sat(f),0,.69
    if i==57:
        u=x+.46-.92*t;v=y+.12-.26*t
        head=disc(u,v,.079*a)
        tail=smooth(-.025,.14,u)*(1-smooth(.67,1.29*c,u))
        haze=(.4*M[5]+.98*M[10]+.53*M[12])
        w=.075+.153*maxi(u,0)
        f=.045+.85*head+.43*band(v,.15)*band(u,.25)+tail*(.62*band(v-u*.21,w)+.49*band(v+.54*u*u*b,w*1.37))*haze
        return sat(f),'030520 0e2153 204896 419eeb 6bfff2 fffef7',.44+sat(f),sat(f),0,.37
    if i==58:
        u=x+.21*sin(y*3.7)
        density=turb(u*a,y*.6,t*.2,4)*1.65+.60*(M[1]-.5)+.27*M[11]-(t-.51)*b+.16*y
        f=.19+.49*density+.27*M[3]+.33*band(density,.17)*c+.13*no(x,y,57)
        return sat(f),'07142c 134660 7e5067 dc8155 f4bd68 fcf1c0',.45,sat(f),0,.87
    if i==59:
        R=hyp(x,y*1.65);theta=atan(y*1.65,x)
        u=R*27/a;v=(theta+t/(R+.36))*47
        bits=tiles(u,v)
        plane=smooth(.23,.31,R)*(1-smooth(.86,1.,R))
        gap=band(R-.66*c,.129*b*smooth(0,.84,t)+.006)
        f=.033+(bits>.48)*(.35+.42*bits+.086*M[14]+.11*M[15])*plane*(1-gap)+.42*M[12]
        return sat(f),'090925 221942 5a528e a6849c ffe1ad ffffff',.34,sat(f),.21,.39
    if i==60:
        phase=TAU*t
        u=y+.25*sin(3.4*x+phase)+.41*(M[2]-.5)+.34*(M[9]-.5)
        beams=no(x*16*b,y,2,2)
        fall=sat(1-(u+.27)/(a*.8))
        curtain=smooth(-.33,-.29,u)*fall*fall
        stars=hashv(vec(floor(x*217),floor(y*217)))>.997
        f=.022+.051*q+curtain*(.43+.81*beams+.21*M[5])*(.84+.13*sin(x*7+phase*2))+.5*stars
        return sat(f),'050b22 123472 2152a8 0dcfba 68ffa5 e3fff5',.66+curtain*.48,f,0,.67
    if i==61:
        line=x+1.39-2.81*t*b+.41*(M[11]-.5)+.23*(M[3]-.5)+.22*turb(x,y,0,11)
        edge=band(line,.052*a)
        paper=.83+.064*M[16]+.09*no(x,y,129)
        f=.04+.14*smooth(-.13,.0,line)+.43*edge+paper*.82*smooth(.016,.18,line)
        return sat(f),'080a11 42251d c33e14 ffad32 fffdd7 71382a c09760 ffeaba',2.7*edge,sat(.28+.51*edge*c),0,.74
    if i==62:
        air=.5+.5*sin(12*t/c+4*x+M[7]*3)
        flameV=sat((.16+.68*M[4]+.36*(M[1]-.38))*(.36+air*.98*a))
        f=.07+.19*no(x,y,47)*b+flameV*.77
        return sat(f),flame,.15+2*flameV,.63-.61*M[4],.41,.56
    if i==63:
        v=y-.29*sin(x*23*a)
        wire=band(v,.087);halo=band(v,.27)
        temp=sat((1-abs(x)*.62)*b*(smooth(0,.54,t)-smooth(.62,.65+.33*c,t)))
        f=.022+wire*(.11+.85*temp)+.23*halo*temp+.044*(M[5]+M[13]+M[16])
        return sat(f),flame,sat(f)**2*1.84,wire,.83,.27
    if i==64:
        force=.58+.25*sin(TAU*t)+.11*M[16]
        u=x+1
        jet=1-smooth(.04,.38*b+u*.03,abs(y)+.14*(M[10]-.52))
        z=fract((u/(force*a+.06))*1.92-t*.84)
        cell=band(abs(z-.5)*.31+abs(y),.21)
        f=.04+.081*M[13]+jet*(.49+.37*cell)*sat(1.18-u/(2.35*force*c+.48))
        return sat(f),'050318 262580 483dcd 1ca3ff 55ecff ffffff',.91+sat(f),sat(f),0,.57
    if i==65:
        h=t*.92*a
        pct=sat(h-.07)
        yy=y+.71*pct*pct-.54*pct
        td=atan(yy,x);rad=hyp(x,yy)
        seg=tiles(td*18,1);ring=pct*(.61+.66*seg)
        trail=band(rad-ring,.077)*(.22+.76*seg)
        sparks=band(sin(37*td),.24)*trail
        d,m,_,_=voro(x,y,8)
        burst=band(d-.46*sat(t*2.4-b),.04*c)*band(rad-.55,.36)
        f=.021+.59*sparks+.38*trail+.44*burst+.046*(M[14]+M[15])+.19*M[12]
        return sat(f),'050516 301154 a02068 fa5226 f7b942 ffffff',.91+1.43*f,sat(f),0,.34
    if i==66:
        drift=smooth(.13,.7,q/b)
        u=x+.12*sin(5*y-7*t)+drift*(.52*(M[2]-.5)+.37*(M[6]-.25))
        w=.075*a+.51*q*q*c
        outer=band(u,w)
        folded=no(u*6,q*3-3*t,2.4,4,t)
        f=.042+.68*outer*(.46+.58*folded+.31*M[10])*(1-q*.54)+.18*band(u+.36*drift,w*.67)
        return sat(f),'050918 17233b 536585 97afd1 f8eeef',.73,sat(f),0,.83
    if i==67:
        lip=.44-.11*cos(x*9)+.18*(M[1]-.5)
        d,m,u,v=voro(x,0,3.4)
        tm=fract(t*(1.33+a)+m)
        stream=band(x-u,.085*b)*smooth(lip,lip-.14,y)*smooth(lip-.62*tm,lip-.38*tm,y)
        ball=disc(x-u,y-lip+tm*tm*1.52,.098*c)
        wax=smooth(lip-.03,lip+.01,y)
        f=.19+.53*sat(wax+ball+stream)+.24*band(y-lip,.058)+.08*M[16]+.11*M[12]
        return sat(f),'230f25 572033 993943 e38e58 ffe4a6 fff5cd',.14,sat(wax+ball+stream),.04,.29
    if i==68:
        v=y+.64-1.18*t*a
        shaft=band(x+.21*(M[1]-.52),.24)*smooth(.12,-.15,v)
        cloud=1-smooth(.22,.42,hyp(x*.72/b,v)-.26*(M[1]-.5)-.15*M[6]+.19*(.46-M[11]))
        body=sat(shaft+cloud)
        f=.17+.05*y+body*(.55+.34*turb(x,y-t,0,11)-.22*q)*sat(1.5-t*c)+.17*band(v,.18)*cloud
        return sat(f),'0a1e37 56718c 5d4942 92715b d3aa83 fff0cb',.23,body,0,.9
    if i==69:
        twist=.32*(M[2]-.5)+.075*M[13]+.24*M[16]
        dist=hyp(x+.2,y-.13)+.18*twist
        start=smooth(.27,.98,t*c)
        film=dist-start*1.46
        f=.54+.36*cos((y+twist)*13*a/b+5*t)
        f=lerp(.036+.72*band(film,.033),f,smooth(.0,.024,film))
        return sat(f),'07163c 26295e af5abd 55dae3 f0ff88 f48379 8e73da',.48,band(film,.076),.38,.12
    if i==70:
        centers=.21+.33*cos(TAU*t*c)*b
        u=hyp(abs(x)-abs(centers),y)
        h=smooth(.38*a,.26*a,u-.061*band(x,.20)+.037*(M[7]-.5))
        top=band(u-.26*a,.066)*.53
        f=.06+h*(.39+.25*sin(y*14+u*7)+top)+.13*M[4]+.31*M[12]
        return sat(f),steel,.21,h,.87,.24
    if i==71:
        axis=x+.2*y-.28*sin(3*y)
        head=1-smooth(.02,.19,axis+1.24-2.69*t*b)
        u=y-.19*x+.47*(M[2]-.5)+.13*(M[10]-.41)+.24*sin(2*axis+mini(t*c*2,1.4))
        stripes=.37+.26*cos(u*34*a)+.14*cos(83*u)+.13*M[13]
        f=.078+.84*stripes*head
        return sat(f),'0d1720 173f53 06837c fdc142 f9f2b9 486878',.21,head*.54+.21*stripes,.4,.22
    if i==72:
        u=x-.64*sin(TAU*t);v=y-.37*cos(TAU*t)
        field=1-smooth(.05,1.21*b,hyp(u,v))
        k=8/a;d,seed,cx,cy=voro(x,y,k)
        h=sat(1-2*d)*field
        f=.19+.14*M[16]+.11*M[4]+.19*M[9]+.69*h+.23*band(d-.17,.082)*field
        return sat(f),steel,.16,h,.89,.145
    if i==73:
        u=th+TAU*t*a/(r+.28)
        v=3*u+6*r+3.51*(M[2]-.5)+.6*M[6]
        q0=sin(v)
        sep=smooth(-.10,.10,q0)
        f=lerp(.15+.10*M[11],.84,sep)
        mix=smooth(.18,.67,t*b-r*.5/c)
        return sat(lerp(f,.52+.16*q0,mix)),'19204c 3f3879 86509b d26d91 fdd990 fff4d9',.27,sat(.31+.36*sep),0,.33
    if i==74:
        radius=.053*b+.51*y*y+.021*M[5]+.074*M[10]
        snap=smooth(.63,.91,t*a)
        outside=smooth(-.067,.0,abs(y)-snap*.5*c)
        bridge=band(x+.066*sin(y*4),radius)*outside
        f=.05+.72*bridge+.14*M[16]+.25*band(x-.07-radius*.37,.056)*bridge
        return sat(f),'220e13 56170f d15e07 f69f17 fdd369 fff4d4',.20,bridge,.07,.14
    if i==75:
        d,seed,u,v=voro(x,y,12/a)
        pores=1-smooth(.12,.29,d)
        wet=1-smooth(.0,.19,y+1.11-2.3*t*b+.55*(M[1]-.5)+.091*M[11])
        f=.76+.092*M[4]-.19*pores-.56*wet+.29*(seed-.5)
        return sat(f),'09242f 086160 178279 aea85b fbc237 ffe694',.14,.68-.52*pores,0,sat(.81-.61*wet*c)
    if i==76:
        u=x*5.4+.37*sin(5*y+t*6)*c
        id=tiles(u,0);v=(y-t*(1.54+id*b))*4.5
        scale=.095+.22*tiles(u,v)*a
        D=hyp(fract(u)-.5,fract(v)-.50)
        shell=band(D-scale,.021)
        lit=disc(fract(u)-.46,fract(v)-.59,.072)
        f=.14+.18*q+.22*M[7]+.34*M[12]+.12*M[15]+.57*shell+.35*lit
        return sat(f),aqua,.31,disc(fract(u)-.5,fract(v)-.5,scale),.19,.15
    raise ValueError(i)

