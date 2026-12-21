# 굽은관체(Orb)와 세모꼴(Delta, DeltaLight) 1.0 개선. bold.py 끝에서 bold의 이름 공간으로 실행된다. 이 두 벌을 맡은 사람만 고친다
# (2026-12-21) 굽은관체: 구슬 크기(80)와 0.700의 회색조는 그대로 두고, ㅅㅈㅊ의 다리를 굽은 관답게 휘게 한다.
# 세모꼴: 성격은 그대로, ㅎ ㅇ이 겹친 글자의 작은 마름모만 테를 굵게 해서 홍 훙 흖이 옅어지지 않게 한다

# ───── 굽은관체: ㅅㅈㅊ 다리. 0.700까지는 거의 곧은 빗금이어서 ㄱ의 꼬리, ㄴ ㅁ의 굽이와 따로 놀았다.
# 꼭짓점에서는 곧게 내려오다가 발끝에서 크게 휘어 바닥에 눕는다(ㄱ의 꼬리를 좌우로 편 꼴). fl: 왼 다리와 오른 다리 끝을 현보다 눕히는 몫, 시작과 끝 손잡이 길이
Orb.fl=(3.0,2.7,.52,.28)      # 0.700은 (1.6,1.5,.4,.4)
def _orb_legs(s,x0,y0,x1,y1,ax,k,tv,th,kr=1):
    h=y1-y0; c=(ax-x0)/h; e=max(0,c-.62); ua=(-.62*e,-1); wa=min(s.wt(ua,tv,th),h*.6); V=unit(ua); n=min(-ua[0]*wa*1.06+6,(th-6)*math.hypot(*ua)) if s.neck else 0
    A=(ax-V[0]*n,y1-abs(V[0])*wa/2-V[1]*n); q=s.fl[0]-.42*min(1,max(0,c-.5)); g=c*q; h1,h2=s.fl[2],s.fl[3]
    for _ in range(12): u=(-g,-1); w=min(s.wt(u,tv,th),h*.6); B=s.foot(x0,y0,-1,u,w); g=max(.25,(A[0]-B[0])/max(20,A[1]-B[1])*q)
    a=s.pipe(A,ua,B,u,wa,w,h1,h2); d=math.hypot(B[0]-A[0],B[1]-A[1]); U=unit(u); P=bez(A,(A[0]+V[0]*d*h1,A[1]+V[1]*d*h1),(B[0]-U[0]*d*h2,B[1]-U[1]*d*h2),B,k*.95)
    c=(x1-P[0])/(P[1]-y0); m=min(1,max(0,c-.7)); v0=(c*(.5+.34*m),-1); q=s.fl[1]-.34*m; g=c*q
    for _ in range(12): v=(g,-1); f=min(s.wt(v,tv,th),h*.6); E=s.foot(x1,y0,1,v,f); g=max(.3,(E[0]-P[0])/max(20,P[1]-E[1])*q)
    return [a,s.pipe(P,v0,E,v,min(s.wt(v0,tv,th),f*1.1)*.94,f,.36,.42)]
Orb.legs=_orb_legs

# ───── 세모꼴: 마름모 테. 테 굵기는 획 굵기와 마름모 속 거리의 몫(rk) 가운데 작은 쪽. 작은 마름모(ㅎ 속, 받침 ㅇ)에서는 몫이 먼저 걸려 테가 가로줄기의 절반쯤까지 가늘어졌다.
# 한글에서만 몫을 0.56에서 0.64로 올린다. 로마자(pos 'A')는 그대로. Light는 테가 획 굵기에서 먼저 걸리므로 달라지지 않는다
Delta.rk=.64
def _delta_jo(s,b,tv,th,pos):
    x0,y0,x1,y1=b; c,m=(x0+x1)/2,(y0+y1)/2; a,q=(x1-x0)/2,(y1-y0)/2; a=min(a,q*s.flat); q=min(q,a*1.45); d=a*q/math.hypot(a,q)
    t=min((tv+th)/2,d*((.56 if pos=='A' else s.rk)-.06*max(0,min(1,(a/q-1.3)/.5)))); f=1-t/d
    p=tri((c,m+q),(c+a,m),(c,m-q),(c-a,m)); tri((c,m+q*f),(c-a*f,m),(c,m-q*f),(c+a*f,m)).draw(p.getPen()); return [p]
Delta.jo=_delta_jo

# ═════ 2차(0.900): 1차 결과를 다시 재고 본 뒤 고친 것
# 굽은관체 1) ㅝ ㅞ(뭐 웬 줬)의 ㅓ 구슬은 보 밑에서 기둥 발치에 붙어 기둥의 발처럼 읽혔다. 이 자리(under)에서만 구슬을 기둥에서 조금 떼어 놓는다(중심을 반지름의 0.86배에서 1.3배 거리로)
Orb.ugap=1.3; Orb.und=False
_orb_draw1=Orb.draw
def _orb_draw2(s,o): s.und=o['under']; return _orb_draw1(s,o)
def _orb_twig(s,x0,y,x1,ha,way):
    r=s.r; x=x0+r*.86 if way=='r' else x1-r*(s.ugap if s.und else .86); s.mark(s.cir(x,y,r+s.halo)); return s.cir(x,y,r)
Orb.draw=_orb_draw2; Orb.twig=_orb_twig
# 굽은관체 2) 1차에서 휜 다리가 납작한 ㅆ ㅉ(쏟 쑥 쪽)에서는 물결처럼 낮게 출렁였다. 겹 ㅅ의 칸이 납작할수록(높이/너비 1.1에서 0.7로) 0.700의 곧은 다리 쪽으로 되돌린다
Orb.fa=(.7,1.1); Orb.dbl=False
_orb_legs1=Orb.legs; _orb_ss1=Orb.ss
def _orb_legs2(s,x0,y0,x1,y1,ax,k,tv,th,kr=1):
    if not s.dbl: return _orb_legs1(s,x0,y0,x1,y1,ax,k,tv,th,kr)
    a=(y1-y0)/max(1,x1-x0); t=max(0,min(1,(a-s.fa[0])/(s.fa[1]-s.fa[0]))); F=s.fl; s.fl=tuple(o+(n-o)*t for o,n in zip((1.6,1.5,.4,.4),F))
    try: return _orb_legs1(s,x0,y0,x1,y1,ax,k,tv,th,kr)
    finally: s.fl=F
def _orb_ss2(s,*a):
    s.dbl=True
    try: return _orb_ss1(s,*a)
    finally: s.dbl=False
Orb.legs=_orb_legs2; Orb.ss=_orb_ss2
# 세모꼴 Bold, Light) 기둥 옆 좁은 칸의 ㅇ(아 이 어 에 예)은 높이가 너비의 1.45배까지 서는 긴 마름모라서, 우 오 을의 납작한 마름모와 따로 놀았다.
# 한글에서만 높이를 너비의 1.2배로 묶는다. 로마자는 그대로 1.45
Delta.tall=1.2
def _delta_jo2(s,b,tv,th,pos):
    x0,y0,x1,y1=b; c,m=(x0+x1)/2,(y0+y1)/2; a,q=(x1-x0)/2,(y1-y0)/2; a=min(a,q*s.flat); q=min(q,a*(1.45 if pos=='A' else s.tall)); d=a*q/math.hypot(a,q)
    t=min((tv+th)/2,d*((.56 if pos=='A' else s.rk)-.06*max(0,min(1,(a/q-1.3)/.5)))); f=1-t/d
    p=tri((c,m+q),(c+a,m),(c,m-q),(c-a,m)); tri((c,m+q*f),(c-a*f,m),(c,m-q*f),(c+a*f,m)).draw(p.getPen()); return [p]
Delta.jo=_delta_jo2

# ═════ 3차(1.000): 2차 결과를 다시 재고 본 뒤 고친 것
# 굽은관체) 2차 뒤에도 가장 가는 축은 ㅎ 속 작은 ㅇ(흖 옳 쓿 끓)이었다. 테 굵기가 반지름의 0.47배에서 먼저 걸린다. 한글 ㅇ에서 0.55배로 올린다. 속은 열려 있다
Orb.ok=.55
def _orb_jo(s,b,tv,th,pos):
    x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; c,m=(x0+x1)/2,(y0+y1)/2; w=min(w,h*s.oval(h)); h=min(h,w); r=min(w,h)/2; t=min((tv+th)/2,r*s.ok)
    p=rect(c-w/2,m-h/2,c+w/2,m+h/2,(r,r,r,r)); q=r-t; i=rect(c-w/2+t,m-h/2+t,c+w/2-t,m+h/2-t,(q,q,q,q)); i.reverse(); i.draw(p.getPen()); return [p]
Orb.jo=_orb_jo
# 세모꼴 Bold) 2차에서 기둥 옆 마름모를 1.2배로 묶었더니 아 어의 먹이 오 우보다 옅어졌다(넓이 0.342에서 0.318, 0.333에서 0.307). 1.32배로 되돌려 가운데에 맞춘다
Delta.tall=1.32
# 세모꼴 Light) 세 벌 가운데 획 폭비가 가장 크다(1.35). 회색조 맞추기가 성긴 글자(고 노 구 누)를 1.14배까지 굵혀서다. 윗한도를 1.08로 낮춘다
DeltaLight.tone=(.6,.82,1.08)
