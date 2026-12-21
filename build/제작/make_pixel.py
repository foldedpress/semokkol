"""칸과 점으로 짜는 네 벌을 굽는다. 기운모꼴(it), 방울모꼴(blob), 주사선체(crt), 오락실체(dot)
사용: make_pixel.py [it blob crt dot]"""
import sys,os,math
from base import *
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
VER='1.000'
PLAIN='PLAIN' in os.environ      # 세 번째 부호 묶음을 뺀다
ONLY=[ord(c)-0xAC00 for c in os.environ['ONLY'] if '가'<=c<='힣'] if 'ONLY' in os.environ else range(11172)      # 시험 굽기: ONLY='고칠 글자들'
COMP=[chr(c) for c in range(0x3131,0x3164)]
SP=((32,0),(0xA0,0),(0x2002,0),(0x2003,1),(0x2009,2),(0x200B,3),(0x200C,3),(0x200D,3),(0x3000,1))      # 공백: 보통, 온각, 얇은, 너비 없음
def spaces(g,a,empty,w,full,thin):
    for c,k in SP: g[c]=empty(); a[c]=(w,full,thin,0)[k]
def trace(cells):
    """칸 집합의 바깥선. 모서리만 닿는 곳은 갈라 놓는다"""
    nxt={}
    for x,y in cells:
        if (x,y-1) not in cells: nxt.setdefault((x,y),[]).append((x+1,y))
        if (x+1,y) not in cells: nxt.setdefault((x+1,y),[]).append((x+1,y+1))
        if (x,y+1) not in cells: nxt.setdefault((x+1,y+1),[]).append((x,y+1))
        if (x-1,y) not in cells: nxt.setdefault((x,y+1),[]).append((x,y))
    out=[]
    while nxt:
        s=min(nxt); p=s; d=None; c=[]
        while True:
            o=nxt[p]
            if len(o)>1 and d:      # 왼쪽으로 꺾어 같은 칸에 머문다
                q=next(q for q in o if (q[0]-p[0],q[1]-p[1])==(-d[1],d[0])); o.remove(q)
            else: q=o.pop()
            if not nxt[p]: del nxt[p]
            nd=(q[0]-p[0],q[1]-p[1])
            if nd!=d: c.append(p)
            d=nd;p=q
            if p==s: break
        if len(c)>1 and (c[1][0]-c[0][0],c[1][1]-c[0][1]) and ((c[0][0]==c[-1][0]==c[1][0]) or (c[0][1]==c[-1][1]==c[1][1])): c=c[1:]
        out.append(c)
    return out
def poly(px,u,v=0,oy=0,P=None):
    """칸을 각진 윤곽으로. u는 칸 너비, v는 칸 높이"""
    v=v or u; p=P or T2CharStringPen(0,None)
    for c in trace(px): c=[(x*u,y*v+oy) for x,y in c]; p.moveTo(c[0]); [p.lineTo(q) for q in c[1:]]; p.closePath()
    return p
def kernings(G,cells,u,target,lo,hi,reach=1,near=0):
    """줄마다 옆선을 재서 글자 사이를 target칸으로 맞춘다. G: 글자 -> (칸 집합, 폭). 위아래 reach줄까지 함께 본다"""
    P={}
    for c in cells:
        px,w=G[c]; r={};l={}
        for x,y in px: r[y]=max(r.get(y,-99),x); l[y]=min(l.get(y,99),x)
        P[c]=(r,l,w)
    K={}
    for a,(r,_,w) in P.items():
        for b,(_,l,_) in P.items():
            g=[w-1-r[y]+l[z]+abs(y-z)*near for y in r for z in range(y-reach,y+reach+1) if z in l]; m=min(g) if g else target-lo
            v=max(lo,min(hi,target-m))
            if v: K[ord(a),ord(b)]=round(v*u)
    return K
import string
PAIR=string.ascii_letters+string.digits+'.,:;!?\'"-–()[]{}/‘’“”„‚«»‹›&@~·|'
POLE='!([-~·’”)]|'      # 한글 기둥이나 곁줄기에 붙어 다른 홀자로 읽히는 부호. 왼 여백을 한 칸 넓히고, 로마자와 숫자 뒤에서는 커닝이 되돌린다
# ───── 기운모꼴
def italic():
    import pixsigns as PS, pixroman as PR, kisign as KI
    from grid import PIX,key
    U=64; L=PR.kiunmo(); KS=PR.KS; g={};a={}
    ink=lambda px:poly(px,U).getCharString(); mv=lambda p,d:{(x+d,y) for x,y in p}
    spaces(g,a,lambda:ink(set()),6*U,16*U,3*U); Q={}
    def narrow(ch,px,w,serif):
        p=KS.serif(px) if serif else set(px); l=1+(ch in ')]},.;:!?’”…»›')+(ch in '’”'); w+=1+l+(ch in '([{‘“«‹'); p=PR.lean(mv(p,l)); Q[ch]=(p,w); g[ord(ch)]=ink(p); a[ord(ch)]=w*U      # 한글 곁에 오는 문장부호는 한 칸 더 띈다
    for ch,(px,w) in L.items(): narrow(ch,px,w,ch.isalnum())      # 부리는 글자와 숫자에만
    for ch,(px,w) in PR.accents(L).items(): narrow(ch,px,w,ch.isalnum())
    W=PS.wide(L); AX=PR.accents(L); X=PS.ext(L,AX)
    for ch,(px,w) in X.items():
        if ch not in W and ord(ch) not in g: narrow(ch,px,w,False)
    for ch,px in W.items(): g[ord(ch)]=ink(PR.lean(KS.serif(px) if 0xFF01<=ord(ch)<=0xFF5E and ch.isalnum() else px)); a[ord(ch)]=16*U
    SG=KI.signs(L); Q.update(SG); SG={**SG,**KI.wide(SG,Q)}      # 기운 뒤의 자리에 바로 그린 부호
    for ch,(p,w) in SG.items(): g[ord(ch)]=ink(p); a[ord(ch)]=w*U
    for ch,(px,w) in PS.boxes().items(): g[ord(ch)]=ink(px); a[ord(ch)]=w*U      # 이어 쓰는 선그림은 기울이지 않는다
    if not PLAIN:
        import extra_px as EX
        N,G=EX.extra(EX.kiF({**X,**AX,**L})); KE=set(g)
        for ch,(px,w) in N.items():
            if ord(ch) in KE: continue
            if ch in EX.UPR: p,w=KI.set_(px,1,1,flat=True); g[ord(ch)]=ink(p); a[ord(ch)]=w*U
            else: narrow(ch,px,w,ch.isalnum() and ch not in EX.UNIT)
        for ch,px in G.items():
            if ord(ch) in KE: continue
            if ch in '↗↖↘↙⇔☎☏♨☞☜▤▥▦▧▨▩▣◈◐◑⊙♠♤♣♧': p,w=KI.set_(px,2,2,flat=True)      # 바로 선 것은 양옆을 두 칸씩 비운다
            elif ch in '♩♭': p,w=KI.set_(px,2,2,flat=True)
            else: p,w=(px if ch in EX.UPR else PR.lean(px)),16
            g[ord(ch)]=ink(p); a[ord(ch)]=w*U
        for ch,px in PS.mixed().items(): g[ord(ch)]=ink(px); a[ord(ch)]=16*U
        for ch,px in EX.oldpx(PIX).items(): g[ord(ch)]=ink({(x+1,y-2) for x,y in PIX.shear(PIX.serif(px))}); a[ord(ch)]=16*U
    def join(p):
        """0.700: 기울이면 계단이 모서리로만 닿아 획이 끊겨 보인다. 모서리 이음마다 안쪽 한 칸을 메워 한 획으로 잇는다 (2026-12-21 하람: 조형이 별로)"""
        q=set(p)
        for x,y in p:
            if (x+1,y+1) in p and (x+1,y) not in p and (x,y+1) not in p: q.add((x+1,y))
            if (x-1,y+1) in p and (x-1,y) not in p and (x,y+1) not in p: q.add((x-1,y))
        return q
    sh=lambda s:join({(x+1,y-2) for x,y in PIX.shear(PIX.serif(s))})      # 열네 칸에 짜서 양옆을 한 칸씩 비운다
    for j in COMP: g[ord(j)]=ink(sh(PIX.alone(j))); a[ord(j)]=16*U
    for i in ONLY: d,w=PIX.side(*key(i)); g[0xAC00+i]=ink(mv(sh(PIX.syl(*key(i))),d)); a[0xAC00+i]=w*U      # 된소리와 두 기둥 글자는 한 칸 넓다
    g[0xAD],a[0xAD]=g[45],a[45]
    build('Kiunmo','기운모꼴','Italic',1024,14*U,4*U,g,a,kernings(Q,[c for c in PAIR if c in Q],U,2,-2,1),italic=26.57,ver=VER,cap=12*U,xh=8*U)
# ───── 방울모꼴
def drops():
    import bead,pixsigns as PS
    from pixel import latin
    from pixroman import AC,CH,art,squash,low,barred
    from grid import key
    import unicodedata
    CELL,ST,OX,OY=103,115,46,6; A=960; C2,S2=62,80      # 로마자 칸과 굵기, 작은 글자의 칸과 굵기
    L=latin('drops.txt'); g={};a={}
    class Pen:
        def __init__(s): s.p=T2CharStringPen(0,None)
        def blob(s,px,c=CELL,S=ST,ox=OX,oy=OY,web=.62): bead.blob(px,c,S,s.p,ox,oy,web); return s
        def oval(s,cx,cy,r,back=False):
            k=.5522847*r; P=[((cx+r,cy),),((cx+r,cy+k),(cx+k,cy+r),(cx,cy+r)),((cx-k,cy+r),(cx-r,cy+k),(cx-r,cy)),((cx-r,cy-k),(cx-k,cy-r),(cx,cy-r)),((cx+k,cy-r),(cx+r,cy-k),(cx+r,cy))]
            if back: P=[((cx+r,cy),),((cx+r,cy-k),(cx+k,cy-r),(cx,cy-r)),((cx-k,cy-r),(cx-r,cy-k),(cx-r,cy)),((cx-r,cy+k),(cx-k,cy+r),(cx,cy+r)),((cx+k,cy+r),(cx+r,cy+k),(cx+r,cy))]
            s.p.moveTo(P[0][0]); [s.p.curveTo(*q) for q in P[1:]]; s.p.closePath(); return s
        def ring(s,cx,cy,r,t): return s.oval(cx,cy,r).oval(cx,cy,r-t,True)
        def tear(s,x,y,f=1,r=59,q=27,dx=-56,dy=-104):
            """꼬리 달린 방울 한 알. (x,y)는 알의 가운데, f=1이면 꼬리가 왼쪽 아래로, -1이면 오른쪽 위로"""
            dx*=f; dy*=f; u=math.atan2(dy,dx); b=math.acos((r-q)/math.hypot(dx,dy)); s.p.moveTo((x+r*math.cos(u+b),y+r*math.sin(u+b)))
            def arc(cx,cy,r,a0,a1):
                n=math.ceil((a1-a0)/(math.pi/2)); e=(a1-a0)/n; k=4/3*math.tan(e/4)*r
                for i in range(n): a,c=a0+i*e,a0+(i+1)*e; s.p.curveTo((cx+r*math.cos(a)-k*math.sin(a),cy+r*math.sin(a)+k*math.cos(a)),(cx+r*math.cos(c)+k*math.sin(c),cy+r*math.sin(c)-k*math.cos(c)),(cx+r*math.cos(c),cy+r*math.sin(c)))
            arc(x,y,r,u+b,u-b+2*math.pi); s.p.lineTo((x+dx+q*math.cos(u-b),y+dy+q*math.sin(u-b))); arc(x+dx,y+dy,q,u-b,u+b); s.p.closePath(); return s
    def put(ch,P,w): g[ord(ch)]=P.p.getCharString(); a[ord(ch)]=round(w)
    spaces(g,a,lambda:Pen().p.getCharString(),300,A,130)
    W=lambda w:w*CELL+92; mv=lambda p,d,e=0:{(x+d,y+e) for x,y in p}
    for ch,(px,w) in L.items():
        if ch!='%': put(ch,Pen().blob(px),W(w))
    from bead import line as ln
    pct=lambda P,d=0:P.ring(190+d,583,150,86).ring(550+d,150,150,86).blob(ln(0,0,4,6),ox=112+d); put('%',pct(Pen()),740)
    # 쉼표와 따옴표: 꼬리 달린 방울 한 알. 여는 것은 닫는 것을 반 바퀴 돌린 모양
    lo,hi_,op_=58,674,602; put(',',Pen().tear(123,lo),222); put('‚',Pen().tear(123,lo),222); put('„',Pen().tear(123,lo).tear(283,lo),382); put(';',Pen().tear(123,lo+CELL).blob({(0,5)},ox=72),222)
    put('’',Pen().tear(123,hi_),222); put('”',Pen().tear(123,hi_).tear(283,hi_),382); put('‘',Pen().tear(99,op_,-1),222); put('“',Pen().tear(99,op_,-1).tear(259,op_,-1),382)
    # 악센트: 한 치수 작은 방울. 대문자는 한 줄 낮춘다
    for m,chs in CH.items():
        for ch in chs:
            b=unicodedata.normalize('NFD',ch)[0]; px,w=L[b]; up=b.isupper() or b in 'hl'; px=low(px,1,5) if b in 'hl' else squash(px,1) if up else {q for q in px if b not in 'ij' or q[1]<5}
            r=AC2.get(m,AC[m]); n=r.count('|')+1; k=len(r.split('|')[0]); mw=(k-1)*C2+S2; x0=OX+(w*CELL-k*C2)/2; hat=ch=='ĥ'; px=L['h'][0] if hat else px; x0+=hat*CELL*.62; y0=(6 if up and not hat else 5)*CELL+OY+(52 if up and not hat else 62); l=min(0,x0-28)
            put(ch,Pen().blob(px,ox=OX-l).blob(art(r,0,n),C2,S2,x0-l,y0),max(W(w),x0+k*C2+28)-l)
    for b,ch in('CÇ','cç','SŞ','sş','TŢ','tţ'): px,w=L[b]; put(ch,Pen().blob(px).blob(art('.#|.#|#.',0,3),C2,S2,OX+(w*CELL)/2-C2*1.2,OY-3*C2-4),W(w))
    # 라틴 확장 A의 나머지: 큰 획은 로마자 칸으로, 다는 것은 한 치수 작은 방울로
    XA=barred(L,7,5,2,1,1); XA['Đ']=L['Ð']; px,w=L['n']
    for ch,(px,w) in XA.items(): put(ch,Pen().blob(px),W(w))
    tip=lambda P,x:P.blob(art('.#|.#|#.',0,3),C2,S2,x,7*CELL+12-3*C2-9)
    for b,ch in('GĢ','KĶ','kķ','LĻ','lļ','NŅ','nņ','RŖ','rŗ'): px,w=L[b]; put(ch,Pen().blob(px).blob(art('.#|#.',0,2),C2,S2,OX+(CELL*.5 if b=='r' else w*CELL/2)-C2,OY-3*C2-4),W(w))
    for b,ch in('AĄ','aą','EĘ','eę','IĮ','iį','UŲ','uų'): px,w=L[b]; x=OX+(w*CELL-C2*1.35 if b in 'Aau' else w*CELL/2-C2*.5); put(ch,Pen().blob(px).blob(art('#.|#.|.#',0,3),C2,S2,x,OY-3*C2-4),max(W(w),x+2*C2+20))
    px,w=L['g']; put('ģ',Pen().blob(px).blob(art('.#|##',0,2),C2,S2,OX+w*CELL/2-C2,5*CELL+OY+62),W(w))
    for b,ch in('dď','lľ','LĽ','tť'): px,w=L[b]; x=OX+{'d':w,'l':1,'L':1,'t':2}[b]*CELL+18; put(ch,tip(Pen().blob(px),x),max(W(w),x+2*C2+32))
    px,w=L['n']; put('ŉ',tip(Pen(),OX-18).blob(px,ox=OX+2*C2-4),W(w)+2*C2-4)
    put('ı',Pen().blob({q for q in L['i'][0] if q[1]<5}),W(1))
    # 온각 기호: 한글과 같은 격자, 같은 굵기
    S=latin('dropsigns.txt'); N={}
    for ch,(px,n) in S.items(): N[ch]=(mv(px,0,0),n)
    fl=lambda p,n:{(n-1-x,y) for x,y in p}; ud=lambda p,n:{(x,n-1-y) for x,y in p}
    for x,y in('→←','▷◁','▶◀','≤≥','〈〉','《》','【】','〔〕'): p,n=N[x]; N[y]=(fl(p,n),n)
    for x,y in('↑↓','△▽','▲▼'): p,n=N[x]; N[y]=(ud(p,n),n)
    for x,y in('「」','『』'): p,n=N[x]; N[y]=(ud(fl(p,n),n),n)
    N.pop('〜')
    def full(ch,px,n,S=None): c=bead.BOX/n; put(ch,Pen().blob(px,c,S or bead.stroke(n),30,-100),A)
    for ch,(px,n) in N.items():
        if ch in '「」『』〈〉《》【】〔〕': c=bead.BOX/n; m=min(x for x,_ in px); put(ch,Pen().blob(mv(px,-m),c,bead.stroke(n),OX,-100),(max(x for x,_ in px)-m+1)*c+92)      # 묶음표는 앞뒤 빈자리를 두지 않는다
        else: full(ch,px,n)
    put('●',Pen().oval(480,350,400),A); put('○',Pen().ring(480,350,400,112),A); put('◎',Pen().ring(480,350,420,92).oval(480,350,180),A)
    def digits(P,s,cx,cy,c=84,S=80):      # 속공간이 방울만큼은 열리게
        if len(s)>1: c,S=c*.79,S*.9
        q=set(); x=0
        for d in s: r=('##|.#|.#|.#|.#' if d=='1' else PS.D3[d]).split('|'); q|={(x+i,4-k) for k,v in enumerate(r) for i,z in enumerate(v) if z=='#'}; x+=len(r[0])+1      # 1은 글자의 1처럼 받침 없이
        w=max(x for x,_ in q)+1; l=min(x for x,_ in q); return P.blob(mv(q,-l),c,S,cx-(w-l)*c/2,cy-2.5*c)
    R0=445; RC=68; hyp=lambda x,y:math.hypot(x-6,y-6); DISC={(x,y) for x in range(13) for y in range(13) if hyp(x,y)<6.5}; RIM={(x,y) for x,y in DISC if not all((x+i,y+j) in DISC for i,j in((1,0),(-1,0),(0,1),(0,-1)))}
    Pen.rim=lambda P,S=82:P.blob(RIM,RC,S,480-6.5*RC,350-6.5*RC); Pen.disc=lambda P:P.blob(DISC,RC,82,480-6.5*RC,350-6.5*RC)      # 테도 칸 계단을 따라 방울로 잇는다
    par=lambda P:P.blob({(0,y) for y in range(1,10)}|{(1,0),(1,10)},80,74,18,-90).blob({(1,y) for y in range(1,10)}|{(0,0),(0,10)},80,74,A-18-160,-90)
    for i in range(1,21):
        put(chr(0x245F+i),digits(Pen().rim(),str(i),480,350,80),A); put(chr(0x2473+i),digits(par(Pen()),str(i),480,350,80 if i<10 else 74,78),A)
        if i<11:      # 검은 원: 숫자를 파낸다
            from pathops import Path,op,PathOp
            q=Pen(); p1=Path(); p2=Path(); q.p=p1.getPen(); q.disc(); q.p=p2.getPen(); digits(q,str(i),480,350); P=Pen(); op(p1,p2,PathOp.DIFFERENCE).draw(P.p); put(chr(0x2775+i),P,A)
    G7=bead.Grid(7); G8=bead.Grid(8)
    for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'):
        n=7 if j in'ㅅㅈㅊㅎㅍ' else 6; h=7 if j in'ㅊㅎ' else 6 if j in'ㅈ' else 5; w=7 if j in'ㅅㅈㅊㅎ' else 5; px=G7.jamo(j,(0,0,w,h),1,1,'A'); c=66 if h<7 else 60
        put(chr(0x3260+i),Pen().rim().blob(px,c,c*1.22,480-w*c/2,350-h*c/2),A)
    P=par(Pen()); n,px=bead.pick('ㅈ','ㅜ',''); c=520/n; put('㈜',P.blob(px,c,c*1.16,480-260,350-260),A)
    for c in range(33,127):      # 온각 로마자
        ch=chr(c)
        if ch in L and ch not in '%~': px,w=L[ch]; put(chr(0xFEE0+c),Pen().blob(px,ox=(A-w*CELL)/2),A)
    put('％',pct(Pen(),110),A)
    put('、',Pen().tear(235,0,-1,dx=100,dy=-92),A); put('。',Pen().ring(170,50,120,66),A); put('，',Pen().tear(170,30),A); put('；',Pen().tear((A-118)/2+59,lo+CELL).blob({(0,5)},ox=(A-118)/2+59-51.5),A); put('．',Pen().blob(L['.'][0],ox=90),A)
    p,n=N['「']; c=bead.BOX/n; put('｢',Pen().blob(p,c,bead.stroke(n),30-480,-100),480); p,n=N['」']; put('｣',Pen().blob(p,c,bead.stroke(n),30,-100),480)
    for x,y in zip('￠￡￥￦','¢£¥₩'): px,w=L[y]; put(x,Pen().blob(px,ox=(A-w*CELL)/2),A)
    # 작은 숫자와 부호
    sm=lambda s:max(x for x,_ in PS.num(s,0,4))+1
    lf=lambda s:(lambda q:mv(q,-min(x for x,_ in q)))(PS.num(s,0,4)); wd=lambda s:max(x for x,_ in lf(s))+1; B2=lambda w:w*C2+70
    top=7*CELL+12-5*C2-9; 
    for ch,n in zip('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789'): put(ch,Pen().blob(lf(n),C2,S2,35,top),B2(wd(n)))
    for n in range(10): put(chr(0x2080+n),Pen().blob(lf(str(n)),C2,S2,35,-110),B2(wd(str(n))))
    for ch,x,y in('½12','¼14','¾34','⅓13','⅔23'):
        w1=wd(x)*C2; x2=35+w1+190; put(ch,Pen().blob(lf(x),C2,S2,35,top).blob(lf(y),C2,S2,x2,9).blob(ln(0,0,3,6),CELL,S2,35+w1-60,6),x2+wd(y)*C2+35)
    dg=lambda P,x,y,r=118,t=64:P.ring(x,y,r,t)
    put('°',dg(Pen(),158,615),316); px,w=L['C']; put('℃',dg(Pen().blob(px,ox=OX+270),158,615),W(w)+270)
    for ch,k in('©','C'),('®','R'): q=latin('drops.txt')[k][0] if 0 else art({'C':'.##|#..|#..|#..|.##','R':'##.|#.#|##.|#.#|#.#'}[k],0,5); put(ch,Pen().rim().blob(q,78,94,480-117,350-195),A)
    put('™',Pen().blob(art('###.#...#|.#..##.##|.#..#.#.#|.#..#...#|.#..#...#',0,5),C2,S2*.92,35,top),B2(9)); put('№',dg(Pen().blob(L['N'][0]),W(5)+118,560).blob({(0,0),(1,0),(2,0)},C2,S2,W(5)+25,250),W(5)+268)
    px,w=L['u']; put('µ',Pen().blob(set(px)|{(0,-1),(0,-2)}),W(w)); put('¬',Pen().blob({(x,3) for x in range(5)}|{(4,2)}),W(5)); put('¦',Pen().blob({(0,y) for y in(-1,0,1,4,5,6)}),W(1))
    mid=lambda s,w,top,wd_=None:(art(s,0,top),w)
    for ch,s,w,t in(('†','.#.|.#.|###|.#.|.#.|.#.|.#.',3,7),('‡','.#.|###|.#.|.#.|.#.|###|.#.',3,7),('§','.###|#...|.##.|#..#|.##.|...#|###.',4,7),('¶','.####|##.##|##.##|.#.##|...##|...##|...##',5,7)): put(ch,Pen().blob(art(s,0,t)),W(w))
    for ch,s in('ª','.##|#.#|#.#|.##|...|###'),('º','.#.|#.#|#.#|.#.|...|###'): put(ch,Pen().blob(art(s,0,6),C2,S2,35,top-C2),B2(3))
    for ch,m in('´','́'),('¨','̈'),('¯','̄'),('ˆ','̂'),('ˇ','̌'),('˜','\u0303'),('˚','\u030a'),('˘','\u0306'),('˙','\u0307'),('˝','\u030b'): r=AC2.get(m,AC[m]); k=len(r.split('|')[0]); put(ch,Pen().blob(art(r,0,r.count('|')+1),C2,S2,35,600),B2(k))
    put('˛',Pen().blob(art('#.|#.|.#',0,3),C2,S2,35,OY-3*C2-4),B2(2)); put('¸',Pen().blob(art('.#|.#|#.',0,3),C2,S2,35,OY-3*C2-4),B2(2)); put('′',Pen().blob({(0,5),(1,6)}),W(2)); put('″',Pen().blob({(0,5),(1,6),(2,5),(3,6)}),W(4))
    for i,q in enumerate(['I','II','III','IV','V','VI','VII','VIII','IX','X']):
        x=0; p=set()      # 위아래를 이으면 V의 속이 막혀 Ω로 읽히므로 줄기만 나란히 세운다
        for c in q: z,zw=({(0,y) for y in range(7)},1) if c=='I' else L[c]; p|={(a_+x,y) for a_,y in z}; x+=zw+1
        put(chr(0x2160+i),Pen().blob(p),W(x-1))
    px,w=L['F']; put('℉',dg(Pen().blob(px,ox=OX+270),158,615),W(w)+270)
    for ch,k in('‐',3),('–',5),('—',8),('―',9): put(ch,Pen().blob({(x,3) for x in range(k)},ox=OX if k<9 else 16),W(k) if k<9 else A)
    put('‥',Pen().blob({(0,0),(2,0)}),W(3)); put('•',Pen().blob({(x,y) for x in(0,1) for y in(2,3)}),W(2)); put('‧',Pen().blob({(0,3)}),W(1)); [put(c,Pen().blob(L['~'][0]),W(L['~'][1])) for c in '∼～〜']
    for ch,(px,w) in PS.boxes().items(): g[ord(ch)]=poly({(x,y+3) for x,y in px},A/16,70,-240).getCharString(); a[ord(ch)]=A
    for j in COMP:
        n,px=bead.alone(j); put(j,Pen().blob(px,bead.BOX/n,bead.stroke(n),30,-100),A)
    for i in ONLY: P=Pen(); bead.hangul(*key(i),P.p); put(chr(0xAC00+i),P,bead.wide(key(i)[1]))
    Q={ch:(set(px),w) for ch,(px,w) in L.items()}
    Q.update({',':({(0,0),(0,-1)},1),'‚':({(0,0),(0,-1)},1),'„':({(0,0),(0,-1),(2,0),(2,-1)},3),';':({(0,1),(0,0),(0,5)},1),'’':({(0,6),(0,5)},1),'‘':({(0,6),(0,5)},1),'”':({(0,6),(0,5),(2,6),(2,5)},3),'“':({(0,6),(0,5),(2,6),(2,5)},3),
        '%':({(x,y) for x in range(3) for y in range(4,7)}|{(x,y) for x in range(3,6) for y in range(3)}|ln(1,0,4,6),6)})      # 커닝은 이 칸 모양으로 잰다
    if not PLAIN: dropmore(Pen,put,full,par,L,N,Q,W,ln,mv,fl,ud,g,a,A,CELL,OX,OY,R0)
    g[0xAD],a[0xAD]=g[45],a[45]
    build('Bangulmo','방울모꼴','Regular',1000,880,240,g,a,kernings(Q,[c for c in PAIR if c in Q],CELL*.62,0,-1,1,reach=1,near=.5),ver=VER,weight=700,cap=733,xh=527)
def dropmore(Pen,put,full,par,L,N,Q,W,ln,mv,fl,ud,g,a,A,CELL,OX,OY,R0):
    """방울모꼴의 세 번째 부호 묶음. 작은 글자는 한 치수 작은 방울로, 도형과 그림은 한글과 같은 온각 틀에 앉힌다"""
    import extra_px as EX, bead, pixsigns as PS
    from grid import R,chip
    KE=set(g)-set(map(ord,'×÷±≠≤≥∞√')); L2={**{k:v for k,v in Q.items()},**L}; M,_=EX.extra(EX.dropF(L2)); C2,S2=62,80; has=lambda ch:ord(ch) in KE
    for ch,(px,w) in M.items():
        if not has(ch) and ch not in EX.UNIT and ch not in '♀♂Å‰ⁿ': put(ch,Pen().blob(px),W(w))
    for ch,q in {'×':'#...# .#.#. ..#.. .#.#. #...#','÷':'..#.. ..... ##### ..... ..#..','±':'..#.. ..#.. ##### ..#.. ..#.. ..... #####','≠':'....# ##### ..#.. ##### #....','≤':'...## .##.. #.... .##.. ...## ..... #####','≥':'##... ..##. ....# ..##. ##... ..... #####'}.items():      # 로마자의 칸에서 +와 같은 다섯 칸으로
        q=q.split(); put(ch,Pen().blob({(x,(6 if len(q)>5 else 5)-k) for k,v in enumerate(q) for x,z in enumerate(v) if z=='#'}),W(5))
    for ch in '∞√':      # 셈 부호는 제 폭을 준다
        px,n=N[ch]; m=min(x for x,_ in px); c=bead.BOX/n; w=max(x for x,_ in px)-m+1; put(ch,Pen().blob(mv(px,-m),c,bead.stroke(n),OX,-100),w*c+92)
    ext=lambda p:(min(x for x,_ in p),max(x for x,_ in p)+1,min(y for _,y in p),max(y for _,y in p)+1)
    def seat(P,p,cx,cy,c,S): x0,x1,y0,y1=ext(p); return P.blob(p,c,S,cx-(x0+x1)*c/2,cy-(y0+y1)*c/2)
    sm=lambda ch,k=(2,2):EX.small(ch,1,1,7,5,2,k)[0]
    q=sm('n'); put('ⁿ',Pen().blob(q,C2,S2,35,7*CELL+12-5*C2-9),max(x for x,_ in q)*C2+C2+70); put('‰',Pen().ring(190,583,150,86).ring(550,150,150,86).ring(900,150,150,86).blob(ln(0,0,4,6),ox=112),1090)
    for ch,q in EX.UNIT.items():
        if has(ch): continue
        if '|' in q:
            z=[EX.word(q_,1,1,7,5,1,16,[(2,2),(2,1),(1,1)])[0] for q_ in q.split('|')]; c=min(54,880/max(ext(p)[1]-ext(p)[0] for p in z)); P=Pen(); x0,x1,y0,y1=ext(z[0]); P.blob(z[0],c,c*1.24,480-(x0+x1)*c/2,350+62); P.blob({(x,0) for x in range(14)},62,58,480-7*62,350-31)
            x0,x1,y0,y1=ext(z[1]); put(ch,P.blob(z[1],c,c*1.24,480-(x0+x1)*c/2,350-62-y1*c),A); continue
        p,v=EX.word(q,1,1,7,5,2,14,[(2,2),(2,1),(1,1)]); c=min(82,900/v); x0,x1,y0,y1=ext(p); put(ch,Pen().blob(p,c,max(60,c*1.26),480-(x0+x1)*c/2,350-3.5*c),A)
    for i in range(26):
        u,l=chr(65+i),chr(97+i); d=lambda P,ch:seat(P,sm(ch,(2,2) if ch not in 'mwMW' else (1,1) if ch in 'MW' else (2,1)),480,350,62,78); put(chr(0x24B6+i),d(Pen().rim(),u),A); put(chr(0x24D0+i),d(Pen().rim(),l),A); put(chr(0x249C+i),d(par(Pen()),l),A)
    put('㉿',seat(Pen().rim(),sm('K'),480,350,64,78),A); G7=bead.Grid(7)
    def ga(j):
        w=4 if j in 'ㄱㄴㄷㅋㅌ' else 5; h=7 if j in 'ㅊㅎ' else 6; return set(G7.jamo(j,(0,0,w,h),1,1,'A'))|{(w+1,y) for y in range(-1 if h<7 else 0,7)}|{(w+2,3)}
    for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'):
        n=7 if j in'ㅅㅈㅊㅎㅍ' else 5; h=7 if j in'ㅊㅎ' else 6 if j in'ㅈ' else 5; px=G7.jamo(j,(0,0,n,h),1,1,'A'); c=66 if h<7 else 60
        put(chr(0x326E+i),seat(Pen().rim(),ga(j),480,350,60,72),A); put(chr(0x320E+i),seat(par(Pen()),ga(j),480,350,60,72),A); put(chr(0x3200+i),seat(par(Pen()),px,480,350,c,c*1.2),A)
    # 도형
    n=9; fr=R(0,0,n,n)-R(1,1,n-1,n-1); c=96; sq=lambda p,S=62:Pen().blob(p,c,S,480-n*c/2,350-n*c/2); put('▤',sq(fr|{(x,y) for x in range(n) for y in(2,4,6)}),A); put('▥',sq(fr|{(x,y) for y in range(n) for x in(2,4,6)}),A); put('▦',sq(fr|{(x,y) for x in range(n) for y in range(n) if x in(2,4,6) or y in(2,4,6)}),A)
    k=13; e=c*(n-1)/(k-1); f2=R(0,0,k,k)-R(1,1,k-1,k-1); s2=lambda f:(lambda P:P.blob(fr,c,62,480-n*c/2,350-n*c/2).blob({(x,y) for x in range(1,k-1) for y in range(1,k-1) if f(x,y)}-{(x,y) for x in(1,k-2) for y in(1,k-2)},e,34,480-k*e/2,350-k*e/2))(Pen())
    put('▧',s2(lambda x,y:(x+y)%3==0),A); put('▨',s2(lambda x,y:(x-y)%3==0),A); put('▩',s2(lambda x,y:(x+y)%4==0 or (x-y)%4==0),A); put('▣',sq(fr|R(3,3,6,6),84),A)
    from pathops import Path,op,PathOp
    def cut(f,h,kind):
        q=Pen(); p1=Path(); p2=Path(); q.p=p1.getPen(); f(q); q.p=p2.getPen(); h(q); P=Pen(); op(p1,p2,kind).draw(P.p); return P
    def rect(q,x0,y0,x1,y1): q.p.moveTo((x0,y0)); [q.p.lineTo(z) for z in((x1,y0),(x1,y1),(x0,y1))]; q.p.closePath()
    half=lambda x0,x1:cut(lambda q:q.ring(480,350,420,92),lambda q:cut2(q,x0,x1),PathOp.UNION)
    def cut2(q,x0,x1):
        p1=Path(); p2=Path(); z=Pen(); z.p=p1.getPen(); z.oval(480,350,420); z.p=p2.getPen(); rect(z,x0,-200,x1,900); op(p1,p2,PathOp.INTERSECTION).draw(q.p)
    put('◐',half(0,480),A); put('◑',half(480,960),A); put('⊙',Pen().ring(480,350,420,92).oval(480,350,120),A)
    dm,n=N['◆']; e=(n-1)/2; rim={(x,y) for x,y in dm if abs(abs(x-e)+abs(y-e)-e)<1}; put('◈',Pen().blob(rim|{(x,y) for x,y in dm if abs(x-e)+abs(y-e)<=e*.36},bead.BOX/n,bead.stroke(n)*.8,30,-100),A)
    # 그림
    hol=lambda p:{(x,y) for x,y in p if not all((x+i,y+j) in p for i,j in((1,0),(-1,0),(0,1),(0,-1)))}; up=lambda s:EX.cells(s.split()); pic=lambda ch,p,S=1.2:(lambda b:(lambda c:put(ch,seat(Pen(),p,480,350,c,c*S),A))(min(900/(b[1]-b[0]),900/(b[3]-b[2]),96)))(ext(p))
    sp=up('.....#..... ....###.... ...#####... ..#######.. .#########. ########### ########### ########### .####.####. .....#..... ....###....'); cl=up('....###.... ...#####... ...#####... ....###.... .##.###.##. ########### ########### ####.#.#### .##..#..##. .....#..... ....###....')
    pic('♠',sp); pic('♤',hol(sp)); pic('♣',cl); pic('♧',hol(cl)-{(5,5)}|{(5,1),(5,2)})
    for ch,q in {**EX.PICS,'☎':'...#######... .###########. #####...##### ###.#####.### ....#...#.... ...##.#.##... ..###...###.. .###########. .###########.'}.items():
        if ch in '☎☏♨☞': pic(ch,up(q),1.14)
    h=up(EX.HAND); m=max(x for x,_ in h); pic('☜',{(m-x,y) for x,y in h},1.14)
    pic('♩',up('...# ...# ...# ...# ...# ...# ...# .### #### #### .##.'),1.3); pic('♭',up('#... #... #... #... #... ###. #..# #..# #.#. ##.. #...'),1.3)
    ne=up('...###### ........# .......## ......#.# .....#..# ....#...# ...#..... ..#...... .#.......'); ne=up('..####### ........# .......## ......#.# .....#..# ....#...# ...#....# ..#...... .#.......'); s9=8
    for ch,p in('↗',ne),('↖',{(s9-x,y) for x,y in ne}),('↘',{(x,s9-y) for x,y in ne}),('↙',{(s9-x,s9-y) for x,y in ne}): pic(ch,p,1.16)
    pic('↕',up('...#... ..###.. .#.#.#. #..#..# ...#... ...#... ...#... #..#..# .#.#.#. ..###.. ...#...'),1.3); pic('⇔',up('...#.....#... ..#.......#.. .###########. #...........# .###########. ..#.......#.. ...#.....#...'),1.1)
    put('〃',seat(Pen(),{(0,0),(0,1),(2,0),(2,1)},480,350,CELL,115),A); put('￢',seat(Pen(),{(x,0) for x in range(6)}|{(5,-1)},480,350,CELL,115),A)
    put('♀',Pen().ring(246,476,200,104).blob({(1,0),(1,1),(1,2),(0,1),(2,1)},88,100,246-132,30),492); put('♂',Pen().ring(246,226,200,104).blob({(0,0),(1,1),(2,2),(3,3),(1,3),(2,3),(3,2),(3,1)},82,100,355,335),720)
    lf=lambda s:(lambda q:mv(q,-min(x for x,_ in q)))(PS.num(s,0,4)); wd=lambda s:max(x for x,_ in lf(s))+1; top=7*CELL+12-5*C2-9
    for ch,x in zip('⅛⅜⅝⅞','1357'): w1=wd(x)*C2; x2=35+w1+190; put(ch,Pen().blob(lf(x),C2,S2,35,top).blob(lf('8'),C2,S2,x2,9).blob(ln(0,0,3,6),CELL,S2,35+w1-60,6),x2+wd('8')*C2+35)
    for ch,px in PS.mixed().items(): g[ord(ch)]=poly({(x,y+3) for x,y in px},A/16,70,-240).getCharString(); a[ord(ch)]=A
    # 실무에서 자주 찾는 것
    put('⋯',Pen().blob({(0,3),(2,3),(4,3)}),W(5)); put('ː',Pen().blob({(0,6),(1,6),(2,6),(1,5),(1,1),(0,0),(1,0),(2,0)},64,76,46,366-3.5*64),284); box={(x,y) for x in range(9) for y in range(9) if x in(0,8) or y in(0,8)}; bx=lambda P:P.blob(box,88,96,480-4.5*88,350-4.5*88)
    put('☐',bx(Pen()),A); put('☑',seat(bx(Pen()),up('......# .....#. #...#.. .#.#... ..#....'),480,350,74,92),A); put('✔',seat(Pen(),up('.......# ......## .....##. #...##.. ##.##... .###.... ..#.....'),480,350,104,122),A); put('✕',seat(Pen(),ln(0,0,6,6)|ln(0,6,6,0),480,350,104,122),A)
    put('✉',seat(Pen(),up('########### ##.......## #.##...##.# #...###...# #....#....# #.........# #.........# ###########'),480,350,80,88),A); put('〓',Pen().blob({(x,y) for x in range(9) for y in(0,1,3,4)},CELL*.98,115,480-4.5*CELL*.98,350-2.5*CELL*.98),A); put('￣',Pen().blob({(x,0) for x in range(9)},CELL,115,480-4.5*CELL,7*CELL+48),A)
    if has('Å'): g[0x212B]=g[0xC5]; a[0x212B]=a[0xC5]
    for n,js in((11,None),(14,'ㅩㅫㅴㅵㆈㆋ')):
        for j,px in EX.oldpx(bead.Grid(n)).items():
            if js is None or j in js: put(j,Pen().blob(px,bead.BOX/n,bead.stroke(n),30,-100),A)
AC2={'́':'.#|#.','̀':'#.|.#','̂':'.#.|#.#','̌':'#.#|.#.','̈':'#.#','̄':'###','̊':'.#.|#.#|.#.','\u0306':'#..#|.##.','\u0307':'#','\u030b':'.#.#|#.#.'}
# ───── 주사선체와 오락실체: 같은 줄이 이어지면 한 부품으로 묶어 파일을 줄인다
def runs(px):
    o={}
    for x,y in px: o.setdefault(y,[]).append(x)
    for y,v in o.items():
        v.sort(); r=[]
        for x in v:
            if r and r[-1][1]==x: r[-1][1]=x+1
            else: r.append([x,x+1])
        o[y]=r
    return o
def cellfont(en,ko,M,S,E,u,dy,A,asc,desc,part,keyf,wt,gap,tgt,step,air=0,pole=0):
    """M: 로마자, S: 기호, E: 한글 틀, u: 칸, dy: 한글을 내리는 줄 수, A: 한글 너비(칸)"""
    from grid import key
    ex={};g={};a={}
    def glyph(px,lv=0):
        p=TTGlyphPen({}); p.glyphSet=ex; R=runs(px); B={}
        for y,r in R.items():
            for i,(x0,x1) in enumerate(r): B[y,x0]=(x1-x0,keyf(y,r[i+1][0]-x1 if i+1<len(r) else 99))
        for y,x in sorted(B):
            if (y,x) not in B: continue
            v=B[y,x]; k=1
            while k<step and B.get((y+k,x))==(v[0],keyf(y+k,0 if 0 else v[1]) if part.row else v[1]): k+=1
            for i in range(k): del B[y+i,x]
            n='p%d_%s_%d%s'%(v[0],str(v[1]).replace('.','_').replace('-','m'),k,'abcdefg'[lv+3] if lv else '')
            if n not in ex: ex[n]=(part(v[0],v[1],k,lv),0)
            p.addComponent(n,(1,0,0,1,x*u,y*u))
        return p.glyph()
    spaces(g,a,lambda:TTGlyphPen(None).glyph(),gap[1]*u,A*u,gap[2]*u); Q={}
    l0,r0=gap[0]; pad=lambda ch:pole*(ch in POLE); mv=lambda p,d,e=0:{(x+d,y+e) for x,y in p}
    for ch,(px,w) in M.G.items(): e=l0+pad(ch); Q[ch]=(mv(px,e),w+e+r0); g[ord(ch)]=glyph(Q[ch][0]); a[ord(ch)]=(w+e+r0+(air if ch.isalpha() else 0))*u      # air: 줄 꼬리가 긴 벌은 로마자 사이를 한 칸 더 띈다. 커닝은 띄기 전 폭으로 잰다
    for ch,(px,w) in S.all().items():
        if ch in M.G: continue
        e=l0+pad(ch); d=(A-E.W)//2 if w is None else 0 if w==A else e; g[ord(ch)]=glyph(mv(px,d)); a[ord(ch)]=(A if w is None or w==A else w+e+r0)*u
        if w is not None and w!=A and ch in '·~|': Q[ch]=(mv(px,e),w+e+r0)
    d=(A-E.W)//2
    if not PLAIN:
        import extra_px as EX
        N,G=EX.extra(EX.cellF(M,S)); KE=set(g)-set(map(ord,'×÷±≠≤≥∞√'))
        for ch,(px,w) in N.items():
            if ord(ch) not in KE: g[ord(ch)]=glyph(mv(px,l0)); a[ord(ch)]=(w+l0+r0)*u
        for ch,px in G.items():
            if ord(ch) not in KE: g[ord(ch)]=glyph(mv(px,d)); a[ord(ch)]=A*u
        for ch in '×÷±≠≤≥∞√':      # 셈 부호는 제 폭을 준다
            p=S.all()[ch][0]; m=min(x for x,_ in p); w=max(x for x,_ in p)-m+1; e=max(w,M.G['+'][1]) if ch not in '∞√' else w; m-=(e-w)//2; w=e; g[ord(ch)]=glyph(mv(p,l0-m)); a[ord(ch)]=(w+l0+r0)*u
        for ch,px in S.mixed().items(): g[ord(ch)]=glyph(px); a[ord(ch)]=A*u
        for ch,px in EX.oldpx(E).items(): g[ord(ch)]=glyph(mv(px,d,-dy)); a[ord(ch)]=A*u
    for j in COMP: g[ord(j)]=glyph(mv(E.alone(j),d,-dy)); a[ord(j)]=A*u
    from grey import H as SAM
    LIFT=3      # 1.0: 성긴 글자(그 스 고)는 한 단계 더 굵게. 빽빽한 쪽은 활 훌 빨이 흐려지지 않게 -2 그대로
    import math,statistics as st
    nc=lambda i:len(E.syl(*key(i)))/(A+(key(i)[1] in 'ㅐㅒㅔㅖㅙㅞ')); MID=st.mean(nc(ord(c)-0xAC00) for c in SAM)
    lev=lambda i:max(-2,min(LIFT,round(math.log(MID/nc(i))/.16)))      # 글줄의 회색조: 성긴 글자는 줄과 점을 조금 굵게, 빽빽한 글자는 조금 가늘게
    for i in ONLY: g[0xAC00+i]=glyph(mv(E.syl(*key(i)),d,-dy),lev(i)); a[0xAC00+i]=(A+(key(i)[1] in 'ㅐㅒㅔㅖㅙㅞ'))*u      # 오른쪽 끝에 기둥이 서는 글자는 한 칸 넓게
    K=kernings(Q,[c for c in PAIR if c in Q],u,tgt,-3,2,reach=2,near=.5); print(en,'부품',len(ex),flush=True)
    g[0xAD],a[0xAD]=g[45],a[45]
    build(en,ko,'Regular',1008,asc,desc,g,a,K,ttf=True,extra=ex,ver=VER,weight=wt,cap=M.C*u,xh=M.X*u)
def crt():
    from cellroman import CR,CS,SCAN
    u=36; H=12; LEAD=.35*u; UP=6      # 1008은 36의 28배: 84의 배수 크기에서 줄 24와 틈 12가 화소에 맞는다. UP은 줄의 위끝을 화소 금에 맞추는 값
    def part(n,t,k,lv=0):
        """왼쪽은 둥글게 시작하고 오른쪽은 길게 가늘어지는 줄 k개"""
        p=TTGlyphPen(None); x0=-.1*u; x1=(n-.25)*u; e=(n+t)*u; f=lambda x,y:(round(x),round(y)); q=.4142
        for i in range(k):
            m=(i+.5)*u+UP; a,b=LEAD,H+lv*(.6 if lv<=0 else 1.1)      # 1.0: 성긴 쪽은 단계마다 더 굵게
            p.moveTo(f(x0+a,m+b)); p.lineTo(f(x1,m+b)); p.qCurveTo(f(x1+(e-x1)*2/3,m),f(e,m)); p.qCurveTo(f(x1+(e-x1)*2/3,m),f(x1,m-b)); p.lineTo(f(x0+a,m-b)); p.qCurveTo(f(x0+a-a*q,m-b),f(x0,m-b*q),f(x0,m)); p.qCurveTo(f(x0,m+b*q),f(x0+a-a*q,m+b),f(x0+a,m+b)); p.closePath()
        return p.glyph()
    part.row=False; TRAIL=4.5      # 1.0(1.000): 글자 안쪽으로 넓게 열린 자리에서는 잔상 꼬리를 틈의 절반까지(이 칸 수까지) 끈다. 0.900까지는 2
    cellfont('Jusaseon','주사선체',CR,CS,SCAN,u,3,27,25*u,7*u,part,lambda y,g:min(TRAIL,g*.5) if 3<g<99 else 2 if g>2 else 1.5 if g==2 else .5,400,((1,2),8,4),3,25,air=1,pole=1)
def dot():
    from cellroman import AR,AS,ARCADE
    u=42; DX,DY=-10,10      # 1008은 42의 24배: 48의 배수 크기에서 점의 한가운데가 화소 한가운데에 온다
    def rad(y): y=min(18,max(-2,y)); return 20.5-FADE*((18-y)/20)**1.2
    FADE=8      # 1.0: 아래로 갈수록 작아지는 점. 0.700은 8로 바닥 줄(그 스 고의 보, 받침)이 옅었다
    def part(n,y,k,lv=0):
        p=TTGlyphPen(None)
        for j in range(k):
            r=min(20.6,rad(y+j)*(1+lv*(.028 if lv<=0 else .05))); q=r*.4142      # 1.0: 성긴 글자의 아래쪽 작은 점을 더 키운다
            for i in range(n):
                X=(i+.5)*u+DX;Y=(j+.5)*u+DY;f=lambda a,b:(round(X+a),round(Y+b))
                p.moveTo(f(r,0));p.qCurveTo(f(r,-q),f(q,-r),f(0,-r));p.qCurveTo(f(-q,-r),f(-r,-q),f(-r,0));p.qCurveTo(f(-r,q),f(-q,r),f(0,r));p.qCurveTo(f(q,r),f(r,q),f(r,0));p.closePath()
        return p.glyph()
    part.row=True
    cellfont('Oraksil','오락실체',AR,AS,ARCADE,u,2,22,21*u+DY,6*u-DY,part,lambda y,g:y,800,((1,1),7,3),2,1)
if __name__=='__main__':
    F={'it':italic,'blob':drops,'crt':crt,'dot':dot}
    for k in sys.argv[1:] or F: F[k]()
