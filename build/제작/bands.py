# 가로줄 판: 줄을 덮어 자르지 않고, 획과 속공간이 줄 몇 칸을 차지할지 먼저 정한 뒤 글자를 그 칸에 앉힌다
from vec import *
import bisect
def levels(p):
    """가로변을 모은다. 반환: 높이 목록 [(종류, y)], 획 쌍(밑,위), 속공간 쌍(아래 획의 위, 위 획의 밑)"""
    E=[]; own=[]
    for c in p.contours:
        f=flatten(c); a=len(E)
        for (x0,y0),(x1,y1) in zip(f,f[1:]+f[:1]):
            if abs(y0-y1)<=1 and abs(x0-x1)>=8: E.append(('T' if x1<x0 else 'B',min(x0,x1),max(x0,x1),y0))
        own.append((a,len(E)))
    L=[]
    def idx(k,y):
        for i,(a,b) in enumerate(L):
            if a==k and abs(b-y)<3: return i
        L.append((k,y));return len(L)-1
    E=[(k,l,r,y,idx(k,y)) for k,l,r,y in E]; bar=set();gap=set()
    for k,l,r,y,i in E:
        if k!='T': continue
        for q,a,b,v,j in E:
            if q!='B': continue
            x0,x1=max(l,a),min(r,b)
            if x1-x0<=8: continue
            m=(x0+x1)/2
            lo,hi=min(y,v),max(y,v)
            if any(lo<w<hi and s<=m<=e for _,s,e,w,_ in E): continue
            (bar if v<y else gap).add((j,i) if v<y else (i,j))
    step={}; wid={}
    for k,l,r,y,i in E:
        wid[i]=max(wid.get(i,0),r-l)
        for q,a,b,v,j in E:       # 옆에 붙은 같은 쪽 변끼리의 높이 차이 (다리, 꼭지)
            if q==k and v-y>12 and max(a-r,l-b)<=70 and min(b,r)-max(a,l)<8: step[i,j]=v-y
    tall=set()      # 비스듬한 획 토막: 위아래 변이 어긋나 있어도 제 키를 지키게 한다
    for a,b in own:
        q=sorted(E[a:b],key=lambda e:e[3])
        if len(q)<2 or q[0][0]!='B' or q[-1][0]!='T': continue
        (_,l,r,u,i),(_,s,e,v,j)=q[0],q[-1]
        if min(r,e)-max(l,s)<.6*min(r-l,e-s) or abs(l+r-s-e)/2>1.15*(v-u)>60: tall.add((i,j)); bar.discard((i,j))      # 조금 겹쳐도 빗금은 가로획으로 세지 않는다
    return L,bar,gap,step,wid,tall,E,own
def shift(y,src,dst):
    """한 높이가 warp를 거쳐 가는 자리"""
    q=Path(); P=q.getPen(); P.moveTo((0,y)); P.lineTo((1,y)); P.closePath(); return next(iter(warp(q,src,dst).segments))[1][0][1]
def warp(p,src,dst):
    """높이 src를 dst로 옮기고 사이는 비례로 잇는다"""
    z=sorted(zip(src,dst)); s=[a for a,_ in z];d=[];m=-1e9
    for _,b in z: m=max(m,b);d.append(m)
    def Y(y):
        if y<=s[0]: return y+d[0]-s[0]
        if y>=s[-1]: return y+d[-1]-s[-1]
        i=bisect.bisect_right(s,y);a,b=s[i-1],s[i]
        return d[i-1] if b-a<.01 else d[i-1]+(d[i]-d[i-1])*(y-a)/(b-a)
    o=Path();P=o.getPen()
    for c in p.contours:
        for v,a in c.segments:
            a=tuple((x,Y(y)) for x,y in a); getattr(P,v if v!='endPath' else 'closePath')(*a)
    return o
# ── 고른 줄: 한 칸 44, 줄 30, 틈 14. 대문자 16줄, 소문자 12줄, 한글 21줄. 획은 세 줄, 빽빽하면 두 줄
PER,BAND,ORG,ROWS=44,30,-88,21
GAP=PER-BAND
def groups(p,own,E):
    """토막마다 (윤곽 번호들, 제 변들). 구멍은 저를 감싼 윤곽에 붙인다"""
    C=list(p.contours); F=[flatten(c) for c in C]; B=[(min(x for x,_ in f),min(y for _,y in f),max(x for x,_ in f),max(y for _,y in f)) for f in F]
    A=[sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(f,f[1:]+f[:1])) for f in F]; G={i:[i] for i in range(len(C)) if A[i]>=0}
    for i in range(len(C)):
        if A[i]>=0: continue
        h=[j for j in G if B[j][0]<=B[i][0]+1 and B[j][1]<=B[i][1]+1 and B[j][2]>=B[i][2]-1 and B[j][3]>=B[i][3]-1]
        if h: G[min(h,key=lambda j:(B[j][2]-B[j][0])*(B[j][3]-B[j][1]))].append(i)
        else: G[i]=[i]
    mine={j:{e[4] for i in q for e in E[own[i][0]:own[i][1]]} for j,q in G.items()}
    return C,B,G,mine
def settle(L,bar,gap,step,wid,tall,k,hangul,top,pins={},low=2,cap=False,room=None,firm=False):
    """획을 k줄로 놓고 변마다 앉을 줄을 정한다. 반환: (줄 번호들, 일그러진 정도)"""
    n=len(L); H_=lambda a,b:(L[b][1]-L[a][1]+GAP)/PER; near=lambda t,b:L[b][1]-L[t][1]<30 and not hangul or cap and L[b][1]>max(y for _,y in L)-130 and wid[b]<240      # Q 꼬리처럼 바짝 붙은 조각은 줄 틈만 두고 붙인다. cap이면 ㅎㅊ 꼭지도 가로줄에 바로 얹는다
    if hangul: y0=min(y for _,y in L);y1=max(y for _,y in L); R=room or (0,ROWS); q=lambda y,a=R[0],b=R[1]:(y-y0)/(y1-y0)*((b-a)*PER-GAP)+ORG+a*PER; ideal=[(q(y)-ORG+(GAP if c=='T' else 0))/PER for c,y in L]
    else: R=(-3,top); ideal=[(y-ORG+(GAP if c=='T' else 0))/PER for c,y in L]
    od=sorted(range(n),key=lambda i:(L[i][1],L[i][0]=='T'))
    slit={(t,b) for t,b in gap if hangul and L[b][1]-L[t][1]<=SLIT}      # 틈은 어디서나 한 줄
    flat=[L[a][1] for a,b in tall if L[b][1]-L[a][1]<150]; lone={i for i in range(n) if L[i][0]=='B' and wid[i]<240 and not any(i in q for q in bar|tall) and any(0<=y-L[i][1]<90 for y in flat)}      # 납작한 ㅈㅊ 다리 사이의 ㅗ 토막(좋 출): 보에 붙여야 다리 밑으로 보인다
    slit-={(t,b) for t,b in slit if b in lone}; near_=near; near=lambda t,b:b in lone or near_(t,b)
    chip={(b,t) for b,t in bar if hangul and L[t][1]-L[b][1]<=66 and min(wid[b],wid[t])<240}      # 짧은 기둥 토막과 꼭지
    base=min(range(n),key=lambda i:(L[i][1],-wid[i])) if room else -1; K_=lambda b:max(k,3) if b==base else k      # 받침 없는 ㅗ ㅛ ㅡ의 밑줄은 다른 획이 두 줄이 되어도 세 줄로 나란하다
    C=[(b,t,1 if (b,t) in chip else K_(b)) for b,t in bar]+([(t,b,-K_(b)) for b,t in bar if (b,t) not in chip and 66<L[t][1]-L[b][1]<4*PER]+[(b,t,-1) for t,b in slit]+[(t,b,-2) for b,t in chip] if firm else [])+[(a,b,max(1,min(k,low))) for a,b in step]+[(t,b,0 if near(t,b) else 1 if k<3 or (t,b) in slit else 2) for t,b in gap]+[(a,b,max(k,3 if firm else 0,int(H_(a,b)*.75)) if k>1 else 1) for a,b in tall]
    for K in 'TB':
        s=[i for i in od if L[i][0]==K]; C+=[(a,b,0) for a,b in zip(s,s[1:])]
    lo=[R[0]+(1 if L[i][0]=='T' else 0) for i in range(n)];hi=[R[1]-(1 if L[i][0]=='B' else 0) for i in range(n)]
    pin=(lambda y:R[0] if abs(y-y0)<4 else R[1] if abs(y-y1)<4 else None) if hangul else (lambda y:2 if abs(y)<5 else 18 if abs(y-700)<5 else 14 if abs(y-533)<5 else None)
    for i,(q_,y) in enumerate(L):
        v=pin(y)
        if v is not None and (q_=='T')==(v in((R[1],) if hangul else (ROWS,18,14))): lo[i]=hi[i]=v
        for a in pins:
            if abs(y-a)<5: lo[i]=hi[i]=round((y-ORG+(GAP if q_=='T' else 0))/PER)
    for _ in range(n+1):
        for a,b,c in C: lo[b]=max(lo[b],lo[a]+c);hi[a]=min(hi[a],hi[b]-c)
    good=all(a<=b for a,b in zip(lo,hi)); r=[None]*n
    if not good and k>1: return None
    for i in od:
        m=max([lo[i]]+[r[a]+c for a,b,c in C if b==i and r[a] is not None]); w=ideal[i]
        if L[i][0]=='T':     # 위 변은 '밑+획 줄 수'를 먼저 따른다
            bs=[r[a]+K_(a) for a,b in bar if b==i and r[a] is not None]
            th=[L[i][1]-L[a][1] for a,b in bar if b==i]
            if bs and max(th)<175: w=max(bs)
        r[i]=max(m,min(hi[i],round(w)))
    # 획 두께는 모두 k줄, 속공간은 원래 비율, 위치는 제자리에 가깝게: 한 변씩, 획 하나씩, 또 그 위나 아래를 통째로 옮겨 가며 맞춘다
    N=[[] for _ in L]; KK=[[] for _ in L]
    for a,b,c in C: KK[a].append((b,-1,c));KK[b].append((a,1,c))
    def tie(a,b,h,w): N[a].append((b,-1,h,w)); N[b].append((a,1,h,w))
    for a,b in bar:
        h=(L[b][1]-L[a][1])/PER; x=min(wid[a],wid[b]); g,w=(2,1.5) if (a,b) in chip else (max(2,K_(a)),5 if k>1 else .8+4*(x/880)) if h<4 else (h,.4); tie(a,b,g,w)
    for a,b in gap:
        if (a,b) in slit: tie(a,b,1,9); continue
        h=0 if near(a,b) else (L[b][1]-L[a][1]+2*GAP)/PER; tie(a,b,h,2 if h<5 else .5)
    for a,b in tall: tie(a,b,max(H_(a,b),4) if hangul else H_(a,b),20 if hangul else 3)      # 납작해도 빗금은 네 줄쯤
    for (a,b),h in step.items(): tie(a,b,h/PER,1)
    def cost(i,v): return .25*(v-ideal[i])**2+sum(w*((v-r[j])*sg-g)**2 for j,sg,g,w in N[i])
    total=lambda:sum(.25*(r[i]-ideal[i])**2+.5*sum(w*((r[i]-r[j])*sg-g)**2 for j,sg,g,w in N[i]) for i in range(n))
    fits=lambda i,v:lo[i]<=v<=hi[i] and all((v-r[j])*sg>=c for j,sg,c in KK[i])
    grp=[[i] for i in range(n)]+[[a,b] for a,b in bar if L[b][1]-L[a][1]<4*PER]+[od[j:] for j in range(1,n)]+[od[:j] for j in range(1,n)]+[od[j:j+m] for m in(3,4,5,6) for j in range(1,n-m)]
    J=total()
    for _ in range(12):
        ch=False
        for g in grp:
            for d in(-1,1):
                old=[r[i] for i in g]
                for i in g: r[i]+=d
                if all(fits(i,r[i]) for i in g):
                    j=total()
                    if j<J-1e-6: J=j; ch=True; continue
                for i,o_ in zip(g,old): r[i]=o_
        if not ch: break
    return r,J
SLIT=40      # 글자 엔진이 낸 틈(모깎기체의 26)은 이보다 좁다
THIN=14      # 획을 한 줄 줄이는 값: 이만큼 더 일그러져야 세 줄을 두 줄로 낮춘다
def seat(p,hangul,want=3,pins={},room=None,parts=False):
    """가로획을 줄 칸에 앉힌다. want: 획에 줄 몇 줄을 줄지, pins: 꼭 지킬 높이, room: 쓸 줄(아래, 위). parts면 토막마다 (앉은 토막, 앞 토막, 높이를 옮기는 함수)"""
    L,bar,gap,step,wid,tall,E,own=levels(p); n=len(L)
    if L:
        best=None; thin=THIN
        goes=[[(k,2,False,True) for k in range(want,1,-1)],[(2,1,False,True),(2,1,True,True)]] if hangul else []
        for go in goes+[[(*g,False) for g in go] for go in([(k,2,False) for k in range(want,1,-1)],[(2,1,False),(2,1,hangul)],[(1,1,hangul)])]:      # 자리가 없으면 기둥 턱을 한 줄로 낮추고 꼭지를 붙인다. 그래도 없으면 획을 한 줄로
            for k,low,cap,firm in go:
                q=settle(L,bar,gap,step,wid,tall,k,hangul,ROWS+1,pins,low,cap,room,firm)
                if q and (best is None or q[1]+thin*(want-k)<best[1]): best=(q[0],q[1]+thin*(want-k),k)
            if best: break
        r=best[0]; to=[ORG+PER*r[i]-(GAP if L[i][0]=='T' else 0) for i in range(n)]
        # 토막마다 제 변만 따라 옮긴다. 위나 아래 변이 없는 토막은 이웃 토막을 따른다
        C,B,G,mine=groups(p,own,E); o=Path(); P=o.getPen(); out=[]
        for j,q in G.items():
            m=set(mine[j]); ys=[L[i][1] for i in m]; a,b=min(B[i][1] for i in q),max(B[i][3] for i in q)
            if not(ys and min(ys)<a+.15*(b-a) and max(ys)>b-.15*(b-a) and {L[i][0] for i in m}=={'T','B'}):
                near=[i for h in G if h!=j and B[h][0]<B[j][2]+46 and B[h][2]>B[j][0]-46 and B[h][1]<b+46 and B[h][3]>a-46 for i in mine[h]]
                m|={i for i in near if a-130<L[i][1]<b+130}
            w=Path(); [C[i].draw(w.getPen()) for i in q]; m=m or set(range(n)); src,dst=[L[i][1] for i in m],[to[i] for i in m]; v=warp(w,src,dst); v.draw(P)
            if parts: out.append((v,w,lambda y,src=src,dst=dst:shift(y,src,dst)))
        p=o
        if parts: return out
    return p
def lines(p):
    """모양은 그대로 두고 줄만 긋는다"""
    p=union([p])
    g=[rect(-900,ORG+PER*i-GAP,3000,ORG+PER*i) for i in range(-6,ROWS+4)]
    h=Path();[q.draw(h.getPen()) for q in g]; p=minus(p,h); o=Path()
    for c in p.contours:
        ys=[q[1] for q in flatten(c)]
        if max(ys)-min(ys)>=10 and abs(c.area)>=CRUMB: c.draw(o.getPen())      # 모서리 틈과 줄이 함께 잘라 낸 부스러기는 버린다
    return o
CRUMB=460
def inks(p):
    """떨어진 토막마다 나눈다. 속구멍은 바깥선에 붙인다"""
    C=list(p.contours); F=[flatten(c) for c in C]; A=[sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(f,f[1:]+f[:1])) for f in F]; out=[]
    for c,a in zip(C,A):
        if a<=0: continue
        q=Path(); c.draw(q.getPen()); b=c.bounds
        for d,e in zip(C,A):
            if e<0 and d.bounds[0]>=b[0]-1 and d.bounds[1]>=b[1]-1 and d.bounds[2]<=b[2]+1 and d.bounds[3]<=b[3]+1: d.draw(q.getPen())
        out.append(q)
    return out
def tri3(a,b,c):
    p=Path(); P=p.getPen(); P.moveTo(a); P.lineTo(b); P.lineTo(c); P.closePath(); return orient(p)
def miter(p,H,marks,room=None):
    """깎지 않은 획을 먼저 줄 칸에 앉히고, 그 자리에서 귀를 깎고 45도 틈을 딴다. 줄은 맨 나중에 긋는다"""
    from bold import grow
    out=[]; S=seat(p,True,room=room,parts=True); V=[[q for c in w.contours for q in flatten(c)] for _,w,_ in S]; job=[[] for _ in S]
    for m in marks:      # 깎을 자리가 어느 토막의 것인지 꼭짓점으로 찾는다
        d=[min(abs(x-m[1])+abs(y-m[2]) for x,y in v) for v in V]; i=min(range(len(d)),key=d.__getitem__)
        if d[i]<4: job[i].append(m)
    for (v,w,Y),J in zip(S,job):
        add,cut=[],[]
        for m in J:
            if m[0]=='slit': continue
            k,x,y,ua,ub,r,e=m; n=Y(y); r=min(r,r*abs(Y(e)-n)/max(1,abs(e-y)),abs(Y(e)-n)*.5); A,B=[(x+u[0]*r,n+u[1]*r) for u in(ua,ub)]
            if r<2: continue
            g=(0 if k=='cut' else 2); z=(x-(ua[0]+ub[0])*30,n-(ua[1]+ub[1])*30) if k=='cut' else (x-(ua[0]+ub[0])*g,n-(ua[1]+ub[1])*g)
            if k=='cut': a=(A[0]+(A[0]-B[0])*40/r,A[1]+(A[1]-B[1])*40/r); b=(B[0]+(B[0]-A[0])*40/r,B[1]+(B[1]-A[1])*40/r); cut.append(tri3(a,b,z))
            else: add.append(tri3((A[0]-ub[0]*g,A[1]-ub[1]*g),(B[0]-ua[0]*g,B[1]-ua[1]*g),z))
        for m in J:
            if m[0]=='slit':
                _,x,y,sx,sy,tv,th,ri=m; n=Y(y); t=abs(Y(y+sy*th)-n); cut.append(H.gash(x,n,sx,sy,tv,t,ri*min(1,t/th)))
        for q in add: v=op(v,q,PathOp.UNION)
        for q in cut: v=op(v,q,PathOp.DIFFERENCE)
        out+=inks(orient(v))
    # 빗금과 만나는 자리(ㅅㅈㅊㅋ)에서 좁아진 틈을 제 폭으로 다시 낸다. 큰 토막을 두고 작은 토막을 깎는다
    area=lambda q:abs(sum(c.area for c in q.contours)); out.sort(key=lambda q:-area(q))
    for i,a in enumerate(out):
        f=grow(a,H.cw); u=f.bounds
        for j in range(i+1,len(out)):
            b=out[j].bounds
            if b[0]<u[2] and b[2]>u[0] and b[1]<u[3] and b[3]>u[1] and close(a,out[j],H.cw-1): out[j]=minus(out[j],f)
    return union([q for q in out if len(list(q.contours)) and area(q)>600])
def close(a,b,d):
    """두 토막이 d보다 가깝고, 가로 틈이 아니라 빗금이나 옆으로 만나는가"""
    from bold import grow
    q=clip(grow(a,d),b); return any(abs(c.area)>60 and c.bounds[3]-c.bounds[1]>d for c in q.contours)
def low_(c):
    """받침 없는 ㅗ ㅛ ㅡ 글자인가"""
    i=c-0xAC00; return i%28==0 and i//28%21 in(8,12,18)
stripes=lambda p,hangul=False,want=3,pins={}:lines(seat(p,hangul,want,pins))
def split(p,f):
    """윤곽을 f(테두리)가 참인 것과 아닌 것으로 가른다"""
    a,b=Path(),Path()
    for k in p.contours: k.draw((a if f(*k.bounds) else b).getPen())
    return a,b
SHUT=set(')]}）］｝〉》】〕›»')
def striped(p,ch):
    """글자마다 줄 긋는 법을 고른다. 원이나 괄호에 든 글자는 떼어서 제 키를 지키며 앉힌다"""
    c=ord(ch); b=p.bounds; pin=lambda q:{q.bounds[1],q.bounds[3]}; small=lambda q:stripes(q,False,2,pin(q))
    if 0xAC00<=c<=0xD7A3:
        from bold import Miter
        room=(2,ROWS-1) if low_(c) else None; H,o,q=Miter.plan_.get(id(p),(0,0,0))      # 받침 없는 ㅗ ㅛ ㅡ는 위 한 줄, 아래 두 줄을 비운다
        return lines(miter(*(lambda a,m:(a,H,m))(*H.plain(o)),room)) if q==b else lines(seat(p,True,room=room))
    if ch in '°˚': return lines(p)
    if ch in 'Åå':      # 고리는 일그러지지 않게 줄만 긋는다
        a,q=split(p,lambda x0,y0,x1,y1:y0>(710 if c==0xC5 else 545)); return union([lines(a),stripes(q)])
    if ch in '℃℉': a,q=split(p,lambda x0,y0,x1,y1:y0>350 and x1-x0<260 and x0<b[0]+90); return union([lines(a),stripes(q)])
    rim=lambda x0,y0,x1,y1:x0<b[0]+110 or x1>b[2]-110      # 테는 앉히지 않고 줄만 긋는다: 어느 글자를 품어도 크기와 자리가 같다
    if 0x2460<=c<=0x2473 or 0x24B6<=c<=0x24E9 or 0x3260<=c<=0x327B or ch in '©®㉿': a,q=split(p,rim); return union([lines(a),small(q)])
    if 0x2776<=c<=0x277F:
        a,q=split(p,rim); return lines(minus(a,seat(q,False,2,pin(q))))      # 검은 원에 흰 숫자
    if 0x2474<=c<=0x2487 or 0x249C<=c<=0x24B5 or 0x3200<=c<=0x321C: a,q=split(p,rim); return union([stripes(a),small(q)])
    if ch=='≈': return lines(p)
    if 0x25A0<=c<=0x25FF or ch in '☐☑✉〓': return small(p)      # 도형은 위아래를 지킨다
    if ch in '½¼¾⅓⅔⅛⅜⅝⅞':
        a,q=split(p,lambda x0,y0,x1,y1:y1-y0>600); u,v=split(q,lambda x0,y0,x1,y1:(y0+y1)/2>350); return union([lines(a),small(u),small(v)])
    if ch in '¹²³' or 0x2070<=c<=0x2089: return small(p)
    flip=lambda q:union([q.transform(-1,0,0,1,b[0]+b[2],0)])
    if ch in SHUT: return flip(stripes(flip(p)))      # 닫는 묶음표는 여는 쪽을 뒤집어 높이를 똑같이
    return stripes(p,False,2 if ch in '§『』≡≈≒÷±≠≤≥＝=' or 0x2160<=c<=0x2169 else 3)
# ── 속도선: 간격은 72로 같고, 위에서 아래로 줄은 굵어지고 틈은 좁아지다 통으로 이어진다
LANES=[(26,46),(34,38),(41,31),(48,24),(54,18)]      # 가장 좁은 틈도 18: 인쇄와 작은 크기에서 메워지지 않는다
def lanes(top=790,k=1,n=5):
    """top에서 시작하는 줄과 틈. k는 간격의 배율, n은 줄 수"""
    T=[]; y=top
    for b,g in LANES[5-n:] if n<5 else LANES: T.append((y-b*k,y)); y-=b*k+max(18,g*k)
    T.append((-900,y)); T=[(round(a),round(b)) for a,b in T]; return T,[(a,b) for (_,a),(b,_) in zip(T[1:],T)]
TOPS,CUTS=lanes()
def ok(k,y,T=None,m=60):      # 줄은 온전히 있거나 온전히 빈다. m보다 굵은 통에서만 가운데를 지난다
    T=T or TOPS
    if y>=T[0][1]: return True
    for a,b in T:
        if a<=y<=b: return (y==b or y-a>=m) if k=='T' else (y==a or b-y>=m)
    return False
def feet(p,q,T,big=2700):
    """속도선에 잘려 떨어진 기둥 밑 칼끝을 버리고, 바로 윗줄의 밑을 그 줄 안에서 다시 칼끝으로 자른다"""
    from vec import minus
    from pathops import Path
    r=Path(); gone=[]
    for c in q.contours:
        f=flatten(c); A=sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(f,f[1:]+f[:1]))/2; b=c.bounds; h=b[3]-b[1]
        tri=0<A<big and h<84 and abs(min(f,key=lambda t:t[1])[0]-b[0])<3 and A<.62*(b[2]-b[0])*h      # 왼쪽 아래가 뾰족한 세모
        if tri: gone.append(b)
        else: c.draw(r.getPen())
    P=[flatten(c) for c in p.contours]
    for x0,y0,x1,y1 in gone:
        g=[(a,b) for a,b in T if 4<a-y1<60]
        if not g: continue
        z,top=min(g); X=lambda y:sorted(a+(d-a)*(y-u)/(v-u) for f in P for (a,u),(d,v) in zip(f,f[1:]+f[:1]) if (u>y)!=(v>y))
        xs=X(z+1); i=min(range(0,len(xs),2),key=lambda i:abs(xs[i]-x0),default=-1)
        if i<0 or abs(xs[i]-x0)>70: continue
        xl,xr=xs[i],xs[i+1]; w=xr-xl
        if not 40<w<260: continue
        k=min(.42,(top-z)*.62/w); e=min((x for x in X(z+w*k) if x>xl+30),default=xr); e=max(xr,e if e<xr+60 else xr)+1
        o=Path(); P_=o.getPen(); P_.moveTo((xl-30,z-2)); P_.lineTo((e,z-2)); P_.lineTo((e,z+(e-xl)*k)); P_.lineTo((xl,z)); P_.lineTo((xl-30,z)); P_.closePath(); r=minus(r,o)
    return r
DEEP={(v,t) for v in(8,12) for t in(3,5,6,9,10,11,12,13,14,15,18)}      # ㅗㅛ 밑에 겹받침이 오는 빽빽한 글자: 짧은 기둥이 속도선에 묻혀 몷과 묧이 같아지지 않게 줄을 셋만 긋는다
def race(p,ch,cut):
    """속도선을 긋는 높이를 글자 갈래마다 정한다. 낮은 소문자는 x높이에서, 대문자와 숫자는 제 키에서 줄이 시작한다"""
    c=ord(ch); b=p.bounds
    if 0xAC00<=c<=0xD7A3: T,C=lanes()
    elif 0x3131<=c<=0x318E or 0xA960<=c<=0xA97C or 0xD7B0<=c<=0xD7FB:
        if b[3]<600: return p      # ㅡㅗ처럼 낮은 낱자는 통으로
        T,C=lanes(min(790,round(b[3])))
    else:
        import unicodedata
        d=unicodedata.normalize('NFD',ch)[0]; low=d in 'acegmnopqrsuvwxyzıȷæœøµ' or ch in 'æœøıµ'
        if ch in '「『' or not ch.isalnum() and (b[3]-b[1]<260 or b[3]<420): return p      # 쉼표, 따옴표, 줄표처럼 작은 부호는 통으로
        T,C=lanes(540,.75) if low else lanes(700 if b[3]<745 or ch.isalpha() else round(b[3]),.886)
    if 0xAC00<=c<=0xD7A3 and ((c-0xAC00)//28%21,(c-0xAC00)%28) in DEEP: T,C=lanes(n=3)
    q=speed(p,T) if b[3]<=T[0][1]+30 or 0xAC00<=c<=0xD7A3 else p
    return feet(q,cut(q,C,14),T)
HIDE=40000                    # 홈이 속도선 틈에 묻힐 때 무는 값
def speed(p,T=None):
    T=T or TOPS; cand={k:[y for y in range(-300,900) if ok(k,y,T)] for k in "TB"}; low=T[-1][1]-140; hi=T[0][1]
    L,bar,gap=levels(p)[:3]; n=len(L); thin=T[0][1]-T[0][0]
    if not L: return p
    y=[float(v) for _,v in L]; near=[]; top=max(v for _,v in L)
    for k,v in L:
        c=[q for q in cand[k] if abs(q-v)<=58 and (q%3==0 or any(q in t for t in T) or not ok(k,q-1,T) or not ok(k,q+1,T)) and not(k=='T' and hi-150<v<top-8 and q>T[0][0]-12)] or [v]      # 뿔 사이의 홈은 맨 윗줄까지 올라오지 못한다
        if k=='T' and v>=top-8 and hi-45<v<hi+22: c=[hi]      # 한글 윗변은 모두 같은 높이에서 시작한다
        near.append(c if v>low else [v])
    B=[[] for _ in L]
    for b,t in bar: w=L[t][1]-L[b][1];B[t].append((b,1,w,1));B[b].append((t,-1,w,1))
    for t,b in gap: w=L[b][1]-L[t][1];B[b].append((t,1,w,0));B[t].append((b,-1,w,0))
    def shut(a,b): return b>T[-1][1] and not any(a<=u+1 and v-1<=b for u,v in T) and b-a<110      # 줄 하나도 비우지 못한 홈은 틈과 구별되지 않는다
    def cost(i,q):
        s=(q-L[i][1])**2*.5
        for j,sg,w,isbar in B[i]:
            d=(q-y[j])*sg-w
            s+=d*d*(1.2 if isbar else 1)*(2.5 if d<0 else 1)+(1e5 if d+w<(thin if isbar else 24) else 0)
            if not isbar and w>=30 and shut(min(q,y[j]),max(q,y[j])): s+=HIDE
        return s
    for turn in range(7):
        ch=False
        if turn in(1,3,5):      # 혼자서는 못 넘는 고비: 홈의 위아래나 획의 위아래를 함께 옮겨 본다
            def total(): return sum(cost(i,y[i]) for i in range(n))
            for a,b,hole in [(t,b,1) for t,b in gap]+[(b,t,0) for b,t in bar]:
                if hole and (not shut(y[a],y[b]) or L[b][1]-L[a][1]<30) or near[a]==[L[a][1]]: continue
                now=(y[a],y[b]); best=(total()-1,)+now
                for q in near[a]:
                    for r in near[b]:
                        if r-q<thin or hole and shut(q,r): continue
                        y[a],y[b]=q,r; c=total()
                        if c<best[0]: best=(c,q,r)
                y[a],y[b]=best[1:]; ch=ch or best[1:]!=now
        for i in sorted(range(n),key=lambda i:-L[i][1]):
            q=min(near[i],key=lambda q:cost(i,q))
            if q!=y[i]: y[i]=q;ch=True
        if not ch and turn!=0: break
    return warp(p,[v for _,v in L],y)
