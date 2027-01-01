"""Blender 5.2 - construct node graphs in an empty background instance."""
import bpy,json,math,sys
from pathlib import Path
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
OUT=ROOT/'NoiseLab'
CAT=json.loads((SRC/'catalog.json').read_text(encoding='utf8'))
TAU=math.tau
T=None
def use(tree):
    global T
    T=tree
def socket(x):
    return x.s if isinstance(x,F) else x
def setin(s,v):
    v=socket(v)
    if isinstance(v,bpy.types.NodeSocket):T.links.new(v,s)
    else:s.default_value=v
def node(typ,ins=None,lab='',**kw):
    n=T.nodes.new(typ)
    for k,v in kw.items():setattr(n,k,v)
    if lab:n.label=lab
    if ins:
        for k,v in ins.items():setin(n.inputs[k],v)
    return n
def inp(name,default=None,lo=-1000,hi=1000,hint='',typ='NodeSocketFloat',way='INPUT'):
    s=T.interface.new_socket(name=name,in_out=way,socket_type=typ)
    if default is not None:
        s.default_value=default
        if hasattr(s,'min_value'):s.min_value=lo;s.max_value=hi
    s.description=hint
    return s
def outp(name,typ='NodeSocketFloat',hint=''):return inp(name,typ=typ,way='OUTPUT',hint=hint)
def layout(tree=None):
    tree=tree or T
    levels={}; heights={};backs={}
    for n in tree.nodes:backs[n]=[]
    for link in tree.links:
        if link.is_valid:backs[link.to_node].append(link.from_node)
    def level(n):
        if n not in levels:
            levels[n]=0;levels[n]=max((level(h)+1 for h in backs[n]),default=0)
        return levels[n]
    for n in tree.nodes:level(n)
    for n in tree.nodes:
        k=levels[n];y=heights.get(k,0)
        if n.type in {'MATH','VECT_MATH','COMBXYZ','SEPXYZ'}:
            n.hide=True;n.width=145
        if n.type in {'GROUP','GROUP_INPUT','GROUP_OUTPUT'}:n.width=218
        n.location=(k*274,-y)
        ht=72 if n.hide else max(280,174+26*sum(i.enabled and not i.hide for i in list(n.inputs)+list(n.outputs)))
        if n.type=='BSDF_PRINCIPLED':ht=770
        if n.type=='VALTORGB':ht=340
        heights[k]=y+ht
        n.select=False
    for n in tree.nodes:
        n.location.y+=heights[levels[n]]*.5
        n.location.x-=max(levels.values())*137
class F:
    def __init__(self,s):self.s=s
    def __add__(self,b):return op('ADD',self,b)
    __radd__=__add__
    def __sub__(self,b):return op('SUBTRACT',self,b)
    def __rsub__(self,b):return op('SUBTRACT',b,self)
    def __mul__(self,b):return op('MULTIPLY',self,b)
    __rmul__=__mul__
    def __truediv__(self,b):return op('DIVIDE',self,b)
    def __rtruediv__(self,b):return op('DIVIDE',b,self)
    def __pow__(self,b):return op('POWER',self,b)
    def __abs__(self):return op('ABSOLUTE',self)
    def __neg__(self):return self*(-1)
    def __gt__(self,b):return op('GREATER_THAN',self,b)
    def __lt__(self,b):return op('LESS_THAN',self,b)
def op(name,*args):return F(node('ShaderNodeMath',dict(enumerate(args)),operation=name).outputs[0])
def sin(a):return op('SINE',a)
def cos(a):return op('COSINE',a)
def sqrt(a):return op('SQRT',a)
def fract(a):return op('FRACT',a)
def floor(a):return op('FLOOR',a)
def atan(y,x):return op('ARCTAN2',y,x)
def maxi(a,b):return op('MAXIMUM',a,b)
def mini(a,b):return op('MINIMUM',a,b)
def sat(a):return F(node('ShaderNodeClamp',{0:a}).outputs[0])
def lerp(a,b,t):return a+(b-a)*t
def smooth(a,b,x):
    n=node('ShaderNodeMapRange',{0:x,1:a,2:b,3:0,4:1},interpolation_type='SMOOTHSTEP',clamp=True)
    return F(n.outputs[0])
def hyp(a,b):return sqrt(a*a+b*b)
def vec(x,y,z=0):return node('ShaderNodeCombineXYZ',{0:x,1:y,2:z}).outputs[0]
def sep(v):return tuple(F(s) for s in node('ShaderNodeSeparateXYZ',{0:v}).outputs)
def vo(opn,*args):
    n=node('ShaderNodeVectorMath',dict(enumerate(args)),operation=opn)
    return F(n.outputs['Value']) if opn in {'DOT_PRODUCT','LENGTH','DISTANCE'} else n.outputs['Vector']
def vs(v,k):return node('ShaderNodeVectorMath',{0:v,'Scale':k},operation='SCALE').outputs[0]
def plus(a,b):return vo('ADD',a,b)
def shift(a,x,y,z=0):return plus(a,vec(x,y,z))
def noise(pos,k=3,detail=3,rough=.55,w=None):
    n=node('ShaderNodeTexNoise',{'Vector':pos,'Scale':k,'Detail':detail,'Roughness':rough},noise_dimensions='3D' if w is None else '4D')
    if w is not None:setin(n.inputs['W'],w)
    return F(n.outputs[0]),n.outputs[1]
def no(x,y,k=3,d=3,w=None):return noise(vec(x,y),k,d,.55,w)[0]
def hashv(p):return F(node('ShaderNodeTexWhiteNoise',{'Vector':p},noise_dimensions='3D').outputs[0])
def tag(f,label):
    n=socket(f).node;n.label=label;n.use_custom_color=True;n.color=(.16,.32,.35)
    return f
# Index 1..16. Extra controls listed after the common coordinate, scale, seed, time.
SPECS=[
[('层数',5,0,12),('粗糙度',.57,0,1),('间隙度',2,.1,5)],
[('扭曲幅度',.85,0,5),('扭曲尺度',1.7,.01,40),('细节',4,0,12)],
[('中心值',.5,0,1),('宽度',.095,.001,1),('锐度',2,.05,12)],
[('随机度',.92,0,1),('边宽',.16,.001,1),('圆角',.02,0,.4)],
[('方向',.55,-6.284,6.284),('频率',2,.01,12),('各向异性',.86,0,1)],
[('采样步长',.028,.0001,.4),('流速',.57,0,4),('细节',2,0,9)],
[('起始相位',.35,-100,100),('演化速度',.65,-20,20),('层数',5,0,12)],
[('级数',5,2,64),('格距',.048,.0001,2),('过渡宽度',.11,.0001,1)],
[('周期',5,.01,300),('半径',.82,.001,20),('相位',0,-10,10)],
[('拉伸比',6,.01,100),('纹理轴向',.37,-6.29,6.29),('起伏',.09,0,2)],
[('侵蚀量',.48,0,1),('缺口尺度',4,.01,48),('破碎度',.36,0,1)],
[('密度',.72,0,1),('触发间隔',2,.01,40),('寿命',1.1,.01,20),('点径',.23,.001,1)],
[('波距',.64,.001,10),('相位',0,-10,10),('锐度',2,.01,20),('扰动',.62,0,5)],
[('瓣数',8,1,80),('径向速度',.28,-10,10),('卷绕',1,-20,20),('中心 X',0,-10,10),('中心 Y',0,-10,10)],
[('块宽',.52,.001,5),('块高',.45,.001,5),('间隙',.045,0,.5)],
[('参考轴角',.85,-6.29,6.29),('阈值',0,-3,3),('边缘过渡',.36,.001,5),('坡度权重',.28,0,1)]
]
SCALES=[3,4,3,5,5,2,3,3,3,6,2,6,3,2,3,2]
AUX=['细节分量','偏移幅度','原始场','单元随机值','相位','速度大小','细节分量','原灰度','循环相位','横向距离','缺口','散点编号','周期位置','半径','单元编号','方向导数']
def name(i,geo=False):return ('GN' if geo else 'SN')+f' {i:02d}  '+CAT['modules'][i-1][1]+'  ·  '+CAT['modules'][i-1][2]
def kernel(i,geo):
    t=bpy.data.node_groups.new(name(i,geo),'GeometryNodeTree' if geo else 'ShaderNodeTree');use(t)
    t.use_fake_user=True
    info=CAT['modules'][i-1]
    t.description=info[3]+' 输入物体坐标，时间以秒计。'
    inp('坐标',(0,0,0),-100000,100000,'局部位置或贴图坐标','NodeSocketVector')
    inp('尺度',SCALES[i-1],.001,200,'数值越大，纹理越细')
    inp('种子',0,-1000,1000,'固定随机偏移')
    inp('时间',0,-10000,10000,'单位为秒。静态组保留统一接口。')
    for p in SPECS[i-1]:inp(*p)
    outp('因子',hint='主遮罩，0 到 1');outp('向量','NodeSocketVector','供后续采样或位移');outp(AUX[i-1]);outp('颜色','NodeSocketColor')
    g=node('NodeGroupInput',lab='坐标 / 种子 / 控制')
    orig=g.outputs[0];k,seed,tm,*pr=[F(a) for a in list(g.outputs)[1:-1]]
    off=vec(seed*5.381,seed*11.813,seed*(-3.711))
    p=plus(vs(orig,k),off); x,y,z=sep(p)
    v=p;color=None
    if i==1:
        a,b,c=pr;m,color=noise(p,1,a,b);setin(m.s.node.inputs['Lacunarity'],c)
        aux=abs(m-.5)*2
    elif i==2:
        a,b,c=pr
        u=vo('SUBTRACT',noise(plus(orig,off),b,c)[1],(.5,.5,.5))
        v=tag(plus(orig,vs(u,a)),'扭曲坐标')
        m,color=noise(plus(vs(v,k),off),1,c);aux=vo('LENGTH',u)
    elif i==3:
        a,b,c=pr;aux,color=noise(p,1,5)
        m=sat(1-abs(aux-a)/b)**c
    elif i==4:
        a,b,c=pr
        def vor(feat):return node('ShaderNodeTexVoronoi',{'Vector':p,'Scale':1,'Randomness':a},feature=feat,voronoi_dimensions='3D')
        one=vor('F1');two=vor('F2');d=F(two.outputs[0])-F(one.outputs[0]);m=1-smooth(c,c+b,d)
        color=one.outputs['Color'];v=one.outputs['Position'];aux=hashv(v)
    elif i==5:
        a,b,c=pr;gabor=node('ShaderNodeTexGabor',{0:p,1:1,2:b,3:c,4:a},gabor_type='2D')
        m=F(gabor.outputs[0]);aux=F(gabor.outputs[1]);v=vec(cos(a),sin(a))
    elif i==6:
        a,b,c=pr
        def f(u,w):return noise(shift(p,u,w),1,c)[0]
        dx=(f(a,0)-f(-a,0))/(2*a);dy=(f(0,a)-f(0,-a))/(2*a)
        v=tag(vs(vec(dy,-dx),b),'二维旋度  (dy, -dx)')
        aux=vo('LENGTH',v);m=sat(aux*1.2)
    elif i==7:
        a,b,c=pr;m,color=noise(p,1,c,.56,a+b*tm);aux=abs(m-.5)*2
    elif i==8:
        a,b,c=pr;levels=maxi(1,floor(a)-1)
        v=vs(plus(vo('FLOOR',vs(p,1/b)),(.5,.5,.5)),b)
        aux=noise(v,1,4)[0];r=aux*levels
        m=(floor(r)+smooth(.5-.5*c,.5+.5*c,fract(r)))/levels
    elif i==9:
        a,b,c=pr;aux=fract(tm/a+c);theta=aux*TAU
        v=vec(x,y,cos(theta)*b)
        m,color=noise(v,1,4,.53,sin(theta)*b)
    elif i==10:
        a,b,c=pr;u=cos(b)*x+sin(b)*y;aux=cos(b)*y-sin(b)*x
        v=vec(u/a,aux+c*noise(orig,3,2)[0],z)
        m,color=noise(v,1,4)
    elif i==11:
        a,b,c=pr
        base=noise(p,1,4)[0];aux=noise(p,b,3)[0]
        m=smooth(a-.04,a+.04,base+(aux-.5)*c)
    elif i==12:
        a,b,c,r=pr
        cells=node('ShaderNodeTexVoronoi',{'Vector':p,'Scale':1},voronoi_dimensions='2D')
        v=cells.outputs['Position'];aux=hashv(v)
        age=fract(tm/b+hashv(shift(v,1,11)))*b
        m=(aux<a)*(1-smooth(.65*r,r,F(cells.outputs[0])))*(1-smooth(0,c,age))
        color=cells.outputs['Color']
    elif i==13:
        a,b,c,d=pr;aux=fract(x/a+b+d*(noise(p,1,3)[0]-.5))
        m=(.5+.5*cos(aux*TAU))**c
    elif i==14:
        a,b,c,cx,cy=pr
        xx,yy,_=sep(orig);u=(xx-cx)*k;w=(yy-cy)*k;aux=hyp(u,w)
        theta=atan(w,u);v=vec(aux,theta/TAU+.5);m=.5+.5*cos(theta*floor(a)+TAU*(aux*c-tm*b+seed*.192))
    elif i==15:
        a,b,c=pr;u=x/a;w=y/b;v=vec(floor(u),floor(w),floor(z))
        aux=hashv(v)
        edge=maxi(abs(fract(u)-.5),abs(fract(w)-.5));m=aux*(1-smooth(.495-c,.5-c,edge))
    elif i==16:
        a,b,c,d=pr;u=vec(cos(a),sin(a));h=.018
        aux=(noise(plus(p,vs(u,h)),1,3)[0]-noise(plus(p,vs(u,-h)),1,3)[0])/(2*h)
        q=vo('DOT_PRODUCT',vs(orig,k),u)
        m=smooth(b-c,b+c,q*(1-d)+aux*d+seed*.013)
    node('NodeGroupOutput',{0:tag(sat(m),'主遮罩  0 - 1'),1:v,2:aux,3:m if color is None else color},'输出')
    layout();t.asset_mark();t.asset_data.description=t.description
    t.asset_data.tags.new('NoiseLab');t.asset_data.tags.new('Geometry' if geo else 'Shader')
    return t

