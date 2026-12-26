"""세로쓰기 부호를 소스에서 다시 그린다. 세로.py가 부른다
줄무늬, 속도선, 주사선, 점, 칸으로 된 벌은 다 구운 부호를 돌리면 결까지 함께 돌아간다. 그래서 결을 입히기 전의 모양을 돌리고 결은 그다음에 입힌다
칸으로 짠 세 벌(기운모꼴, 주사선체, 오락실체)은 세로획이 가로획보다 굵으므로 괄호를 돌리지 않고 세로쓰기에 맞게 새로 짠다
기운 벌도 줄표, 물결표, 말줄임표는 글줄을 따라 똑바로 세운다
  draw(글꼴 이름, 글꼴, 전각 상자의 가운데 높이) -> {부호: (펜에 그리는 함수, 폭, 세로 너비)}"""
import os,sys
def source(n):
    """make_vec, make_pixel을 한글을 뺀 채로 불러온다. 굽는 중에 불려도 ONLY를 바꾸어 놓지 않는다"""
    import importlib
    if n in sys.modules: return sys.modules[n]
    a=os.environ.get('ONLY'); os.environ['ONLY']=''
    try: return importlib.import_module(n)
    finally:
        if a is None: del os.environ['ONLY']
        else: os.environ['ONLY']=a
OPEN='「『〈《【〔([{（［｛｢'; SHUT='」』〉》】〕)]}）］｝｣'; BAR='—–―－'; WAVE='～〜'; LOW='＿'; ELL='…‥'; DOTS='、。，．'; QUO='“”‘’'
HALF=dict(zip('（［｛｢','([{「'))
VEC={'Jilju-Regular':'race','Jilju-Stripe':'races','Mokkakgi-Stripe':'cuts'}; CELL={'Kiunmo-Italic':64,'Jusaseon-Regular':36,'Oraksil-Regular':42}
# ── 윤곽으로 그린 벌
def clusters(p):
    """가로로 떨어진 덩이들. 줄무늬가 든 점도 한 덩이로 묶인다"""
    from pathops import Path
    K=[]
    for c in sorted(p.contours,key=lambda c:c.bounds[0]):
        b=c.bounds
        if K and b[0]<K[-1][1]+2: K[-1][0].append(c); K[-1][1]=max(K[-1][1],b[2])
        else: K.append([[c],b[2]])
    o=[]
    for cs,_ in K:
        q=Path(); [c.draw(q.getPen()) for c in cs]; o.append(q)
    return o
def vector(ps,f,VC):
    V=source('make_vec'); from bands import PER; from vec import union
    key=VEC[ps]; *_,e,G=V.glyphs(key,hangul=False); cm=f.getBestCmap(); hm=f['hmtx']; A=hm[cm[0x3000]][0]; VO=VC+500; O={}; lean=.2126 if key!='cuts' else 0
    adv=lambda c:hm[cm[ord(c)]][0]; turn=lambda p,dx=None:p.transform(0,-1,1,0,A/2-VC if dx is None else dx,VO); put=lambda c,p,v:O.__setitem__(c,(p.draw,A,v)); has=lambda c:ord(c) in cm and ord(c) in G
    def fin(p,v,like,up=False):
        """결을 입힌다. 기운 벌은 부호의 한가운데를 축으로 기울인다. up이면 기울이지 않는다"""
        q=V.effect(p,'shear' if e=='race' and like!='|' else e,ord(like))      # 속도선은 줄표에만. 괄호와 따옴표는 가로쓰기의 낫표처럼 통으로
        if not lean: return q
        return q.transform(1,0,-lean,1,74,0) if up else q.transform(1,0,0,1,74-lean*(p.bounds[1]+p.bounds[3])/2,0)
    mid=lambda p:(p.bounds[1]+p.bounds[3])/2
    for a,b in zip(OPEN,SHUT):
        if not has(a): continue
        v=adv(a); p=G[ord(a)][0]; q=turn(p,None if a in '「『｢' else A/2-mid(p)); like='『' if a=='『' else '['
        put(a,fin(q,v,like if key=='cuts' else '-'),v); w=adv(b); r=q.transform(-1,0,0,-1,A,2*VO-w); put(b,fin(r,w,like if key=='cuts' else '-'),w)      # 닫는 쪽은 여는 쪽을 반 바퀴 돌린다. 저마다 돌리면 칼날이 화살촉처럼 선다
    for c in BAR+WAVE:
        if has(c): p=G[ord(c)][0]; v=adv(c); q=turn(p,A/2-mid(p)).transform(-1,0,0,-1,A,2*VO-v); put(c,fin(q,v,'|' if c in BAR else '-',True),v)      # 반 바퀴 더 돌려 칼날이 기둥처럼 아래로 가게
    if has(LOW): v=adv(LOW); put(LOW,fin(turn(G[ord(LOW)][0]),v,'|',True),v)
    for c in QUO:
        if has(c): p=G[ord(c)][0]; v=adv(c); q=fin(turn(p),v,c if key=='cuts' else '-'); put(c,q.transform(1,0,0,1,min(0,A*.96-q.bounds[2]),0),v)
    s=(lambda y:round(y/PER)*PER) if key=='cuts' else round
    for c in ELL+DOTS:
        if not has(c): continue
        p=V.effect(G[ord(c)][0],e,ord(c)); v=adv(c); b=p.bounds
        if c in ELL:
            K=clusters(p); n=len(K); step=s((K[-1].bounds[0]-K[0].bounds[0])/(n-1)); d=K[n//2]; b=d.bounds; y=s(VO-v/2-(b[1]+b[3])/2-step*(n-1)/2); put(c,union([d.transform(1,0,0,1,A/2-(b[0]+b[2])/2,y+step*i) for i in range(n)]),v)
        else: put(c,p.transform(1,0,0,1,A*.8-(b[0]+b[2])/2,s(VO-170-(b[1]+b[3])/2)),1000 if c in '、。' else 500)
    return O
# ── 칸으로 짠 벌. 여는 괄호를 위에서부터 한 줄씩 적는다. *n은 그 줄을 n번
def rows(s):
    o=[]
    for r in s.split(): a,_,n=r.partition('*'); o+=[a]*int(n or 1)
    return o
def peak(W,down,t,two=0):
    """︿: 가운데가 솟은 꺾은선. down은 끝이 내려가는 줄 수, t는 굵기(줄), two는 겹칠 때의 간격"""
    c=(W-1)/2; f=lambda x:int(abs(x-c)*down/c+.5); return {(x,-f(x)-j-k) for x in range(W) for j in range(t) for k in((0,two) if two else (0,))}
P={
'Jusaseon-Regular':dict(edge=20,bar=3,peak=(23,5,2,5),wave='..###.. .###... ###....*2 .###... ..###.. ...###. ....###*2 ...###. ..###..',
 S={'(':'...#################... .#####################. #####.............##### ###.................###*3',
    '[':'#######################*2 ###.................###*4',
    '{':'..........###..........*2 .#####################. ####################### ###.................###*4',
    '〔':'.....#############..... ...#################... ..#####.........#####.. .####.............####. ####...............#### ###.................### ##...................##',
    '【':'#########################*3 #########.......######### ######.............###### ####.................#### #.......................#',
    '「':'################*2 .............###*8',
    '『':'################# ##.............##*2 #############..## ...........##..##*7'}),
'Oraksil-Regular':dict(edge=17,bar=3,peak=(19,4,3,6),wave='..####... .####.... ####.....*2 .####.... ..####... ...####.. ....####. .....####*2 ....####. ...####..',
 S={'(':'...##############... ..################.. .##################. #####..........##### ####............####*3',
    '[':'####################*3 ####............####*4',
    '{':'........####........*2 ..################.. .##################. #################### ####............####*4',
    '〔':'.....##########..... ...##############... ..################.. .#####........#####. #####..........##### ####............#### ###..............### ##................##',
    '【':'#####################*3 ########.....######## #####...........##### ###...............### #...................#',
    '「':'#############*3 .........####*5',
    '『':'#############*2 ##.........##*3 #########..##*2 .......##..##*4'}),
'Kiunmo-Italic':dict(edge=12,bar=2,right=13,peak=(13,3,1,4),wave='.##. ##..*2 .##. ..##*2 .##.',
 S={'(':'...#########... .###.......###. ##...........##*2',
    '[':'############### ##...........##*3',
    '{':'......###...... .######.######. ##...........##*3',
    '〔':'..###########.. .##.........##. ##...........##',
    '【':'###############*2 ####.......#### ###.........### ##...........## #.............#',
    '「':'######## ......##*7',
    '『':'########## ........## ######..## ....##..##*5 ....######'})}
def join(p):
    """기울이면서 모서리만 닿게 된 자리를 잇는다. 긴 가로획 쪽을 한 칸 늘인다"""
    p=set(p); run=lambda x,y:next(i for i in range(99) if (x+i,y) not in p)+next(i for i in range(99) if (x-i,y) not in p)
    for x,y in sorted(p):
        for d in(1,-1):
            if (x+d,y+1) in p and (x+d,y) not in p and (x,y+1) not in p: p.add((x+d,y) if run(x,y)>=run(x+d,y+1) else (x,y+1))
    return p
def slope(W,down,two,top,x,c):
    """기운모꼴의 ︿. 기울인 자리에서 이웃한 줄끼리 한 칸씩 겹치게 짠다. top은 꼭대기 줄, c는 기울기의 축"""
    o=set(); h=(W-1)/2; e=lambda y:(y-c)//2
    for j in((0,two) if two else (0,)):
        y=top-j; m=x+h+e(y); a,b=int(m-.5),int(m+.5)+1; o|={(i,y) for i in range(a,b+1)}
        for k in range(1,down+1):
            y=top-j-k; A,B=round(x+h-h*k/down+e(y)),round(x+h+h*k/down+e(y)); o|={(i,y) for i in range(min(A,a-1),a+1)}|{(i,y) for i in range(b,max(B,b+1)+1)}; a,b=min(A,a-1),max(B,b+1)
    return o
def cells(ps,f,VC):
    """부호마다 칸의 집합과 세로 너비(칸), 칸 집합을 그리는 함수"""
    MP=source('make_pixel')
    u=CELL[ps]; D=P[ps]; cm=f.getBestCmap(); hm=f['hmtx']; A=hm[cm[0x3000]][0]//u; t=round((VC+f['head'].unitsPerEm/2)/u); X={}
    if u==64:
        import kisign as KI,pixsigns as PS,pixroman as PR
        off=KI.off; L=PR.kiunmo(); AX=PR.accents(L); E=PS.ext(L,AX); W=PS.wide(L); Q={}
        for ch,(px,w) in {**{c:v for c,v in E.items() if c not in W and c not in L},**L}.items(): Q[ch]=(PR.lean({(x+1+(ch in ')]},.;:!?’”…»›')+(ch in '’”'),y) for x,y in px}),0)
        SG=KI.signs(L); Q.update(SG); G={**{c:(PR.lean(px),0) for c,px in W.items()},**Q,**KI.wide(SG,Q)}; X={c:{(x-off(y),y) for x,y in p} for c,(p,_) in G.items()}; mid=lambda v:t-v/2
        def ink(px,v,up=False): return lambda pen:MP.poly(px if up else lean(px),u,P=pen)
    else:
        B={}
        def grab(en,ko,M,S,E,u,dy,A,asc,desc,part,keyf,wt,gap,tgt,step,air=0,pole=0): B[en]=(M,S,E,A,part,keyf,gap,step,pole)
        was=MP.cellfont; MP.cellfont=grab
        try: MP.crt(); MP.dot()
        finally: MP.cellfont=was
        M,S,E,A_,part,keyf,gap,step,pole=B[ps.split('-')[0]]; assert A_==A
        for c,(px,w) in {**S.all(),**M.G}.items(): e=gap[0][0]+pole*(c in MP.POLE); d=e if c in M.G or w not in(None,A) else (A-E.W)//2 if w is None else 0; X[c]={(x+d,y) for x,y in px}
        def ink(px,v,up=False):
            """make_pixel.py의 cellfont가 글자를 그리는 순서와 같다. 부품을 나누지 않고 바로 그린다"""
            def go(pen):
                R=MP.runs(px); B={(y,x0):(x1-x0,keyf(y,r[i+1][0]-x1 if i+1<len(r) else 99)) for y,r in R.items() for i,(x0,x1) in enumerate(r)}
                for (y,x),(n,k) in sorted(B.items()): part(n,k,1).draw(pen,None,0) if not (x or y) else shift(part(n,k,1),x*u,y*u,pen)
            return go
    axis=lambda px:(min(y for _,y in px)+max(y for _,y in px)+1)//2; lean=lambda px:join({(x+(y-axis(px))//2,y) for x,y in px})      # 부호의 한가운데를 축으로 두 줄에 한 칸씩
    adv=lambda c:round(hm[cm[ord(c)]][0]/u); has=lambda c:ord(c) in cm and c in X; O={}
    def put(c,px,v,up=False): O[c]=(ink(px,v,up),A*u,v*u)
    pic=lambda s:{(x,-y) for y,r in enumerate(rows(s)) for x,q in enumerate(r) if q=='#'}
    span=lambda p,i:(min(q[i] for q in p),max(q[i] for q in p)); mv=lambda p,a,b:{(x+a,y+b) for x,y in p}
    lo=-2; right=D.get('right',A-1-(A-(D['edge']-lo+1))//2)      # 한글의 몸이 놓이는 칸의 오른쪽 끝
    for a,b in zip(OPEN,SHUT):
        if not has(a): continue
        k=HALF.get(a,a); s=peak(*D['peak'][:3],D['peak'][3] if k=='《' else 0) if k in '〈《' else pic(D['S'][k]); W=span(s,0)[1]+1; v=adv(a); x=right-W+1 if k in '「『' else (A-W)//2
        y=t-1-span(X[a],0)[1]-span(s,1)[0]; q=mv(s,x,y); v=adv(a); up=u==64
        if up: q=slope(W,D['peak'][1],D['peak'][3] if k=='《' else 0,y,x,axis(q)) if k in '〈《' else lean(q)
        put(a,q,v,up); w=adv(b); put(b,{(A-1-x,2*t-1-w-y) for x,y in q},w,up)
    for c in BAR:
        if has(c): n=span(X[c],0); n=n[1]-n[0]+1; v=adv(c); g=D['bar']; x=(A-g)//2; y=t-1-(v-n)//2; put(c,{(x+i,y-j) for i in range(g) for j in range(n)},v,True)
    for c in WAVE:
        if has(c): s=pic(D['wave']); v=adv(c); W=span(s,0)[1]+1; h=-span(s,1)[0]+1; put(c,mv(s,(A-W)//2,t-1-(v-h)//2),v,True)
    even=2 if u==64 else 1
    for c in ELL+DOTS+QUO+LOW:
        if not has(c): continue
        p=X[c]; v=adv(c); (x0,x1),(y0,y1)=span(p,0),span(p,1)
        if c in ELL:
            xs=sorted({x for x,_ in p}); K=[[xs[0]]]
            for x in xs[1:]: K[-1].append(x) if x==K[-1][-1]+1 else K.append([x])
            n=len(K); step=K[1][0]-K[0][0]; step+=step%even; d={(x-K[0][0],y-y0) for x,y in p if x in K[0]}; w,h=len(K[0]),y1-y0+1; H=step*(n-1)+h; y=t-1-(v-H)//2-H+1; put(c,{q for i in range(n) for q in mv(d,(A-w)//2,y+step*i)},v,True)
        elif c in DOTS:
            if u==64: p=G[c][0]; (x0,x1),(y0,y1)=span(p,0),span(p,1)      # 이미 기운 모양을 두 줄 단위로만 옮긴다. 그래야 계단이 그대로다
            w=x1-x0+1; h=y1-y0+1; T=round(f['head'].unitsPerEm/u); v=T if c in '、。' else T//2; put(c,mv(p,round(A*.8-w/2)-x0,round((t-T*.17-h/2-y0)/even)*even),v,True)
        elif c in QUO: put(c,{(y+right-D['edge'],t-1-x) for x,y in p},v)      # 여는 쪽도 닫는 쪽도 글자의 오른쪽 어깨에
        else: put(c,{(y+right-D['edge'],t-1-x) for x,y in p},v,True)
    return O
def shift(g,dx,dy,pen):
    from fontTools.pens.transformPen import TransformPen
    g.draw(TransformPen(pen,(1,0,0,1,dx,dy)),None)
def draw(ps,f,VC): return vector(ps,f,VC) if ps in VEC else cells(ps,f,VC) if ps in CELL else {}
