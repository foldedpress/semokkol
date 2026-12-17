"""한글의 규칙으로 다시 그린 로마자. 벌마다 한글에 건 규칙 하나를 그대로 건다.
굽은관체  온전한 원과 반원, 짧은 획은 구슬          (circle)
세모꼴    속이 빈 마름모, 짧은 획은 검은 세모         (delta)
모깎기체  꺾이는 곳은 45도 틈, 맞닿는 곳은 곧은 틈     (vec.strokes의 cw, knock)
질주체    왼쪽 끝은 칼날, 기둥 밑은 빗금             (blades)"""
import math
from vec import *
from bold import Orb,Delta,DeltaLight
from han import isect
def poly(*pts):
    p=Path(); P=p.getPen(); P.moveTo(pts[0]); [P.lineTo(q) for q in pts[1:]]; P.closePath(); return orient(p)
def shift(p,x=0,y=0): return p.transform(1,0,0,1,x,y)
# ───────── 굽은관체
def circle(t,h,C=700,X=540,DS=-190,r=74):
    O=Orb(); G={}; e=(t+h)/2; bar=lambda a,b,c,d:rect(a,b,c,d); L=lambda pts,R:O.L(pts,t,h,R); half=lambda a,b,c,d,s:O.half(a,b,c,d,t,h,s)
    bead=lambda x,y,q=r:ell(x,y,q,q); ring=lambda cx,cy,q,k=e:minus(ell(cx,cy,q,q),ell(cx,cy,q-k,q-k))
    def arch(x,w,y0,y1): q=w/2; return minus(rect(x,y0,x+w,y1,(q,q,0,0)),rect(x+t,y0-9,x+w-t,y1-h,(q-t,q-t,0,0)))      # 온전한 반원 지붕
    def cup(x,w,y0,y1): return orient(arch(x,w,0,y1-y0).transform(1,0,0,-1,0,y1))
    def dg(x0,y0,x1,y1,lo,hi):                       # 빗금. (x0,y0)과 (x1,y1)은 중심선
        s=math.hypot(x1-x0,y1-y0); w=e*s/abs(y1-y0)/2; k=(x1-x0)/(y1-y0); f=lambda y:x0+(y-y0)*k; return poly((f(lo)-w,lo),(f(lo)+w,lo),(f(hi)+w,hi),(f(hi)-w,hi))
    def vee(x,w,y0,y1): a=e*math.hypot(w/2,y1-y0)/(y1-y0)*1.02; return [dg(x+a/2,y1,x+w/2,y0+6,y0,y1),dg(x+w-a/2,y1,x+w/2,y0+6,y0,y1)]
    def twig(x,y): return bead(x+r*.86,y)             # 기둥 오른쪽에 붙은 구슬. ㅏ의 곁줄기와 같다
    m=C*.52; w=540
    G['A']=([arch(0,w,0,C),bar(t/2,C*.27,w-t/2,C*.27+h)],w)
    G['B']=([bar(0,0,t,C),half(t/2,m-h/2,425,C,'r'),half(t/2,0,460,m+h/2,'r')],460)
    G['C']=([half(0,0,530,C,'l')],530); G['D']=([bar(0,0,t,C),half(t/2,0,550,C,'r')],550)
    G['E']=([half(0,0,470,C,'l'),twig(t,C/2)],470); G['F']=([L([(t/2,0),(t/2,C-h/2,'r'),(430,C-h/2)],270),twig(t,C*.46)],430)
    G['G']=([half(0,0,400,C,'l'),bar(395,C-h,540,C),L([(340,h/2),(580-t/2,h/2,'r'),(580-t/2,C*.4)],190),bead(580-r*.9,C*.42)],580)
    G['H']=([bar(0,0,t,C),bar(500-t,0,500,C),bar(t/2,C*.5-h/2,500-t/2,C*.5+h/2)],500); G['I']=([bar(0,0,t,C)],t)
    G['J']=([minus(cup(0,400,0,C),rect(-9,C*.3,t+9,C+9))],400)
    def kk(H,w,x=t):
        y=H*.5; k=(H-y)/(w-x); a=e*math.hypot(w-x,H-y)/(H-y); return [clip(dg(x+a*.18,y,w-a/2,H,y-a,H),rect(x-9,y,w+200,H)),clip(dg(x+a*.18,y,w-a/2,0,0,y+a),rect(x-9,0,w+200,y+1)),bar(0,0,t,H)]
    G['K']=(kk(C,500),500); G['L']=([L([(t/2,C),(t/2,h/2,'r'),(420,h/2)],250)],420)
    q=(760+t)/2; G['M']=([arch(0,q,0,C),arch(760-q,q,0,C)],760); G['N']=([bar(0,0,t,C),arch(0,520,0,C)],520)
    R=C/2+6; G['O']=([ring(R,C/2,R)],2*R); a=(R-e*.5)*.7071; G['Q']=([ring(R,C/2,R),bead(R+a+14,C/2-a-14,r*1.05)],2*R)
    y=C*.4; G['P']=([bar(0,0,t,C),half(t/2,y,470,C,'r')],470); G['R']=([bar(0,0,t,C),half(t/2,y,470,C,'r'),L([(t,y+h/2),(480-t/2,y+h/2,'r'),(480-t/2,0)],200)],480)
    m=C*.515; G['S']=(O.snake(0,0,470,C,m,t,h,'l',20),470); G['T']=([bar(0,C-h,520,C),bar(260-t/2,0,260+t/2,C)],520)
    G['U']=([cup(0,520,0,C)],520); G['V']=(vee(0,580,0,C),580); G['W']=([cup(0,q,0,C),cup(760-q,q,0,C)],760)
    ex=lambda w,H:[dg(x,0,w-x,H,0,H) for x in(e*math.hypot(w*.85,H)/H/2,)]+[dg(w-x,0,x,H,0,H) for x in(e*math.hypot(w*.85,H)/H/2,)]
    G['X']=(ex(540,C),540); G['Y']=([cup(0,520,C*.36,C),bar(260-t/2,0,260+t/2,C*.36+h)],520)
    def zed(w,H): b=e*math.hypot(w*.8,H)/H/2; return [bar(0,H-h,w,H),bar(0,0,w,h),dg(b,h*.4,w-b,H-h*.4,h*.4,H-h*.4)]
    G['Z']=(zed(480,C),480)
    # 숫자
    w=470; G['0']=([minus(rect(0,0,w,C,(w/2,)*4),rect(t,h,w-t,C-h,(w/2-t,)*4))],w); x=r*1.86; G['1']=([bar(x,0,x+t,C),bead(x-r*.86,C-r*1.02)],x+t)
    m=C*.46; G['2']=([half(20,m-h/2,w,C,'r'),L([(60,m),(t/2,m,'r'),(t/2,0)],0),bar(0,0,w,h)],w); m=C*.53; G['3']=([half(30,m-h/2,430,C,'r'),half(0,0,w,m+h/2,'r')],w)
    G['4']=([L([(t/2,C),(t/2,C*.27+h/2,'r'),(500,C*.27+h/2)],200),bar(380-t/2,0,380+t/2,C*.62)],500); m=C*.55; G['5']=([bar(0,C-h,w-30,C),bar(0,m-h/2,t,C),half(t/2,0,w,m+h/2,'r')],w)
    R=234; six=[ring(R,R,R),O.L([(w*.93,C-h/2),(e/2,C-h/2,'r'),(e/2,R)],e,h,330)]; G['6']=(six,2*R); G['9']=([orient(p.transform(-1,0,0,-1,2*R,C)) for p in six],2*R)
    b=e*math.hypot(260,C)/C/2; G['7']=([bar(0,C-h,w-10,C),dg(w*.28,0,w-10-b,C-h*.4,0,C-h*.4)],w-10); a,b=178,212; G['8']=([ring(b,b,b),ring(b,C-a+2,a)],2*b)
    # 소문자
    R=X/2+3; o=ring(R,X/2,R); W=2*R
    G['o']=([o],W); G['a']=([o,bar(W-t,0,W,X)],W); G['b']=([o,bar(0,0,t,C)],W); G['d']=([o,bar(W-t,0,W,C)],W); G['p']=([o,bar(0,DS,t,X)],W); G['q']=([o,bar(W-t,DS,W,X)],W)
    G['g']=([o,L([(W-t/2,X),(W-t/2,DS+h/2,'r'),(70,DS+h/2)],190)],W); G['c']=([half(0,0,440,X,'l')],440)
    G['e']=([minus(o,rect(R,X/2-h/2-84,W+9,X/2-h/2)),bar(t/2,X/2-h/2,W-5,X/2+h/2)],W)
    w=470; G['n']=([bar(0,0,t,X),arch(0,w,0,X)],w); G['h']=([bar(0,0,t,C),arch(0,w,0,X)],w); G['u']=([bar(w-t,0,w,X),cup(0,w,0,X)],w)
    G['y']=([cup(0,w,0,X),L([(w-t/2,X),(w-t/2,DS+h/2,'r'),(50,DS+h/2)],180)],w)
    q=(720+t)/2; G['m']=([bar(0,0,t,X),arch(0,q,0,X),arch(720-q,q,0,X)],720); G['w']=([cup(0,q,0,X),cup(720-q,q,0,X)],720)
    G['i']=([bar(r-t/2,0,r+t/2,X-10),bead(r,X+32+r)],2*r); G['j']=([L([(260-r,X-10),(260-r,DS+h/2,'r'),(0,DS+h/2)],150),bead(260-r,X+32+r)],260); G['l']=([L([(t/2,C),(t/2,h/2,'r'),(220,h/2)],140)],220)
    G['r']=([bar(0,0,t,X),twig(t,X-r)],t+r*1.86); G['f']=([L([(t/2,0),(t/2,C-h/2,'r'),(290,C-h/2)],170),twig(t,X-r)],290); G['t']=([L([(t/2,C-24),(t/2,h/2,'r'),(270,h/2)],160),twig(t,X-r)],270)
    G['k']=([p for p in kk(X,440)[:2]]+[bar(0,0,t,C)],440); m=X*.515; G['s']=(O.snake(0,0,400,X,m,t,h,'l',15),400)
    G['v']=(vee(0,480,0,X),480); G['x']=(ex(460,X),460); G['z']=(zed(400,X),400)
    # 부호
    d=r*.9; D=lambda x,y:bead(x,y,d); com=lambda x,y:[D(x+d,y+d),clip(dg(x+d*1.5,y+d,x+d*.5,y-d*1.1,y-d*1.1,y+d),rect(-99,y-400,900,y+d*1.4))]
    G['.']=([D(d,d)],2*d); G[',']=(com(0,0),2*d); G[':']=([D(d,d),D(d,X-d)],2*d); G[';']=(com(0,0)+[D(d,X-d)],2*d); G['·']=([D(d,C*.43)],2*d); G['…']=([D(d+i*d*2.7,d) for i in range(3)],d*7.4)
    G['!']=([D(d,d),bar(d-t/2,2*d+50,d+t/2,C)],2*d); y=C*.45; G['?']=([half(130,y,420,C,'r'),bar(0,C-h,140,C),bar(130,2*d+45,130+t,y+h),D(130+t/2,d)],420)
    q=lambda x:[D(x+d,C-d),clip(dg(x+d*1.5,C-d,x+d*.5,C-d*3.1,C-d*3.1,C-d),rect(-99,0,2000,C-d*.6))]; G['’']=(q(0),2*d); G['”']=(q(0)+q(d*2.6),d*4.6); tn=lambda a:([orient(p.transform(-1,0,0,-1,a[1],2*C-d*3.1)) for p in a[0]],a[1]); G['‘']=tn(G['’']); G['“']=tn(G['”'])
    return G
# ───────── 세모꼴
def delta(H,t,h,C=700,X=500,DS=-190):
    """H: 한글 엔진(세모의 크기를 거기서 가져온다)"""
    G={}; e=(t+h)/2; light=t<60; a,q=H.cone[0]*.94,H.cone[1]*.94; bar=rect
    ov=15                                             # 뾰족한 끝은 작아 보여서 줄 밖으로 조금 넘친다
    def dia(x,y0,w,y1): return H.jo((x,y0-ov*(y0==0),x+w,y1+ov*(y1 in(C,X))),t,h,'A')[0]
    def dg(x0,y0,x1,y1,lo=None,hi=None):              # 왼쪽 아래 (x0,y0)에서 (x1,y1)까지. 좌표는 획의 가운데, 위아래는 수평으로 자른다
        lo=min(y0,y1) if lo is None else lo; hi=max(y0,y1) if hi is None else hi; w=math.hypot(t,h*(x1-x0)/(y1-y0))/2; k=(x1-x0)/(y1-y0); f=lambda y:x0+(y-y0)*k; return poly((f(lo)-w,lo),(f(lo)+w,lo),(f(hi)+w,hi),(f(hi)-w,hi))
    hw=lambda dx,dy:math.hypot(t,h*dx/dy)/2
    rt=lambda x,y,z=1:poly((x,y+q*z),(x+a*z,y),(x,y-q*z)); lt=lambda x,y,z=1:poly((x,y+q*z),(x-a*z,y),(x,y-q*z)); up=lambda x,y,z=1:poly((x-q*z,y),(x,y+a*z),(x+q*z,y)); dn=lambda x,y,z=1:poly((x-q*z,y),(x,y-a*z),(x+q*z,y))
    wed=lambda x,w,y0,y1:H.wedge(x,y0,x+w,y1,x+w/2,t,h); vee=lambda x,w,y0,y1:orient(wed(x,w,0,y1-y0).transform(1,0,0,-1,0,y1))
    def lean(x0,y0,y1,k): return poly((x0,y0),(x0+t,y0),(x0+t+k,y1),(x0+k,y1))      # 위로 갈수록 k만큼 오른쪽으로 기운 기둥
    def tip(x0,y0,y1,w,side,m=.5):                    # 옆으로 누운 ∧. 오른쪽(왼쪽)으로 뾰족하다
        c=y0+(y1-y0)*m; s=1 if side=='r' else -1; x1=x0+s*w; v=e*math.hypot(w,(y1-y0)/2)/((y1-y0)/2)*1.02
        k0=w/(c-y0); k1=w/(y1-c); b=h*math.hypot(1,1/k0)*.98; d=h*math.hypot(1,1/k1)*.98
        return poly((x0,y0),(x1,c),(x0,y1),(x0,y1-v/k1),(x1-s*v,c),(x0,y0+v/k0))
    B=lambda y0=0,y1=C,x=0:bar(x,y0,x+t,y1)
    w=600; i=C*.24; f=(w/2-hw(w/2,C))*i/C
    G['A']=([wed(0,w,0,C+ov*.7),bar(w*i/C/2+hw(w/2,C)*.9,i,w-w*i/C/2-hw(w/2,C)*.9,i+h)],w)
    G['B']=([B(),tip(t-1,C*.5-h*.34,C,401-t,'r'),tip(t-1,0,C*.5+h*.34,451-t,'r')],450); G['D']=([B(),tip(t-1,0,C,541-t,'r')],540)
    k=H.lean*C*.5; ell_=lambda w,y0,y1,k,top:[poly((0,y0),(t,y0),(t+k,y1),(k,y1)),bar(0,y0,w,y0+h)]+([bar(k,y1-h,w,y1)] if top else [])
    k=70; G['E']=([bar(0,C-h,430,C),bar(0,0,430,h),B(),rt(t-1,C/2)],430); G['F']=([bar(0,C-h,420,C),B(),rt(t-1,C*.47)],420)
    G['H']=([B(),B(x=500-t),bar(t/2,C*.5-h/2,500-t/2,C*.5+h/2)],500); G['I']=([B()],t); z=t*(1.5 if light else .2); G['J']=([B(x=2*q+z),bar(0,0,2*q+z+t,h),up(q,h-1)],2*q+z+t)      # 굵은 벌은 세모를 기둥 곁에 붙인다
    def kk(H_,w,y=.5): c=H_*y; b=hw(w-t,H_-c); return [clip(dg(t+b*.1,c,w-b,H_,c-99),rect(t-9,c,w+99,H_)),clip(dg(w-b,0,t+b*.1,c,0,c+99),rect(t-9,0,w+99,c+1))]
    G['K']=([B()]+kk(C,500),500); G['L']=([B(),bar(0,0,410,h)],410)
    u=hw(150,C); G['M']=([B(),B(x=700-t),vee(t*.35,700-t*.7,C*.16,C)],700); b=hw(300,C); G['N']=([B(),B(x=540-t),clip(dg(540-b*1.02,0,b*1.02,C),rect(0,0,540,C))],540)
    def edge(x0,y0,x1,y1,k):                          # 빗금 위에 앉은 세모. 바깥은 오른쪽 아래
        L=math.dist((x0,y0),(x1,y1)); u=((x1-x0)/L,(y1-y0)/L); n=(u[1],-u[0]); c=(x0+(x1-x0)*k,y0+(y1-y0)*k); i=min(t,h)*.3; return poly((c[0]-u[0]*q-n[0]*i,c[1]-u[1]*q-n[1]*i),(c[0]+n[0]*a,c[1]+n[1]*a),(c[0]+u[0]*q-n[0]*i,c[1]+u[1]*q-n[1]*i))
    w=720 if light else 740; G['O']=([dia(0,0,w,C)],w); G['Q']=([dia(0,0,w,C),edge(w/2,0,w,C/2,.52)],w)
    open_=lambda w,H_:clip(dia(0,0,w,H_),poly((-9,-29),(w*.7,-29),(w*.7,H_*.48),(w*.5,H_*.5),(w*.7,H_*.52),(w*.7,H_+29),(-9,H_+29)))      # C와 c: 오른쪽이 열린 마름모
    G['C']=([open_(w,C)],w*.7); y=C*.37; G['G']=([open_(w,C),clip(union([B(0,y+q,w*.7-t),lt(w*.7-t+1,y)]),poly((0,C*.5),(w/2,0),(w,C*.5),(w/2,C)))],w*.7)
    y=C*.36; G['P']=([B(),tip(t-1,y,C,451-t,'r')],450); b=hw(260,y); m=(C-y)/2/(451-t); G['R']=([B(),tip(t-1,y,C,451-t,'r'),clip(dg(474-b,0,t+e*.75,y+e*.9,0,C),poly((t,-9),(900,-9),(900,y),(t+(C-y)/2/m,y+(C-y)/2-e*.7),(t,y+e*.45)))],474)
    st=S(t,h,'sharp',0,kind='tri',dot='circle',arch=False,miter=3.2)
    def ess(w,y0,y1): return strokes([[(.96,1),(.17,1),(0,.6),(1,.4),(.83,0),(.04,0)]],(0,y0,w,y1),t,h,st)      # 세모꼴 ㄹ을 뒤집은 꼴
    G['S']=(ess(460,0,C),460); G['T']=([bar(0,C-h,520,C),B(x=260-t/2)],520); k=90; G['U']=([poly((0,C),(t,C),(t+k*.86,h),(520-t-k*.86,h),(520-t,C),(520,C),(520-k,0),(k,0))],520)
    G['V']=([vee(0,600,-ov*.7,C)],600); G['W']=([vee(0,450,-ov*.7,C),vee(450-hw(225,C)*1.5,450,-ov*.7,C)],900-hw(225,C)*1.5); ex=lambda w,H_:[dg(hw(w*.8,H_),0,w-hw(w*.8,H_),H_),dg(w-hw(w*.8,H_),0,hw(w*.8,H_),H_)]
    G['X']=(ex(560,C),560); G['Y']=([vee(0,560,C*.34,C),B(0,C*.5,280-t/2)],560); zed=lambda w,H_:[bar(0,H_-h,w,H_),bar(0,0,w,h),clip(dg(hw(w*.8,H_),0,w-hw(w*.8,H_),H_),rect(0,0,w,H_))]; G['Z']=(zed(490,C),490)
    def hook(w,c,y0,y1,x=0):                           # > 꼴로 꺾여 왼쪽 아래로 내려가는 획 (2와 ?의 머리)
        k1=w/(y1-c); v=e*math.hypot(w,y1-c)/(y1-c); g=e*math.hypot(w-x,c-y0)/(c-y0); y=lambda X:y1-h*math.hypot(1,1/k1)-X/k1; k2=(w-x)/(c-y0)
        P=isect((0,y(0)),(w,y(w)),(x+g,y0),(w+g-v*0,y0+(w-x)/k2)) if 0 else isect((0,y(0)),(w,y(w)),(x,y0+g/k2),(w-g,y0+(w-x)/k2)); return [clip(poly((0,y1),(w,c),(x+g,y0),(x,y0),(x,y0+1),P,(0,y(0))),rect(-9,y0,w+9,y1))]
    def zig(w,P):                                      # 꺾은줄. 양 끝은 왼쪽 선에서 곧게 자르고, 꼭짓점은 폭에 맞춘다
        tip_=lambda a,b,c:e/2/math.sin(abs(math.atan2(a[1]-b[1],a[0]-b[0])-math.atan2(c[1]-b[1],c[0]-b[0]))/2) if 1 else 0
        Q=[(x*w,y*C) for x,y in P]; s0=abs(Q[1][1]-Q[0][1])/w; s1=abs(Q[-1][1]-Q[-2][1])/w; Q[0]=(0,C-e/2*math.hypot(1,s0)); Q[-1]=(0,e/2*math.hypot(1,s1))
        for i in range(1,len(Q)-1):
            A_,B_,C_=Q[i-1],Q[i],Q[i+1]; g=abs(math.atan2(A_[1]-B_[1],A_[0]-B_[0])-math.atan2(C_[1]-B_[1],C_[0]-B_[0])); g=min(g,2*math.pi-g); k=e/2/math.sin(g/2)
            if B_[0]>A_[0]: Q[i]=(B_[0]-k,B_[1])
        a,b=Q[0],Q[1]; z,y=Q[-1],Q[-2]; Q=[(a[0]-(b[0]-a[0])*.5,a[1]-(b[1]-a[1])*.5)]+Q[1:-1]+[(z[0]-(y[0]-z[0])*.5,z[1]-(y[1]-z[1])*.5)]
        return clip(line(Q,e,e,st,None,9),rect(0,0,w,C))
    def hook2(w,c,y0,y1): return [tip(0,y0,y1,w,'r',(c-y0)/(y1-y0))]
    w=520; G['0']=([dia(0,0,w,C)],w); G['1']=([B(x=a),lt(a+1,C-q)],a+t); w=450
    b=hw(w*.8,C*.6); G['2']=(hook(w,C*.69,0,C)+[bar(0,0,w,h)],w)
    G['3']=([zig(w,[(0,1),(.9,.735),(.34,.508),(1,.262),(0,0)])],w); y=C*.2; b=hw(330,C-y); G['4']=([B(x=390-t),bar(0,y,390,y+h),rt(389,y+h/2),clip(dg(b*.9,y,390-t*.55,C),rect(0,y,390,C))],389+a)
    G['5']=([bar(0,C-h,w-30,C),bar(0,C*.5,t,C)]+[orient(p.transform(1,0,0,1,0,0)) for p in hook2(w,C*.33,0,C*.66)],w); w=500; y=C*.62; b=hw(w*.6,C-y*.5); o=list(dia(0,0,w,y).contours); fill=lambda c:(lambda p:(c.draw(p.getPen()),p)[1])(Path()); six=[minus(union([fill(o[0]),dg(b,y*.5,w*.6+b,C)]),orient(fill(o[1])))]; G['6']=(six,w); G['9']=([orient(p.transform(-1,0,0,-1,w,C)) for p in six],w)
    b=hw(280,C); G['7']=([bar(0,C-h,460,C),clip(dg(b+50,0,460-b*.9,C),rect(0,0,460,C))],460); G['8']=([dia(0,0,500,C*.56),dia(30,C*.56-e*.95*1.1,440,C)],500)
    dia2=lambda w,H_:poly((w/2,H_),(w,H_/2),(w/2,0),(0,H_/2))
    # 소문자
    w=X*1.02; o=dia(0,0,w,X); G['o']=([o],w); z=t*.5; G['a']=([dia(0,0,w,X),B(0,X,w-z)],w+z); G['b']=([dia(z,0,w,X),B(0,C)],w+z); G['d']=([o,B(0,C,w-z)],w+z); G['p']=([dia(z,0,w,X),B(DS,X)],w+z); G['q']=([o,B(DS,X,w-z)],w+z)
    G['g']=([o,B(DS,X,w-z),bar(60,DS,w+z,DS+h)],w+z); G['c']=([open_(w,X)],w*.7); iy=min(y for y in [p_[1] for p_ in flatten(list(o.contours)[1])]); G['e']=([minus(o,rect(w/2,max(iy+10,X*.2),w+9,X/2-h*.4)),clip(bar(0,X/2-h*.4,w,X/2+h*.6),dia2(w,X))],w)
    k=67; leg=lambda w:poly((w-t,0),(w,0),(w-k,X),(w-k-t,X)); nn=lambda w,H_:[bar(0,0,t,H_),bar(t*.5,X-h,w-k-t*.5,X),leg(w)]      # ㅂ의 빗금 기둥처럼 오른 다리가 벌어진다
    w=470; un=[orient(p.transform(-1,0,0,-1,w,X)) for p in nn(w,X)]; G['n']=(nn(w,X),w); G['h']=(nn(w,C),w); G['u']=(un,w); G['y']=(un+[B(DS,X,w-t),bar(50,DS,w,DS+h)],w)
    w=430; d=290; G['m']=(nn(w+d,X)+[leg(w)],w+d); G['w']=([vee(0,380,-ov*.7,X),vee(380-hw(190,X)*1.5,380,-ov*.7,X)],760-hw(190,X)*1.5)
    G['i']=([B(0,X-20,q-t/2),up(q,X+26)],2*q); G['j']=([B(DS,X-20,260-q-t/2),bar(0,DS,260-q+t/2,DS+h),up(260-q,X+26)],260); foot=poly((t-1,0),(t+a*.97,0),(t-1,q*1.15)); G['l']=([B(0,C),foot],t+a*.97)
    G['r']=([B(0,X),rt(t-1,X-q)],t+a); z=a*.67; G['f']=([B(x=z),poly((z+t-1,C),(z+t+a*1.25,C),(z+t-1,C-q*1.05)),rt(z+t-1,X-q*.8,.8),lt(z+1,X-q*.8,.67)],z+t+a*1.25); G['t']=([B(0,C,z),shift(foot,z),rt(z+t-1,X-q*.8,.8),lt(z+1,X-q*.8,.67)],z+t+a*.97)      # 짧은 획은 모두 세모; G['k']=([B()]+kk(X,430),430)
    G['s']=(ess(390,0,X),390); G['v']=([vee(0,490,-ov*.7,X)],490); G['x']=(ex(470,X),470); G['z']=(zed(410,X),410)
    # 부호. 점은 모두 앉은 세모
    z=.86 if not light else .66; A,Q=a*z,q*z; D=lambda x,y:up(x,y,z); com=lambda x,y:[D(x+Q,y),poly((x+Q*.4,y+1),(x+Q*2,y+1),(x+Q*.5,y-A*.95))]
    G['.']=([D(Q,0)],2*Q); G[',']=([poly((0,A),(2*Q,A),(Q*.5,-A*.8))],2*Q); G[':']=([D(Q,0),D(Q,X-A)],2*Q); G[';']=([poly((0,A),(2*Q,A),(Q*.5,-A*.8)),D(Q,X-A)],2*Q); G['·']=([poly((0,C*.43),(Q,C*.43+Q),(2*Q,C*.43),(Q,C*.43-Q))],2*Q); G['…']=([D(Q+i*Q*2.7,0) for i in range(3)],Q*7.4)
    g=t*.5; G['!']=([D(Q,0),poly((Q-g*1.25,C),(Q+g*1.25,C),(Q+g*.5,A+46),(Q-g*.5,A+46))],2*Q); w=430; k=e*math.hypot(w*.72,C*.69-A-46)/(C*.69-A-46)/2; G['?']=(hook(w,C*.69,A+46,C,w*.2)+[D(w*.2+k,0)],w)
    c=lambda x:poly((x,C),(x+2*Q,C),(x+Q*.5,C-A*1.8)); G['’']=([c(0)],2*Q); G['”']=([c(0),c(Q*2.5)],Q*4.5); tn=lambda p:([orient(x.transform(-1,0,0,-1,p[1],2*C-A*1.8)) for x in p[0]],p[1]); G['‘']=tn(G['’']); G['“']=tn(G['”'])
    return G
# ───────── 모깎기체와 질주체의 R: 두 다리로 선 A와 섞이지 않게 오른 다리를 빗금으로 내민다
def kick(st,W,C=700,m=.45):
    t,h,cw=st.tv,st.th,getattr(st,'cw',0); out=strokes([[(0,0),(0,1),(1,1,'r'),(1,m,'r'),(0,m)]],(0,0,W,C),t,h,st)
    y=m*(C-h); top=y-cw if cw else y+h*.3; w=W+t*.08; a=t+(cw if t>100 else (W-t)*.3) if cw else t+t*.16; b=t
    for _ in range(9): b=t*.97*math.hypot(w-b-a,top)/top      # 빗금의 두께를 기둥에 맞춘다
    return out+[poly((w-b,0),(w,0),(a+b,top),(a,top))],w
# ───────── 모깎기체와 질주체의 O D 0, B 8을 가른다
def slash(a,b,w):
    """a에서 b까지 너비 w의 틈"""
    (x0,y0),(x1,y1)=a,b; L=math.hypot(x1-x0,y1-y0); u,v=(x1-x0)/L,(y1-y0)/L; n=(-v*w/2,u*w/2); e=(u*(w/2+2),v*(w/2+2)); return poly((x0-e[0]-n[0],y0-e[1]-n[1]),(x1+e[0]-n[0],y1+e[1]-n[1]),(x1+e[0]+n[0],y1+e[1]+n[1]),(x0-e[0]+n[0],y0-e[1]+n[1]))
def apart(G,st,W,C=700):
    """D는 오른쪽 두 모서리를 O의 갑절로 깊게 깎고, 0은 두 기둥 허리에 빗긴 틈을 낸다. 8은 위 속을 좁혀 허리를 만든다.
    질주체의 B D P R은 왼쪽 위에 칼날 부리를 뺀다. O 8에는 없다"""
    t,h,cw=st.tv,st.th,getattr(st,'cw',0); stripe=getattr(st,'stripe',0)
    cx,cy=(180,200) if cw else (W*.35,150); k=cy/cx; f=math.hypot(cx,cy); d=(t+h)/2 if cw else (t+h)*.46; w=W
    X,Y=w-cx-cy/f*d,C-cx/f*d; ix=X+(Y-(C-h))/k; iy=Y-k*(w-t-X)      # 안쪽 모서리 둘: 빗금의 안쪽 변이 보와 기둥의 안쪽 변을 만나는 곳
    p=minus(poly((0,0),(w-cx,0),(w,cy),(w,C-cy),(w-cx,C),(0,C)),poly((t,h),(ix,h),(w-t,C-iy),(w-t,iy),(ix,C-h),(t,C-h)))
    if cw:
        m=min(t,h); cut=[slash((t-m-2,C-h+m+2),(t,C-h),cw),slash((t-m-2,h-m-2),(t,h),cw)]
        for y in(0,1): q=(lambda a:(a[0],C-a[1])) if y else (lambda a:a); cut+=[slash(q((w-cx,0)),q((ix,h)),cw),slash(q((w,cy)),q((w-t,C-iy)),cw)]
        for s in cut: p=minus(p,s)
    G['D']=([p],w); z,v=G['0']; z=union(z)
    if stripe: pass      # 줄무늬 벌은 make_vec.py가 허리에서 줄 하나를 비운다
    elif cw:
        r=t*.55
        for x in(0,v-t): z=minus(z,slash((x,C/2-r/2),(x+t,C/2+r/2),cw))
    else: z=minus(z,slash((-9,C/2-v*.21),(v+9,C/2+v*.21),30))
    G['0']=([z],v)
    if t>100 and not(stripe and cw):      # 줄무늬 벌의 8은 줄 칸에 앉으며 허리가 끊어져서 그대로 둔다
        p,v=G['8']; p=union(p)
        if cw: i=20; y=.52*(C-h)+h*.5+1; p=union([clip(p,rect(-9,-9,v+9,y)),shift(clip(p,rect(-9,y,v/2-i+1,C+9)),i),shift(clip(p,rect(v/2+i-1,y,v+9,C+9)),-i)])
        else:
            y=.52*(C-h)+h*.5
            for a,b in((-1,44),(v+1,v-44)): p=minus(p,poly((a,y+72),(b,y),(a,y-72)))
        G['8']=([p],v)
    if not cw:
        for c in 'BDPR': ps,v=G[c]; b=84; o=60; G[c]=([shift(union(ps+[poly((-b,C),(t,C),(t,C-h),(0,C-h))]),o)],v+o)
    return G
# ───────── 모깎기체: 빗금끼리 만나는 글자
def knock(G,t,h,cw,C=700):
    b=lambda p:p.bounds
    for ch in 'KkXxNVv':
        if ch not in G: continue
        ps,w=G[ch]; H=C if ch in 'KXNV' else max(q[1][3] for q in [(0,b(union(ps)))])
        if ch in 'Kk': G[ch]=([ps[0],minus(ps[1],rect(-99,-99,t+cw,C+99))],w)
        if ch in 'Xx':
            p=ps[0]; B=b(p); g=cw*math.hypot(w*.6,H)/H; G[ch]=([ps[1],minus(minus(minus(p,ps[1]),shift(ps[1],g)),shift(ps[1],-g))],w)
        if ch=='N': G[ch]=([rect(0,0,t,C),rect(w-t,0,w,C),clip(union(ps),rect(t+cw,0,w-t-cw,C))],w)
        if ch=='4' and 0: pass
        if ch in 'Vv': p=union(ps); G[ch]=([minus(p,rect(w/2-cw/2,-9,w/2+cw/2,H*.5))],w)
    if '4' in G: ps,w=G['4']; x=t/2+.78*(w-t)-t/2; y=h/2+.38*(C-h); G['4']=([minus(union(ps),rect(x-cw,y-h/2-2,x,y+h/2+2))],w)
    return G
# ───────── 질주체
def blades(p,tv,th,cut=1.35):
    """획의 왼쪽 끝은 위만 남기고 칼날로, 기둥 밑은 오른쪽을 들어 빗금으로 자른다"""
    o=Path(); P=o.getPen(); cr=lambda a,b,c:(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
    for c in p.contours:
        if any(v not in('moveTo','lineTo','closePath') for v,_ in c.segments): c.draw(P); continue
        f=[q for v,a in c.segments if a for q in a]; f=[q for i,q in enumerate(f) if math.dist(q,f[i-1])>.5]
        f=[q for i,q in enumerate(f) if not(abs(f[i-1][0]-f[(i+1)%len(f)][0])<3 and math.dist(f[i-1],f[(i+1)%len(f)])<44 and cr(f[i-1],q,f[(i+1)%len(f)])<0)]      # B 8의 허리에 남은 작은 홈
        n=len(f); new=list(f)
        for i in range(n):
            Z,A,B,E=f[i-1],f[i],f[(i+1)%n],f[(i+2)%n]
            if cr(Z,A,B)<=1 or cr(A,B,E)<=1: continue
            L=math.dist(A,B)
            if abs(A[0]-B[0])<1 and A[1]>B[1] and th*.4<L<th*1.35 and abs(B[1]-E[1])<1 and abs(Z[1]-A[1])<1: w=E[0]-B[0]; new[(i+1)%n]=(B[0]+w*.5,B[1]) if n==4 and w<L*cut else E if w<L*cut*1.15 else (B[0]+min(L*cut,w*.6),B[1])      # 점은 반만, 짧은 획은 송곳처럼 끝까지
            elif abs(A[1]-B[1])<1 and A[0]<B[0] and tv*.5<L<tv*1.3 and abs(B[0]-E[0])<1 and abs(Z[0]-A[0])<1 and E[1]-B[1]>tv*.9: new[(i+1)%n]=(B[0],B[1]+min(L*.42,(E[1]-B[1])*.2))
        P.moveTo(new[0]); [P.lineTo(q) for q in new[1:]]; P.closePath()
    return orient(o)
# ───────── 다른 글자를 품은 부호: 새 글자로 다시 짠다
def dress(G,st,XH,H=None,C=700):
    t,h=st.tv,st.th; cw=getattr(st,'cw',0); tri=st.kind=='tri'; e=(t+h)/2; bar=rect
    ps,w=G['S']; s=min(t,96) if t<100 else t*.62; c=w/2
    if tri and H: a,q=H.cone[0]*.6,H.cone[1]*.66; G['$']=(ps+[poly((c-q,C-2),(c,C+a),(c+q,C-2)),poly((c-q,2),(c,-a),(c+q,2))],w)
    elif t<100 and not cw: G['$']=(ps+[bar(c-s*.36,-85,c+s*.36,C+85)],w)
    else: g=cw if cw else -2; s=max(s,90); G['$']=(ps+[bar(c-s/2,C+g,c+s/2,C+g+76),bar(c-s/2,-g-76,c+s/2,-g)],w)
    ps,w=G['W']; b=min(h,74); y=330 if t<100 or tri else 300; i=26 if t>100 and not tri else 0
    G['₩']=([minus(union(ps),bar(-60,y-i,w+60,y+b+i)) if i else union(ps),bar(-30 if tri else -40,y,w+(30 if tri else 40),y+b)],w)
    if tri: G['₩']=(shifted(G['₩'][0],30),w+60)
    if st.circle:
        k=e*.8; pill=lambda x,y,w_,h_:minus(rect(x,y,x+w_,y+h_,(w_/2,)*4),rect(x+k,y+k,x+w_-k,y+h_-k,(w_/2-k,)*4)); w_,h_=250,350; G['%']=([pill(0,C-h_,w_,h_),pill(w_+150,0,w_,h_),line([(w_-60,-150),(w_+210,C+150)],k,k,st,(0,C))],2*w_+150)
        k=e*.84; R=402; y=295; r=172; x=R-26; o=minus(ell(R,y,R,R),ell(R,y,R-k,R-k)); o=minus(o,poly((x+r,y-r+k),(2*R+9,y-r+k),(2*R+9,y-R-9),(R+R*.45,y-R-9)))      # 바깥 원은 오른쪽 아래에서 열린다
        G['@']=([o,minus(ell(x,y,r,r),ell(x,y,r-k,r-k)),bar(x+r-k,y-r,x+r,y+r),bar(x+r-k,y-r,2*R-60,y-r+k)],2*R)
        a,b=150,206; f=lambda x0,y0,x1,y1:(lambda L:poly((x0-(y1-y0)/L*e/2,y0+(x1-x0)/L*e/2),(x1-(y1-y0)/L*e/2,y1+(x1-x0)/L*e/2),(x1+(y1-y0)/L*e/2,y1-(x1-x0)/L*e/2),(x0+(y1-y0)/L*e/2,y0-(x1-x0)/L*e/2)))(math.hypot(x1-x0,y1-y0))
        ring=lambda cx,cy,q:minus(ell(cx,cy,q,q),ell(cx,cy,q-e,q-e)); G['&']=([ring(b,C-a+2,a),ring(b,b,b),clip(f(b+b*.62,b-b*.1,b*2+190,-70),rect(0,0,900,C)),ell(2*b+78,b+64,70,70),clip(f(b+b*.55,-20,2*b+96,b+70),rect(0,40,900,C))],2*b+172)
    if tri and H:
        k=max(34,e*.66); dia=lambda x,y,w_,h_,q:H.jo((x,y,x+w_,y+h_),q,q,'A')[0]; w_,h_=270 if t<60 else 300,360; a=150; d=w_+a
        G['%']=([dia(0,C-h_,w_,h_,k),dia(d,0,w_,h_,k),line([(w_-70,-160),(d+70,C+160)],k,k,st,(0,C))],d+w_)
        k=max(34,e*.6); W_=900; y=295; o=H.jo((0,y-440,W_,y+440),k,k,'A')[0]; i=H.jo((W_/2-215,y-170,W_/2+125,y+170),k,k,'A')[0]; x=W_/2+125-k*.6
        o=minus(o,poly((x+k,y-170+k),(W_+9,y-170+k),(W_+9,y-460),(W_*.62,y-460))); G['@']=([o,i,bar(x,y-170,x+k,y+170),bar(x,y-170,x+190,y-170+k)],W_)
        g=G['B'][0]; w=G['B'][1]; G['ß']=([minus(union(g),rect(t,-9,t+max(44,t*.5),C*.27))],w)
    if st.circle: G['ß']=([union([minus(rect(0,C*.45,400,C,(200,200,0,0)),rect(t,C*.45-9,400-t,C-h,(200-t,200-t,0,0))),bar(0,0,t,C*.6)]),Orb().half(t+60,0,452,C*.46+h,t,h,'r')],452)
    return G
def shifted(ps,x): return [shift(p,x) for p in ps]
