from core import *


def _ink(d, width, aa=.008):
    """Smooth interior of a stroke or signed distance contour."""
    return 1-smooth(width-aa,width+aa,abs(d))


def _disc(d,radius,aa=.008):
    return 1-smooth(radius-aa,radius+aa,d)


def _rnd(u,v):
    return hashv(vec(floor(u),floor(v)))


def _cells(x,y,scale):
    # The closest feature and edge distance must use the same 2D cell lattice.
    p=vec(x,y)
    def vor(feature):
        return node('ShaderNodeTexVoronoi',{'Vector':p,'Scale':scale,'Randomness':.89},
                    feature=feature,voronoi_dimensions='2D')
    tile=vor('F1')
    return F(vor('DISTANCE_TO_EDGE').outputs[0]),hashv(tile.outputs['Position'])


def recipe(i,x,y,t,a,b,c,M):
    # C01 · Traditional crafts
    if i==77:  # Inlaid nacre. Independent pieces catch the moving reflection.
        edge,key=_cells(x,y,6.7/(.25+.75*a))
        shell=smooth(.007,.036,edge)*smooth(.11,.21,key)
        angle=TAU*(t+.63*b*key+.14*x-.23*y)
        rainbow=.58+.31*sin(angle)+.08*sin(2*angle+7*key)
        gloss=sat(c*(.4+.6*cos(angle-.7))**6+.64*M[12])
        f=lerp(.018+.076*M[16],.43+c*(rainbow-.43)+.19*gloss,shell)
        return sat(f),'080d17 162234 177788 97ebcf 9d89e5 f299a6 fffbe1',.44*shell*gloss,sat(.32+.46*shell-.13*M[4]),.37,.21
    if i==78:  # Copper partitions with independently filling enamel pools.
        w=.27*(M[2]-.5)
        edge,key=_cells(x+w,y+.07*sin(6*x),3.35)
        wire=_disc(edge,.032*a,.009)
        fill=smooth(.01,.28,t*b-.59*c*key)
        dome=smooth(.02,.23,edge)
        kiln=lerp(.065+.11*dome,.32+.31*key+.075*dome+.05*M[15],fill)
        f=lerp(kiln,.77+.23*_disc(edge,.012*a)+.035*M[4],wire)
        return sat(f),'120e1b 172442 055977 10a4a1 8cdac7 b45f23 ffe09b',.08*wire,sat(.07+.69*fill*dome+.84*wire),wire,.22
    if i==79:  # Carve stepped lacquer terraces into a scrolling peony relief.
        n=floor(a*7+3)
        r=hyp(x,y)
        theta=atan(y,x)
        petal=.5+.5*cos(7*theta+4*r+2*M[1])
        relief=sat(.29+.43*petal+.17*cos(19*r-4*petal)+.18*(M[8]-.5))
        layers=floor(n*relief)/n
        tool=2.65*t-1.32-x-.19*(M[16]-.5)
        cut=smooth(-.125*c,.125*c,tool)
        h=sat(.85-.73*b*cut*(1-layers))
        f=.13+.81*h-.22*cut*_ink(fract(n*relief)-.05,.045,.025)
        return sat(f),'290513 640917 a91e16 d44b24 f39d4d',0,h,.09,.32
    if i==80:  # Square seal with folded meanders and a moving transfer front.
        u=x+.025*sin(y*6)
        v=y-.025*sin(x*7)
        square=maxi(abs(u),abs(v))
        meander=abs(maxi(abs(abs(u)-.32),abs(abs(v)-.32))-.206)
        relief=maxi(_ink(square-.75,.051),maxi(_ink(meander,.061),_ink(mini(abs(u),abs(v)),.035)*_disc(square,.64)))
        grit=no(x,y,49/(.3+.7*a),2)+.19*(M[1]-.5)+.1*M[11]
        stamp=relief*smooth(.65,.77,grit+.27*b)
        front=2.65*t-1.32-y+.56*(c-.7)*x+.15*M[16]
        paper=.96-.07*no(x,y,79,2)
        f=lerp(.18+.14*relief,paper-.68*stamp,smooth(-.07,.07,front))+.27*_ink(front,.025)
        return sat(f),'35121c 9e140e de4427 f4c79f fff4d5',0,sat(.57-.22*stamp+.22*_ink(front,.04)),0,.77
    if i==81:  # Alternating over-under strips with a new weft entering from the left.
        u=5.5*x+.5
        v=5.5*y+.5
        p=2*abs(fract(u)-.5)
        q=2*abs(fract(v)-.5)
        over=fract((floor(u)+floor(v))*.5)*2
        warp=_disc(p,mini(.97,.81*a),.038)
        entering=smooth(-.055,.055,2.95*t*c-1.18-x-.096*(floor(v)+5))
        weft=_disc(q,mini(.97,.81*a),.038)*entering
        top=warp*(1-weft*over)
        ty=weft*(1-top)
        h=sat(.07+top*(.46+.26*b*(1-over)-.21*p*p)+ty*(.46+.26*b*over-.21*q*q))
        f=h+.13*top*M[13]+.38*(M[10]-.5)+.07*M[15]
        return sat(f),'261512 724025 ac6e33 dfac59 ffedb1',0,h,.05,.58
    if i==82:  # Powdered gold gathers around petal rims, leaving vermilion centers.
        r=hyp(x,y)
        th=atan(y,x)
        d=r-.48-.248*cos(6*th+.94*r)-.045*M[3]
        close=1-smooth(.01,.36*b,abs(d))
        tight=sat(t*c)
        grain=no(x,y,74/(.23+.77*a),1)
        particles=smooth(.56,.7,grain+.2*close+.28*M[12]-.30*tight*(1-close))
        gold=sat(_ink(d,.011+.025*tight)+particles+.3*close*tight)
        red=.13+.15*_disc(d,0)+.09*M[16]+.08*cos(9*r)
        f=lerp(red,.68+.29*grain+.18*M[12],gold)
        return sat(f),'200918 7b1014 be271a e57725 fcd257 fff6bd',.27*gold,sat(.32+.34*gold+.18*close),gold,.28
    if i==83:  # Perforated hide casts a rocking rosette on warm tissue.
        swing=sin(TAU*t)*.3*c
        u=(x-swing)*(.64+.34*b)
        v=(y+.12*cos(TAU*t))*(.64+.34*b)
        r=hyp(u,v)+a*(.053*(M[2]-.5)+.009*(M[11]-.5))
        th=atan(v,u)+.44*swing
        rim=_ink(r-.73,.042)
        lobes=_disc(r,.55+.117*cos(10*th))
        holes=_disc(hyp(r-.36,.26*sin(5*th)),.14)
        shadow=maxi(rim,lobes*(1-holes))*(1-_disc(r,.105))
        f=.98-.2*hyp(x,y)+.22*(M[9]-.5)-.70*shadow
        return sat(f),'260d16 6e1c1c c35120 f8b647 fff4bc',.34*sat(f),sat(.24+.45*shadow),0,.79
    if i==84:  # Folding fan. Angle and paper decoration share the same rest coordinates.
        r=hyp(x,y+.70)
        aperture=.09+1.03*sat(t*1.38)*b
        theta=atan(x,y+.70)/aperture
        folds=floor(8+10*a)
        phase=theta*folds*.5
        pleat=abs(fract(phase)-.5)*2
        leaf=_disc(abs(theta),1)*_disc(r,1.44)
        dust=smooth(.75-.16*c,.83-.16*c,no(theta,r,42,1)+.14*M[12])
        paper=.47+.2*pleat+.07*M[14]+.08*M[13]+.30*dust
        f=lerp(.03+.055*(1-y),lerp(.19+.23*pleat,paper,smooth(.54,.57,r)),leaf)
        return sat(f),'081627 252642 964323 e87532 f1ba58 fff3b1',.15*dust*leaf,sat(leaf*(.34+.41*pleat)),.23*leaf,.37

    # C02 · Drawn animation and comics
    if i==85:  # Radial speed lines accelerating out from a travelling focus.
        u=x-.31*a*sin(TAU*t)
        v=y-.15*cos(TAU*t)
        r=hyp(u,v)
        ray=atan(v,u)*24
        key=_rnd(ray,0)
        length=fract(.92*r-2.75*t+key)
        stem=_ink(fract(ray)-.5,.045+.18*key,.027)
        streak=stem*_disc(length,.49*b,.064)*smooth(.18*c,.38*c+.21*key,r)
        rush=smooth(.24*c,.88*c,r)*sat(.56+.13*M[14]+.41*(M[10]-.5))
        f=.99-rush*.54-.76*streak-.22*M[12]
        return sat(f),'0b1133 182270 237ccd 87e7ff fffff1',.12*sat(f),sat(.35+.28*streak),0,.66
    if i==86:  # Two-frame redraws of a cat head, ears and whiskers.
        frame=floor(30*t/c)
        d=.17*a*(no(x,y,4,3,frame)-.5)+.076*a*(M[2]-.5)
        v=y-.097*sin(frame*.38)
        u=abs(x)
        face=hyp(x,v*1.17)-.64
        ear=maxi(abs(u-.4)-.18+.39*(v-.38),.22-v)
        skull=mini(face,ear)
        eyes=abs(hyp(u-.225,(v-.065)*.72)-.043)-.023
        smile=abs(hyp(u-.089,v+.11)-.088)+maxi(0,v+.11)
        whisker=abs(abs(v+.12)-(.014+.15*(u-.38)))+maxi(0,.36-u)+maxi(0,u-.85)
        lines=mini(abs(skull+d),mini(abs(eyes),mini(smile,whisker))+.26*d)
        stroke=_disc(lines,.015*b+.004)
        f=.81+.15*_disc(skull,0)+.12*(M[7]-.5)+.065*(M[8]-.5)-.89*stroke
        return sat(f),'121425 331d49 d15c65 ffb969 fff0d9',.08*sat(f),sat(.44-.22*stroke),0,.8
    if i==87:  # Four-point flares on a jittered lattice, triggered in sequence.
        u=x*(2.5+2*b)
        v=y*(2.5+2*b)
        key=_rnd(u,v)
        dx=abs(fract(u)-.22-.54*key)
        dy=abs(fract(v)-.22-.54*_rnd(v,u+29))
        pulse=(.5+.5*cos(TAU*(t*2/c-.059*floor(u)+key*.19)))**4
        s=.19+.81*pulse
        star=_disc(dx*dy+.026*(dx+dy/a),.014*s,.003)*_disc(hyp(dx,dy),.48*s,.047)
        glow=sat(1-2*hyp(dx,dy))*s
        f=.17+.21*(1+y)+.1*M[14]+.36*(M[9]-.5)+.34*glow+.55*star+.32*M[12]
        return sat(f),'321459 69368f e263a0 ffa2b9 ffd481 fffff1',sat(star+glow*.54+M[12])*2.45,sat(.12+.59*star),.14,.34
    if i==88:  # Scalloped smoke ring. The inner rim catches up with the outer rim.
        r=hyp(x,y)
        angle=atan(y,x)
        age=sat(t*b)
        count=floor(4+8*a)
        scallop=sqrt(sat(.5+.5*cos(count*angle+.3)))
        outer=.17+.72*age+.14*scallop+.082*(M[8]-.5)
        inner=age*age*(.9+.22*c)+.082*c*M[11]-.09
        edge=maxi(r-outer,inner-r)
        outline=_disc(edge,.028)
        core=_disc(edge,0)
        light=smooth(.42,.57,.54+.32*y+.28*scallop-.33*M[4])
        f=.14+.10*y+.09*(1-r)-.17*outline+core*(.48+.48*light)
        return sat(f),'140f2e 4e407b b6739d f7ba91 fff4dd',.10*core,sat(.15+.51*core+.14*core*light),0,.77
    if i==89:  # Hand-built BOOM! lettering, different impact time per glyph.
        u=x+.98
        cell=floor(u/.4)
        key=fract(u/.4)-.5
        age=t-.14-.054*a*cell
        wave=age*(2.5+c*2.4)*TAU
        landed=sat(age*6)
        fall=(1-smooth(-.2,0,age))*.88
        bounce=maxi(0,sin(wave-1.3))*sat(1-1.22*age)*.42
        squash=.41*b*sat(1-1.3*age)*maxi(0,cos(wave))
        h=.71*(1-squash)+.12*landed
        v=(y+.42-fall-bounce)/h-.5
        p=key/(1+.21*squash)-.09*v
        o=abs(hyp(p*1.33,v)-.38)-.11
        B=mini(abs(p+.19)-.083,abs(hyp((p+.03)*1.03,abs(v)-.24)-.162)-.077)
        md=mini(abs(abs(p)-.27)-.071,abs(v-.06-1.67*abs(p))-.115)
        mark=mini(abs(p)+.066*abs(v-.47)-.118,hyp(p,v+.41)-.083)
        shape=lerp(lerp(B,o,cell>.5),lerp(md,mark+_disc(v,-.2)*_disc(-v,.34),cell>3.5),cell>2.5)
        glyph=maxi(maxi(shape,abs(v)-.49),abs(cell-2)-2.4)
        bg=.25+.09*M[15]+.07*M[16]+.09*M[8]
        body=_disc(glyph,0,.015)
        f=lerp(bg,.03,_disc(glyph,.05,.014))+body*(.78+.28*v)
        return sat(f),'230e2d 8a1644 ef3052 ffa524 fff5af',.13*body,sat(.2+.59*body),0,.66
    if i==90:  # Swept hair clumps with delayed bands of reflected light.
        bend=.31*sin(TAU*t+2*y)*(.59-.38*y)
        u=x+bend+.22*y*y
        strand=u*5.8/(a+.22)+.24*(M[10]-.5)
        tooth=abs(fract(strand)-.5)
        gap=smooth(.41,.5,tooth)
        tilt=.33*cos(TAU*t-.72*c+u*2)+.16*u*u+.14*(M[16]-.5)
        band=_ink(y-tilt+.063*sin(13*u)+.13*(M[5]-.5),b*.115,.036)
        f=.29+.14*cos(4*u)-.22*tooth+.51*band+.18*M[5]+.42*(M[10]-.5)-.25*gap
        return sat(f),'0c0e22 2e1c54 7450a1 d36ac5 ffadb0 ffe6b7',band*.22,sat(.68-.6*gap-.28*tooth),.14,.26
    if i==91:  # Pen hatching advances across a sphere in ordered passes.
        z=sqrt(maxi(0,.74-x*x-y*y))
        spin=TAU*t
        shade=sat(.56-.62*(x*cos(spin)+y*sin(spin))-.24*z+.12*(M[8]-.5)+.059*M[16])
        u=x*cos(a*.8)+y*sin(a*.8)
        v=y*cos(a*.8)-x*sin(a*.8)
        ink=.51+.23*(M[5]-.5)
        stroke=_disc(abs(sin(54*u)),ink,.18)*smooth(.16*b,.16*b+.07,shade)
        cross=_disc(abs(sin(57*v)),ink,.18)*smooth(.48*b,.48*b+.06,shade)*sat(c*2-.53)
        deep=_disc(abs(sin(65*(u+v))),.41,.17)*smooth(.68,.75,shade)*sat(1.4*c-.81)
        shape=_disc(hyp(x,y),.86)
        f=lerp(.18+.23*(1+y),.97-.17*shade-.76*maxi(stroke,maxi(cross,deep)),shape)-.69*_ink(hyp(x,y)-.86,.013)
        return sat(f),'0a152a 263c5e 517990 c39371 ffeac2',0,z,0,.77
    if i==92:  # Soft pudding silhouette compresses against a stationary floor.
        spring=cos(17*t*(.61+.39*a))*sat(1-.94*t*c)**2
        h=1.23-.45*spring
        v=(y+.69)/h
        u=x/(.57+.15*b*spring)
        width=.98-.23*v+.18*sin(v*3.14)
        jitter=.137*(M[1]-.5)+.095*(M[9]-.5)
        dist=maxi(-v,maxi(v-.98,abs(u)-width+.23*smooth(.78,1,v)+jitter))
        body=_disc(dist,0)
        icing=_disc(.77-v+.036*cos(8*u),0)
        shine=_disc(hyp((u+.58)*.61,v-.64),.102)
        f=lerp(.14+.11*M[16],.41+.32*v+.14*icing+.46*shine,body)-.15*_ink(dist,.013)
        return sat(f),'361349 80226e ef3972 ff8a64 ffdb87 fff8e5',.25*shine*body,sat(.07+.54*body+.22*icing*body),0,.2

    # C03 · Drawing and printmaking
    if i==93:  # Palette knife traverses a heavy ridge of oil paint.
        u=x+.16*y
        v=y-.19*sin(3*x)
        lead=u-2.35*t+1.18
        furrow=.5+.5*sin(104*v+5*M[10])
        sweep=_disc(abs(v)+.1*(M[5]-.5),.31*a,.018)
        deposit=_ink(lead,.064,.043)*sweep
        trail=_disc(lead,0)*sweep
        paint=.53+.81*(M[10]-.5)+.32*(M[5]-.5)+.11*cos(11*v)+.08*M[16]
        h=sat(.15+b*(paint*.6-.24*trail)+c*deposit*.49)
        f=lerp(paint,.12+.13*furrow,trail)+c*.56*deposit
        return sat(f),'0a1a33 0e5d76 73ad96 ffe49b e07a32 fff3ce',0,h,.07,.32
    if i==94:  # Dusty eraser crosses chalked waves and coordinate axes.
        grit=smooth(.53-.23*a,.71-.23*a,no(x,y,88,2)+.15*M[11])
        axes=_ink(mini(abs(x+.72),abs(y)),.015)
        waves=_ink(y-.48*sin(6*x+.3),.033)+_ink(y-.58*cos(5*x),.018)
        chalk=sat(waves+axes)*(.28+.72*grit)
        path=x-2.64*t+1.32
        track=_disc(abs(y+.14*sin(5*x)),.59)
        erased=_disc(path,0)*track
        dust=no(x*29,(y+t*c)*17,2,2)
        powder=smooth(.56,.74,dust+.14*M[12])*_ink(path+.12,.21,.13)*_disc(y,.49)
        f=.08+.29*(M[1]-.32)+.78*chalk*(1-sat(.86*b)*erased)+.68*powder+.42*_ink(path,.035)*track
        return sat(f),'081d21 164342 498477 9ec6a3 fcf5cb',0,sat(.29+.34*chalk*(1-erased)+.23*powder),0,.89
    if i==95:  # Pencil hatch follows a progressive zigzag across an illustrated sun.
        d=hyp(x+.18,y-.12)
        rays=_ink(fract(atan(y-.12,x+.18)*2.548)-.5,.088,.037)*_ink(d-.64,.13)
        sun=maxi(_disc(d,.47),rays)
        stroke=(x+.59*y)*37/(a+.2)
        grain=no(x,y,104,2)
        pigment=smooth(.56-.18*b,.67-.18*b,.48+.23*cos(stroke)+.36*(M[5]-.5)+c*(grain-.5)+.07*M[16])
        paint=smooth(-.08,.09,2.55*t-1.31-x-.19*sin(22*y))
        mark=sun*paint*(.39+.57*pigment)
        f=.95+.24*(M[1]-.5)+.09*(grain-.5)-mark*(.56+.21*cos(6*d))
        return sat(f),'572543 dd4830 f88920 f6bf50 ffe9ae fff9e7',0,sat(.39+.24*mark+.14*grain),0,.87
    if i==96:  # Separate ink plates settle onto their printed registration targets.
        u=x+.055*(M[2]-.5)
        wobble=.009*(M[15]-.5)
        def plate(dx,dy,j):
            lag=1-smooth(.02+.14*c*j,.35+.14*c*j,t)
            px=u-dx*b*lag
            py=y-dy*b*lag
            ring=_ink(hyp(abs(px)-.80,abs(py)-.80)-.076,.012)
            return maxi(ring,_disc(hyp(px-dx*.41,py-dy*.41),.525+wobble))
        cyan=plate(-.61,.06,0)
        red=plate(.54,-.33,1)*sat(3*a-.78)
        gold=plate(.13,.56,2)*sat(3*a-1.92)
        f=.984-.66*cyan-.43*red-.205*gold-.022*M[16]
        return sat(f),'231b42 33427a 15949e de4461 feb33d fff2d6',0,sat(.34+.15*(cyan+red+gold)),0,.69
    if i==97:  # Airbrush deposition uses a persistent random threshold per paint droplet.
        r=hyp(x+.095,y-.073)
        u=x*43/(.26+.74*b)
        v=y*43/(.26+.74*b)
        key=_rnd(u,v)
        pin=hyp(fract(u)-.24-.51*key,fract(v)-.25-.48*_rnd(u+27,v))
        dose=1.68*t*c/(.36+2.6*r*r/(a*a))
        speck=_disc(pin,.33*sat(2*dose-key),.089)
        ink=sat(dose-.40+.48*speck+.18*M[12]+.09*M[14]+.05*M[16])
        return sat(1-ink),'21214e 393597 406acd 78cbc8 ffeccc',0,sat(.22+.45*ink+.17*speck),0,.64
    if i==98:  # Torn newsprint; a curling strip reveals a fixed halftone image.
        u=x+.48*(a-1)*y
        edge=1.08-2.26*t+.12*sin(y*6)+.47*(M[2]-.5)+b*(.16*(M[10]-.5)+.027*M[11])
        d=u-edge
        columns=_disc(abs(fract(x*2.3)-.5),.423,.022)
        letters=_disc(abs(fract(y*13)-.5),.24,.052)*smooth(.33,.46,no(x*4,y,9,1))*columns
        printpage=.92-.76*letters-.13*columns
        screen=smooth(-.07,.07,cos(x*76)+cos(y*76)+1.8*hyp(x+.15,y-.16)-1.3)
        revealed=.13+.39*screen+.13*M[11]
        strip=_ink(d,.081*c,.016)
        f=lerp(printpage,revealed,smooth(-.02,.02,d))-.26*_ink(d-.082*c,.045)+.43*strip
        return sat(f),'17122d 623453 cb5348 f2a050 f9dca9 fffce4',0,sat(.31+.37*strip-.13*smooth(-.01,.01,d)),0,.77
    if i==99:  # Scratched wax reveals a colorful spiral, with loose wax on both sides.
        r=hyp(x,y)
        turn=fract(atan(y,x)/TAU-r*3.9+.075*(M[5]-.5))
        d=abs(turn-.5)
        reach=smooth(-.015,.055,.08+.98*t-r)
        wax=no(x,y,49,2)
        groove=_disc(d,.127*a+.04*(M[1]-.5),.045)*reach
        crumb=_ink(d-.21*a,.065,.04)*smooth(.58,.74,wax+.18*M[11])*c*reach
        pigment=.69+.259*sin(4*x-6*y+r*9)
        f=lerp(.086+.13*(wax-.5)+.06*(M[1]-.5),pigment,groove)+.33*crumb
        return sat(f),'091126 242248 106ab2 20dec1 fcdc41 ff5933 fffff1',.14*groove,sat(.24+b*.29*(1-groove)+.3*crumb),0,.62
    if i==100:  # Pointillist landscape. Each dab approaches its own fixed canvas sample.
        u=x*16
        v=y*16
        key=_rnd(u,v)
        cx=(floor(u)+.5)/16
        cy=(floor(v)+.5)/16
        delay=c*.17*key
        move=(1-smooth(delay,.63+delay,t))*b
        dx=fract(u)-.5-.36*move*cos(key*TAU)
        dy=fract(v)-.5-.36*move*sin(key*TAU)
        dab=_disc(hyp(dx,dy*1.21),.46*a,.093)
        hills=cy+.09+.12*sin(6*cx)+.16*cos(2*cx+2)
        sun=_disc(hyp(cx-.32,cy-.37),.316)
        scene=.24+.36*smooth(-.025,.025,hills)+.34*sun+.16*key+.05*M[16]
        f=lerp(.09+.13*M[15],scene,dab*sat(1.3-move*key*1.35))+.12*M[12]
        return sat(f),'0f1a38 18435e 389890 86b6ca fcb36e fff2a6',0,sat(.14+.47*dab+.2*key),0,.66

    # C04 · Fabrics and fibers
    if i==101:  # Knitted stitches with a ladder dropping down one wale.
        u=x*6/(.35+.65*a)+.5
        v=y*6/(.32+.68*b)
        drop=_disc(abs(u-.5),.475,.023)*smooth(-.075,.075,2.29*t*c-1.14+y)
        arch=abs(fract(u)-.5)
        cord=abs(fract(v+.95*arch+.035*M[13])-.5)
        stitch=smooth(.01,.35,.412-cord)*smooth(0,.11,.48-arch)
        loose=_ink(fract(v+.18*cos(5*x))-.5,.075,.043)
        fiber=lerp(stitch,loose,drop)
        f=.078+.69*fiber+.08*M[15]+.38*(M[10]-.5)+.061*cos(56*u+24*v)
        return sat(f),'1e1323 662344 bf3454 ef7d64 f5c993',0,sat(.17+.65*fiber+.24*(M[10]-.5)),0,.8
    if i==102:  # Brushed velvet with a fading directional palm trail.
        dt=2.9*t-1.16-x
        lane=y-.19*sin(3*x)
        pile=.21*(M[5]-.5)+.10*(M[7]-.5)
        palm=_disc(abs(lane)+pile,.38,.054)
        hand=smooth(-.08,.04,dt)*(1-smooth(.07,.91*c+.1,dt))*palm
        fibers=no(x*1.8,y/(.21+.79*a),49,2)
        glint=.5+.5*cos(2.23+b*hand*3.27+.44*y+pile)
        f=.045+.58*glint+.18*M[16]+.33*(fibers-.5)+.27*(M[5]-.5)
        return sat(f),'0d0924 34103d 891451 d74372 ffbbab',0,sat(.54+.32*pile+.23*(fibers-.5)-.38*hand),.09,sat(.61-.34*glint)
    if i==103:  # Indigo diagonal twill wears through to suspended white weft ends.
        twill=.5+.5*sin(97*(x*cos(.69*a)+y*sin(.69*a))+1.5*M[5])
        r=hyp(x*.79,y*1.25)+.089*M[11]+.152*(M[10]-.5)
        wear=1.12*t*b-r
        pale=smooth(.04,.26,wear)
        gap=smooth(.32,.49,wear)
        slack=sat(wear-.12)*.16*c
        weft=_ink(fract((y+slack)*21)-.5,.123,.066)
        ends=1-smooth(.37+.1*c,.5+.13*c,wear+.19*_rnd(0,y*21))
        blue=.22+.16*twill+.29*(M[5]-.5)
        f=lerp(blue,.12*(1-gap)+.04+.82*weft*ends,pale)
        return sat(f),'0d1226 153968 4376a6 87b0c1 c2d6cc fff5d6',0,sat(.13+.38*(1-gap)+.18*twill*(1-pale)+.31*weft*pale*ends),0,.78
    if i==104:  # Radial satin stitches are laid down one petal at a time.
        r=hyp(x,y)
        theta=atan(y,x)/TAU+.5
        leaf=.6+.215*cos(7*TAU*theta)
        region=_disc(r,leaf)*smooth(.079,.16,r)
        index=theta*floor(78*a+21)
        stitch=abs(fract(index)-.5)
        thread=_disc(stitch,mini(.49,b*.39),.047)
        advance=t*(1.06/c)-theta
        sewn=smooth(-.015,.013,advance)*region
        hook=_ink(advance,.007,.006)*region
        silk=.72+.17*cos(12*r)+.14*M[13]+.17*(M[5]-.5)-.26*stitch
        f=lerp(.09+.11*M[15],silk,sewn*thread)+.39*hook+.67*_disc(r,.136)
        return sat(f),'0c1825 174551 696094 b53360 f57667 ffe7ac',.13*hook,sat(.16+.63*sewn*thread+.19*hook),.21,.38
    if i==105:  # Lace rosettes flex while the repeating cell lattice remains joined.
        pull=.22*c*sin(TAU*t)
        u=x/(1+pull)
        v=y*(1+.53*pull)+.06*(M[9]-.5)
        gap,key=_cells(u,v,3.6/(a+.29))
        net=_disc(gap,.043*b,.018)
        scallop=_ink(gap-.113,.014*b,.009)
        jewel=smooth(.75,.99,M[4])*M[13]
        lace=sat(net+.68*scallop+.23*jewel)
        braid=.71+.15*M[13]+.11*key
        f=lerp(.055+.18*M[9],braid,lace)
        return sat(f),'160e2e 2a2855 726581 b99e9d e7d8cc fffaea',0,sat(.08+.66*lace+.21*jewel),0,.67
    if i==106:  # Needle-felted dimples accumulate at fixed punching sites.
        u=x*6.6
        v=y*6.6
        key=_rnd(u,v)
        d=hyp(fract(u)-.25-.48*key,fract(v)-.24-.5*_rnd(u+4,v))
        age=1.56*t*a-key-.25*M[16]
        pressed=smooth(-.05,.14,age)*_disc(d,.42*b,.17)
        hole=_disc(d,.103*b,.048)*pressed
        fibers=no(x,y,83,3)-.5
        fluff=c*(.31*fibers+.77*(M[1]-.5))
        density=.67+fluff-pressed*(.30+.51*fluff)-.25*hole
        f=density+.18*M[12]+.092*_ink(d-.34*b,.06)*pressed
        return sat(f),'290e1c 893533 c96239 edac63 ffe0ac',0,sat(density),0,.86
    if i==107:  # Tied tassel. Wave travel is delayed toward the free end.
        q=sat(.87-y)
        length=sat((.79-y)/1.54)
        swing=.29*c*length*sin(TAU*(t-.38*b*length))
        u=(x-swing)/(.093+.39*length)
        strand=u*floor(8*a+5)
        tuft=_rnd(strand,0)
        ends=.67+.22*tuft+.20*(M[10]-.5)
        shape=_disc(abs(u),1,.028)*_disc(-y,ends)*_disc(y,.77)
        thread=.32+.32*tuft+.19*sin(TAU*strand)+.083*M[13]+.15*M[9]
        tie=_disc(hyp(x,(y-.76)*1.54),.159)
        f=lerp(.027+.084*q,thread,shape)+tie*(.71+.13*cos(145*y))
        return sat(f),'130b23 39204e ad294b ee613d ffbc45 fff1b5',.12*tie,sat(.11+.55*shape+.33*tie+.083*M[13]),.16,.48
    if i==108:  # Unwind a braided cable. The lower ends fan apart as twist releases.
        n=floor(2+2*a)
        q=(1-y)*.5
        loose=smooth(0,.57,q-1.05+.88*t*c)
        twist=q*4/(.36+.64*b)
        rad=.22+.58*loose
        u=x/rad
        phase=twist*(1-.8*loose)+.41*u*n
        split=fract((u*.49+.5)*n)-.5
        d=lerp(abs(fract(phase)-.5),abs(split),loose)
        bound=_disc(abs(u),1,.035)
        strand=_disc(d,.493-.17*loose,.039)*bound
        fiber=.16*(M[5]-.5)+.46*(M[10]-.5)+.075*M[13]
        h=strand*sqrt(maxi(.01,1-3.9*d*d))
        f=.048+.62*h+strand*(fiber+.19*cos(3*u))
        return sat(f),'100f19 48302d 94613d d69258 f3cc90 ffe9bd',0,sat(h+.14*fiber),0,.61
    raise ValueError(f'No art recipe for {i}')
