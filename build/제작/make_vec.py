import sys,os
from latin import *
from base import *
from fontTools.pens.t2CharStringPen import T2CharStringPen
from PIL import Image,ImageDraw,ImageFont
import math,copy,unicodedata,statistics
from signs import poly
from bands import striped,race as lined
import bold,roman
from tone import tuned,mean,dc,middle,lift,SAMPLE
STY={ # 이름: 영문, 한글, 굵기이름, 무게, 양식(로마자의 굵기), 로마자(폭, x높이), 사이, 효과
'tube':('Gubeungwan','굽은관체','Regular',400,S(82,68,'round',125,circle=True,dot='circle'),(400,540),30,None),
'cut':('Mokkakgi','모깎기체','Light',300,S(62,55,'cut',46,flat=.4,air=.2,neat=True,vh=1.6),(440,520),42,None),
'cutb':('Mokkakgi','모깎기체','Bold',700,S(143,112,'cut',84,flat=.4,air=.2,neat=True,vh=1.6),(470,530),34,None),
'cuts':('Mokkakgi','모깎기체','Stripe',700,S(133,99,'cut',84,flat=.4,air=.2,neat=True,vh=1.6),(470,533),34,'stripe'),
'race':('Jilju','질주체','Regular',800,S(170,130,'cut',46,arch=False,flat=.4,air=.2,neat=True,vh=1.6),(500,540),26,'shear'),
'races':('Jilju','질주체','Stripe',800,S(170,130,'cut',46,arch=False,flat=.4,air=.2,neat=True,vh=1.6),(500,540),26,'race'),
'tri':('Semokkol','세모꼴','Light',300,S(38,36,'sharp',0,kind='tri',dot='circle',arch=False,miter=3.2),(450,500),56,None),
'trib':('Semokkol','세모꼴','Bold',700,S(103,91,'sharp',0,kind='tri',dot='circle',arch=False,miter=3.2,air=.2,vh=1.6),(490,520),44,None)}
for k,c in(('cut',24),('cutb',26),('cuts',26)): STY[k][4].cw=c      # 모깎기체의 틈
for k in('cuts','races'): STY[k][4].stripe=1
HANS={'tube':bold.Orb,'cut':bold.MiterLight,'cutb':bold.Miter,'cuts':bold.Miter,'race':bold.Blade,'races':bold.Blade,'tri':bold.DeltaLight,'trib':bold.Delta}
def letters(key,st,W,XH):
    """한글의 규칙을 건 로마자. latin.py의 뼈대 위에 roman.py로 새로 그린 글자를 덮는다"""
    LT=latin(st,W,XH)
    if st.corner=='cut': LT['R']=roman.kick(st,W); LT=roman.apart(LT,st,W)
    if st.circle: LT.update(roman.circle(st.tv,st.th,X=XH))
    elif st.kind=='tri': LT.update(roman.delta(HANS[key](),st.tv,st.th,X=XH))
    elif getattr(st,'cw',0): LT=roman.knock(LT,st.tv,st.th,st.cw)
    return roman.dress(LT,st,XH,HANS[key]() if st.kind=='tri' else None)
COMP=[chr(c) for c in range(0x3131,0x3164)]
VER='0.600'
ONLY=[ord(c)-0xAC00 for c in os.environ['ONLY'] if '가'<=c<='힣'] if 'ONLY' in os.environ else range(11172)      # 시험 굽기: ONLY='고칠 글자들'
DROP=[]
def slice_(p,cut,m):
    '''흰 줄을 긋고, 가로획 끝이 줄을 m보다 적게 넘어 실처럼 남는 조각을 걷어 낸다.
    그러다 획 하나가 통째로 없어지면 그 글자에서는 해당 줄을 긋지 않는다'''
    src=p=union([p]); top=[]; bot=[]
    for c in p.contours:          # orient()를 거쳐 잉크는 늘 진행 방향의 왼쪽
        f=flatten(c)
        for (x0,y0),(x1,y1) in zip(f,f[1:]+f[:1]):
            if abs(y0-y1)<=1 and abs(x0-x1)>=8: (top if x1<x0 else bot).append((min(x0,x1),max(x0,x1),y0))
    bars=[]
    for x0,x1,y in top:
        for u0,u1,v in bot:
            l,r=max(x0,u0),min(x1,u1)
            if r-l<=8 or v>=y: continue
            x=(l+r)/2
            if not any(v<q<y and a<=x<=b for a,b,q in top+bot): bars.append((x,v,y))
    def ink(fl,x,y):
        k=False
        for f in fl:
            for (a,b),(c,d) in zip(f,f[1:]+f[:1]):
                if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: k=not k
        return k
    cut=list(cut)
    while True:
        p=src; rs=[]
        for a,b in cut:
            rs+=[rect(x0-1,b-1,x1+1,y+2) for x0,x1,y in top if 0<y-b<m]+[rect(x0-1,y-2,x1+1,a+1) for x0,x1,y in bot if 0<a-y<m]
        for r in rs+[rect(-2000,a,4000,b) for a,b in cut]: p=minus(p,r)
        o=Path(); fl=[]
        for c in p.contours:
            f=flatten(c); ys=[q[1] for q in f]
            if max(ys)-min(ys)>=m+1: c.draw(o.getPen()); fl.append(f)
        bad=None
        for x,v,y in bars:
            hit=[c for c in cut if c[0]-m<y and c[1]+m>v]
            if hit and not any(ink(fl,x+.3,v+.5+(y-v-1)*k/12) for k in range(13)):
                bad=min(hit,key=lambda c:abs((c[0]+c[1]-v-y)/2)); break
        if bad is None: return o
        cut.remove(bad); DROP.append(bad)
def tidy(p,a):
    o=Path(); P=o.getPen(); [c.draw(P) for c in p.contours if abs(c.area)>=a]; return o
def effect(p,e,c=0):
    """줄무늬와 기울기. c는 코드"""
    if e is None or 0x2500<=c<=0x259F: return p      # 이어 쓰는 선그림은 건드리지 않는다
    if e in('shear','race'):
        if e=='race': p=tidy(lined(p,chr(c),slice_),700)      # 윗부분을 가르는 속도선(bands.py)
        if e=='race' and c in(0x30,0xFF10): p=minus(p,rect(-99,410,2000,468))      # 0은 허리에서 줄 하나를 비운다
        return p.transform(1,0,.2126,1,-74,0)
    p=striped(p,chr(c))
    return minus(p,rect(-99,338,2000,396)) if c in(0x30,0xFF10) else p      # 줄무늬 벌의 0은 허리에서 줄 하나를 비운다
SMALL={'tube':(116,96,0),'cut':(104,92,38),'cutb':(150,116,44),'cuts':(150,116,44),'tri':(66,62,0)}      # 줄여 쓰는 글자의 굵기와 틈
MATH=set('+=×÷±~∼～〜<>≠≤≥∞√¬-–−≈∽≡≒≪≫∝∈∋⊂⊃⊆⊇∪∩∧∨∥∠⊥⌒∴∵')      # 셈 부호: 양옆을 조금 더 띄운다
AIR={'tube':22,'cut':17,'cutb':17,'cuts':17}      # 로마자의 양옆을 더 띄운다. 한글의 기둥 사이에 견주어 막대처럼 뭉치지 않게
ROMAN=lambda c:(c<127 and chr(c).isalpha()) or (0xC0<=c<0x180 and c not in(0xD7,0xF7))
LEFT=set(')]},.;:!?’”»›…‥›〉》」』】〕'); RIGHT=set('([{‘“«‹〈《「『【〔')      # 한글 곁에서 한 칸 더 띄는 문장부호
def glyphs(key,hangul=True):
    from signs import signs
    from more import more,WIDE
    from extra import extra
    en,ko,sn,wt,st,(W,XH),sb,e=STY[key]; H=HANS[key](); A=H.ADV; race=key[:4]=='race'; T=mean(H)
    def cut(ch,p):      # 질주체는 왼쪽 끝을 모두 칼날로
        if not race or not(ch.isalnum() or ch in LT or ch in '¡¿£¥¢§¶†‡•±÷≠'): return p
        return roman.blades(p,st.tv,st.th,.62) if ch in '-‐–—―=+±÷≠_~' else roman.blades(p,st.tv,st.th)
    LT=letters(key,st,W,XH); E=signs(st,LT,W,XH); s2=copy.copy(st)
    if key in SMALL: s2.tv,s2.th,s2.cw=SMALL[key]
    sm=letters(key,s2,W,XH) if key in SMALL else LT
    # 앞선 부호들
    cp=700; t=st.tv; h=min(88,t,st.th); C_=LT['C']; E['€']=([p.transform(1,0,0,1,70,0) for p in C_[0]]+[rect(0,cp*.58-h*.4,370,cp*.58+h*.4),rect(0,cp*.42-h*.4,370,cp*.42+h*.4)],C_[1]+70)
    pts=[(400+(390 if i%2==0 else 165)*math.sin(i*math.pi/5),330+(390 if i%2==0 else 165)*math.cos(i*math.pi/5)) for i in range(10)]; E['★']=([poly(pts)],800)
    k=max(40,min(84 if t>100 else 70,t)); E['※']=([line(q,k,k,st) for q in([(60,20),(740,700)],[(60,700),(740,20)])]+[ell(x,y,k*.8,k*.8) if st.circle else poly([(x,y+k*1.1),(x+k*1.1,y),(x,y-k*1.1),(x-k*1.1,y)]) if st.kind=='tri' else rect(x-k*.72,y-k*.72,x+k*.72,y+k*.72) for x,y in((400,640),(400,80),(120,360),(680,360))],800)
    R=385; k=t*.8 if t<100 else 108; E['●']=([ell(R,350,R,R)],2*R); E['○']=([minus(ell(R,350,R,R),ell(R,350,R-k,R-k))],2*R); E['■']=([rect(0,-30,760,730)],760); E['□']=([minus(rect(0,-30,760,730),rect(k,-30+k,760-k,730-k))],760)
    ar=union(LT['→'][0]); b=ar.bounds; m=((b[0]+b[2])/2,(b[1]+b[3])/2); hw=b[3]-b[1]; E['↑']=([ar.transform(0,1,-1,0,hw/2+m[1],350-m[0])],hw); E['↓']=([ar.transform(0,-1,1,0,hw/2-m[1],350+m[0])],hw)
    q=max(36,min(t,130)*.65); i=2*q+max(44,q*.8); X=i+160; o=minus(rect(0,150,X,790),rect(i,0,X+99,790-i)); k=minus(o,minus(rect(q,150+q,X+99,790-q),rect(i-q,0,X+99,790-i+q))); k=minus(k,rect(X-30,0,X+99,900))      # 속이 빈 겹낫표
    if getattr(st,'cw',0): from signs import gash; k=gash(k,0,790,st.cw*.8,-1,1,i*3)
    E['『']=([k],X-30); E['』']=([k.transform(-1,0,0,-1,X-30,670)],X-30)
    on=lambda G:{ch:([cut(ch,union(q))],w) for ch,(q,w) in G.items()}
    LT=on(LT); E={ch:g for ch,g in on(E).items() if ch not in LT}; sm=on(sm) if key in SMALL else LT
    syl=lambda c:tuned(H,ord(c)-0xAC00,T,*H.tone)[0]; M=more(st,LT,E,sm,H,A,syl('주'),H.alone); G={}
    X={} if 'PLAIN' in os.environ else extra(st,LT,E,sm,M,H,A,XH,syl,H.alone,(lambda p:roman.blades(p,st.tv,st.th,.62)) if race else (lambda p:p),s2 if key in SMALL else st,.2126 if race else 0)
    for ch,(q,w) in {**LT,**E,**M,**X}.items():
        p=q[0] if len(q)==1 and BOXES(ch) else union(q)
        if w is None: G[ord(ch)]=(p,A); continue
        z=26*(ch in MATH)+38*(ch=='₩')+AIR.get(key,0)*ROMAN(ord(ch)); l=sb+26*(ch in LEFT)+z; r=sb+26*(ch in RIGHT)+z; G[ord(ch)]=(p.transform(1,0,0,1,l,0),w+l+r)
    if st.kind=='tri':   # 곧은 줄기 쪽은 넓게, 빗금과 꼭짓점 쪽은 좁게
        for c in [c for c in G if c<128 and chr(c).isalnum()]:
            p,w=G[c]; p=p.transform(1,0,0,1,-sb,0); rs=[]
            f=[flatten(k) for k in p.contours]; b=p.bounds
            for i in range(1,24):
                y=b[1]+(b[3]-b[1])*i/24; xs=[a[0]+(d[0]-a[0])*(y-a[1])/(d[1]-a[1]) for k in f for a,d in zip(k,k[1:]+k[:1]) if (a[1]>y)!=(d[1]>y)]
                if xs: rs.append((min(xs),max(xs)))
            lo,hi=b[0],b[2]; l=sum(a-lo<6 for a,_ in rs)/len(rs); r=sum(hi-a<6 for _,a in rs)/len(rs)
            q=lambda z:sb*(.36+.64*min(1,z/.55)); G[c]=(p.transform(1,0,0,1,q(l)-lo,0),hi-lo+q(l)+q(r))
    G[0xAD]=G[45]; sp=250 if sb<40 else 260
    for c,w in(32,sp),(0xA0,sp),(0x2002,A/2),(0x2003,A),(0x2009,130),(0x200B,0),(0x200C,0),(0x200D,0),(0x3000,A): G[c]=(None,w)
    for j in COMP: G[ord(j)]=(H.alone(j),A)
    if hangul:      # 회색조: 표본의 평균 농도를 목표로 글자마다 굵기를 조금씩 옮긴다
        M=statistics.mean(middle(tuned(H,ord(c)-0xAC00,T,*H.tone)[0]) for c in SAMPLE)
        for i in ONLY: p=tuned(H,i,T,*H.tone)[0]; G[0xAC00+i]=(p if e=='stripe' else p.transform(1,0,0,1,0,lift(middle(p),M)),A)
    return en,ko,sn,wt,st,sb,e,G
BOXES=lambda ch:0x2580<=ord(ch)<=0x259F      # 채움 무늬는 조각이 많아 합치지 않는다
def cs(p,w):
    t=T2CharStringPen(round(w),None)
    if p is not None: p.draw(t)
    return t.getCharString()
def kern(G,sb,flat,air=0):
    """10단위 높이마다 옆선을 재서 벌어진 로마자 쌍만 좁힌다"""
    cs_=[c for c in G if G[c][0] is not None and (c<127 or 0xC0<=c<0x180 or c in map(ord,'‘’“”„‚–«»€'))]; P={}
    for c in cs_:
        p,w=G[c]; im=Image.new('1',(int(w+200)//5,220),0)
        for k in flat(p):
            m=Image.new('1',im.size,0);ImageDraw.Draw(m).polygon([((x+100)/5,(y+250)/5) for x,y in k],fill=1)
            from PIL import ImageChops; im=ImageChops.logical_xor(im,m)
        L,R={},{}
        for y in range(0,220,3):
            b=im.crop((0,y,im.width,y+1)).getbbox()
            if b:L[y]=b[0]*5-100;R[y]=w-(b[2]*5-100)
        P[c]=(L,R)
    K={}
    for a in cs_:
        R=P[a][1]
        for b in cs_:
            L=P[b][0]
            d=min([R[y]+L[z]+abs(y-z)*2 for y in R for z in range(y-24,y+25,3) if z in L] or [0])
            v=2*sb+air*(ROMAN(a)+ROMAN(b))-d
            if v<-12: K[a,b]=-round(min(-v*.85,130))
    return K
if __name__=='__main__':
    from vtest import draw
    flat=lambda p:draw(None,p,0,0,-1) and [[(x,y) for x,y in c] for c in [[(a,b) for a,b in k] for k in draw(None,p,0,0,1)]]
    flat2=lambda p:[[(x,-y) for x,y in c] for c in draw(None,p,0,0,1)]
    for key in sys.argv[1:] or STY:
        en,ko,sn,wt,st,sb,e,G=glyphs(key)
        K=kern(G,sb,flat2,AIR.get(key,0))
        g={};a={}
        for c,(p,w) in G.items():
            if p is not None: p=effect(p,e,c)
            g[c]=cs(p,w);a[c]=round(w)
        if DROP: print('줄을 뺀 곳',len(DROP)); DROP.clear()
        build(en,ko,sn,1000,880,240,g,a,K,ver=VER,weight=wt,cap=700,xh=STY[key][5][1],italic=12 if e in('race','shear') else 0)
