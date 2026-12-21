"""과감하게 민 벌들. 짜임은 han.py에서 물려받고, 벌마다 규칙 하나를 모든 글자에 똑같이 건다."""
import math
from pathops import Path,PathOp
from han import *
from vec import minus,union
def grow(p,d):
    """볼록한 토막마다 변을 d만큼 바깥으로 민 모양"""
    o=Path(); P=o.getPen()
    for c in p.contours:
        f=[]
        for q in flatten(c):
            if not f or math.dist(f[-1],q)>1: f.append(q)
        if len(f)>1 and math.dist(f[0],f[-1])<=1: f.pop()
        A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(f,f[1:]+f[:1]))
        if abs(A)<50: continue
        if A<0: f.reverse()
        E=[]
        for a,b in zip(f,f[1:]+f[:1]):
            u=((b[0]-a[0]),(b[1]-a[1])); n=math.hypot(*u); u=(u[0]/n,u[1]/n)
            if E and abs(E[-1][1][0]*u[1]-E[-1][1][1]*u[0])<.02: continue
            E.append(((a[0]+u[1]*d,a[1]-u[0]*d),u))
        Q=[]
        for (a,u),(b,v) in zip(E[-1:]+E[:-1],E):
            k=u[0]*v[1]-u[1]*v[0]
            if abs(k)<.02: continue
            t=((b[0]-a[0])*v[1]-(b[1]-a[1])*v[0])/k; Q.append((a[0]+u[0]*t,a[1]+u[1]*t))
        if len(Q)<3: continue
        P.moveTo(Q[0]); [P.lineTo(q) for q in Q[1:]]; P.closePath()
    return o
class Halo:
    """구슬과 세모는 늘 온전한 한 알. 닿자의 획이 스치면 획이 같은 폭(halo)만큼 비켜 난다"""
    halo=22; marks=None
    def mark(s,p,way='',y=0):
        """p가 비워 둘 자리. 보에 얹힌 것은 보의 바깥쪽만 센다"""
        if s.marks is None or p.bounds[2]<=p.bounds[0]: return
        s.marks.append((way,op(p,rect(-900,y,3000,3000) if way=='u' else rect(-900,-3000,3000,y),PathOp.INTERSECTION) if way else p))
    def draw(s,o):
        s.marks=[]; l,t=o['l'],o['t']      # 첫닿자를 가장 먼저 그린다. ㄱ 안에 앉을 ㅗㅛ의 자리를 그 ㄱ의 다리(leg)에서 재기 때문이다
        try:
            C=(o['cx0'],o['c0'],o['cx1'],o['c1']); th=o['th']; b=s.jamo(l,C,o['tc'],th,o['ty']); v=(s.beam(o,C) if o['hv'] else [])+(s.stem(o,C) if o['vv'] else []); M=s.marks
            f=s.jamo(t,(o['fx0'],o['f0'],o['fx1'],o['f1']),o['tf'],th,'T') if t else []
            up=last(l) in 'ㄱㅋㅅㅈㅊ' and l not in 'ㄲㅆㅉ'; dn=t and first(t) in 'ㄴㅂ'      # 사이로 들어가는 자리에서만 기둥 알을 비켜 난다
            b=s.cede(b,[p for w,p in M if not w or w=='u' and up]); f=s.cede(f,[p for w,p in M if w=='d' and dn])
        finally: s.marks=None
        return s.union(b+f+v)
    def cede(s,ps,far):
        if not(ps and far): return ps
        far=union(far); return [s.crumb(minus(p,far)) for p in ps]
    def wide(s,p): a,b,c,d=p.bounds; h=s.halo; return op(grow(p,h),rect(a-h,b-h,c+h,d+h),PathOp.INTERSECTION)      # 뾰족한 끝에서도 h만큼만
    def crumb(s,p):
        o=Path(); P=o.getPen(); [c.draw(P) for c in p.contours if abs(c.area)>900]; return o
# ───────── 굽은관체: 짧은 획은 크기가 늘 같은 동그란 구슬(『훈민정음』 해례본의 점), 굽은 곳은 온전한 원과 반원, ㅁ과 ㅂ은 바닥이 같은 컵
class Orb(Halo,Tube):
    tv,th=86,70; bead=bulk=80     # 구슬의 반지름
    arm=.17; GAP=.12; UL,UT=.2,.12; r=80
    twin=84                       # ㅔㅖ의 두 기둥 사이
    alm=1.6                       # 받침 위 ㅗㅜ의 구슬이 보 밖으로 나오는 키(반지름에 대한 몫)
    def cir(s,x,y,r): return ell(x,y,r,r)
    def size(s,th): return s.bead*max(.8,min(1,(th/s.th)**.55))      # 획이 가늘어지는 만큼만 조금 준다
    def gapx(s): return s.slit*.5
    def _stack(s,l,hv,t,ty,th,c,under,open_l):
        r=super()._stack(l,hv,t,ty,th,c,under,open_l); b=s.size(th); e=last(l); old=r['sum']
        if hv and e in 'ㅇㅎ': r['l']+=c*(.62 if e=='ㅇ' else .5)
        if t and last(t) in 'ㅇㅎ': r['t']+=c*(.5 if t=='ㅇ' else .35)
        if hv and hv in 'ㅗㅛ' and e not in 'ㄱㅋ': r['stub']=max(r['stub'],b*(s.alm if t else 1.86)+(s.halo+2 if l in 'ㅆㅉ' else s.gapx()))
        if hv and hv in 'ㅗㅛ' and e in 'ㄱㅋ' and (l in DBL or t and l=='ㅋ'): r['stub']=max(r['stub'],b*(s.alm if t else 1.86)+s.gapx())
        if hv and hv in 'ㅜㅠ': r['stub']=max(r['stub'],b*2+s.slit*.5 if under else b*s.alm+s.gapx() if t else b*1.86)
        r['sum']=r['l']+r['t']+r['stub']+r['g']+r['g2']+(th if hv else 0); return r
    tuck=0                        # 구슬에 귀를 물리던 ㄴ의 끝을 당기는 길이: 받침 위 ㅕㅖ 앞에서 60, 겹받침 위 ㅓ 앞에서 34
    def draw(s,o): s.r=s.size(o['th']); s.z=s.r/s.bead; s.tuck=0 if o['l']!='ㄴ' or not o['t'] or o['hv'] else 60 if o['vv'] in('ㅕ','ㅖ') else 34 if o['vv'] in('ㅓ','ㅔ') and o['t'] in DBL else 0; return super().draw(o)
    def jamo(s,j,b,tv,th,pos):
        if s.tuck and j=='ㄴ' and pos[:1]=='R': b=(b[0],b[1],b[2]-s.tuck,b[3])
        return super().jamo(j,b,tv,th,pos)
    def span(s,vv,tv,W): return s.bead*1.84 if vv in 'ㅐㅒ' else s.twin
    def rung(s,x0,y,x1,ha): return s.cir((x0+x1)/2,y,(x1-x0)/2+6)
    def twig(s,x0,y,x1,ha,way): r=s.r; x=x0+r*.86 if way=='r' else x1-r*.86; s.mark(s.cir(x,y,r+s.halo)); return s.cir(x,y,r)
    def armpos(s,o,C,y0,y1):
        q=super().armpos(o,C,y0,y1)
        if o['under']: return [o['b0']-s.slit*.5-s.r]
        if len(q)==2: m=(q[0]+q[1])/2; d=max(abs(q[0]-q[1])/2,s.r+s.slit*.3); q=[m+d,m-d]
        return q
    def post(s,x0,y0,x1,y1,way):
        """보에 얹거나 매단 구슬. 자리가 모자라면 작아지지 않고 보에 잠긴다"""
        c=(x0+x1)/2; r=s.r; h=y1-y0; d=min(h-r,r*.86); cy=y0+d if way=='u' else y1-d; p=s.cir(c,cy,r); s.mark(s.cir(c,cy,r+s.halo),way,y0 if way=='u' else y1)
        if d<r*.4: p=op(p,rect(c-2*r,y0-s.now*.5,c+2*r,y1+r) if way=='u' else rect(c-2*r,y0-r,c+2*r,y1+s.now*.5),PathOp.INTERSECTION)
        return p
    now=70
    def beam(s,o,C): s.now=o['th']; return super().beam(o,C)
    neck=False                    # ㅈㅊ의 다리는 보 속까지 파고든다
    def legs(s,x0,y0,x1,y1,ax,k,tv,th,kr=1):
        """Tube의 ㅅ과 같되, 납작할수록 처음부터 비스듬히 내려온다. 끝은 늘 현보다 눕혀 한쪽으로만 굽게 한다"""
        h=y1-y0; c=(ax-x0)/h; e=max(0,c-.62); ua=(-.62*e,-1); wa=min(s.wt(ua,tv,th),h*.6); V=unit(ua); n=min(-ua[0]*wa*1.06+6,(th-6)*math.hypot(*ua)) if s.neck else 0; A=(ax-V[0]*n,y1-abs(V[0])*wa/2-V[1]*n); q=1.6-.42*min(1,max(0,c-.5)); g=c*q
        for _ in range(12): u=(-g,-1); w=min(s.wt(u,tv,th),h*.6); B=s.foot(x0,y0,-1,u,w); g=max(.25,(A[0]-B[0])/max(20,A[1]-B[1])*q)
        a=s.pipe(A,ua,B,u,wa,w,.4,.4); d=math.hypot(B[0]-A[0],B[1]-A[1]); U=unit(u); P=bez(A,(A[0]+V[0]*d*.4,A[1]+V[1]*d*.4),(B[0]-U[0]*d*.4,B[1]-U[1]*d*.4),B,k*.95)
        c=(x1-P[0])/(P[1]-y0); m=min(1,max(0,c-.7)); v0=(c*(.5+.34*m),-1); q=1.5-.34*m; g=c*q
        for _ in range(12): v=(g,-1); f=min(s.wt(v,tv,th),h*.6); E=s.foot(x1,y0,1,v,f); g=max(.3,(E[0]-P[0])/max(20,P[1]-E[1])*q)
        return [a,s.pipe(P,v0,E,v,min(s.wt(v0,tv,th),f*1.1)*.94,f,.36,.42)]
    def jj(s,b,tv,th,pos):
        s.neck=True
        try: return super().jj(b,tv,th,pos)
        finally: s.neck=False
    def ss(s,j,b,tv,th,pos):
        """두 ㅅ은 ㄲ ㅃ처럼 확실히 뗀다"""
        s.neck=j=='ㅉ'
        try:
            x0,y0,x1,y1=b; w=x1-x0; out=[]; k=min(.4,.2+.2*(y1-y0)/w); g=s.part/2
            if j=='ㅉ': out=[s.bar(x0+w*.03,y1-th,x1-w*.03,y1)]; y1=y1-th+2
            m=x0+w*.485; return out+s.legs(x0,y0,m-g,y1,x0+(m-g-x0)*.6+tv*.1,k,tv,th)+s.legs(m+g,y0,x1,y1,m+g+(x1-m-g)*.52+tv*.1,k,tv,th)
        finally: s.neck=False
    part=26                       # ㅆㅉ의 두 ㅅ 사이
    def reach(s,o,C,x,tv): y=super().reach(o,C,x,tv); return C[1]-s.halo-2 if o['l'] in 'ㅆㅉ' else y if last(o['l']) in 'ㄱㅋㅅㅈㅊ' and o['l']!='ㄲ' else min(y,C[1]-s.gapx())
    def drop(s,o,x,tv): return o['f1']+s.gapx() if o['t']!='ㄴ' else super().drop(o,x,tv)
    def half(s,x0,y0,x1,y1,tv,th,side):
        """한쪽이 반원인 ㄷ 꼴의 관. side는 반원이 있는 쪽"""
        h=y1-y0; w=x1-x0; r=min(h/2,w*.72); f=1 if side=='l' else -1; X=x0 if side=='l' else x1; E=x1 if side=='l' else x0; k=.5523
        p=Path(); P=p.getPen(); rx,ry=r,h/2; ix,iy=max(4,rx-tv),max(4,ry-th); m=(y0+y1)/2
        P.moveTo((E,y1)); P.lineTo((X+f*rx,y1)); P.curveTo((X+f*rx*(1-k),y1),(X,m+ry*k),(X,m)); P.curveTo((X,m-ry*k),(X+f*rx*(1-k),y0),(X+f*rx,y0)); P.lineTo((E,y0)); P.lineTo((E,y0+th))
        P.lineTo((X+f*rx,y0+th)); P.curveTo((X+f*(rx-ix*k),y0+th),(X+f*tv,m-iy*k),(X+f*tv,m)); P.curveTo((X+f*tv,m+iy*k),(X+f*(rx-ix*k),y1-th),(X+f*rx,y1-th)); P.lineTo((E,y1-th)); P.closePath(); return p
    def jd(s,b,tv,th,pos): x0,y0,x1,y1=b; return [s.half(x0,y0,x1,y1,tv,th,'l')]
    def jt(s,b,tv,th,pos): x0,y0,x1,y1=b; m=(y0+y1)/2; return s.jd(b,tv,th,pos)+[s.bar(x0+tv*.5,m-th/2,x1-(x1-x0)*.04,m+th/2)]
    def jr(s,b,tv,th,pos): x0,y0,x1,y1=b; m=(y0+y1)/2; return s.snake(x0,y0,x1,y1,m,tv,th,'r')
    def snake(s,x0,y0,x1,y1,m,tv,th,up,a=0):
        """반원 둘을 맞물린 ㄹ(up='r')과 S(up='l'). 가운데 줄은 반원이 시작되는 곳에서 멈춰 모서리가 튀어나오지 않는다. a는 위 반원을 줄이는 몫"""
        w=x1-x0; hu,hl=y1-m+th/2,m+th/2-y0; ru,rl=min(hu/2,(w-a)*.72),min(hl/2,w*.72); lo='l' if up=='r' else 'r'
        if up=='r': p=s.half(x0,m-th/2,x1-a,y1,tv,th,'r'); q=s.half(x0,y0,x1,m+th/2,tv,th,'l'); l,r=sorted((x0+rl,x1-a-ru)); p=minus(p,rect(x0-9,m-th/2-1,l,m+th/2+1)); q=minus(q,rect(r,m-th/2-1,x1+9,m+th/2+1))
        else: p=s.half(x0,m-th/2,x1-a,y1,tv,th,'l'); q=s.half(x0,y0,x1,m+th/2,tv,th,'r'); l,r=sorted((x0+ru,x1-rl)); p=minus(p,rect(r,m-th/2-1,x1+9,m+th/2+1)); q=minus(q,rect(x0-9,m-th/2-1,l,m+th/2+1))
        return [p,q]
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1=b; R=min((x1-x0)*.8,(y1-y0)*.74)
        if pos[:1]!='R': return [s.L([(x0,y1-th/2),(x1-tv/2,y1-th/2,'r'),(x1-tv/2,y0)],tv,th,R)]
        return super().jg(b,tv,th,pos)
    def jn(s,b,tv,th,pos): x0,y0,x1,y1=b; return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1,y0+th/2)],tv,th,min((y1-y0)*.8,(x1-x0)*.62))]
    def jb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=s.cross(y0,y1,th)+(y1-y0)*.03; w=x1-x0; R=min(w/2,(y1-y0)*.56)
        return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1-tv/2,y0+th/2,'r'),(x1-tv/2,y1)],tv,th,R),s.bar(x0+tv/2,m-th/2,x1-tv/2,m+th/2)]
    def jm(s,b,tv,th,pos):
        x0,y0,x1,y1=b; return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1-tv/2,y0+th/2,'r'),(x1-tv/2,y1)],tv,th,min((x1-x0)/2,(y1-y0)*.5)),s.bar(x0+tv/2,y1-th,x1-tv/2,y1)]
    cap=1.42                      # 납작한 자리의 ㅇ: 반원 둘 사이에 곧은 토막을 넣어 너비를 높이의 이 몫까지 늘인다. 자리가 높으면 온전한 원
    def oval(s,h): return max(1,min(s.cap,1+(480-h)/110*(s.cap-1)))
    def jo(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; c,m=(x0+x1)/2,(y0+y1)/2; w=min(w,h*s.oval(h)); h=min(h,w); r=min(w,h)/2; t=min((tv+th)/2,r*.47)
        p=rect(c-w/2,m-h/2,c+w/2,m+h/2,(r,r,r,r)); q=r-t; i=rect(c-w/2+t,m-h/2+t,c+w/2-t,m+h/2-t,(q,q,q,q)); i.reverse(); i.draw(p.getPen()); return [p]
    def jh(s,b,tv,th,pos): x0,y0,x1,y1=b; p,y=s.top(b,tv,th,pos); return p+[s.bar(x0,y-th,x1,y)]+s.jo((x0,y0,x1,y-th-s.slit*.5),tv,th,pos)
    def top(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; r=s.r*(.92 if '2' not in pos and tv>s.tv*.6 else .74); v=max(r*.95,min(r*1.86,(y1-y0)*.2)); return [op(s.cir(c,y1-r,r),rect(c-2*r,y1-v-th*.5,c+2*r,y1+9),PathOp.INTERSECTION) if v<r*1.6 else s.cir(c,y1-r,r)],y1-v
# ───────── 세모꼴: 곡선을 하나도 쓰지 않는다. ㅇ은 마름모, ㅅ은 ∧, 곁줄기와 꼭지는 크기와 각도가 늘 같은 검은 세모
class Delta(Halo,Semo):
    tv,th=108,96; lean=.2; ease=.16; GAP=.1; UL,UT=.2,.12; arm=.18; ext=0
    cone=158,112; bulk=112        # 세모의 높이와 밑변의 절반
    z=1; alm=.8                   # alm: 받침 위 ㅗㅜ의 세모가 보 밖으로 나오는 키(온전한 세모에 대한 몫)
    flat=2.0; hg=22               # 마름모 너비의 한도(높이에 대한 몫), ㅎ의 가로획과 마름모 사이
    def _stack(s,l,hv,t,ty,th,c,under,open_l):
        r=super()._stack(l,hv,t,ty,th,c,under,open_l); b=s.cone[0]*s.zoom(th); e=last(l); g=s.slit*.5
        if hv and e in 'ㅇㅎ': r['l']+=c*.42
        if t and last(t) in 'ㅇㅎ': r['t']+=c*.32
        if hv and hv in 'ㅗㅛ' and (e not in 'ㄱㅋ' or l in DBL or t and l=='ㅋ'): r['stub']=max(r['stub'],b*(s.alm if t else .95)+(s.halo+2 if l in 'ㅆㅉ' else g))
        if hv and hv in 'ㅜㅠ': r['stub']=max(r['stub'],s.cone[1]*s.zoom(th)*2+g if under else b*s.alm+g if t else b)
        r['sum']=r['l']+r['t']+r['stub']+r['g']+r['g2']+(th if hv else 0); return r
    def zoom(s,th): return max(.78,min(1,(th/s.th)**.5))
    vv_=l_=''
    def draw(s,o): s.z=s.zoom(o['th']); s.vv_=o['vv']; s.l_=o['l']; return super().draw(o)
    def jamo(s,j,b,tv,th,pos):
        """ㅓ의 세모가 귀를 얕게 물던 첫소리는 아예 닿지 않게 당긴다. 세모가 깊이 무는 ㄴ은 늘여서 한 빗면으로 벤다"""
        if pos[:1]=='R' and j==s.l_ and s.vv_ in 'ㅓㅔㅕㅖ' and s.vv_: b=(b[0],b[1],b[2]+(-12 if j!='ㄴ' else 30 if s.vv_ in 'ㅕㅖ' else -38),b[3])
        return super().jamo(j,b,tv,th,pos)
    def wide(s,p):
        if s.l_!='ㄴ' or s.vv_ not in('ㅕ','ㅖ'): return super().wide(p)
        x0,y0,x1,y1=p.bounds; a=x1-x0; q=(y1-y0)/2; k=s.halo*math.hypot(a,q)/q; g=q/a; y=(y0+y1)/2; X=x0-k; return tri((X,y),(X+900,y+900*g),(X+900,y-900*g))
    def twig(s,x0,y,x1,ha,way):
        a,q=s.cone[0]*s.z,s.cone[1]*s.z
        if s.vv_ in('ㅔ','ㅖ'): k=1-s.near/s.cone[0]; a*=k; q*=k
        if s.room: k=min(1,s.room/q); a*=k; q*=k
        p=tri((x0,y+q),(x0+a,y),(x0,y-q)) if way=='r' else tri((x1,y+q),(x1-a,y),(x1,y-q)); s.mark(s.wide(p)); return p
    def span(s,vv,tv,W): return s.cone[0]*.74 if vv in 'ㅐㅒ' else s.twin
    twin,near=84,30               # ㅔㅖ의 두 기둥 사이, 그 세모를 줄이는 길이(꼭짓점은 두고 밑변만 옮긴다)
    def _cols(s,o,f):
        a=s.arm
        if o['vv'] in('ㅔ','ㅖ'): s.arm=a-s.near/(s.W*.95)
        try: super()._cols(o,f)
        finally: s.arm=a
    def rung(s,x0,y,x1,ha): q=(x1-x0)*s.cone[1]/s.cone[0]; return tri((x0,y+q),(x1,y),(x0,y-q))
    def armpos(s,o,C,y0,y1):
        q=Han.armpos(s,o,C,y0,y1); s.room=0; w=s.cone[1]*s.z
        if o['under']: return [o['b0']-s.slit*.4-w]
        if len(q)==2:
            m=(q[0]+q[1])/2; k=s.span(o['vv'],0,s.W)/s.cone[0] if o['vv']=='ㅒ' else 1; d=max(abs(q[0]-q[1])/2,min(w*k+s.slit*.3,(y1-y0)*.23)); s.room=d-s.slit*.15; e=min(w*k,s.room)+2; m=max(y0+d+e,min(m,y1-d-e)) if y1-y0>2*(d+e) else (y0+y1)/2; q=[m+d,m-d]
        else: m=q[0]; q=[max(y0+w+2,min(m,y1-w-2)) if y1-y0>2*w+4 else (y0+y1)/2]
        return q
    def cone_(s,c,y,top,way,sink):
        """보의 가장자리 y에 앉은 세모. 자리(top)가 모자라면 작아지지 않고 보에 잠긴다"""
        a,q=s.cone[0]*s.z,s.cone[1]*s.z; f=1 if way=='u' else -1; v=min(a,abs(top-y)); w=q*v/a; p=tri((c-w,y),(c,y+f*v),(c+w,y)); s.mark(grow(p,s.halo),way,y); return p
    def post(s,x0,y0,x1,y1,way): c=(x0+x1)/2; return s.cone_(c,y0,y1,'u',0) if way=='u' else s.cone_(c,y1,y0,'d',0)
    def reach(s,o,C,x,tv): return C[1]-s.halo-2 if o['l'] in 'ㅆㅉ' else C[1]-s.slit*.4 if o['l']=='ㄲ' else super().reach(o,C,x,tv) if last(o['l']) in 'ㄱㅋㅅㅈㅊ' else min(super().reach(o,C,x,tv),C[1]-s.slit*.4)
    def drop(s,o,x,tv): return o['f1']+s.slit*.4 if o['t']!='ㄴ' else super().drop(o,x,tv)
    def inner(s,o,C): return s.leg(C[1]+(C[3]-C[1])*.12)-o['tc']*.6-s.slit
    def beam(s,o,C): return Han.beam(s,o,C)
    def k(s,b,f=1): return min(s.lean*f*(b[2]-b[0]),(b[3]-b[1])*.42)
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1=b; h=y1-y0; w=x1-x0
        dx={'R':.6,'RT':.56,'R2':.46,'RT2':.46,'T':.3,'T2':.26}.get(pos,.26)*(w-tv); dx=min(dx,h*(.66 if pos[:1]=='R' else .46))
        e=math.hypot(tv,th*dx/h); s.leg=lambda y:x1-e/2-(y1-y)*dx/h
        return [s.poly([(x0,y1),(x1,y1),(x1-dx,y0),(x1-dx-e,y0),(x1-e-dx*th/h,y1-th),(x0,y1-th)],'sharp')]
    def taper(s,b,f=1): return min(s.ease*f*(b[2]-b[0]),(b[3]-b[1])*.36*f)
    def eased(s,f,fn,*a):
        k=s.k; s.k=lambda b,g=1:s.taper(b,f)
        try: return fn(*a)
        finally: s.k=k
    def jm(s,b,tv,th,pos): return s.eased(1,super().jm,b,tv,th,pos)
    def jb(s,b,tv,th,pos): return s.eased(1.1,super().jb,b,tv,th,pos)
    def jp(s,b,tv,th,pos): return s.eased(.9,super().jp,b,tv,th,pos)
    def bb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; t=min(tv,(x1-x0)/4.6); c=(x0+x1)/2; return s.eased(.5,super().jb,b,t,th,pos)+[s.bar(c-t*.5,y0+th/2,c+t*.5,y1)]
    def wedge(s,x0,y0,x1,y1,ax,tv,th):
        """∧"""
        h=y1-y0; el=math.hypot(tv,th*(ax-x0)/h); er=math.hypot(tv,th*(x1-ax)/h); room=(x1-x0)-s.slit*1.3; z=min(1,room/(el+er)); el*=z; er*=z
        P=isect((x0+el,y0),(ax+el,y1),(x1-er,y0),(ax-er,y1)); return s.poly([(x0,y0),(ax,y1),(x1,y0),(x1-er,y0),P,(x0+el,y0)],'sharp')
    def js(s,b,tv,th,pos): x0,y0,x1,y1=b; return [s.wedge(x0,y0,x1,y1,(x0+x1)/2,tv,th)]
    def jj(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; return [s.bar(x0+w*.04,y1-th,x1-w*.04,y1),s.wedge(x0,y0,x1,min(y1,y1-th*.35),(x0+x1)/2,tv,th)]
    def ss(s,j,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; out=[]
        if j=='ㅉ': out=[s.bar(x0+w*.03,y1-th,x1-w*.03,y1)]; y1=y1-th*.35
        m=(x0+x1)/2; t=min(tv,w*.15); h=y1-y0; e=t*.5
        for _ in range(8): e=math.hypot(t,th*(w/4+e/2)/h)/2      # 가운데 발은 바깥 발 하나의 굵기로 온전히 겹친다
        return out+[s.wedge(x0,y0,m+e,y1,(x0+m+e)/2,t,th),s.wedge(m-e,y0,x1,y1,(x1+m-e)/2,t,th)]
    def jo(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c,m=(x0+x1)/2,(y0+y1)/2; a,q=(x1-x0)/2,(y1-y0)/2; a=min(a,q*s.flat); q=min(q,a*1.45); d=a*q/math.hypot(a,q); t=min((tv+th)/2,d*(.56-.06*max(0,min(1,(a/q-1.3)/.5)))); f=1-t/d
        p=tri((c,m+q),(c+a,m),(c,m-q),(c-a,m)); tri((c,m+q*f),(c-a*f,m),(c,m-q*f),(c+a*f,m)).draw(p.getPen()); return [p]
    def jh(s,b,tv,th,pos):
        x0,y0,x1,y1=b; p,y=s.top(b,tv,th,pos); return p+[s.bar(x0,y-th,x1,y)]+s.jo((x0,y0,x1,y-th-s.hg),tv,th,pos)
    def top(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; a,q=s.cone[0]*s.z*(.8 if '2' in pos else 1),s.cone[1]*s.z*(.8 if '2' in pos else 1); v=max(a*.5,min(a*.82,(y1-y0)*.17)); return [tri((c-q*v/a,y1-v-1),(c,y1),(c+q*v/a,y1-v-1))],y1-v
class DeltaLight(Delta): hg=24; twin,near=92,36; tone=.6,.82,1.14; tv,th=36,36; gr,grx=1.1,1.3; slit=44; GAP=.13; vh=1.15; arm=.165; cone=124,66; bulk=66; fill=.1; share=False; UL,UT,rise=.19,.12,.42; lace=True
# ───────── 모깎기체: 꺾이는 곳은 45도로, 맞닿는 곳은 곧게, 모두 같은 폭의 틈을 낸다. 철판을 접고 따낸 듯한 글자
class Miter(Han):
    cw=26; R=92; slit=28
    def miter(s,p,ix,iy,sx,sy,tv,th,ri=0):
        """p의 안쪽 모서리 (ix,iy)에서 (sx,sy) 쪽 바깥 모서리까지 45도 틈. ri는 안쪽 모서리를 깎은 크기"""
        if s.raw is not None: s.raw.append(('slit',ix,iy,sx,sy,tv,th,ri)); return p
        return minus(p,s.gash(ix,iy,sx,sy,tv,th,ri))
    def gash(s,ix,iy,sx,sy,tv,th,ri=0):
        m=min(tv,th); c=s.cw; a=c*.5+ri*.8+2; e=c*.5+1; q=.70711; X=lambda d,n:(ix+sx*d*q-sy*n*q,iy+sy*d*q+sx*n*q)
        L=m/q; return orient(tri(X(-a,-c/2),X(L+e,-c/2),X(L+e,c/2),X(-a,c/2)))
    # Stripe는 줄 칸에 앉힌 다음에 틈과 귀를 딴다. 그래서 깎지 않은 획과 깎을 자리를 따로 내준다
    plan_={}; raw=None; hollow=False
    def draw(s,o): p=super().draw(o); s.plan_[id(p)]=(s,o,p.bounds); return p
    def plain(s,o):
        """틈도 모서리도 깎지 않은 글자와 깎을 자리들: ('slit',x,y,sx,sy,tv,th,ri) 또는 ('cut' 'fill',x,y,ua,ub,R,세로변 저쪽 끝의 y)"""
        s.raw=[]
        try: return super().draw(o),list({tuple(round(v,1) if isinstance(v,float) else v if not isinstance(v,tuple) else tuple(round(w,4) for w in v) for v in m):m for m in s.raw}.values())
        finally: s.raw=None
    def poly(s,pts,corner=None):
        if s.raw is None or corner=='sharp': return super().poly(pts,corner)
        n=len(pts); q=[(a[0],a[1],a[2] if len(a)>2 else 0) for a in pts]; ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))
        for i,(x,y,r) in enumerate(q):
            if r<1.5: continue
            a,b=q[i-1],q[(i+1)%n]; la,lb=math.hypot(a[0]-x,a[1]-y),math.hypot(b[0]-x,b[1]-y); ua=((a[0]-x)/la,(a[1]-y)/la); ub=((b[0]-x)/lb,(b[1]-y)/lb)
            turn=(x-a[0])*(b[1]-y)-(y-a[1])*(b[0]-x); out=(turn*ar>0)!=s.hollow; s.raw.append(('cut' if out else 'fill',x,y,ua,ub,r,a[1] if abs(a[1]-y)>abs(b[1]-y) else b[1]))
        return super().poly([a[:2] for a in q],'sharp')
    def L(s,pts,tv,th,R=None):
        p=super().L(pts,tv,th,R); r=s.ri(s.R if R is None else R,tv,th)
        for a,b,c in zip(pts,pts[1:],pts[2:]):
            sx=1 if (a[0]-b[0])+(c[0]-b[0])<0 else -1; sy=1 if (a[1]-b[1])+(c[1]-b[1])<0 else -1      # 바깥 모서리 쪽
            p=s.miter(p,b[0]-sx*tv/2,b[1]-sy*th/2,sx,sy,tv,th,r if len(b)>2 else 0)
        return p
    def box(s,x0,y0,x1,y1,tv,th,R=0,ri=None):
        r=s.ri(R,tv,th) if ri is None else ri
        if s.raw is None: p=super().box(x0,y0,x1,y1,tv,th,R,ri)
        else:
            p=s.poly([(x0,y0,R),(x1,y0,R),(x1,y1,R),(x0,y1,R)]); s.hollow=True; q=s.poly([(x0+tv,y0+th,r),(x0+tv,y1-th,r),(x1-tv,y1-th,r),(x1-tv,y0+th,r)]); s.hollow=False; q.draw(p.getPen())
        for sx,X in((-1,x0+tv),(1,x1-tv)):
            for sy,Y in((-1,y0+th),(1,y1-th)): p=s.miter(p,X,Y,sx,sy,tv,th,r)
        return p
    # ㅁ의 틈은 ㄱ과 ㄴ이 꺾이는 두 자리에만 낸다. 네 귀를 다 트면 속공간이 좁을 때 봉투(⊠)로 읽힌다. ㅇ은 넷 그대로라 둘이 또렷이 갈린다
    def jm(s,b,tv,th,pos):
        x0,y0,x1,y1=b; h=y1-y0; w=x1-x0; k=min(1,max(.62,(h-2*th)/(h*.46))); th=min(th,max(h*.34,th*.86)); tv=max(min(th,w*.3),min(tv*k,w*.3)); p=Han.box(s,x0,y0,x1,y1,tv,th)
        for sx,X,sy,Y in((1,x1-tv,1,y1-th),(-1,x0+tv,-1,y0+th)): p=s.miter(p,X,Y,sx,sy,tv,th)
        return [p]
    def jo(s,b,tv,th,pos):      # 작은 ㅇ도 속공간이 먼저
        x0,y0,x1,y1=b; h=y1-y0; w=x1-x0; k=min(1,max(.78,(h-2*th)/(h*.4))); return super().jo(b,min(tv*k,w*.3),min(th,max(h*.34,th*.8)),pos)
    def jr(s,b,tv,th,pos):      # 겹받침의 좁은 ㄹ
        w=b[2]-b[0]; h=b[3]-b[1]; return super().jr(b,min(tv,w*.36),min(th,max(h*.21,th*.78)),pos) if w<400 else super().jr(b,tv,th,pos)
    square=True                # ㄸ의 등은 깎지 않는다. 깎으면 좁은 ㄷ 둘이 ㅇ 둘로 읽힌다
    def jd(s,b,tv,th,pos):
        if not(s.square and pos[-1:]=='2'): return super().jd(b,tv,th,pos)
        R,s.R=s.R,0
        try: return super().jd(b,tv,th,pos)
        finally: s.R=R
    def tailed(s,x0,y0,x1,y1,tv,th,dx,dy,R,r): return s.miter(super().tailed(x0,y0,x1,y1,tv,th,dx,dy,R,r),x1-tv,y1-th,1,1,tv,th,r)
    def jg(s,b,tv,th,pos):
        r=super().jg(b,tv,th,pos); x0,y0,x1,y1=b
        return r if pos[:1]=='R' else [s.miter(r[0],x1-tv,y1-th,1,1,tv,th,s.ri(s.R,tv,th))]
    def twig(s,x0,y,x1,ha,way):
        return s.bar(x0+1+s.cw,y-ha/2,x1,y+ha/2) if way=='r' else s.bar(x0,y-ha/2,x1-1-s.cw,y+ha/2)
    def rung(s,x0,y,x1,ha): return s.bar(x0+1+s.cw*(x1-x0>s.cw*2.4),y-ha/2,x1,y+ha/2)
    post2,arm2,beside=.83,.9,0      # ㅐㅔ: 두 기둥의 굵기와 팔 길이의 몫(첫닿자에 너비를 돌려준다), 두 기둥 사이의 아랫한도
    def _cols(s,o,f):
        if o['vv'] not in tuple('ㅐㅒㅔㅖ'): return super()._cols(o,f)
        a=s.tv,s.arm; s.tv*=s.post2; s.arm*=s.arm2
        try: super()._cols(o,f)
        finally: s.tv,s.arm=a
    def span(s,vv,tv,W): return max(s.beside,super().span(vv,tv,W))
    pair=.48; leg2=.52         # ㅆ: 두 ㅅ의 사이, 삐침의 굵기
    def fork(s,flat): return min(.42,.2+.2*flat)
    def crumb(s,p):
        o=Path(); P=o.getPen(); [c.draw(P) for c in p.contours if abs(c.area)>600]; return o
    chin=44                    # 받침 있는 글자에서 짧은 기둥 토막의 최소 높이
    pant=.62                   # ㅍ에서 두 보 사이의 아랫한도(가로줄기 굵기에 대한 몫)
    knob=0                     # ㅎㅊ 꼭지의 최소 높이
    low=.66                    # 받침 없는 글자에서 짧은 기둥 토막의 높이(가로줄기 굵기에 대한 몫)
    def _stack(s,l,hv,t,ty,th,c,under,open_l):
        r=super()._stack(l,hv,t,ty,th,c,under,open_l)
        for k,j in(('l',l),('t',t)):      # ㅍ의 두 보 사이는 보 굵기의 .62배 위로: 틈 하나와 다리가 들어갈 자리
            if j and 'ㅍ' in DBL.get(j,j): q=max(r[k],th*(2+s.pant)); r['sum']+=q-r[k]; r[k]=q
        if hv and hv in 'ㅗㅛㅜㅠ' and not t:
            q=max(r['stub'],s.low*th+s.cw*(1 if hv in 'ㅜㅠ' else 2 if last(l) not in 'ㄱㅋㅅㅈㅊ' else 1.4)); r['sum']+=q-r['stub']; r['stub']=q
        elif hv and hv in 'ㅗㅛㅜㅠ' and not under:      # 받침이 있어도 토막은 제 키를 지키고 위아래로 틈을 하나씩 둔다
            q=max(r['stub'],s.chin+s.cw+1+(s.cw if hv in 'ㅜㅠ' or l in 'ㅆㅉ' or hv=='ㅛ' and last(l) in 'ㅅㅈㅊ' or last(l) not in 'ㄱㅋㅅㅈㅊ' else s.slit if l=='ㄲ' and not(s.lace and ty=='BT') else 0)); r['sum']+=q-r['stub']; r['stub']=q
        return r
    hit=free=False
    def post(s,x0,y0,x1,y1,way):
        """받침이 있든 없든 보에서도 닿자에서도 같은 틈만큼 떨어진 토막"""
        g=s.cw; a=min(g,y1-y0-2)
        if s.hit: y0,y1=(y0,y1-a-1) if way=='u' else (y0+a+1,y1)
        y0,y1=(y0+g+1,y1) if way=='u' else (y0,y1-g-1)
        return s.bar(x0,y0,x1,max(y0+4,y1))
    def beam(s,o,C):
        s.free=not o['t'] or o['under']; r=super().beam(o,C)
        if o['hv'] and o['hv'] in 'ㅗㅛ' and last(o['l']) in 'ㅅㅈㅊ':      # 기둥 머리는 두 다리의 빗면을 따라 깎아 같은 폭의 틈을 낸다
            far=union([grow(q,s.cw) for q in s.jamo(o['l'],C,o['tc'],o['th'],o['ty'])]); r=r[:1]+[s.root(minus(q,far),1) for q in r[1:]]
        if o['hv'] and o['hv'] in 'ㅜㅠ' and o['t'] and not o['under']:           # 받침 쪽도 마찬가지
            if o['hv']=='ㅜ' and o['vv'] and o['t']=='ㄴ': r[1]=r[1].transform(1,0,0,1,max(0,o['fx0']+o['tf']+s.cw+2-r[1].bounds[0]),0)      # ㄴ 기둥을 비켜 선다
            far=union([grow(q,s.cw) for q in s.jamo(o['t'],(o['fx0'],o['f0'],o['fx1'],o['f1']),o['tf'],o['th'],'T')]); r=r[:1]+[s.root(minus(q,far),-1) for q in r[1:]]
        return r
    def stem(s,o,C):      # ㅓ 곁줄기도 초성에서 같은 틈만큼 떨어진다
        r=super().stem(o,C)
        if o['vv'] in 'ㅓㅕㅔㅖ' and not o['under']: far=union([grow(q,s.cw) for q in s.jamo(o['l'],C,o['tc'],o['th'],o['ty'])]); r=[minus(q,far) for q in r]
        return r
    def root(s,p,k):      # 깎고 남은 부스러기는 버리고 보 쪽 토막만 남긴다
        C=sorted(p.contours,key=lambda c:min(y*k for _,y in flatten(c))); o=Path(); P=o.getPen()
        if C: C[0].draw(P)
        return o
    def reach(s,o,C,x,tv):
        y=super().reach(o,C,x,tv); j=last(o['l']); s.hit=y>=C[1] and j not in 'ㄱㅋㅅㅈㅊ'
        if j in 'ㅅㅈㅊ' and o['l'] not in DBL and o['hv']=='ㅗ' and not s.free: y=max(y,C[1]+min((C[3]-C[1])*.5,o['th']))      # 다리 사이로 들어가는 만큼 들어간다
        return y
    def drop(s,o,x,tv): s.hit=True; return super().drop(o,x,tv)
    def jt(s,b,tv,th,pos):
        x0,y0,x1,y1=b; tv,th=s.slim(b,tv,th,.36,.23); i=(x1-x0)*.04; m=(y0+y1)/2; return s.jd(b,tv,th,pos)+[s.bar(x0+tv+s.cw,m-th/2,x1-i,m+th/2)]
    def jb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; tv,th=s.slim(b,tv,th,.3,.25); m=s.cross(y0,y1,th); return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1-tv/2,y0+th/2,'r'),(x1-tv/2,y1)],tv,th),s.bar(x0+tv+s.cw,m-th/2,x1-tv/2,m+th/2)]
    def slim(s,b,tv,th,a,c): w=b[2]-b[0]; return (min(tv,w*a),min(th,max((b[3]-b[1])*c,th*.78))) if w<400 else (tv,th)      # 겹받침처럼 좁은 칸
    def js(s,b,tv,th,pos): return super().js(b,*s.slim(b,tv,th,.36,1),pos)
    def bb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; m=s.cross(y0,y1,th); t=tv*.55; g=s.cw if c-t-x0-tv>s.cw*2 else -2
        return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1-tv/2,y0+th/2,'r'),(x1-tv/2,y1)],tv,th),s.bar(c-t,y0+th/2,c+t,y1),s.bar(x0+tv+g,m-th/2,c,m+th/2),s.bar(c+t+g,m-th/2,x1-tv/2,m+th/2)]
    def jk(s,b,tv,th,pos):
        r=super().jk(b,tv,th,pos); r[1]=minus(r[1],orient(r[0].transform(1,0,0,1,-s.cw*1.1,0))); r[1]=minus(r[1],orient(r[0])); return r
    def jp(s,b,tv,th,pos):      # 다리는 아래 보에 붙이고 위 보에서만 틈을 둔다
        x0,y0,x1,y1=b; w=x1-x0; t=tv*.94; o=max(w*.05,min(w*.2,(w-2.6*t)/2)); i=w*.04; g=min(s.cw,(y1-y0-2*th)*.45)
        return [s.bar(x0+i,y1-th,x1-i,y1),s.bar(x0,y0,x1,y0+th),s.bar(x0+o,y0+th-2,x0+o+t,y1-th-g),s.bar(x1-o-t,y0+th-2,x1-o,y1-th-g)]
    def legs(s,x0,y0,x1,y1,ax,k,tv,th,kr=1):
        r=super().legs(x0,y0,x1,y1,ax,k,tv,th,kr)      # 왼 삐침의 오른쪽 가장자리를 따라 오른 내림을 떼어 낸다
        h=y1-y0; e=tv
        for _ in range(6): d=ax-x0-e/2; e=math.hypot(tv,th*d/h)
        g=s.cw*math.hypot(1,d/h); r[1]=minus(r[1],tri((x0-400*d/h-50,y0-400),(x0+e+g-400*d/h,y0-400),(ax+e/2+g+400*d/h,y1+400),(ax-e/2-50,y1+400)))
        return r
    def jj(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; i=w*.045; h=y1-th-y0; flat=h/w; return [s.bar(x0+i,y1-th,x1-i,y1)]+s.legs(x0,y0,x1,y1-th-s.cw,x0+w*.54+tv*.1,min(.3,.08+.17*flat),tv,th)
    def ss(s,j,b,tv,th,pos):
        x0,y0,x1,y1=b
        if j=='ㅉ': w=x1-x0; return [s.bar(x0+w*.03,y1-th,x1-w*.03,y1)]+s.ss('ㅆ',(x0,y0,x1,y1-th-s.cw),tv,th,pos)
        # 꼴이 같은 ㅅ 둘. 왼 삐침 둘은 나란하고, 앞 내림은 뒤 삐침에서 같은 틈만큼 떨어진다
        w=x1-x0; h=y1-y0; p=w*s.pair; T=min(tv,(p-s.cw*2)*s.leg2); H=min(th,T*1.1); d=(w-p)*.56-T*.1; a=s.legs(x0,y0,x1-p,y1,x0+d,s.fork(h/w),T,H); c=s.legs(x0+p,y0,x1,y1,x0+p+d,s.fork(h/w),T,H)
        return [a[0],s.crumb(minus(a[1],grow(c[0],s.cw)))]+c
    def top(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; k=max(s.knob+s.cw,th*.62+s.cw*.6,min((y1-y0)*.12,th*.9+s.cw)); w=max(tv,th); return [s.bar(c-w/2,y1-k+s.cw,c+w/2,y1)],y1-k
class MiterLight(Miter):
    tone=.6,.82,1.14; tv,th=66,60; gr,grx=.8,.9; slit=38; GAP=.14; R=42; share=False; vh=1.3; arm=.16; lace=True; cw=24; low=1.25; knob=45; square=False
    post2,arm2,beside=.88,1,100      # 두 기둥 사이를 넓혀 글줄에 검은 기둥으로 서지 않게
# ───────── 질주체: 왼쪽 끝이 모두 바람에 깎인 칼날. 기둥 밑도 비스듬히 자른다
class Blade(Race):
    tv,th=186,148; cut=1.8; slit=24; gr=.42
    out=o_=8                      # 가로획의 왼쪽 끝이 칼날로 더 뻗는 길이. 겹닿자의 뒤쪽에서는 사이가 좁아 뻗지 않는다
    lip_,in_=26,40                # ㄷㅌ의 윗줄 칼날: 자리 밖으로 lip_, 기둥을 안으로 in_ 들여 길이를 얻는다. ㅁ은 ㅇ과 갈리게 네모로 둔다
    post2,arm2=.82,.8             # ㅔㅐ의 두 기둥과 팔
    def bar(s,x0,y0,x1,y1): return rect(x0,y0,x1,y1)
    def hd(s,x0,y0,x1,y1): x0-=s.o_; d=min((y1-y0)*s.cut,(x1-x0)*.5); return s.poly([(x0,y1),(x1,y1),(x1,y0),(x0+d,y0)],'sharp')
    def lip(s,x0,x1,y1,tv,th,o): return [s.poly([(x0-o,y1),(x1,y1),(x1,y1-th),(x0,y1-th)],'sharp')]
    def double(s,j,b,tv,th,pos):
        if j=='ㅃ' or j in 'ㅆㅉ': return super().double(j,b,tv,th,pos)
        x0,y0,x1,y1=b; a,c=DBL[j]; m,n=s.split(j,b,tv,pos); ya=y0+(y1-y0)*.07 if j=='ㄲ' and pos=='R' else y0; r=s.jamo(a,(x0,ya,m,y1),tv,th,pos+'2')
        try: s.o_=0; return r+s.jamo(c,(n,y0,x1,y1),tv,th,pos+'2')
        finally: s.o_=s.out
    def _cols(s,o,f):
        if o['vv'] not in('ㅐ','ㅒ','ㅔ','ㅖ'): return super()._cols(o,f)
        tv,arm=s.tv,s.arm
        try: s.tv,s.arm=tv*s.post2,arm*s.arm2; return super()._cols(o,f)
        finally: s.tv,s.arm=tv,arm
    def beam(s,o,C):
        r=super().beam(o,C); r[0]=s.hd(o['hx0'],o['b0'],o['hx1'],o['b1'])
        if len(r)>1: r=r[:1]+s.settle(o,C,r[1:])
        return r
    def dots(s,ps):
        """획의 둘레를 촘촘한 점으로"""
        Q=[]
        for c in s.union(ps).contours:
            f=flatten(c); z=[]
            for a,b in zip(f,f[1:]+f[:1]): n=max(1,int(math.dist(a,b)/5)); z+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
            if z: Q.append(z)
        return Q
    near=()
    def stem(s,o,C):
        if o['vv'] in 'ㅓㅕㅔㅖ' and not o['under']: s.near=[p for z in s.dots(s.jamo(o['l'],C,o['tc'],o['th'],o['ty'])) for p in z]
        try: return super().stem(o,C)
        finally: s.near=()
    def settle(s,o,C,ps,far=19,hold=22):
        """짧은 기둥은 닿자의 획 하나하나와 hold보다 넓게 겹치거나 far보다 멀리 뗀다. 어중간하면 옆으로 밀거나 끝을 물린다"""
        up=o['hv'] in 'ㅗㅛ'; t=o['t']
        if not up and not t: return ps
        j=s.jamo(o['l'],C,o['tc'],o['th'],o['ty']) if up else s.jamo(t,(o['fx0'],o['f0'],o['fx1'],o['f1']),o['tf'],o['th'],'T'); Q=s.dots(j)
        def bad(x0,y0,x1,y1):
            for z in Q:
                i=[x for x,y in z if x0<x<x1 and y0<y<y1]
                if i and max(i)-min(i)>=hold: continue
                if i or min(math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1)) for x,y in z)<far: return True
            return False
        out=[]
        for p in ps:
            x0,y0,x1,y1=p.bounds; best=None
            for d in sorted(((abs(dx)+dy*1.5,dx,dy) for dx in range(-60,61,4) for dy in range(0,61,6))):
                _,dx,dy=d; a=(x0+dx,y0,x1+dx,y1-dy) if up else (x0+dx,y0+dy,x1+dx,y1)
                if a[3]-a[1]<18 or a[0]<o['hx0']+70 or a[2]>o['hx1']: continue
                if not bad(*a): best=a; break
            out.append(s.bar(*best) if best else p)
        return out
    def armpos(s,o,C,y0,y1):
        """받침이 있으면 곁줄기도 받침과 제 틈만큼 뗀다. ㅕㅑ는 머리와 두 곁줄기 사이가 남게 놓고, 자리가 모자라면 곁줄기를 가늘게 한다"""
        q=super().armpos(o,C,y0,y1); s.hk=1; ha=o['th']*.94
        if o['under'] or not o['t']: return q
        lo=o['f1']+s.slit
        if len(q)==1: return [max(q[0],lo+ha/2)]
        top=y1-max(34,(y1-lo)*.14); s.hk=min(1,(top-lo)*.36/ha); h=ha*s.hk; g=max(abs(q[0]-q[1]),h*1.72); g=min(g,top-lo-h); m=min(max(sum(q)/2,lo+(h+g)/2),top-(h+g)/2); return [m+g/2,m-g/2]
    hk=1
    def rung(s,x0,y,x1,ha): return super().rung(x0,y,x1,ha*s.hk)
    def twig(s,x0,y,x1,ha,way):
        ha*=s.hk
        if way=='r': return s.bar(x0,y-ha/2,x1,y+ha/2)
        d=lambda: min(ha*.6,(x1-x0)*.5)      # 짧은 획이라 칼날은 밑만 비스듬히, 덩어리는 남긴다
        for _ in range(12):      # 닿자에 너무 다가선 곁줄기는 끝을 물린다
            if not any(y-ha/2-19<b<y+ha/2+19 and math.hypot(max(x0+max(0,(y+ha/2-b)*d()/ha)-a,0),max(b-y-ha/2,y-ha/2-b,0))<19 for a,b in s.near): break
            x0+=4
        return s.poly([(x0,y+ha/2),(x1,y+ha/2),(x1,y-ha/2),(x0+d(),y-ha/2)],'sharp')
    def reach(s,o,C,x,tv):
        """ㅗ 기둥의 머리: ㅋ에는 확실히 붙이고 ㅅㅈㅊ 다리와는 제 틈만큼 뗀다"""
        y=super().reach(o,C,x,tv); j=last(o['l']); th=o['th']
        if o['l'] in DBL: return y
        if j in 'ㅅㅈㅊ': return max(o['b1']+16,y-(28 if o['t'] else 22))
        if j=='ㅋ' and o['t']: h=C[3]-C[1]; bot=C[3]-th-(h-2*th)*.46-th; return bot+4 if bot-y<24 else y
        return y
    def jd(s,b,tv,th,pos):
        x0,y0,x1,y1=b; i=min(s.in_,(x1-x0-tv)*.13) if s.o_ else 0; r=super().jd((x0+i,y0,x1,y1),tv,th,pos)
        return r+s.lip(x0+i,x0+i+tv,y1,tv,th,i+(s.lip_ if s.o_ else 13))
    def jo(s,b,tv,th,pos):
        """ㅇ은 모를 크게 깎은 여덟모: ㅁ과 작은 크기에서도 갈린다"""
        x0,y0,x1,y1=b; tv=min(tv,(x1-x0-s.slit*s.hole)/2); m=min(x1-x0,y1-y0); q=min(x1-x0-2*tv,y1-y0-2*th); R=min(165,m*(.36 if s.cap_ else .44)); return [s.box(*b,tv,th,R,max(min(R-.29*(tv+th),80,q*.36),min(q*.26,45)))]
    cap_=False
    def jh(s,b,tv,th,pos):      # ㅎ의 동그라미는 작아서 모를 덜 깎는다
        s.cap_=True
        try: return super().jh(b,tv,th,pos)
        finally: s.cap_=False
    def spread(s,x0,y0,x1,y1,ax,tv,th,up=0):
        """납작한 ㅅㅈㅊ: 오른 다리도 꺾지 않고 곧은 빗다리로 내려 ㄱ과 갈린다. 다리 사이를 높이 판다"""
        h=y1-y0; w=x1-x0; e=tv
        for _ in range(6): d=ax-x0-e/2; e=min(math.hypot(tv,th*d/h),w*.31)
        g=d/h; z=min(e*.4,h*.16); L=s.poly([(ax-e/2+up*g,y1+up),(ax+e/2+up*g,y1+up),(x0+e+z*g,y0+z),(x0,y0)],'sharp')
        ya=y1; xa=ax+e/2; f=min(e*.94,w*.29); q=(x1-xa)/(ya-y0); R=s.poly([(xa,ya),(x1,y0),(x1-f,y0),(x1-f-q*h*.62,y0+h*.62),(xa-e*.5,ya-e*.1)],'sharp'); return [L,R]
    def js(s,b,tv,th,pos):
        if pos[:1] not in s.low_ or '2' in pos: return super().js(b,tv,th,pos)
        x0,y0,x1,y1=b; return s.spread(x0,y0,x1,y1,x0+(x1-x0)*.52,tv,th)
    low_='TBUM'
    def boots(s,x0,y0,x1,y1,ax,k,tv,th,up=0):
        """up: ㅈㅊㅉ의 왼 삐침은 윗줄 칼날 속까지 올라가 붙는다. 삐침 밑은 기둥 밑처럼 빗금"""
        r=super().boots(x0,y0,x1,y1,ax,k,tv,th); h=y1-y0; w=x1-x0; e=tv
        for _ in range(6): d=ax-x0-e/2; e=min(math.hypot(tv,th*d/h),w*.43)
        g=d/h; z=min(e*.4,h*.16); r[0]=s.poly([(ax-e/2+up*g,y1+up),(ax+e/2+up*g,y1+up),(x0+e+z*g,y0+z),(x0,y0)],'sharp'); return r
    def jj(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; r=[s.hd(x0+w*.02,y1-th,x1-w*.02,y1)]; return r+(s.spread(x0,y0,x1,y1-th+2,x0+w*.52,tv,th,th*.7) if pos[:1] in s.low_ and '2' not in pos else s.boots(x0,y0,x1,y1-th+2,x0+w*.56,.16,tv,th,th*.7))
    def ss(s,j,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; out=[]; k=.3; up=0
        if j=='ㅉ': out=[s.hd(x0+w*.02,y1-th,x1-w*.02,y1)]; y1=y1-th+2; k=.16; up=th*.7
        m=x0+w*.5; g=s.slit*.5; return out+s.boots(x0,y0,m-g,y1,x0+(m-g-x0)*.58,k,tv,th,up)+s.boots(m+g,y0,x1,y1,m+g+(x1-m-g)*.58,k,tv,th)
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1=b; h=y1-y0; R=s.R; dx={'R':.3,'RT':.3,'R2':.2,'RT2':.2}.get(pos,0)*(x1-x0-tv); e=math.hypot(tv,th*dx/h); g=dx/h; s.leg=lambda y:x1-tv/2-(y1-y)*g; d=min(th*s.cut,(x1-x0-e+s.o_)*.9); x0-=s.o_
        return [s.poly([(x0,y1),(x1,y1,R),(x1-dx,y0),(x1-dx-e,y0),(x1-e-g*th,y1-th),(x0+d,y1-th)])]
    def jr(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=(y0+y1)/2; a,c=m-th/2,m+th/2; R=s.R; d=min(th*s.cut,(x1-x0-tv+s.o_)*.9); o=s.o_
        return [s.poly([(x0-o,y1),(x1,y1,R),(x1,a),(x0+tv,a),(x0+tv,y0+th),(x1,y0+th),(x1,y0),(x0,y0,R),(x0,c),(x1-tv,c),(x1-tv,y1-th),(x0-o+d,y1-th)])]
    horn=.31                      # ㅂ의 가로획은 제 키의 이 몫까지만: 좁은 자리에서도 뿔과 속공간이 남아 ㅁ과 헷갈리지 않는다
    def cross(s,y0,y1,th): return y0+th+(y1-y0-2*th)*.42+th/2
    def jb(s,b,tv,th,pos): return super().jb(b,tv,min(th,(b[3]-b[1])*s.horn),pos)
    def bb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; return s.jb(b,tv,th,pos)+[s.bar(c-tv*.55,y0+9,c+tv*.55,y1)]
    def pole(s,x0,y0,x1,y1): d=min((x1-x0)*.42,(y1-y0)*.2); return s.poly([(x0,y1),(x1,y1),(x1,y0+d),(x0,y0)],'sharp')

# 0.700 (2026-12-21 하람: 물과 먹, 글과 자의 회색조가 너무 다르다): 굽은관체, 모깎기체, 질주체는 획 굵기를 지키고 틈을 줄인다.
# 농도 맞추기는 굵기를 글자마다 바꾸므로 아주 약하게만 건다. 세모꼴(Delta)은 하람이 괜찮다고 해서 그대로 둔다
for _C in(Orb,Miter,MiterLight,Blade): _C.FLEX=.6; _C.tone=(.25,.95,1.05)
for _C in(Miter,Blade): _C.THCAP=.88
# 0.700b (2026-12-21 하람: 조형적인 재미를 포기하지 마, 회색조는 고르게 하되): 벌마다 성격을 한 걸음 더 민다
Blade.cut=2.8; Blade.out=Blade.o_=40          # 질주체: 칼날을 길게, 왼쪽으로 더 뻗게
Miter.cw=16; Miter.R=150                      # 모깎기체 Bold, Stripe: 틈은 가늘게, 모는 크게 깎는다(하람이 시안 C를 고름)
MiterLight.cw=15; MiterLight.R=68             # 모깎기체 Light도 같은 몫으로
# 1.0 개선은 벌 묶음마다 따로 적는다(2026-12-21, 에이전트 셋이 나눠 맡음)
import os as _os
for _f in('push_bm.py','push_od.py'): exec(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),_f)).read())
