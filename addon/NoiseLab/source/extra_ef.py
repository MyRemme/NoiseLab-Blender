"""NoiseLab 4 · Surface manufacture and dynamic fields, 141–204.
All scalar expressions compile to both Geometry Nodes and Shader Nodes.
Metadata is independent of bpy, so the package index can be rebuilt offline.
"""
MODULES=('','分形叠加','域扭曲','脊线提取','胞元边界','定向纹理','平面旋流','四维演化','分段与量化','周期采样','各向异性拉伸','多尺度侵蚀','稀疏脉冲与散点','带状波纹','径向与极坐标','坐标分块','梯度与坡度遮罩')
FAMILIES=('E 地表与造物','F 能量与流体')
CATEGORIES=('E01 建筑饰面','E02 精工部件','E03 木作与农田','E04 食材切面',
            'F01 海岸水动力','F02 透镜与光路','F03 实验流体','F04 波场与声学')
# surface | action | modules | dedicated multiplier controls | mechanism | visual test
STUDIES="""清水砖墙|返碱爬升|01+11|砖长、灰缝、盐量|错开半砖搭接，沿低处灰缝析出盐花。|灰缝连贯，盐斑从下往上爬。
鱼鳞瓦|雨线滑落|02+10|瓦宽、弧深、雨速|相邻瓦列交错叠压，水线顺弧缘流过。|瓦尖有弧，水光沿瓦沟下移。
八角地砖|铜角补釉|03+15|切角、镶条宽、釉速|切去四角嵌入铜片，斜向扫过的釉层填满拼缝。|大八角之间出现小菱形。
扇铺石路|缝隙渗水|01+04|弧距、块宽、渗速|按扇形弧长分块，潮气由圆心向路肩扩散。|外圈石块比内圈多，湿痕越过石缝。
模板混凝土|拆模显孔|01+05|孔径、木纹、脱模速|板纹沿纵向压入，成排行列的对拉孔从遮挡中露出。|孔壁内外深浅分明。
水磨石|逐片抛亮|02+04|骨料大小、嵌深、磨盘速|晶粒按最近点分色，沿回旋磨盘留下亮带。|碎石边缘清楚，扫过后反光变锐。
空心玻璃砖|折光漂移|07+15|砖宽、内凹、光移|圆角方格中模拟内凹面和边框的逆向折光。|框内光带与外层亮边错开。
百叶幕墙|排片翻转|10+13|叶距、转角、接力速|金属叶片沿分栏错时翻转，窄缝透出背光。|同一栏逐排转动，缝宽随角度改变。
齿形同步带|齿槽行进|05+10|齿距、齿宽、带速|梯形齿随皮带移动，侧缘保留纵向加强筋。|两侧筋条不随齿槽滑动。
研磨滚珠轴承|保持架公转|03+14|珠径、滚道宽、转速|在双层滚道间排布钢珠，使高光随公转偏移。|钢珠沿圆环同步转动，内圈保留中孔。
电子连接器|触点依次闭合|08+15|针宽、压程、触发速|成排镀金针脚朝中央接缝往返压合。|上下触点在接缝附近接近后分开。
涡轮导叶|燃气吹扫|06+10|叶弯、轮毂、导流速|弯掠叶片绕轮毂展开，热气沿叶间掠过。|中心轮毂与叶槽清楚，亮带沿槽走。
防滑花纹钢板|压花接力|01+05|梭长、脊宽、压速|相邻压模交替旋转直角，滑过的压辊挤出梭形凸棱。|梭形纹交叉排列，未压区较平。
冲压散热鳍片|热端传导|03+10|片距、片厚、热速|薄片与横向基座相连，热端沿鳍片向上散开。|下部先升温，片间保留暗槽。
工业拉链|链牙咬合|01+13|齿长、开口角、拉速|两列偏半节距的金属链牙随滑块闭合。|滑块下方链牙相互交错。
滚花旋钮|握纹光移|05+13|网目、倒角、转速|交切的左右旋槽形成菱锥凸粒，旋转时高光越过倒角。|每枚菱粒有两片明暗面。
橡木端面|干缩开裂|02+05|年轮、裂宽、干缩速|偏心年轮绕髓心弯曲，干裂从外缘向内延伸。|裂纹横切多道年轮。
拼花木地板|上蜡扫过|01+10|板宽、接缝、蜡速|棋盘式短木条逐格换向，蜡层沿对角逐步变亮。|相邻木块纹理垂直。
竹管截面|管腔注液|01+04|管径、壁厚、注速|密排纤维管围绕中空管腔，液面一排排升高。|管腔内的液面近似水平。
木工燕尾榫|榫头入槽|05+10|榫距、斜度、合拢速|梯形榫头与反向木纹的榫眼沿装配轴贴合。|缝隙收窄后仍可辨认两种木纹。
山坡梯田|逐级蓄水|02+16|田埂密度、埂宽、灌速|弯曲高程面分出台阶，蓄水从低田逐级填高。|灌水分层进行，田埂保持干燥。
茶园垄行|修剪推进|01+10|垄距、冠幅、剪速|沿山势盘曲的茶垄被修剪带逐行压低。|处理前冠层起伏强，处理后平整。
向日葵花盘|螺列成熟|03+14|籽距、籽宽、成熟速|两组不同旋向的籽列咬合，深色成熟带由外圈向中心推进。|花盘中心及交叉螺列可辨。
麦田轮迹|双轮压痕|05+10|轮距、胎宽、车速|弯曲的双条车辙按行进方向压弯麦秆。|两条轨迹相互平行，前方尚未碾压。
猕猴桃切片|果心透亮|01+14|芯径、籽长、透光速|椭圆果心向外伸出放射纤维，一圈黑籽在纤维间透出。|黑籽分布于果心与外皮之间。
莲藕切片|孔壁挂汁|02+03|孔径、外皮厚、挂汁速|环列的卵形孔贯穿藕肉，汁液贴着孔壁下滑。|藕孔保持空心，孔缘高光下移。
蜂巢蜜脾|蜜面回填|01+15|巢格大小、蜡壁、蜜速|六角蜡室中不同高度的蜜面缓慢回填。|相邻六角格共享蜡边。
吐司切面|烘烤焦化|04+11|气孔大小、皮厚、火候|多孔面包芯外包圆角面包皮，焦斑由外围向中心扩展。|外皮先焦，孔洞仍清晰。
咖啡拉花|叶羽收尖|02+10|叶数、羽宽、拉速|牛奶交替摆动，沿咖啡中央依次展开一列拉花叶片。|羽叶围绕中轴成对排列。
巧克力排块|融角流挂|01+15|方块宽、倒角、融速|模压方块在热前沿逐渐失去倒角并朝下滴落。|上方先融，沟槽仍能分辨。
焦糖布丁|糖壳焦斑|03+07|斑径、烤圈、火枪速|火枪绕圆盘掠过，细碎气泡边缘转成深色焦糖。|焦化热点沿环形移动。
糖霜曲奇|糖粉落覆|01+12|花瓣深、颗粒、覆粉速|波浪花边的饼干上糖粉分批沉降，局部闪出晶粒反光。|波形外轮廓和覆盖线均清楚。
双体船迹|尾流张开|06+13|船距、浪角、航速|两条并排行进的船体在后方拉出重叠的斜向尾迹。|船首前方保持平静，船尾有成对斜纹。
潮池岩岸|潮线退落|02+11|岸曲、白沫宽、退潮速|曲折海岸随退潮露出岩面，低洼处留下浅水。|干湿分界随波动向外退。
水下砂脊|回流改脊|05+13|脊距、弯曲、换向速|往复底流推动细沙，脊线方向随底流反转。|两次转流之间脊线逐步弯折。
浅滩沙洲|分汊绕流|01+06|洲长、分流距、流速|主水道被梭形沙洲分成两股，水线在下游收拢。|沙洲两侧均有流线。
岸壁反射波|波峰碰壁|07+13|波距、斜角、入射速|入射平面波在直岸折返，形成局部固定波腹。|壁面与反射区有明确交界。
水底排气孔|翻砂涌泉|04+07|泉眼、砂环、喷涌速|由泉眼向外抛散的砂粒沿环形坡面回落。|泉眼中心下凹，外圈有明暗震荡。
冰下盐水|卤柱下沉|02+10|柱粗、偏折、下沉速|高盐卤水由冰盖垂落，柱端生出外扩结晶圈。|柱头连续向下推进。
海面碎金|日光闪径|07+10|光路宽、碎片长、浪速|掠射阳光在斜向水面波纹上形成由窄到宽的闪光径。|水面近处亮部比远处宽。
菲涅耳镜|环带聚焦|01+03|槽距、焦径、变焦速|同心斜面将亮点收向光轴，再逐层向外散开。|槽纹保留而焦斑收放。
三棱镜|光束色散|02+05|棱角、色散角、偏转速|窄入射束进入三角截面，折出亮度分级的扇面。|入射束窄，出射扇面宽。
牛顿环|接触点迁移|01+13|曲率、膜厚、移速|球面与平板的厚差形成向外逐渐加密的干涉环。|接触点横移，外圈纹距更小。
柱面透镜阵列|线焦扫过|03+10|柱距、焦线宽、扫描速|平行柱镜将入射光压成多条同步移动的窄焦线。|焦点沿每根柱镜平行扫过。
衍射星芒|光阑旋转|09+12|光芒长、光核、旋速|交叉衍射线随光阑旋转，暗部散落次级光点。|光核保持中心，星芒随角度转动。
偏振应力片|等色线漂移|02+04|应力距、阶数、偏振速|两处夹紧点产生蝶形等色线，转动偏振片使暗带游移。|两处应力中心位置稳定。
针孔成像板|投影倒转|01+08|孔径、像距、物速|光线在遮光板中央交叉，投影端与物侧反向移动。|物点上移时像点下移。
焦外光圈|景深拉移|07+15|光点半径、焦面厚、拉焦速|多层发光点依次通过焦平面，从柔环缩为针点。|不同层的光斑先后变清楚。
双板液桥|颈缩断开|02+07|板距、颈粗、拉伸速|液体悬在两块平板之间，板距增大后腰部收细并断开。|断开后保留上下两端液冠。
毛细管束|液柱爬升|01+10|管宽、弯月面、爬升速|不同孔径的竖管中液柱上升，管壁弯月面向上翘起。|细管最终液位高于粗管。
凝胶色斑|染料扩散|04+11|染点密度、环带宽、扩散速|离散染点向外推移，多个斑块相遇时止于分界。|色斑大小不一且边缘相接。
染料锋面|指状渗入|02+06|指距、指长、渗入速|窄指状染液沿压差方向穿入浅色介质，尖端先行分叉。|前沿呈多指而非水平直线。
离心分离管|沉淀分层|07+10|管斜度、沉降量、离心速|斜置透明管内的细粒聚到管底，形成清液和沉积层。|底部沉积逐渐变厚。
液滴撞池|冠缘拔高|03+14|冠径、齿高、回落速|液滴冲击后，碗状凹坑外缘扬起齿状液冠再回落。|外缘展开，中心凹面恢复。
盐晶方阵|枝状析出|01+08|晶粒尺度、棱宽、析出速|沿方形晶面长出十字形枝梢，透明盐片逐格并合。|棱角与枝梢在同一网格生长。
层流槽|剪切错层|05+09|层数、剪切量、流动速|两壁速度不同，带色液层在槽中错位拉伸。|中间条带位移大于壁面。
双缝波槽|干涉展宽|01+13|缝距、波长、振频|两个狭缝向右发出圆波，明暗条纹随波头推进。|两缝后出现向外分展的静止干涉纹。
方板驻波|节线聚砂|01+05|纵模态、横模态、激振速|两组交叉振型叠加，砂粒从波腹向节点线汇聚。|纹路围绕中心保持对称。
鼓膜共振|节径翻转|03+14|节径数、径向阶、共振速|圆形鼓膜按扇区振动，相邻波腹反相起伏。|节径与同心节环交叉。
弦上波包|反射返程|09+10|包宽、弦幅、波速|局部谐波沿拉紧的弦向右传播，碰到端点后反相返回。|包络峰移动，端点固定。
多普勒波前|波纹压缩|02+13|源速、波距、声强|运动声源发出的波前沿行进方向压紧，在后方展开。|前方波距小于后方。
抛物反射器|回声聚点|01+09|开口、波束宽、回声速|横向波列在弧面处反射，向焦点聚集后再发散。|焦点附近出现短促亮斑。
扭摆阵列|相位追赶|05+15|摆长差、摆幅、摆速|一排悬线因周期不同由齐摆逐渐散成波列。|摆锤高度错落，沿阵列形成蛇形波。
音叉谐振|拍频明灭|07+13|叉距、失谐量、基频|两支叉臂发出接近的频率，波形叠合成缓慢起落的包络。|快速振动上能辨认慢速拍频。"""
def rows():
    out=[]
    for n,record in enumerate(STUDIES.splitlines()):
        name,action,mods,knobs,desc,test=record.split('|')
        out.append([f'{n+141:03}',FAMILIES[n//32],CATEGORIES[n//8],name,action,mods,
                    '、'.join(MODULES[int(k)] for k in mods.split('+')),desc,knobs,test,24+n//8,'新增'])
    assert len(out)==64
    return out

_LINKS=tuple(tuple(int(v) for v in r[5].split('+')) for r in rows())
# Tiny shape library. All dimensions in object space unless normalized per cell.
def _cell(q): return fract(q)-.5
def _wave(q): return .5+.5*cos(TAU*q)
def _band(q,w): return 1-smooth(.48*w,w,abs(q))
def _fill(q,w): return 1-smooth(-w,w,q)
def _phase(x,y,a):
    sn,cs=sin(a),cos(a)
    return x*cs+y*sn,y*cs-x*sn
def _vor(x,y,k):
    p=vec(x*k,y*k)
    def vor(feature):
        return node('ShaderNodeTexVoronoi',{'Vector':p,'Scale':1},feature=feature,voronoi_dimensions='2D')
    n=vor('F1')
    u,v,_=sep(n.outputs['Position'])
    return F(n.outputs[0]),F(vor('DISTANCE_TO_EDGE').outputs[0]),hashv(n.outputs['Position']),u/k,v/k
def _rand(q,r=0): return hashv(vec(floor(q),floor(r)))
def _rib(q,w):return _band(_cell(q),w)
def _box(x,y,r):return _fill(maxi(abs(x),abs(y))-r,.014)
def _disk(x,y,r):return _fill(hyp(x,y)-r,.012)
def _shader(f,pal,h=None,metal=.0,rough=.47,glow=0):
    return sat(f),pal,glow,sat(f if h is None else h),metal,rough
def _load():
    if 'TAU' not in globals():
        import core
        for k in 'TAU node sep vec F hashv smooth atan sat sin cos hyp fract floor maxi mini lerp no sqrt'.split():globals()[k]=getattr(core,k)
def wax_site(x,y,a):
    # Nearest site of an exact triangular lattice. Return both a local
    # coordinate and the unambiguous centre used for the 15 module.
    _load()
    root3=1.7320508075688772
    u=x*3.5/a
    v=y*3.5/a
    ax=floor(u)+.5
    ay=(floor(v/root3)+.5)*root3
    bx=floor(u+.5)
    by=floor(v/root3+.5)*root3
    da=(u-ax)*(u-ax)+(v-ay)*(v-ay)
    db=(u-bx)*(u-bx)+(v-by)*(v-by)
    choose=da>db
    cx=lerp(ax,bx,choose)
    cy=lerp(ay,by,choose)
    return u-cx,v-cy,cx,cy
def recipe(i,x,y,t,a,b,c,mods):
    _load()
    if not 141<=i<=204:raise ValueError(i)
    k1,k2=_LINKS[i-141]
    A,B=mods[k1],mods[k2]
    # Most fronts are allowed to pass the frame edge. A small base speed
    # keeps the parameter responsive even at minimum strength.
    z=t*(.26+.74*c)
    sea='03192c 064254 008288 28bfbc 89ead2 eaffef'
    steel='09121b 213545 496175 8fa8bb d6e1e8 fffff6'
    amber='160b12 532527 a35431 d89436 fde37b fffbda'
    if i==141:
        v=5*y;u=x*2.05/a+.5*floor(v)
        mortar=mini(abs(_cell(v+.5)),2.4*abs(_cell(u+.5)))
        body=smooth(.03*b,.06*b,mortar)
        stain=.19+A*.47+.17*B+.25*(1-body)-.14*y+.50*z-.49
        salt=smooth(.33,.51,stain)
        tile=.18+.28*_rand(u,v)+.28*A+.19*(abs(_cell(v))-.31)
        return _shader(lerp(lerp(.125,tile,body),.84+.15*A,salt),'381d19 803324 b75335 d89261 eac7a1 fff7e6',.63*body+.14*A+.12*salt,0,.81)
    if i==142:
        v=y*3.75;u=2.35*x/a+.5*floor(v)
        dx=_cell(u)
        depth=fract(v)-.26*b*(dx*2)**2
        e=_band(depth,.052);high=_band(depth-.084,.04)
        u2=u+.5*(depth<0)
        s=.5+.5*cos(6.28*_cell(u2))
        wet=_rib(u2+.5+.09*(A-.5),.064)*_wave(1.6*y+2*z+.46*B)**2
        return _shader(.1+.34*s+.15*A+.19*B+.17*high-.24*e+.53*wet,'051526 0c3046 206261 4b8971 9bb5a6 e3fff3',.44*s+.23*fract(depth)-.1*e+.12*A,.19,.42-.28*wet)
    if i==143:
        u=x*2.65;v=y*2.65
        dx=abs(_cell(u));dy=abs(_cell(v))
        diamond=dx+dy-(1-.25*a)
        join=mini(_band(maxi(dx,dy)-.5,.024*b),smooth(-.025,.0,-diamond))
        outline=_band(diamond,.025*b)
        # Keep the octagon ID away from the diamond, the grout, and their bevels.
        inset=smooth(.0,.037*b,.5-maxi(dx,dy))*smooth(.0,.042*b,-diamond)
        bias=(B-.5)*inset
        glaze=smooth(-.17,.17,2.38*z-1.18-x*.57-y*.53+.15*bias)
        copper=smooth(-.014,.014,diamond)
        h=.54+.13*glaze+.1*copper-.25*join-.17*outline+.069*bias
        return _shader(.17+.17*A+.10*bias+.15*glaze+.39*copper+.12*outline-.24*join,'09192d 19445a 358385 94552a e6a851 f4e6a1',h,.74*copper,.64-.49*glaze)
    if i==144:
        u=x+.024*(A-.5);v=y+1.23
        r=hyp(u,v);th=atan(u,v)
        ring=r*4.7/a
        angle=th*(floor(ring)+.5)*.57*a/b+.5*floor(ring)
        er=_rib(ring+.5,.062)
        joint=maxi(er,_rib(angle+.5,.034))
        wet=smooth(-.1,.13,.2+2.42*z-r+.13*A)
        br=.21+.41*_rand(angle,ring)+.18*A-.08*B
        return _shader((br-.19*wet)*(1-.85*joint)+.13*B*wet,'0b1322 334047 777060 ba916b e1c99c ffe7d2',.64-.3*joint+.14*A,0,.78-.59*wet)
    if i==145:
        u=x*1.8;v=y*1.2
        d=hyp(_cell(2*u),_cell(2*v)*1.5)
        front=smooth(-.1,.1,x-.12*y+.16*(A-.5)+2.44*z-1.23)
        p=_fill(d-.108*a,.012)
        frame=1-.67*(_rib(u+.5,.015)+_rib(v+.5,.011))
        timber=.36+.25*B+.088*cos(155*x+11*A)
        concrete=.33+.43*A+.075*B*b-.46*p+.31*_band(d-.135*a,.024)
        return _shader(frame*lerp(timber,concrete,front),'10151d 454846 777b76 aeb1a9 cccebd eff4e7',.65+.17*A-.38*p*front-.14*timber*b*(1-front),0,.84)
    if i==146:
        d,e,key,u,v=_vor(x+.06*A,y+.055*A,6.1/a)
        piece=smooth(.077,.115,e)
        head=hyp(x-.68*cos(TAU*z),y-.58*sin(TAU*z))
        pad=_fill(head-.53,.12)
        chip=.12+.78*key
        grit=.10*(A-.5)+.045*B+.09*(b-1)*piece
        return _shader(lerp(.31+grit,chip+grit,piece)+pad*(.15+.16*B),'162735 496772 95aa9e c77e70 dfd490 f4f6e6',.41+.22*b*piece-.13*pad+.18*grit,.09,.68-.55*pad)
    if i==147:
        u=_cell(2.25*x/a);v=_cell(2.25*y/a)
        r=(abs(u)**4+abs(v)**4)**.25
        bevel=_band(r-.415,.071)
        centre=_fill(r-.405,.02)
        # One refractive bias per brick, tapered to zero at its border.
        lens=.5+.5*sin(9*(u+.6*v)*(1-b*r*r*3)+z*TAU+5*A+.74*(B-.5))
        glint=_band(r-.449,.022)*_wave((u-v)*1.4-z)
        return _shader(.08+.42*bevel+centre*(.17+.36*lens+.19*B)+.51*glint,'061a2a 0b354c 1c677f 3db5b9 a2e6dd f4fffc',.13+.34*bevel+centre*(.46*r+.12*B),.35,.16,.32*glint)
    if i==148:
        lane=x*1.42;p=y*6.1/a;v=_cell(p)
        bend=sin(5.2*z+.28*floor(p)+1.36*floor(lane))
        width=.44-.28*sat((bend+.92)*.52)*b*.74
        plate=_fill(abs(v)-width,.02)
        metal=.25+.23*A+.09*B+v*(.54+.28*b)+.19*bend
        frame=_rib(lane+.5,.026)
        gap=(1-plate)*(1-frame)
        return _shader(lerp(.93,metal,plate)*(1-.81*frame),'0b1922 274052 627989 b7c7d1 ffa565 fffbb7',.13+.54*plate+.17*bend*v+.63*frame,.78*plate,.31,.63*gap)
    if i==149:
        h=abs(y);u=_cell(5.4*(x-1.43*z)/a)
        rail=_band(h-.79,.067)
        tooth=smooth(.04,.18,.36*b-abs(u))*_fill(h-.665,.10)
        cord=_band(h-.70,.02)
        return _shader(.07+.39*tooth+.23*rail+.42*cord+.19*B+.11*A+.14*tooth*u,'080b13 121f29 304258 647989 a48f68 f7be63',.17+.64*tooth+.48*rail,.26,.58)
    if i==150:
        r=hyp(x,y);th=atan(y,x)
        track=_band(abs(r-.63)-.214,.096*b)
        spin=th/TAU-z*.69
        dx=_cell(spin*11)*.357;dy=r-.63
        ball=_disk(dx,dy,.143*a)
        spec=_band(hyp(dx+.053,dy-.054),.047)
        base=.07+.13*A+.08*B+.51*track+.27*_band(abs(dy)-.225,.021)
        return _shader(lerp(base,.52+.24*A+1.92*dy+.61*spec,ball),steel,.13+.35*track+.69*ball,.90,.225)
    if i==151:
        q=x*5.75
        pin=_rib(q,.242*a)
        close=.49+.42*sin(TAU*z+.93*floor(q)+.43*(A-.5))
        gap=.34-.28*close*b
        edge=abs(y)-maxi(.025,gap)
        pad=pin*smooth(-.015,.012,edge)
        rim=_band(edge-.059,.048)*pin
        # Material variation is local to a pair of opposing gold contacts.
        gold=.53+.16*_cell(q)+.132*(A-.5)+.11*(B-.5)
        return _shader(.15+pad*gold+.25*rim+.08*abs(y),'031c21 113837 126351 96562b ebb841 fff5bf',.15+.57*pad+.12*rim,.8*pad,.34,.14*rim)
    if i==152:
        r=hyp(x,y);th=atan(y,x)
        blade=th*15/TAU+1.21*r*r*a-.08*B
        lamina=fract(blade)
        hub=_fill(r-.286*b,.018)
        gas=_rib(blade+.42,.19)*_wave(2.5*r-2.1*z+.15*A)
        metal=.12+.42*lamina+.20*A+.082*B+.08*cos(15*r+th)
        cap=.22+.36*B+.28*_band(r-.24*b,.025)+.14*cos(37*r)
        return _shader(lerp(metal+.71*gas,cap,hub),'0c1019 252f41 606875 9699a3 f4924d fffcb8',lerp(.63*lamina,.82,hub),.88,.32,1.5*gas*(1-hub))
    if i==153:
        u,v=_phase(x*3.62,y*3.62,.65)
        flip=fract((floor(u)+floor(v))*.5)*2
        du=_cell(u);dv=_cell(v)
        w=lerp(du,dv,flip);l=lerp(dv,du,flip)
        relief=sat(1-abs(l)/(.391*a)-abs(w)/(.11*b))
        press=smooth(-.22,.23,2.3*z-1.08-y+.1*B)
        return _shader(.15+.19*A+.19*B+.21*press+relief**.63*press*(.52+2*w),steel,.12+.79*relief*press+.12*A,.86,.46-.19*press)
    if i==154:
        u=x*7.2/a
        support=_fill(y+.76,.035)
        fin=maxi(_rib(u,.205*b),support)
        heat=smooth(-.35,.35,2.4*z-1.33-y+.23*B+.09*A)
        f=.06+.11*B+.13*A+fin*(.19+.48*heat+.21*_rib(u+.08,.045))
        return _shader(f,'030b16 152a41 406075 84382a e66522 ffe688',.13+.58*fin+.13*B,.72,.33,heat*fin*.83)
    if i==155:
        tip=2.56*z-1.28;split=maxi(0,y-tip)*.44*b
        row=y*8.1+(x>0)*.49
        lane=abs(x)-split
        tooth=_band(_cell(row),.24)*smooth(-.07,.02,lane)*_fill(lane-.24*a,.021)
        slide=_box(x*1.38,y-tip,.175)
        strip=_band(lane-.289*a,.058)
        return _shader(.06+.12*A+.13*B+.51*tooth+.22*strip+.49*slide+.19*slide*sin(31*x),amber,.13+.49*tooth+.25*strip+.74*slide,.85*maxi(tooth,slide),.43)
    if i==156:
        u=(x+.45*z)*6.9/a;v=(y-.034*A)*5.8/a
        left=abs(_cell(u+v));right=abs(_cell(u-v))
        peak=sat((.49-maxi(left,right))*(1+b))
        glare=.16*sin(4.52*x+5*z)
        f=.11+.43*peak+.14*B+.13*A+glare+.145*(_cell(u+v)>0)
        return _shader(f,steel,.15+.79*peak,.83,.36-.1*peak)

    if i==157:
        u=x+.17;v=y-.075
        r=hyp(u,v)+.29*(A-.5);q=atan(v,u)
        ring=_rib(9*r*a+.117*B,.145)
        split=abs(_cell(q*7/TAU+.07*A))
        crack=_band(split,.033*b)*smooth(-.13,.11,r+z-.97-.2*sin(q*5))
        return _shader(.39+.28*B+.13*A-.26*ring-.64*crack,amber,.47+.14*ring+.24*A-.56*crack,0,.58)
    if i==158:
        u=x*1.6/a;v=y*1.6/a
        q=fract(.5*(floor(u)+floor(v)))*2
        w=lerp(u,v,q);l=lerp(v,u,q)
        join=maxi(_rib(4*w+.5,.095*b),_rib(l+.5,.043*b))
        wax=smooth(-.18,.18,2.2*z-1-.53*x-.41*y+.15*A)
        grain=sin(71*w+8*B+.3*l)
        return _shader(.19+.31*_rand(4*w,l)+.13*grain+.12*B+.12*wax-.61*join-.095*b*_rib(w+.5,.21),amber,.49+.13*A-.31*join,0,.68-.5*wax)
    if i==159:
        d,e,key,u,v=_vor(x,y,4.8/a)
        r=(.2+.17*key)
        cavity=_fill(d-r+.055*b,.026)
        level=smooth(-.036,.036,2.35*z-1.12-y-.23*key+.08*A)
        wall=_band(d-r,.11*b)
        return _shader(.41+.18*A+.14*B+.24*wall+cavity*(.53*level-.54),'14141a 4b4022 94912e c5c744 f1d68d fcffee',.41+.23*wall-.29*cavity+.35*level*cavity,0,.66-.45*cavity*level)
    if i==160:
        v=y*3.26/a
        edge=smooth(-.04,.04,.264+.17*x*b-abs(_cell(v)))
        off=.67*(edge-.5)+.17*_cell(v)
        gap=.27*(1-smooth(.05,1.1,z))+.017
        u=x-off
        face=smooth(-.02,.02,u)
        grain=sin(68*lerp(y,x,face)+6*A+3*B)
        seam=maxi(_band(u,gap),_band(abs(_cell(v))-.264-.17*x*b,.46*gap)*_fill(abs(x)-.34,.022))
        return _shader(.23+.31*face+.086*grain+.24*A-.54*seam,'1d0b05 4a2310 934622 c58445 ecc07e ffe1a4',.43+.17*A-.41*seam,0,.55)
    if i==161:
        v=(y+.19*sin(4.4*x+1.9*y)+.96*(A-.5)+.17*B)*3.7*a
        dyke=_rib(v+.5,.081*b)
        fill=smooth(-.35,.35,8.9*z-4.5-floor(v))
        f=lerp(.15+.22*A,.49+.24*A+.14*B,fill)
        return _shader(lerp(f,.4+.17*A,dyke),'473825 947d3d 93a448 2f9377 99dcd3 fcfce0',.44+.067*floor(v)+.13*dyke+.045*fill,0,.79-.6*fill*(1-dyke))
    if i==162:
        u=(x+.18*sin(2.6*y+.9*x)+.12*(B-.5))*2.86/a
        bush=_rib(u,.448*b)
        clip=smooth(-.09,.09,2.33*z-1.23-y+.33*_rand(u+.5))
        crown=.38+.65*A
        return _shader(.08+.2*B+bush*(crown*(.72-.44*clip)+.16*clip),'131a0e 393222 3e5c23 648932 a3c34b e4e88e',.21+bush*lerp(crown,.43,clip),0,.82)
    if i==163:
        r=hyp(x,y);th=atan(y,x)/TAU
        q=sqrt(r)*21/a
        u=_cell(q-13*th);v=_cell(q*.74+21*th)
        seed=_fill(hyp(u,v)-.44*b,.05)
        mature=smooth(-.12,.12,z+r-.893+.08*B)
        return _shader(.42+.16*A+.08*B+seed*(.36-.67*mature)+.11*u,'291521 44211b 855527 d08d12 ffca32 fff1b1',.16+.41*seed+.16*A+.15*u,0,.68)
    if i==164:
        u=x-.29*sin(2.5*y+.62)
        tyre=_band(abs(u)-.29*a,.138*b)
        pressed=tyre*smooth(-.12,.10,2.35*z-1.17-y+.16*B)
        straw=.5+.5*sin(108*x+4*sin(2*y)+5*A)
        return _shader(.16+.42*A+.19*straw+.24*B-.42*pressed,amber,.38+.31*straw+.19*A-.44*pressed,0,.76)
    if i==165:
        r=hyp(x*.92,y);th=atan(y,x)
        oval=hyp(x*1.4,y)
        p=_fill(oval-.29*a,.034)
        seed=_fill(hyp(_cell(th*31/TAU),6*(r-.49-.056*sin(th*7))/b)-.248,.037)
        front=_wave(.57*r-.59*z)
        flesh=.29+.19*A+.21*B+.22*front+.09*sin(76*th+4*A)
        return _shader(lerp(flesh,.78+.18*front,p)-.66*seed-.38*smooth(.87,.98,r),'1a100e 694524 758428 b2ce32 dae98e fff9d6',.46+.14*p-.15*seed+.11*A,0,.26)
    if i==166:
        r=hyp(x,y);th=atan(y,x)
        angle=_cell(th*9/TAU)*TAU/9
        q=hyp(r*cos(angle)-.54,r*sin(angle)*1.41)+.045*(A-.5)
        dist=mini(q-.207*a,r-.138*a)
        gleam=_band(dist-.021,.041)*_wave(1.66*y+1.4*z+.18*B)
        outer=_fill(r-(.97-.071*b),.06);body=smooth(-.016,.016,dist)
        return _shader(.07+body*(.28+.35*outer+.14*A+.08*B)+.31*gleam,'170d19 66382a af734b deb382 e9d9b1 fffdea',body*(.59+.15*A)+.24*gleam,0,.48-.3*gleam)
    if i==167:
        hx,hy,cx,cy=mods['wax_site'] if 'wax_site' in mods else wax_site(x,y,a)
        # Distance in the normals of all six sides. The metric is continuous
        # at each bisector and reaches .5 exactly on every cell boundary.
        e=maxi(abs(hx),.5*abs(hx)+.8660254037844386*abs(hy))
        wall=smooth(.5-.089*b,.5-.024*b,e)
        # Within one chamber the fill level is driven by its own centre ID,
        # with a concave meniscus rising slightly at the wax wall.
        level=2.22*z-.71-.78*B-.115*cy*a/3.5
        d=level-hy+.28*hx*hx+.048*(A-.5)
        pool=smooth(-.048,.048,d)
        sheen=_band(d,.051)
        cavity=.045+.183*A+.078*B
        wax=.675+.155*A+.116*_band(.5-e,.035*b)
        tone=lerp(cavity+.393*pool+.231*sheen,wax,wall)
        h=lerp(.11+.417*pool+.061*sheen,.805+.046*A,wall)
        return _shader(tone,amber,h,.05,lerp(.63-.455*pool,.54,wall))
    if i==168:
        dx=maxi(0,abs(x)-.53);dy=maxi(0,abs(y)-.52)
        border=hyp(dx,dy)
        crust=smooth(.39-.13*b,.405,border)
        burn=smooth(.93,1.32,border+.32*B+.86*z)
        pore=_fill(no(x+.037,y+.039,15.61/a,1)-.364,.074)
        return _shader(.91-.31*crust-.17*pore-.54*burn-.074*A,'1b1010 4b2011 965024 c88444 f3c481 fff0c7',.61-.34*pore+.14*A-.1*burn,0,.74)
    if i==169:
        u=abs(x+.07*(A-.5))
        v=y-.41*sqrt(u)+.05*(B-.5)
        leaf=_rib(v*5.83*a,.41)*_fill(u-.55*b*sat(.92-y*y),.08)
        reach=smooth(-.08,.12,2.17*z-.98-y)
        milk=maxi(leaf,_band(x,.021+.028*(1-y)))*reach
        return _shader(.12+.27*B+.11*A+.54*milk,'31150c 652810 a45522 dca060 fdeaca fffff5',.37+.15*A+.27*milk,0,.22)
    if i==170:
        q=x*2.32/a
        edge=maxi(abs(_cell(q)),abs(_cell(y*2.47)))
        slab=1-smooth(.46-.108*b,.491,edge)
        spec=_band(edge-.414,.037)
        # The mould stays fixed. The lower interface is a single smooth
        # height function across the entire bar, including the cell seams.
        phase=.59*B+.19*z
        meander=.061*sin(TAU*(.38*x+phase))
        lobe=_wave(q-.5+meander)
        hang=.125+.33*_wave(.58*x+phase)+.069*sin(TAU*(.205*x+1.23*z))
        front_y=1.541-2.815*z-hang*lobe**3-.121*(A-.5)
        signed=y-front_y
        melt=smooth(-.031,.033,signed)
        lip=_band(signed-.021,.034)
        flow=_wave(.86*x+.23*sin(2.9*y+4.12*z)+.54*A+phase)
        dry=.12+.24*slab+.2*A+.34*spec
        wet=.347+.213*A+.152*flow+.037*slab
        tone=lerp(dry,wet,melt)+.221*lip
        h=lerp(.19+.56*slab,.477+.081*flow+.042*slab,melt)+.102*lip
        return _shader(tone,'180e0b 3c1914 753120 a35535 dc9671 ffc799',h,0,.49-.36*melt)
    if i==171:
        r=hyp(x,y)
        d=no(x,y,9/a,2)
        spot=_fill(d-.431,.045)
        flame=_fill(hyp(x-.61*b*cos(TAU*z),y-.61*b*sin(TAU*z))-.351,.19)
        roast=spot*(.28+.55*flame+.2*B)
        return _shader(.71+.15*A+.13*B-.69*roast-.53*smooth(.86,.92,r),amber,.5+.12*A-.22*roast,0,.34,.12*flame)
    if i==172:
        r=hyp(x,y);th=atan(y,x)
        lip=.825+.066*a*cos(12*th)
        body=_fill(r-lip,.026)
        grit=no(x,y,38/b,2)
        sugar=smooth(-.21,.19,2.31*z-1.21+y+.69*(grit-.5))
        return _shader(.04+body*(.13+.27*A+.23*grit+.38*sugar+.47*B),'220f10 73381b b8652c e3ae6a f0e2d1 fffefc',.04+body*(.52+.24*grit+.14*sugar),0,.7)

    if i==173:
        # move the opposite way in the surface frame: head from south to north
        trail=2.52*z-1.25-y
        hull=abs(abs(x)-.23*a)
        line=hull-.37*b*trail
        inside=_fill(line,.06)*smooth(-.04,.02,trail)
        wake=_rib(7*line+.39*A,.21)*inside
        return _shader(.13+.22*A+.13*B+.29*wake+.19*inside+.35*_band(line,.051)*inside+.41*_disk(hull,trail*.62,.074),sea,.44+.18*B+.22*wake,0,.28,.13*wake)
    if i==174:
        coast=y-.21*a*sin(4.7*x)-.86*(A-.5)-.11*B+1.56*z-.78
        foam=_band(coast,.136*b)
        dry=smooth(-.09,.06,coast)
        return _shader(lerp(.08+.42*A,.47+.22*B,dry)+.47*foam,'062a42 077285 49b5b1 a2825c d1b467 fffbe2',.17+.39*dry+.18*A+.13*foam,0,.28+.47*dry)
    if i==175:
        steer=sin(TAU*z)
        path=y+.19*b*steer*sin(3.51*x)+.07*A-.12*steer
        r=fract(path*5.45/a)
        h=mini(r/.67,(1-r)/.33)
        return _shader(.08+.36*A+.13*B+.38*h,'022530 13505b 457876 7c9986 dabe7f ffedb9',.29+.53*h+.13*A,0,.57)
    if i==176:
        axis=y+.078*sin(3.68*x)
        r=hyp(.38*x/a,axis)
        bar=_fill(r-.243+.09*(A-.5),.03)
        track=abs(axis)-.34*b*sat(1-.69*x*x)
        flow=_rib(6*track+.44*A-.62*sin(7*x-12*z),.18)
        return _shader(lerp(.09+.22*A+.21*B+.29*flow,.67+.21*A,bar),'062432 0d6475 269caa a7dbbd deb766 fcf6b4',.31+.58*bar+.12*flow,0,.25+.54*bar)
    if i==177:
        wall=.72+.16*y-x
        inc=(x+.51*b*y)*4.1/a
        ref=(1.44-x+(.32+.51*b)*y)*4.1/a
        reflection=.5*(_wave(inc-3*z+.16*A)+_wave(ref-3*z+.15*B))
        pier=_fill(wall,.035)
        return _shader(lerp(.07+.77*reflection+.14*B,.14+.29*A,pier)+.29*_band(wall,.042),sea,.17+.53*reflection+.4*pier,0,.36+.35*pier)
    if i==178:
        r=hyp(x,y)+.18*(B-.5)
        hole=_fill(r-.164*a,.041)
        rim=_band(r-.351*b,.139)
        jet=_wave(3.89*r-2.7*z+.37*B)**3
        return _shader(.19+.17*A+.25*B+.32*rim+.24*jet-.36*hole,'072333 185264 259284 ccb57b efe2ad fffff5',.32+.32*rim+.31*jet-.33*hole,0,.45)
    if i==179:
        v=.86-y
        dx=x-.15*b*sin(4*v-1.27*z)-.35*(A-.5)
        head=1.92*z
        stem=_band(dx,.08*a+.064*B)*smooth(-.07,.02,head-v)
        ring=_band(hyp(dx,(v-head)*1.7)-.19*a,.064)
        return _shader(.051+.19*B+.18*A+.39*stem+.47*ring+.42*_fill(v-.09,.068),'061127 0b355e 155a81 359ac3 83e4ff fffff5',.14+.43*stem+.29*ring+.13*A,0,.29,.41*ring)
    if i==180:
        lane=_band(x-.22+.08*y,.21+.41*a*(1-y)+.13*(A-.5))
        rip=no(x*1.6/b,(y+.81*z)*13,3.72,2)
        scatter=smooth(.56,.68,rip+.18*(B-.5))
        glow=lane*scatter
        return _shader(.04+.26*B+.18*A+.17*rip+.56*glow,'101630 273255 76485b dd7851 ffc560 fffce0',.15+.57*rip,0,.34,1.75*glow)
    if i==181:
        r=hyp(x,y);g=fract(8.75*r/a)
        focus=sat(1-abs(r-.92*_wave(z))/(.138*b))
        h=.11+.63*g+.16*A
        return _shader(.07+.36*g+.12*A+.16*B+.61*focus,'060d20 0a3359 0c7593 3fc9b9 d7fcff ffffff',h,.36,.16,2.4*focus)
    if i==182:
        beam=.19*sin(TAU*z)-.146
        inside=_fill(maxi(abs(x)+.48*y*a-.326,-y-.52),.014)
        outside=smooth(.31,.43,x)
        v=y-beam+.07*(A-.5)+.25*maxi(x+.34,0)
        spread=.038+.47*maxi(x-.28,0)*b
        u=v/spread
        light=_band(u,1.04)
        edge=_band(maxi(abs(x)+.48*y*a-.326,-y-.52),.021)
        ray=light*lerp(.91,.51-.35*u,outside)
        return _shader(.014+.11*B+.126*inside+.42*edge+ray,'040513 131749 4c31a3 2cacd2 2bc75b ffe449 e83438 fffaff',.1+.49*inside,.09,.14,.62*light)
    if i==183:
        u=x-.41*cos(TAU*z);v=y+.22*sin(2*TAU*z)
        thickness=(u*u+v*v)*5.21*a+.29*b+.21*A
        weight=1/(1+.24*(u*u+v*v))
        irid=.5+.5*cos(TAU*thickness)
        return _shader(.06+weight*(.71*irid+.16*A+.14*B),'12112e 473181 226eaa 38c49c f9c442 f05861 ffe1fc',.2+.17*B+.22*irid,.39,.19,.41*irid)
    if i==184:
        u=x*4.87/a+.086*(B-.5)
        axis=_cell(u)
        focus=_rib(u+.32*sin(6*z-.63*y+.35*A),.105*b)
        return _shader(.14+.32*(.5+axis)+.55*focus+.12*A+.06*B,'080d25 13254c 2c588f 4594c2 cfd9ff fff1bb',.62-abs(axis)+.1*B,.37,.178,1.55*focus)
    if i==185:
        r=hyp(x,y);th=atan(y,x)-.84*z
        core=_band(r,.155*b)
        ray=_band(r*sin(4*th),.027+.016*A)*sat(1-r/(1.18*a))
        glare=ray+.35*_band(r,.43*b)+.7*core
        return _shader(.03+.21*A+.69*B+.81*glare,'0b0625 251b52 55479c 975ce4 f395b4 ffe3a6 ffffff',.18+.44*glare,0,.23,2.5*glare+.78*B)
    if i==186:
        dl=hyp(x+.41*a,y);dr=hyp(x-.41*a,y)
        angle=atan(y,x+.41*a)-atan(y,x-.41*a)
        fringe=_wave((dl-dr)*4.42*b+.23*A+1.31*z)
        stress=.5+.46*sin(3*angle-5.3*z)
        return _shader(.04+.46*fringe+.39*stress+.14*B,'0c142f 3b1b65 b82c64 f2a043 a9e663 43d3f5 f4f4fe',.33+.27*stress,.02,.21,.31*fringe)
    if i==187:
        src=.58*sin(6.28*z)
        axis=-x*src/.76+.036*(A-.5)
        line=_band(y-axis,.027*a+.01*B)
        wall=_band(x,.025)*(1-_band(y,.09*a))
        img=_band(x-.72*b,.035)
        dots=_disk(x+.76,y-src,.067)+_disk(x-.72*b,y+src*.72*b/.76,.056*a)
        return _shader(.03+.18*A+.084*B+.55*wall+.22*img+.56*line+.74*dots,'0d0b1b 151931 364d75 bd7045 f6bf46 fffbc0',.16+.34*wall+.2*img,.31,.27,1.34*line+1.9*dots)
    if i==188:
        q=x*2.83;v=y*2.83
        j=floor(q);k=floor(v)
        # One centre and depth per emitter. Even at a=2 the radius, soft
        # halo and jitter together occupy less than 0.5 of a lattice cell.
        depth=.08+.84*(.76*_rand(q,v)+.24*B)
        size=.034+(.30*1.58*a/(.58+a))*smooth(0,.47*b,abs(depth-_wave(z)))
        cx=.035*sin(j*5.37+k*1.76);cy=.035*sin(k*4.13-j*2.37)
        r=hyp(_cell(q)-cx,_cell(v)-cy)
        blur=.021+.061*size
        focus=1-smooth(.04,.109,size)
        ring=_band(r-size,blur)
        core=_fill(r-size,blur)
        shape=(.46+.47*focus)*core+(.51-.33*focus)*ring
        return _shader(.037+.106*A+.84*shape,'09051d 211143 653675 d65e91 f4a475 ffeed4',.12+.46*shape,0,.26,1.18*shape)
    if i==189:
        d=.25*a+.41*z
        plate=_band(abs(y)-d,.058)
        waist=.19*b-.48*z+.34*(y/(.1+d))**2
        edge=abs(x+.067*(A-.5))-waist-.09*B
        bridge=_fill(edge,.021)*_fill(abs(y)-d,.02)
        return _shader(.055+.17*A+.11*B+.55*plate+.39*bridge+.32*bridge*_band(edge,.063),sea,.16+.6*bridge+.5*plate,.22,.167,.08*bridge)
    if i==190:
        u=x*3.74
        rnd=_rand(u)
        width=(.168+.16*rnd)*a
        dx=abs(_cell(u))
        wall=_band(dx-width,.029)
        level=-.9+z*(1.7-.94*rnd)+.088*b*(dx/(.02+width))**2+.086*(A-.5)
        liquid=_fill(dx-width,.014)*_fill(y-level,.019)
        return _shader(.05+.14*B+.13*A+.54*wall+.44*liquid+.36*liquid*_band(y-level,.063),'061021 163253 3d6857 70b277 9ee756 ffffca',.16+.62*wall+.26*liquid,.13,.15,.12*liquid)
    if i==191:
        d,e,key,u,v=_vor(x,y,2.84*a)
        spread=.09+z*(.72+.43*key)
        edge=d-spread+.06*B
        fill=_fill(edge,.037)
        ring=_band(edge,.125*b)
        return _shader(.11+.21*B+.14*A+fill*(.19+.29*key)+.21*ring-.11*_band(e,.032),'021933 0c415a 1a8675 51cb93 c2df52 fff9cd',.18+.31*fill+.36*ring+.12*A,0,.24)
    if i==192:
        u=3.8*x/a+.47*A
        tip=.5*_rib(u,.396)+.27*_rib(2*u+.41*B,.331)
        edge=y+2.19*z-1.33+b*tip+.12*B
        dye=smooth(-.03,.02,edge)
        return _shader(.08+.18*A+.16*B+.43*dye+.13*tip+.17*_band(edge,.061),'20103d 742760 d94367 f88144 f4c543 fdfab1',.21+.33*dye+.36*tip,0,.24)
    if i==193:
        u,v=_phase(x,y,(a-.39)*.72)
        basis=hyp(u,maxi(0,-v-.54))-.278
        wall=_band(basis,.023)
        tube=_fill(basis,.017)
        deposit=smooth(-.067,.05,.68*b*z-.68-v+.08*(A-.5))
        grit=no(u,v+.45*z,23,2)
        return _shader(.05+.09*B+.4*wall+tube*(.08+.11*A+.26*grit*(1-sat(z))+.43*deposit),'061225 0e4e70 44a0ba 75886d d58c43 ffe7b1',.15+.23*tube+.3*wall+.13*deposit,.15,.206)
    if i==194:
        r=hyp(x,y);th=atan(y,x)
        rise=sin(3.14159*sat(z))
        p=.08+.86*sat(z)*a
        tip=(.5+.5*cos(14*th+3*A))**2
        dr=r-p-.075*b*tip*rise
        rim=_band(dr,.139)*rise
        bowl=_fill(dr,.19)*rise
        return _shader(.13+.27*A+.17*B+rim*(.47+.23*b*tip)-.19*bowl,sea,.47-.36*bowl+rim*(.4+.27*b*tip),0,.186,.45*rim)
    if i==195:
        u=x*2.59/a;v=y*2.59/a
        dx=abs(_cell(u));dy=abs(_cell(v))
        size=.027+.54*z-.18*_rand(u,v)
        r=maxi(dx,dy)+.092*(A-.5)
        core=_fill(r-.68*size,.026)
        buds=_fill(r-size,.055)*_band(mini(dx,dy),.087*b)
        edge=_band(r-.68*size,.046*b)
        return _shader(.083+.23*B+.27*A+.37*core+.27*buds+.18*edge,'171622 473750 98799a d49d87 e8d8c0 fffff5',.19+.37*core+.28*buds+.18*edge,.13,.34)
    if i==196:
        u=x-1.87*b*z*sat(1-y*y)
        v=(y+.077*sin(5*u+2*B))*3.41*a
        dye=_wave(v)
        streak=_wave(u*1.62+.13*A+floor(v)*.35)
        return _shader(.04+.19*A+.18*B+.26*dye+.39*streak,'071831 172b55 394c8b a15380 e69755 fdebc1',.19+.41*dye+.28*streak,0,.24)
    if i==197:
        u=x+.54
        left=hyp(u,y-.267*a);right=hyp(u,y+.267*a)
        fronts=.25*(cos(TAU*(left*4.23/b-3*z))+cos(TAU*(right*4.23/b-3*z)))
        field=lerp(.5*cos(TAU*(u*4.23/b-3*z)),fronts,smooth(-.014,.011,u))
        wall=_band(u,.029)*(1-_band(abs(y)-.267*a,.074))
        return _shader(.43+.93*field+.097*A+.087*B-.62*wall,'081127 084875 1b9ac2 6bdae0 ebefbf ffeaa0',.48+.76*field+.23*wall,.16,.228,.39*(.5+field))
    if i==198:
        p=3.14159*(1+2.2*a);q=3.14159*(1+4.4*b)
        mode=cos(p*x)*cos(q*y)-cos(q*x)*cos(p*y)
        dust=_band(mode,.24+.2*(A-.5))
        settle=smooth(.01,1.14,z+.25*(B-.5))
        f=lerp(.21+.31*A+.17*B,.06+.66*dust+.21*A,settle)
        return _shader(f,'161323 2c2536 72553a b48135 edba5a ffeec2',.43+.23*mode*sin(22*z)+.28*dust*settle,.12,.61)
    if i==199:
        r=hyp(x,y);th=atan(y,x)
        sector=cos(th*maxi(1,floor(4*a+.5)))
        mode=sector*sin(9.425*r*b)*sin(19*z+.51)
        mask=_fill(r-.9,.021)
        f=.07+.11*A+mask*(.34+.39*mode+.14*B)+.47*_band(r-.913,.031)
        return _shader(f,'0a0d1c 2b2171 4550bc 69cbe4 f9c77c fffce5',.46+.39*mode*mask,.23,.328,.22*mask)
    if i==200:
        along=1-2*abs(fract(z*.82)-.5)
        center=1.76*along-.88
        d=x-center
        envelope=_band(d,.54*a)
        wave=.56*b*envelope*sin(18*x-12*z)*cos(1.571*x)*sin(TAU*z*.82)
        line=_band(y-wave,.029)
        return _shader(.02+.14*A+.14*B+.76*line+.23*_band(y-wave,.19)*envelope,'071227 123553 0e847a 2cb682 c8f95a ffffd4',.43+.51*wave+.17*line,.04,.28,1.35*line)
    if i==201:
        v=.18+.36*a
        dx=x-(-.86+1.74*t*v/.54)
        gamma=1-v*v
        delay=(v*dx+sqrt(dx*dx+gamma*y*y))/gamma
        phase=delay*3.86/b-4*t+.086*A
        level=_wave(phase)**3
        src=_disk(dx,y,.062)
        return _shader(.05+.16*B+.13*A+.59*level*c+.66*src,'0b0d27 2a176d 1966ab 50c0b9 d7ed8a fffbb2',.21+.44*level+.25*src,0,.31,c*(.37*level+src))
    if i==202:
        focus=.25+.27*a
        face=x+.77-y*y/(4*focus)
        dish=_band(face,.035)
        r=hyp(x+.77-focus,y)
        incoming=_rib(2.32*x+2.25*z,.137*b)
        reflected=_rib(2.32*r+2.25*z,.129*b)/(1+2*r)
        hot=_band(r,.17*b)*_wave(2.25*z)**2
        return _shader(.07+.11*A+.12*B+.53*dish+smooth(.0,.03,face)*(.23*incoming+.53*reflected+.68*hot),'040c27 142253 4648b3 4cacc5 b3ebbb ffffc0',.15+.61*dish+.19*incoming+.22*reflected,.23,.35,1.34*hot)
    if i==203:
        q=6.43*x
        pivot=floor(q)
        # The support of a moving disk crosses the original cell boundary.
        # Include both neighbours for all offsets and for the full wire.
        amplitude=.075*b/(.34+b)
        def pendulum(j):
            u=x-(j+.5)/6.43
            length=maxi(.29,1.11+.047*j*a)
            angle=TAU*z*(1.97+.09*j*a)
            shift=amplitude*sin(angle)
            t=sat((.8-y)/length)
            dist=hyp(u-shift*t,y-.8+length*t)
            wire=_band(dist,.0065)
            weight=_disk(u-shift,y-.8+length,.045)
            return wire,weight
        line,bob=pendulum(pivot)
        for delta in (-1,1):
            strand,weight=pendulum(pivot+delta)
            line=maxi(line,strand);bob=maxi(bob,weight)
        wire=line*(1-bob)
        return _shader(.056+.107*A+.047*B+.55*wire+.78*bob,'051323 193444 2f6996 58c9db f3ad4a fff1b4',.15+.28*wire+.59*bob,.62,.24,.47*bob+.14*wire)
    if i==204:
        d=.293*a
        prong=_band(abs(x)-d,.054)*_fill(abs(y+.29)-.66,.022)
        left=hyp(x+d,y-.37);right=hyp(x-d,y-.37)
        pressure=.5*(cos(TAU*(4*left-5*z))+cos(TAU*(4*right-(5+1.7*b)*z)))
        amp=smooth(-.56,.6,y+.15)
        return _shader(.31+.14*A+.081*B+.36*pressure*amp+.46*prong,steel,.29+.51*prong+.21*pressure*amp,.52,.26,.47*amp*(1+pressure))

