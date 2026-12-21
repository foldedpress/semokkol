"""한글 엔진. 로마자처럼 같은 네모를 채우지 않고 모임꼴에서 출발한다.

1. 크기    기둥(ㅣ)은 닿자보다 길다. 가로모임 닿자는 위쪽 중심에 앉고, '그 고'처럼 획이 적은 세로모임은 위아래를 비운다.
2. 맞물림  ㅗ의 짧은 기둥은 ㄱㅋ 안으로, ㅅㅈㅊ 다리 사이로 들어가고 밑이 닫힌 닿자에는 붙는다.
           ㅓ의 곁줄기는 ㄴㄷ 속으로 깊이, ㅅㅈㅊㅌㅍ 속으로 조금 들어간다. ㅜ의 기둥은 받침에 닿는다.
3. 사이    오른쪽이 막힌 ㅁㅂㅇㄱ은 기둥에서 멀고, 열린 ㄴㄷㄹㅅ은 가깝다. 받침은 왼쪽을 들이고 오른쪽을 기둥에 맞춘다.
4. 줄기    기둥 > 보 > 곁줄기, 닿자. 층이 많으면 가로줄기가, 세로획이 많으면 세로줄기가 가늘어진다.
5. 속공간  획을 먼저 앉히고 남은 흰 공간을 닿자마다 정한 몫으로 나눈다. 아무리 빽빽해도 gr 아래로는 줄이지 않는다.

몫과 여백은 이 맥에 있는 한글 글꼴 26벌을 재서 얻은 가운데값(틀 높이 100 기준)에서 출발했다.
"""
import math
from pathops import Path,PathOp
from vec import op,orient,rect,ell,flatten,K
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG=['']+list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
DBL={'ㄲ':'ㄱㄱ','ㄸ':'ㄷㄷ','ㅃ':'ㅂㅂ','ㅆ':'ㅅㅅ','ㅉ':'ㅈㅈ','ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ'}
CV={'ㅘ':'ㅗㅏ','ㅙ':'ㅗㅐ','ㅚ':'ㅗㅣ','ㅝ':'ㅜㅓ','ㅞ':'ㅜㅔ','ㅟ':'ㅜㅣ','ㅢ':'ㅡㅣ'}
# 가로획 수, 속공간 수(가장 빽빽할 때 지킬 몫), 남는 흰 공간의 몫(초성 WI, 종성 WF)
INK={'ㄱ':1,'ㄴ':1,'ㄷ':2,'ㄹ':3,'ㅁ':2,'ㅂ':2,'ㅅ':1.3,'ㅇ':2,'ㅈ':2.2,'ㅊ':2.8,'ㅋ':2,'ㅌ':3,'ㅍ':2,'ㅎ':3.6}
HOLE={'ㄱ':1.5,'ㄴ':1.5,'ㄷ':1,'ㄹ':2,'ㅁ':1,'ㅂ':1.9,'ㅅ':1.4,'ㅇ':1,'ㅈ':1.3,'ㅊ':1.5,'ㅋ':2.2,'ㅌ':2,'ㅍ':1,'ㅎ':1.5}
WI={'ㄱ':1.45,'ㄴ':1.2,'ㄷ':.97,'ㄹ':.97,'ㅁ':1,'ㅂ':1.13,'ㅅ':1.3,'ㅇ':1.13,'ㅈ':1.15,'ㅊ':1.2,'ㅋ':1.3,'ㅌ':.97,'ㅍ':1,'ㅎ':1.1}
WF={'ㄱ':1.12,'ㄴ':1.05,'ㄷ':1,'ㄹ':1,'ㅁ':1,'ㅂ':1.15,'ㅅ':1.2,'ㅇ':1.08,'ㅈ':1.05,'ㅊ':1.05,'ㅋ':1.05,'ㅌ':.95,'ㅍ':.98,'ㅎ':.95}
# 세로획 수, 가로 속공간 몫
VI={'ㄱ':1.1,'ㄴ':1.1,'ㄷ':1.1,'ㄹ':1.6,'ㅁ':2,'ㅂ':2,'ㅅ':1.9,'ㅇ':2,'ㅈ':1.9,'ㅊ':1.9,'ㅋ':1.2,'ㅌ':1.2,'ㅍ':2.1,'ㅎ':2}
VH={'ㄱ':1.5,'ㄴ':1.6,'ㄷ':1.5,'ㄹ':1.2,'ㅁ':1,'ㅂ':1,'ㅅ':1.1,'ㅇ':1,'ㅈ':1.1,'ㅊ':1.1,'ㅋ':1.4,'ㅌ':1.4,'ㅍ':1.5,'ㅎ':1.1}
# 왼쪽 들여쓰기(너비 100 기준), 기둥과의 사이 몫, ㅓ 곁줄기가 파고드는 깊이(너비 100 기준)
LEFT={'ㄱ':2,'ㄴ':6,'ㄷ':5.5,'ㄹ':4.5,'ㅁ':5.5,'ㅂ':5,'ㅅ':0,'ㅇ':3,'ㅈ':0,'ㅊ':.5,'ㅋ':2,'ㅌ':5.5,'ㅍ':1,'ㅎ':.5}
NEAR={'ㄱ':1,'ㄴ':.5,'ㄷ':.5,'ㄹ':.55,'ㅁ':1.12,'ㅂ':1.1,'ㅅ':.55,'ㅇ':1,'ㅈ':.55,'ㅊ':.6,'ㅋ':1,'ㅌ':.5,'ㅍ':.5,'ㅎ':.6}
INTO={'ㄴ':17,'ㄷ':16,'ㅌ':7,'ㄹ':4,'ㅅ':10,'ㅈ':9,'ㅊ':9,'ㅍ':7,'ㅎ':3}
# 가로모임 닿자의 아래 여백(가는 글꼴에서)
LOW={'ㄱ':20,'ㅋ':19,'ㅅ':22,'ㅈ':21,'ㅊ':20,'ㅇ':23,'ㅎ':22,'ㄹ':24,'ㅂ':24}
FLAT='ㄴㄷㄹㅁㅂㅇㅌㅍㅎ'      # 밑이 닫힌 닿자: ㅗ 기둥이 붙는다
def last(j): return DBL[j][1] if j in DBL else j
def first(j): return DBL[j][0] if j in DBL else j
def mx(T,j): return max(T[c] for c in DBL.get(j,j))
def INK_(j): return mx(INK,j)
def VI_(j):
    if j=='ㅃ': return 3.1
    if j in 'ㅆㅉ': return 3.1
    if j in('ㄶ','ㅀ'): return 3.3
    return sum(VI[c] for c in DBL.get(j,j))
def VHO(j):
    if j=='ㅃ': return 2
    return sum(VH[c] for c in DBL.get(j,j))*(.9 if j in DBL else 1)
def isect(p,q,a,b):
    """선 pq와 선 ab가 만나는 점"""
    x1,y1=p;x2,y2=q;x3,y3=a;x4,y4=b; d=(x1-x2)*(y3-y4)-(y1-y2)*(x3-x4)
    if abs(d)<1e-6: return q
    u=x1*y2-y1*x2;v=x3*y4-y3*x4; return ((u*(x3-x4)-(x1-x2)*v)/d,(u*(y3-y4)-(y1-y2)*v)/d)
class Han:
    """기본 모양은 모깎기체 굵은 판. 다른 벌은 물려받아 바꾼다."""
    X0,Y0,W,H=40,-90,880,880; ADV=950
    tv,th=162,126; gr,grx=.42,.46; slit=28
    GAP=.1                     # 닿자와 기둥 사이(너비에 대한 몫)
    fill=.12                   # 1이면 네모를 꽉 채운다
    corner,R='cut',92          # 모서리: cut, round, sharp
    Ro=.3                      # ㅇ을 깎는 몫
    vh=1.6                     # 납작한 글자에서 세로획이 가로획보다 얼마나 굵게 남는지
    arm=.135                   # 곁줄기 길이(너비에 대한 몫)
    share=True                 # ㅃ을 세로획 셋으로
    thin=.62                   # 닿자 세로획이 기둥보다 가늘어질 수 있는 한도
    UL,UT=.31,.12              # ㅜ 기둥 길이의 윗한도(받침 없을 때, 있을 때. 높이에 대한 몫)
    rise=.6                    # 고형에서 ㅗ 기둥이 ㄱ 속으로 올라가는 몫
    kk=.5                      # 굵은 벌에서 ㄲ 아래 ㅗ 기둥의 길이(가로줄기 굵기에 대한 몫)
    ext=.38                    # ㅓ 곁줄기가 파고들 때, 줄기를 늘이는 몫(나머지는 닿자를 당긴다)
    bulk,z=0,1                 # 짧은 기둥이 구슬이나 세모일 때 그 반너비와 글자마다의 배율
    lace=False                 # ㄲ 아래 ㅗ 기둥이 두 ㄱ 사이로 올라갈 만큼 가는 벌
    tail,tailt=.78,.78         # 가형 ㄱ의 다리가 왼쪽으로 흐르는 몫(받침 없을 때, 있을 때)
    tone=.8,.8,1.14            # 회색조 맞추기: 세기, 배율의 아랫한도와 윗한도
    leg=None; INTO=INTO; NEAR=NEAR
    vi=staticmethod(VI_)
    notch=1e9; hole=1.35        # ㅇㅁ 속 너비의 아랫한도(홈에 대한 몫)
    hgap=1                     # ㅎ에서 꼭지, 줄, 동그라미 사이 홈의 수
    def __init__(s,**k): s.__dict__.update(k)
    # ───── 모임꼴 나누기
    def margins(s,l,ty,th):
        """위 여백, 아래 여백(높이 100 기준). 굵을수록, 꽉 채우는 벌일수록 줄어든다"""
        j=last(l); f=1-s.fill; k=max(.15,1-(th-6.5)*.048)*f; m=max(.1,1-(th-6.5)*.09)*f
        top={'ㅊ':2.5,'ㅎ':1.8,'ㅅ':8,'ㅇ':8,'ㅂ':9,'ㄴ':10}.get(j,10.5)
        if ty=='R': return top*k,LOW.get(j,25.5)*k
        if ty=='B': return (top-1.5)*k,14*k
        if ty=='U': return max(0,top-4.5)*k,0
        if ty=='M': return max(0,top-1)*k,21*m
        if ty=='MU': return max(0,top-3)*k,2*k
        return max(0,top-5.5)*k,0
    THCAP=1
    FLEX=0                     # 0.700부터: 빽빽한 글자에서 가로줄기를 가늘게 하기 전에 획 사이(slit)를 이 비율까지 먼저 줄인다. 0이면 0.600 그대로
    def syl(s,l,v,t,f=1):
        o=s.plan(l,v,t,f)
        if not s.FLEX or o['th']>=s.th*f*s.THCAP*.97: return s.draw(o)
        keep=s.slit
        try:
            for k in(.9,.8,.7,.6,.5):
                if k<s.FLEX: break
                s.slit=keep*k; o=s.plan(l,v,t,f)
                if o['th']>=s.th*f*s.THCAP*.97: break
            return s.draw(o)
        finally: s.slit=keep
    def plan(s,l,v,t,f=1):
        H,W=s.H,s.W; pc=H/100; slit=s.slit
        vs=CV.get(v,v); hv=vs[0] if vs[0] in 'ㅗㅛㅜㅠㅡ' else ''; vv=vs[-1] if vs[-1] not in 'ㅗㅛㅜㅠㅡ' else ''
        under=hv=='ㅜ' and vv in('ㅓ','ㅔ')
        ty=('RT' if t else 'R') if not hv else ('BT' if t else 'U' if hv in 'ㅜㅠ' else 'B') if not vv else ('MT' if t else 'MU' if hv=='ㅜ' else 'M')
        open_l=last(l) in 'ㄱㅋㅅㅈㅊ' and l!='ㄲ'
        # 가로줄기 굵기: 층수로 정한다
        nt=INK_(l)+(1 if hv else 0)+(INK_(t) if t else 0)+(1 if under else 0)
        hh=[j for j in(l,t) if j and last(j)=='ㅎ']; holes=mx(HOLE,l)+(mx(HOLE,t) if t else 0)
        stubmin={'ㅗ':.62,'ㅛ':.62,'ㅜ':.5,'ㅠ':.5}.get(hv,0)
        nsl=(1 if hv=='ㅡ' else .4 if hv and hv in 'ㅗㅛ' else 1 if hv else 0)+(1 if t else 0)+(.8 if under else 0)
        th=min(s.th*f*s.THCAP,(H-(nsl+len(hh)*s.hgap)*slit)/(nt+holes*s.gr+stubmin))      # THCAP: 성긴 글자의 가로줄기가 빽빽한 글자보다 너무 굵지 않게(0.700)
        mt,mb=s.margins(l,ty,100*th/H); mt*=pc;mb*=pc; A=H-mt-mb
        # 남는 높이를 흰 공간에 나눈다
        need=lambda c:s._stack(l,hv,t,ty,th,c,under,open_l)
        for _ in range(40):                # 최소 높이만으로도 넘치면 가로줄기를 가늘게
            if need(0)['sum']<=A: break
            th*=.975; mt,mb=s.margins(l,ty,100*th/H); mt*=pc;mb*=pc; A=H-mt-mb
        lo,hi=0,H
        for _ in range(36):
            c=(lo+hi)/2
            if need(c)['sum']>A: hi=c
            else: lo=c
        q=need(lo); y=s.Y0+H-mt
        o=dict(l=l,v=v,t=t,hv=hv,vv=vv,ty=ty,th=th,under=under,open=open_l,c=lo)
        o['c1']=y; y-=q['l']; o['c0']=y
        if hv:
            y-=q['stub'] if hv in 'ㅗㅛ' else q['g']; o['b1']=y; y-=th; o['b0']=y
            if hv in 'ㅜㅠ': y-=q['stub']; o['u0']=y
        if t: y-=q['g2']; o['f1']=y; o['f0']=y-q['t']
        s._cols(o,f); return o
    def _stack(s,l,hv,t,ty,th,c,under,open_l):
        """흰 공간 단위가 c일 때 각 층의 높이"""
        sl=s.slit; gr=s.gr
        wh=lambda T,j,k: max(mx(T,j)*c*k,mx(HOLE,j)*gr*th+(sl*s.hgap if last(j)=='ㅎ' else 0))
        kI={'RT':1.28,'MT':1.06}.get(ty,1.04 if t else 1)
        r={'l':INK_(l)*th+wh(WI,l,kI),'t':0,'stub':0,'g':0,'g2':0}
        e=last(l); flat_l=e in FLAT; G=e in 'ㄱㅋ'; m=min
        if t:
            r['t']=INK_(t)*th+wh(WF,t,1)
            r['g2']=sl+(m(.3*c,.05*s.H) if hv and hv in 'ㅗㅛㅡ' else 0 if hv else m(.3*c,(.02 if G else .05 if flat_l else .04)*s.H))
        if hv and hv in 'ㅗㅛ':
            if l=='ㄲ': r['stub']=sl+m(.16*c,.05*s.H) if s.lace else sl+s.kk*th
            elif G: r['stub']=sl+(m(.08*c,.02*s.H) if t else m(.16*c,.06*s.H))
            elif flat_l: r['stub']=max(.6*th,m(.36*c,.11*s.H)) if t else max(.62*th,m(.42*c,.2*s.H))
            else: q=sl+(.6*th if hv=='ㅛ' else 0); r['stub']=max(q,m(.3*c,.09*s.H)) if t else max(q,m(.42*c,.17*s.H))
        elif hv and hv in 'ㅜㅠ':
            r['g']=sl+m(.28*c,.055*s.H)
            if under: r['stub']=th*1.02+sl*1.7 if not t else th*.98+sl*1.5
            else: r['stub']=max(.5*th,m(.38*c,s.UT*s.H)) if t else max(.8*th,m(.82*c,s.UL*s.H))
            if t: r['g2']=0 if not under else sl
        elif hv: r['g']=sl+(m(.15*c,.05*s.H) if G else m(.42*c,.13*s.H))
        r['sum']=r['l']+r['t']+r['stub']+r['g']+r['g2']+(th if hv else 0); return r
    def window(s,o):
        """ㅓ 곁줄기가 파고들 수 있는 높이(아래, 위). 없으면 None"""
        j=last(o['l']); th=o['th']; y0,y1=o['c0'],o['c1']; h=y1-y0; sl=s.slit
        if j=='ㄴ': return y0+th+sl,y1
        if j=='ㄷ': return y0+th+sl,y1-th-sl
        if j=='ㅌ': m=(y0+y1)/2; return y0+th+sl,m-th/2-sl
        if j=='ㄹ': m=(y0+y1)/2; return y0+th+sl,m-th/2-sl
        if j=='ㅅ': return y0+h*.42,y1
        if j in 'ㅈㅊ': return y0+h*.36,y1-h*(.0 if j=='ㅈ' else .2)-th-sl
        if j=='ㅍ': return y0+th+sl,y1-th-sl
        return None
    # ───── 너비 나누기
    def span(s,vv,tv,W): return max(tv*.5,s.slit*1.25,(s.GAP-.05)*W*.62)      # ㅐㅔ의 두 기둥 사이
    def _cols(s,o,f):
        W=s.W; l,t,vv,hv,th,ty=o['l'],o['t'],o['vv'],o['hv'],o['th'],o['ty']; X0=s.X0; u=W/100; fl=s.fill; j=last(l)
        cap=min(s.tv*f,th*s.vh); o['cap']=cap      # 납작한 글자에서 세로획이 혼자 굵지 않게
        o['into']=0
        if vv:
            two=vv in 'ㅐㅒㅔㅖ'; right=vv in 'ㅏㅑ'; inn=vv in 'ㅓㅕㅔㅖ'; win=s.window(o) if inn and not hv else None
            narm=2 if vv in 'ㅕㅖㅑㅒ' else 1
            for k in range(60):
                sc=1-k*.012; tv=min(s.tv*f,max(cap,s.tv*f*.8))*sc*(.93 if two else 1); ha=th*.94
                end=W*(1 if right else (.955 if two else .925)+.045*fl)
                arm=max(s.arm*W,tv*.72) if right else max(s.arm*W*.95,tv*.6) if inn else 0
                bridge=s.span(vv,tv,W) if two else 0
                s2=end-tv-(arm if right else 0); s1=s2-bridge-tv if two else s2
                g=max(s.slit,s.GAP*W*s.NEAR[j]*(.8 if two else 1)*(sc if k else 1)); into=0
                if inn and not o['under']:
                    g=s.slit if j not in 'ㅁㅂㅇ' else s.slit*1.2
                    if win and win[1]-win[0]>=ha*narm+(s.slit if narm==2 else 0): into=s.INTO.get(j,0)*u*(.8 if two or narm==2 else 1)
                    if j in 'ㄱㅋ': g=s.slit*.9
                lim=s1-(arm if inn and not o['under'] else 0)-g+into*(1-s.ext); ext=into*s.ext
                left=LEFT[first(l)]*u*(1-fl)*(.7 if two else 1)+(2.5*u*(1-fl) if hv else 0)
                w=lim-left; tc=min(cap,tv,w/(s.vi(l)+VHO(l)*s.grx*1.35))
                if tc>=s.thin*tv: break
            o.update(tv=tv,s1=X0+s1,s2=X0+s2,arm=arm+ext,two=two,xe=X0+end,into=into,win=win)
            o['cx0']=X0+left; o['cx1']=X0+lim; o['tc']=tc
            o['hx0']=X0; o['hx1']=X0+s1-s.slit*(.9 if not o['under'] else 1)
        else:
            inset={'ㅅ':5,'ㅈ':5.5,'ㅊ':6,'ㅎ':6,'ㅍ':9}.get(j,11 if l not in DBL else 8)*(1-fl*.75)
            if l in('ㅆ','ㅉ'): inset=3*(1-fl*.75)
            w=W-2*inset*u; tc=min(cap,w/(s.vi(l)+VHO(l)*s.grx))
            o.update(tv=cap,cx0=X0+inset*u,cx1=X0+W-inset*u,tc=tc,hx0=X0,hx1=X0+W,xe=X0+W-inset*u*.9)
            if j in 'ㄱㅋ': o['cx1']-=1.5*u
        if t:
            a={'ㅅ':7,'ㅈ':7,'ㅊ':7,'ㅎ':9,'ㄲ':8,'ㅆ':4,'ㄳ':7}.get(t,11 if t not in DBL else 7)*(1-fl*.55)
            if vv:
                x0=X0+(a+1)*u; x1=o['s2']+o['tv']+({'ㅅ':5,'ㅈ':4,'ㅊ':4,'ㄴ':3,'ㅆ':6,'ㅄ':6,'ㄳ':6}.get(t,0))*u*(1 if vv in 'ㅏㅑ' else .6); x1=min(x1,X0+W)
            else: x0=X0+a*u; x1=X0+W-a*u+({'ㄴ':1.5}.get(t,0))*u
            w=x1-x0; o.update(fx0=x0,fx1=x1,tf=min(cap,o['tv'],w/(s.vi(t)+VHO(t)*s.grx)))
    # ───── 그리기
    def draw(s,o):
        th=o['th']; out=[]; l,t=o['l'],o['t']; C=(o['cx0'],o['c0'],o['cx1'],o['c1'])
        out+=s.jamo(l,C,o['tc'],th,o['ty'])
        if o['hv']: out+=s.beam(o,C)
        if o['vv']: out+=s.stem(o,C)
        if t: out+=s.jamo(t,(o['fx0'],o['f0'],o['fx1'],o['f1']),o['tf'],th,'T')
        return s.union(out)
    def alone(s,j,f=1):
        """낱자. 닿자는 네모 가운데에, 홀자는 'ㅇ'을 뺀 모습으로"""
        mx_=s.X0+s.W/2; my=s.Y0+s.H/2
        if j not in JUNG:
            w=s.W*(.8 if j not in DBL else .9)*(1+.08*s.fill); h=s.H*(.74 if j not in 'ㅊㅎ' else .82)*(1+.12*s.fill); my+=s.H*.005
            tv=min(s.tv*f,w/(s.vi(j)+VHO(j)*s.grx)); th=min(s.th*f,(h-(s.slit*s.hgap if last(j)=='ㅎ' else 0))/(INK_(j)+mx(HOLE,j)*s.gr))
            return s.union(s.jamo(j,(mx_-w/2,my-h/2,mx_+w/2,my+h/2),tv,th,'A'))
        o=s.plan('ㅇ',j,'')
        if not o['vv'] and o['hv'] in 'ㅗㅛ': o['c0']=o['b1']+s.H*min(.3,s.UL+.03)
        C=(o['cx0'],o['c0'],o['cx1'],o['c1']); p=s.union((s.beam(o,C) if o['hv'] else [])+(s.stem(o,C) if o['vv'] else [])); b=p.bounds
        return p.transform(1,0,0,1,mx_-(b[0]+b[2])/2,my-(b[1]+b[3])/2 if not o['vv'] else 0)
    def union(s,ps):
        r=ps[0]
        for p in ps[1:]: r=op(r,p,PathOp.UNION)
        if len(ps)==1: r=Path(r); r.simplify(fix_winding=False)
        return orient(r)
    # 도형
    def poly(s,pts,corner=None):
        """(x,y[,모서리 크기]) 점들을 잇고 모서리를 깎거나 굴린다"""
        n=len(pts); co=corner or s.corner; p=Path(); P=p.getPen(); q=[(a[0],a[1],a[2] if len(a)>2 and co!='sharp' else 0) for a in pts]
        L=[math.hypot(q[(i+1)%n][0]-q[i][0],q[(i+1)%n][1]-q[i][1]) for i in range(n)]
        r=[a[2] for a in q]
        for i in range(n):      # 이웃한 두 모서리가 변보다 길면 나눠 줄인다
            k=r[i]+r[(i+1)%n]
            if k>L[i]>0:
                z=L[i]/k; q[i]=(*q[i][:2],min(q[i][2],r[i]*z)); j=(i+1)%n; q[j]=(*q[j][:2],min(q[j][2],r[j]*z))
        st=True
        for i in range(n):
            x,y,R=q[i]
            if R<1.5: (P.moveTo if st else P.lineTo)((x,y))
            else:
                a,b=q[i-1],q[(i+1)%n]; la,lb=L[i-1],L[i]; ua=((a[0]-x)/la,(a[1]-y)/la); ub=((b[0]-x)/lb,(b[1]-y)/lb)
                e=lambda w,d:(x+w[0]*d,y+w[1]*d)
                (P.moveTo if st else P.lineTo)(e(ua,R))
                if co=='round': P.curveTo(e(ua,R*(1-K)),e(ub,R*(1-K)),e(ub,R))
                else: P.lineTo(e(ub,R))
            st=False
        P.closePath(); return p
    def ri(s,R,tv,th):
        """바깥 모서리가 R일 때 안쪽 모서리"""
        if s.corner=='round': return max(0,R-(tv+th)/2)
        return max(0,R-.33*(tv+th))
    def L(s,pts,tv,th,R=None):
        """가로세로로만 꺾이는 획. (x,y[,'r']) 중심선. 'r'이 붙은 꺾임은 모서리를 다듬는다"""
        R=s.R if R is None else R; n=len(pts); d=[]
        for a,b in zip(pts,pts[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1]; d.append((0,1 if dy>0 else -1) if abs(dy)>abs(dx) else (1 if dx>0 else -1,0))
        A=[];B=[]
        for i,p in enumerate(pts):
            x,y=p[0],p[1]; f=len(p)>2 and p[2]
            if i in(0,n-1):
                dx,dy=d[0 if i==0 else -1]; h=tv/2 if dx==0 else th/2
                A.append((x-dy*h,y+dx*h,0)); B.append((x+dy*h,y-dx*h,0)); continue
            e1,e2=d[i-1],d[i]; V=e1 if e1[0]==0 else e2; Hh=e1 if e1[1]==0 else e2
            ox=-V[1]*tv/2; oy=Hh[0]*th/2; turn=e1[0]*e2[1]-e1[1]*e2[0]      # >0이면 왼쪽으로 꺾인다
            Rr=R if f else 0; ri=s.ri(R,tv,th) if f else 0
            A.append((x+ox,y+oy,ri if turn>0 else Rr)); B.append((x-ox,y-oy,Rr if turn>0 else ri))
        return s.poly(A+B[::-1])
    def bar(s,x0,y0,x1,y1): return rect(x0,y0,x1,y1)
    def box(s,x0,y0,x1,y1,tv,th,R=0,ri=None):
        """속이 빈 네모"""
        ri=s.ri(R,tv,th) if ri is None else ri
        p=s.poly([(x0,y0,R),(x1,y0,R),(x1,y1,R),(x0,y1,R)]); q=s.poly([(x0+tv,y0+th,ri),(x0+tv,y1-th,ri),(x1-tv,y1-th,ri),(x1-tv,y0+th,ri)]); q.draw(p.getPen()); return p
    # 홀자
    def beam(s,o,C):
        """보와 짧은 기둥"""
        l,t,hv,vv,th=o['l'],o['t'],o['hv'],o['vv'],o['th']; x0,x1=o['hx0'],o['hx1']; b0,b1=o['b0'],o['b1']; w=x1-x0; sl=s.slit
        out=[s.bar(x0,b0,x1,b1)]
        if hv=='ㅡ': return out
        tv=min(o['cap'],o['tv'],th*1.45)*(.97 if hv in 'ㅗㅜ' else .9)
        mid=(C[0]+C[2])/2 if vv else (x0+x1)/2; xs=[mid-tv/2] if hv in 'ㅗㅜ' else [x0+w*c-tv/2 for c in(.315,.685)]
        if hv=='ㅛ' and last(l) in 'ㄱㅋ' and l not in DBL:      # 두 기둥 모두 ㄱ 안으로
            a,e=C[0],s.inner(o,C); tv=min(tv,(e-a)*.3); xs=[a+(e-a)*.28-tv/2,min(e-tv,a+(e-a)*.78-tv/2)]
            if s.bulk: q=s.bulk*s.z; R=min(e-q*.8,x0+w*.66); G=max(2*q+sl*.35,min(w*.34,R-x0-q-w*.04)); xs=[R-G-tv/2,R-tv/2]      # 구슬이나 세모는 서로 닿지 않게
        if hv=='ㅗ' and last(l) in 'ㄱㅋ' and l not in DBL: xs=[C[0]+(s.inner(o,C)+sl-C[0])*.5-tv/2]      # ㄱ 안으로 들어간다
        if hv=='ㅛ' and l=='ㄲ' and s.lace:                      # 기둥을 하나씩 나눠 품는다
            m,n=s.split(l,C,o['tc'],o['ty']); xs=[(C[0]+m-o['tc'])/2-tv/2,(n+C[2]-o['tc'])/2-tv/2]
        if o['under']: xs=[x0+(o['s1']-o['arm']-sl-x0)*.5-tv/2]
        for x in xs:
            if hv in 'ㅗㅛ': out.append(s.post(x,b1-1,x+tv,s.reach(o,C,x,tv),'u'))
            else: out.append(s.post(x,s.drop(o,x,tv) if t else o['u0'],x+tv,b0+1,'d'))
        return out
    def inner(s,o,C): return C[2]-o['tc']-s.slit      # ㄱ 안쪽에서 쓸 수 있는 오른쪽 끝
    def post(s,x0,y0,x1,y1,way): return s.bar(x0,y0,x1,y1)
    def reach(s,o,C,x,tv):
        """ㅗ 기둥이 올라갈 높이"""
        l=o['l']; th=o['th']; j=last(l); sl=s.slit; h=C[3]-C[1]; b1=o['b1']
        if l=='ㄲ':
            m,n=s.split(l,C,o['tc'],o['ty'])
            if (m+sl*.8<=x and x+tv<=C[2]-o['tc']-sl*.8) or (s.lace and x+tv<=m-o['tc']-sl*.6): return min(C[1]+h*.45,C[3]-th-sl*1.1)
            return C[1]-sl
        if j in 'ㄱㅋ':
            if l in DBL: return C[1]+2
            ceil=C[3]-th if j=='ㄱ' else C[3]-th-(h-2*th)*.5-th; room=ceil-b1; return b1+max(min(room*s.rise,room-sl*1.1),th*.5)
        if o['hv']=='ㅛ' and j in 'ㅅㅈㅊ': return max(b1+th*.5,C[1]-sl*.9)
        if l in 'ㅆㅉ': return C[1]+min(h*.3,th*.8)
        if j in 'ㅅㅈㅊ': return max(b1+th*.5,C[1]+min(h*.1,th*.3))
        return C[1]+2
    def drop(s,o,x,tv):
        """ㅜ 기둥이 내려갈 자리: 받침에 닿는다. ㄴ처럼 위가 열린 받침에서는 안으로 들어간다"""
        t=o['t']; f1,f0,th=o['f1'],o['f0'],o['th']
        if o['under']: return o['f1']+s.slit
        j=t if t not in DBL else DBL[t][0] if x+tv/2<(o['fx0']+o['fx1'])/2 else DBL[t][1]
        if j=='ㄴ': return f1-max(0,(f1-f0-th)*.3)
        if j=='ㅂ' and t not in DBL: return f1-max(0,min((f1-f0-2*th)*.25,th*.5))
        return f1-2
    def stem(s,o,C):
        vv,tv,th=o['vv'],o['tv'],o['th']; t=o['t']; s1,s2,arm=o['s1'],o['s2'],o['arm']; sl=s.slit; y0=s.Y0; y1=s.Y0+s.H-s.H*.008*(1-s.fill)
        if t:
            y0=o['f1']+sl
            if t=='ㄴ' and o['fx1']>=s2: y0=o['f0']+th+sl+(o['f1']-o['f0']-th)*.35
        out=[]; inset=s.H*.03*(1-s.fill) if o['two'] and not t else 0
        out.append(s.pole(s2,y0,s2+tv,y1))
        if o['two']: out.append(s.pole(s1,y0+inset,s1+tv,y1-inset*.6))
        if vv=='ㅣ': return out
        ha=th*.94
        for q in s.armpos(o,C,y0,y1):
            if vv in 'ㅏㅑ': out.append(s.twig(s2+tv-1,q,o['xe'],ha,'r'))
            elif vv in 'ㅐㅒ': out.append(s.rung(s1+tv-1,q,s2+1,ha))
            else: out.append(s.twig(s1-arm,q,s1+1,ha,'l'))
        return out
    def pole(s,x0,y0,x1,y1): return s.bar(x0,y0,x1,y1)
    def twig(s,x0,y,x1,ha,way): return s.bar(x0,y-ha/2,x1,y+ha/2)
    def rung(s,x0,y,x1,ha): return s.bar(x0,y-ha/2,x1,y+ha/2)      # ㅐㅒ의 가로대
    def armpos(s,o,C,y0,y1):
        vv,th=o['vv'],o['th']; m=(y0+y1)/2; h=y1-y0; ha=th*.94; sl=s.slit
        if o['under']: return [o['b0']-sl-ha/2]
        if o['hv']: m=(C[1]+C[3])/2 if not o['t'] else (C[1]+C[3])/2*.55+m*.45
        elif vv in 'ㅓㅕㅔㅖ': m=m*.45+((C[1]+C[3])/2)*.55
        one=vv in 'ㅏㅐㅓㅔ'; d=0 if one else max(h*.135,ha/2+max(sl*.5,ha*.3))
        if o['into'] and o.get('win'):
            a,b=o['win']; lo,hi=a+ha/2+d,b-ha/2-d; m=min(max(m,lo),hi) if lo<=hi else (a+b)/2
            if not one and lo>hi: d=max(0,(b-a-ha)/2)
        return [m] if one else [m+d,m-d]
    # ───── 닿자
    def jamo(s,j,b,tv,th,pos):
        if j in DBL: return s.double(j,b,tv,th,pos)
        return getattr(s,'j'+{'ㄱ':'g','ㄴ':'n','ㄷ':'d','ㄹ':'r','ㅁ':'m','ㅂ':'b','ㅅ':'s','ㅇ':'o','ㅈ':'j','ㅊ':'ch','ㅋ':'k','ㅌ':'t','ㅍ':'p','ㅎ':'h'}[j])(b,tv,th,pos)
    def split(s,j,b,tv,pos=''):
        x0,y0,x1,y1=b; a,c=DBL[j]; g=s.slit
        if j=='ㄲ' and pos[:1] in 'BUM': m=x0+(x1-x0)*(.42 if tv<(x1-x0)*.13 else .48)-g/2; return m,m+g
        wa=VI[a]*tv+VH[a]*tv*s.grx; wc=VI[c]*tv+VH[c]*tv*s.grx
        left=x1-x0-g-wa-wc; wa+=left*VH[a]/(VH[a]+VH[c]); return x0+wa,x0+wa+g
    def double(s,j,b,tv,th,pos):
        x0,y0,x1,y1=b; a,c=DBL[j]
        if j=='ㅃ' and s.share: return s.bb(b,tv,th,pos)
        if j in 'ㅆㅉ': return s.ss(j,b,tv,th,pos)
        m,n=s.split(j,b,tv,pos); ya=y0+(y1-y0)*.07 if j=='ㄲ' and pos=='R' else y0
        return s.jamo(a,(x0,ya,m,y1),tv,th,pos+'2')+s.jamo(c,(n,y0,x1,y1),tv,th,pos+'2')
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1=b; R=s.R; r=s.ri(R,tv,th)
        k={'R':s.tail,'RT':s.tailt,'R2':s.tail*.9,'RT2':s.tailt*.85}.get(pos,0)
        if not k: return [s.poly([(x0,y1),(x1,y1,R),(x1,y0),(x1-tv,y0),(x1-tv,y1-th,r),(x0,y1-th)])]
        h=y1-y0-th; dx=(x1-x0-tv)*k; dy=min(max(dx*1.05,h*.5),h*.76); dx=min(dx,dy*.98)
        return [s.tailed(x0,y0,x1,y1,tv,th,dx,dy,R,r)]
    def tailed(s,x0,y0,x1,y1,tv,th,dx,dy,R,r):
        """아래로 내려오다 왼쪽으로 흐르는 ㄱ"""
        xc=x1-tv/2; e=math.hypot(tv,th*dx/dy); g=dy/dx
        yo=y0+(dx+tv/2-e/2)*g; yi=y0+(dx-tv/2+e/2)*g; yi=min(yi,y1-th-1)
        s.leg=lambda y:xc-max(0,y0+dy-y)*dx/dy
        return s.poly([(x0,y1),(x1,y1,R),(x1,yo),(xc-dx+e/2,y0),(xc-dx-e/2,y0),(x1-tv,yi),(x1-tv,y1-th,min(r,max(0,y1-th-yi))),(x0,y1-th)])
    def jn(s,b,tv,th,pos):
        x0,y0,x1,y1=b; return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1,y0+th/2)],tv,th)]
    def jd(s,b,tv,th,pos):
        x0,y0,x1,y1=b; i=(x1-x0)*.04 if pos!='T' else 0; return [s.L([(x1-i,y1-th/2),(x0+tv/2,y1-th/2,'r'),(x0+tv/2,y0+th/2,'r'),(x1,y0+th/2)],tv,th)]
    def jt(s,b,tv,th,pos):
        x0,y0,x1,y1=b; i=(x1-x0)*.04; m=(y0+y1)/2; return s.jd(b,tv,th,pos)+[s.bar(x0+tv/2,m-th/2,x1-i,m+th/2)]
    def jr(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=(y0+y1)/2; i=(x1-x0)*.03
        return [s.L([(x0,y1-th/2),(x1-i-tv/2,y1-th/2,'r'),(x1-i-tv/2,m),(x0+tv/2,m),(x0+tv/2,y0+th/2,'r'),(x1,y0+th/2)],tv,th)]
    def jm(s,b,tv,th,pos): return [s.box(*b,tv,th)]
    def cross(s,y0,y1,th): return y0+th+(y1-y0-2*th)*.46+th/2
    def jb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=s.cross(y0,y1,th)
        return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1-tv/2,y0+th/2,'r'),(x1-tv/2,y1)],tv,th),s.bar(x0+tv/2,m-th/2,x1-tv/2,m+th/2)]
    def bb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; return s.jb(b,tv,th,pos)+[s.bar(c-tv*.55,y0+th/2,c+tv*.55,y1)]
    def legs(s,x0,y0,x1,y1,ax,k,tv,th,kr=1):
        """한글 ㅅ: 왼 삐침은 꼭대기에서 끝까지 내려오고, 오른 내림은 그 중간에서 갈라져 나온다. 밑은 수평으로 자른다"""
        h=y1-y0; e=tv
        for _ in range(6): d=ax-x0-e/2; e=math.hypot(tv,th*d/h)
        A=(ax,y1);B=(x0+e/2,y0)
        left=s.poly([(ax-e/2,y1),(ax+e/2,y1),(B[0]+e/2,y0),(B[0]-e/2,y0)],'sharp')
        yb=y1-h*k; xb=ax-d*k; f=tv; hh=yb-y0
        for _ in range(6): dr=x1-f/2-xb; f=math.hypot(tv,th*dr/hh)*kr
        u=(x1-f/2-xb,-hh); hi=(x1,y0); lo=(x1-f,y0)
        s.notch=min(s.notch,x1-f-(B[0]+e/2))
        P1=isect(hi,(hi[0]-u[0],hi[1]-u[1]),A,B); P2=isect(lo,(lo[0]-u[0],lo[1]-u[1]),A,B)
        return [left,s.poly([P1,hi,lo,P2],'sharp')]
    def js(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; flat=(y1-y0)/w
        return s.legs(x0,y0,x1,y1,x0+w*.52+tv*.1,min(.36,.2+.14*flat),tv,th)
    def jj(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; i=w*.045; h=y1-th-y0; flat=h/w
        return [s.bar(x0+i,y1-th,x1-i,y1)]+s.legs(x0,y0,x1,y1-th+2,x0+w*.54+tv*.1,min(.32,.1+.17*flat),tv,th)
    def top(s,b,tv,th,pos):
        """ㅊㅎ의 꼭지. 남은 상자의 윗선을 돌려준다"""
        x0,y0,x1,y1=b; c=(x0+x1)/2; k=max(th*.62,min((y1-y0)*.1,th*.9)); w=max(tv,th)
        return [s.bar(c-w/2,y1-k-2,c+w/2,y1)],y1-k
    def jch(s,b,tv,th,pos):
        p,y=s.top(b,tv,th,pos); return p+s.jj((b[0],b[1],b[2],y),tv,th,pos)
    def jh(s,b,tv,th,pos):
        x0,y0,x1,y1=b; p,y=s.top(b,tv,th,pos); i=(x1-x0)*.07
        return p+[s.bar(x0,y-th,x1,y)]+s.jo((x0+i,y0,x1-i,y-th-s.slit),tv*.96,th*.96,pos)
    def jo(s,b,tv,th,pos):
        x0,y0,x1,y1=b; tv=min(tv,(x1-x0-s.slit*s.hole)/2); m=min(x1-x0,y1-y0); R=max(min(s.R,m*.34),m*s.Ro); return [s.box(*b,tv,th,R,max(m*.04,R-.36*(tv+th)))]
    def jk(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=y1-th-(y1-y0-2*th)*.46-th/2; s.leg=None; g=s.jg(b,tv,th,pos); x=min(s.leg(m-th/2),s.leg(m+th/2)) if s.leg else x1-tv/2      # 흐르는 다리를 뚫고 나가지 않게
        return g+[s.bar(x0+(x1-x0)*.02,m-th/2,x,m+th/2)]
    def jp(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; t=tv*.94; o=max(w*.05,min(w*.2,(w-2.6*t)/2)); i=w*.04
        return [s.bar(x0+i,y1-th,x1-i,y1),s.bar(x0,y0,x1,y0+th),s.bar(x0+o,y0+th/2,x0+o+t,y1-th/2),s.bar(x1-o-t,y0+th/2,x1-o,y1-th/2)]
    def ss(s,j,b,tv,th,pos):
        """ㅆㅉ: 앞 내림을 짧게 하고 뒤 ㅅ을 크게"""
        x0,y0,x1,y1=b; w=x1-x0; flat=(y1-y0)/w; out=[]
        if j=='ㅉ': out=[s.bar(x0+w*.03,y1-th,x1-w*.03,y1)]; y1=y1-th+2
        m=x0+w*.47; k=min(.4,.2+.2*flat); T,H=tv,th
        for _ in range(9):
            e=tv*.3; s.notch=1e9
            a=s.legs(x0,y0,m+e,y1,x0+(m+e-x0)*.6+tv*.1,k,tv,th); c=s.legs(m-e,y0,x1,y1,m-e+(x1-m+e)*.52+tv*.1,k,tv,th)
            if s.notch>=s.slit*1.15: break
            tv*=.965; th*=.965
        return out+a+c
class MokLight(Han): tone=.5,.84,1.12; tv,th=66,60; gr,grx=.8,.9; slit=38; GAP=.14; R=74; share=False; vh=1.3; arm=.16; lace=True
# ───────── 세모꼴: 곁줄기와 꼭지를 세모로(『훈민정음』의 점 자리), 세로획은 빗금으로
def tri(*pts):
    p=Path(); P=p.getPen(); P.moveTo(pts[0]); [P.lineTo(q) for q in pts[1:]]; P.closePath(); return p
class Semo(Han):
    tv,th=118,102; gr,grx=.5,.5; slit=34; GAP=.1; fill=.06; corner='sharp'; R=0; vh=1.5; arm=.15; share=True
    UL,UT,rise=.19,.1,.5; kk=.8
    lean=.1                    # ㄴㄷㄹㅁㅂㅍ 세로획이 기우는 몫(너비에 대한)
    wb=1.75                    # 세모 밑변(가로줄기 굵기에 대한 몫)
    wmin=0                     # 세모 높이에 대한 밑변의 최소 몫
    def k(s,b): return min(s.lean*(b[2]-b[0]),(b[3]-b[1])*.28)
    def slant(s,x0,y0,x1,y1,w): return s.poly([(x1,y1),(x1+w,y1),(x0+w,y0),(x0,y0)],'sharp')
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1=b; h=y1-y0; w=x1-x0
        dx={'R':.52,'RT':.5,'R2':.42,'RT2':.42,'T':.2,'T2':.18}.get(pos,.2)*(w-tv); dx=min(dx,h*(.62 if pos[:1]=='R' else .34))
        e=math.hypot(tv,th*dx/h); s.leg=lambda y:x1-e/2-(y1-y)*dx/h
        return [s.poly([(x0,y1),(x1,y1),(x1-dx,y0),(x1-dx-e,y0),(x1-e-dx*th/h,y1-th),(x0,y1-th)],'sharp')]
    def jk(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=y1-th-(y1-y0-2*th)*.44-th/2; g=s.jg(b,tv,th,pos); x=s.leg(m-th/2)
        return g+[s.bar(x0+(x1-x0)*.02,m-th/2,x,m+th/2)]
    def jn(s,b,tv,th,pos):
        x0,y0,x1,y1=b; d=s.k(b); g=d/(y1-y0); return [s.poly([(x0+d,y1),(x0+d+tv,y1),(x0+g*th+tv,y0+th),(x1,y0+th),(x1,y0),(x0,y0)],'sharp')]
    def jd(s,b,tv,th,pos):
        x0,y0,x1,y1=b; d=s.k(b); g=d/(y1-y0); i=(x1-x0)*.02
        return [s.poly([(x0+d,y1),(x1-i,y1),(x1-i,y1-th),(x0+d-g*th+tv,y1-th),(x0+g*th+tv,y0+th),(x1,y0+th),(x1,y0),(x0,y0)],'sharp')]
    def jt(s,b,tv,th,pos):
        x0,y0,x1,y1=b; d=s.k(b); m=(y0+y1)/2; return s.jd(b,tv,th,pos)+[s.bar(x0+d/2+tv/2,m-th/2,x1-(x1-x0)*.04,m+th/2)]
    def jr(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=(y0+y1)/2; d=s.k(b)*1.3; g=d/(y1-y0); r=x1-(x1-x0)*.01; a,c=m-th/2,m+th/2
        l=lambda y:x0+g*(y-y0); R=lambda y:r-g*(y1-y)
        return [s.poly([(x0,y1),(r,y1),(R(a),a),(l(a)+tv,a),(l(y0+th)+tv,y0+th),(x1,y0+th),(x1,y0),(x0,y0),(l(c),c),(R(c)-tv,c),(R(y1-th)-tv,y1-th),(x0,y1-th)],'sharp')]
    def jm(s,b,tv,th,pos):
        x0,y0,x1,y1=b; d=s.k(b); h=y1-y0; g=d/h; p=s.poly([(x0,y1),(x1,y1),(x1-d,y0),(x0+d,y0)],'sharp')
        q=s.poly([(x0+tv+g*th,y1-th),(x0+d+tv-g*th,y0+th),(x1-d-tv+g*th,y0+th),(x1-tv-g*th,y1-th)],'sharp'); q.draw(p.getPen()); return [p]
    def jb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; d=s.k(b); m=s.cross(y0,y1,th); g=d/(y1-y0); e=g*(y1-m)+tv/2
        return [s.slant(x0+d,y0,x0,y1,tv),s.slant(x1-d-tv,y0,x1-tv,y1,tv),s.poly([(x0+d-g*th,y0+th),(x1-d+g*th,y0+th),(x1-d,y0),(x0+d,y0)],'sharp'),s.bar(x0+e,m-th/2,x1-e,m+th/2)]
    def jp(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; t=tv*.94; d=s.k(b)*.9; o=max(w*.04,min(w*.15,(w-2.6*t-2*d)/2)); i=w*.03
        return [s.bar(x0+i,y1-th,x1-i,y1),s.bar(x0,y0,x1,y0+th),s.slant(x0+o+d,y0+th/2,x0+o,y1-th/2,t),s.slant(x1-o-d-t,y0+th/2,x1-o-t,y1-th/2,t)]
    def jo(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c,m,rx,ry=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2; p=ell(c,m,rx,ry); q=ell(c,m,max(6,rx-tv),max(6,ry-th)); q.reverse(); q.draw(p.getPen()); return [p]
    def jh(s,b,tv,th,pos):
        x0,y0,x1,y1=b; p,y=s.top(b,tv,th,pos); i=(x1-x0)*.07
        return p+[s.bar(x0,y-th,x1,y)]+s.jo((x0+i,y0,x1-i,y-th-s.slit*.8),tv*.96,th*.98,pos)
    tk=1.0                     # 꼭지 세모 높이(가로줄기 굵기에 대한 몫)
    def top(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; k=max(th*s.tk*.8,min((y1-y0)*.15,th*s.tk*1.15)); w=max(th*s.wb*.6,k*s.wmin*.62)
        return [tri((c-w,y1-k-1),(c,y1),(c+w,y1-k-1))],y1-k
    def twig(s,x0,y,x1,ha,way):
        h=max(ha*s.wb/2,(x1-x0)*s.wmin/2); h=min(h,s.room) if s.room else h
        return tri((x0,y+h),(x1,y),(x0,y-h)) if way=='r' else tri((x1,y+h),(x0,y),(x1,y-h))
    room=0
    def armpos(s,o,C,y0,y1):
        q=super().armpos(o,C,y0,y1); s.room=abs(q[0]-q[1])/2-s.slit*.1 if len(q)==2 else 0
        if len(q)==2:      # 두 세모가 서로 파고들지 않게 벌린다
            need=min(o['th']*s.wb*.94/2*2+s.slit*.3,(y1-y0)*.4); m=(q[0]+q[1])/2; d=max(abs(q[0]-q[1])*1.15,need)/2; q=[m+d,m-d]; s.room=d*.84
        return q
    def post(s,x0,y0,x1,y1,way):
        c=(x0+x1)/2; m=s.H*s.peak
        if y1-y0>m: y0,y1=(y0,y0+m) if way=='u' else (y1-m,y1)
        w=min(max((x1-x0)*s.wb*.5,(y1-y0)*s.wmin/2),(y1-y0)*1.25); w=min(w,s.side) if s.side else w
        return tri((c-w,y0),(c,y1),(c+w,y0)) if way=='u' else tri((c-w,y1),(c,y0),(c+w,y1))
    side=0; peak=.3            # 세모 높이의 윗한도
    def beam(s,o,C):
        s.side=0
        if o['hv']=='ㅗ' and last(o['l']) in 'ㄱㅋ': s.side=(C[2]-o['tc']-C[0])*(.5 if o['l'] not in DBL else .26)-s.slit*.6
        return super().beam(o,C)
class SemoLight(Semo): tone=.5,.84,1.12; tv,th=40,38; gr,grx=1.1,1.3; slit=44; GAP=.14; vh=1.2; arm=.15; lean=.1; fill=.1; share=False; wb=1.9; wmin=1.0; tk=2.0; UL,UT,rise=.17,.11,.42; peak=.17; lace=True
# ───────── 굽은관체: 관이 휘듯 한 번에 굽는 모서리, 한쪽만 각진 ㅇ, 휘어 내리는 ㅅ. 끝은 관을 자른 단면처럼 직각으로 끊는다
def bez(a,b,c,d,t): return tuple((1-t)**3*a[i]+3*t*(1-t)**2*b[i]+3*t*t*(1-t)*c[i]+t**3*d[i] for i in(0,1))
def unit(u): n=math.hypot(*u); return u[0]/n,u[1]/n
class Tube(Han):
    tone=.55,.82,1.12
    tail,tailt=.78,.56
    tv,th=86,70; gr,grx=.72,.8; slit=36; GAP=.125; fill=.1; corner='round'; R=190; vh=1.3; arm=.155; share=False; lace=True
    def ri(s,R,tv,th): return max(0,R-(tv+th)/2)
    def rr(s,b): return min(s.R,(b[3]-b[1])*.46,(b[2]-b[0])*.46)
    def pipe(s,a,ua,b,ub,wa,wb,h1=.4,h2=.4):
        """중심이 a에서 b로 휘는 관. ua, ub는 들고 나는 방향, 양 끝은 직각으로 끊는다"""
        ua,ub=unit(ua),unit(ub); p=Path(); P=p.getPen()
        def edge(q):
            A=(a[0]-ua[1]*q*wa/2,a[1]+ua[0]*q*wa/2); B=(b[0]-ub[1]*q*wb/2,b[1]+ub[0]*q*wb/2); d=math.hypot(B[0]-A[0],B[1]-A[1])
            return A,(A[0]+ua[0]*d*h1,A[1]+ua[1]*d*h1),(B[0]-ub[0]*d*h2,B[1]-ub[1]*d*h2),B
        r=edge(-1); l=edge(1); P.moveTo(r[0]); P.curveTo(*r[1:]); P.lineTo(l[3]); P.curveTo(l[2],l[1],l[0]); P.closePath(); return p
    def wt(s,u,tv,th): u=unit(u); return math.hypot(tv*u[1],th*u[0])       # 기울기에 따른 관 굵기
    def foot(s,x,y,side,u,w):
        """직각으로 끊은 끝이 상자 모서리 (x,y)에 닿게 하는 중심"""
        u=unit(u); return x-side*abs(u[1])*w/2,y+abs(u[0])*w/2
    def tailed(s,x0,y0,x1,y1,tv,th,dx,dy,R,r):
        xc=x1-tv/2; h=y1-y0; R=min(R,h*.42,(x1-x0)*.5); ri=max(10,R-(tv+th)/2); dx=min(dx,(h-R)*.82)
        ya=y1-R; g=min(1.15,1.42*dx/(ya-y0)); u=(-g,-1); w=s.wt(u,tv,th); B=s.foot(xc-dx-tv/2,y0,-1,u,w); A=(xc,ya)
        p=s.pipe(A,(0,-1),B,u,tv,w,.42,.36); q=s.L([(x0,y1-th/2),(xc,y1-th/2,'r'),(xc,ya-1)],tv,th,R)
        d=math.hypot(B[0]-A[0],B[1]-A[1]); U=unit(u); c=(A,(A[0],A[1]-d*.42),(B[0]-U[0]*d*.36,B[1]-U[1]*d*.36),B)
        def leg(y):
            if y>=ya: return xc
            lo,hi=0,1
            for _ in range(24):
                t=(lo+hi)/2
                if bez(*c,t)[1]>y: lo=t
                else: hi=t
            return bez(*c,lo)[0]
        s.leg=leg; return op(p,q,PathOp.UNION)
    def legs(s,x0,y0,x1,y1,ax,k,tv,th,kr=1):
        h=y1-y0; g=max(.25,1.5*(ax-x0)/h); u=(-g,-1); w=min(s.wt(u,tv,th),h*.6); B=s.foot(x0,y0,-1,u,w); A=(ax,y1)
        a=s.pipe(A,(0,-1),B,u,tv,w,.4,.4)
        d=math.hypot(B[0]-A[0],B[1]-A[1]); U=unit(u); P=bez(A,(A[0],A[1]-d*.4),(B[0]-U[0]*d*.4,B[1]-U[1]*d*.4),B,k*.95)      # 오른 내림이 갈라지는 곳
        hh=P[1]-y0; dr=x1-P[0]; g2=max(.3,1.36*dr/hh); v=(g2,-1); f=min(s.wt(v,tv,th),h*.6); E=s.foot(x1,y0,1,v,f)
        return [a,s.pipe(P,(.5*dr/hh,-1),E,v,tv*.92,f,.36,.42)]
    def js(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; return s.legs(x0,y0,x1,y1,x0+w*.5+tv*.12,min(.42,.26+.14*(y1-y0)/w),tv,th)
    def jj(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; i=w*.045; h=y1-th-y0; return [s.bar(x0+i,y1-th,x1-i,y1)]+s.legs(x0,y0,x1,y1-th+2,x0+w*.5+tv*.12,min(.36,.16+.16*h/w),tv,th)
    def jd(s,b,tv,th,pos):
        x0,y0,x1,y1=b; i=(x1-x0)*.04 if pos!='T' else 0; return [s.L([(x1-i,y1-th/2),(x0+tv/2,y1-th/2),(x0+tv/2,y0+th/2,'r'),(x1,y0+th/2)],tv,th,s.rr(b))]
    def jn(s,b,tv,th,pos):
        x0,y0,x1,y1=b; return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1,y0+th/2)],tv,th,min(s.R,(y1-y0)*.8,(x1-x0)*.5))]
    def jb(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=s.cross(y0,y1,th)
        return [s.L([(x0+tv/2,y1),(x0+tv/2,y0+th/2,'r'),(x1-tv/2,y0+th/2),(x1-tv/2,y1)],tv,th,s.rr(b)),s.bar(x0+tv/2,m-th/2,x1-tv/2,m+th/2)]
    def jo(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; r=min(w,h)*.5; a,c=w/2-tv,h/2-th; q=max(4,min(a,c)); p=rect(x0,y0,x1,y1,(r,r,0,r)); i=rect(x0+tv,y0+th,x1-tv,y1-th,(q,q,q*.5,q)); i.reverse(); i.draw(p.getPen()); return [p]
    def top(s,b,tv,th,pos):
        x0,y0,x1,y1=b; c=(x0+x1)/2; r=max(th*.46,min(tv*.62,(y1-y0)*.085)); g=s.slit*.55; return [ell(c,y1-r,r,r)],y1-2*r-g
# ───────── 질주체: 네모를 꽉 채운 굵은 획을 같은 너비의 홈으로 가른다. 윗줄 왼쪽 끝은 빗금, ㅅㅈㅊ의 오른 다리는 각진 발
class Race(Han):
    tv,th=186,146; gr,grx=.21,.26; slit=24; GAP=.045; fill=.72; corner='cut'; R=58; Ro=.2; vh=1.45; arm=.125; share=True
    INTO={k:v for k,v in INTO.items() if k not in 'ㅅㅈㅊ'}; NEAR={**NEAR,'ㅅ':1,'ㅈ':1,'ㅊ':1}; hgap=1.8
    vi=staticmethod(lambda j:3.7 if j in 'ㅆㅉ' else 2.15 if j in 'ㅅㅈㅊ' else VI_(j))
    cut=.5                     # 윗줄 왼쪽 끝을 깎는 기울기(획 굵기에 대한 몫). 12도 기울인 뒤에도 빗금으로 남는다
    def hd(s,x0,y0,x1,y1): return s.poly([(x0,y1),(x1,y1),(x1,y0),(x0+(y1-y0)*s.cut,y0)],'sharp')
    def jg(s,b,tv,th,pos):
        x0,y0,x1,y1=b; h=y1-y0; R=s.R; dx={'R':.3,'RT':.3,'R2':.2,'RT2':.2}.get(pos,0)*(x1-x0-tv); e=math.hypot(tv,th*dx/h); g=dx/h; s.leg=lambda y:x1-tv/2-(y1-y)*g
        return [s.poly([(x0,y1),(x1,y1,R),(x1-dx,y0),(x1-dx-e,y0),(x1-e-g*th,y1-th),(x0+th*s.cut,y1-th)])]
    def jk(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=y1-th-(y1-y0-2*th)*.46-th/2; g=s.jg(b,tv,th,pos); return g+[s.bar(x0+(x1-x0)*.03,m-th/2,s.leg(m),m+th/2)]
    def jr(s,b,tv,th,pos):
        x0,y0,x1,y1=b; m=(y0+y1)/2; a,c=m-th/2,m+th/2; R=s.R
        return [s.poly([(x0,y1),(x1,y1,R),(x1,a),(x0+tv,a),(x0+tv,y0+th),(x1,y0+th),(x1,y0),(x0,y0,R),(x0,c),(x1-tv,c),(x1-tv,y1-th),(x0+th*s.cut,y1-th)])]
    def boots(s,x0,y0,x1,y1,ax,k,tv,th):
        """왼 삐침은 빗금, 오른 다리는 각진 발"""
        h=y1-y0; w=x1-x0; e=tv
        for _ in range(6): d=ax-x0-e/2; e=min(math.hypot(tv,th*d/h),w*.43)
        B=x0+e/2; L=s.poly([(ax-e/2,y1),(ax+e/2,y1),(B+e/2,y0),(B-e/2,y0)],'sharp')
        yb=y1-h*k; X=lambda y:ax-(y1-y)*d/h; f=min(tv,(w-e)*.62); t=min(th,(yb-y0)*.62)
        return [L,s.poly([(X(yb),yb),(x1,yb,min(s.R,f*.4)),(x1,y0),(x1-f,y0),(x1-f,yb-t),(X(yb-t),yb-t)])]
    def js(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; return s.boots(x0,y0,x1,y1,x0+w*.56,.3,tv,th)
    def jj(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; return [s.hd(x0+w*.02,y1-th,x1-w*.02,y1)]+s.boots(x0,y0,x1,y1-th+2,x0+w*.56,.16,tv,th)
    def top(s,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; c=(x0+x1)/2; k=max(th*.6,min((y1-y0)*.12,th*.8)); return [s.hd(c-w*.27,y1-k,c+w*.27,y1)],y1-k-s.slit*.8
    def jh(s,b,tv,th,pos):
        x0,y0,x1,y1=b; p,y=s.top(b,tv,th,pos); i=(x1-x0)*.05; return p+[s.hd(x0,y-th,x1,y)]+s.jo((x0+i,y0,x1-i,y-th-s.slit),tv*.96,th*.96,pos)
    def jp(s,b,tv,th,pos): x0,y0,x1,y1=b; w=x1-x0; return [s.hd(x0+w*.02,y1-th,x1-w*.02,y1)]+super().jp(b,tv,th,pos)[1:]
    def ss(s,j,b,tv,th,pos):
        x0,y0,x1,y1=b; w=x1-x0; out=[]; k=.3
        if j=='ㅉ': out=[s.hd(x0+w*.02,y1-th,x1-w*.02,y1)]; y1=y1-th+2; k=.16
        m=x0+w*.5; g=s.slit*.5; return out+s.boots(x0,y0,m-g,y1,x0+(m-g-x0)*.58,k,tv,th)+s.boots(m+g,y0,x1,y1,m+g+(x1-m-g)*.58,k,tv,th)
