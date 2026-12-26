"""방울모꼴. 방울 한 알이 획 굵기다.
글자마다 들어갈 수 있는 가장 성긴 격자(한 변 9칸에서 15칸)를 고르고, 격자가 달라도 방울의 실제 굵기는 거의 같게 맞춘다.
그래서 '그'와 '를'이 같은 굵기로 서고, 빽빽한 글자만 조금 가늘어진다."""
import math
from functools import lru_cache
from grid import Cells,R,rd,key,DBL,CV,last,first,CHO,JUNG,JONG
EASY={'ㄱ':4,'ㄴ':3,'ㄷ':4,'ㄹ':5,'ㅁ':4,'ㅂ':4,'ㅅ':4,'ㅇ':4,'ㅈ':4,'ㅊ':5,'ㅋ':4,'ㅌ':5,'ㅍ':4,'ㅎ':6}      # 편하게 앉는 높이
WIDE={'ㄱ':3,'ㄴ':3,'ㄷ':3,'ㄹ':4,'ㅁ':4,'ㅂ':4,'ㅅ':5,'ㅇ':4,'ㅈ':5,'ㅊ':5,'ㅋ':3,'ㅌ':3,'ㅍ':5,'ㅎ':5}
def line(x0,y0,x1,y1):
    """두 칸을 잇는 비스듬한 줄. 한 줄에 한 칸씩, 모서리로 잇닿는다"""
    p=set(); n=max(abs(x1-x0),abs(y1-y0)) or 1
    for i in range(n+1): p.add((rd(x0+(x1-x0)*i/n),rd(y0+(y1-y0)*i/n)))
    return p
class Grid(Cells):
    TV=TH=1; tvmin=1; NORM=4; corner=1; mix=5; slit=1; neck=2      # 받침 위 ㅜ 기둥은 두 줄: 글과 굴, 긍과 궁이 갈린다
    gr,grx,GAP,fill,vh,arm,UL,UT,lace=1,.8,.12,.1,2,.15,.3,.14,False
    def __init__(s,n): super().__init__(W=n,H=n)
    def hmin(s,j,b):
        if j in DBL: return max(s.hmin(c,b) for c in DBL[j])
        return {'ㄹ':5,'ㅌ':5,'ㅂ':4,'ㅋ':4,'ㅈ':4,'ㅊ':5,'ㅎ':5}.get(j,3)
    def wmin(s,j,t):
        if j=='ㅃ': return 5
        if j in 'ㅆㅉ': return 9                 # 두 ㅅ이 네 칸씩, 사이 한 칸
        if j in DBL: return sum(s.wmin(c,t) for c in DBL[j])+1
        return 3
    def jamo(s,j,B,t,b,pos):
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0
        if j in DBL:
            if j=='ㅃ' and w<9: c=x0+w//2; return s.jamo('ㅂ',(x0,y0,x1 if w%2 else x1-1,y1),t,b,pos)|R(c if w%2 else c-1,y0,(c if w%2 else c-1)+1,y1)
            if j in 'ㅆㅉ': return s.twin(j,B)
            m,n=s.split(j,B,t,pos); a,d=DBL[j]; return s.jamo(a,(x0,y0+(1 if j=='ㄲ' and pos=='R' else 0),m,y1),t,b,pos+'2')|s.jamo(d,(n,y0,x1,y1),t,b,pos+'2')
        if j in 'ㅅㅈ': return s.fork(j,B)
        if j in 'ㅊㅎ':
            c=x0+w//2; p={(c,y1-1)} if w%2 else {(c-1,y1-1),(c,y1-1)}
            if j=='ㅊ': return p|s.fork('ㅈ',(x0,y0,x1,y1-1))
            g=1 if h>=7 else 0; i=1 if w>=6 else 0
            return p|R(x0,y1-2,x1,y1-1)|s.o((x0+i,y0,x1-i,y1-2-g),1,1)
        return super().jamo(j,B,t,b,pos)
    def gi(s,B,t,b,pos):
        """ㄱ: 0.700부터 흐르는 다리도 ㅅ처럼 매끈한 빗금으로 긋도록 적어 둔다"""
        p,X=super().gi(B,t,b,pos)
        if LEGS is not None and t==1:
            x0,y0,x1,y1=B; bent=[y for y in range(y0,y1-b) if X(y)!=x1-t]
            if bent: yb=max(bent); LEGS.add(((x1-t,yb+1),None,(X(y0),y0),frozenset((X(y),y) for y in range(y0,yb+1))))
        return p,X
    def o(s,B,t,b):
        """ㅇ: 모를 두 칸 계단으로 깎고 속공간의 모도 메운 여덟모. ㅁ과 갈리는 자리다. 기둥 옆의 좁고 높은 ㅇ은 한 칸만 깎고 속공간을 둥글게 한다(blob의 eye)"""
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0; a=2 if w>=7 else 1; c=2 if h>=5 and a==2 else 1
        if LOWO and h==5 and w>=7: a=c=1      # 1.0(0.900): 다섯 줄 ㅇ(오 우 으)은 마름모 대신 모를 한 칸 깎은 둥근 네모. 속공간 안 혹이 사라지고 가장 옅던 으 오가 채워진다
        p=R(x0+a,y0,x1-a,y0+1)|R(x0+a,y1-1,x1-a,y1)|R(x0,y0+c,x0+1,y1-c)|R(x1-1,y0+c,x1,y1-c)
        if a==2: p|={(x,y) for x in(x0+1,x1-2) for y in(y0+1,y1-2)}
        return p
    def fork(s,j,B,two=False):
        """ㅅ: 목은 가운데 한 줄, 두 다리는 한 줄에 한 칸씩 같은 계단. 자리가 남으면 목을 두 줄까지 세우고 나머지 줄은 다리가 나누어 갖는다"""
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0; p=set(); top=y1-1
        if j=='ㅈ': p=R(x0,y1-1,x1,y1); top=y1-2; h-=1
        c=x0+(w-1)//2; L,M=c-x0,x1-1-c
        if w>=7 and x1>s.W*.75: L=M=min(L,M,max(3,rd(s.W*.34)),max(2,h-1 if j=='ㅅ' and h>4 else h+1))       # 넓은 자리에서는 다리가 눕지 않게 발을 모은다. 소 스의 ㅅ은 일곱 칸
        if j=='ㅈ' and h-1<max(L,M): k,n,top=0,h,top+1               # 낮은 ㅈ은 지붕이 곧 머리다
        else: k=max(0,min(2 if j=='ㅅ' else 1,h-1-max(L,M))); n=h-1-k      # 목 줄 수와 다리 줄 수
        if two and n>4: k=max(k,rd(h*.42)); n=h-1-k               # 좁고 높은 ㅆ은 목을 길게 잡아 기둥 네 개가 나란히 서지 않게 한다
        p|=R(c,top-k,c+1,top+1)
        for d,m in((-1,L),(1,M)):
            b=0; leg=[]
            for i in range(1,n+1): e=min(m,i) if two else m*i//n if m>n else max(1,math.ceil(m*i/n-1e-9)); q={(c+d*z,top-k-i) for z in range(min(b+1,e),e+1)}; p|=q; leg+=sorted(q); b=e
            if LEGS is not None and n: LEGS.add(((c,top-k),(c+d*min(m,n),top-k-min(m,n)) if two and m<n else None,(c+d*b,top-k-n),frozenset(leg)))
        return p
    def twin(s,j,B):
        x0,y0,x1,y1=B; w=x1-x0; p=set()
        if j=='ㅉ': p=R(x0,y1-1,x1,y1); y1-=1
        a=(w-1)//2; return p|s.fork('ㅅ',(x0,y0,x0+a,y1),True)|s.fork('ㅅ',(x1-a,y0,x1,y1),True)
    def mins(s,l,hv,t,a,m,z,under):
        d=super().mins(l,hv,t,a,m,z,under)
        if l in 'ㅆㅉ' and hv and hv in 'ㅗㅛ': d['stub']=2       # 두 ㅅ의 안쪽 발과 ㅗ 기둥 사이에 한 줄을 비운다
        return d
    @lru_cache(None)
    def rows(s,l,v,t):
        r=super().rows(l,v,t)
        if l=='ㅅ' and not t and not r['vv'] and r['c1']-r['c0']>5: r['c1']=r['c0']+5      # 소의 목이 길어 ㅗ로 읽히지 않게, 스와 같은 다섯 줄
        if l=='ㅇ' and not t and not r['vv'] and r['c1']-r['c0']==4 and r['c1']<s.H: r['c1']+=1      # 우 유의 ㅇ도 오와 같은 다섯 줄
        return r
    def cols(s,l,v,t,r):
        q=super().cols(l,v,t,r)
        if r['vv'] and not r['hv'] and q['x0']==1: q['x0']=0      # 달 말 탈 막의 첫닿자도 단 만 발처럼 왼쪽 끝까지 쓴다
        return q
    def reach(s,l,r,q,B,x,tv):
        return max(r['b1']+1,r['c0']-1) if l in 'ㅆㅉ' else super().reach(l,r,q,B,x,tv)
    def good(s,l,v,t,neck=False):
        """이 격자에서 모든 낱자가 편하게 앉는가. neck이면 받침 위 ㅜ 기둥에도 두 줄을 줄 수 있어야 한다"""
        r=s.rows(l,v,t); e=first(t) if t else ''
        if neck and e and e!='ㄴ' and r['hv'] and r['hv'] in 'ㅜㅠ' and not r['under'] and r['b0']-r['u0']<2: return False
        q=s.cols(l,v,t,r); need=lambda T,j:max(T[c] for c in DBL.get(j,j)); wn=lambda j:5 if j=='ㅃ' else 9 if j in 'ㅆㅉ' else sum(WIDE[c]-(1 if j in DBL else 0) for c in DBL.get(j,j))+(1 if j in DBL else 0)
        if r['c1']-r['c0']<need(EASY,l): return False
        if q['x1']-q['x0']<wn(l): return False
        if t and (r['f1']-r['f0']<min(need(EASY,t),5) or q['fx1']-q['fx0']<wn(t)): return False
        if r['vv'] in 'ㅏㅑ' and r['vv'] and q['arm']<2 and s.W>=10: return False
        return True
LEGS=None                  # fork가 다리를 적어 두는 곳: (목 끝 칸, 꺾이는 칸 또는 None, 발 칸, 다리 칸들)
GRIDS={n:Grid(n) for n in range(9,17)}
@lru_cache(None)
def legs(l,v,t):
    """이 글자의 ㅅ ㅈ ㅊ 다리들. 0.700부터 다리는 칸 계단 대신 매끈한 빗금으로 긋는다 (2026-12-21 하람)"""
    global LEGS
    n,px=pick(l,v,t); LEGS=set()
    try: Grid(n).syl(l,v,t)
    finally: got,LEGS=LEGS,None
    return tuple(g for g in got if g[3]<=px)
@lru_cache(None)
def pick(l,v,t):
    """(격자 칸 수, 칸 집합)"""
    for strict in(2,1,0):
        for n,E in GRIDS.items():
            try:
                if strict and not E.good(l,v,t,strict>1): continue
                return n,E.syl(l,v,t)
            except ValueError: pass
    raise ValueError(l+v+t)
@lru_cache(None)
def alone(j):
    """낱자 하나: (격자 칸 수, 칸 집합)"""
    for n,E in GRIDS.items():
        if j in 'ㅆㅉ' and n<13: continue      # 두 ㅅ에 다섯 칸씩 주어 발이 나란히 벌어지게
        try: return n,E.alone(j)
        except ValueError: pass
    raise ValueError(j)
BOX=900                         # 글자틀
def stroke(n):
    """격자가 촘촘해질수록 아주 조금씩만 가늘어진다"""
    c=BOX/n; return min(118,c*1.5)
# ───── 윤곽
def walk(cells):
    """잉크를 왼쪽에 두고 도는 테두리. 모서리만 닿은 칸은 이어 준다"""
    nxt={}
    for x,y in cells:
        for a,b,n in(((x,y),(x+1,y),(x,y-1)),((x+1,y),(x+1,y+1),(x+1,y)),((x+1,y+1),(x,y+1),(x,y+1)),((x,y+1),(x,y),(x-1,y))):
            if n not in cells: nxt.setdefault(a,[]).append(b)
    out=[]
    while nxt:
        s=min(nxt); p=s; d=None; c=[]
        while p in nxt:
            o=nxt[p]
            if len(o)>1 and d: q=next(q for q in o if (q[0]-p[0],q[1]-p[1])==(d[1],-d[0])); o.remove(q)
            else: q=o.pop()
            if not o: del nxt[p]
            e=(q[0]-p[0],q[1]-p[1])
            if e!=d: c.append((p,e))
            d=e; p=q
        if len(c)>1 and c[0][1]==c[-1][1]: c=c[1:]
        out.append(c)
    return out
K=.5522847
def blob(cells,cell,S,P,ox=0,oy=0,web=.62,high=None,eye=0):
    """칸 집합을 방울 윤곽으로. S는 방울 굵기(단위), web은 오목한 곳을 메우는 둥글기(칸), high는 칸의 높이(없으면 너비와 같다).
    eye는 낮은 ㅇ(옆이 두 칸 두께)의 속공간을 양옆으로 넓히는 칸. 0보다 크면 ㅇ의 속공간 모도 둥글게 한다"""
    cy=high or cell; ex,ey=(S-cell)/2,(S-cy)/2; rv=S/2; wb=web*min(cell,cy)
    for c in walk(cells):
        n=len(c); V=[]; wr=wb; X=[p[0] for p,_ in c]; Y=[p[1] for p,_ in c]; x0,x1,y0,y1=min(X),max(X),min(Y),max(Y); d=0
        if eye and n==4 and (x0,y0) not in cells and not {(x0-1,y0-1),(x0-1,y1),(x1,y0-1),(x1,y1)}&cells:      # 모가 깎인 네모 구멍은 ㅇ의 속공간이다
            wr=cell
            if (x0-2,y0) in cells and (x1+1,y0) in cells: d=eye*cell
        for i in range(n):
            (x,y),e=c[i]; a=c[i-1][1]                    # a로 들어와 e로 나간다
            V.append((x*cell+(a[1]+e[1])*ex+(0 if not d else -d if x==x0 else d),y*cy-(a[0]+e[0])*ey,a[0]*e[1]-a[1]*e[0]))      # 바깥(오른쪽)으로 부풀린다
        L=[abs(V[(i+1)%n][0]-V[i][0])+abs(V[(i+1)%n][1]-V[i][1]) for i in range(n)]
        r=[rv if v[2]>0 else wr for v in V]; q=list(r)
        for i in range(n):
            j=(i+1)%n; k=r[i]+r[j]
            if k>L[i]: q[i]=min(q[i],r[i]*L[i]/k); q[j]=min(q[j],r[j]*L[i]/k)
        T=lambda x,y:(round(ox+x,1),round(oy+y,1)); st=True
        for i in range(n):
            x,y,_=V[i]; a=c[i-1][1]; e=c[i][1]; z=q[i]; A=T(x-a[0]*z,y-a[1]*z)
            (P.moveTo if st else P.lineTo)(A); st=False
            P.curveTo(T(x-a[0]*z*(1-K),y-a[1]*z*(1-K)),T(x+e[0]*z*(1-K),y+e[1]*z*(1-K)),T(x+e[0]*z,y+e[1]*z))
        P.closePath()
class Flat:
    """미리보기 펜"""
    def __init__(s): s.c=[]
    def moveTo(s,p): s.c.append([p])
    def lineTo(s,p): s.c[-1].append(p)
    def curveTo(s,a,b,c):
        o=s.c[-1][-1]
        for i in range(1,9): t=i/8; s.c[-1].append(tuple((1-t)**3*o[k]+3*t*(1-t)**2*a[k]+3*t*t*(1-t)*b[k]+t**3*c[k] for k in(0,1)))
    def closePath(s): pass
def draw(im,contours,x,y,k):
    """contours(글꼴 단위)를 그림에 얹는다. (x,y)는 원점 자리"""
    from PIL import Image,ImageDraw,ImageChops
    m0=Image.new('1',im.size,0)
    for c in contours:
        m=Image.new('1',im.size,0); ImageDraw.Draw(m).polygon([(x+a*k,y-b*k) for a,b in c],fill=1); m0=ImageChops.logical_xor(m0,m)
    im.paste(0,mask=m0)
def ink(n,px,S,mid=False):
    f=Flat(); blob(px,BOX/n,S,f); A=Y=0
    for c in f.c:
        for a,b in zip(c,c[1:]+c[:1]): k=a[0]*b[1]-b[0]*a[1]; A+=k; Y+=k*(a[1]+b[1])
    return Y/A/3 if mid else abs(A)/2
TONE=.7,.84,1.08          # 맞추는 세기, 굵기 배율의 아래위 한도
@lru_cache(None)
def goal():
    from grey import H
    from statistics import mean
    return mean(ink(n,p,stroke(n)) for n,p in(pick(*key(ord(c)-0xAC00)) for c in H))
W0=96                      # 1.000(12-21 하람): 끝 방울을 없애고 두께가 한결같아 보이게. 0.700b에서는 104였다 # 모든 글자의 방울 굵기. 0.700부터: 성긴 자 가(127)와 빽빽한 물 글(84)이 따로 놀던 것을 한 굵기로 (2026-12-21 하람: 물과 먹, 글과 자의 회색조가 너무 다르다)
TX=30                      # 한 칸 벌어진 두 세로획 사이에 늘 남기는 틈
def weight(n,px):
    """획 굵기는 글자마다 같게 두고, 빽빽한 글자는 획 사이 틈을 줄인다. 틈이 모자랄 때만 가늘어진다"""
    return min(W0+SPARSE*max(0,13-n)-DENSE*max(0,n-11),2*BOX/n-TX)
DENSE=4                    # 1.000(12-21 하람): 물 글 울처럼 11칸보다 빽빽한 글자는 칸마다 이만큼 가늘게. 글줄에서 물결 먹물 방울이 튀지 않게
SPARSE=0                   # 1.000에서 0(0.700b는 4). 두께를 한결같게 두려고 성긴 글자를 따로 굵게 하지 않는다 # 성긴 격자(9칸)는 흰 땅이 넓어 같은 굵기에서 옅어 보인다. 13칸보다 한 칸 성길 때마다 이만큼 굵게
LOWO=True
EYE=.4                     # 낮은 ㅇ의 속공간을 양옆으로 넓히는 칸
TIGHT=40                   # 1.000에서 40(0.700b는 30) # 한 칸 벌어진 두 가로획 사이에 늘 남기는 틈. ㄹ 속이 메지 않게 한다(0.600은 40)
# 1.100 (2026-12-22 하람: 방보다 울이 내려와 보인다). 1.000은 가로모임을 통째로 40 내려 아, 이의 닿자(710)에 맞췄는데, 방처럼 윗줄까지 쓰는 글자(814) 옆에서 울(760), 모(722)가 처졌다.
# 이제 글자를 내리지 않고 첫닿자의 윗선을 한 줄로 맞춘다. 기둥 끝은 814, 첫닿자는 받침이 없으면 HEAD[0], 있으면 HEAD[1]. 기둥 옆 닿자(아 안 방)도 제 바닥은 둔 채 그 줄까지 늘이거나 줄인다
HEAD=752,784
PEAK=18                    # ㅂ의 뿔, ㄴ의 기둥, ㅅ의 꼭대기, ㅊㅎ의 점처럼 좁은 머리는 이만큼 더 올린다
def peak(l): return PEAK if last(l) in 'ㅂㄴㅅㅊㅎ' else 0
def line_of(l,v,t,px,n):
    """글줄의 윗선과 아랫선: (꼭대기, 바닥). 가로모임은 첫닿자의 윗선에, 기둥이 있는 글자는 기둥 끝에 맞춘다"""
    vs=CV.get(v,v)
    if vs[-1] not in 'ㅗㅛㅜㅠㅡ': return 814,-112
    return HEAD[bool(t)]+peak(l),-112 if t or v in 'ㅜㅠ' else -8
def islands(px):
    """모서리까지 이어진 칸끼리 묶는다"""
    left=set(px); out=[]
    while left:
        q=[left.pop()]; g=set(q)
        while q:
            x,y=q.pop()
            for a in(-1,0,1):
                for b in(-1,0,1):
                    c=(x+a,y+b)
                    if c in left: left.remove(c); g.add(c); q.append(c)
        out.append(g)
    return out
def heads(l,v,t,n,px):
    """기둥 옆 닿자(섞임모임은 보까지)의 칸. 기둥이나 받침과 붙어 있으면 빈 집합"""
    if CV.get(v,v)[-1] in 'ㅗㅛㅜㅠㅡ': return frozenset()
    E=GRIDS[n]; r=E.rows(l,v,t); q=E.cols(l,v,t,r); f=r['f1'] if t else -1; H=set()
    for g in islands(px):
        if max(y for _,y in g)<f: continue                          # 받침
        if any(x>=q['s1'] and y>=max(f,0) for x,y in g): continue      # 기둥
        H|=g
    return frozenset(H)
DROP=1.32                  # 획 끝 방울을 획 굵기보다 이만큼 부풀린다(0.700b). 고른 회색조 위에 방울모꼴의 성격을 다시 세운다
FALL={(0,1):1.46,(1,0):1.0,(-1,0):1.0,(0,-1):1.0,None:1.18}      # 끝이 향하는 쪽마다: 방울은 아래로만 맺힌다
SWELL=.15                    # 1.0: 13칸보다 한 칸 성길 때마다 끝 방울을 이 몫만큼 더 키운다. 그 니 나 거처럼 옅은 글자에 먹과 성격을 함께 더한다
ROOM=30                     # 1.0: 끝 방울과 곁 획 사이에 늘 남기는 틈(0이면 0.700b처럼 칸으로만 붐빔을 본다)
SNUG=1.1                   # 곁에 다른 획이 바짝 있으면 이만큼만
LEGW=1.32                  # 계단 다리 칸의 방울 크기(획 굵기에 대한 몫)
LEGSW=.1                    # 1.0(1.000): 13칸보다 한 칸 성길 때마다 다리 방울을 이 몫만큼 더 키운다. 가장 옅게 남은 스 소 사를 채운다
MODE='now'                  # 1.000(12-21 하람: 끝에 방울 맺히는 거 별로, 두께만 일정하게): 끝 방울 없이, 계단 다리를 같은 굵기의 곧은 막대로. 0.700b는 'stair' # 0.700b (2026-12-21 하람이 고름): 계단 다리의 꿈틀거림을 되살리고, 아래로 끝나는 획은 방울로 맺는다
PEARL=(.8,1.12)            # 획을 구슬 꿰듯: 칸 사이는 이만큼 잘록, 칸마다 이만큼 부푼 방울
DRIP=(.74,1.3)             # ㅅ ㅈ ㅊ 다리: 목에서 가늘게 나와 발에서 방울로 맺힌다
def ends(px,cut):
    """획 끝 칸과 외딴 점: (칸, 나가는 방향 또는 None, 곁이 붐비는가)"""
    P=set(px); out=[]
    for x,y in P-cut:
        nb=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and (x+a,y+b) in P]
        if len(nb)>1: continue
        own={(x+k*nb[0][0],y+k*nb[0][1]) for k in range(-3,4)} if nb else {(x,y)}
        busy=any((x+a,y+b) in P and (x+a,y+b) not in own for a in range(-2,3) for b in range(-2,3) if max(abs(a),abs(b))==2)
        out.append(((x,y),nb[0] if nb else None,busy))
    return out
def disc(P,C,r):
    x,y=C; k=K*r; T=lambda a,b:(round(a,1),round(b,1))
    P.moveTo(T(x+r,y)); P.curveTo(T(x+r,y+k),T(x+k,y+r),T(x,y+r)); P.curveTo(T(x-k,y+r),T(x-r,y+k),T(x-r,y))
    P.curveTo(T(x-r,y-k),T(x-k,y-r),T(x,y-r)); P.curveTo(T(x+k,y-r),T(x+r,y-k),T(x+r,y)); P.closePath()
def taper(P,A,B,ra,rb):
    """반지름이 ra에서 rb로 바뀌는 빗금: 두 원과 그 바깥 접선"""
    dx,dy=B[0]-A[0],B[1]-A[1]; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L
    s=max(-.95,min(.95,(ra-rb)/L)); c=math.sqrt(1-s*s)
    n1=(s*ux-c*uy,s*uy+c*ux); n2=(s*ux+c*uy,s*uy-c*ux)
    T=lambda p:(round(p[0],1),round(p[1],1)); q=lambda C,r,n:(C[0]+n[0]*r,C[1]+n[1]*r)
    P.moveTo(T(q(A,ra,n2))); P.lineTo(T(q(B,rb,n2))); P.lineTo(T(q(B,rb,n1))); P.lineTo(T(q(A,ra,n1))); P.closePath()
    disc(P,A,ra); disc(P,B,rb)
def hangul(l,v,t,P,ox=30):
    n,px=pick(l,v,t); w=weight(n,px); c=BOX/n; T,B=line_of(l,v,t,px,n); ys=[y for _,y in px]; a,b=min(ys),max(ys)
    for _ in range(3): cy=min(c*1.1,max(c*.9,(T-B-w)/(b-a))); w=min(w,2*cy-TIGHT)
    oy=T-w/2-(b+.5)*cy; L=() if MODE in('stair','flat') else legs(l,v,t)
    from pathops import Path
    cut=set().union(*(g[3] for g in L)) if L else set(); body=Path(); pen=body.getPen()
    ww,wb=(w*PEARL[0],w*PEARL[1]) if MODE=='pearl' else (w*.9,w*1.22) if MODE=='node' else (w,w)
    HD=heads(l,v,t,n,px); hy,ho=cy,oy
    if HD:      # 기둥 옆 닿자: 맨 아랫줄은 제자리, 맨 윗줄은 HEAD에
        y0,y1=min(y for _,y in HD),max(y for _,y in HD); top=HEAD[bool(t)]+peak(l)-w/2; low=oy+(y0+.5)*cy
        if y1>y0: hy=(top-low)/(y1-y0); ho=low-(y0+.5)*hy
    P0=set(px); cor={g[0] for g in L if g[0] not in P0 and (g[0][0]-1,g[0][1]) in P0}      # 강, 칼의 ㄱ: 윗줄 끝과 빗금 목 사이에 팬 작은 홈을 메운다
    ch={q for q in cor if (q[0]-1,q[1]) in HD}
    if HD-cut: blob(frozenset((HD-cut)|ch),c,ww,pen,ox,ho,high=hy,eye=EYE)
    blob(frozenset((P0-cut-HD)|(cor-ch)),c,ww,pen,ox,oy,high=cy,eye=EYE)      # 칸의 높이를 조금 늘이거나 줄여 윗선과 아랫선을 함께 맞춘다
    up=set(HD)      # 빗금 다리의 목은 깎인 모라서 칸 집합에 없을 때가 있다(강, 칼의 ㄱ). 다리가 닿자의 것이면 목도 닿자의 높이표를 쓴다
    for g in L:
        if g[3]<=HD: up|={g[0],g[2]}|({g[1]} if g[1] else set())
    at=lambda q:(ox+(q[0]+.5)*c,(ho+(q[1]+.5)*hy) if q in up else (oy+(q[1]+.5)*cy)); r=w/2; feet=set()
    for neck,bend,foot,_ in L:
        pts=[at(neck)]+([at(bend)] if bend else [])+[at(foot)]; feet.add(foot)
        for i,(A,B_) in enumerate(zip(pts,pts[1:])):
            ra=r*(DRIP[0] if i==0 else 1); rb=r*(DRIP[1] if B_==pts[-1] else 1)
            if MODE=='now': ra=rb=r
            taper(pen,A,B_,ra*ww/w,rb*ww/w)
            if MODE!='pearl': continue
            m=max(1,round(math.hypot(B_[0]-A[0],B_[1]-A[1])/c))
            for j in range(1,m+(0 if B_==pts[-1] else 1)): u=j/m; disc(pen,(A[0]+(B_[0]-A[0])*u,A[1]+(B_[1]-A[1])*u),wb/2*(ra+(rb-ra)*u)/r)
    if MODE=='stair' and LEGW>1:      # 계단 다리는 모서리로만 잇닿아 곧은 획보다 가늘어 보인다. 다리 칸마다 방울을 조금 키워 같은 굵기로 보이게
        for g in legs(l,v,t):
            for q in g[3]: disc(pen,at(q),r*(1+(LEGW-1)*(1+LEGSW*max(0,13-n))))      # 1.0(1.000): 성긴 글자의 다리 방울을 더 키운다
    if MODE=='pearl':
        for q in set(px)-cut: disc(pen,at(q),wb/2)
    if MODE=='node':      # 획이 꺾이거나 갈라지는 칸에만 방울을 맺는다
        P_=set(px)
        for x,y in P_-cut:
            o=[(a,b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if (x+a,y+b) in P_]
            if len(o)>=3 or (len(o)==2 and o[0][0]!=-o[1][0] and o[0][1]!=-o[1][1]): disc(pen,at((x,y)),wb/2)
    for q,d,busy in ends(px,cut|feet):
        k=FALL.get(d,FALL[None]) if MODE in('drop','stair') else 1      # 방울은 아래로 맺힌다: 아래로 끝나는 획이 가장 크고, 위로 끝나는 획은 거의 그대로
        if k>1 and ROOM:      # 1.0: 붐비는지는 방울이 실제로 닿는지로 잰다. 니 나 다의 기둥처럼 대각선 너머에 획이 있어도 방울이 맺힌다
            k=1+(k-1)*(1+SWELL*max(0,13-n)); C0=at(q); own={(q[0]+i*d[0],q[1]+i*d[1]) for i in range(-3,4)} if d else {q}
            near=[at(o) for o in set(px)-own if abs(o[0]-q[0])<=3 and abs(o[1]-q[1])<=3]
            ctr=lambda k:(C0[0],C0[1]-(k-1)*r*.8 if d==(0,1) else C0[1])
            while k>1 and any(math.hypot(ctr(k)[0]-a,ctr(k)[1]-b)<r*k+r+ROOM for a,b in near): k-=.02
            k=max(k,min(SNUG,FALL.get(d,FALL[None])))
        elif busy: k=min(k,SNUG)
        if k>1: disc(pen,(lambda C:(C[0],C[1]-(k-1)*r*.8 if d==(0,1) else C[1]))(at(q)),r*k)
    try: body.simplify()
    except Exception:
        try: body.simplify(fix_winding=False)
        except Exception: pass
    body.draw(P)
def rod(P,A,B,r):
    """두 점을 잇는 둥근 끝 빗금. 잉크를 왼쪽에 두고 돈다"""
    dx,dy=B[0]-A[0],B[1]-A[1]; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L; nx,ny=-uy,ux; k=K*r
    T=lambda p:(round(p[0],1),round(p[1],1))
    P.moveTo(T((A[0]-nx*r,A[1]-ny*r))); P.lineTo(T((B[0]-nx*r,B[1]-ny*r)))
    P.curveTo(T((B[0]-nx*r+ux*k,B[1]-ny*r+uy*k)),T((B[0]+ux*r-nx*k,B[1]+uy*r-ny*k)),T((B[0]+ux*r,B[1]+uy*r)))
    P.curveTo(T((B[0]+ux*r+nx*k,B[1]+uy*r+ny*k)),T((B[0]+nx*r+ux*k,B[1]+ny*r+uy*k)),T((B[0]+nx*r,B[1]+ny*r)))
    P.lineTo(T((A[0]+nx*r,A[1]+ny*r)))
    P.curveTo(T((A[0]+nx*r-ux*k,A[1]+ny*r-uy*k)),T((A[0]-ux*r+nx*k,A[1]-uy*r+ny*k)),T((A[0]-ux*r,A[1]-uy*r)))
    P.curveTo(T((A[0]-ux*r-nx*k,A[1]-uy*r-ny*k)),T((A[0]-nx*r-ux*k,A[1]-ny*r-uy*k)),T((A[0]-nx*r,A[1]-ny*r)))
    P.closePath()
def wide(v):
    """글자 너비. ㅐ ㅔ ㅒ ㅖ ㅙ ㅞ로 끝나면 둘째 기둥이 글자 끝에 서므로 뒤를 그만큼 더 비운다"""
    return 1010 if CV.get(v,v)[-1] in 'ㅐㅔㅒㅖ' else 960
def sheet(rows,out,k=.13):
    from PIL import Image
    w=max(map(len,rows)); im=Image.new('L',(int(960*k*w+20),int(1120*k*len(rows)+20)),255)
    for r,T in enumerate(rows):
        for i,ch in enumerate(T):
            f=Flat(); hangul(*key(ord(ch)-0xAC00),f); t=Image.new('L',(int(960*k)+2,int(1120*k)),255); draw(t,f.c,0,int(960*k),k); im.paste(t,(int(10+i*960*k),int(10+r*1120*k)))
    im.save(out)
if __name__=='__main__':
    import sys,collections
    C=collections.Counter(); bad=[]; d={}
    for i in range(11172):
        try: n,p=pick(*key(i)); C[n]+=1; d.setdefault((n,p),[]).append(chr(0xAC00+i))
        except Exception as e: bad.append((chr(0xAC00+i),repr(e)))
    print(sorted(C.items()),'문제',len(bad),bad[:8],'같은 모양',[v for v in d.values() if len(v)>1][:6]); sheet(sys.argv[2:],sys.argv[1])
