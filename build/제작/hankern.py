"""한글이 든 커닝. 다 구워진 윤곽의 옆모습을 재어 갈래와 값을 셈한다. 글자마다 손으로 적은 값은 없다
  1) 높이마다 오른쪽 여백과 왼쪽 여백을 재고, 옆모습이 닮은 글자끼리 묶는다
  2) 묶음과 묶음 사이의 넓이(높이마다 잰 거리의 조화평균)를 흔한 짝의 가운뎃값과 견주어, 너무 넓으면 당기고 좁으면 벌린다
  3) 당긴 뒤에도 묶음 안의 모든 글자가 가장 가까운 거리의 아랫한도를 지킨다
한글끼리, 한글 뒤의 부호와 로마자, 한글 앞의 부호와 로마자를 저마다 한 표(PairPos 형식 2)로 넣는다"""
import numpy as np
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder as ob
JU=lambda c:(ord(c)-0xAC00)//28%21
COMMON='누가쓰기소개하고사고나가가기손가수가노래이가거기보고먹고주가이나나다네가했다됐다에서세상해서때문대한세계계에예배정말반달니다습니사용에서시오십시합니용자하십으로있습없습설정암호항목려면데이로드하려로그스트자의소드피소에피용하추가기기다운하는운로선택프로연결없음입력됩니공유확인니까이트하여사진되지겠습재생저장제거있는계정디오삭제개의입니보기다시다음자동그램파일용할다른호를이터이름하지보관또는하기거나모든시간되었업데했습드를새로위치이동이미레이표시문에로운때문변경않습생성취소사람기에접근정보활성자가었습성화시도최근스크력하알림포함메모미지되어시지경우메시비디완료인하관함워크네트시작캐스트워해야필요팟캐허용목을현재요청그인지원해당오류카드텍스도하계속호가모드해제기를설치트를정에공간인증않은제하드가상태디스오디도록발생정을플레연락목록터를동안대한가능잠금실행복사폴더기화동작작업편집관리페이실패이상기능앱에메일중에동기사항라이구성락처테이지를찾기복구웨어모두문서택하검색코드드된시스종료스템화면열기님이에게동으프트유효중단결제콘텐텐츠않았보호일을전송서버않음개인인터제한날짜가져으며버전주소지정문제보내생했호화일부나중기본소프비스별로오른트웨위해서비른쪽나의터에없는가장문자벤트왼쪽스테프린번호까지근할복원첨부않는보드서리결되최신지금세서전화터넷대해로우옵션제할유지함께초대택한앨범류가권한램별드만액세에는원되팔로보안제공유형관합라인컴퓨가리앱을클릭그룹제어퓨터통화재설친구린더확장캘린안전능한증서져오색상디어적으로필있음미디트가음성링크카메일시메라요합단축가할포트부터게임있으전체적용미리아닌응용간을패했구입찾을세요셀룰룰러정렬타일볼륨'
PAIRS=[COMMON[i:i+2] for i in range(0,len(COMMON)-1,2)]
SYL=sorted(set(COMMON))
# 벌마다 다른 것은 성격에서 오는 몇 가지뿐이다. pull: 당기고 벌리는 세기, q: 값의 눈금(칸글꼴은 칸), step: 재는 높이 간격, fill: 줄과 점 사이를 메우는 폭
SET={'Kiunmo':dict(pull=1,q=64,step=16),'Jusaseon':dict(pull=1,q=18,step=12,fill=3),'Oraksil':dict(pull=1,q=21,step=14,fill=3),'Bangulmo':dict(pull=1,q=5,step=12),
 'Jilju':dict(pull=1,q=5,step=12),'Gubeungwan':dict(pull=.5,q=5,step=12),'Mokkakgi':dict(pull=.5,q=5,step=12),'Semokkol':dict(pull=.5,q=5,step=12)}
WIDENED={'Kiunmo','Jusaseon','Oraksil','Bangulmo'}      # ㅐㅔㅒㅖ의 뒤를 글자 너비로 벌리는 벌. 커닝으로 또 벌리지 않는다
FAR=900; N1,N2=84,110      # 이보다 먼 자리는 비었다고 친다, 앞 글자와 뒤 글자의 묶음 수
REP=('가고기수소나로이크표','가누하소이해운손마느')      # 본보기: 뒤에 오는 글자, 앞에 오는 글자
OTHER='!"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_abcdefghijklmnopqrstuvwxyz{|}~‘’“”·…–—‹›«»「」『』〈〉《》【】〔〕×÷±°℃₩€'
class Sides:
    """글자의 높이마다 왼쪽 여백과 오른쪽 여백"""
    def __init__(s,font,step,fill=0):
        s.f=font; s.gs=font.getGlyphSet(); s.cm=font.getBestCmap(); s.hm=font['hmtx']; s.step=step; s.k=font['head'].unitsPerEm/1000
        s.n=int(1300*s.k)//step; s.y0=-(int(300*s.k)//step)*step; s.Y=s.y0+step*(np.arange(s.n)+.5); s.raw={}; s.win=0; s.memo={}
        g=s.cm[ord('이')]; b=np.flatnonzero(s.outline(g)[1]>s.hm[g][0]*.55)
        h=int(np.diff(b).max())-1 if len(b)>1 else 0; s.win=max(fill,(h+1)//2+1 if h else 0); s.memo={}      # 줄무늬와 점 글꼴: 기둥에서 비는 줄만큼은 메워 잰다
    def edges(s,S):
        l=np.full(s.n,np.inf); r=np.full(s.n,-np.inf)
        if not len(S): return l,r
        x0,y0,x1,y1=S.T; i=np.clip(np.floor((y0-s.y0)/s.step).astype(int),0,s.n-1); np.minimum.at(l,i,x0); np.maximum.at(r,i,x0)
        Y=s.Y[None]; a=y0[:,None]; b=y1[:,None]; m=((a<=Y)&(Y<b))|((b<=Y)&(Y<a)); d=np.where(y1==y0,1,y1-y0)[:,None]; x=x0[:,None]+(Y-a)/d*(x1-x0)[:,None]
        return np.minimum(l,np.where(m,x,np.inf).min(0)),np.maximum(r,np.where(m,x,-np.inf).max(0))
    def outline(s,g):
        if g in s.raw: return s.raw[g]
        t=s.f['glyf'][g] if 'glyf' in s.f else None
        if t is not None and t.isComposite():
            l=np.full(s.n,np.inf); r=np.full(s.n,-np.inf)
            for c in t.components:
                a,b=s.outline(c.glyphName); d=round(c.y/s.step); e=slice(max(0,-d),s.n-max(0,d)); z=slice(max(0,d),s.n-max(0,-d))
                l[z]=np.minimum(l[z],a[e]+c.x); r[z]=np.maximum(r[z],b[e]+c.x)
            s.raw[g]=l,r; return l,r
        p=RecordingPen(); s.gs[g].draw(p); S=[]; o=z=None
        for op,a in p.value:
            if op=='moveTo': o=z=a[0]; continue
            if op in('closePath','endPath'): q=[z]
            elif op=='lineTo': q=[a[0]]
            elif op=='curveTo': q=[tuple((1-t)**3*o[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)) for t in(.167,.333,.5,.667,.833,1)]
            else:
                q=[]; P=list(a); e0=o
                for j in range(len(P)-1):
                    e=P[j+1] if j==len(P)-2 else ((P[j][0]+P[j+1][0])/2,(P[j][1]+P[j+1][1])/2); q+=[tuple((1-t)**2*e0[k]+2*t*(1-t)*P[j][k]+t*t*e[k] for k in(0,1)) for t in(.25,.5,.75,1)]; e0=e
            for e in q: S.append((o[0],o[1],e[0],e[1])); o=e
        s.raw[g]=s.edges(np.array(S,float).reshape(-1,4)); return s.raw[g]
    def prof(s,c):
        """(왼쪽 여백, 오른쪽 여백). 잉크가 없는 높이는 inf"""
        g=s.cm[ord(c)]
        if g in s.memo: return s.memo[g]
        l,r=s.outline(g)
        if s.win:
            L,R=l.copy(),r.copy()
            for d in range(1,s.win+1): L[d:]=np.minimum(L[d:],l[:-d]); L[:-d]=np.minimum(L[:-d],l[d:]); R[d:]=np.maximum(R[d:],r[:-d]); R[:-d]=np.maximum(R[:-d],r[d:])
            l,r=L,R
        s.memo[g]=l,s.hm[g][0]-r; return s.memo[g]
    def stack(s,cs,i): return np.array([s.prof(c)[i] for c in cs])
def group(P,w,n,V=None):
    """옆모습 P(글자 x 높이)를 n묶음으로. 가까운 자리를 더 크게 친다. 씨앗은 가장 먼 것부터 잡아 늘 같은 답이 나온다.
    V는 본보기 글자들에게 얼마까지 다가갈 수 있는지(한 줄만 튀어나온 글자를 따로 가려낸다)"""
    m=P.shape[1]//3*3; X=P[:,:m].reshape(len(P),-1,3).min(2); X=np.round(100/(np.clip(X,-40,FAR)+110)*40)/40
    if V is not None: X=np.hstack([X,np.round(V*10)/10])
    U,inv=np.unique(X,axis=0,return_inverse=True); inv=inv.ravel(); W=np.bincount(inv,w)
    if len(U)<=n: return inv
    C=[int(np.argmax(W))]; d=((U-U[C[0]])**2).sum(1)
    while len(C)<n: i=int(np.argmax(d*np.sqrt(W))); C.append(i); d=np.minimum(d,((U-U[i])**2).sum(1))
    C=U[C]; near=lambda: ((C*C).sum(1)[None]-2*U@C.T).argmin(1)
    for _ in range(12):
        z=near()
        for i in range(n):
            q=z==i
            if q.any(): C[i]=(U[q]*W[q,None]).sum(0)/W[q].sum()
    z=near()[inv]; return np.unique(z,return_inverse=True)[1].ravel()
def need(a,b,D,step):
    """가장 가까운 거리가 D가 되게 하는 커닝. 모든 짝을 한꺼번에. D는 수 또는 짝마다의 표"""
    D=np.broadcast_to(np.asarray(D,float),(len(a),len(b))); o=np.full(D.shape,-np.inf); n=a.shape[1]; m=int(D.max()//step)
    for d in range(-m,m+1):
        e=np.where(abs(d*step)<=D,np.sqrt(np.maximum(0,D*D-(d*step)**2)),-np.inf); o=np.maximum(o,e-np.min(a[:,None,max(0,-d):n-max(0,d)]+b[None,:,max(0,d):n-max(0,-d)],-1))
    return o
def dist(a,b,step):
    """커닝 없이 가장 가까운 거리"""
    n=a.shape[1]; o=np.full((len(a),len(b)),np.inf); m=int(360//step)
    for d in range(-m,m+1):
        g=np.min(a[:,None,max(0,-d):n-max(0,d)]+b[None,:,max(0,d):n-max(0,-d)],-1); o=np.minimum(o,np.hypot(np.maximum(g,0),d*step)+np.minimum(g,0))
    return o
har=lambda g:1/np.mean(1/np.clip(g,12,2000),-1)
def solve(G,t,lo,hi):
    """har(G+k)=t가 되는 k"""
    lo=np.full(G.shape[:-1],float(lo)); hi=np.full(G.shape[:-1],float(hi))
    for _ in range(14): c=(lo+hi)/2; b=har(G+c[...,None])>t; hi=np.where(b,c,hi); lo=np.where(b,lo,c)
    return (lo+hi)/2
def snap(k,q): return np.round(k/q)*q
class Plan:
    """한 벌의 커닝"""
    def __init__(s,font,fam):
        s.o=SET[fam]; s.S=S=Sides(font,s.o['step'],s.o.get('fill',0)); s.u=S.k; s.hg=[chr(c) for c in range(0xAC00,0xD7A4) if c in S.cm]; s.fam=fam
        s.full=all(ord(c) in S.cm for c in SYL)
        if not s.full: return
        st=S.step; A={c:S.prof(c) for c in SYL}; L=[S.outline(S.cm[ord(c)]) for c in SYL]; ink=[np.flatnonzero(np.isfinite(l)) for l,_ in L]
        s.lo,s.hi=int(np.percentile([i[0] for i in ink],20)),int(np.percentile([i[-1] for i in ink],80))+1; s.band=slice(s.lo,s.hi)
        G=np.array([A[p[0]][1]+A[p[1]][0] for p in PAIRS]); s.T=float(np.median(har(G[:,s.band])))
        s.floor=float(np.percentile([dist(A[p[0]][1][None],A[p[1]][0][None],st)[0,0] for p in PAIRS],45))
        def ks(c):
            try: return len(c.encode('euc-kr'))==2
            except UnicodeError: return False
        w=np.array([1. if ks(c) else .06 for c in s.hg])+np.array([3.*(c in A) for c in s.hg]); s.R=S.stack(s.hg,1); s.L=S.stack(s.hg,0); pole=np.array([JU(c) in(1,3,5,7) for c in s.hg])
        reach=lambda P,i:np.clip(np.vstack([need(P[k:k+800],np.minimum(S.stack(REP[i],i),FAR),s.floor,st) for k in range(0,len(P),800)])/s.u,-240,0)/50
        VR,VL=reach(s.R,0),reach(s.L,1); z=np.zeros(len(s.hg),int); n1=N1//4; z[pole]=group(s.R[pole],w[pole],n1,VR[pole]); z[~pole]=group(s.R[~pole],w[~pole],N1-n1,VR[~pole])+n1; s.zr=np.unique(z,return_inverse=True)[1].ravel(); s.zl=group(s.L,w,N2,VL)
        s.tall=np.array([pole[s.zr==i][0] for i in range(s.zr.max()+1)]); s.w=w
        def mid(P,z): return np.array([np.median(np.repeat(np.minimum(P[z==i],FAR),np.ceil(w[z==i]).astype(int),0),0) for i in range(z.max()+1)])
        def low(P,z,c): return np.array([P[(z==i)&c].min(0) if ((z==i)&c).any() else np.full(P.shape[1],np.inf) for i in range(z.max()+1)])
        s.rm,s.lm=mid(s.R,s.zr),mid(s.L,s.zl); ok=w>=1; s.r1,s.l1=low(s.R,s.zr,ok),low(s.L,s.zl,ok); s.r0,s.l0=low(s.R,s.zr,w>0),low(s.L,s.zl,w>0)
    def hangul(s):
        o=s.o; u=s.u; st=s.S.step; G=s.rm[:,None,s.band]+s.lm[None,:,s.band]; h=har(G); f=s.floor
        a=np.where(h>1.25*s.T,solve(G,1.25*s.T,-300*u,0),0); a=np.minimum(0,np.maximum.reduce([a,need(s.rm,s.lm,f,st),need(s.r1,s.l1,f*.8,st),need(s.r0,s.l0,f*.6,st)]))*o['pull']; a=np.maximum(a,(-200 if o['pull']==1 else -110)*u)
        b=np.where(h<.72*s.T,solve(G,.72*s.T,0,90*u),0)*o['pull']
        if s.fam in WIDENED: b[s.tall]=0
        return snap(a+b,o['q'])
    def pole(s):
        """ㅔ 안의 두 기둥 사이"""
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        p=DecomposingRecordingPen(s.S.gs); s.S.gs[s.S.cm[ord('에')]].draw(p); E=[]; o=z=None
        for op,a in p.value:
            if op=='moveTo': o=z=a[0]; continue
            for e in ([z] if op in('closePath','endPath') else a): E.append((o,e)); o=e      # 기둥 옆만 보므로 굽은 곳은 어림
        g=[]
        for y in s.S.Y[s.band]:
            x=sorted((a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]),1 if b[1]>a[1] else -1) for a,b in E if (a[1]>y)!=(b[1]>y)); w=0; r=[]
            for X,d in x:
                if not w: r.append([X,X])
                w+=d
                if not w: r[-1][1]=X
            m=[]
            for q in r:
                if m and q[0]-m[-1][1]<(40 if s.S.win else 8)*s.u: m[-1][1]=q[1]
                else: m.append(q)
            if len(m)>1: g.append(m[-1][0]-m[-2][1])
        return float(np.median(g)) if g else 60*s.u
    def others(s):
        """한글 뒤의 글자(앞 묶음 x 부호), 한글 앞의 글자(부호 x 뒤 묶음)"""
        S=s.S; st=S.step; u=s.u; q=s.o['q']; s.ot=O=[c for c in OTHER if ord(c) in S.cm and np.isfinite(S.prof(c)[0]).any()]; P=s.pole(); E=dist(S.prof('이')[1][None],S.prof('나')[0][None],st)[0,0]
        l,r=S.stack(O,0),S.stack(O,1); hr,hl=S.stack(SYL,1),S.stack(SYL,0); h=s.hi-s.lo; low=min(P,.8*E); high=min(1.8*P,1.5*E); s.P=P; s.E=E
        def like(c,x):      # 기둥이나 곁줄기로 잘못 읽힐 부호
            if c in '-~–—·': return True
            m=x.min(); return c in '!|' or (x<m+30*u).sum()>.6*h
        def rule(d0,D,nd,F):      # d0: 묶음 짝의 거리, D: 부호마다 흔한 거리, nd(D): 그 거리가 되는 커닝
            lo=np.maximum(.85*D,F); a=np.where(d0<lo,np.clip(nd(lo),0,120*u),0); b=np.where((d0>1.25*D)&(d0>1.25*F),np.clip(nd(np.maximum(1.1*D,1.1*F))*.6,-90*u,0),0); return a+b
        D=np.median(dist(hr,l,st),0)[None]; F=np.array([high if like(c,x) else low for c,x in zip(O,l)])[None]; f=lambda t:need(s.rm,l,np.broadcast_to(t,(len(s.rm),len(O))),st); A=rule(dist(s.rm,l,st),D,f,F)
        D=np.median(dist(r,hl,st),1)[:,None]; f=lambda t:need(r,s.lm,np.broadcast_to(t,(len(O),len(s.lm))),st); B=rule(dist(r,s.lm,st),D,f,np.full(D.shape,low))
        up=lambda k:np.where(k>0,np.ceil(k/q-.25),np.round(k/q))*q; return up(A),up(B)
def table(G1,z1,G2,z2,K,gm):
    """갈래 커닝 한 표. 값이 같은 묶음은 하나로 합친다"""
    K=np.asarray(K,int); r,i=np.unique(K,axis=0,return_inverse=True); i=i.ravel(); c,j=np.unique(r,axis=1,return_inverse=True); j=j.ravel()
    z=np.flatnonzero(~c.any(0)); J=np.arange(c.shape[1])+1      # 뒤 글자의 0번 갈래는 '그 밖'
    if len(z): J=np.where(np.arange(len(J))==z[0],0,np.where(np.arange(len(J))>z[0],J-1,J))
    t=ot.PairPos(); t.Format=2; t.ValueFormat1=4; t.ValueFormat2=0; n2=J.max()+1; keep=[g for g,k in zip(G1,z1) if r[i[k]].any()]
    if not keep: return None
    R=[k for k in range(len(r)) if r[k].any()]; I={k:n for n,k in enumerate(R)}
    t.Coverage=ob.buildCoverage(keep,gm); t.ClassDef1=ot.ClassDef(); t.ClassDef1.classDefs={g:I[i[k]] for g,k in zip(G1,z1) if i[k] in I and I[i[k]]}; t.ClassDef2=ot.ClassDef(); t.ClassDef2.classDefs={g:int(J[j[k]]) for g,k in zip(G2,z2) if J[j[k]]}
    t.Class1Count=len(R); t.Class2Count=int(n2); t.Class1Record=[]
    for k in R:
        a=ot.Class1Record(); a.Class2Record=[]; v=np.zeros(n2,int); v[J]=c[k]
        for x in v: b=ot.Class2Record(); b.Value1=ob.buildValue({'XAdvance':int(x)}); b.Value2=None; a.Class2Record.append(b)
        t.Class1Record.append(a)
    t.size=(len(R),int(n2)); return t
def add(font,fam):
    """구워진 글꼴의 kern에 한글 갈래 표 셋을 더한다. 시험 굽기라 흔한 글자가 빠졌으면 건너뛴다"""
    if fam not in SET or 0xC774 not in font.getBestCmap(): return
    p=Plan(font,fam)
    if not p.full: print('  한글 커닝은 전체를 구울 때만 넣는다'); return
    gm=font.getReverseGlyphMap(); H=[p.S.cm[ord(c)] for c in p.hg]; A,B=p.others(); O=[p.S.cm[ord(c)] for c in p.ot]; n=np.arange(len(O)); T=[table(H,p.zr,H,p.zl,p.hangul(),gm),table(H,p.zr,O,n,A,gm),table(O,n,H,p.zl,B,gm)]
    g=font['GPOS'].table; k=[f for f in g.FeatureList.FeatureRecord if f.FeatureTag=='kern']
    for t in T:
        if t is None: continue
        l=ot.Lookup(); l.LookupType=2; l.LookupFlag=0; l.SubTable=[t]; l.SubTableCount=1; g.LookupList.Lookup.append(l); g.LookupList.LookupCount=len(g.LookupList.Lookup)
        for f in {id(f.Feature):f.Feature for f in k}.values(): f.LookupListIndex.append(len(g.LookupList.Lookup)-1); f.LookupCount=len(f.LookupListIndex)
    print('  한글 커닝: 흔한 사이 %d, 아랫한도 %d, ㅔ 속 %d, 갈래'%(p.T,p.floor,p.P),[t.size for t in T if t is not None],flush=True)
    return p
def refine(font,fam,K):
    """로마자 커닝 K{(앞,뒤): 값}을 구워진 윤곽으로 다시 본다
    1) 숫자, 쉼표나 점, 숫자를 석 자 함께 재어 두 숫자가 보통 숫자 사이보다 붙지 않게 한다
    2) 글자끼리(앤드 기호와 골뱅이 포함) H와 H 사이의 0.6배, 앤드 기호와 골뱅이는 0.8배보다 다가가지 않게 한다"""
    cm=font.getBestCmap()
    if fam not in SET or any(ord(c) not in cm for c in '이H0123456789'): return K
    S=Sides(font,SET[fam]['step'],SET[fam].get('fill',0)); st=S.step; q=SET[fam]['q']; K=dict(K); D='0123456789'; up=lambda k:int(np.ceil(k/q-.01)*q)
    R,L=S.stack(D,1),S.stack(D,0); kd=np.array([[K.get((ord(a),ord(b)),0) for b in D] for a in D]); d0=dist(R,L,st)+kd; g=np.minimum(np.median(d0),d0)*.92; n=[0,0]
    for p in '.,:·-':
        if ord(p) not in cm: continue
        w=S.hm[cm[ord(p)]][0]; f=np.array([K.get((ord(a),ord(p)),0) for a in D])[:,None]; k=(need(R+w,L,g,st)-f).max(0)      # 앞 커닝은 두고 뒤 커닝만 던다
        for b,v in zip(D,k):
            o=K.get((ord(p),ord(b)),0)
            if v>o and o<0: K[ord(p),ord(b)]=min(0,up(v)); n[0]+=1
        r=np.array([K.get((ord(p),ord(b)),0) for b in D])[None]; k=(need(R+w,L,g,st)-r).max(1)      # 뒤를 다 던 뒤에도 붙으면 앞도 던다
        for c,v in zip(D,k):
            o=K.get((ord(c),ord(p)),0)
            if v>o and o<0: K[ord(c),ord(p)]=min(0,up(v)); n[0]+=1
    if fam in WIDENED: A=[]
    else: A=[c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz&@' if ord(c) in cm]; R,L=S.stack(A,1),S.stack(A,0); F=.6*float(dist(S.prof('H')[1][None],S.prof('H')[0][None],st)[0,0]); k=need(R,L,np.array([[F*(1.35 if x in '&@' or y in '&@' else 1) for y in A] for x in A]),st)
    for i,a in enumerate(A):
        for j,b in enumerate(A):
            o=K.get((ord(a),ord(b)),0)
            if k[i,j]>o+3: K[ord(a),ord(b)]=min(up(k[i,j]),int(max(0,o)+80*S.k)); n[1]+=1
    print('  로마자 커닝 다시 봄: 숫자 사이 %d, 다가간 글자 %d'%tuple(n)); return {k:v for k,v in K.items() if v}
