# 벡터 뼈대 엔진: 중심선 + 굵기 + 모서리 방식
import math
from pathops import Path,LineCap,LineJoin,OpBuilder,PathOp,FillType,op as _op
def op(a,b,o,fix_winding=False):
    p=_op(a,b,o,fix_winding=False); p.fillType=FillType.EVEN_ODD; return p
K=.5523
class S:
    """corner: round, cut, sharp / R: 모서리 크기 / tv,th: 세로획, 가로획 굵기"""
    def __init__(s,tv,th,corner,R,kind='ortho',circle=False,arch=True,miter=4,gap=.62,grid=0,arm=120,dot='square',flat=.5,air=0,sp=1,neat=False,vh=1.35,f=1,lk=1):
        # flat: 짧은 변에서 깎는 몫(.5면 뾰족), air: 빽빽한 글자를 더 가늘게, sp: 낱자 사이 배율, neat: 모깎기체 0.200 손질, vh: 납작한 글자에서 세로획이 가로획보다 얼마나 더 굵게 남는지
        s.__dict__.update(locals())
def rect(x0,y0,x1,y1,r=(0,0,0,0)):
    """r: 왼위, 오른위, 오른아래, 왼아래"""
    tl,tr,br,bl=[min(q,(x1-x0)/2 if 0 else x1-x0,y1-y0) for q in r]; p=Path(); P=p.getPen()
    k=1-K
    P.moveTo((x0+bl,y0));P.lineTo((x1-br,y0))
    if br:P.curveTo((x1-br*k,y0),(x1,y0+br*k),(x1,y0+br))
    P.lineTo((x1,y1-tr))
    if tr:P.curveTo((x1,y1-tr*k),(x1-tr*k,y1),(x1-tr,y1))
    P.lineTo((x0+tl,y1))
    if tl:P.curveTo((x0+tl*k,y1),(x0,y1-tl*k),(x0,y1-tl))
    P.lineTo((x0,y0+bl))
    if bl:P.curveTo((x0,y0+bl*k),(x0+bl*k,y0),(x0+bl,y0))
    P.closePath();return p
def ell(cx,cy,rx,ry):
    p=Path();P=p.getPen();P.moveTo((cx+rx,cy))
    P.curveTo((cx+rx,cy+ry*K),(cx+rx*K,cy+ry),(cx,cy+ry));P.curveTo((cx-rx*K,cy+ry),(cx-rx,cy+ry*K),(cx-rx,cy))
    P.curveTo((cx-rx,cy-ry*K),(cx-rx*K,cy-ry),(cx,cy-ry));P.curveTo((cx+rx*K,cy-ry),(cx+rx,cy-ry*K),(cx+rx,cy));P.closePath();return p
def flatten(c,n=6):
    pts=[];cur=None
    for v,a in c.segments:
        if v in('moveTo','lineTo'): cur=a[0];pts.append(cur)
        elif v=='curveTo':
            for i in range(1,n+1):
                t=i/n;pts.append(tuple((1-t)**3*cur[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)))
            cur=a[2]
        elif v=='qCurveTo':
            off=a[:-1]
            for m,q in enumerate(off):
                e=a[-1] if m==len(off)-1 else tuple((q[k]+off[m+1][k])/2 for k in(0,1))
                for i in range(1,n+1):
                    t=i/n;pts.append(tuple((1-t)**2*cur[k]+2*t*(1-t)*q[k]+t*t*e[k] for k in(0,1)))
                cur=e
    return pts
def orient(p):
    """짝홀 규칙으로 나온 결과를 바깥선과 속선의 방향으로 바꾼다"""
    cs=[c for c in p.contours if abs(c.area)>30]; fl=[flatten(c) for c in cs]; o=Path()
    def inside(q,f):
        x,y=q;k=False
        for (a,b),(c,d) in zip(f,f[1:]+f[:1]):
            if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:k=not k
        return k
    for i,c in enumerate(cs):
        f=fl[i]; a,b=f[0],f[1]; m=((a[0]+b[0])/2+.013,(a[1]+b[1])/2+.017)
        dep=sum(inside(m,g) for n,g in enumerate(fl) if n!=i)
        ar=sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(f,f[1:]+f[:1]))
        c=Path(c)
        if (ar>0)==(dep%2==1): c.reverse()
        c.draw(o.getPen())
    return o
def union(ps):
    o=None
    for p in ps: o=p if o is None else op(o,p,PathOp.UNION,fix_winding=False)
    if len(ps)==1: o=Path(ps[0]);o.simplify(fix_winding=False)
    return orient(o)
def minus(a,b): return orient(op(a,b,PathOp.DIFFERENCE,fix_winding=False))
def clip(a,b): return orient(op(a,b,PathOp.INTERSECTION,fix_winding=False))
def line(pts,tv,th,st,clipy=None,miter=None,hook=None):
    """pts: (x,y,모서리) 절대 좌표 중심선. 모서리 ''=각짐, r=큰 모서리, c=깎는 양식에서만, R=두 배"""
    k=tv/th; pts=[(p[0],p[1]*k,p[2] if len(p)>2 else '') for p in pts]
    closed=pts[0][:2]==pts[-1][:2] and len(pts)>2
    if closed: pts=pts[:-1]
    n=len(pts); diag=False
    def seg(i): a,b=pts[i%n],pts[(i+1)%n]; return math.hypot(b[0]-a[0],b[1]-a[1])
    def rad(i):
        f=pts[i][2]
        if not f or (not closed and i in(0,n-1)) or st.corner=='sharp': return 0
        if f=='c' and st.corner=='round': return 0
        r=st.R*(2 if f=='R' else 1)
        def lim(L,j):
            other=pts[j%n][2] and (closed or 0<j%n<n-1)
            return L*st.flat if other else L
        return min(r,lim(seg(i-1),i-1),lim(seg(i),i+1))
    p=Path();P=p.getPen(); start=True
    for i in range(n):
        x,y,_=pts[i]; r=rad(i)
        if hook is not None and (closed or 0<i<n-1):      # 곧은 모서리는 각지게 그려 두고, 깎기와 틈은 strokes()가 낸다
            g=(x,y/k,r,pts[i-1][0]-x,(pts[i-1][1]-y)/k,pts[(i+1)%n][0]-x,(pts[(i+1)%n][1]-y)/k); hook.append(g)
            if (abs(g[3])<.01)!=(abs(g[5])<.01) and (abs(g[4])<.01)!=(abs(g[6])<.01): r=0
        if r<=1:
            (P.moveTo if start else P.lineTo)((x,y))
        else:
            a,b=pts[i-1],pts[(i+1)%n];la,lb=seg(i-1),seg(i)
            ua=((a[0]-x)/la,(a[1]-y)/la);ub=((b[0]-x)/lb,(b[1]-y)/lb)
            q=lambda u,t:(x+u[0]*t,y+u[1]*t)
            (P.moveTo if start else P.lineTo)(q(ua,r))
            if st.corner=='round':P.curveTo(q(ua,r*(1-K)),q(ub,r*(1-K)),q(ub,r))
            else:P.lineTo(q(ub,r))
        start=False
    P.closePath() if closed else P.endPath()
    p.stroke(tv,LineCap.BUTT_CAP,LineJoin.MITER_JOIN,miter or st.miter)
    p=p.transform(1,0,0,1/k,0,0)
    p.simplify(fix_winding=False); p=orient(p)
    if clipy: p=clip(p,rect(-3000,clipy[0],3000,clipy[1]))
    return p
def strokes(polys,box,tv,th,st,asc=None,desc=None):
    """polys 좌표는 상자 안 0~1. 'a'는 어센더 끝, 'd'는 디센더 끝"""
    cw=getattr(st,'cw',0); gaps=[]
    x0,y0,x1,y1=box; out=[]
    X=lambda u:x0+tv/2+u*(x1-x0-tv); Y=lambda v: asc-th/2 if v=='a' else desc+th/2 if v=='d' else y0+th/2+v*(y1-y0-th)
    g=st.grid
    if g: X0,Y0=X,Y; X=lambda u:round((X0(u)-tv/2)/g)*g+tv/2; Y=lambda v:round((Y0(v)-th/2)/g)*g+th/2
    for pl in polys:
        q=[(X(p[0]),Y(p[1]),p[2] if len(p)>2 else '') for p in pl]; cy=None; hd={t[1] for t in pl}&{'a','d'}
        if any(a[0]!=b[0] and a[1]!=b[1] for a,b in zip(pl,pl[1:])): cy=(desc if 'd' in hd else y0,asc if 'a' in hd else y1)
        if pl[0][:2]!=pl[-1][:2]:
            for e,o in((0,1),(-1,-2)):
                (x,y,f),(a,b,_)=q[e],q[o]; u,v=pl[e][:2]
                k=touch(polys,pl,e,u,v) if cw else 0
                if abs(k)==2: gaps.append((x,y,0,a-x,b-y,0 if abs(x-a)>.01 else k,k if abs(x-a)>.01 else 0)); k=0      # 끝과 끝이 만나는 모서리
                if k:      # 다른 획에 맞닿는 끝: 왼쪽과 위아래는 틈을 두고, 오른쪽은 붙인다
                    if abs(y-b)<.01: x+=(tv/2+cw) if x<a else tv/2
                    else: y-=(th/2+cw)*(1 if y>b else -1)
                    q[e]=(x,y,f); continue
                if abs(y-b)<.01 and u in(0,1): x+=tv/2*(1 if x>a else -1)
                elif abs(x-a)<.01 and v in(0,1,'a','d'): y+=th/2*(1 if y>b else -1)
                elif abs(x-a)>.01 and abs(y-b)>.01 and v in(0,1,'a','d') and not(hd and v in(0,1) and not(st.kind=='tri' and v==1 and hd=={'d'})):
                    L=math.hypot(x-a,y-b); m=tv*max(1.5,L/abs(y-b)*1.1) if st.kind=='tri' else tv*1.5; x+=(x-a)/L*m;y+=(y-b)/L*m
                q[e]=(x,y,f)
        out.append(line(q,tv,th,st,cy,12 if cy else None,gaps if cw else None))
    gaps=[g for g in gaps if (abs(g[3])<.01)!=(abs(g[5])<.01) and (abs(g[4])<.01)!=(abs(g[6])<.01)]      # 곧은 모서리만
    if gaps:
        p=union(out); sg=lambda g:(-1 if g[3]+g[5]>0 else 1,-1 if g[4]+g[6]>0 else 1); done=[]
        for g in gaps:
            (x,y,r),(sx,sy)=g[:3],sg(g)
            if any(j is not g and abs(j[0]-x)<3 and abs(j[1]-y)<3 and sg(j)[1]!=sy for j in gaps):      # 두 굽이가 만나는 허리는 바깥에 작은 홈만
                d=th*.3+cw/2; X_=x+sx*tv/2; p=minus(p,tri_((X_+sx*2,y+d+2),(X_-sx*d,y),(X_+sx*2,y-d-2)))
            elif r: a=r+.293*tv; X_,Y_=x+sx*tv/2,y+sy*th/2; p=minus(p,tri_((X_+sx*2,Y_+sy*2),(X_-sx*(a+2),Y_+sy*2),(X_+sx*2,Y_-sy*(a*th/tv+2))))
        for i,g in enumerate(gaps):
            (x,y,r),(sx,sy)=g[:3],sg(g); near=[h for j,h in enumerate(gaps) if j!=i and abs(h[0]-x)<3 and abs(h[1]-y)<3]; two=any(sg(h)[1]!=sy for h in near)
            if any(3<math.hypot(h[0]-x,h[1]-y)<1.3*tv for h in done): continue      # 모서리 둘이 너무 가까우면 하나만 가른다
            done.append(g); p=minus(p,slit45(x,y,sx,sy,tv,th,cw,0,two))
            if two: a=x-sx*tv/2+sx*th/2; b=x+sx*(tv/2+3); p=minus(p,rect(min(a,b),y-cw/2,max(a,b),y+cw/2))      # B 8 R의 허리: 두 틈이 만나 옆으로 빠진다
        return [p]
    return out
def touch(polys,pl,e,u,v):
    """획의 끝 (u,v)가 다른 획에 닿는가. 0: 안 닿음, 1: 옆구리에 닿음, 2 -2: 끝과 끝이 만나 모서리가 됨(부호는 상대가 뻗은 쪽)"""
    if isinstance(v,str): return 0
    n=len(pl); a=pl[1] if e==0 else pl[-2]; hz=a[1]==v; r=0; f=lambda z:9 if z=='a' else -9 if z=='d' else z
    for q in polys:
        for i,(s,t) in enumerate(zip(q,q[1:])):
            if q is pl and i==(0 if e==0 else n-2): continue
            (sx,sy),(tx,ty)=(s[0],f(s[1])),(t[0],f(t[1]))
            if hz: on=sx==tx and abs(sx-u)<.02; p,c,d=v,min(sy,ty),max(sy,ty)
            else: on=a[0]==u and sy==ty and abs(sy-v)<.02; p,c,d=u,min(sx,tx),max(sx,tx)
            if not on or not c-.01<=p<=d+.01: continue
            if c+.01<p<d-.01 or q is pl: return 1
            r=2 if abs(p-c)<=.01 else -2
    return r
def tri_(*q):
    p=Path(); P=p.getPen(); P.moveTo(q[0]); [P.lineTo(z) for z in q[1:]]; P.closePath(); return orient(p)
def slit45(x,y,sx,sy,tv,th,c,ri,half=False):
    """(x,y)는 중심선의 모서리. 안쪽 모서리에서 (sx,sy) 쪽 바깥으로 낸 45도 틈"""
    ix,iy=x-sx*tv/2,y-sy*th/2; m=min(tv,th); a=c*.5+ri*.8+2; e=c*.5+1; q=.70711; L=m/q; L,e=(th/2/q,0) if half else (L,e); X=lambda d,n:(ix+sx*d*q-sy*n*q,iy+sy*d*q+sx*n*q)
    p=Path(); P=p.getPen(); P.moveTo(X(-a,-c/2)); [P.lineTo(z) for z in(X(L+e,-c/2),X(L+e,c/2),X(-a,c/2))]; P.closePath(); return orient(p)
# ───────── 한글
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG=['']+list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
DBL={'ㄲ':'ㄱㄱ','ㄸ':'ㄷㄷ','ㅃ':'ㅂㅂ','ㅆ':'ㅅㅅ','ㅉ':'ㅈㅈ','ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ'}
ROW={'ㄱ':2,'ㄴ':2,'ㄷ':2,'ㄹ':3,'ㅁ':2,'ㅂ':2.6,'ㅅ':2.2,'ㅇ':2.1,'ㅈ':2.7,'ㅊ':3.7,'ㅋ':2.5,'ㅌ':3,'ㅍ':2.2,'ㅎ':4}
def rows(j): return max(ROW[c] for c in DBL.get(j,j))
def cols(j): return 2.05*len(DBL.get(j,j))+(.5 if 'ㅍ' in DBL.get(j,j) else 0)
CV={'ㅘ':'ㅗㅏ','ㅙ':'ㅗㅐ','ㅚ':'ㅗㅣ','ㅝ':'ㅜㅓ','ㅞ':'ㅜㅔ','ㅟ':'ㅜㅣ','ㅢ':'ㅡㅣ'}
B='r'
ORTHO={'ㄱ':[[(0,1),(1,1,'r'),(1,0)]],'ㄴ':[[(0,1),(0,0,'r'),(1,0)]],'ㄷ':[[(1,1),(0,1,'c'),(0,0,'r'),(1,0)]],
 'ㄹ':[[(0,1),(1,1,'r'),(1,.5,'c'),(0,.5,'c'),(0,0,'r'),(1,0)]],'ㅁ':[[(0,0),(0,1),(1,1),(1,0),(0,0)]],
 'ㅂ':[[(0,1),(0,0,'r'),(1,0,'c'),(1,1)],[(0,.5),(1,.5)]],'ㅋ':[[(0,1),(1,1,'r'),(1,0)],[(0,.5),(1,.5)]],
 'ㅌ':[[(1,1),(0,1,'c'),(0,0,'r'),(1,0)],[(0,.5),(1,.5)]],'ㅍ':[[(0,1),(1,1)],[(0,0),(1,0)],[(.22,1),(.22,0)],[(.78,1),(.78,0)]]}
TRI={'ㄱ':[[(0,1),(1,1),(.35,0)]],'ㄴ':[[(.12,1),(0,0),(1,0)]],'ㄷ':[[(1,1),(0,1),(.16,0),(1,0)]],
 'ㄹ':[[(0,1),(1,1),(0,.42),(0,0),(1,0)]],'ㅁ':[[(0,1),(1,1),(.8,0),(.2,0),(0,1)]],
 'ㅂ':[[(0,1),(.2,0),(.8,0),(1,1)],[(.12,.57),(.88,.57)]],'ㅋ':[[(0,1),(1,1),(.35,0)],[(0,.5),(.675,.5)]],
 'ㅌ':[[(1,1),(0,1),(.16,0),(1,0)],[(.08,.5),(.9,.5)]],'ㅍ':[[(0,1),(1,1)],[(0,0),(1,0)],[(.15,1),(.35,0)],[(.85,1),(.65,0)]]}
def bowl(b,tv,th,st,full=True):
    x0,y0,x1,y1=b
    if st.kind=='tri':
        return [line([((x0+x1)/2,y1-th/2),(x1-tv/2,(y0+y1)/2),((x0+x1)/2,y0+th/2),(x0+tv/2,(y0+y1)/2),((x0+x1)/2,y1-th/2)],tv,th,st)] if st.dot=='square' else [minus(ell((x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2),ell((x0+x1)/2,(y0+y1)/2,(x1-x0)/2-tv,(y1-y0)/2-th))]
    if st.circle:
        r=min(x1-x0,y1-y0)*.5
        return [minus(rect(x0,y0,x1,y1,(r,r,0,r)),(lambda a,b:rect(x0+a,y0+b,x1-a,y1-b,(min((x1-x0)/2-a,(y1-y0)/2-b),)*4))(tv*.86,th*.94))]
    return strokes([[(0,0,'r'),(0,1,'r'),(1,1,'r'),(1,0,'r'),(0,0,'r')]],b,tv,th,st)
def tick(x0,x1,y1,tv,th,st):
    c=(x0+x1)/2
    if st.dot=='circle': r=min(th*.62,60); return [ell(c,y1-r*.9,r*1.05,r*1.05)]
    w=max((x1-x0)*.22,tv*.62); 
    if st.grid: w=round(w/st.grid)*st.grid; c=round((c-w)/st.grid)*st.grid+w
    return [rect(c-w,y1-th,c+w,y1)]
def jamo(j,b,tv,th,st):
    x0,y0,x1,y1=b
    if j in DBL:
        a,c=DBL[j]; g=max(tv*.45,26); wa,wc=cols(a),cols(c)
        if st.grid: g=max(st.grid,round(g/st.grid)*st.grid)
        m=x0+(x1-x0-g)*wa/(wa+wc)
        if st.grid: m=round(m/st.grid)*st.grid
        return jamo(a,(x0,y0,m,y1),tv,th,st)+jamo(c,(m+g,y0,x1,y1),tv,th,st)
    gp=max((y1-y0-ROW[j]*th)/max(ROW[j],1)*.8,th*.3)
    if j=='ㅇ': return bowl(b,tv,th,st)
    if j in 'ㅊㅎ':
        g=min(gp,th*.7,60); g=round(g/st.grid)*st.grid or st.grid if st.grid else g
        tk_=th*.82 if st.neat else th; out=tick(x0,x1,y1,tv,tk_,st); yb=y1-tk_-g
        if j=='ㅊ': return out+jamo('ㅈ',(x0,y0,x1,yb),tv,th,st)
        out.append(rect(x0,yb-th,x1,yb)); i=(x1-x0)*.07
        return out+bowl((x0+i,y0,x1-i,yb-th-g),tv,th,st)
    c=(x0+x1)/2
    if j in 'ㅅㅈ':
        out=[]
        top=y1
        if j=='ㅈ': out.append(rect(x0,y1-th,x1,y1)); top=y1-th
        if st.arch and st.kind!='tri':
            nub=max(min((top-y0)*.3,th*1.5),th*.42); 
            if st.grid: nub=max(st.grid,round(nub/st.grid)*st.grid); c=round((c-tv/2)/st.grid)*st.grid+tv/2
            out.append(rect(c-tv/2,top-nub-th*.5,c+tv/2,top))
            return out+strokes([[(0,0),(0,1,'r'),(1,1,'r'),(1,0)]],(x0,y0,x1,top-nub),tv,th,st)
        # 빗금 ㅅ
        if st.neat:   # 다리 사이가 늘 비도록 다리 굵기를 폭에서 정한다
            hh=top-y0; w=x1-x0; nt=min(tv,w*.36); ym=top-hh*.26; dx=w/2-nt/2; dy=ym-y0
            e=min(max(nt,th*1.15*math.hypot(dx,dy)/dy),w*.37); f=(e-nt/2)/(x1-c-nt/2); yn=ym-f*dy
            p=Path();P=p.getPen();P.moveTo((c-nt/2,top+1))
            for q in((c+nt/2,top+1),(c+nt/2,ym),(x1,y0),(x1-e,y0),(c,yn),(x0+e,y0),(x0,y0),(c-nt/2,ym)): P.lineTo(q)
            P.closePath(); return out+[p]
        if st.kind=='tri':   # 세모꼴: 왼 다리는 곧은 빗금 하나, 오른 다리는 거기서 갈라진다
            hh=top-y0; w=x1-x0; cx=c+w*.08; te=min(tv,w*.27,hh*.42); far=max(te*3,hh)
            f=lambda dx:te/2*math.hypot(dx,hh)/hh
            lo=x0+f(w*.5); L=line([(cx+(cx-lo)*far/hh,top+far),(lo-(cx-lo)*far/hh,y0-far)],te,te,st)
            s=.34; px,py=cx+(lo-cx)*s,top-hh*s; hi=x1-te/2*math.hypot(w*.5,py-y0)/(py-y0); k=far/(py-y0)
            R=line([(px,py),(hi+(hi-px)*k,y0-far)],te,te,st)
            return out+[clip(q,rect(x0-2,y0,x1+2,top+1)) for q in (L,R)]
        hh=top-y0; e=tv*.5; lo=x0+e*1.15; hi=x1-e*1.15
        L=line([(c+e*.2,top+tv),(c+e*.2,top),(lo,y0),(lo-(c-lo)*.6,y0-hh*.6)],tv,tv,st)
        R=line([(c-(c-lo)*.3,top-hh*.3),(hi,y0),(hi+(hi-c+(c-lo)*.3)*.6,y0-hh*.7*.6)],tv,tv,st)
        return out+[clip(q,rect(x0-tv*.2,y0,x1+tv*.2,top)) for q in (L,R)]
    if j=='ㅂ' and st.neat: return strokes([ORTHO['ㅂ'][0],[(0,.6),(1,.6)]],b,tv,th,st)
    if st.kind=='tri':
        q=strokes(TRI[j],b,tv,th,st); m=tv*.1
        return [clip(p,rect(x0-m,y0,x1+m,y1)) for p in q] if j in 'ㄱㄹㅋㅁㅂ' else q
    return strokes(ORTHO[j],b,tv,th,st)
HB=(40,-90,920,790)
def syllable(l,v,t,st,HB=HB):
    X0,Y0,X1,Y1=HB; W,H=X1-X0,Y1-Y0; g_=st.grid
    sn=(lambda x:round(x/g_)*g_) if g_ else (lambda x:x)
    vs=CV.get(v,v); hv=vs[0] if vs[0] in 'ㅗㅛㅜㅠㅡ' else ''; vv=vs[-1] if vs[-1] not in 'ㅗㅛㅜㅠㅡ' else ''
    tall=bool(hv and vv in('ㅓ','ㅔ') and vv)      # ㅝ ㅞ: 곁줄기가 ㅜ 아래로 들어간다
    hr={'':0,'ㅡ':1}.get(hv,2.3 if tall else 1.75)
    ex=lambda j:st.air*len(DBL.get(j,j)); hx=lambda j:st.air*1.2*('ㅎ' in DBL.get(j,j))+st.air*1.6*('ㅂ' in DBL.get(j,j))
    N=rows(l)+hx(l)+hr+(rows(t)+hx(t) if t else 0); gr=st.gap
    if st.vh>1.5 and N>7.5: gr*=1-min(.18,(N-7.5)*.06)   # 층이 많으면 틈을 조금 양보하고 획을 지킨다
    th=min(st.th,H/(N+(N-.6)*gr))
    vc={'':0,'ㅣ':1,'ㅏ':1.75,'ㅑ':1.75,'ㅐ':2,'ㅒ':2,'ㅓ':1.75,'ㅕ':1.75,'ㅔ':2.75,'ㅖ':2.75}[vv]
    if tall: vc-=.75
    C=max(cols(l)+ex(l)+vc,cols(t)+ex(t) if t else 0); tv=min(st.tv,W/(C+(C-1)*gr*.8)); tv=max(tv,st.tv*.42)
    tv=min(tv,th*st.tv/st.th*st.vh)
    tv,th=tv*st.f,th*st.f       # 회색조 맞춤: make_vec.py가 글자마다 정한다
    if g_: tv,th=max(g_,sn(tv)),max(g_,sn(th))
    gy=sn(max(th*.5,22)*st.sp) or g_; gx=sn(max(tv*(.6 if st.circle else .42),24)*st.sp) or g_
    arm=sn(max(tv*.8,st.arm)) or g_; gs=sn(max(tv*.5,30)*st.sp) or g_
    # 높이 나누기
    hh={'':0,'ㅡ':th}.get(hv)
    if hh is None: hh=th+(gy+th+sn(40) if tall else max(sn(th*.75),sn(H*(.1 if t else .15)-(0 if st.arm>100 else 99))))
    free=H-(gy if hv else 0)-(gy if t else 0)-hh
    if t: a=rows(l)**.75*1.06;b=rows(t)**.75; ht=sn(free*b/(a+b)); hc=free-ht
    else: ht=0;hc=free
    out=[]; yj=Y0+ht+(gy if t else 0)   # 종성 위 선
    # 세로 모음
    xr=X1
    if vv:
        y0,y1=yj,Y1; two=vv in'ㅐㅒㅔㅖ'; right=vv in 'ㅏㅑ'
        s2=X1-tv-(arm if right else 0); s1=s2-tv-gs if two else s2
        for s in {s1,s2}: out.append(rect(s,y0,s+tv,y1))
        my=(y0+y1)/2 if not hv else (Y1+(Y1-hc))/2
        if tall: my=yj+hh-th-gy-th/2
        ys=[my] if vv in'ㅏㅐㅓㅔ' else [my+(y1-y0)*.15,my-(y1-y0)*.15]
        if len(ys)==2 and ys[0]-ys[1]<th*1.5: ys=[my+th*.78,my-th*.78]
        for q in ys if vv!='ㅣ' else []:
            q=sn(q-th/2)
            xa,xb=(s2+tv-1,X1) if right else (s1+tv-1,s2+1) if vv in'ㅐㅒ' else (s1-arm,s1+1)
            out.append(rect(xa,q,xb,q+th))
        xr=s1-(arm if vv in'ㅓㅕㅔㅖ' and not tall else 0)-gx
    # 초성
    if hv: cb=(X0+(W*.06 if not vv and not g_ else 0),Y1-hc,xr-(W*.06 if not vv and not g_ else 0),Y1)
    elif t: cb=(X0,yj,xr,Y1)
    else: q=sn(H*.07); cb=(X0,Y0+q*1.0,xr,Y1-q*.4 if not g_ else Y1)
    if not t and hv=='ㅡ' : pass
    out+=jamo(l,cb,tv,th,st)
    # 가로 모음
    if hv:
        hx0,hx1=X0,xr; y0=yj; y1=yj+hh
        if hv in 'ㅗㅛ': by=y0
        elif hv in'ㅜㅠ': by=y1-th
        else: by=y0
        out.append(rect(hx0,by,hx1,by+th))
        cs={'ㅗ':[.5],'ㅜ':[.5 if not tall else .36],'ㅛ':[.3,.7],'ㅠ':[.3,.7]}.get(hv,[])
        for c in cs:
            x=sn(hx0+(hx1-hx0)*c-tv/2)
            if hv in'ㅗㅛ': out.append(rect(x,by+1,x+tv,y1))
            else: out.append(rect(x,y0,x+tv,by+1))
    if t:
        i=0 if vv or g_ else W*.03
        out+=jamo(t,(X0+i,Y0,(X1-(arm*.0))-i,Y0+ht),tv,th,st)
    return union(out)
