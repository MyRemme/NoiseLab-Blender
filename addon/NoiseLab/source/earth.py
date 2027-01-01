from core import *


def _cells(x,y,k,jitter=.88):
    """Use the same sites for colour, relief, and front timing."""
    p=vec(x*k,y*k)
    def vor(feat):
        return node('ShaderNodeTexVoronoi',{'Vector':p,'Scale':1,'Randomness':jitter},
                    feature=feat,voronoi_dimensions='2D')
    near=vor('F1')
    v=near.outputs['Position']
    u,w,_=sep(v)
    return F(near.outputs[0]),F(vor('DISTANCE_TO_EDGE').outputs[0]),hashv(v),u/k,w/k


def _line(z,width):
    return 1-smooth(width*.48,width,abs(z))


def _bead(u,v,r):
    d=hyp(u,v)/r
    return (1-smooth(.82,1,d))*(.30+.35*d+.45*_line(hyp(u/r+.25,v/r-.32),.38))


def recipe(i,x,y,t,a,b,c,M):
    # 岩矿与地貌
    if i==13:  # sandstone, recessive bedding
        z=(y+.17*x+.13*sin(3*x)+.36*(M[2]-.5))*(24/a)
        band=.5+.5*sin(z+.39*sin(z*2.3))
        grit=no(x,y,57,2)-.5
        hard=smooth(.32,.78,band+.15*grit)
        dig=smooth(-.17,.16,t*c*1.6-.71-.42*x+.24*M[11]-.58*hard*b)
        h=sat(.3+.39*band+.09*M[13]-.59*dig+.19*grit)
        f=sat(.25+.58*h+.12*sin(3*z)+.18*grit-.18*dig)
        return f,'211319 602d26 a24b2c d88349 f8ca89 fff0d3',0,h,0,.83
    if i==14:  # basalt columns, coherent vertical motion per cell
        d,e,k,u,v=_cells(x,y,3.3/a,.53)
        slope=(b-1)*2.4
        delay=.32+.2*(u*cos(slope)+v*sin(slope))+.26*k
        drop=smooth(delay-.19,delay+.16,t)
        rim=smooth(0,.055,e)
        h=sat(rim*(.56+.27*k-.35*drop*c))
        side=(x-u)*1.3+(y-v)*1.8
        f=sat(.025+rim*(.28+.43*k+.21*side+.07*M[16]-.26*drop*c)+.05*M[15]-.048*M[4]+.19*_line(e-.049,.028))
        return f,'070f1c 15263b 2d4453 5a7077 9eabb5 e6ebfa',0,h,.19,.46
    if i==15:  # concentric silica precipitation
        r=hyp((x+.21*b)*.93,y+.12*sin(3*x)*b)+.48*(M[2]-.5)+.026*M[13]
        z=r*42/a+.58*sin(r*18)+.43*M[14]
        layers=.46+.17*cos(z)+.14*cos(z*2.13)+.16*cos(r*13)+.18*_line(sin(z*2),.26)
        cavity=.94-.93*sat(t*c)
        crust=smooth(cavity-.015,cavity+.014,r)
        facet=no(x,y,29,2)
        trim=_line(r-cavity,.056)
        f=sat(lerp(.02+.19*facet,layers,crust)+.37*trim)
        return f,'0d1127 172b55 185682 259497 77cdc2 f5dbaf fffefa',.33*trim,sat(crust*.64+.24*trim+.12*facet),.06,.18
    if i==16:  # asymmetric slip faces
        th=.58+(a-1)*2
        u=x*cos(th)+y*sin(th)-1.12*t
        v=y*cos(th)-x*sin(th)
        bed=u+.12*sin(4*v+u*2)+.35*(M[10]-.5)
        z=fract(1.82*bed)
        peak=.74+.12*(c-1)
        h=mini(z/peak,(1-z)/(1-peak))
        ripples=.5+.5*sin(138*bed/b+.98*sin(9*v))
        f=sat(.24+.48*h+.14*ripples+.29*(M[5]-.5)+.08*M[16]-.22*smooth(peak-.02,peak+.02,z))
        return f,'381918 88402a c67339 e9a55a f7d593 fff2c6',0,sat(h*.85+ripples*.13),0,.84
    if i==17:  # pendant calcite and droplets
        u=(x+.88)*2.75*a
        k=hashv(vec(floor(u),8))
        s=fract(u)-.5
        age=fract(4*t/b+k)
        tip=.34-.69*k-.27*t*c
        depth=y-tip-abs(s)*1.55+.063*sin(12*y)+.34*(M[1]-.5)
        rock=smooth(-.02,.012,depth)
        coat=.53+.23*cos(36*s+3*y)+.15*sin(38*depth)+.1*M[16]
        drop=_bead(s*.46,y-tip+.038+1.35*age*age,.042)
        f=sat(.045+.12*M[1]+rock*coat+.76*drop+.27*_line(depth,.03)+.25*M[12]*(1-rock))
        return f,'05141d 0b3446 376469 8b8976 ddbc88 f9e9be',drop,sat(rock*.75+.16*f+.42*drop),0,.37
    if i==18:  # buoyant vesicles
        d,e,k,u,v=_cells(x,y,4.6)
        rad=(.12+.23*k)*a
        hole=1-smooth(.65*rad,rad,d)
        rim=_line(d-rad,.054)
        age=fract(2.8*t/c+k)
        bubble=_bead(x-u-.015*sin(age*8),y-v-.38*age*age,(.02+.047*k)*b)
        grain=no(x,y,43,2)
        h=sat(.38+.26*grain+.25*M[1]+.13*rim-.47*hole)
        f=sat(.07+.88*h-.09*M[4]+.7*bubble+.39*M[12])
        return f,'071422 163241 476161 998d73 d8c79c fffefa',.32*bubble,sat(h+.23*bubble),0,.76-.46*bubble
    if i==19:  # downslope gravel and a rolling boulder
        slope=.58*abs(x)-.36+.35*(M[1]-.5)
        d,e,k,u,v=_cells(x,y,7/a)
        rock=smooth(.006,.082,e)*sat(1.05-.84*d)
        terrain=smooth(-.02,.01,slope-y)
        run=smooth(.12*b,.49+.38*c,t)
        px=-.83+.85*run
        py=.58*abs(px)-.26+.07*abs(sin(run*11))
        face=hyp(x-px,y-py)
        disk=1-smooth(.099*a,.116*a,face)
        f=sat(.12+.11*M[16]+terrain*(.1+rock*(.24+.49*k)+.13*M[15])+disk*(.52+.15*cos(atan(y-py,x-px)+run*8)))
        return f,'111d28 283844 554b41 958066 d5b887 f6e2bd',0,sat(terrain*rock*.68+disk*.77),0,.75
    if i==20:  # curling mud flakes
        d,e,k,u,v=_cells(x+.09*no(x,y,7),y,3.8/a)
        dry=smooth(-.13,.14,t*1.7-.76-.62*x+.13*M[3]-.22*M[16])
        crack=smooth(.008*b,.046*b,e)
        lip=crack*(1-smooth(.035,.15,e))*dry*c
        grain=no(x,y,28,3)
        h=sat(.47+.11*grain+.35*lip-.49*dry*(1-crack))
        f=sat((.17+.32*dry+.19*k+.18*grain-.071*M[4])*lerp(1,crack,dry)+.25*lip)
        return f,'150e11 34211d 73412e b77549 d9ab74 f4dab3',0,h,0,.39+.48*dry

    # 金属与工业
    if i==21:  # brushing and specular sweep
        ang=(a-1)*1.9+.19
        u=x*cos(ang)+y*sin(ang)
        v=y*cos(ang)-x*sin(ang)
        grain=no(2.3*u/b,112*v,1,2)-.5
        phase=u-1.38*sin((t*c-.5)*3.14)+.25*(M[10]-.5)
        band=_line(phase,.38)+.35*_line(phase+.55,.13)
        f=sat(.27+.32*grain+.33*(M[5]-.5)+.09*M[16]+band*.53+.12*sin(6*v))
        return f,'071724 183148 45627a 9ab1c0 d7e1e7 ffffff',.22*band,sat(.5+.7*grain+.23*(M[5]-.5)),.89,sat(.31+.22*grain-.14*band)
    if i==22:  # zinc spangle
        d,e,k,u,v=_cells(x,y,4/a)
        th=k*b*TAU
        facet=abs(cos(th+x*.43))
        branches=.5+.5*sin(99*((x-u)*sin(th)+(y-v)*cos(th)))
        arrival=.65*d+.31*k+.23*M[16]
        cold=smooth(arrival-.095,arrival+.04,t*c)
        rim=_line(t*c-arrival,.045)
        f=sat(lerp(.19+.10*M[15],.25+.42*facet+.15*branches+.11*k,cold)+.28*rim-.11*M[4])
        return f,'0b1a25 274055 496a7c 96b4b9 d4ddda fff5db',.14*rim,sat(.45+.22*cold+.16*rim-.15*M[4]),.85,.29
    if i==23:  # weld bead
        v=(y-.09*sin(x*4)-.21*(M[2]-.5))/a
        scan=2.58*sat(t*c)-1.27-x
        laid=smooth(-.02,.055,scan)
        bead=_line(v,.18)*laid
        ridge=.5+.5*cos((x-.064*cos(v*16))*62/b)
        pool=_line(hyp(scan,v),.15)
        tint=_line(v,.37)*laid*(1-smooth(0,.94,scan))
        f=sat(.15+.1*M[16]+.057*M[13]+.35*bead*(.45+ridge)+.32*tint+pool)
        return f,'0c1621 314759 53678c 8f4d6c d36932 ffb639 fffff4',4.6*pool,sat(.18+.61*bead*(.72+.28*ridge)),.79,.33
    if i==24:  # turned brass
        r=hyp(x,y)
        theta=atan(y,x)
        cut=1.13-.95*sat(t*a)
        reveal=smooth(cut-.02,cut+.02,r)
        groove=.5+.5*cos(215*r+.47*M[13])
        curl=hyp(x-cut,y-.16*c)
        spiral=_line(sin(38*curl/c-atan(y-.16*c,x-cut)),.39)*(1-smooth(.13*c,.20*c,curl))
        hot=_line(hyp(x-cut,y),.075)
        f=sat(.15+.31*abs(cos(theta*2+.25))+.13*M[14]+reveal*(.11+.19*groove*b)+.42*spiral+.77*hot+.36*M[12])
        return f,'261515 694023 b57738 e8a74b f9d997 fff7da',2*hot,sat(.58-.18*groove*b*reveal+.33*spiral),.84,.24
    if i==25:  # delaminating enamel
        d,e,k,u,v=_cells(x,y,5.1)
        stain=.52*M[11]+.86*M[1]-.39
        swell=sat(t*1.34+.38*stain-.47*k-.31*d)
        region=smooth(.28,.57,stain*a+.33*t)
        pop=smooth(.58*c,.71*c,swell)*region
        rim=_line(swell-.62*c,.083)*region
        dome=region*(1-pop)*swell*b
        f=sat(lerp(.73+.17*M[1],.1+.27*no(x,y,46,2)+.1*k,pop)+.16*rim+.13*dome+.13*M[12])
        return f,'1a0d0d 7e2f16 cb6925 743421 0a666a 38b5ad b5f6da',0,sat(.4+.33*dome-.26*pop+.32*rim),pop*.57,.28+.49*pop
    if i==26:  # tyre under load
        u=abs(x)
        rib=smooth(.02,.05,abs(fract(u*2.48+.16)-.5))
        tread=smooth(.05,.12,abs(fract((y-.43*u)*4.6)-.5))
        crest=rib*tread
        contact=1-smooth(.19*b,.66*b,u)
        wear=sat(contact*t*c*1.5*(.76+.24*M[16]))
        dust=no(x,y,57,2)-.5
        h=sat(.79-.3*a*(1-crest)-.36*crest*wear+.03*M[15])
        f=sat(.11+.42*crest+.21*dust+.08*M[13]+.06*M[15]+wear*(.24-.46*crest)-.1*(a-1)*(1-crest))
        return f,'030508 101a23 2e3d4b 435666 8d9eaa b7c7ca',0,h,0,.75-.34*wear
    if i==27:  # carbon steel bevel
        v=y-.27*x+.19
        p=x-(b-1)*.78
        hit=smooth(.24,.30,t)
        gap=hit*maxi(0,.34*c-1.5*abs(p)+.34*(M[1]-.5)+.09*M[3])
        blade=smooth(-.012,.012,v-gap)
        bevel=_line(v-gap,.18*a)
        grain=no(x*3,v*93,1,2)
        spark=M[12]*(1-blade)*_line(p,.58)*_line(t-.36,.25)
        f=sat(.052+blade*(.17+.35*grain+.43*bevel+.13*cos(5*x-8*t))+.93*spark)
        return f,'060e1b 1a293c 495768 8396ac d5e9ef fffffe',3*spark,sat(blade*(.57-.29*bevel)),.83,.24
    if i==28:  # perforated acoustic sheet
        u=x*4/a
        v=y*4/a
        d=hyp(fract(u+.5*floor(v))-.5,fract(v)-.5)
        hole=smooth(.269,.31,d)
        dust=_line(d-.313,.089)*b*sat(M[1]+M[15]*.56)
        phase=t*c*4-.92*hyp(x,y)
        wave=.5+.5*cos(phase*TAU)
        left=sat(1.1-1.15*t+.25*wave)
        falling=_line(fract(v+.5+phase)-.5,.075)*_line(fract(u)-.5,.26)*(1-left)
        f=sat(.035+hole*(.23+.26*M[9]+.16*wave)+.51*dust*left+.36*falling)
        return f,'050912 172131 324555 739195 d1ad78 ffe5b8',0,sat(.55*hole+.29*dust*left),.52,.58

    # 冰雪与水体
    if i==29:  # sequential footfalls
        row=floor((y+1)*2.1)
        u=x-.225*cos(row*3.141593)+.09*sin(y*5)
        v=fract((y+1)*2.1)-.5
        sole=mini(hyp(u/.14,(v-.13)/.29),hyp(u/.103,(v+.24)/.14))+.25*(M[1]-.5)
        step=smooth(.18*row,.18*row+.1,t)
        mark=step*(1-smooth(.8,1.04,sole))*b
        lip=step*_line(sole-1.09,.235)*c
        f=sat(.57+.28*M[1]+.077*M[16]+.14*M[12]+.14*lip-mark*(.24+.15*a+.08*sin(v*46)))
        return f,'112646 245584 6598c0 abcee0 e5f0f7 ffffff',.27*M[12],sat(.45*a+.17*M[1]+.19*lip-.32*mark),0,.64
    if i==30:  # snow sliding off tiles
        pitch=.19*b
        roof=y-pitch*x
        tile=.5+.5*cos(25*x+2*floor(roof*4.2))
        shift=1.84*smooth(.12,.95,t*c)*b
        fleck=no(x,roof+shift,9,3)
        slab=_line(roof+shift-.23+.31*(fleck-.5),.42*a)
        cap=smooth(.45,.59,roof+.16*M[11]+.25*(M[1]-.5))
        snow=maxi(slab,cap)
        eave=smooth(-.44,-.42,roof)
        f=sat(lerp(.07+.12*M[16]+eave*(.21*tile+.07*M[1]),.67+.27*fleck,snow))
        return f,'0d1d32 4e363d 944e37 c9865a 81aed0 d7effd ffffff',0,sat(.18*tile*eave+.71*snow),0,.63
    if i==31:  # icicles
        u=(x+1.03)*2.42
        k=hashv(vec(floor(u),4))
        s=fract(u)-.5
        age=fract(3*t*b+k)
        tip=-.86+.67*k+.17*floor(t*3*b+k)
        tube=y-tip-abs(s)*(2.45+.68*k)+.15*(M[10]-.5)
        rib=.5+.5*sin(s*75*a+2*sin(y*5)+2*M[13])
        ice=smooth(-.012,.006,tube)
        drop=_bead(s*.42,y-tip+.02+1.68*age*age,.053*c)
        f=sat(.08+.12*M[10]+ice*(.27+.35*rib+.13*M[13])+.38*_line(tube,.055)+.82*drop+.13*M[12])
        return f,'06182e 0e3754 207194 64b7d0 bcecff ffffff',.17*drop,sat(.7*ice+.23*drop+.07*ice*rib),.09,.12
    if i==32:  # drifting pack ice
        sep=abs(.57-t*b)
        rebound=.16*c*abs(sin(sep*9))*(t*b>.57)
        gap=sep*.78+rebound
        u=abs(x)-gap
        d,e,k,p,q=_cells(u,y,3.25/a,.89)
        edge=u+.12*(M[7]-.5)
        floe=smooth(0,.015,edge)*smooth(.013,.052,e)
        lift=_line(edge,.084)*_line(sep,.17)
        f=sat(.055+.11*M[7]+floe*(.51+.22*k+.13*M[15]+.38*lift+.045*M[4]))
        return f,'011932 064563 11869e 88c9d8 d5edf0 ffffff',0,sat(.07+.55*floe+.32*lift*floe),0,.44
    if i==33:  # glacial compression
        bank=abs(x)/b
        flow=t*(.21+1.33*c*(1-smooth(0,.85,bank)))
        v=y+flow+.22*M[2]+.29*(M[10]-.5)
        z=v*42/a
        ribbon=.5+.5*sin(z+1.76*sin(.31*z))
        ice=sat(.29+.29*ribbon+.18*sin(12*v)+.32*M[10]+.067*M[13])
        shelf=smooth(.68,.95,bank+.46*(M[2]-.5))
        f=sat(lerp(ice,.04+.28*M[2],shelf)+.21*_line(ribbon-.32,.14))
        return f,'041927 103951 146087 2799b1 95d9ed eafcff',0,sat(.22+.58*f+.14*shelf),.03,.27
    if i==34:  # superposed expanding packets
        waves=0
        for px,py,delay in [(-.38,.28,.04),(.43,-.32,.32),(.23,.62,.77),(-.63,-.64,.56)]:
            age=fract(1.8*a*t+delay)
            d=hyp(x-px,y-py)
            front=d-1.5*b*age
            waves+=sin(56*front)*_line(front+.092,.235)*(1-smooth(.14,.15+.7*c,age))
        reflection=no(x+.028*waves,y,2,3)
        h=sat(.48+.19*waves+.023*M[13])
        f=sat(.09+.61*reflection+.31*waves+.08*M[14]+.32*M[12]+.027*M[13])
        return f,'041921 0d383f 136368 378e89 9bd9c5 effbf1',.18*M[12],h,.14,.135
    if i==35:  # caustics across a stationary bed of pebbles
        d,e,k,u,v=_cells(x,y*1.31,3.62)
        bed=smooth(.005,.103,e)*sat(1-.72*d)
        px=x+b*(M[7]-.5)*.74+.12*sin(y*5+t*TAU)
        py=y+b*(M[2]-.5)*.44+.21*cos(x*4+t*4)
        wave=no(px,py,3.4,3,t*2.45)
        depth=.44+.4*a+.31*y
        net=_line(wave-.5,.044*c*depth)
        f=sat(.11+.33*k*bed+.22*bed+.48*net+.084*M[3]-.09*depth)
        return f,'041927 0d424d 1a7776 57b399 bde89f fefed1',.84*net,sat(.13+.77*bed),.08,.185
    if i==36:  # streaked curtains
        v=y+4.85*t*b
        u=x+.04*sin(3*v+6*x)+.057*(M[7]-.5)
        ropes=no(16*u,1.37*v,1,3)
        folds=no(68*u,3.8*v,1,2)
        sheet=smooth(.43,.56,ropes+.16*a-.14*c+.08*y)
        edge=_line(ropes+.16*a-.14*c+.08*y-.49,.084)
        spray=M[12]*(1-sheet)*sat(.72-y)
        f=sat(.12*M[10]+.085+sheet*(.53*folds+.49*ropes+.16*M[7])+.25*edge+.83*spray)
        return f,'011220 092e3b 186079 64acc0 b1dfec ffffff',.3*spray,sat(.11+.52*sheet+.21*edge+.12*spray),0,.19

    # 植物与有机表面
    if i==37:  # vein transport
        u=x+.065*sin(y*3)
        z=(y-.63*abs(u)-.24*u*u)*23/a
        mid=_line(u,.026)
        side=_line(sin(z),.21)*.76
        vein=maxi(mid,maxi(side,.43*M[3]))
        leaf=smooth(.015,.05,1-abs(u)*1.46-y*y)
        arrival=.22*(1+y)+.54*abs(u)+.2*(1-vein)+.07*M[16]
        green=smooth(arrival-.14*c,arrival+.06*c,t*b)
        f=sat(leaf*(.19+.13*M[10]+.39*green+.26*vein)+.06*M[10])
        return f,'061613 342b14 99672d 906620 236933 59b343 d3ea75',0,sat(.12+leaf*(.42+.29*vein)),0,.43
    if i==38:  # resin in bark fissures
        path=x+.067*sin(5*y)+.17*(no(x,y,3)-.5)
        r=abs(sin(11*path))
        split=_line(r,.48)
        grain=no(32*x,4*y,1,4)
        bark=.21+.28*grain+.2*M[5]-.24*split*a+.09*M[11]
        end=.71-1.62*sat(t/(.31+.67*c))
        stream=_line(path,.093*b)*smooth(end-.035,end+.025,y)*(1-smooth(.62,.77,y))
        bead=_bead(path,y-end,.114*b)
        f=sat(lerp(bark,.72+.16*M[16]+.12*_line(path+.031,.018),stream)+bead*.54)
        return f,'170c0d 361813 663523 945535 9f3c0a ed810f fff1ab',.36*stream,sat(.51*bark+.58*stream+.37*bead),0,.76-.54*stream
    if i==39:  # moss colonisation
        stone=no(x,y,31,4)
        moisture=1-M[1]+.18*(1-M[16])
        fronts=smooth(-.12,.13,moisture-.56*a+.85*(t*c-.47)-.28*x)
        hairs=no(105*x,58*y/b,1,2)
        tuft=sat(.35+.68*hairs+.33*M[12]+.45*(moisture-.54))
        f=sat(lerp(.04+.32*stone+.09*M[1],.38+.57*tuft,fronts))
        return f,'141d26 455059 767467 224533 4a7b30 9fbe45 d9ed8b',0,sat(.13+.31*stone+fronts*tuft*.34*b),0,.82
    if i==40:  # seed head with hairline branching
        px=x+.17
        py=y-.10
        r=hyp(px,py)
        th=atan(py,px)
        z=(th/TAU+.5)*floor(63*a)
        k=hashv(vec(floor(z),.2))
        seed=_line(fract(z)-.5,.073+.36*smooth(.34,.67,r))*_line(r-.42,.29)
        loose=smooth(.04,.16,t*b-.72*c*k-.17-.11*cos(th))
        puff=seed*(1-loose)*(.64+.36*M[14])
        fleck=no((x-2*t*b)*22,(y-.69*t)*28,1,2)
        flying=smooth(.68,.77,fleck)*smooth(-.24,.44,x)*t*b+M[12]*t
        f=sat(.1+.31*M[7]+.25*_line(px-.1*py,.015)*(py<0)+.54*_line(r,.19)+.72*puff+.76*flying)
        return f,'041420 0c3443 226065 8caa92 eae7c1 fffffa',.48*puff+.34*flying,sat(.12+.54*puff+.34*flying),0,.72
    if i==41:  # underside of a mushroom
        u=x
        v=(y-.35)*2.08
        r=hyp(u,v)
        th=atan(v,u)
        cap=1-smooth(.862,.915,r)
        gill=(.5+.5*cos(th*floor(52*a)+M[14]+.8*sin(7*r)))**3
        stalk=_line(x+.05*sin(y*6),.113)*(y<.43)
        age=fract(t*3/b)
        dust=no(47*x,41*(y+1.34*age),1,1)
        cloud=smooth(.76-.108*c,.785-.108*c,dust)*_line(y+.05+age,.39)*(1-age)
        spores=(cloud+M[12]*c)*(1-cap)*_line(x,.83)*(y<.26)
        f=sat(.06+.15*M[13]+.34*stalk+cap*(.19+.37*gill+.18*r)+.82*spores)
        return f,'130f1e 301625 763230 b46242 f8b266 fff1b2',.69*spores,sat(.09+.46*cap+.26*gill*cap+.18*stalk),0,.51
    if i==42:  # porous citrus peel
        edge=y-.39+.43*x*x*t*b
        skin=1-smooth(-.012,.012,edge)
        d,e,k,u,v=_cells(x,y,11*a)
        pore=1-smooth(.029,.18,d)
        pressure=smooth(.28,.73,t*b+.28*M[16]-.26*k)
        h=sat(skin*(.46+.14*M[4]-.27*pore+.12*k))
        age=fract(2.3*t+k*.16)
        drops=no(39*(x-.23*x*age*c),36*(edge-1.14*age*c),1,1)
        jet=(1-skin)*pressure*(M[12]+smooth(.66,.74,drops))*(1-smooth(.45,.96,edge))
        f=sat(.058+.068*k+skin*(.34+.22*k+.15*M[4]-.22*pore-.15*pore*pressure)+.22*_line(edge,.043)+.91*jet)
        return f,'0b2525 1e4841 8a2f0a d95a05 f6900e ffcf4d fffac0',.63*jet,h,0,.41
    if i==43:  # uncurling fiddlehead
        progress=sat(t/b)
        tip=-.47+1.25*progress
        trunk=x+.19*sin(3*y)
        v=(y+1)*6/c
        theta=atan(y-tip,trunk-.22)
        r=hyp(trunk-.22,y-tip)
        curl=_line(sin(r*25*a-theta),.36)*(1-smooth(.17,.34,r))*(1-progress)
        stem=_line(trunk,.031)*(y<tip)
        spread=sat((tip-y)*3-.08*M[15])
        shoot=abs(trunk)/(.15+.36*spread)
        leaves=_line(fract(v-.94*abs(trunk))-.5,.31)*_line(shoot-.47,.52)*spread
        fern=sat(stem+curl+leaves)
        f=sat(.032+.078*M[16]+fern*(.46+.25*M[14]+.14*M[15]+.15*spread))
        return f,'051619 0c2c2b 175339 329042 84c342 e5f893',.12*fern,sat(.1+.65*fern),0,.4
    if i==44:  # petal velvet and merging dew
        u=x+.43*(a-1)*y+.18*sin(2.3*y)
        rib=.5+.5*sin(72*u/(1.46+.58*y)+.72*M[5])
        petal=1-smooth(.89,.92,hyp(.96*x,.88*(y-.18)))
        height=.65-1.56*sat(t*c)
        gap=.47*(1-smooth(.12,.62,t*c))
        bead=_bead(abs(u)-gap,y-height,.11+.046*(1-gap*2))
        glint=M[12]*b*petal
        velvet=.26+.22*M[16]+.19*M[5]+.14*rib
        f=sat(.04+petal*velvet+.63*bead+.39*glint)
        return f,'0c1a2c 461329 921539 d7395b f48a90 fed6bf ffffff',.29*bead,sat(.1+petal*(.35+.079*rib)+.42*bead),0,sat(.63-.52*bead)
    raise ValueError(i)

