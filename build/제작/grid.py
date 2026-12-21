"""칸으로 짜는 벌(기운모꼴 15칸, 오락실체 21칸, 주사선체 25칸)의 한글.
짜임은 han.py와 같다. 이어진 자리(실수)를 목표로 삼고, 칸(정수)으로 나눌 때 생기는 오차를 여백, 속공간, 사이에 고르게 흩는다.
좌표는 칸. x는 왼쪽에서, y는 바닥에서 위로 센다."""
import math
from itertools import product
from functools import lru_cache
from han import Han,CHO,JUNG,JONG,DBL,CV,FLAT,INTO,last,first
def R(x0,y0,x1,y1): return {(i,j) for i in range(x0,x1) for j in range(y0,y1)}
def chip(s,x0,y0,x1,y1,c,k):
    """모서리를 c칸 깎는다. k: t/b + l/r"""
    for q in k:
        for i in range(c):
            for j in range(c-i): s.discard((x0+i if q[1]=='l' else x1-1-i, y0+j if q[0]=='b' else y1-1-j))
    return s
rd=lambda v:math.floor(v+.5)
class Cells:
    W=H=25; TV,TH=5,4; NORM=2; gapt=1
    corner=2                   # 꺾이는 모서리를 깎는 칸 수
    mix=5                      # 한 글자 안에서 층마다 굵기가 다를 때의 벌점
    tvmin=2                    # 픽셀에서 기둥의 아랫한도
    wide=0                     # 보를 한 줄 두껍게 하려면 남아야 하는 줄 수(0이면 두꺼워지지 않는다)
    stem2=4                    # 짧은 기둥이 한 줄뿐일 때의 벌점
    neck=0                     # 획이 한 칸인 벌에서 받침 위 ㅜㅠ 기둥이 한 줄뿐일 때의 벌점
    soft=6                     # ㅎ의 바라는 최소 높이(픽셀에서)
    part=0; rail=0                     # ㅐㅔ의 두 기둥 사이(0이면 안쪽 기둥을 한 칸 가늘게 세우고 틈을 저절로 정한다)
    pad=0                      # 왼쪽에 기둥이 서는 닿자의 왼쪽 여백. 앞 글자의 기둥과 붙어 보이지 않게 한다
    def __init__(s,**k):
        s.__dict__.update(k); s.BAR=k.get('BAR',2 if s.TV>1 else 1); s.ref=Han(X0=0,Y0=0,W=s.W,H=s.H,tv=s.TV,th=s.TH,slit=s.slit,gr=s.gr,grx=s.grx,GAP=s.GAP,fill=s.fill,vh=s.vh,arm=s.arm,UL=s.UL,UT=s.UT,rise=.6,lace=s.lace)
    slit,gr,grx,GAP,fill,vh,arm,UL,UT,lace=1,.45,.45,.09,.3,1.5,.14,.3,.12,False
    # ───── 들어가는 데 필요한 최소 칸
    def g(s,b): return 2 if b>=3 else 1                  # 속공간의 아랫한도
    def tick(s,b): return max(1,b-1)
    def ring(s,b): return max(1,b-1) if b>=3 else b
    def hmin(s,j,b):
        if j in DBL: return max(s.hmin(c,b) for c in DBL[j])
        g=s.g(b)
        if j in 'ㄱㄴ': return b+g+1
        if j in 'ㄷㅁㅇㅍ': return 2*b+g
        if j in 'ㄹㅌ': return 3*b+2*g
        if j in 'ㅂㅋ': return 2*b+g+1
        if j=='ㅅ': return b+g+1
        if j=='ㅈ': return 2*b+g+1
        if j=='ㅊ': return s.tick(b)+2*b+g+1
        if j=='ㅎ': return s.tick(b)+b+(1 if b>1 else 0)+2*s.ring(b)+g
    def wmin(s,j,t):
        if j=='ㅃ': return 3*t+2*max(1,t//2)
        if j in 'ㅆㅉ': return 4*t+1 if t>1 else 8 if s.rail else 7
        if j in DBL: return sum(s.wmin(c,t) for c in DBL[j])+1
        if j in 'ㄱㄴㄷㄹㅌㅋ': return t+(1 if t>1 else 2)
        if j=='ㅍ': return 2*t+3
        return 2*t+max(1,t//2)
    def odd(s,j,h,b):
        """ㄹㅌ의 위아래 속공간이 다르면 벌점"""
        return any(last(c) in 'ㄹㅌ' and (h-3*b)%2 for c in DBL.get(j,j))
    # ───── 층 나누기
    @lru_cache(None)
    def rows(s,l,v,t):
        vs=CV.get(v,v); hv=vs[0] if vs[0] in 'ㅗㅛㅜㅠㅡ' else ''; vv=vs[-1] if vs[-1] not in 'ㅗㅛㅜㅠㅡ' else ''; under=hv=='ㅜ' and vv in('ㅓ','ㅔ')
        best=None; lv=range(s.TH,0,-1)
        for a,m,z in product(lv,([s.TH+1] if s.wide and not vv else [])+list(lv) if hv else [0],lv if t else [0]):
            u=[q for q in(a,m,z) if q]
            if max(u)-min(u)>1: continue
            mn=s.mins(l,hv,t,a,m,z,under)
            if sum(mn.values())+m>s.H-(s.wide if m>s.TH else 0): continue      # 보는 자리가 넉넉한 글자에서만 한 줄 두꺼워진다
            q=sum(u)/len(u)*10+min(u)-s.mix*(max(u)-min(u))
            need=3 if hv=='ㅛ' and last(l) in 'ㅅㅈㅊ' else 2      # 다리 밑에 서는 ㅛ 기둥은 한 줄 띄고 두 줄
            if s.TH>1 and mn.get('stub',9)<need and sum(mn.values())+m+need-mn['stub']>s.H: q-=10      # 기둥에 두 줄을 못 주면 획을 먼저 줄인다
            if s.TH>2 and min(u)<2: q-=8      # 그래도 한 줄짜리 획은 되도록 쓰지 않는다
            if best is None or q>best[0]: best=(q,a,m,z,mn)
        if best is None: raise ValueError(l+v+t)
        _,a,m,z,mn=best; u=[q for q in(a,m,z) if q]; o=s.ref.plan(l,v,t,sum(u)/len(u)/s.TH)
        e=last(l); tg={'mt':s.H-o['c1'],'l':o['c1']-o['c0']}
        if hv in('ㅗ','ㅛ'): tg['stub']=o['c0']-o['b1']
        elif hv=='ㅡ': tg['g']=o['c0']-o['b1']
        elif hv: tg['g']=o['c0']-o['b1']; tg['stub']=o['b0']-o['u0']
        if t: tg['g2']=(o['b0'] if hv in('ㅗ','ㅛ','ㅡ') else o['u0'] if hv else o['c0'])-o['f1']; tg['t']=o['f1']-o['f0']; tg['mb']=o['f0']
        else: tg['mb']=o['u0'] if hv in('ㅜ','ㅠ') else o['b0'] if hv else o['c0']
        n=dict(mn); left=s.H-m-sum(n.values())
        for _ in range(left): k=max(n,key=lambda k:(tg.get(k,0)-n[k])*(1 if k not in('g','g2') else .9)); n[k]+=1
        def cost(n):
            c=sum((n[k]-tg[k])**2/(abs(tg[k])+1.5) for k in n)
            c+=.55*s.odd(l,n['l'],a)+(.55*s.odd(t,n['t'],z) if t else 0)
            if s.TH>1 and 'stub' in n: c+=s.stem2*max(0,(3 if hv in 'ㅗㅛ' and (l=='ㄲ' and (vv or hv=='ㅛ') or hv=='ㅛ' and e in 'ㅅㅈㅊ' or s.TH>2 and hv=='ㅗ' and e in 'ㅅㅈㅊ') else 2)-n['stub'])      # 짧은 기둥은 되도록 두 줄: ㅗㅜ가 ㅡ로 보이지 않게
            if s.neck and t and hv and hv in 'ㅜㅠ' and not under: c+=s.neck*max(0,2-n['stub'])
            if s.TH==1:
                if e=='ㅎ' and n['l']<s.soft: c+=3
                if t and last(t)=='ㅎ' and n['t']<s.soft: c+=2
                if e=='ㅂ' and n['l']%2==0 and n['l']>4: c+=.1
                if n['mt']==0 and e not in 'ㅂㅃㅅㅆㅊㅎ': c+=2      # 첫 가로획 위에 어깨가 앉을 한 줄
            return c
        C=cost(n)
        while True:
            best=None
            for i in n:
                if n[i]<=mn[i]: continue
                for j in n:
                    if i==j: continue
                    q=dict(n); q[i]-=1; q[j]+=1; c=cost(q)
                    if c<C-1e-9 and (best is None or c<best[0]): best=(c,q)
            if best is None: break
            C,n=best
        y=s.H-n['mt']; r=dict(a=a,m=m,z=z,hv=hv,vv=vv,under=under,c1=y); y-=n['l']; r['c0']=y
        if hv:
            y-=n['stub'] if hv in 'ㅗㅛ' else n['g']; r['b1']=y; y-=m; r['b0']=y
            if hv in 'ㅜㅠ': y-=n['stub']; r['u0']=y
        if t: y-=n['g2']; r['f1']=y; r['f0']=y-n['t']
        r['o']=o; return r
    def mins(s,l,hv,t,a,m,z,under):
        e=last(l); d={'mt':0,'l':s.hmin(l,a),'mb':0}
        if hv in('ㅗ','ㅛ'): d['stub']=2 if hv=='ㅛ' and e in 'ㅅㅈㅊ' else 1
        elif hv=='ㅡ': d['g']=1
        elif hv: d['g']=1; d['stub']=(1+m+1 if not t else 1+m) if under else max(1,m//2)
        if t: d['t']=s.hmin(t,z); d['g2']=1 if not hv or hv in 'ㅗㅛㅡ' or under or (s.TH>1 and last(t) in 'ㅊㅎ') else 0
        return d
    # ───── 칸(너비) 나누기
    def cols(s,l,v,t,r):
        o=r['o']; vv=r['vv']; W=s.W; e=last(l); b=min(q for q in(r['a'],r['m'],r['z']) if q); cap=min(s.TV,max(b+(2 if s.TH>1 else 1),2))
        if not vv:
            x0,x1=rd(o['cx0']),rd(o['cx1'])
            if (x1-x0)%2!=W%2 and l not in DBL: x1+=1 if x1<W-x0 else -1
            tc=cap
            while tc>1 and s.wmin(l,tc)>x1-x0: tc-=1
            q=dict(tv=cap,tc=tc,x0=x0,x1=x1,hx1=W)
        else:
            two=vv in 'ㅐㅒㅔㅖ'; right=vv in 'ㅏㅑ'; inn=vv in 'ㅓㅕㅔㅖ'; free=inn and not r['under']; best=None
            for tv,tc in product(range(cap,0,-1),repeat=2):
                if tc>tv or tv-tc>1 or (s.TH==1 and tv<s.tvmin) : continue
                arm=max(2 if s.TH==1 else 3,rd(o['arm']-(o['into']*.38 if inn else 0))) if right or inn else 0
                if s.TH>1 and arm>4: arm=4
                br=(s.rail if s.rail and l not in DBL else max(1,min(rd(o['s2']-o['s1']-o['tv']),2 if tv>=3 else 1))) if two else 0
                xe=W if right else W-(1 if not two and s.W-o['xe']>.45 else 0)
                for sq in range(3):     # 자리가 모자라면 여백, 다리, 팔을 차례로 줄인다
                    s2=xe-tv-(arm if right else 0); s1=s2-br-tv if two else s2
                    into=s.into(l,r,o,vv,arm) if free else 0
                    gp=max(1,min(2,rd(s1-o['cx1']))) if not free and not(s.rail and two and l in DBL) else 1
                    lim=s1-(arm if free else 0)-gp+into
                    x0=min(max(s.pad if first(l) in 'ㄴㄷㄹㅁㅂㅌ' else 0,rd(o['cx0'])),2)
                    if lim-x0>=s.wmin(l,tc): break
                    if sq==0: xe=W
                    elif sq==1: arm=max(1 if s.TH==1 else 2,arm-1) if arm else 0; 
                if sq==2 and lim-x0<s.wmin(l,tc): x0=-1 if s.rail and l in 'ㅃㅆㅉ' else 0      # 된소리는 왼쪽 여백까지 쓴다
                if lim-x0<s.wmin(l,tc): continue
                q=(tv+tc)*10+(tc==tv)*2
                if best is None or q>best[0]: best=(q,dict(tv=tv,tc=tc,x0=x0,x1=min(lim,max(x0+s.wmin(l,tc),rd(o['cx1'])+(1 if free else 0))) if not free else lim,s1=s1,s2=s2,arm=arm,xe=xe,two=two,hx1=s1-1,into=into))
            if best is None: raise ValueError(l+v+t)
            q=best[1]
            if s.rail and l=='ㅃ' and q['tc']==2:      # 세 기둥의 사이가 같도록 폭을 짝수로
                e=q['x1']; w=min(10,e+1); q.update(x0=e-w)
        if t:
            x0=max(s.pad if first(t) in 'ㄴㄷㄹㅁㅂㅌ' else 0,rd(o['fx0'])); x1=min(W,rd(o['fx1']))
            if vv and t!='': x1=max(x1,q['s2']+q['tv']) if last(t) in 'ㄱㄴㅁㅂㅇㄹㅋㅌㅍㄷ' else x1
            if not vv and (x1-x0)%2!=W%2 and t not in DBL: x1+=1 if x1<W-x0 else -1
            tf=min(q['tv'],max(2,r['z']+1) if s.TH>1 else 2)
            while s.wmin(t,tf)>x1-x0:
                if x1<W and vv: x1+=1
                elif x0>0: x0-=1
                elif tf>1: tf-=1
                else: raise ValueError('받침 '+l+v+t)
            q.update(fx0=x0,fx1=x1,tf=tf)
        return q
    def win(s,l,r):
        """ㅓ 곁줄기가 파고들 수 있는 높이"""
        j=last(l); a=r['a']; y0,y1=r['c0'],r['c1']; h=y1-y0
        if j=='ㄴ': return y0+a+1,y1
        if j=='ㄷ': return y0+a+1,y1-a-1
        if j in 'ㄹㅌ': return y0+a+1,s.mid3(y0,y1,a)-1
        if j=='ㅅ': return y0+rd(h*.45),y1
        if j in 'ㅈㅊ': return y0+rd(h*.4),y1-a-1-(s.tick(a) if j=='ㅊ' else 0)
        if j=='ㅍ': return y0+a+1,y1-a-1
    def into(s,l,r,o,vv,arm):
        w=s.win(l,r); ha=r['a']; n=2 if vv in 'ㅕㅖ' else 1
        if r['hv'] or not w or w[1]-w[0]<ha*n+(1 if n==2 else 0): return 0
        return max(0,min(arm-1 if s.TH==1 else arm,rd(INTO.get(last(l),0)*s.W/100*(.75 if vv in 'ㅔㅖ' else 1))))
    # ───── 그리기
    @lru_cache(None)
    def syl(s,l,v,t):
        r=s.rows(l,v,t); q=s.cols(l,v,t,r); B=(q['x0'],r['c0'],q['x1'],r['c1'])
        ty='RT' if t and not r['hv'] else 'R' if not r['hv'] else 'B'
        p=s.jamo(l,B,q['tc'],r['a'],ty)
        if r['hv']: p=p|s.beam(l,t,r,q,B)
        if r['vv']: p=p|s.stem(l,v,t,r,q,B)
        if t: p=p|s.jamo(t,(q['fx0'],r['f0'],q['fx1'],r['f1']),q['tf'],r['z'],'T')
        return frozenset(p)
    def beam(s,l,t,r,q,B):
        hv,m=r['hv'],r['m']; x1=q['hx1']; b0,b1=r['b0'],r['b1']; p=R(s.pad,b0,x1,b1)
        if hv=='ㅡ': return p
        tv=min(q['tv'],q['tc']+1,m+2) if s.TH>1 else s.BAR
        one=s.TH>1 and (r['c0']-b1 if hv in 'ㅗㅛ' else b0-r['u0'])<2 and not r['under'] and not(hv in 'ㅗㅛ' and last(l) in 'ㄱㅋㅅㅈㅊ')      # 한 줄뿐이면 옆으로 두 칸 넓혀 무게를 지킨다
        if hv in 'ㅗㅜ':
            if (x1-tv)%2 and s.TH>1 and tv>2 and not r['vv']: tv-=1
            if one: tv+=2
            mid=(B[0]+B[2])/2 if r['vv'] else x1/2; xs=[rd(mid-tv/2-.01)]
            if hv=='ㅗ' and l in 'ㄱㅋ': xs=[rd((B[0]+B[2]-q['tc'])/2-tv/2-.01)]
            if r['under']: xs=[max(1,rd((q['s1']-q['arm']-1)/2-tv/2-.01))]
        elif hv=='ㅛ' and l in 'ㄱㅋ':                     # 두 기둥 모두 ㄱ 안으로
            a,e=B[0],B[2]-q['tc']-1; tv=min(tv,max(1,(e-a-2)//2)); xs=[a+max(0,rd((e-a)*.3-tv/2)),min(e-tv,a+rd((e-a)*.78-tv/2))]
        else: a=rd(x1*.315-tv/2); xs=[a,x1-a-tv]
        if hv=='ㅛ' and l=='ㄲ' and s.TH==1: m,n=s.split(l,B,q['tc'],'B'); xs=[B[0]+max(0,(m-2-B[0]-tv)//2),n+max(0,(x1-2-n-tv)//2)-(0)]
        up=[s.reach(l,r,q,B,x,tv) for x in xs] if hv in 'ㅗㅛ' else []
        if len(up)==2 and (l=='ㄲ' or last(l) in 'ㅅㅈㅊ') and s.TH>1: up=[min(up)]*2            # 두 기둥의 키를 맞춘다
        for i,x in enumerate(xs):
            if up: p|=R(x,b1,x+tv,up[i])
            else: p|=R(x,s.drop(t,r,q,x,tv),x+tv,b0)
        return p
    def reach(s,l,r,q,B,x,tv):
        x0,c0,x1,c1=B; a=r['a']; j=last(l); b1=r['b1']; g=1
        if l=='ㄲ':
            m,n=s.split(l,B,q['tc'],'B')
            if (x>=m+1+(s.rail>0) and x+tv<=x1-q['tc']-1) or (s.TH==1 and x+tv<m-q['tc']): return max(c0+1,min(c0+rd((c1-c0)*.45),c1-a-2))
            return max(b1+1,c0-1)
        if j in 'ㄱㅋ':
            if x+tv>x1-q['tc']-1: return max(b1+1,c0-1)
            ceil=c1-a if j=='ㄱ' else s.kmid(c0,c1,a); return max(b1+1,min(ceil-2 if ceil-b1>3 else ceil-1,b1+rd((ceil-b1)*.62)))
        if l in 'ㅆㅉ': return c0+1
        if j in 'ㅅㅈㅊ':
            y=c0-1; box=s.jamo(l,B,q['tc'],a,'B')
            while y<c1 and not any((i,y+1) in box for i in range(x-1,x+tv+1)) and y<c0+max(1,a//2): y+=1
            if s.TH>1 and y==c0-1 and not any((i,c0) in box for i in range(x,x+tv)): y=c0      # 다리 사이가 좁아도 기둥은 다리 끝 높이까지 올린다
            return max(b1+1,y)
        return c0
    def drop(s,t,r,q,x,tv):
        if not t: return r['u0']
        f1=r['f1']
        if r['under'] or s.neck and t in DBL and r['b0']-f1>1: return f1+1      # 겹받침 위에서는 어느 쪽에도 닿지 않게 띄운다
        j=t if t not in DBL else DBL[t][0] if x+tv/2<(q['fx0']+q['fx1'])/2 else DBL[t][1]
        if j in 'ㄴ' : return f1-max(0,min(1+(s.TH>1),r['f1']-r['f0']-r['z']-2))
        return f1
    def stem(s,l,v,t,r,q,B):
        vv,tv=r['vv'],q['tv']; y0=0; y1=s.H; s1,s2,arm=q['s1'],q['s2'],q['arm']; ha=min(r['a'],tv)
        if t: y0=r['f1']+1
        if t=='ㄴ' and q['fx1']>=s2 : y0=r['f0']+r['z']+1+max(0,rd((r['f1']-r['f0']-r['z'])*.3))
        p=R(s2,y0,s2+tv,y1); i=1 if q['two'] and not t and s.TH>1 else 0
        ti=tv-1 if q['two'] and tv>1 and not s.rail else tv      # ㅐㅔ의 안쪽 기둥은 한 칸 가늘게 세워 두 기둥 사이를 튼다
        if q['two']: p|=R(s1,y0+(i if not s.rail else 0 if t else 2),s1+ti,y1-(1 if s.rail or not t and s.TH>1 else 0))      # 안쪽 기둥은 위아래로 조금 짧다
        if vv=='ㅣ': return p
        for y in s.arms(l,r,q,B,y0,y1,ha):
            if vv in 'ㅏㅑ': p|=R(s2+tv,y,q['xe'],y+ha)
            elif vv in 'ㅐㅒ': p|=R(s1+ti,y,s2,y+ha)
            else: p|=R(s1-arm,y,s1,y+ha)
        return p
    def arms(s,l,r,q,B,y0,y1,ha):
        vv=r['vv']; one=vv in 'ㅏㅐㅓㅔ'; C=(B[1]+B[3])/2; m=(y0+y1)/2; h=y1-y0
        if r['under']: return [r['b0']-1-ha]
        if r['hv']: m=C if 'f1' not in r else C*.55+m*.45
        elif vv in 'ㅓㅕㅔㅖ': m=m*.45+C*.55
        d=0 if one else max(h*.14,ha/2+(.5 if s.TH==1 else max(1,ha*.3)))
        lo,hi=y0,y1
        if q['into']: lo,hi=s.win(l,r)
        if one: return [min(max(rd(m-ha/2),lo),hi-ha)]
        a=rd(m+d-ha/2); b=rd(m-d-ha/2); a=min(a,hi-ha); b=max(b,lo)
        if a-b<ha+1: a=min(hi-ha,b+ha+1); b=a-ha-1
        return [a,b]
    # ───── 닿자
    def mid3(s,y0,y1,b): return y0+b+(y1-y0-3*b)//2                 # ㄹㅌ 가운데 줄의 바닥
    def kmid(s,y0,y1,b): return y1-b-max(1,(y1-y0-2*b)//2)-b+(0)     # ㅋ 가운데 줄의 바닥
    def cc(s,t,b): return min(s.corner,max(1,min(t,b))) if s.TH>1 else 1
    def split(s,j,B,t,pos):
        x0,y0,x1,y1=B; a,c=DBL[j]; w=x1-x0; g=1
        if j=='ㄲ' and pos=='B': m=x0+max(s.wmin(a,t),rd(w*.45)-g); return m,m+g+(1 if s.TH==1 and w>=12 else 0)
        wa,wc=s.wmin(a,t),s.wmin(c,t); left=w-g-wa-wc
        if s.rail and a==c and left%2: g+=1; left-=1      # 같은 닿자 둘은 폭도 같게
        heavy=lambda k:1.35 if k in 'ㅁㅂㅇㅎㅍㅅㅈㅊ' else 1
        e=rd(left*heavy(a)/(heavy(a)+heavy(c))); return x0+wa+e,x0+wa+e+g
    def jamo(s,j,B,t,b,pos):
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0; c=s.cc(t,b)
        if j in DBL:
            if j=='ㅃ' and (w<s.wmin('ㅂ',t)*2+2 or s.TH>1): return s.jamo('ㅂ',B,t,b,pos)|s.midpole(x0,x1,y0,y1,t,b)
            if j in 'ㅆㅉ': return s.ss(j,B,t,b)
            m,n=s.split(j,B,t,pos); a,d=DBL[j]; ya=y0+(1 if j=='ㄲ' and pos=='R' else 0)
            return s.jamo(a,(x0,ya,m,y1),t,b,pos+'2')|s.jamo(d,(n,y0,x1,y1),t,b,pos+'2')
        if j=='ㄱ': return s.gi(B,t,b,pos)[0]
        if j=='ㅋ':
            p,X=s.gi(B,t,b,pos); m=s.kmid(y0,y1,b); return p.union(*[R(x0,y,max(X(y)+1,x0+1),y+1) for y in range(m,m+b)])
        if j=='ㄴ': return chip(R(x0,y0,x0+t,y1)|R(x0,y0,x1,y0+b),*B,c,['bl'])
        if j in 'ㄷㅌ':
            i=1 if pos!='T' and w>t+3 else 0; p=chip(R(x0,y0,x0+t,y1)|R(x0,y0,x1,y0+b)|R(x0,y1-b,x1-i,y1),*B,c,['bl'] if s.TH==1 else ['bl','tl'])
            if j=='ㅌ': m=s.mid3(y0,y1,b); p|=R(x0+t,m,x1-i,m+b)
            return p
        if j=='ㄹ':
            m=s.mid3(y0,y1,b); p=chip(R(x0,y1-b,x1,y1)|R(x1-t,m,x1,y1),x0,m,x1,y1,c,['tr'])
            return p|R(x0,m,x1,m+b)|chip(R(x0,y0,x0+t,m+b)|R(x0,y0,x1,y0+b),x0,y0,x1,m+b,c,['bl'])
        if j=='ㅁ': return R(*B)-R(x0+t,y0+b,x1-t,y1-b)
        if j=='ㅂ':
            m=y0+b+max(1,(h-2*b)//2 if s.TH>1 else (h-2*b)//2); return chip(R(x0,y0,x0+t,y1)|R(x1-t,y0,x1,y1)|R(x0,y0,x1,y0+b)|R(x0,m,x1,m+b),*B,c,['bl','br'])
        if j=='ㅇ': return s.o(B,t,b)
        cap=(w-t-1)//2 if s.TH>1 and pos=='B' else 0      # 보 위의 ㅅㅈ은 다리 사이에 ㅗ 기둥이 들어갈 만큼 벌린다
        if j=='ㅅ': return s.legs(x0,y0,x1,y1,x0+w*.5+(.5 if s.TH>1 else 0),min(.4,.2+.16*h/w),t,b,0,cap)
        if j=='ㅈ': return R(x0,y1-b,x1,y1)|s.legs(x0,y0,x1,y1-b,x0+w*.5+(.5 if s.TH>1 else 0),min(.34,.1+.18*h/w),t,b,0,cap)
        if j in 'ㅊㅎ':
            k=s.tick(b); q=max(t,2); q+=(w-q)%2; q+=2 if k<b and s.TH>1 and w>=q+6 else 0; p=R(x0+(w-q)//2,y1-k,x0+(w-q)//2+q,y1); y1-=k
            if j=='ㅊ': return p|s.jamo('ㅈ',(x0,y0,x1,y1),t,b,pos)
            g=1 if h-k-b-2*s.ring(b)>s.g(b) else 0; i=1 if w>=2*t+3 else 0
            return p|R(x0,y1-b,x1,y1)|s.o((x0+i,y0,x1-i,y1-b-g),t,s.ring(b))
        if j=='ㅍ':
            o=max(1,min(rd(w*.2),(w-2*t-2)//2)); return R(x0,y0,x1,y0+b)|R(x0,y1-b,x1,y1)|R(x0+o,y0,x0+o+t,y1)|R(x1-o-t,y0,x1-o,y1)
    def midpole(s,x0,x1,y0,y1,t,b):
        if s.rail and x1-x0==9: m=x0+4; return R(m,y0,m+1,y1)|{(m+1,y) for y in range(y0,y1-1) if s.off(y+1)>s.off(y)}      # 자리가 홀수 칸이면 가운데 기둥만 가늘게, 계단에서 끊기지 않게
        q=t if (x1-x0-t)%2==0 else t-1 if t>2 else t+1; q=min(q,x1-x0-2*t-2); a=x0+(x1-x0-q)//2; return R(a,y0,a+q,y1)
    def gi(s,B,t,b,pos):
        """ㄱ: 가형에서는 다리가 왼쪽으로 흐른다"""
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0; k={'R':.78,'RT':.72,'R2':.6,'RT2':.5}.get(pos,0); n=h-b; dx=rd((w-t)*k); dx=min(dx,n)
        kn=max(1,rd(n*.36)) if dx else n                             # 곧게 내려오는 줄 수
        if dx and (n-kn)<dx: kn=max(0,n-dx)
        def X(y):
            i=y1-b-1-y
            if i<kn or not dx: return x1-t
            return x1-t-rd(dx*(i-kn+1)/(n-kn))
        p=R(x0,y1-b,x1,y1)
        for y in range(y0,y1-b): p|=R(X(y),y,X(y)+t,y+1)
        return chip(p,*B,s.cc(t,b),['tr']),X
    def o(s,B,t,b):
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0; t=min(t,(w-1)//2); p=R(*B)-R(x0+t,y0+b,x1-t,y1-b); iw,ih=w-2*t,h-2*b
        if s.TH==1: co=2 if h>=6 and w>=2*t+3 else 1
        else: co=min(rd(min(w,h)*.3),5)
        chip(p,*B,co,['tl','tr','bl','br']); ci=max(0,co-(1 if s.TH==1 else rd((t+b)*.42)))
        ci=min(ci,(min(iw,ih)-1)//2 if min(iw,ih)>3 or s.TH==1 else 0)
        I=R(x0+t,y0+b,x1-t,y1-b); return p|(I-chip(set(I),x0+t,y0+b,x1-t,y1-b,ci,['tl','tr','bl','br']))
    def legs(s,x0,y0,x1,y1,ax,k,t,b,tf=0,cap=0):
        """왼 삐침은 끝까지, 오른 내림은 중간에서 갈라진다. 줄마다 잇달아 옮겨 계단 빗금을 만든다. cap은 발의 너비 한도"""
        h=y1-y0; w=x1-x0; p=set(); nm=lambda a:max(t,rd((t**s.NORM+(b*a)**s.NORM)**(1/s.NORM)))
        top=rd(ax-t/2-.01); n=max(1,h-1); e=min(nm((top-x0)/n),max(t,cap or (w-s.g(b))//2)); L=[]
        for i in range(h):
            x=x0+rd((top-x0)*(1-i/n)); L.append(x); p|=R(x,y1-1-i,x+(e if i else t),y1-i)
        kb=min(h-2,max(1 if h>3 else 0,rd(h*k))); m=h-1-kb; f=tf or t
        for _ in range(3): a=L[kb]+(e-f)/2; f=min(nm((x1-f-a)/m) if not tf else max(tf,rd((x1-f-a)/m)),max(tf or t,min(cap,w-s.g(b)-e) if cap else w-s.g(b)-e))
        for i in range(kb,h): x=rd(a+(x1-f-a)*(i-kb)/m); p|=R(x,y1-1-i,x+f,y1-i)
        return p
    def ss(s,j,B,t,b):
        x0,y0,x1,y1=B; p=set(); w=x1-x0
        if j=='ㅉ': p=R(x0,y1-b,x1,y1); y1-=b
        ov=1 if s.TH==1 and w<2*(2*t+1) else t//2 if s.TH>1 else 0
        if s.part: t=min(t,max(2,(w-1)//2-s.part)); ov=-(w>=4*t+5)      # 두 ㅅ 사이를 한 칸 트고, 좁으면 다리를 가늘게
        wa=(w+ov)//2; wc=w+ov-wa; k=.34 if j=='ㅆ' else .2
        q=t
        while q>1 and 2*q+1>wa: q-=1
        tf=1 if s.TH==1 and wa<=5 else 0                             # 좁으면 오른 내림을 한 칸으로
        return p|s.legs(x0,y0,x0+wa,y1,x0+wa*.58,k,q,b,tf)|s.legs(x1-wc,y0,x1,y1,x1-wc+wc*.55,k,q,b,tf)
    def alone(s,j):
        """낱자"""
        W,H=s.W,s.H
        if j not in JUNG:
            w=rd(W*.82); h=rd(H*(.74 if last(j) not in 'ㅊㅎ' else .84)); w+=(W-w)%2 if j not in DBL else 0; b=s.TH; t=s.TV
            while b>1 and s.hmin(j,b)>h: b-=1
            while t>1 and s.wmin(j,t)>w: t-=1
            x0=(W-w)//2; y0=(H-h)//2; return frozenset(s.jamo(j,(x0,y0,x0+w,y0+h),t,b,'A'))
        r=dict(s.rows('ㅇ',j,'')); q=s.cols('ㅇ',j,'',r); 
        if r['hv'] in('ㅗ','ㅛ') and not r['vv']: r['c0']=r['b1']+rd(H*.3)
        B=(q['x0'],r['c0'],q['x1'],r['c1']); p=(s.beam('ㅇ','',r,q,B) if r['hv'] else set())|(s.stem('ㅇ',j,'',r,q,B) if r['vv'] else set())
        xs=[x for x,_ in p]; ys=[y for _,y in p]; dx=(W-1-max(xs)-min(xs))//2; dy=(H-1-max(ys)-min(ys))//2 if not r['vv'] else 0
        return frozenset((x+dx,y+dy) for x,y in p)
class Ink(frozenset):
    """칸 집합. leg는 ㅅㅈㅊ 다리의 칸(어깨를 달지 않는다)"""
    leg=frozenset()
class Slant(Cells):
    """기울여 쓰는 벌. 두 줄에 한 칸씩 오른쪽으로 밀린다. 빗금은 기울인 뒤의 모습으로 계단을 짜고, 돌려줄 때는 기울이기 전 칸으로 되돌린다"""
    lean=2; base=7             # lean줄마다 한 칸, base줄을 축으로
    tails={'R':.42,'RT':.3,'R2':.34,'RT2':.24}; apex=.4
    def rows(s,l,v,t):
        s.wide=1 if s.TH==1 and not t and v in 'ㅗㅛㅡㅜㅠ' else 0      # 1.0: 받침 없는 ㅗㅛㅡ(0.900부터 ㅜㅠ도)의 보는 두 줄. 그 스 고 주가 가장 옅던 것을 붓의 눌림처럼 받친다
        return super().rows(l,v,t)
    def off(s,y): return (y-s.base)//s.lean
    def real(s,y): return (y-s.base-(s.lean-1)/2)/s.lean
    def slope(s,xs,ys,t):
        """기울인 공간의 줄마다 (왼쪽 끝, 너비). 이웃 줄과 적어도 한 칸은 겹치게 늘인다"""
        o=[]
        for i,(x,y) in enumerate(zip(xs,ys)):
            X=rd(x+s.real(y)); w=t
            if o:
                a,b=o[-1]
                if X+w<=a: w=a+1-X            # 왼쪽으로 크게 건너뛰면 오른쪽을 늘인다
                elif X>=a+b: w+=X-(a+b-1); X=a+b-1
            o.append((X,w))
        return [(X-s.off(y),w) for (X,w),y in zip(o,ys)]
    def gi(s,B,t,b,pos):
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0; k=s.tails.get(pos,0); n=h-b; dx=(w-t)*k; kn=max(1,rd(n*.36)) if dx else n; ys=list(range(y1-b-1,y0-1,-1)); L={}
        if dx:
            xs=[x1-t-(0 if i<kn else dx*(i-kn+1)/(n-kn)) for i in range(n)]
            for (X,W),y in zip(s.slope(xs,ys,t),ys): L[y]=(X,W)
            L[ys[0]]=(min(L[ys[0]][0],x1-t),x1-min(L[ys[0]][0],x1-t))
        else: L={y:(x1-t,t) for y in ys}
        p=R(x0,y1-b,x1,y1)
        for y,(X,W) in L.items(): p|=R(X,y,min(X+W,x1),y+1)
        return chip(p,*B,s.cc(t,b),['tr']) if s.TH>1 else p-{(x1-1,y1-1)}|{(x1-1,y1-1)},lambda y:L.get(y,(x1-t,t))[0]
    def reach(s,l,r,q,B,x,tv):
        return max(r['b1']+1,B[1]) if l in 'ㅆㅉ' and s.TH==1 else super().reach(l,r,q,B,x,tv)      # 기둥은 두 ㅅ의 발 아래에서 멎는다
    def ss(s,j,B,t,b):
        """ㅆㅉ: 두 ㅅ을 같은 너비로 짜고 안쪽 발 사이를 한 칸 넘게 비운다"""
        x0,y0,x1,y1=B; w=x1-x0
        if s.TH>1 or w<10: return super().ss(j,B,t,b)
        if w<13:
            p=super().ss(j,B,t,b); r=sorted(x for x,y in p if y==y0); c=[x for x in r if x-1 in r and x+1 in r]      # 세 칸으로 이은 가운데 발은 한 칸을 비워 가른다
            return p-{(c[0],y0)} if len(c)==1 else p
        p=set(); wa=(w-1)//2
        if j=='ㅉ': p=R(x0,y1-b,x1,y1); y1-=b
        k=.34 if j=='ㅆ' else .2
        return p|s.legs(x0,y0,x0+wa,y1,0,k,t,b)|s.legs(x1-wa,y0,x1,y1,0,k,t,b)
    def legs(s,x0,y0,x1,y1,ax,k,t,b,tf=0,cap=0):
        h=y1-y0; w=x1-x0; p=set(); top=x0+(w-t)*s.apex; n=max(1,h-1); ys=[y1-1-i for i in range(h)]
        L=s.slope([x0+(top-x0)*(1-i/n) for i in range(h)],ys,t)
        for (X,W),y in zip(L,ys): p|=R(max(X,x0-1),y,X+W,y+1)
        kb=min(h-2,max(1 if h>3 else 0,rd(h*k)+s._thin)); f=tf or t; m=h-1-kb; a=L[kb][0]+max(0,L[kb][1]-f)/2
        for (X,W),y in zip(s.slope([a+(x1-f-a)*i/m for i in range(m+1)],ys[kb:],f),ys[kb:]): p|=R(X,y,min(X+W,x1+1),y+1)
        if isinstance(s._leg,set): s._leg|=p
        return p
    def jamo(s,j,B,t,b,pos):
        x0,y0,x1,y1=B
        if j in 'ㄲㄸ' and s._wide and pos in('R','RT','B'):      # 가로줄기가 기운 뒤에도 남도록 두 낱자에 같은 너비를 준다
            w=s._wide; c=DBL[j][0]; f=s.jamo if j=='ㄲ' else s.dig; p=f(c,(x0,y0+(1 if j=='ㄲ' and pos=='R' else 0),x1-w-1,y1),t,b,pos+'2')|f(c,(x1-w,y0,x1,y1),t,b,pos+'2')
            s._leg|=p; return p
        if j=='ㅊ' and s.TH==1 and y1-y0>=6:      # 꼭지를 두 줄로 세우고 몸을 한 줄 내린다(ㅈ과 가른다)
            w=x1-x0; q=2+(w%2); a=x0+(w-q)//2; return R(a,y1-2,a+q,y1)|s.jamo('ㅈ',(x0,y0,x1,y1-2),t,b,pos)
        p=super().jamo(j,B,t,b,pos)
        if j=='ㅇ' and pos[0]=='T' and s.TH==1:      # 기울면서 뾰족해지는 오른쪽 위와 왼쪽 아래를 한 칸씩 더 깎는다(ㅁ과 가른다)
            for y,f in ((y1-1,max),(y0,min)): p=p-{(f(x for x,v in p if v==y),y)}
        if j in 'ㄲㄸ' and pos in('R','RT') and isinstance(s._leg,set): s._leg|=p      # 나란한 두 가로줄기에 어깨를 달면 톱니가 된다
        return p|{(x1-1,y1-1)} if j=='ㄹ' and s.TH==1 else p
    def dig(s,j,B,t,b,pos):
        """쌍디귿의 ㄷ 하나. 왼쪽 아래 모서리를 깎지 않아 바닥이 네 칸으로 남는다"""
        x0,y0,x1,y1=B; return R(x0,y0,x0+t,y1)|R(x0,y0,x1,y0+b)|R(x0,y1-b,x1,y1)
    _wide=0; _thin=False; _leg=frozenset()
    def split(s,j,B,t,pos):
        if j in 'ㄲㄸ' and s._wide and pos=='B': return B[0]+s._wide,B[2]-s._wide
        return super().split(j,B,t,pos)
    def cols(s,l,v,t,r):
        q=super().cols(l,v,t,r); vv=r['vv']; s._wide=0
        if s.TH>1: return q
        if t=='ㅆ' and q['fx1']-q['fx0']==12 and q['fx1']<s.W: q['fx1']+=1      # 두 ㅅ 사이에 빈 칸이 들 만큼
        if not vv: return q
        two=q['two']
        if l in 'ㄲㄸ' and vv!='ㅣ':
            if l=='ㄲ': w=4 if two or r['hv'] else 5; e=q['x1']; x0=e-5-w      # 첫 ㄱ은 네 칸, 둘째는 자리가 되면 다섯 칸
            else: w=4; e=q['x1'] if r['hv'] else min(9,q['s1']-1); x0=max(-1,e-9)      # ㅓㅔ의 곁줄기는 둘째 ㄷ의 열린 쪽으로 들어간다
            if l=='ㄸ' and e-x0<9: w=(e-x0-1)//2
            s._wide=w; q.update(x0=x0,x1=e)
        if l=='ㄹ' and vv in 'ㅏㅑㅣ' and q['s2']-q['x1']<2: q['x1']-=1      # 기둥과 두 칸 띄워 ㅔ로 보이지 않게
        if s.far(l,v):      # ㅔ ㅕ ㅖ: 기둥을 한 칸 물리고 그만큼 곁줄기를 늘인다(ㅐ ㅓ와 가른다)
            if t and q['fx1']>=q['s2']+q['tv']: q['fx1']+=1
            for k in('s1','s2'):
                if q.get(k) is not None: q[k]+=1
            q['arm']+=1
        return q
    def far(s,l,v): return s.TH==1 and (v=='ㅕ' or v in 'ㅔㅖ' and l not in DBL)
    def win(s,l,r):
        w=super().win(l,r); return (w[0],w[1]-1) if w and last(l)=='ㅊ' and s.TH==1 and r['c1']-r['c0']>=6 else w
    def stem(s,l,v,t,r,q,B):
        """ㅐㅔ의 안쪽 기둥은 한 칸, 두 기둥 사이는 두 칸. 계단이 꺾이는 줄에서만 한 칸 겹쳐 잇는다"""
        p=super().stem(l,v,t,r,q,B)
        if s.TH==1 and r['vv'] in 'ㅏㅑ' and not r['hv'] and l in 'ㄲㄸㅃㅆㅉ':      # 너비가 한 칸 늘어난 만큼 한 칸짜리 곁줄기를 두 칸으로 뻗는다(빠와 삐를 가른다)
            m=max(a for a,_ in p)
            if m-q['s2']<=s.TV: p|={(m+1,y) for a,y in p if a==m}
        if not q['two'] or s.TH>1: return p
        x=q['s1']; ys={y for a,y in p if a==x}; e={y for a,y in p if a==x+2}      # e: 곁줄기가 지나는 줄
        return {(a,y) for a,y in p if a!=x+1 or y in e or (y+1 in ys and s.off(y)!=s.off(y+1))}
    @lru_cache(None)
    def syl(s,l,v,t):
        s._leg=set(); s._wide=0; s._thin=CV.get(v,v)[-1] in 'ㅐㅒㅔㅖ' and not t and l in 'ㅅㅈㅊ' and v not in 'ㅙㅞ'
        p=Ink(Cells.syl.__wrapped__(s,l,v,t)); p.leg=frozenset(s._leg); s._wide=0; s._thin=False; return p
    @lru_cache(None)
    def side(s,l,v,t):
        """(오른쪽으로 옮길 칸, 글자 너비). 세로 모음 왼쪽의 된소리와 두 기둥으로 끝나는 글자는 한 칸 넓다"""
        vv=CV.get(v,v); d=int(l in 'ㄲㄸㅃㅆㅉ' and vv[0] not in 'ㅗㅛㅜㅠㅡ'); return d,16+d+s.far(l,v)+(vv[-1] in 'ㅐㅒㅔㅖ' or (l=='ㅃ' and vv in 'ㅏㅑ'))      # 빠의 곁줄기는 가장 오른쪽에 있어 한 칸 더
    foot=False     # 긴 기둥 발끝의 꼬리(한글만)
    shy=False      # 로마자: 오른쪽 기둥에 바짝 선 획에는 어깨를 붙이지 않는다(속공간에 점이 박힌다)
    def serif(s,c):
        """가로획 오른쪽 끝에 어깨 한 칸, 긴 기둥 머리 왼쪽에 부리 한 칸. 기울인 뒤에 획과 맞닿는 자리를 고른다"""
        leg=getattr(c,'leg',()); c=set(c); add=set(); e=lambda *q:all(p not in c for p in q)
        for x,y in c:
            if (x+1,y) not in c and (x+1,y-1) not in c and (x,y) not in leg:
                n=1
                while (x-n,y) in c: n+=1
                stem=any((x-i,y+1) in c and (x-i,y-1) in c for i in range(n)); X=x+s.off(y)-s.off(y+1)
                if y+1<s.H and not(s.shy and {(x+2,y),(x+3,y)}&c) and n>=(6 if stem else 4) and e(*[(X+i,y+k) for i in(-1,0,1) for k in(1,2)]): add.add((X,y+1))
            if (x+1,y) in c and (x+2,y) not in c and all((x+i,y-k) in c for i in(0,1) for k in range(1,6)) and e((x-1,y),(x-2,y),(x,y+1),(x+1,y+1),(x-1,y+1),(x-2,y+1),(x-1,y-1),(x-2,y-1)): add.add((x-1,y))
            if s.foot and (x+1,y) in c and (x-1,y) not in c and (x+2,y) not in c and x+2<s.W and all((x+i,y+k) in c for i in(0,1) for k in range(1,7)) and e((x,y-1),(x+1,y-1),(x+2,y-1),(x+3,y-1),(x+2,y+1),(x+3,y),(x+4,y),(x+3,y+1),(x+2,y-2),(x+3,y-2)): add.add((x+2,y))      # 1.0(1.000): 긴 기둥의 발끝을 오른쪽으로 한 칸 흘려 펜이 빠져나가는 꼴로
        return c|add
    def shear(s,p): return {(x+s.off(y),y) for x,y in p}
class Arcade(Cells):
    """오락실체. 빗살이 점 세 줄로 굵어, 좁은 자리에서는 굵기보다 낱자의 꼴을 먼저 지킨다"""
    def rows(s,l,v,t):
        s.wide=1 if not t and v in 'ㅗㅛㅡㅜㅠ' else 0      # 1.0(0.900): ㅜㅠ도. 아래로 갈수록 점이 작아지므로 받침 없는 ㅗㅛㅡ의 밑줄은 네 줄
        r=super().rows(l,v,t)
        if t in('ㅅ','ㅈ','ㅊ') and r['hv'] and not r['vv']:      # 납작한 ㅅㅈㅊ받침은 보 밑 빈 줄을 하나만 남기고 키를 얻는다
            lo=r['u0'] if r['hv'] in 'ㅜㅠ' else r['b0']
            if lo-r['f1']>1: r=dict(r,f1=lo-1)
        return r
    def legs(s,x0,y0,x1,y1,ax,k,t,b,tf=0,cap=0):
        h,w=y1-y0,x1-x0
        if not s.flat or h<4 or w<2*h: return super().legs(x0,y0,x1,y1,ax,k,t,b,tf,cap)
        p=set(); a=rd((w-5)/2)      # 납작한 다리는 점이 작은 아랫줄에 놓이므로 좌우를 똑같이, 다섯 점 굵기로 벌린다
        for i in range(h):
            x=rd(a*(1-(i/(h-1))**1.1)); n=min(5+(i>=h-2),w-2*x)
            p|=R(x0+x,y1-1-i,x0+x+n,y1-i)|R(x1-x-n,y1-1-i,x1-x,y1-i)
        return p
    flat=False
    def slim(s,l,t,r): return 2*(t+2)+1 if l in 'ㄲㄸ' and not r['hv'] else s.wmin(l,t)      # ㄲㄸ은 기둥 밖으로 가로줄기가 두 점은 나오게
    def cols(s,l,v,t,r):
        q=super().cols(l,v,t,r); vv=r['vv']
        if not vv: return q
        q=dict(q); two,inn=q['two'],vv in 'ㅓㅕㅔㅖ'; tv=q['tv']
        if two:      # 두 기둥 사이와 팔을 두 점으로 좁히고 그만큼 첫닿자를 넓힌다
            s1=q['s2']-1-tv; q['s1']=s1; q['hx1']=s1-1
            if inn and not r['under']: q['arm']=min(q['arm'],2)
        s1=q['s1']; free=inn and not r['under']; o=r['o']
        into=min(q['into'],q['arm']) if free else 0; q['into']=into
        if not two and l not in 'ㄲㄸ': return q
        lim=s1-(q['arm'] if free else 0)-1+into
        x1=min(lim,max(q['x1'],lim-(1 if not two else 0))); x0=q['x0']
        if l in 'ㄲㄸ' and not r['hv']:
            x1=lim if two else q['x1']; tc=min(3,tv)
            if two or s.slim(l,tc,r)>x1-x0: x0=0
            while tc>2 and s.slim(l,tc,r)>x1-x0: tc-=1
            q['tc']=tc
        elif l in 'ㄲㄸ': q['tc']=min(3,q['tc'])
        else:
            tc=q['tc']
            while tc<tv and s.wmin(l,tc+1)<=x1-x0: tc+=1
            q['tc']=tc
        q.update(x0=x0,x1=x1); return q
    def jamo(s,j,B,t,b,pos):
        s.flat=pos=='T' and j in 'ㅅㅈㅊ'
        if j=='ㅅ' and pos=='T':      # 받침 ㅅ은 ㅊ의 다리로 벌린다
            x0,y0,x1,y1=B; w=x1-x0; return s.legs(x0,y0,x1,y1,x0+w*.5+.5,min(.34,.1+.18*(y1-y0)/w),min(t,3),min(b,2))
        s.corner=1 if pos in('R2','RT2') or pos=='B2' and t<4 else 2
        try: return super().jamo(j,B,t,b,pos)
        finally: s.corner=2
class Scan(Cells):
    """주사선체. 보는 모두 두 줄, 받침 없는 ㅗㅛㅡ의 보는 모두 같은 높이"""
    def mins(s,l,hv,t,*k):
        d=super().mins(l,hv,t,*k)
        if not t and hv and hv in 'ㅗㅛㅡ' and s.only: d['mb']=3
        return d
    def rows(s,l,v,t): s.only=v in 'ㅗㅛㅡ'; s.wide=1 if not t and v in 'ㅗㅛㅡㅜㅠ' else 0; return super().rows(l,v,t)      # 1.0(0.900): 받침 없는 ㅗㅛㅡㅜㅠ의 보는 세 줄. 기운모꼴, 오락실체와 같은 생각
    def jamo(s,j,B,t,b,pos):
        """ㅊㅎ의 꼭지는 두 줄. 글자 키는 두고 가로줄과 다리를 한 줄 내린다. 납작한 ㅎ은 ㅇ의 속을 지키려고 한 줄로 둔다"""
        x0,y0,x1,y1=B; w,h=x1-x0,y1-y0
        if j not in 'ㅊㅎ' or b<2 or h<(8 if j=='ㅊ' else 11): return super().jamo(j,B,t,b,pos)
        q=max(t,2); q+=(w-q)%2; q+=2 if w>=q+6 else 0; a=x0+(w-q)//2; p=R(a,y1-2,a+q,y1); y1-=2
        if j=='ㅊ': return p|s.jamo('ㅈ',(x0,y0,x1,y1),t,b,pos)
        g=1 if h-4-2*s.ring(b)>s.g(b)+1 else 0; i=1 if w>=2*t+3 else 0
        return p|R(x0,y1-b,x1,y1)|s.o((x0+i,y0,x1-i,y1-b-g),t,s.ring(b))
ARCADE=Arcade(W=21,H=21,TV=4,TH=3,NORM=2,corner=2,gr=.45,grx=.45,GAP=.09,fill=.35,vh=1.5,arm=.14,UL=.28,UT=.12,lace=False,part=7)      # 오락실체
SCAN=Scan(W=25,H=25,TV=3,TH=2,NORM=2,corner=2,gr=.8,grx=.8,GAP=.1,fill=.15,vh=1.6,arm=.14,UL=.28,UT=.12,lace=False,part=7)      # 주사선체
PIX=Slant(W=14,H=15,TV=2,TH=1,NORM=4,corner=1,gr=1,grx=.8,GAP=.12,fill=.1,vh=2,arm=.14,UL=.3,UT=.12,lace=False,rail=1,foot=True)              # 기운모꼴
def key(i): return CHO[i//588],JUNG[i//28%21],JONG[i%28]
def sheet(E,rows,out,u=6,pad=1):
    from PIL import Image,ImageDraw
    w=max(map(len,rows)); im=Image.new('L',(w*(E.W+pad)*u+20,len(rows)*(E.H+pad+2)*u+20),255); d=ImageDraw.Draw(im)
    for r,T in enumerate(rows):
        for k,ch in enumerate(T):
            for x,y in E.syl(*key(ord(ch)-0xAC00)): X=10+(k*(E.W+pad)+x)*u; Y=10+(r*(E.H+pad+2)+E.H-1-y)*u; d.rectangle((X,Y,X+u-1,Y+u-1),fill=0)
    im.save(out)
def check(E):
    d={}; bad=[]
    for i in range(11172):
        k=key(i)
        try: s=E.syl(*k)
        except Exception as e: bad.append((chr(0xAC00+i),str(e))); continue
        if any(not(0<=x<E.W and 0<=y<E.H) for x,y in s): bad.append((chr(0xAC00+i),'벗어남'))
        d.setdefault(s,[]).append(chr(0xAC00+i))
    dup=[v for v in d.values() if len(v)>1]; print('모양',len(d),'같은 모양',len(dup),dup[:10],'문제',len(bad),bad[:12])
if __name__=='__main__':
    import sys
    E={'arcade':ARCADE,'pix':PIX,'scan':SCAN}[sys.argv[1]]; check(E)
    if len(sys.argv)>2: sheet(E,sys.argv[4:],sys.argv[2],int(sys.argv[3]))
