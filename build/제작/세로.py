"""다 구운 글꼴에 세로쓰기를 더한다. 가로쓰기에 쓰이는 글자, 폭, 커닝은 건드리지 않는다
  python 세로.py 나갈폴더 앞.otf [앞.ttf ...]
더하는 것
  세로용 부호(vert, vrt2): 괄호, 줄표, 말줄임표를 세우고 쉼표와 마침표(、。)를 칸의 오른쪽 위로 옮긴 글자
  세로 너비 표(vhea, vmtx, VORG): 접힌점체는 받침이 아래로 접혀 글자마다 키가 다르므로 키만큼 띄운다. 나머지는 한 글자에 전각 하나
  전각 상자 표(BASE): 인디자인은 다른 글꼴과 섞인 줄을 전각 상자의 가운데에 맞춘다. 이 표가 없으면 typoAscender와 typoDescender의 가운데를 쓰는데, 접힌점체는 받침 자리까지 들어가 글자가 떠오른다
글꼴을 구울 때 base.py의 finish가 부른다. 따로 만든 접힌점체(Folded Dot)에도 같은 파일을 쓴다"""
import sys,os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen,ControlBoundsPen
from fontTools.pens.transformPen import TransformPen
# 이름: 전각 상자의 가운데 높이, 한글 몸의 바닥과 꼭대기. 한 식구는 굵기가 달라도 같은 값을 써야 섞어 써도 줄이 맞는다
FACE={'Bangulmo':(350,-112,812),'Gubeungwan':(350,-100,800),'Mokkakgi':(350,-100,800),'Semokkol':(350,-100,800),'Jilju':(350,-100,800),'Kiunmo':(352,-128,832),'Jusaseon':(348,-98,794),'Oraksil':(371,-66,808),'FoldedDot':(324,-26,674,'점')}
ROT='「」『』〈〉《》【】〔〕（）［］｛｝()[]{}〜～－＿—–―…‥｢｣〝〟'; DASH='—–―…‥〜～－'; CORNER='「」『』｢｣'; DOTS='、。，．'; QUO='“”‘’'
class Ink:
    """펜에 그린 것을 적어 두고 옮기거나 돌린다"""
    def __init__(s,v=()): s.v=list(v)
    def draw(s,pen): [getattr(pen,o)(*a) for o,a in s.v]
    def move(s,*m): p=DecomposingRecordingPen(None); s.draw(TransformPen(p,m)); return Ink(p.value)
    @property
    def bounds(s): p=BoundsPen(None); s.draw(p); return p.bounds
def heights(path,f):
    """글자마다의 바닥과 꼭대기. uharfbuzz가 있으면 1초가 안 걸리고, 없으면 파이썬으로 재서 접힌점체 한 벌에 40초쯤 걸린다"""
    o=f.getGlyphOrder()
    try: import uharfbuzz as hb
    except ImportError:
        gs=f.getGlyphSet(); H={}
        for g in o: p=ControlBoundsPen(gs); gs[g].draw(p); H[g]=p.bounds and (p.bounds[1],p.bounds[3])      # 곡선의 끝마다 점이 있어 조종점만 보아도 맞는다
        return H
    h=hb.Font(hb.Face(hb.Blob.from_file_path(path))); H={}
    for i,g in enumerate(o): e=h.get_glyph_extents(i); H[g]=(e.y_bearing+e.height,e.y_bearing) if e and e.height else None
    return H
def ink(gs,n): p=DecomposingRecordingPen(gs); gs[n].draw(p); return Ink(p.value)
def lay(p,c,w,A,VC,VO,VA,dot=False):
    """부호 하나를 세로 자리에 놓는다. 반환: (모양, 세로 너비)"""
    b=p.bounds; m=(b[1]+b[3])/2
    if c in DOTS:
        if dot: return p.move(1,0,0,1,A*.85-(b[0]+b[2])/2,VO-100-(b[3]-dot)),round((b[3]-b[1]-2*dot)+400)      # 접힌점체: 점의 눈금에 맞춘다. 앞 글자에 붙고 뒷글자와는 벌어지게
        return p.move(1,0,0,1,A*.80-(b[0]+b[2])/2,VO-VA*.17-m),VA if c in '、。' else round(VA*.5)
    if c in QUO: q=p.move(0,-1,1,0,A/2-VC,VO); return q.move(1,0,0,1,min(0,A*.96-q.bounds[2]),0),round(w)      # 괄호처럼 눕혀 글자 오른쪽 어깨에 붙인다
    own=c in DASH or c in ROT and c not in CORNER+'＿' and abs(m-VC)<140
    return p.move(0,-1,1,0,A/2-(m if own else VC),VO),round(w)
def pile(p,w,A,VO):
    """말줄임표: 점은 돌리지 않고 모양 그대로 세로로 쌓는다. 간격은 가로쓰기와 같다"""
    K=[]; k=[]
    for q in p.v:
        if q[0]=='moveTo': k.append([])
        k[-1].append(q)
    for q in sorted(map(Ink,k),key=lambda q:q.bounds[0]):
        if K and q.bounds[0]<K[-1].bounds[2]+2: K[-1].v+=q.v
        else: K.append(q)
    n=len(K); step=(K[-1].bounds[0]-K[0].bounds[0])/(n-1); d=K[n//2]; b=d.bounds; o=Ink()
    for i in range(n): o.v+=d.move(1,0,0,1,round(A/2-(b[0]+b[2])/2),round(VO-w/2-(b[1]+b[3])/2+step*(i-(n-1)/2))).v
    return o,round(w)
# ── 접힌점체: 점의 자리를 읽어 자리만 돌리고 점은 새로 찍는다. 기운 벌도 점은 똑바로 선 동그라미다
def seats(path):
    """부호마다 점이 놓인 자리들. 점이 서로 닿지 않는 가장 가는 벌(ExtraLight)에서 읽는다. 자리는 굵기와 상관없이 같다"""
    f=TTFont(os.path.join(os.path.dirname(os.path.abspath(path)),'FoldedDot-ExtraLight.otf'),lazy=True); gs=f.getGlyphSet(); cm=f.getBestCmap(); O={}
    for c in ROT+DOTS+QUO:
        if ord(c) not in cm: continue
        k=[]
        for q in ink(gs,cm[ord(c)]).v:
            if q[0]=='moveTo': k.append([])
            k[-1].append(q)
        O[c]=[((b[0]+b[2])/2,(b[1]+b[3])/2) for b in (Ink(q).bounds for q in k)]
    return O
def dots(S,k,dot,e=0):
    """자리마다 점을 찍어 하나로 합친다"""
    from pathops import Path
    q=Path()
    for x,y in sorted(S): dot.move(1,0,0,1,x+k*(y-24)+e,y).draw(q.getPen())
    q.simplify(fix_winding=True,clockwise=False); p=DecomposingRecordingPen(None); q.draw(p); return Ink(p.value)
def marks(f,face,k=0,seat=None):
    """세로용 부호들. 반환: {본디 글자 이름: (모양, 폭, 세로 너비)}"""
    VC,_,_,*how=FACE[face]; dot='점' in how; u=f['head'].unitsPerEm; cm=f.getBestCmap(); gs=f.getGlyphSet(); hm=f['hmtx']; A=1000 if dot else hm[cm[0x3000]][0]; VO=VC+u/2; O={}; own={}
    if dot: P=ink(gs,'dot'); r=P.bounds[3]; e0=round(ink(gs,cm[0x2014]).bounds[0]-dots(seat['—'],k,P).bounds[0])      # e0: 가는 기운 벌은 글자가 통째로 5만큼 오른쪽에 있다
    else:
        h=os.path.dirname(os.path.abspath(__file__))
        if h not in sys.path: sys.path.append(h)
        import 세로부호; own=세로부호.draw(f['name'].getDebugName(6),f,VC)      # 줄무늬, 속도선, 주사선, 점, 칸, 기운 벌은 소스에서 다시 그린다
    for c in dict.fromkeys(ROT+DOTS+QUO):
        n=cm.get(ord(c))
        if n is None or n in O: continue
        p=ink(gs,n); w=hm[n][0]
        if not p.v: continue
        if own:
            g,_,v=own[c]; q=DecomposingRecordingPen(None); g(q); q=Ink(q.value)
        elif dot and c not in DOTS:
            S=seat[c]; d=max(abs(x-y) for x,y in zip(dots(S,k,P,e0).bounds,p.bounds)); assert d<1,(f['name'].getDebugName(6),c,'점의 자리를 잘못 읽음',d)
            ys=[y for _,y in S]; m=(min(ys)+max(ys))/2; mid=c in DASH or c not in CORNER+'＿'+QUO and abs(m-VC)<140; dx=A/2-(m if mid else VC); S=[(y+dx,VO-x) for x,y in S]
            if c in QUO: e=min(0,(A*.96-max(x for x,_ in S)-r)//100*100); S=[(x+e,y) for x,y in S]
            if k: ys=[y for _,y in S]; m=(min(ys)+max(ys))/2; S=[(x+k*((VC if c in DASH else y+VC-m)-24),y) for x,y in S]      # 기운 벌: 부호의 한가운데를 축으로 기울이고, 줄표와 말줄임표는 똑바로 세운다. 가로로는 한글이 밀린 만큼만 민다
            q=dots(S,0,P,e0); v=w
        elif c in '…‥' and not dot: q,v=pile(p,w,A,VO)
        else: q,v=lay(p,c,w,A,VC,VO,u,r if dot else False)
        O[n]=q,A,round(v)
    return O
def put(f,O):
    """글자를 더한다. 반환: {본디 이름: 세로 이름}"""
    o=list(f.getGlyphOrder()); N={n:n+'.vert' for n in O}; hm=f['hmtx']
    if 'CFF ' in f:
        from fontTools.pens.t2CharStringPen import T2CharStringPen
        cff=f['CFF '].cff; t=cff.topDictIndex[0]; cs=t.CharStrings; pr=t.Private; D,W=getattr(pr,'defaultWidthX',0),getattr(pr,'nominalWidthX',0)
        for n,(p,w,_) in O.items():
            q=T2CharStringPen(None if w==D else w-W,None); p.draw(q); cs.charStringsIndex.append(q.getCharString(pr,cff.GlobalSubrs)); cs.charStrings[N[n]]=len(cs.charStringsIndex)-1
        t.charset=o+list(N.values())
    else:
        from fontTools.pens.ttGlyphPen import TTGlyphPen
        for n,(p,w,_) in O.items(): q=TTGlyphPen(None); p.draw(q); f['glyf'][N[n]]=q.glyph()
    f.setGlyphOrder(o+list(N.values()))
    for n,(p,w,_) in O.items(): hm.metrics[N[n]]=(round(w),round(p.bounds[0]))
    return N
def gsub(f,N):
    """vert와 vrt2. 있던 기능 뒤에 덧붙인다"""
    from fontTools.otlLib.builder import buildLookup,buildSingleSubstSubtable
    from fontTools.ttLib.tables import otTables as ot
    if 'GSUB' not in f:
        from fontTools.feaLib.builder import addOpenTypeFeaturesFromString as add
        S=''.join(' sub %s by %s;\n'%q for q in N.items()); add(f,''.join('languagesystem %s dflt;\n'%s for s in('DFLT','hang','hani','kana','latn'))+''.join('feature %s {\n%s} %s;\n'%(t,S,t) for t in('vert','vrt2')),tables=['GSUB']); return
    g=f['GSUB'].table; L=g.LookupList; L.Lookup.append(buildLookup([buildSingleSubstSubtable(dict(N))])); L.LookupCount=len(L.Lookup); F=g.FeatureList; new=[]
    for tag in('vert','vrt2'):
        r=ot.FeatureRecord(); r.FeatureTag=tag; r.Feature=ot.Feature(); r.Feature.FeatureParams=None; r.Feature.LookupListIndex=[len(L.Lookup)-1]; r.Feature.LookupCount=1; F.FeatureRecord.append(r); new.append(len(F.FeatureRecord)-1)
    F.FeatureCount=len(F.FeatureRecord)
    for s in g.ScriptList.ScriptRecord:
        for l in [s.Script.DefaultLangSys]+[x.LangSys for x in s.Script.LangSysRecord]:
            if l is not None: l.FeatureIndex=list(l.FeatureIndex)+new; l.FeatureCount=len(l.FeatureIndex)
def tables(f,face,O,N,H0):
    """세로 너비 표와 전각 상자 표"""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString as add
    VC,y0,y1,*how=FACE[face]; u=f['head'].unitsPerEm; VO=round(VC+u/2); hm=f['hmtx']; gs=f.getGlyphSet(); M={}; H={}; new={N[n]:v for n,(_,_,v) in O.items()}; cm=f.getBestCmap(); fw=cm.get(0x3000); dot='점' in how
    if dot: r=ink(gs,'dot').bounds[3]
    for g in f.getGlyphOrder():
        b=H0.get(g) or None; w=hm[g][0]
        if g in new: q=next(p for n,(p,_,_) in O.items() if N[n]==g).bounds; b=q[1],q[3]; v=new[g]
        elif not b: v=u if g==fw else w
        elif not w: v=0
        elif dot: v=max(u,round(VO+200-(b[0]+r)))      # 맨 아래 점에서 두 칸, 다음 글자의 첫 점까지는 넉 칸. 가로쓰기의 글자 사이와 같다
        else: v=u
        M[g]=(v,round(VO-b[1]) if b else 0)
        if b: H[g]=round(b[1]-b[0])
    fb=FontBuilder(font=f); a=800 if dot else round(u*.55); fb.setupVerticalHeader(ascent=a,descent=-a,lineGap=0); fb.setupVerticalMetrics(M)
    h=f['vhea']; h.advanceHeightMax=max(v for v,_ in M.values()); I=[(t,v-t-H[g],t+H[g]) for g,(v,t) in M.items() if g in H]; h.minTopSideBearing=min(x for x,_,_ in I); h.minBottomSideBearing=min(x for _,x,_ in I); h.yMaxExtent=max(x for _,_,x in I)
    if 'CFF ' in f: fb.setupVerticalOrigins({},VO)
    v='%d %d %d 0'%(y0,y1,VC-u//2); add(f,'table BASE {\n HorizAxis.BaseTagList icfb icft ideo romn;\n HorizAxis.BaseScriptList %s;\n} BASE;\n'%', '.join('%s %s %s'%(t,b,v) for t,b in(('DFLT','ideo'),('grek','romn'),('hang','ideo'),('hani','ideo'),('kana','ideo'),('latn','romn'))),tables=['BASE'])
def stand(p,d):
    """p를 읽어 세로쓰기를 더한 글꼴을 d에 쓴다"""
    f=TTFont(p,recalcTimestamp=False,recalcBBoxes=p.endswith('.ttf')); ps=f['name'].getDebugName(6); face=ps.split('-')[0]
    if 'vmtx' in f: raise SystemExit(ps+': 세로 너비 표가 이미 있다')
    k=.2 if face=='FoldedDot' and f['post'].italicAngle else 0; O=marks(f,face,k,seats(p) if face=='FoldedDot' else None); H=heights(p,f); N=put(f,O); gsub(f,N); tables(f,face,O,N,H); f.save(d); return ps,len(N)
def one(a): p,out=a; import time; t=time.time(); ps,n=stand(p,os.path.join(out,os.path.basename(p))); return ps,'세로용 부호 %d, %.0f초'%(n,time.time()-t)
if __name__=='__main__':
    from multiprocessing import Pool
    out=os.path.abspath(sys.argv[1]); os.makedirs(out,exist_ok=True); A=sorted(sys.argv[2:],key=lambda p:-os.path.getsize(p))
    if any(os.path.dirname(os.path.abspath(p))==out for p in A): sys.exit('나갈 폴더가 앞 파일의 폴더와 같다')
    with Pool(int(os.environ.get('W2P','4'))) as P:
        for r in P.imap_unordered(one,[(p,out) for p in A]): print(*r,flush=True)
