"""벡터 벌의 나머지 부호: 온각 기호, 원 숫자, 괄호 숫자, 첨자, 분수, 온각 로마자, 선그림.
글자에서 줄여 쓰는 것은 굵은 작은 판(SM)에서 뽑아, 줄인 뒤에도 본문 글자와 농도가 어긋나지 않게 한다"""
from vec import *
from signs import mv,poly,gash,ring8
def shift(p,x,y=0): return p.transform(1,0,0,1,x,y)
WIDE=set('←↑→↓↔⇒■□▲△▶▷▼▽◀◁◆◇○◎●★☆♥♡♪♬✓※、。，．：；？！（）［］｛｝％＋－＝＆＃＠／＜＞＊㈜©®')      # 한글과 같은 너비에 앉히는 기호
def more(st,LT,E,SM,H,A,ju,alone):
    """LT: 로마자, E: signs(), SM: 작은 판, H: 한글 틀, A: 한글 너비, ju: '주' 윤곽, alone: 낱자 -> 윤곽. 반환: 글자 -> (획들, 폭). 폭이 None이면 한글 너비에 제자리로"""
    t,h=st.tv,st.th; tri=st.kind=='tri'; C=700; cx,cy=A/2,350; G={}; big=t>100
    g=min(t,108 if big else 92); lt=max(34,min(t*.7,64)); cut=st.corner=='cut'
    bd=lambda ps:union(ps).bounds
    def cen(ps,x=cx,y=None):
        b=bd(ps); return mv(ps,x-(b[0]+b[2])/2,0 if y is None else y-(b[1]+b[3])/2)
    # ── 묶음표: 한글 높이에 맞춘 큰 것, 로마자에 맞춘 작은 것
    ang=lambda x,y0,y1,w,q:line([(x+w*1.5,y1+(y1-y0)*.25),(x+q*.55,(y0+y1)/2),(x+w*1.5,y0-(y1-y0)*.25)],q,q,st,(y0,y1))
    flip=lambda ps,w:[p.transform(-1,0,0,1,w,0) for p in ps]
    def pair(a,b,ps): x0,_,x1,_=bd(ps); ps=mv(ps,-x0); w=x1-x0; G[a]=(ps,w); G[b]=(flip(ps,w),w)
    q=min(g,96); hl=clip(ang(0,-60,760,190,q),rect(-99,-60,190+q,760)); pair('〈','〉',[hl]); pair('《','》',[hl,shift(hl,q*1.1+52)])
    q=min(g*.84,88); sl=clip(ang(0,90,460 if not tri else 440,130,q),rect(-99,0,150+q,700)); pair('‹','›',[sl]); pair('«','»',[sl,shift(sl,q*1.16+56)])
    if tri: pv=min(t,120); G['(']=([line([(330,C+190),(pv*.5,C-190),(pv*.5,-10+180),(330,-210)],pv,pv,st,(-110,C+90))],0); ps=[clip(G['('][0][0],rect(-50,-110,215+pv*.35,C+90))]; pair('(',')',ps); pair('（','）',ps)
    # ── 원, 괄호 속 글자
    R=425; rw=82 if big else 64 if t>70 else lt*.92      # 테는 안의 글자보다 가늘되, 한글 획의 삼분의 이는 되게
    gm=lambda r:poly([(cx,cy+r),(cx+r,cy),(cx,cy-r),(cx-r,cy)]); rim=lambda w:ring8(cx,cy,R,w,getattr(st,'cw',0)) if cut else minus(gm(466),gm(466-w*1.414)) if tri else minus(ell(cx,cy,R,R),ell(cx,cy,R-w,R-w)); ring=rim(rw)      # 세모꼴은 마름모, 모깎기체와 질주체는 여덟모
    disc=union([ring8(cx,cy,R,R-2),ell(cx,cy,90,90)]) if cut else gm(466) if tri else ell(cx,cy,R,R); kr=.8 if tri else .9
    def num(s,k,gap=34):
        ps=[]; x=0
        for c in s: p,w=SM[c]; b=bd(p); ps+=mv(p,x-b[0]*k,0,k); x+=(b[2]-b[0])*k+gap
        return ps,x-gap
    def small(s,wide,k):      # 폭 wide 안에 드는 크기로
        ps,w=num(s,k)
        if w>wide: k*=wide/w; ps,w=num(s,k,34*wide/w)
        return cen(ps,cx,cy)
    pl=LT['('] if not tri else G['(']; b=bd(pl[0]); sc=min(1,190/(b[2]-b[0])); par=[p.transform(sc,0,0,.96,26-b[0]*sc,14) for p in pl[0]]; par=par+flip(par,A); room=A-2*(26+(b[2]-b[0])*sc)-12
    for i in range(1,21):
        s=str(i); two=i>9; G[chr(0x245F+i)]=([ring]+small(s,330 if tri else 470,(.58 if tri else .62) if not two else .5 if tri else .54),None); G[chr(0x2473+i)]=(par+small(s,room,.66 if not two else .56),None)
        if i<11: G[chr(0x2775+i)]=([minus(disc,union(small(s,360 if tri else 500,(.6 if tri else .62) if not two else .54)))],None)
    for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'): k=.5*kr/.9; p=alone(j,1 if big else 1.55); b=p.bounds; G[chr(0x3260+i)]=([ring,p.transform(k,0,0,k,cx-(b[0]+b[2])/2*k,cy-(b[1]+b[3])/2*k)],None)
    b=ju.bounds; k=min(.6,room/(b[2]-b[0])); G['㈜']=(par+[ju.transform(k,0,0,k,cx-(b[0]+b[2])/2*k,cy-(b[1]+b[3])/2*k)],None)
    for a,c in('©','C'),('®','R'): b=bd(SM[c][0]); k=(320 if tri else 360)/(b[3]-b[1]); G[a]=([ring]+cen(mv(SM[c][0],0,0,k),cx,cy),None)
    # ── 첨자와 분수
    k=.54
    for i,a in enumerate('⁰¹²³⁴⁵⁶⁷⁸⁹'): G[a]=(mv(SM[str(i)][0],0,C*(1-k),k),SM[str(i)][1]*k)
    for i in range(10): G[chr(0x2080+i)]=(mv(SM[str(i)][0],0,-120,k),SM[str(i)][1]*k)
    k=.5; f=max(34,min(t*.62,60))
    for a,x,y in('½','1','2'),('¼','1','4'),('¾','3','4'),('⅓','1','3'),('⅔','2','3'):
        x1=SM[x][1]*k; sl=clip(line([(x1-75,-200),(x1+245,C+200)],f,f,st),rect(-300,0,2000,C)); G[a]=(mv(SM[x][0],0,C*(1-k),k)+[sl]+mv(SM[y][0],x1+170,0,k),x1+170+SM[y][1]*k)
    k=.52; yo=C-540*k; u=max(34,min(h*.6,52))
    for a,c in('ª','a'),('º','o'): w=SM[c][1]*k; G[a]=(mv(SM[c][0],0,yo,k)+[rect(0,yo-60-u,w,yo-60)],w)
    w=SM['o'][1]*.6; x=LT['N'][1]+64; G['№']=(LT['N'][0]+mv(SM['o'][0],x,C-540*.6,.6)+[rect(x,C-540*.6-70-u*1.15,x+w,C-540*.6-70)],x+w)
    k=.47; w=SM['T'][1]*k; G['™']=(mv(SM['T'][0],0,C*(1-k),k)+mv(SM['M'][0],w+44,C*(1-k),k),w+44+SM['M'][1]*k)
    d=LT['.']; w=d[1]; e=w*.62+14; G['‥']=(d[0]+mv(d[0],w+e),2*w+e); G['‧']=LT['·']
    # ── 온각 로마자와 부호
    for c in range(33,127):
        a=chr(0xFEE0+c); ps,w=G.get(chr(c)) or LT[chr(c)]; G[a]=(cen(ps),None)
    for a,b_ in zip('￠￡￥￦','¢£¥₩'): G[a]=(cen((LT.get(b_) or E[b_])[0]),None)
    for a,b_ in('，',','),('．','.'): G[a]=(mv(LT[b_][0],70),None)
    for a in '、。': G[a]=(mv(E[a][0],30),None)
    G['〜']=G['～']=LT['~']; G['｢']=LT['「']; G['｣']=LT['」']
    # ── 선그림: 글자와 글자, 줄과 줄이 틈 없이 이어진다
    X0,X1,Y0,Y1=0,A,-240,880; my=(Y0+Y1)/2; t1=max(34,min(t*.6,62)); W_={1:t1,2:t1*2.1}; dd=t1*1.35; th=t1*.72
    def seg(u,d,l,r):
        ps=[]; m=max(u,d); n=max(l,r); hv=W_.get(m,0)/2 if m<3 else dd/2+th; hh=W_.get(n,0)/2 if n<3 else dd/2+th
        if m==3 or n==3:
            o=union(([rect(X0,my-hh,cx+hv,my+hh)] if l else [])+([rect(cx-hv,my-hh,X1,my+hh)] if r else [])+([rect(cx-hv,my-hh,cx+hv,Y1)] if u else [])+([rect(cx-hv,Y0,cx+hv,my+hh)] if d else []))
            i=dd/2; return [minus(o,union(([rect(X0-9,my-i,cx+i,my+i)] if l else [])+([rect(cx-i,my-i,X1+9,my+i)] if r else [])+([rect(cx-i,my-i,cx+i,Y1+9)] if u else [])+([rect(cx-i,Y0-9,cx+i,my+i)] if d else [])))]
        return ([rect(X0,my-hh,cx+hv,my+hh)] if l else [])+([rect(cx-hv,my-hh,X1,my+hh)] if r else [])+([rect(cx-hv,my-hh,cx+hv,Y1)] if u else [])+([rect(cx-hv,Y0,cx+hv,my+hh)] if d else [])
    for k,s in(1,'─│┌┐└┘├┤┬┴┼'),(2,'━┃┏┓┗┛┣┫┳┻╋'),(3,'═║╔╗╚╝╠╣╦╩╬'):
        for ch,(u,d,l,r) in zip(s,((0,0,1,1),(1,1,0,0),(0,1,0,1),(0,1,1,0),(1,0,0,1),(1,0,1,0),(1,1,0,1),(1,1,1,0),(0,1,1,1),(1,0,1,1),(1,1,1,1))): G[ch]=(seg(u*k,d*k,l*k,r*k),None)
    z=t1/2; r=190
    def arc(sx,sy):      # 모서리는 그 벌의 모서리로: 둥근 벌은 둥글게, 나머지는 45도로 깎는다
        if st.circle: a=rect(cx-z,Y0-400,X1+400,my+z,(r,0,0,0)); b=rect(cx+z,Y0-400,X1+400,my-z,(r-2*z,0,0,0)); p=minus(a,b)
        else: p=line([(cx,Y0-99),(cx,my-r),(cx+r,my),(X1+99,my)],t1,t1,S(t1,t1,'sharp',0))
        p=p.transform(sx,0,0,sy,cx*(1-sx),my*(1-sy)); return clip(p,rect(X0,Y0,X1,Y1))
    for ch,(sx,sy) in zip('╭╮╯╰',((1,1),(-1,1),(-1,-1),(1,-1))): G[ch]=([arc(sx,sy)],None)
    V=Y1-Y0
    for i in range(1,9): G[chr(0x2580+i)]=([rect(X0,Y0,X1,Y0+V*i/8)],None)
    for i in range(1,8): G[chr(0x2590-i)]=([rect(X0,Y0,A*i/8,Y1)],None)
    G['▀']=([rect(X0,my,X1,Y1)],None); G['▐']=([rect(cx,Y0,X1,Y1)],None); n=10; a,b=A/n,V/12
    sq=lambda f:[rect(i*a,Y0+j*b,(i+1)*a,Y0+(j+1)*b) for i in range(n) for j in range(12) if f(i,j)]
    def tiles(f):      # 모서리만 닿는 네모들이라 합치지 않고 그대로 쌓는다
        p=Path(); [q.draw(p.getPen()) for q in sq(f)]; return [p]
    G['░']=(tiles(lambda i,j:(i+2*(j%2))%4==0 if n%4==0 else (i%2==0 and j%2==0)),None); G['▒']=(tiles(lambda i,j:(i+j)%2==0),None); full=rect(X0,Y0,X1,Y1); p=Path(); full.draw(p.getPen())
    for q in sq(lambda i,j:i%2==1 and j%2==1): q=Path(q); q.reverse(); b_=q.bounds; e=0; q.draw(p.getPen())
    G['▓']=([p],None)
    # ── signs()의 온각 기호도 가운데에 앉힌다
    for a in WIDE:
        if a in G: continue
        src=E.get(a) or LT.get(a)
        if src: b=bd(src[0]); k=min(1,(A-50)/(b[2]-b[0])); G[a]=(cen(mv(src[0],0,0,k)),None)
    return G
