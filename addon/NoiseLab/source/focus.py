from core import *
def softline(dist,w):return 1-smooth(.45*w,w,abs(dist))
def eruption(x,y,t,width,heat,progress,warp,ridge,life):
    a=no(x+.55*warp,y-.39*warp,2.25,5)
    vein=tag(sat(1-abs(a-.50)/(.047*width))**2,'vein · 矿脉')
    born=tag(.30+.47*sat(.49+.37*x+.16*y+.46*(a-.5)+.23*(warp-.5)-.17*vein-.08*ridge),'arrival · 到达时刻')
    mask=progress*t-born
    edge=1-smooth(0,.064*(.48+.52*life),abs(mask))
    heatwave=smooth(.09,.46,t)
    temp=vein*(.46+.49*heatwave)+.79*edge+.28*ridge*heatwave
    return sat(temp),born,edge,vein,mask
def recipe(i,x,y,t,a,b,c,M,d=1):
    p=x*.5+.5; q=y*.5+.5;r=hyp(x,y);ang=atan(y,x)
    if i==1:
        hot,birth,edge,vein,mask=eruption(x,y,t,a,b,c,M[2],M[3],d)
        grain=no(x,y,54,3)
        ash=(.16+.18*M[1]+.22*(grain-.5)+.10*(no(x,y,16)-.5))
        f=lerp(ash,.99,sat(hot*1.36))
        return sat(f),'060913 141627 2c3544 681e0a d0410b ff901d fff7bb',hot**2*4.6*b, .75- .39*vein+.22*grain+.06*edge,.45,.26+.37*grain,1-smooth(-.005,.004,mask)
    if i==2:
        u=M[1]-.5;v=M[2]-.5;detail=no(x,y,70,3)-.5
        wet=smooth(.44,.58,t*a+1.19*u*b+.64*v+.65*detail)
        f=.14+.23*(u+detail)+wet*(.61+.24*v)+.13*(no(x,y,23*c)-.5)
        return sat(f),'4a180d b65925 f7ba70 381d14 0a443e 248272 8fdfc5',.095,wet*.5+detail,.91-.82*wet,.28+.4*wet
    if i==3:
        v=M[4];fine=M[3];k=no(x*a,y*a,6)
        freeze=smooth(.45,.55,t*c-.31*y+.24*(k-.5)+.09*v)
        veins=sat(v*b+fine*.46)
        f=.11+.29*k+freeze*(.28+.45*veins)+.1*no(x,y,48)
        return sat(f),'05112a 0f3454 217397 6fbbd6 d5f7ff ffffff',.1+.52*veins*freeze,freeze*veins,.28,.30
    if i==4:
        swirl=(M[6]-.33)*c;v=M[2]-.5
        k=.48+.45*y+.13*sin(4*x+TAU*t*a)+.27*v+.17*(M[7]-.5)
        wave=fract(k*1.7-.66*t*a+.06*swirl)
        foam=1-smooth(.014,.13*b,abs(wave-.24))
        lace=softline(no(x,y,26,3)-.5,.022)*smooth(.2,.37,k)
        f=lerp(.09+.32*(1-y)*.54+.22*v,.69+.092*v,1-smooth(.23,.29,k))
        return sat(f+foam*(.35+M[7]*.6)+lace*.26),'081a40 085c88 1598a5 80d6c8 dab778 ffe1ab d6ffff ffffff',.24,foam+.16*swirl,.23,.28
    if i==5:
        paper=no(x,y,139,2)-.5;fil=M[5]-.5
        edge=M[2]-.5;fb=M[1]-.5
        brush=no(x*1.3,y*8,2.3,3)-.5
        p0=x+.085*sin(6*y)+.32*edge
        d0=hyp(p0*.71,y-.23*x+.11*sin(4*x)+.25*edge)
        dist=d0+(brush*.19+paper*.043+fil*.12)*a
        arrival=.045+dist*.78+.27*fb
        wet=smooth(-.03,.18,t*b-arrival)
        black=smooth(.06,.28,t*b-arrival)
        gap=smooth(.56,.77,no(x*1.4,y*26,7,3)+.42*brush+fil*.12)*c
        body=wet*.47+.57*black-.35*gap*black+.19*brush*black
        rim=.31*softline(dist-t*b*1.07,.017)*wet
        dry=.13*softline(dist-.56-.12*fb,.013)*smooth(.60,.98,t)
        f=sat(.94+.088*paper+.045*fil-sat(body+rim+dry)*.89)
        return f,'090e19 25313b 48525b 788783 a1aaa3 d6ceb7 f2e7ce fff8ea',.93,.4+.24*paper-.12*wet,0,.9
    if i==6:
        g=smooth(.40,.74,M[4]*b+.14*(M[2]-.5))
        head=x*.37+.51+(M[2]-.5)*.16*a
        f=.15+.22*M[2]+no(x,y,4)*.16
        f=lerp(f,.055+.79*smooth(-.04,.02,t*c-head),g)
        return f,'153535 387771 88c9b6 d3eed4 522e16 d38a23 ffe9a3',.20+3*g*softline(t*c-head,.066),.5-.32*g,.09+.86*g,.22
    if i==7:
        z=3.9+3*y+1.14*sin(x*3+1.4)+2.4*(M[1]-.5)+.21*(M[8]-.5)
        k=floor(z*a); h=smooth(.0,.26,t-k*.063*d)
        shadow=softline(fract(z*a)-.023,.135*b)
        f=sat(.51+k*.069-.2*shadow-.25*(1-h))
        return f,'0c253b 104154 2a7877 6ea688 e3d4a3 fca052 d64f37 921e3b 360f29',.64,sat(.07*k+.44*h+.14*sin(c*h*3.14)*fract(z)),0,.77
    if i==8:
        grain=M[5]-.5;v=M[2]-.5
        wind=sin(4*x-t*TAU)*.11*c
        stroke=sin((x*sin(.54*b)+y+wind+.26*v)*a*78)
        cut=smooth(-.04,.04,stroke+3*v+1.4*grain)
        sun=1-smooth(.32,.33,hyp(x-.39,y-.31))
        f=lerp(.995-.58*sun,.027,cut)
        return sat(f+.07*grain),'0b1c2a 211f27 ce3e23 b63820 e6bf84 ffe5b7',.91,1-cut,0,.68
    if i==9:
        time=t
        hot=smooth(0,.50,time)*(1-smooth(.65,1,time))
        q=y*.49+.5
        drift=.09*sin(9*q-13*time)+.14*q*sin(6*x-23*time)
        u=(x+drift)*1.38; v=(q-.96*time*b)*1.7
        w=no(u,v,2.7,3,time*2.5)-.5
        wisps=no(1.8*u+.35*w,v,3,2,time)-.5
        side=abs(x+drift+.37*w+.1*wisps)
        field=.29+.49*hot*c-.71*q-.82*side+.64*w+.3*wisps+.11*(M[2]+M[7]+M[8]-1.5)
        field=field-.48*smooth(.84,1,t)
        levels=maxi(floor(5*a),2)
        f=floor(sat(field*1.96)*levels)/levels
        return sat(f),'101435 de1e47 ff4921 ff891e ffc335 fff7b6',1.12,f,0,.65
    if i==10:
        pulse=.13+1.36*t
        shape=r+.12*cos(14*c*ang)+.085*sin(23*ang)+.21*(M[1]-.5)
        ring=shape-pulse
        dot=hyp(fract((x+y)*13/a)-.5,fract((x-y)*13/a)-.5)
        body=.28+.2*M[8]+.20*(ring<.17)
        f=lerp(body,.02,dot<.27)
        f=lerp(f,.85,ring<-.01);f=lerp(f,.99,ring<-.17)
        f=lerp(f,0,softline(ring,.038*b));f=lerp(f,0,softline(ring+.19,.02*b))
        return sat(f),'190f30 1e3769 0364a9 d7285a f74328 ffc624 fff6ce',.94,.28+.55*(ring<0),0,.65
    if i==11:
        xx=floor(x*18/a);yy=floor(y*18/a);block=hashv(vec(xx,yy))
        v=1-abs(2*t-1)
        head=.46+.28*x+.23*(block-.5)*b+.08*(M[8]+M[4]-.5)
        k=head-v*.9*c
        f=lerp(.03+block*.06,.28+block*.32,smooth(-.04,.06,k))
        return sat(f+.46*softline(k,.14)),'030523 111556 531e9c 7934ef 009bdd 3cfff6 ffffff',1.1,sat(.37+.52*softline(k,.135)*d),.37,.24
    if i==12:
        phase=TAU*t;drift=(M[9]-.5)*.045
        u=ang+phase*floor(1.25*b)+drift;v=ang-phase
        ring=softline(r-.77,.012*c)+softline(r-.70,.009*c)+softline(r-.57,.012*c)
        mark=softline(r-.63,.044)*softline(sin(32*u),.24)
        petal=softline(r-.34-.16*cos(floor(6*a)*v),.019*c)
        flare=softline(r-.78-drift,.064)*(.55+.45*cos(3*u))
        f=.05+ring*.89+.68*mark+petal*.7+flare*.42+.15*M[3]+.11*M[6]
        return sat(f),'08031c 27105a 5031b6 ac57ed 4bdcf7 fdfcff',1+f**2*1.8,sat(f),.4,.18
    raise ValueError(i)

