"""NoiseLab 4 / NPR recipes 205-268, shared by the shader and geometry builders.
The catalog may be read from regular Python. Only recipe() needs Blender.
"""

_CATEGORIES = (
    "G01 赛璐璐明暗", "G02 轮廓与反光", "G03 舞台与投影", "G04 幻彩与切面",
    "H01 墨线与钢笔", "H02 水彩与干笔", "H03 凸版与网印", "H04 纸艺与拼贴",
)
_MODULES = ("分形叠加", "域扭曲", "脊线提取", "胞元边界", "定向纹理", "平面旋流", "四维演化",
            "分段与量化", "周期采样", "各向异性拉伸", "多尺度侵蚀", "稀疏脉冲与散点", "带状波纹",
            "径向与极坐标", "坐标分块", "梯度与坡度遮罩")
# Name, action, noise pair, three local multipliers, shot description, visual check.
_CARDS = """\
朝阳二分|晨光推移|02+08|明暗分界、光带宽度、推移速度|将半球照明切成冷暖两面，暖色光锋掠过交界。|分界两侧保留大块纯色，光锋紧贴明暗线。
海盐三阶|潮影回摆|09+13|中间调宽、波动强度、潮汐速度|叠加海纹投影，让三阶青蓝色块随潮影往复。|暗蓝、中青与浅色亮面清晰可分。
柿红漆偶|亮斑弹跳|01+03|光斑尺度、弹跳高度、漆面亮度|椭圆高光在两档红漆上跳起，触底时变扁。|高光压缩时漆面的底色边界保持稳定。
薄荷倒影|下缘返光|07+10|返光宽度、波纹密度、倒影强度|让水面反光从物体下方打入冷影，形成薄荷色亮带。|亮带在下方更集中，暗面仍可见。
暮紫叠影|双影错行|02+11|投影间距、侧移量、暗影浓度|两道斜向硬影交错移动，重叠区呈深紫色。|两道影子的重合面积随时间变化。
蜂蜜软糖|糖心折光|04+07|糖心半径、折光偏移、糖边亮度|将糖心和糖壳分层着色，糖心左右晃动时内沿出现反光。|内芯与外壳可区分，内沿高光跟随糖心。
午夜剪影|月盘掠影|01+08|月盘半径、掠过距离、轮廓强度|浅蓝圆盘划过深色剪影，入光的边缘出现窄高光。|月盘覆盖区和外侧具有不同色阶。
珊瑚腮红|斜纹晕开|05+09|晕染半径、斜纹间距、红晕强度|成对的轻红色斑随呼吸收放，内部露出平行斜杠。|两侧红晕同时扩张，底部保留阴影。
钴蓝轮廓|逆光绕行|03+09|边光宽度、扫光速度、轮廓亮度|让蓝白轮廓光沿外沿游走，暗部显出细小亮脉。|轮廓以外的主体依然保留蓝黑明暗。
铬银饰面|反射翻面|10+13|反射带数、翻面幅度、亮带锐度|用交替明暗带模拟图形化铬面，反射向相反方向翻动。|银白高光与炭黑带相邻，随转动换位。
桃金双线|双缘开合|02+07|线距、金线宽度、起伏速度|两条金边沿粉色剪影内侧时合时分。|外线与内线间距周期性变化。
暗绒描光|绒梢呼吸|05+10|绒梢长度、绒束密度、描光强度|将轮廓切成细密的绒束，让亮度从根部向末梢传递。|边缘呈细齿，面内可见顺毛体积。
月牙反照|亏盈交替|01+16|弧面偏移、月牙宽度、反照亮度|以偏心圆片相减得到弧状反光，冷色月牙逐渐变宽再收窄。|两条弧线保持相交，暗部有层次。
霓虹边线|断线追逐|03+14|虚线段数、断线长度、追逐速度|沿外沿切出短段霓虹，亮段依次接力。|固定段数下移动的是亮段，背景保持暗紫。
暖瓷高光|双斑错移|01+09|主斑宽度、副斑距离、滑动幅度|一大一小两块豆形反光滑过暖白釉面。|两块光斑不等大，位置关系可调。
紫晶背光|棱边点亮|04+08|棱线宽度、晶格深度、背光范围|沿晶格边界捕捉背光，从物体边缘分批点亮。|亮棱沿单元边缘生长，格内保留阶梯明暗。
午后百叶|斜光开窗|02+10|叶片间距、开窗角度、光影斜率|将室内日光分成倾斜长条，叶片翻转改变明暗比例。|叶片开合时条纹间距保持一致。
树隙日斑|叶影摇落|01+07|叶斑大小、摇动幅度、日斑亮度|两层树冠遮挡交叠，透光小孔随风摆动。|阴阳交界跟随曲面，孔隙大小可辨。
剧场追光|双灯交汇|08+09|主光半径、灯距、追光速度|两束圆锥投影交会，交叠部分形成第三档亮色。|两束光分别移动，重叠区域明显偏亮。
窗棂夕照|十字投影|02+16|窗格比例、棂条宽度、掠过速度|夕阳投下矩形窗格，横竖棂条同时扫过表面。|窗格亮面与十字暗影边界连贯。
水底幕光|水纹游弋|04+06|水纹密度、卷动幅度、聚光强度|利用卷曲的波峰和网状亮边绘出水下投影。|亮线交汇处更白，面内有连片蓝影。
环形聚焦|光圈收放|03+14|环宽、圆心偏移、呼吸幅度|移动圆心并收放灯圈，在暗场中保留一圈定向光。|圆环在收缩时仍保留内部暗区。
晚霞云影|云层越岭|07+11|云层高度、层叠间距、漂移速度|将云影压成三层弧线，前后层以不同速度横移。|各层轮廓起伏不同，远近层不重合。
彩幕切光|扇形转场|09+14|扇区数量、亮扇开度、旋转速度|以交替扇区分配舞台光，旋转时显露不同受光面。|扇区顶点稳定，亮暗角度随开度改变。
折纸宝石|三角翻彩|08+15|切面尺寸、折面角度、翻彩速度|每个方格沿对角线折成三角面，交替捕捉亮色。|同格两半明度不同，反光逐格翻转。
万花镜面|楔片开花|02+14|镜片数量、折射幅度、花心尺度|将径向切片交替镜像，中心图案逐层展开。|每一楔片内可见重复的镜像明暗。
孔雀釉彩|眼羽偏色|01+10|眼纹大小、尾羽倾角、变彩幅度|错行排列羽眼，沿纤维方向移动青金反射。|羽眼中央保留深核，轮廓偏色更强。
虹膜镀层|色环迁移|07+13|色带间距、轮廓权重、漂移速度|用照明和边缘朝向分开彩带，让干涉色越过曲面。|曲面转向时色带弯曲并向边缘集中。
镜球舞池|灯格跳动|08+15|镜格密度、扫灯速度、闪光面积|以离散镜格反射跑动的灯列，保留相邻格子的亮度差。|反光按格跳跃，不出现整片同步闪烁。
宝石糖片|菱面浮光|03+04|菱面密度、切角宽度、光斑高度|用斜向菱格切出多面糖片，主光掠过时顶面与斜边分色。|中心平面和四周切角同时可见。
极昼插画|阶梯逆转|09+16|阶梯高度、逆转宽度、反相速度|一条斜切带翻转局部色阶，亮面变成暗面再复原。|斜带内外的明暗次序相反。
水晶棱镜|分色折返|02+05|棱槽间距、分色跨度、反射速率|用不对称三角槽折返色彩，形成成组的锐利谱带。|同一棱槽两侧色宽不同，彩带随进度滑动。
钢笔素描|轮廓追线|03+05|线条间距、笔尖粗细、颤动幅度|沿曲面明暗转折处排出微弯钢笔线，笔锋带轻微颤动。|暗面线宽大于亮面，轮廓始终可辨。
蚀刻铜版|交叉叠刻|04+10|主线密度、交叉角度、副线压力|在背光侧加刻第二组斜线，形成菱形暗网。|亮部保留单向刻线，暗部出现双向交叉。
针管笔点描|疏密呼吸|01+15|点距、墨点半径、散布幅度|让墨点在固定的小格中轻微偏移，按明暗收缩或鼓起。|点位不整齐，暗面墨点更大。
速写弧线|绕面排笔|02+14|弧线间隔、偏心距离、压笔强度|用偏心弧线绕过受光面，排笔的圆心随时间滑移。|弧线弯向同一圆心，亮区线条较细。
竹笔飞白|提腕收锋|05+11|笔道宽度、飞白比例、提腕速度|将斜向粗笔切出纤维缺口，提腕时笔画渐细。|笔道内部可见纵向白缝，收锋后仍有浓墨。
染料勾边|湿墨回流|01+03|等值线数、湿边宽度、渗墨量|在明暗等值线两旁生成扩散晕圈，暗墨逐渐向边缘回流。|细实线与浅色湿边分离。
连环画阴影|齿锋伸展|08+13|锯齿密度、齿锋长度、阴影深度|将阴影边界锯成漫画尖齿，尖端沿明面推进。|连片深影与尖齿交界清楚，齿距可调。
制图蓝墨|经纬显影|02+16|网格密度、经线弯度、纬线宽度|用弯曲经纬线勾出体积，纬线随光照轻微起伏。|主网线和辅网线有粗细层级。
花青水彩|积水沉色|01+07|积水半径、沉色宽度、融水速度|由浅色洇染向外铺开，在水迹边缘沉积深蓝颜料。|水迹中间较淡，外沿留有深色水线。
赭石干刷|横刷铺底|05+10|刷痕密度、鬃毛分叉、运笔速度|横向硬刷扫过曲面，断裂的细毛留下赭石拖痕。|刷痕末端长短不齐，阴面堆色更厚。
粉彩粉尘|揉擦显色|07+15|粉点密度、揉擦半径、粉层浓度|圆形揉擦区穿过细碎色粉，将散粉压成连片暖色。|揉擦区内外的粉点密度和色调形成对比。
青绿罩染|层层罩色|01+16|分层间距、堆色厚度、罩染速度|将青绿颜料分层上染，先铺暗青底再压上薄绿亮面。|斜向染色边有透明叠色，亮面仍保留纸白。
刮刀色块|厚彩错铺|08+15|刀片长度、倾斜角度、错位幅度|用错列短矩形刮出断续厚彩，斜口从一列转到下一列。|色块转向和错位均随参数变化。
墨水撒盐|盐花结晶|04+11|盐花密度、析晶半径、吸水程度|在湿墨中留出多角形盐花，周围的颜料被推到外沿。|浅色晶心与较深的吸水边缘相邻。
蛋彩细笔|短笔排布|05+09|笔触长短、交错角度、叠涂密度|用交错的小梭形笔触积出绒光，分批接上短线。|笔触有尖端，奇偶行方向相反。
木炭擦笔|高光擦出|03+10|炭条密度、橡皮宽度、擦拭轨迹|侧锋铺出粗粝炭色，用软橡皮沿起伏轨迹带出高光。|擦白区域边缘有炭灰，内部仍见轻微纸纹。
黑白麻胶版|阴刻剔白|04+11|刻沟间距、刀沟宽度、崩口比例|在粗黑底上剔出短促白槽，版口缺损随压印加重。|白线在亮面较宽，暗处断为小段。
复古报刊|网点扩墨|08+15|网屏线数、点径增量、压印速度|用斜向圆网屏分解体积，印刷压力波让网点先后增大。|边缘由白点反转成黑网，网点中心固定。
双色石版|蜡痕转印|01+11|蜡点粗细、石纹强度、滚压角度|滚筒压过颗粒石面，油蜡笔迹先显色再形成双色颗粒。|颗粒区域与大色块并存，滚压方向可调。
浮世绘浪线|波梳翻卷|02+13|浪线间距、波峰高度、翻卷速度|将同方向水纹梳成一束束卷浪，亮部留出泡沫色线。|峰线弯曲，波谷和泡沫各有独立颜色。
凹版花纹|玑镂旋刻|03+14|花瓣数量、套线密度、旋刻幅度|用多重花瓣曲线交织出细密底纹，曲线在光面交汇。|花瓣吻合，细线在明暗交界更密。
孔版漏印|方孔进墨|07+15|孔距、开孔宽度、浸墨进度|方形漏孔错行排列，油墨从一侧依次填入小孔。|孔间保留纸桥，墨色沿进度推进。
雕版藏书票|边框入印|01+04|边花尺度、边框厚度、压纹深度|交替小菱纹围成方框，深色边花逐步压入纸纹。|框心有明暗体积，框线和花边彼此分离。
锯齿木版|刀纹回转|05+08|折纹宽度、刀角深度、回转角度|用转向的人字形刀纹切出黑白交替的锯齿暗部。|折角随时间变向，暗面黑色面积更大。
撕纸山形|纸层错落|01+11|层数、撕边起伏、错落幅度|将带细齿的纸层前后交叠，层间留出一条亮色纸芯。|纸芯只出现在撕边，层间颜色有区分。
折线彩卡|手风琴展开|08+13|折幅、折脊明暗、展折速度|交替排列亮暗折面，以横向拉伸模拟手风琴展开。|折线平行，折面宽度和阴影随展开变化。
和纸灯罩|棂影轮转|05+10|竹骨间距、横筋宽度、灯芯偏移|透光和纸覆在细竹骨上，内部暖光往复移动。|竹骨投下竖影，横筋与纤维均可辨。
碎瓷拼贴|片隙镶入|04+15|片隙宽度、崩边起伏、镶入速度|让不规则色片逐块显露，保留深色底缝与局部亮边。|相邻色片深浅有别，缝线不随填色移动。
剪贴圆片|叠色滑移|07+08|圆片半径、圆心距离、旋转速度|三片半透明圆纸错位滑行，交集形成加深色块。|单层、双层与三层色区可以分辨。
鱼鳞贴纸|逐排掀边|02+15|鳞片尺寸、边缘宽度、翻页速度|错行圆弧相互覆盖，翻起的弧边依次出现高光。|上排压住下排，明亮窄边分批移动。
拼布剪影|色条交织|10+13|布条宽度、穿插角度、织纹浓度|两组斜布条在经纬交点交替压叠，织纹沿布面缓慢前进。|交点处可分辨上下层，布条间保留暗缝。
立体贺卡|星窗开合|03+14|星角数量、开窗尺度、纸层偏移|叠放错开的星形窗口，内层朝相反方向旋转展开。|外层与内层星窗轮廓各自独立。""".splitlines()


def rows():
    result = []
    for j, card in enumerate(_CARDS):
        mat, act, pair, knobs, desc, test = card.split('|')
        family = 'G NPR 卡通光影' if j < 32 else 'H NPR 笔触与版画'
        mods = '、'.join(_MODULES[int(k)-1] for k in pair.split('+'))
        result.append([str(205+j),family,_CATEGORIES[j//8],mat,act,pair,mods,desc,knobs,test,24+j//8,'新增'])
    return result

def recipe(i,u,v,t,a,b,c,mods,lit,rim):
    """Construct the same painted field in LOOK and FIELD, including light response.

    The three controls are multipliers. Narrow contours use finite smooth steps
    instead of strict equality, which keeps the pen and print patterns readable
    at preview scale. Inputs lit/rim are supplied by the host's shading model.
    """
    from core import (TAU, sin, cos, atan, sat, smooth, hyp, lerp, maxi, mini,
                      floor, fract, vec, hashv)

    def band(d,w,s=.012):
        return 1-smooth(w-s,w+s,abs(d))

    def cut(z,p=.5,w=.016):
        return smooth(p-w,p+w,z)

    def frac(z):
        return fract(z)-.5

    def stripe(z,w=.15,feather=.035):
        return band(frac(z),w,feather)

    def grain(x,y):
        return hashv(vec(floor(x),floor(y)))

    def bulb(x,y,sx,sy):
        return 1-cut(hyp(x/sx,y/sy),1,.043)

    def step3(z,lo=.42,hi=.76):
        return .11+.36*cut(z,lo)+.37*cut(z,hi)

    def tilt(theta):
        co,si=cos(theta),sin(theta)
        return x*co+y*si,y*co-x*si

    # Use the same declared modules in both trees. Subtle dry pigment enters
    # the local colour as well as the geometry height, even in a solid shadow.
    keys=_CARDS[i-205].split('|')[2].split('+')
    p,q=(mods[int(k)] for k in keys)
    x,y=u,v
    P,Q=p-.5,q-.5
    T=TAU*t
    # A gentle two-dimensional fill keeps cards legible on a flat surface.
    # The dominant term responds to the three-dimensional normal.
    L=sat(.69*lit+.135+.125*sin(y*1.8)-.148*sin(1.6*x)+.14*P+.085*Q)
    edge=sat(rim)
    def paint(f,pal,spec=0,emboss=None):
        tone=sat(.956*f+.019+.025*P+.022*Q+.035*(L-.5)-.04*edge)
        return tone,pal,.14*sat(spec),sat(.17+.67*(tone if emboss is None else emboss)+.05*p),0.,.77

    # G01 / limited-colour illustration
    if i==205:
        stop=.61+.21*(a-1)
        w=.19*sin(T*c+1.25*y)
        d=L-stop+w
        shine=band(d,.036*b)
        m=.12+.55*cut(d,0,.008)+.27*shine+.19*edge
        return paint(m,'251a46 4b225f b62e58 fa6243 ff9a47 ffe9a3',shine)
    if i==206:
        mid=.144*a
        crest=.16*sin(8*y+1.7*sin(4*x+T*c)+T*c)+.14*Q
        h=L+b*crest
        f=step3(h,.59-mid,.59+mid)+.13*edge
        return paint(f,'10233e 1d4570 287eb2 34c3ca aceccd fff9de')
    if i==207:
        bounce=abs(sin(1.5*T+.4))
        rad=.245*(.32+.68*a)
        glint=bulb(x+.37-.09*cos(T),y-.1-.48*b*bounce,
                   rad*(1.28-.39*bounce),rad*(.39+.28*bounce))
        body=.13+.31*cut(L,.48)+.15*cut(L,.78)+.19*edge
        f=body+.045*q+.405*c*glint
        return paint(f,'330f20 891029 cd3229 fc6132 ffc06d fff3c9',glint)
    if i==208:
        d=y+.5+.14*sin(x*(4+6*b)+T*1.3)+.47*P+.16*Q
        refl=band(d,.17*a,.04)*(.69+.31*sin(x*8-T*1.5))
        f=.09+.34*cut(L,.51)+.22*cut(L,.75)+.37*refl*c+.39*edge*sat(.5-y)
        return paint(f,'103456 11556c 238587 43c5a5 9cebb6 f8ffda',refl)
    if i==209:
        d=x+.43*y+.13*P
        left=band(d+.32*a-.56*b*sin(T+.5),.315)
        right=band(x-.25*y-.24*a-.5*b*cos(T)+.09*Q,.32)
        f=.36+.25*cut(L,.46)+.2*cut(L,.71)-.27*c*(left+right)+.18*edge
        return paint(f,'170f39 39216d 653794 ac518e f88982 ffddae')
    if i==210:
        r=hyp(x-.37*b*sin(T),y+.11*cos(2*T))+.13*Q-.035*p
        radius=.55*(.4+.6*a)
        inside=1-cut(r,radius)
        h=band(r-radius+.043,.037)
        f=.14+.25*cut(L,.49)+.16*cut(L,.75)-.17*inside+.31*c*h+.42*edge
        return paint(f,'7e2526 c85120 f18c2e ffc444 ffe57c fffde5',h)
    if i==211:
        # Half-Lambert field and broad, monotone directional shading.
        # Keep both discrete steps independent of local texture noise.
        light=sat(.69*lit+.135+.125*sin(y*1.8)-.148*sin(1.6*x))
        sh=cut(light,.638+.062*Q,.019)
        signed=hyp(x-1.15*b*(2*t-1),y-.23)-.68*a
        disc=1-cut(signed,0,.019)
        glint=smooth(.53,.89,edge)*(.2+.8*disc)
        moon=.07+.103*sh+(.317+.289*sh)*disc
        tone=moon+c*(.185*glint+.16*disc*edge)+.118*edge*disc+.057*(light-.5)+.025*Q+.024*P
        return sat(tone),'080f31 1c285c 395d96 6387ca 9acfff e0f4ff',.115*glint,sat(.25+.58*moon+.027*P),0.,.77
    if i==212:
        blush=bulb(abs(x)-.45,y+.12+.09*P,.33*a*(1+.21*sin(T)),.16*a)
        ink=stripe((x-.58*y+.07*Q)*8/(.28+.72*b),.11,.02)
        f=.345+.29*cut(L,.52)+.17*cut(L,.78)-.12*edge-.27*c*blush*(.63+.77*ink)
        return paint(f,'591935 a5284e f56165 ff9981 ffd1a5 fff3d8')

    # G02 / backlight, contours and specular bands
    if i<=220:
        r=hyp(x,y)
        e=sat(.83*edge+.47*smooth(.67,1.02,r))
        if i==213:
            sweep=.5+.5*cos(atan(y,x)-T*b+.55*Q)
            width=cut(e,.49-.24*a,.029)
            f=.035+.12*cut(L,.51)+.10*cut(L,.8)+.075*p
            f+=c*width*(.18+.52*sweep)+.15*band(L-.56,.024)
            return paint(f,'030923 121a56 2936bf 236cfb 46d7ff dcfaff',sweep*width)
        if i==214:
            banding=.55*L+.48*y+.095*P+.214*b*sin(T+x*2.8)
            z=frac(banding*(1+2.2*a))
            reflection=cut(cos(z*TAU),.03,.08)
            spec=band(z-.135,.035/(.4+.6*c),.015)
            f=.035+.12*q+.20*L+.37*reflection+.39*spec+.21*e
            return paint(f,'080e24 2a344a 697b87 b8c4cb e5fbff ffffff',spec)
        if i==215:
            w=.027*b
            k=.55+.45*sin(T*c+2*x-.9*y)
            d=e-.45+.05*P+.025*Q
            pair=maxi(band(d,w),band(d+(.055+.22*k)*a,w))
            f=.135+.31*cut(L,.53)+.107*cut(L,.76)+.48*pair
            return paint(f,'491332 812743 b54765 eb8d7a f6bd6d fff3a6',pair)
        if i==216:
            angle=atan(y,x)
            comb=.5+.5*cos(angle*floor(34+61*b)+9*p+2*q)
            tip=cut(e+(.12*comb+.07*q)*a,.385,.042)
            flick=.5+.5*cos(26*e-2*T+3*P)
            f=.06+.225*cut(L,.51)+.14*cut(L,.72)+.12*P+.48*c*tip*(.5+.5*flick)
            return paint(f,'130c2e 401348 892951 bd4763 e68471 ffc693',tip*flick)
        if i==217:
            d=hyp(x+.205*a,y-.15+.08*P)
            h=.21*b*(.72+.41*sin(T))
            moon=(1-cut(d,.69))*cut(hyp(x+.205*a-h,y-.11+.07*P),.66)
            f=.069+.18*cut(L,.57)+.14*e+.083*q+.558*c*moon
            return paint(f,'141232 2e275d 485294 5c98c4 a0d3e5 fdfde3',moon)
        if i==218:
            z=atan(y,x)*floor(7+18*a)/TAU-t*c*3+.18*Q
            seg=stripe(z,.29*b,.029)
            d=e-.33-.05*p
            trail=band(d,.056,.019)*seg
            f=.05+.10*cut(L,.53)+.09*cut(L,.8)+.65*trail+.23*band(d,.14,.09)*seg
            return paint(f,'100f30 302068 7020cf dd27e7 ff6fbe fff7f7',trail)
        if i==219:
            dx=x+.31-.316*c*cos(T)+.028*P
            dy=y-.43+.22*c*sin(T)+.044*Q
            lobe=bulb(dx+.37*dy,dy,.215*a,.126)
            glint=bulb(dx-.295*b,dy+.163*b,.084,.059)
            f=.16+.27*cut(L,.4)+.18*cut(L,.68)+.16*e+.39*maxi(lobe,glint)
            return paint(f,'5b3640 96544c cb8257 f2ac78 ffe6b2 fffff2',maxi(lobe,glint))
        if i==220:
            facet=cut(p,.88-.38*a,.07)
            light=cut(e+.44*q+.245*sin(T-2*x),.78-.32*c,.04)
            f=.105+.17*cut(L,.45)+.11*cut(L,.74)+.27*b*Q+.19*e+.19*facet+.38*facet*light
            return paint(f,'180d37 40176d 672fba 996ae2 cd90ff f7e4ff',facet*light)

    # G03 / moving gobo projections
    if i==221:
        line=(y+.365*c*x+.055*Q+.036*P)*3/(.25+.75*a)
        openw=.25+.145*sin(T+.22*y)+.122*(b-1)
        light=stripe(line,openw,.025)
        return paint(.067+.19*L+(.39+.16*cut(L,.58))*light+.14*edge,
                     '231941 423065 8d4e60 f47852 ffb35a ffe1a1',light)
    if i==222:
        sway=b*.43*sin(T+4*y)
        canopy=.31*sin(6*x/(a+.18)+sway+3*y)+.09*cos(9*y+2*x+sway)
        hole=cut(.54*p+.46*q+canopy,.60,.045)*cut(q+.20*P,.355,.05)
        f=.085+.19*cut(L,.39)+.17*cut(L,.67)+.47*hole*c+.10*edge
        return paint(f,'0b2a3d 155049 327054 8db353 dcd85a fff2bb',hole)
    if i==223:
        angle=T*c
        u=.67*b*cos(angle)
        v=.286*sin(angle)
        one=bulb(x-u+.08*P,y-v,.61*a,.77*a)
        two=bulb(x+u+.11*Q,y+v,.63,.7)
        f=.045+.21*L+.14*edge+.31*one+.235*two+.17*one*two
        return paint(f,'101130 3a245c 733da7 cf5485 ff9962 fff0b2',one*two)
    if i==224:
        u=x-.33*y+c*1.51*t+.066*P
        v=y+.16*x+.12*Q
        shadow=maxi(stripe(u/(.53*a+.23),.061*b,.012),stripe(v,.057*b,.01))
        light=(1-shadow)*cut(q+.28*cos(2*u-2*v),.27,.11)
        f=.08+.155*cut(L,.48)+.105*cut(L,.72)+.52*light+.10*edge
        return paint(f,'3c2149 53315d 9c4b5d d37858 ffad60 ffe3a1',light)
    if i==225:
        curve=b*(.22*sin(4*x-T)+.27*Q)
        caustic=band(frac(y*(1.35+1.7*a)+curve+.48*p+.565*t),.097,.057)
        f=.05+.17*cut(L,.42)+.143*cut(L,.7)+.15*edge+c*(.29*p+.23*caustic+.18*p*caustic)
        return paint(f,'0d295f 0b5989 007dab 12c1cf 79edd7 ecffcc',caustic)
    if i==226:
        r=hyp(x-.29*b*cos(T),y-.21*b*sin(T))
        ring=band(r-.57-.189*c*sin(T+.4)-.072*Q,.091*a,.016)
        f=.035+.22*L+.16*edge+.084*p+ring*(.38+.28*cut(L,.54))
        return paint(f,'0e0d28 2a2164 5131af 634bf4 7de6ff e9ffff',ring)
    if i==227:
        top=y+.3*(a-1)+.28*P+.056*Q
        sun=0
        for j in range(3):
            period=4+j*2.13
            arch=abs(cos(x*period-T*c*(.31+j*.13)))
            sun+=cut(top,.37*b*(j-1)+.29*arch-.19,.024)
        f=.058+.20*L+.19*sun+.13*edge
        return paint(f,'211e50 533868 9e4d71 df796b f6a161 ffd99e',.24*sun)
    if i==228:
        ang=atan(y+.42,x)
        z=ang*floor(5+8*a)/TAU-c*t*1.5+.14*P
        flag=stripe(z,.262*b)
        f=.088+.154*cut(L,.59)+.13*edge+.362*flag+.15*q+.147*cut(y+.34*x,.2)
        return paint(f,'111644 333293 8045cb ec5484 f9a269 fff49b',flag)

    # G04 / faceted and iridescent styles
    if i==229:
        size=.32*a+.08
        u,v=x/size,y/size
        face=cut(frac(u)+frac(v)*b,0,.018)
        shift=grain(u,v)
        pulse=.5+.5*cos(T*c+TAU*shift)
        f=.071+.22*L+.08*edge+.22*q+.13*p+.30*abs(face-pulse)
        return paint(f,'1c1443 3d2584 743dda e16aaf ffa95b fff0aa',pulse*face)
    if i==230:
        z=atan(y,x)*floor(3+5*a)/TAU
        mirrored=abs(frac(z))
        r=hyp(x,y)
        petal=cos(15*mirrored+b*sin(T+4*r)+2*P)
        s=cut(r,.27*c+.13*sin(T)+.095*petal)
        facets=cos(17*r+2.9*petal-1.2*T)
        f=.21+.207*L+.09*edge+.125*q+.17*petal+.17*facets+.16*s
        return paint(f,'121240 322077 4458d3 3bcbd1 86e4bd fff0a5',1-s)
    if i==231:
        u,v=tilt(.464*b)
        row=floor(v*2.3)
        qx=frac(u*3.5+.5*row)
        qy=frac(v*2.3)
        radius=hyp(qx*(1+.5*qy),qy+.04*P)
        reflection=.12*c*sin(T+v*5+.63*q)
        f=.1+.2*L+.17*edge+.15*Q+reflection
        f+=.30*(1-cut(radius,.397*a))+.33*band(radius-.24*a,.033,.02)-.28*band(radius,.134*a)
        return paint(f,'0a1634 193e64 00746f 2bc499 bfcb57 ffd064')
    if i==232:
        u=(.58*L+.43*edge*b+.19*p+.067*q)*3.16/(.25+.75*a)-t*c
        color=.5+.5*cos(TAU*u)
        f=.047+.15*L+.65*color+.113*cut(q,.48)
        return paint(f,'34116d 2256b1 2cdacc 73f492 f7b367 ff82c2 c29eff',color*.47)
    if i==233:
        u=floor(x*(4+6*a))
        v=floor(y*(4+6*a))
        sparkle=grain(u,v)
        light=cut(cos((u+v*.3)*.55-T*b*1.4+1.86*sparkle),.96-.32*c,.04)
        f=.064+.23*L+.12*edge+.11*q+.10*p+.14*sparkle+.34*light
        return paint(f,'091733 262360 4565b2 15b3c7 e6a5e2 fff4ec',light)
    if i==234:
        u=frac((x+y)*2.7*a)
        v=frac((y-x)*2.7*a)
        inside=1-cut(maxi(abs(u),abs(v)),.475-.18*b)
        side=cut(abs(u)-abs(v),0)
        litface=cut(u+v,.01)
        flash=band(y-.53*c*sin(T)+.3*x+.063*P,.121,.031)
        f=.058+.24*L+.08*edge+.07*q+lerp(.19*side+.24*litface,.341+.24*flash,inside)+.11*flash
        return paint(f,'35143a 861e54 cd4873 ec718c ffa581 fff3cd',flash*inside)
    if i==235:
        n=floor(8/(a+.25))+1
        stairs=floor(sat(.88*L+.26*P+.072*q)*n)/n
        swap=band(x+.46*y+.28*Q-.93*sin(T*c),.381*b,.018)
        f=.088+.76*lerp(stairs,1-stairs,swap)+.14*edge
        return paint(f,'19203c 2b3964 2789a2 68d9c0 efd782 ff875e')
    if i==236:
        u=fract((x+.24*y+.038*Q+.09*P)*4/(.3+.7*a)-t*c)
        edgecut=.26+.18*(b-1)
        prism=mini(u/edgecut,(1-u)/(1-edgecut))
        f=.029+.24*L+.145*edge+.58*prism+.116*Q
        return paint(f,'181542 3f388e 37b5ec 32dbc4 f3d572 f96569 d175ed',prism*.4)

    # H01 / pen and etching. The paper varies with illumination; ink density
    # is modulated separately, preserving the dark edge at every pen angle.
    if 237<=i<=268:
        paper=.708+.237*L+.087*P-.18*edge
        shade=1-L
        def print_on(mark,palette,pressure=1):
            f=lerp(paper,.053+.041*q,sat(mark*pressure+.48*cut(edge,.58,.064)))
            return paint(f,palette)
    if i==237:
        z=(y+.31*x+.046*sin(4*x)+c*(.043*Q+.009*sin(14*x+T)))*13.3/(.33+.67*a)
        pen=stripe(z,(.05+.205*shade)*b,.031)
        seam=band(L-.56-.03*sin(T+6*x),.024*b,.012)
        return print_on(maxi(pen,seam),'161823 282637 51546a 8f947f d6cba7 f9edca')
    if i==238:
        u,v=tilt(.425+.68*b)
        pitch=13.7*a
        cut1=stripe((x+.4*y+.026*Q)*pitch,.07+.12*shade)
        cut2=stripe((v+.014*p)*pitch*.87,.061+.127*shade)
        etch=1-cut(L,.67+.133*sin(T+3*u),.064)
        return print_on(maxi(cut1,c*cut2*etch),'2a1c1b 4f2820 8f4429 bc6d42 e7ad66 ffdca7')
    if i==239:
        step=18/(.2+.8*a)
        u,v=x*step,y*step
        g=grain(u,v)-.5
        h=grain(v,u+47)-.5
        r=hyp(frac(u)-.37*c*g,frac(v)-.37*c*h)
        pulse=.81+.22*sin(T+4*x-3*y)
        rad=(.1+.354*shade+.068*P+.077*Q)*b*pulse
        return print_on(1-cut(r,rad,.036),'14151b 2a292a 615756 9f9689 d6cfc3 f7f5ec')
    if i==240:
        cx=.38*b*sin(T)
        r=hyp(x-cx,y-.27*b*cos(T))+.084*P+.022*Q
        line=stripe(13*r/(.17+.83*a),(.057+.234*shade)*c)
        return print_on(line,'15182c 21304b 3c5779 96a6af cccbd1 f7ede2')
    if i==241:
        u,v=tilt(-.58)
        shaft=stripe(v*3.2+.165*P,.317*a*(.81+.25*sin(5*u-c*T)))
        split=cut(.59*p+.41*q+.12*sin(v*208+.91*u),.84-.20*b,.05)
        lift=cut(u+.49*sin(v*9)+.39*Q,.66*sin(T*c),.51)
        mark=shaft*(1-.9*split)*sat(.81+.41*shade-.54*lift)
        return print_on(mark,'161f20 233435 345153 68847c cdc9ae f6dfbe')
    if i==242:
        r=frac((L+.139*P+.056*Q+.044*sin(T+x*4))*floor(2.5+3*a))
        pen=band(r,.05,.018)
        bleed=band(r,.21*b,.125)*(.42+.174*sin(T+8*p))*c
        return print_on(pen+bleed,'001f39 023d5d 126d8b 59a6ac a9d7c8 f3f0d1')
    if i==243:
        comb=abs(frac((x+.28*y)*floor(7+19*a)+.097*Q))
        h=.23*(comb*2-.5)*b+.093*P
        teeth=1-cut(L+.03*y,.535+.097*sin(T+6*x)+h,.012)
        return print_on(teeth,'110d1a 28122a 5e1b39 a43840 ea654b ffe59d',c)
    if i==244:
        k=4.7*a
        u=x+b*(.31*x*y*y+.078*P)
        v=y+.25*y*x*x+.118*sin(T+x*3)+.105*Q
        meridian=stripe(u*k,.042,.018)
        parallel=stripe(v*k,.044*c,.017)
        aux=maxi(stripe(u*k*4,.037),stripe(v*k*4,.035))
        return print_on(maxi(meridian,parallel)+.315*aux+.21*shade,
                        'f3f6e8 a2d4e9 61bbd0 268dbe 2262a3 123870')

    # H02 / wash, pastels and broad marks
    if i==245:
        r=hyp(x+.14,y-.05)+.55*P+.36*Q
        d=r-a*(.17+.94*t*c)
        water=(1-cut(d,0,.037))*(.74+.47*P-.22*L)
        pool=band(d+.024,.05*b,.025)
        f=paper-water*.77-pool*.235
        return paint(f,'152040 1c406d 26609d 5d9ec8 accddd f1ead4')
    if i==246:
        z=(y+.076*x+.065*Q)*18*a
        tip=x+.74*b*P+.48*b*Q-.75*sin(2*y+1.4)
        spread=1-cut(tip,t*c*2.79-1.38,.07)
        gaps=stripe(z+.18*P,.162,.041)*cut(p,.41,.043)
        mark=spread*(.87-.51*gaps+.46*P)*(.61+.56*shade)
        return print_on(mark,'723322 923f22 ae5f2f da8f42 f2c877 fdf0cc')
    if i==247:
        # Pigment lives in soft, radially shaped grains. Site IDs modulate
        # the grains only. The compacted area is a separate continuous wash.
        fine=mods['grain']-.5
        fibre=mods['fibre']-.5
        radial=mods['radius']
        dust=(1-smooth(.054,.29+.062*q,radial))*(.56+.44*q)
        light=sat(.69*lit+.135+.125*sin(y*1.8)-.148*sin(1.6*x)+.12*P)
        d=hyp(x-.71*sin(T),y-.33*cos(T))+.19*P+.072*fibre
        rub=1-cut(d,.47*b,.107)
        loose=.137+.428*dust-.59*fine+.12*fibre+.081*P
        pressed=.544+.099*P-.058*fibre-.041*fine
        mask=lerp(loose,pressed,rub)
        pigment=sat(mask*c*(1.12-.36*light)+.32*smooth(.39,.79,edge))
        tone=sat(.797+.135*light-.105*edge+.082*P-.858*pigment)
        return tone,'632152 9b4168 cb6a78 ee978b f9c3a2 ffe6c6',0.,sat(.18+.64*tone+.078*dust*(1-rub)),0.,.77
    if i==248:
        diagonal=y-.39*x+.43*P+.142*Q
        front=diagonal+1.24-t*c*2.5
        pad1=1-cut(front,0,.19)
        pad2=1-cut(front,-.27*a,.16)
        pad3=1-cut(front,-.58*a,.14)
        f=paper-(.305*pad1+.19*pad2+.32*pad3)*b*(.44+.71*shade)
        return paint(f,'113744 11595c 218479 65ac8e adc996 f7edc6')
    if i==249:
        u,v=tilt(.89*b)
        row=floor(v*7.8)
        slide=sin(row*3.03+T)*c*.34
        X=2.7*u/(.23+.77*a)+slide
        key=grain(X,v*7.8)
        edgecut=frac(X)+frac(v*7.8)*(.22*key+.029)
        hi=band(edgecut-.245,.097,.028)
        f=.054+.28*L+.29*key+.16*q+.092*p+.22*hi
        f-=.141*cut(abs(frac(v*7.8)),.425,.032)
        return paint(f,'1e1a35 2f3d6b 338794 e6a157 e65c34 fce7a8',0,hi)
    if i==250:
        u,v=x*a*4.63,y*a*4.63
        dx,dy=abs(frac(u)),abs(frac(v))
        crystal=maxi(maxi(dx,dy),.675*(dx+dy))
        radius=b*(.158+.15*t+.081*sin(T*.5+5*grain(u,v)))
        d=crystal+.092*P+.034*Q-radius
        bleach=(1-cut(d,0,.039))*c
        f=.082+.41*L+.17*q+.457*bleach-.15*band(d,.05,.025)-.17*edge
        return paint(f,'160f38 311956 4a2b87 6357ab 98a0d4 f1e6ee')
    if i==251:
        u,v=x*7.7,y*13
        row=floor(v)
        dx=frac(u+.5*row)
        dy=frac(v)-dx*.58*b*(2*fract(.5*row)-1)
        lentil=abs(dy)+dx*dx*1.28/(.26+.74*a)
        dab=1-cut(lentil,.32*(.6+.4*c),.026)
        blink=cut(cos(7.61*grain(u+.5*row,v)+T),.8-.7*c,.15)
        f=.13+.47*L-.155*edge+.13*P+.085*Q+(.13+.23*blink)*dab
        return paint(f,'481d33 822a39 c85239 e89156 f5ce84 fef7d9')
    if i==252:
        smudge=band(y-.49*c*sin(3*x+T)+.232*P-.124*Q,.174*b,.062)
        chalk=stripe((y-.182*x+.11*Q)*17*a,.27,.128)
        soot=sat(.23+.45*shade+.264*chalk+.19*p+.043*Q)
        return print_on(soot*(1-.927*smudge),'121419 28272c 4c4b52 807f7c b8b5a9 e9e3ce')

    # H03 / cut blocks, intaglio and screens
    if i==253:
        u,v=tilt(-.36)
        gouge=stripe((v+.16*u*u+.019*P)*11/(.32+.68*a),.29*b*L+.014)
        chips=cut(.58*q+.42*p,.91-.28*c+.21*cos(T+3*u),.04)
        score=gouge*cut(L+.35*q,.54,.068)
        f=.047+.163*L-.093*edge+.71*score+.4*chips
        return paint(f,'131211 23231d 544e41 9f9176 e4d4aa fff1d7')
    if i==254:
        u,v=tilt(.553)
        r=hyp(frac(u*14*a),frac(v*14*a))
        squeeze=.5+.5*cos(4.76*u-T*c*1.26+.46*q)
        w=.076+.45*shade+.067*P+.138*b*squeeze
        return print_on(1-cut(r,w,.027),'15132a 20295a 354974 708499 b9b69b f4d894')
    if i==255:
        u,v=tilt(.79*c)
        grit=grain(x*46/(.22+.78*a),y*46/(.22+.78*a))
        roller=1-cut(u+.38*P,2*t-1,.156)
        wax=cut(.24*grit+.36*p+.4*q,.46,.083)
        print1=cut(L,.494+.151*P)
        f=.15+.41*print1+.25*L-.15*edge+roller*(.18-.33*wax)+.204*b*(grit-.5)
        return paint(f,'272340 3e3851 b43d39 e26843 f4ae68 ffe8ba')
    if i==256:
        u=x-.61*t*c
        v=y+.104*P+.14*b*sin(u*4.8+y*2.35)
        wave=v+.132*b*cos(u*8.3+v*6+4*Q+T*c)
        tint=stripe(wave*2.7/(.36+.64*a),.249)
        relief=stripe(wave*8.1/(.36+.64*a),.087)
        f=.054+.3*L+.275*tint+.292*relief+.162*q+.121*edge
        return paint(f,'101e3d 123567 215c97 2787a4 7cb9bd f8e5c5')
    if i==257:
        theta=atan(y,x)*floor(3+6*a)
        r=hyp(x,y)
        flower=r+.108*cos(theta+sin(T)*c)+.019*P
        twin=r+.112*cos(theta-.85*cos(T)*c)+.013*Q
        lines=maxi(stripe(flower*12.3*b,.114),stripe(twin*13.1*b,.104))
        ringcut=band(r-.69,.039)*cut(p,.55,.08)
        return print_on(maxi(lines,ringcut),'153832 16574e 3b7964 74aa83 b2c997 e9e6be',.71+.28*shade)
    if i==258:
        k=8.25/(.28+.72*a)
        u,v=x*k+.5*floor(y*k),y*k
        box=maxi(abs(frac(u)),abs(frac(v)))
        hole=1-cut(box,.372*b,.022)
        spread=1-cut(floor(u)/k+.38*P+.17*Q,2.8*t*c-1.4,.216)
        return print_on(hole*(.16+.68*spread+.24*shade),'081c38 17405c 2a7878 6fb28f eeba68 ffd39d')
    if i==259:
        r=maxi(abs(x),abs(y))
        s=mini(abs(x),abs(y))
        lozenge=abs(frac(s*7.5/(.25+.75*a)))+abs(r-.76)*3.8
        frame=maxi(band(r-.605,.018*b,.009),band(r-.91,.026*b))
        motif=1-cut(lozenge,.39,.021)
        roller=cut(sin(4*y-T),-.5,.43)
        mark=maxi(frame,motif)*(.53+.47*roller)*c
        spot=(1-cut(r,.54))*cut(shade+.15*P+.133*Q,.35,.064)
        return print_on(maxi(mark,.77*spot),'331823 672333 9c3830 cf683a eab568 fcedbb')
    if i==260:
        u,v=tilt(.77*c*sin(T))
        zig=v+.139*b*abs(frac(u*4.33))+.033*P
        engraving=stripe(zig*12/(.32+.68*a),.067+.32*shade+.058*Q)
        return print_on(engraving,'241616 522b24 91502d b67944 dbb06a fae4ab')

    # H04 / cut paper, layered silhouettes and textiles
    if i==261:
        n=floor(3+4*a)
        h=y+b*(.278*P+.043*Q)+.163*c*sin(4*x+T)
        z=(.5+.39*h)*n
        core=1-cut(fract(z),.115,.042)
        f=.173+.258*L+.452*floor(z)/n+.27*core-.13*edge
        return paint(f,'142441 244570 4e819e 9ecabf eba979 fff4d6',0,core)
    if i==262:
        period=.31*(.25+.75*a)*(.97+.4*sin(T*c))
        side=frac((x+.051*P)/period)
        facet=cut(side,0,.011)
        f=.18+.28*L+.339*b*(facet-.37)+.29*abs(side)+.095*Q-.095*edge
        return paint(f,'301339 632260 ac4279 d94c62 f28c50 fcd983',0,abs(side)*2)
    if i==263:
        ribs=stripe((x+.018*Q)*7/(.26+.74*a),.055,.024)
        crossbar=stripe((y+.014*P)*2.5,.062*b,.012)
        filament=hyp(x-.52*c*cos(T),y-.38*c*sin(1.7*T))
        glow=1-smooth(.11,1.21,filament)
        f=.293+.23*L+.446*glow-.348*ribs-.29*crossbar+.107*P+.068*Q-.131*edge
        return paint(f,'240d22 67272a c3411f f37927 ffbe48 fff7a8',glow)
    if i==264:
        # Continuous distance and fixed centre ID come from one 2D Voronoi lattice.
        from core import node,F
        opts={'Vector':vec(x,y),'Scale':4.66,'Randomness':.84}
        corners=node('ShaderNodeTexVoronoi',opts,feature='F1',voronoi_dimensions='2D')
        cells=node('ShaderNodeTexVoronoi',opts,feature='DISTANCE_TO_EDGE',voronoi_dimensions='2D')
        key=hashv(corners.outputs['Position'])
        gap=F(cells.outputs[0])-.054*a-.043*b*P
        face=cut(gap,0,.014)
        seat=cut(1.35*t*c,.81*key+.06,.065)
        tile=.133+.37*key+.105*q+.24*L+.172*seat
        f=.057+face*tile+.174*band(gap-.018,.017,.012)-.076*edge
        return paint(f,'171937 343e66 317674 63b6af ef934a fbe7a9',0,face*(.2+.65*seat))
    if i==265:
        z=T*c
        mask=0
        for j in range(3):
            ang=z+j*TAU/3
            d=.319*b*(1+.38*cos(z*2))
            mask+=bulb(x-d*cos(ang)+.083*P,y-d*sin(ang)+.059*Q,.505*a,.505*a)
        f=.659+.246*L-.203*mask-.111*edge+.086*Q
        return paint(f,'1d1339 312779 9f4493 dc6558 f0a74f fbe8b0')
    if i==266:
        u,v=x*2.5/(.32+.68*a),y*4/(.32+.68*a)
        row=floor(v)
        curve=abs(frac(u+.5*row))
        z=fract(v-.565+1.27*curve*curve+.075*P)
        light=cut(cos(row*.93+T*c*1.6+.62*Q),.27,.047)
        border=band(z-.146,.086*b,.022)
        f=.132+.265*L+.187*q+.138*z+border*(.46*light-.18)+.082*edge
        return paint(f,'112634 134857 157983 30bba1 e7c868 fff7ce',border*light,z)
    if i==267:
        u,v=tilt(.66*b)
        step=4/(.15+.85*a)
        U,V=u*step,v*step
        warp=band(frac(U),.433,.029)
        weft=band(frac(V),.433,.029)
        pick=2*fract(.5*(floor(U)+floor(V)))
        cross=warp*(1-weft*(1-pick))
        pattern=stripe(4*U+3*V-1.6*t+.24*Q,.151)
        f=.036+.154*L+.26*maxi(warp,weft)+.284*cross+.16*c*pattern+.075*P-.099*edge
        return paint(f,'231932 513456 983a4e 216976 65b4ab f8d797',0,.37*warp+.42*weft)
    if i==268:
        spin=floor(4+4*a)*atan(y,x)
        r=hyp(x,y)
        outer=.61*b+.164*cos(spin+T*.96)+.12*c*sin(T)+.031*P
        inner=.34*b+.127*cos(spin-T*1.37)+.083*c*cos(T)+.037*Q
        f=.071+.212*L+.278*(1-cut(r,outer))+.271*(1-cut(r,inner))
        f+=.156*band(r-outer,.031)+.133*band(r-inner,.029)+.092*edge
        return paint(f,'180f37 533080 974c9c da465d ff9967 ffe8b2')
    raise ValueError(f'NPR preset outside 205-268: {i}')
