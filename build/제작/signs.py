# 벡터 글꼴 공통 부호: 기호, 화살표, 도형, 수학, 화폐, 원문자, 악센트 로마자
from vec import *
import math
from pathops import LineCap,LineJoin
def mv(ps,x=0,y=0,k=1): return [p.transform(k,0,0,k,x,y) for p in ps]
def poly(pts):
    p=Path();P=p.getPen();P.moveTo(pts[0]);[P.lineTo(q) for q in pts[1:]];P.closePath();return p
def inner(p,g):
    """모양 안쪽으로 g만큼의 테두리"""
    s=Path(p);s.stroke(g*2,LineCap.BUTT_CAP,LineJoin.MITER_JOIN,8);s.simplify(fix_winding=False)
    return clip(orient(s),p)
AX=346      # 셈 부호와 줄표의 가운데 축: 숫자의 허리(350)와 한글의 한가운데(347) 사이
def gash(p,x,y,c,sx=1,sy=1,L=170):
    """(x,y)를 지나는 45도 틈. 모깎기체의 획이 꺾이는 자리를 가른다"""
    q=.70711; a,b=L*q,c/2*q; return minus(p,poly([(x-sx*a-b,y-sy*a+sx*sy*b),(x+sx*a-b,y+sy*a+sx*sy*b),(x+sx*a+b,y+sy*a-sx*sy*b),(x-sx*a+b,y-sy*a-sx*sy*b)]))
def ring8(x,y,r,w,c=0):
    """여덟모 테. c는 빗변 한가운데의 틈"""
    f=lambda r:poly([(x+r*a,y+r*b) for a,b in((.414,1),(1,.414),(1,-.414),(.414,-1),(-.414,-1),(-1,-.414),(-1,.414),(-.414,1))]); p=minus(f(r),f(r-w))
    if c:
        for sx,sy in((1,1),(1,-1),(-1,1),(-1,-1)): p=gash(p,x+sx*(r-w/2)*.707,y+sy*(r-w/2)*.707,c,sx,sy,w*1.6)
    return p
def settle(G,st,XH,C=700):
    """로마자 쪽에서 온 부호를 한글 곁에 앉힌다: 줄표와 셈 부호의 축, 쌍점의 높이, 모깎기체의 점과 묶음표, 질주체 ₩, 굽은관체 &"""
    t,h=st.tv,st.th; tri=st.kind=='tri'; cw=getattr(st,'cw',0); pv,ph=min(t,130),min(h,120); bd=lambda ps:union(ps).bounds; flip=lambda a:(mv([p.transform(-1,0,0,1,0,0) for p in a[0]],a[1]),a[1])
    if cw and t<100:      # 가는 벌의 점은 획보다 크게: 작은 크기에서 마침표가 사라지지 않는다
        d=88; D=lambda x,y:rect(x,y,x+d,y+d); tail=lambda x,y:poly([(x,y+d),(x+d,y+d),(x+d,y),(x+d*.52,y-d*.8),(x+d*.04,y-d*.8),(x+d*.36,y),(x,y)]); top=C-d; o=2*C-d*1.8; spin=lambda a:([orient(p.transform(-1,0,0,-1,a[1],o)) for p in a[0]],a[1])
        G['.']=([D(0,0)],d); G[',']=([tail(0,0)],d); G['·']=([D(0,C*.43-d/2)],d); G[':']=([D(0,0),D(0,XH-d)],d); G[';']=([tail(0,0),D(0,XH-d)],d); G['…']=([D(i*d*1.85,0) for i in range(3)],d*4.7)
        G['’']=([tail(0,top)],d); G['”']=([tail(0,top),tail(d*1.55,top)],d*2.55); G['‘']=spin(G['’']); G['“']=spin(G['”'])
        for c in '!?':
            p=union(G[c][0]); q=clip(p,rect(-99,-9,999,t*.7)).bounds; x=(q[0]+q[2])/2; l=max(0,d/2-x); G[c]=(mv([clip(p,rect(-99,d+54,999,C+9)),D(x-d/2,0)],l),max(G[c][1]+l,x+d/2+l))
    if cw:      # 묶음표: 모서리를 크게 깎고, 한글처럼 꺾이는 자리마다 틈을 낸다
        a,b=C+90-ph/2,-110+ph/2; big=t>100; x=pv/2; kx,ky=(150,150) if big else (140,170); w=x+kx+(40 if big else 50)
        p=line([(w,a),(x+kx,a),(x,a-ky),(x,b+ky),(x+kx,b),(w,b)],pv,ph,st,miter=8); m=kx*.5
        G['(']=([p],w) if not big else ([gash(gash(p,x+m,a-ky*.5,cw,-1,1),x+m,b+ky*.5,cw,-1,-1)],w); G[')']=flip(G['('])
        w=210; p=line([(w,a),(x,a),(x,b),(w,b)],pv,ph,st); G['[']=([gash(gash(p,x,a,cw,-1,1),x,b,cw,-1,-1)],w); G[']']=flip(G['['])
        ps,w=G['「']; p=gash(union(ps),x,C+70,cw,-1,1); G['「']=([p],w); G['」']=([orient(p.transform(-1,0,0,-1,w,C-30))],w)
    if st.neat and not cw:      # 질주체: 가로대가 W를 조각내지 않고 한 덩이로 지난다
        ps,w=G['W']; G['₩']=([union(ps),rect(-44,296,w+44,296+64)],w)
    if st.circle:      # &: 두 고리와 다리를 한 획 굵기로 잇고, 이음매에 남는 끝이 없게 한다
        e=(t+h)/2; a,b=148,206; o=lambda x,y,r:ell(x,y,r,r); y0=C-a+2; leg=lambda q:line(q,e,e,st)
        body=union([o(b,y0,a),o(b,b,b),leg([(b-20,b+b*.30),(2*b+150,-120)]),leg([(b,e/2),(b+70,e/2),(2*b+84,b+70)])])
        body=minus(minus(body,o(b,y0,a-e)),o(b,b,b-e)); d=2*b+84
        body=clip(body,rect(-9,0,999,C+9)); G['&']=([body],bd([body])[2])
    dy=AX-C*.43
    for c in '-–—+=~→←<>·': ps,w=G[c]; G[c]=(mv(ps,0,dy),w)
    for c in ':;': y=(bd(G[':'][0])[1]+bd(G[':'][0])[3])/2 if c==':' else y; ps,w=G[c]; G[c]=(mv(ps,0,AX-y),w)
ACC={'\u0301':'ÁÉÍÓÚÝáéíóúýĆćĹĺŃńŔŕŚśŹź','\u0300':'ÀÈÌÒÙàèìòù','\u0302':'ÂÊÎÔÛâêîôûĈĉĜĝĤĥĴĵŜŝŴŵŶŷ','\u0303':'ÃÑÕãñõĨĩŨũ','\u0308':'ÄËÏÖÜŸäëïöüÿ','\u030a':'ÅåŮů','\u0304':'ĀĒĪŌŪāēīōū','\u030c':'ŠŽČšžčĎĚěŇňŘřŤ',
 '\u0306':'ĂăĔĕĞğĬĭŎŏŬŭ','\u0307':'ĊċĖėĠġİŻż','\u030b':'ŐőŰű'}
def signs(st,G,W,XH):
    """G: latin()이 낸 글자들. 반환: {글자: (획 모음, 폭)}"""
    import unicodedata
    t,h=st.tv,st.th; tri=st.kind=='tri'; rnd=st.corner=='round' or tri; C=700; E={}; settle(G,st,XH)
    big=t>100; g=min(t,106 if big else 92); gh=min(h,96 if big else 84); hy=AX; f=min(t,84 if big else 70);      # hy: 한글 곁에서도 어울리는 가운데 높이
    u=lambda c:union(G[c][0]); wd=lambda c:G[c][1]
    ln=lambda pts,w=g:line(pts,w,w,st)
    flip=lambda a:(mv([p.transform(-1,0,0,1,0,0) for p in a[0]],a[1]),a[1])
    spin=lambda a,y:(mv([p.transform(-1,0,0,-1,0,0) for p in a[0]],a[1],y),a[1])
    dot=lambda x,y,r:ell(x,y,r,r) if st.dot=='circle' else rect(x-r,y-r,x+r,y+r)
    # ── 문장 부호
    E['‐']=G['-'];E['―']=G['—'];E['•']=([ell(120,hy+30,120,120) if st.dot=='circle' and not tri else poly([(0,hy+30),(130,hy+160),(260,hy+30),(130,hy-100)]) if tri else rect(0,hy-75,210,hy+135)],260 if tri else 240 if st.dot=='circle' else 210)
    E['•']=(mv(E['•'][0],0,-30),E['•'][1])
    E['‚']=G[','];E['„']=(G[','][0]+mv(G[','][0],wd(',')+40),wd(',')*2+40)
    E['¡']=spin(G['!'],XH);E['¿']=spin(G['?'],XH)
    E['′']=([ln([(0,C-210),(90,C)],f)],110);E['″']=([ln([(0,C-210),(90,C)],f),ln([(f+65,C-210),(f+155,C)],f)],f+175)
    E['¦']=([rect(0,-150,f,220),rect(0,340,f,790)],f)
    E['†']=([rect(150-g/2,-90,150+g/2,C),rect(0,C-190-gh,300,C-190)],300)
    E['‡']=([rect(150-g/2,-90,150+g/2,C),rect(0,C-170-gh,300,C-170),rect(0,80,300,80+gh)],300)
    s=min(t,94 if big else 78);E['§']=(strokes([[(1,.86),(1,1,'r'),(0,1,'r'),(0,.64,'r'),(1,.64,'r'),(1,.36)],[(0,.64),(0,.36,'r'),(1,.36,'r'),(1,0,'r'),(0,0,'r'),(0,.14)]],(0,-90,360,C+60),s,min(h,90 if big else 78),st),360)
    E['¶']=([rect(0,300,260,C,(150,0,0,150) if rnd else (90,0,0,90)) if st.corner!='cut' else poly([(80,300),(260,300),(260,C),(80,C),(0,C-80),(0,380)]),rect(250-f,-60,250,C),rect(250+50,-60,300+f,C),rect(200,C-f,300+f,C)],300+f)
    if tri: E['¶']=([poly([(260,300),(260,C),(150,C),(0,C-200)]),rect(250-f,-60,250,C),rect(250+50,-60,300+f,C),rect(200,C-f,300+f,C)],300+f)
    E['¬']=([rect(0,hy+10,420,hy+10+gh),rect(420-g,hy-130,420,hy+10+gh)],420)
    E['【']=([minus(rect(0,-110,240,C+90),ell(330,295,190,470)) if rnd and not tri else poly([(0,-110),(240,-110),(120,110),(120,C-130),(240,C+90),(0,C+90)] if not tri else [(0,-110),(240,-110),(100,295),(240,C+90),(0,C+90)])],240);E['】']=flip(E['【'])
    E['〔']=([ln([(210,C+60),(g/2,C-60),(g/2,40),(210,-80)],g)],210);E['〕']=flip(E['〔'])
    E['｢']=G['「'];E['｣']=G['」']
    # ── 온각 부호
    E['、']=([ln([(50,170),(200,0)],g)],880);E['。']=([minus(ell(130,110,120,120),ell(130,110,120-min(f,62),120-min(f,62)))],880)
    E['∼']=G['~']
    # ── 수학
    r=172;E['×']=([ln([(200-r,hy-r),(200+r,hy+r)]),ln([(200-r,hy+r),(200+r,hy-r)])],400)
    k=max(g*.62,44); dt=lambda x,y:poly([(x,y+k*1.25),(x+k*1.25,y),(x,y-k*1.25),(x-k*1.25,y)]) if tri else dot(x,y,k); z=gh/2+k*(1.25 if tri else 1)+44; E['÷']=([rect(0,hy-gh/2,400,hy+gh/2),dt(200,hy+z),dt(200,hy-z)],400)
    y=hy+gh*.5+34; E['±']=([rect(0,y-gh/2,400,y+gh/2),rect(200-g/2,y-176,200+g/2,y+176),rect(0,y-176-44-gh,400,y-176-44)],400)
    E['≠']=(G['='][0]+[ln([(90,hy-270),(310,hy+270)],g*.8)],400)
    for a,d in(('≤',0),('≥',1)):
        z=g*.95; y=hy+78; v=clip(ln([(460,y+230),(z,y),(460,y-230)]),rect(-99,y-999,400,y+999)); b=v.bounds; v=v.transform(1,0,0,1,-b[0],0); y0=b[1]-46; q=[v,rect(0,y0-gh,400-b[0],y0)]; E[a]=(q,400-b[0]) if not d else flip((q,400-b[0]))
    if st.corner=='cut': o=lambda x:strokes([[(0,0,'r'),(0,1,'r'),(1,1,'r'),(1,0,'r'),(0,0,'r')]],(x,hy-150,x+340,hy+150),g,gh,st)
    else: o=lambda x:[minus(ell(x+170,hy,170,150),ell(x+170,hy,170-g,150-gh))]
    E['∞']=(o(0)+o(340-g),680-g)
    if tri:      # 세모꼴의 ∞는 마름모 둘
        o=lambda x,r:poly([(x-r*1.12,hy),(x,hy+r),(x+r*1.12,hy),(x,hy-r)]); q=165; k=min(g*1.36,96); a=q*1.12; s=a*2-g*.75; E['∞']=([minus(union([o(a,q),o(a+s,q)]),union([o(a,q-k),o(a+s,q-k)]))],a*2+s)
    E['√']=([ln([(0,300),(100,330),(220,20),(370,C),(640,C)],min(g,94 if big else 76))],640)
    E['✓']=([ln([(0,300),(210,70),(600,620)],min(t,110))],620)
    # ── 화살표
    a=clip(u('→'),rect(350,-99,999,999)); E['↔']=([union([a,orient(a.transform(-1,0,0,1,701,0))])],700)      # 반쪽을 뒤집어 잇는다: 가로대가 화살촉 밖으로 나오지 않게
    b=min(g,84 if big else 64);E['⇒']=([rect(0,hy+55,520,hy+55+b),rect(0,hy-55-b,520,hy-55),ln([(430,hy+250),(690,hy),(430,hy-250)],g)],760)
    # ── 도형
    T=[(400,740),(800,20),(0,20)];up=poly(T);dn=up.transform(1,0,0,-1,0,700);rt=poly([(60,750),(780,350),(60,-50)]);lf=rt.transform(-1,0,0,1,840,0)
    di=poly([(380,770),(760,350),(380,-70),(0,350)])
    for a,b_,p,w in(('▲','△',up,800),('▼','▽',dn,800),('▶','▷',rt,800),('◀','◁',lf,800),('◆','◇',di,760)): E[a]=([p],w);E[b_]=([inner(p,g*.8)],w)
    z=min(g,82 if big else 62);E['◎']=([minus(ell(390,350,380,380),ell(390,350,380-z,380-z)),ell(390,350,190,190)],780)
    pts=[(400+(390 if i%2==0 else 190)*math.sin(i*math.pi/5),330+(390 if i%2==0 else 190)*math.cos(i*math.pi/5)) for i in range(10)];E['☆']=([inner(poly(pts),min(g*.6,62 if big else 50))],800)
    if rnd:
        p=Path();P=p.getPen();P.moveTo((400,-20));P.curveTo((250,150),(10,290),(10,500));P.curveTo((10,640),(110,720),(215,720));P.curveTo((300,720),(370,670),(400,590));P.curveTo((430,670),(500,720),(585,720));P.curveTo((690,720),(790,640),(790,500));P.curveTo((790,290),(550,150),(400,-20));P.closePath();H=p
    else: H=poly([(400,-20),(10,370),(10,580),(140,710),(290,710),(400,600),(510,710),(660,710),(790,580),(790,370)])
    E['♥']=([H],800);E['♡']=([inner(H,g*.75)],800)
    n=min(t,80);hd=lambda x,y:ell(x,y,125,95)
    E['♪']=([hd(125,80),rect(250-n,80,250,740),ln([(250-n/2,690),(400,560),(400,400)],n)],400+n/2)
    E['♬']=([hd(125,60),hd(555,60),rect(250-n,60,250,740),rect(680-n,60,680,740),rect(170,740-min(h,90),680,740),rect(170+80-n,520-30,680,520+40)],680)
    # ── 화폐, 단위, 약물
    w=max(W,t*2.4);E['£']=(strokes([[(1,.78),(1,1,'r'),(.22,1,'r'),(.22,0)],[(0,0),(1,0)],[(0,.48),(.8,.48)]],(0,0,w,C),t,min(h,C/4.2),st),w)
    q=min(h,66);w=wd('Y');E['¥']=(G['Y'][0]+[rect(0,250,w,250+q),rect(0,250-q-44,w,250-44)],w)
    w=wd('c');x=w*(.714 if tri else .55);E['¢']=(G['c'][0]+[rect(x-f/2,-95,x+f/2,12),rect(x-f/2,XH-12,x+f/2,XH+95)],w)
    d=G['°'];E['℃']=(d[0]+mv(G['C'][0],d[1]+50),d[1]+50+wd('C'));E['℉']=(d[0]+mv(G['F'][0],d[1]+50),d[1]+50+wd('F'))
    for i,r_ in enumerate(['I','II','III','IV','V','VI','VII','VIII','IX','X']):
        x=0;o_=[];gp=max(t*.5,60)
        for c in r_: o_+=mv(G[c][0],x);x+=wd(c)+gp
        q=min(h*.6,50); x-=gp; E[chr(0x2160+i)]=(mv([union(o_)],30)+[rect(0,C-q,x+60,C),rect(0,0,x+60,q)],x+60)   # 위아래를 이어 한 글자로 묶는다
    E['µ']=(G['u'][0]+[rect(67,-190,67+t,h) if tri else rect(0,-190,min(t,wd('u')/2.6),XH)],wd('u'))
    # ── 악센트
    m=min(t,h,74); B=m if m>45 else max(m,36)
    octa=lambda x,y,r:poly([(x+r*a,y+r*b) for a,b in((.414,1),(1,.414),(1,-.414),(.414,-1),(-.414,-1),(-1,-.414),(-1,.414),(-.414,1))]); gem=lambda x,y,r:poly([(x,y+r),(x+r,y),(x,y-r),(x-r,y)])
    def mark(c,y,H):   # 가운데 x=0, 밑선 y, 높이 H
        if c=='́': return [clip(ln([(-70,y-60),(70,y+H+60)] if 0 else [(-95,y-H*.6),(95,y+H*1.6)],B),rect(-200,y,200,y+H))]
        if c=='̀': return [p.transform(-1,0,0,1,0,0) for p in mark('́',y,H)]
        if c in('̂','̌'):
            p=clip(ln([(-150,y-H*.35),(0,y+H-B*.45),(150,y-H*.35)],B*.85),rect(-200,y,200,y+H));return [p if c=='̂' else p.transform(1,0,0,-1,0,2*y+H)]
        if c=='̈': e=min(H*.46,50,t*.6+14);return [poly([(x-e*1.15,y+H/2-e),(x+e*1.15,y+H/2-e),(x,y+H/2+e)]) if tri else dot(x,y+H/2,e) for x in(-95,95)]
        if c=='̄': return [rect(-130,y+H/2-B*.4,130,y+H/2+B*.4)]
        if c=='̊': R=H*.62 if st.circle else H*.58; q=min(B*.62,R*.55); m_=y+R-(12 if y<C else 26); O=(lambda r:ell(0,m_,r,r)) if st.circle else (lambda r:gem(0,m_,r*1.2)) if tri else (lambda r:octa(0,m_,r)); return [minus(O(R),O(R-q*(1.2 if tri else 1)))]
        if c=='\u0306':      # 반달: 굽은 벌은 그릇, 나머지는 바닥이 판판한 꺾은선(꼴이 ˇ와 섞이지 않는다)
            if st.circle: return [clip(minus(ell(0,y+H,128,H),ell(0,y+H,128-B*.9,H-B*.85)),rect(-200,y,200,y+H))]
            e=B*.74; return [clip(ln([(-132,y+H*1.4),(-98,y+e/2),(98,y+e/2),(132,y+H*1.4)] if tri else [(-118,y+H*1.4),(-118,y+H*.62),(-118+H*.62-e/2,y+e/2),(118-H*.62+e/2,y+e/2),(118,y+H*.62),(118,y+H*1.4)],e),rect(-200,y,200,y+H))]
        if c=='\u0307': e=min(H*.46,56,t*.7+16);return [poly([(-e*1.25,y+H/2-e),(e*1.25,y+H/2-e),(0,y+H/2+e)]) if tri else dot(0,y+H/2,e)]
        if c=='\u030b': e=B*.8;return [clip(ln([(x-60,y-H*.6),(x+60,y+H*1.6)],e),rect(-300,y,300,y+H)) for x in(-e*.5-34,e*.5+34)]
        if c=='̃': e=B*.75;return [line([(-140,y+e/2),(-70,y+H-e/2),(60,y+e/2),(140,y+H-e/2)],e,e,st)]
    di_={'i':([rect(0,0,min(t,W*.9/2.32),XH)],min(t,W*.9/2.32)),'j':([clip(union(G['j'][0]),rect(-99,-400,900,XH+12))],wd('j'))}
    for c,chs in ACC.items():
        for ch in chs:
            b=unicodedata.normalize('NFD',ch)[0]; ps,w=di_.get(b) or G[b]; big=b.isupper() or b in 'hl'; y=(C if big else XH)+42; x0,_,x1,_=union(ps).bounds
            cx=(x0+x1)/2; cx={'L':t/2+60,'l':t/2+10,'j':w-min(t,W*.9/2.32)/2}.get(b,cx); mk=mark(c,y,128 if big else 135); a=union(mk).bounds
            l=min(x0,cx+a[0],0);rr=max(w,cx+a[2]); 
            if b in 'iI': l=min(0,cx+a[0]);rr=max(w,cx+a[2])
            E[ch]=(mv(ps,-l)+mv(mk,cx-l),rr-l)
    for a,x,y in(('´','́',0),('¨','̈',0),('¯','̄',0),('ˆ','̂',0),('˚','̊',0),('ˇ','̌',0),('˜','\u0303',0),('˘','\u0306',0),('˙','\u0307',0),('˝','\u030b',0)): E[a]=(mv(mark(x,XH+42,135),150),300)
    cw=getattr(st,'cw',0); q_=min(64,t*.8)
    ced=lambda x:[ell(x,-74,64,64)] if st.circle else [poly([(x-78,-14),(x+78,-14),(x-30,-14-150)])] if tri else [poly([(x-q_*.5,-cw-14 if cw else 6),(x+q_*.7,-cw-14 if cw else 6),(x+q_*.7,-100),(x-q_*.1,-185),(x-q_*1.1,-185),(x-q_*.5,-105)])]
    for a,b in('ÇC','çc','ŞS','şs','ŢT','ţt'):
        ps,w=G[b]; E[a]=(ps+ced(w*(.5 if b in 'sSTt' else .714 if tri else .56)),w)
    E['¸']=(ced(90),180)
    for a,b in('ØO','øo'):
        ps,w=G[b];H_=C if b=='O' else XH;E[a]=(ps+[clip(ln([(-40,-110),(w+40,H_+110)],min(f,60)),rect(-60,-60,w+60,H_+60))],w)
    tl=min(t,W*.9/2.32)
    # 꼬리(˛): 세모꼴은 오른쪽으로 기운 세모, 굽은관체는 오른쪽이 열린 고리, 나머지는 꺾은 갈고리
    k=min(g,h,70)*.86; y=-cw-12 if cw else 8
    ogo=lambda x:[poly([(x-64,-14),(x+50,-14),(x+36,-164)])] if tri else [minus(minus(ell(x,-84,92,92),ell(x,-84,92-k*.9,92-k*.9)),poly([(x+6,-84),(x+200,40),(x+200,-110)]))] if st.circle else [clip(ln([(x+50,y+60),(x-26,-86),(x-26,-190+k/2),(x+74,-190+k/2)],k),rect(x-200,-190,x+74,y))]
    for a,b in('ĄA','ąa','ĘE','ęe','ĮI','įi','ŲU','ųu'):
        ps,w=G[b]; x=w-min(t,tl)*.5-24 if b in 'Aa' or b=='u' else w*.6 if b in 'EeU' else w/2; m=ogo(x); z=max(0,union(m).bounds[2]-w); l=max(0,-union(m).bounds[0]); E[a]=(mv(ps+m,l),w+l+min(z,40))
    E['˛']=(ogo(130),230)
    # 밑에 다는 쉼표와 옆에 붙는 작은 올림표
    q,_=G[',']; q=union(q); b_=q.bounds; z=min(.74,168/(b_[3]-b_[1])); low=lambda x:mv([q],x-(b_[0]+b_[2])/2*z,-36-b_[3]*z,z)
    for a,b in('ĢG','ĶK','ķk','ĻL','ļl','ŅN','ņn','ŖR','ŗr'): ps,w=G[b]; x={'l':t*.5+16,'r':t*.5}.get(b,w/2); E[a]=(ps+low(x),w)
    q2=union(G['’'][0]); c_=q2.bounds; z2=min(.8,190/(c_[3]-c_[1])); w2=(c_[2]-c_[0])*z2; s2=max(24,cw+6)
    hi=lambda x,top:mv([q2],x-c_[0]*z2,top-c_[3]*z2,z2)
    ps,w=G['g']; u2=union(G['‘'][0]); d_=u2.bounds; z=135/(d_[3]-d_[1]); E['ģ']=(ps+mv([u2],w/2-(d_[0]+d_[2])/2*z,XH+42-d_[1]*z,z),w)
    for a,b in('ďd','ľl','ĽL','ťt'): ps,w=G[b]; x=(max(w,w) if b=='d' else tl+30 if b=='l' else t+60 if b=='L' else union([clip(union(ps),rect(-9,C-190,w+9,C+9))]).bounds[2]+6)+s2; E[a]=(ps+hi(x,C),max(w,x+w2))
    ps,w=G['n']; E['ŉ']=(hi(0,C)+mv(ps,w2*.75+s2),w+w2*.75+s2)
    # 가로지르는 획
    e=min(h,92 if big else 70)*.82; 
    p,w=G['d']; y=(XH+C)/2; E['đ']=(p+[rect(w-tl-150,y-e/2,w+46,y+e/2)],w+46)
    p,w=G['h']; E['ħ']=(mv(p+[rect(-56,y-e/2,tl+120,y+e/2)],56),w+56)
    p,w=G['H']; y=C*.5+h/2+(C*.5-h/2)*.52; E['Ħ']=(mv(p+[rect(-52,y-e/2,w+52,y+e/2)],52),w+104)
    p,w=G['T']; E['Ŧ']=(p+[rect(w*.5-t/2-84,C*.36-e/2,w*.5+t/2+84,C*.36+e/2)],w)
    p,w=G['t']; x=(lambda b:(b[0]+b[2])/2)(union([clip(union(p),rect(-9,C-150,w+9,C-100))]).bounds); E['ŧ']=(p+[rect(x-tl/2-60,XH*.45-e/2,x+tl/2+76,XH*.45+e/2)],max(w,x+tl/2+76)); l=max(0,-(x-tl/2-60)); E['ŧ']=(mv(E['ŧ'][0],l),E['ŧ'][1]+l)
    for a,b,y in(('Ł','L',C*.5),('ł','l',C*.52)): p,w=G[b]; v=t if b=='L' else tl; E[a]=(mv(p+[clip(ln([(v/2-200,y-130),(v/2+200,y+130)],e),rect(-72,-9,v+72,C))],72),w+72)
    # 두 글자를 묶은 것과 나머지
    v=44; E['Ĳ']=(G['I'][0]+mv(G['J'][0],wd('I')+v),wd('I')+wd('J')+v); E['ĳ']=(G['i'][0]+mv(G['j'][0],wd('i')+v-(60 if not tri else 20)*(wd('j')>tl*1.6)),wd('i')+wd('j')+v-(60 if not tri else 20)*(wd('j')>tl*1.6))
    p=union(G['·'][0]); b=p.bounds; x=lambda v:mv([p],v+max(34,cw+14)-b[0],C*.5-(b[1]+b[3])/2)
    E['Ŀ']=(G['L'][0]+x(t),max(wd('L'),t+b[2]-b[0]+40)); E['ŀ']=(G['l'][0]+x(tl),tl+b[2]-b[0]+max(34,cw+14))
    p=union(G['K'][0]); E['ĸ']=([p.transform(.92,0,0,XH/C,0,0)],wd('K')*.92)
    y_=union([clip(union(G['y'][0]),rect(wd('y')*.3,-400,wd('y')+9,-1)),rect(wd('y')-tl,-4,wd('y'),1)]); E['ŋ']=([union(G['n'][0]+mv([y_],wd('n')-wd('y')))],wd('n')); E['Ŋ']=([union(G['N'][0]+mv([y_],wd('N')-wd('y')))],wd('N'))
    E['ſ']=([orient(union(G['l'][0]).transform(1,0,0,-1,0,C))],wd('l'))
    for a,x,y,tt in(('Æ','A','E',t),('æ','a','e',tl),('Œ','O','E',t),('œ','o','e',tl)):
        ov=tt if not tri else tt*.6
        if tri and a in'Ææ': ov=tt*.2
        E[a]=(G[x][0]+mv(G[y][0],wd(x)-ov),wd(x)+wd(y)-ov)
    w=max(W*.95,t*2.3);E['ß']=(strokes([[(0,0),(0,1,'r'),(.85,1,'r'),(.85,.55),(.42,.55)],[(.42,.55),(1,.55,'r'),(1,0,'r'),(.42,0)]],(0,0,w,C),min(tl,w/3.1),min(h,C/4),st),w)
    # ── 아이슬란드 글자, 점 없는 i, 통화 기호
    E['ı']=di_['i']; e=min(h,100)
    p,w=G['D']; d=min(86,t*.4)+34; E['Đ']=E['Ð']=([union(mv(p,d)+[rect(0,C/2-e/2,d+t+w*.16,C/2+e/2)])],w+d)
    p,w=G['P']; E['Þ']=([union([clip(union(mv(p,0,-C*.17)),rect(-9,0,w+99,C)),rect(0,0,t,C)])],w)
    E['þ']=([union(G['b'][0]+G['p'][0])],wd('b'))
    # ð: o의 오른쪽 옆을 왼쪽 위로 끌어 올리고 짧은 가로획으로 가른다
    p,w=G['o']; s=min(t,118 if big else 74); a=Path(); P=a.getPen(); z=C+60
    if tri: k=XH/w; P.moveTo((w-t*.75,XH/2)); P.lineTo((w/2-(z-XH)/k,z+0)); a.stroke(s,LineCap.BUTT_CAP,LineJoin.MITER_JOIN,8); a=a.transform(1,0,0,1,0,-s*.5*math.hypot(1,k)*.96)
    elif st.circle: x=w-s/2; P.moveTo((x,XH/2)); P.curveTo((x,XH/2+(C-XH/2)*.5),(w*.62,C-70),(w*.2,z)); a.stroke(s,LineCap.BUTT_CAP,LineJoin.MITER_JOIN,8)
    else: x=w-s/2; y=XH*.7; P.moveTo((x,XH*.4)); P.lineTo((x,y)); P.lineTo((x-(z-y)*.9,z)); a.stroke(s,LineCap.BUTT_CAP,LineJoin.MITER_JOIN,8)
    cw=getattr(st,'cw',0); a=clip(orient(a),rect(-200,XH+cw if cw else 0,w+60,C)); y=(XH+C)/2+(18 if big else 6); q=min(60 if big else 52,e*.8); f_=[flatten(c) for c in clip(a,rect(-200,y-4,w+60,y+4)).contours]; m=sum(x for c in f_ for x,_ in c)/sum(map(len,f_)); E['ð']=([union(p+[a,rect(m-w*.36,y-q/2,m+w*.36,y+q/2)])],w)
    r=205; s=min(t,92 if big else 78); cx,cy=265,hy+40; q=r*(.8 if tri else 1)*.7071; ring_=minus(ell(cx,cy,r,r),ell(cx,cy,r-s,r-s)) if st.circle else minus(gem(cx,cy,r*1.22),gem(cx,cy,r*1.22-s*1.42)) if tri else minus(octa(cx,cy,r),octa(cx,cy,r-s))
    E['¤']=([union([ring_]+[ln([(cx+i*(q-s*.2),cy+j*(q-s*.2)),(cx+i*(q+92),cy+j*(q+92))],s) for i in(1,-1) for j in(1,-1)])],530)
    return E
