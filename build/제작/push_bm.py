# 질주체(Blade)와 모깎기체(Miter, MiterLight) 1.0 개선. bold.py 끝에서 bold의 이름 공간으로 실행된다. 이 두 벌을 맡은 사람만 고친다

# 1. 기둥이 많이 늘어선 성긴 글자(바 삐 머 뾰)는 기둥 하나하나를 조금 가늘게 한다. 세로획 수가 V0를 넘는 만큼 VK씩
def _thin_cols(C):
    base=C._cols
    def _cols(s,o,f):
        n=s.vi(o['l'])+(2 if o['vv'] in tuple('ㅐㅒㅔㅖ') else 1 if o['vv'] else 0); k=1-s.VK*max(0,n-s.V0) if o['l'] in s.VJ and o['th']>=s.th*f*s.THCAP*.97 else 1
        if k>=1: return base(s,o,f)
        a=s.tv; s.tv=a*k
        try: return base(s,o,f)
        finally: s.tv=a
    C._cols=_cols
for _C in(Blade,Miter):
    _C.VK,_C.V0,_C.VJ=0,2.2,'ㅁㅂㅃ'; _thin_cols(_C)      # 성긴 글자의 ㅁㅂㅃ만(빽빽한 글자와 ㅆㅉ까지 걸면 가는 쪽이 더 가늘어진다)

# 2. 모깎기체 ㄹ: ㅁ처럼 ㄱ과 ㄴ이 꺾이는 두 자리(위 오른쪽, 아래 왼쪽)에만 틈을 낸다. 가운데 두 꺾임까지 트면 빽빽한 글자에서 ㄹ이 빗금 조각 다섯으로 부서져 옅고 어지럽다
Miter.skip_=(); Miter.RTWO=False
def _L(s,pts,tv,th,R=None):
    p=Han.L(s,pts,tv,th,R); r=s.ri(s.R if R is None else R,tv,th)
    for k,(a,b,c) in enumerate(zip(pts,pts[1:],pts[2:])):
        if k+1 in s.skip_: continue
        sx=1 if (a[0]-b[0])+(c[0]-b[0])<0 else -1; sy=1 if (a[1]-b[1])+(c[1]-b[1])<0 else -1
        p=s.miter(p,b[0]-sx*tv/2,b[1]-sy*th/2,sx,sy,tv,th,r if len(b)>2 else 0)
    return p
Miter.L=_L
_jr0=Miter.jr
Miter.RMID=False      # 가운데 두 꺾임도 바깥 모를 깎는다(틈 없이)
def _hjr(s,b,tv,th,pos):
    x0,y0,x1,y1=b; m=(y0+y1)/2; i=(x1-x0)*.03; k=('r',) if s.RMID else ()
    return [s.L([(x0,y1-th/2),(x1-i-tv/2,y1-th/2,'r'),(x1-i-tv/2,m,*k),(x0+tv/2,m,*k),(x0+tv/2,y0+th/2,'r'),(x1,y0+th/2)],tv,th)]
def _jr(s,b,tv,th,pos):
    if not s.RTWO: return _jr0(s,b,tv,th,pos)
    s.skip_=(2,3); w=b[2]-b[0]; h=b[3]-b[1]
    try: return _hjr(s,b,min(tv,w*.36),min(th,max(h*.21,th*.78)),pos) if w<400 else _hjr(s,b,tv,th,pos)
    finally: s.skip_=()
Miter.jr=_jr

# 3. 모깎기체 ㅎ: 꼭지 밑의 작은 ㅇ은 틈을 둘만(HO). 큰 ㅇ은 네 틈 그대로
Miter.bskip_=(); Miter.HO=None
def _box(s,x0,y0,x1,y1,tv,th,R=0,ri=None):
    r=s.ri(R,tv,th) if ri is None else ri
    if s.raw is None: p=Han.box(s,x0,y0,x1,y1,tv,th,R,ri)
    else:
        p=s.poly([(x0,y0,R),(x1,y0,R),(x1,y1,R),(x0,y1,R)]); s.hollow=True; q=s.poly([(x0+tv,y0+th,r),(x0+tv,y1-th,r),(x1-tv,y1-th,r),(x1-tv,y0+th,r)]); s.hollow=False; q.draw(p.getPen())
    for sx,X in((-1,x0+tv),(1,x1-tv)):
        for sy,Y in((-1,y0+th),(1,y1-th)):
            if (sx,sy) not in s.bskip_: p=s.miter(p,X,Y,sx,sy,tv,th,r)
    return p
Miter.box=_box
_jh0=Miter.jh
def _jh(s,b,tv,th,pos):
    if s.HO is None: return _jh0(s,b,tv,th,pos)
    s.bskip_=s.HO
    try: return _jh0(s,b,tv,th,pos)
    finally: s.bskip_=()
Miter.jh=_jh

# ───────── 1.0 값 (2026-12-21)
# 기둥 굵기는 가로줄기 굵기에 묶는다: 성긴 글자의 기둥(tv)은 줄이고, 빽빽한 글자의 기둥은 가로줄기의 vh배까지 남긴다
Blade.tv=160; Blade.vh=1.8          # 186, 1.45에서
Blade.THCAP=.86                     # .88에서: 성긴 글자의 가로줄기
Blade.gr=.34; Blade.FLEX=.5         # .42, .6에서: 빽빽한 글자는 속공간과 획 사이를 조금 더 내주고 획 굵기를 지킨다
Miter.tv=150; Miter.vh=1.8          # 162, 1.6에서
Miter.R=170                         # 150에서: 모를 더 크게(시안 C의 방향). 작은 크기에서 모가 남는다
Miter.RTWO=True; Miter.RMID=True    # ㄹ은 틈 둘, 가운데 두 꺾임은 모만 깎아 접힌 띠로
Miter.HO=((-1,1),(1,-1))            # ㅎ의 ㅇ은 위 오른쪽, 아래 왼쪽 틈 둘(ㅁ과 같은 자리)
MiterLight.R=68                     # Light는 모 크기를 그대로 둔다(Miter.R을 물려받지 않게)
Blade.VK=.08                        # 성긴 글자의 ㅁㅂㅃ 기둥: 세로획 수가 2.2를 넘는 만큼 8%씩 가늘게

# ───────── 2차 (0.900): 1차 결과에서 가장 어지러운 두 곳을 고친다
# 질주체 ㅆㅉ: 두 ㅅ 사이를 SSG만큼 띄운다(전에는 slit의 반, 12). 붙어 있으면 다리 넷이 한 덩어리로 엉켜 작은 크기에서 ㅆ이 검은 얼룩이 된다
Blade.SSG=.5
def _ss(s,j,b,tv,th,pos):
    x0,y0,x1,y1=b; w=x1-x0; out=[]; k=.3; up=0
    if j=='ㅉ': out=[s.hd(x0+w*.02,y1-th,x1-w*.02,y1)]; y1=y1-th+2; k=.16; up=th*.7
    m=x0+w*.5; g=min(s.slit*s.SSG,w*.06); return out+s.boots(x0,y0,m-g,y1,x0+(m-g-x0)*.58,k,tv,th,up)+s.boots(m+g,y0,x1,y1,m+g+(x1-m-g)*.58,k,tv,th)
Blade.ss=_ss

# 모깎기체 겹받침(ㄺ ㄾ ㄳ ㄶ ...): 좁은 칸의 두 닿자에는 틈을 내지 않고 모만 깎는다(QUIET). 틈이 칸마다 서넛씩 들어가면 훑 흙 넋의 받침이 잘게 부서져 글줄에 얼룩이 진다
Miter.QUIET=False; Miter.hush_=False
_miter0=Miter.miter
def _miter(s,p,*a):
    if s.hush_: return p
    return _miter0(s,p,*a)
Miter.miter=_miter
_dbl0=Miter.double
def _double(s,j,b,tv,th,pos):
    if not(s.QUIET and pos[:1]=='T' and j not in 'ㄲㅆ'): return _dbl0(s,j,b,tv,th,pos)
    s.hush_=True
    try: return _dbl0(s,j,b,tv,th,pos)
    finally: s.hush_=False
Miter.double=_double
Blade.SSG=1.4                       # 2차: ㅆㅉ의 두 ㅅ 사이 12에서 33(칸 너비의 6%까지)
Miter.QUIET=True                    # 2차: 겹받침에는 틈 없이 모만

# ───────── 3차 (1.000)
# 모깎기체 속공간의 모: 안쪽 모서리도 바깥 모만큼 깊게 깎는다(RIK). 작은 크기에서 틈은 사라져도 ㅁ ㅂ ㅇ ㄱ ㄴ의 속공간이 팔모로 남아 맨 굵은 고딕과 갈린다
Miter.RIK=.33
Miter.ri=lambda s,R,tv,th: max(0,R-s.RIK*(tv+th))
# 질주체 ㅇ: 납작한 자리(앎 읽 옳 응)에서 속공간이 실금처럼 눌린다. 위아래 획을 th의 3/4까지 가늘게 해서 속 높이를 slit의 HV배 남긴다
Blade.HV=0
_jo0=Blade.jo
def _jo(s,b,tv,th,pos):
    if s.HV: h=b[3]-b[1]; th=min(th,max((h-s.slit*s.HV)/2,th*.75))
    return _jo0(s,b,tv,th,pos)
Blade.jo=_jo
Miter.RIK=.12                       # 3차: .33에서. 꺾인 띠가 모서리에서도 같은 굵기로 돌아 나간다
Blade.HV=3.5                        # 3차: ㅇ 속 높이를 slit의 3.5배(84) 남긴다

# ───────── 4차 (1.100, 2026-12-22 하람: 질주체가 이상한 이유는 주의 ㅈ이 질, 체의 ㅈㅊ과 모양이 달라서)
# 질주체 ㅅㅈㅊ의 뼈대를 하나로. 1.000까지는 납작한 자리(주 조 즈 좌, 받침)에서만 곧은 두 다리(spread)로 벌렸다. 이제 어디서나 오른 다리가 어깨에서 꺾여 기둥과 나란히 내려온다
# FL: 납작한 자리에서 어깨가 먹는 몫. 다리 밑 속공간을 남긴다. SK: ㅅ의 꼭대기와 어깨 사이(높이에 대한 몫. 서 있을 때, 납작할 때)
Blade.FL=.52; Blade.SK=.3,.32
def _boots(s,x0,y0,x1,y1,ax,k,tv,th,up=0,bl=None):
    """왼 삐침은 칼날, 오른 다리는 각진 발. bl: 윗줄 칼날이 끝나는 자리. 삐침이 거기서 바로 이어져 턱이 지지 않는다"""
    h=y1-y0; w=x1-x0; e=tv
    for _ in range(9):
        d=ax-x0-e/2; e=min(math.hypot(tv,th*d/h),w*.43)
        if bl is not None and ax-e/2>bl: ax=bl+e/2
    d=ax-x0-e/2; g=d/h; z=min(e*.4,h*.16); L=s.poly([(ax-e/2+up*g,y1+up),(ax+e/2+up*g,y1+up),(x0+e+z*g,y0+z),(x0,y0)],'sharp')
    yb=y1-h*k; X=lambda y:ax-(y1-y)*g; f=min(tv,(w-e)*.62); r=yb-y0; t=min(th,r*.62); t=min(t,max(r*s.FL,min(t,r-th*.62)))
    return [L,s.poly([(X(yb),yb),(x1,yb,min(s.R,f*.4)),(x1,y0),(x1-f,y0),(x1-f,yb-t),(X(yb-t),yb-t)])]
def _js(s,b,tv,th,pos):
    x0,y0,x1,y1=b; w=x1-x0; a=max(0,min(1,((y1-y0)/w-.3)/.35)); k=s.SK[1]+(s.SK[0]-s.SK[1])*a; return s.boots(x0,y0,x1,y1,x0+w*.56,k,tv,th)
def _jj(s,b,tv,th,pos):
    x0,y0,x1,y1=b; w=x1-x0; i=w*.02; bl=x0+i-s.o_+min(th*s.cut,(x1-i-x0-i+s.o_)*.5)
    return [s.hd(x0+i,y1-th,x1-i,y1)]+s.boots(x0,y0,x1,y1-th+2,x0+w*.56,.16,tv,th,th*.7,bl)
Blade.boots=_boots; Blade.js=_js; Blade.jj=_jj
# 질주체 ㅜ: 보의 칼날이 끝나는 자리와 기둥의 왼쪽 어깨가 20쯤 어긋나 작은 턱이 지던 것을 맞춘다(주 수 우 무)
Blade.SNAP=70
_beam1=Blade.beam
def _beam(s,o,C):
    r=_beam1(s,o,C)
    if o['hv']=='ㅜ' and not o['under'] and len(r)>1:
        x0=o['hx0']-s.o_; e=x0+min((o['b1']-o['b0'])*s.cut,(o['hx1']-x0)*.5); p=r[1].bounds[0]
        if abs(p-e)<=s.SNAP and p>x0+60: r[0]=s.poly([(x0,o['b1']),(o['hx1'],o['b1']),(o['hx1'],o['b0']),(p,o['b0'])],'sharp')
    return r
Blade.beam=_beam
# 질주체의 작은 턱: 칼날(빗금)과 그 아래 기둥이 만나는 자리마다 몇 유닛씩 어긋나 생긴 턱을 없앤다
def _under(x0,y0,y1,d): return lambda x: y1-min(1,max(0,(x-x0)/d))*(y1-y0)      # 칼날 밑변의 높이
# ㅠ, ㅝ, ㅞ: 칼날 왼쪽으로 비어져 나온 기둥은 빗금까지 올려 붙인다
_beam2=Blade.beam
def _beam(s,o,C):
    r=_beam2(s,o,C)
    if (o['hv']=='ㅠ' or o['under']) and len(r)>1:
        x0=o['hx0']-s.o_; d=min((o['b1']-o['b0'])*s.cut,(o['hx1']-x0)*.5); f=_under(x0,o['b0'],o['b1'],d); q=[]
        for p in r[1:]:
            a,b,c,e=p.bounds; q.append(s.bar(a,b,c,max(e,f(a))) if a<x0+d-1 else p)
        r=r[:1]+q
    return r
Blade.beam=_beam
# ㅍ: 왼 기둥은 빗금까지 올리고, 속공간 위쪽에 칼날 끝이 비치면 기둥 안에서 끝낸다
def _jp(s,b,tv,th,pos):
    x0,y0,x1,y1=b; w=x1-x0; i=w*.02; X=x0+i-s.o_; d=min(th*s.cut,(x1-i-X)*.5); r=Han.jp(s,b,tv,th,pos); a,_,c,_=r[2].bounds
    if c-2<X+d<c+90: d=c-2-X
    f=_under(X,y1-th,y1,d); r[0]=s.poly([(X,y1),(x1-i,y1),(x1-i,y1-th),(X+d,y1-th)],'sharp'); r[2]=s.bar(a,y0+th/2,c,max(y1-th/2,f(a)) if a<X+d else y1-th/2); return r
Blade.jp=_jp
# ㄱ, ㄲ: 칼날이 기둥 안쪽 모서리 바로 앞에서 끝나면 그 모서리까지 민다
_jg1=Blade.jg
def _jg(s,b,tv,th,pos):
    x0,y0,x1,y1=b; h=y1-y0; R=s.R; dx={'R':.3,'RT':.3,'R2':.2,'RT2':.2}.get(pos,0)*(x1-x0-tv); e=math.hypot(tv,th*dx/h); g=dx/h; s.leg=lambda y:x1-tv/2-(y1-y)*g
    X=x0-s.o_; I=x1-e-g*th; d=min(th*s.cut,(x1-x0-e+s.o_)*.9)
    if I-(X+d)<60: d=I-X
    return [s.poly([(X,y1),(x1,y1,R),(x1-dx,y0),(x1-dx-e,y0),(I,y1-th),(X+d,y1-th)] if d<I-X-.5 else [(X,y1),(x1,y1,R),(x1-dx,y0),(x1-dx-e,y0),(I,y1-th)])]
Blade.jg=_jg
# ㅝ ㅞ: 보 밑의 짧은 곁줄기 밑변이 기둥 발끝보다 살짝 위에 떠 톱니가 지던 것. 발끝까지 내려 한 변으로 맞춘다
_stem1=Blade.stem
def _stem(s,o,C):
    r=_stem1(s,o,C)
    if o['under'] and o['vv'] in 'ㅓㅔ' and len(r)>1:
        a,b,c,e=r[-1].bounds; f=min(p.bounds[1] for p in r[:-1])
        if 0<b-f<52: d=min((e-f)*.6,(c-a)*.5); r[-1]=s.poly([(a,e),(c,e),(c,f),(a+d,f)],'sharp')
    return r
Blade.stem=_stem
