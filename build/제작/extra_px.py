"""픽셀 네 벌의 세 번째 부호 묶음: 그리스 글자, 셈과 논리, 단위, 동그라미와 괄호 속 글자, 그림 기호, 그 밖의 라틴 글자.
뼈대 하나(가는 격자 그림)를 벌마다의 획 굵기와 높이로 키운다: 가로로 이어진 줄은 가로획, 세로로 이어진 칸은 세로획, 나머지는 속공간이 된다"""
import math
from grid import R,chip,rd
A=lambda s:[r for r in s.split()]
# 대문자 일곱 줄
CAPS={k:A(v) for k,v in {'A':'.##. #..# #..# #### #..# #..# #..#','B':'###. #..# #..# ###. #..# #..# ###.','C':'.### #... #... #... #... #... .###','D':'###. #..# #..# #..# #..# #..# ###.','E':'#### #... #... ###. #... #... ####','F':'#### #... #... ###. #... #... #...','G':'.### #... #... #.## #..# #..# .###',
'H':'#..# #..# #..# #### #..# #..# #..#','I':'# # # # # # #','J':'..# ..# ..# ..# ..# ..# ##.','K':'#..# #..# #.#. ##.. #.#. #..# #..#','L':'#... #... #... #... #... #... ####','M':'#...# ##.## #.#.# #.#.# #...# #...# #...#','N':'#..# ##.# ##.# #.## #.## #..# #..#','O':'.##. #..# #..# #..# #..# #..# .##.','P':'###. #..# #..# ###. #... #... #...',
'Q':'.##. #..# #..# #..# #..# #.#. .#.#','R':'###. #..# #..# ###. #.#. #..# #..#','S':'.### #... #... .##. ...# ...# ###.','T':'### .#. .#. .#. .#. .#. .#.','U':'#..# #..# #..# #..# #..# #..# .##.','V':'#...# #...# #...# .#.#. .#.#. ..#.. ..#..','W':'#...# #...# #...# #.#.# #.#.# ##.## #...#','X':'#...# #...# .#.#. ..#.. .#.#. #...# #...#',
'Y':'#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..','Z':'#### ...# ...# ..#. .#.. #... ####','/':'..# ..# .#. .#. .#. #.. #..','Ω':'.###. #...# #...# #...# .#.#. .#.#. ##.##'}.items()}
# 소문자: 위로 두 줄, 몸통 다섯 줄, 아래로 두 줄. a는 위 있음, d는 아래 있음
LOWS={k:(z,A(v)) for k,(z,v) in {'a':('','.##. ...# .### #..# .###'),'b':('a','#... #... ###. #..# #..# #..# ###.'),'c':('','.### #... #... #... .###'),'d':('a','...# ...# .### #..# #..# #..# .###'),'e':('','.##. #..# #### #... .###'),'f':('a','.## .#. ### .#. .#. .#. .#.'),'g':('d','.### #..# #..# #..# .### ...# ###.'),
'h':('a','#... #... ###. #..# #..# #..# #..#'),'i':('a','# . # # # # #'),'j':('ad','.# .. .# .# .# .# .# .# #.'),'k':('a','#... #... #..# #.#. ##.. #.#. #..#'),'l':('a','# # # # # # #'),'m':('','####. #.#.# #.#.# #.#.# #.#.#'),'n':('','###. #..# #..# #..# #..#'),'o':('','.##. #..# #..# #..# .##.'),'p':('d','###. #..# #..# #..# ###. #... #...'),
'q':('d','.### #..# #..# #..# .### ...# ...#'),'r':('','#.# ##. #.. #.. #..'),'s':('','.### #... .##. ...# ###.'),'t':('a','.#. .#. ### .#. .#. .#. .##'),'u':('','#..# #..# #..# #..# .###'),'v':('','#...# #...# .#.#. .#.#. ..#..'),'w':('','#.#.# #.#.# #.#.# #.#.# .#.#.'),'x':('','#..# #..# .##. #..# #..#'),'y':('d','#..# #..# #..# #..# .### ...# ###.'),'z':('','#### ..#. .#.. #... ####'),
'µ':('d','#..# #..# #..# #..# ###. #... #...'),'.':('','. . . . #')}.items()}
GREEK={k:(z,A(v)) for k,(z,v) in {'Γ':('U','#### #... #... #... #... #... #...'),'Δ':('U','..#.. ..#.. .#.#. .#.#. #...# #...# #####'),'Θ':('U','.###. #...# #...# ##### #...# #...# .###.'),'Λ':('U','..#.. ..#.. .#.#. .#.#. #...# #...# #...#'),'Ξ':('U','##### ..... ..... .###. ..... ..... #####'),'Π':('U','##### #...# #...# #...# #...# #...# #...#'),
'Σ':('U','##### #.... .#... ..#.. .#... #.... #####'),'Φ':('U','..#.. .###. #.#.# #.#.# #.#.# .###. ..#..'),'Ψ':('U','#.#.# #.#.# #.#.# #.#.# .###. ..#.. ..#..'),'Ω':('U','.###. #...# #...# #...# #...# .#.#. ##.##'),
'α':('','.##.# #..#. #..#. #..#. .##.#'),'β':('ad','.##. #..# ###. #..# #..# #..# ###. #... #...'),'γ':('d','#...# #...# .#.#. .#.#. ..#.. ..#.. ..#..'),'δ':('a','.### .#.. .##. #..# #..# #..# .##.'),'ε':('','.### #... .##. #... .###'),'ζ':('ad','#### ...# ..#. .#.. #... #... .##. ...# ..#.'),'η':('d','###. #..# #..# #..# #..# ...# ...#'),
'θ':('a','.##. #..# #..# #### #..# #..# .##.'),'ι':('','#. #. #. #. .#'),'κ':('','#..# #.#. ##.. #.#. #..#'),'λ':('a','#.... .#... .#... ..#.. .#.#. #...# #...#'),'μ':LOWS['µ'] and ('d','#..# #..# #..# #..# ###. #... #...'),'ν':('','#...# #...# .#.#. .#.#. ..#..'),'ξ':('ad','.### #... #... .##. #... #... .##. ...# .##.'),'π':('','##### .#.#. .#.#. .#.#. .#.#.'),
'ρ':('d','.##. #..# #..# #..# ###. #... #...'),'σ':('','.#### #..#. #..#. #..#. .##..'),'ς':('d','.### #... #... #... .##. ...# .##.'),'τ':('','##### ..#.. ..#.. ..#.. ..#..'),'υ':('','#..# #..# #..# #..# .##.'),'φ':('ad','..#.. ..#.. .###. #.#.# #.#.# #.#.# .###. ..#.. ..#..'),'χ':('d','#...# #...# .#.#. ..#.. .#.#. #...# #...#'),'ψ':('ad','..#.. ..#.. #.#.# #.#.# #.#.# #.#.# .###. ..#.. ..#..'),'ω':('','#...# #.#.# #.#.# #.#.# .#.#.')}.items()}
# 셈 부호: (가운데에 앉는 그림). 폭은 저절로
MATH={k:A(v) for k,v in {'∠':'...# ..#. .#.. ####','⊥':'..#.. ..#.. ..#.. #####','⌒':'.###. #...#','∇':'##### #...# .#.#. .#.#. ..#..','∈':'.### #... #### #... .###','⊂':'.### #... #... .###','∪':'#..# #..# #..# .##.','∧':'..#.. ..#.. .#.#. #...#','∀':'#...# #...# ##### .#.#. ..#.. ..#..','∝':'.#..# #.##. #.##. .#..#'}.items()}
UNIT={'㎕':'µl','㎖':'ml','㎗':'dl','㎘':'kl','㏄':'cc','㎣':'mm³','㎤':'cm³','㎥':'m³','㎦':'km³','㎙':'fm','㎚':'nm','㎛':'µm','㎜':'mm','㎝':'cm','㎞':'km','㎟':'mm²','㎠':'cm²','㎡':'m²','㎢':'km²','㏊':'ha','㎍':'µg','㎎':'mg','㎏':'kg','㏏':'kt','㎈':'cal','㎉':'kcal','㏈':'dB','㎧':'m/s','㎨':'m/s²',
'㎰':'ps','㎱':'ns','㎲':'µs','㎳':'ms','㎴':'pV','㎵':'nV','㎶':'µV','㎷':'mV','㎸':'kV','㎹':'MV','㎀':'pA','㎁':'nA','㎂':'µA','㎃':'mA','㎄':'kA','㎺':'pW','㎻':'nW','㎼':'µW','㎽':'mW','㎾':'kW','㎿':'MW','㎐':'Hz','㎑':'kHz','㎒':'MHz','㎓':'GHz','㎔':'THz','㏀':'kΩ','㏁':'MΩ','㎊':'pF','㎋':'nF','㎌':'µF',
'㏖':'mol','㏅':'cd','㎭':'rad','㎮':'rad|s','㎯':'rad|s²','㏛':'sr','㎩':'Pa','㎪':'kPa','㎫':'MPa','㎬':'GPa','㏝':'Wb','㏐':'lm','㏓':'lx','㏃':'Bq','㏉':'Gy','㏜':'Sv','㏆':'C/kg','㏇':'Co.','㏘':'p.m.','㏂':'a.m.','℡':'TEL'}
D3={'0':'### #.# #.# #.# ###','1':'.#. ##. .#. .#. ###','2':'### ..# ### #.. ###','3':'### ..# .## ..# ###','4':'#.# #.# ### ..# ..#','5':'### #.. ### ..# ###','7':'### ..# ..# .#. .#.','8':'### #.# ### #.# ###'}
def cells(a): return {(x,len(a)-1-y) for y,r in enumerate(a) for x,c in enumerate(r) if c=='#'}
def span(kind,big,small,total):
    """획인 칸은 big, 속공간은 small을 바탕으로, total이 되도록 속공간에 가운데부터 고르게 나눈다"""
    n=[big if k else small for k in kind]; f=[i for i,k in enumerate(kind) if not k]
    if total is None: return n
    if not f: f=list(range(len(kind)))
    d=total-sum(n); m=(len(kind)-1)/2; o=sorted(f,key=lambda i:abs(i-m)); i=0
    while d>0: n[o[i%len(o)]]+=1; d-=1; i+=1
    o.reverse(); i=0; g=0
    while d<0 and g<99:
        k=o[i%len(o)]; i+=1; g+=1
        if n[k]>1: n[k]-=1; d+=1
    return n
def grow(a,t,b,W=None,zones=None,H=None,c=None,s=None):
    """뼈대 그림을 키운다. zones: [(줄 수, 높이)] 위에서부터"""
    P=cells(a); w=max(map(len,a)); h=len(a); c=c or t; s=s or b
    col=[any((x,y) in P and ((x,y+1) in P or (x,y-1) in P) for y in range(h)) for x in range(w)]; row=[any((x,y) in P and ((x+1,y) in P or (x-1,y) in P) for x in range(w)) for y in range(h)]
    cw=span(col,t,c,W); rh=[]
    if zones:
        y=0
        for n,q in reversed(zones): rh+=span(row[y:y+n],b,s,q); y+=n
    else: rh=span(row,b,s,H)
    X=[sum(cw[:i]) for i in range(w+1)]; Y=[sum(rh[:i]) for i in range(h+1)]; p=set()
    lone=lambda x,y:not any((x+i,y+j) in P for i,j in((1,0),(-1,0),(0,1),(0,-1)))
    for x,y in P:
        if not lone(x,y): p|=R(X[x],Y[y],X[x+1],Y[y+1])
        elif not any((x+i,y+j) in P for i in(-1,1) for j in(-1,1)): q=max(0,(cw[x]-t)//2); r=max(0,(rh[y]-b)//2); p|=R(X[x]+q,Y[y]+r,X[x]+q+min(t,cw[x]),Y[y]+r+min(b,rh[y]))
    lf=lambda x,y:X[x]+(cw[x]-t)/2      # 세로획의 왼쪽
    for x,y in P:
        for d in(1,-1):      # 빗금으로 이어진 칸: 위 (x+d,y+1)에서 아래 (x,y)까지
            if (x+d,y+1) not in P or (x+d,y) in P or (x,y+1) in P: continue
            x0,x1=lf(x+d,y+1),lf(x,y); y1=Y[y]+(rh[y]-1)/2 if not lone(x,y) else Y[y]; y0=Y[y+1]+(rh[y+1]-1)/2 if not lone(x+d,y+1) else Y[y+2]-1; y0,y1=rd(y0),rd(y1-.01); n=max(1,y0-y1)
            sl=abs(x1-x0)/n; q=max(t,rd(math.hypot(t,b*sl))) if t>1 else 1; q=max(q,math.ceil(sl)) if t>1 else q
            for i in range(n+1): z=rd(x0+(x1-x0)*i/n-(q-t)/2); p|=R(z,y0-i,z+q,y0-i+1)
            if t==1 and sl>1:
                for i in range(n): z0,z1=sorted((rd(x0+(x1-x0)*i/n),rd(x0+(x1-x0)*(i+1)/n))); p|=R(z0+1,y0-i-(i==n),z1,y0-i+1-(i==n))
    return p,sum(cw)
def small(ch,t,b,C,X,D,k):
    """작은 글자. k는 속공간의 너비"""
    if ch in CAPS: a=CAPS[ch]; z=[(7,C)]
    else: q,a=LOWS[ch]; z=([(2,C-X)] if 'a' in q else [])+[(5,X)]+([(2,D)] if 'd' in q else [])
    n=max(map(len,a)); k1,k2=k if isinstance(k,tuple) else (k,max(1,k-1) if t>1 else 1); kk=k1 if n<5 else k2; kk=min(kk,2) if ch in 'scz' else kk
    p,w=grow(a,t,b,None,z,c=kk,s=1)
    if ch=='z':      # 빗금이 가로획의 끝에서 끝까지 가게
        w=2*t+kk; m=X-2*b; p=R(0,0,w,b)|R(0,X-b,w,X)|{(rd((w-t)*(i+.5)/m)+j,b+i) for i in range(m) for j in range(t)}
    lo=-D if ch in LOWS and 'd' in LOWS[ch][0] else 0; return {(x,y+lo) for x,y in p},w
def word(s,t,b,C,X,D,W,ks,sup=(1,1)):
    """너비 W 안에 드는 가장 너른 짜임"""
    best=None
    for k in ks:
        x=0; p=set()
        for c in s:
            if c in '²³': a=D3[{'²':'2','³':'3'}[c]].split(); q,w=grow(a,1 if t<3 else 2,1,c=1,s=1); h=max(y for _,y in q)+1; q={(i,j+C-h+(1 if t>1 else 0)) for i,j in q}; x-=0
            else: q,w=small(c,t,b,C,X,D,k)
            p|={(i+x,j) for i,j in q}; x+=w+1
        best=(p,x-1)
        if x-1<=W: return best
    return best
def mirror(p): a=min(x for x,_ in p); z=max(x for x,_ in p); return {(a+z-x,y) for x,y in p}
def udown(p): a=min(y for _,y in p); z=max(y for _,y in p); return {(x,a+z-y) for x,y in p}
HAND='.....###......... ....##..#........ ##.##...########. ##.#............## ##.#............## ##.#.....#######. ##.#.......##.... ##.#.......##.... ##.#......##..... ##.#......##..... ##.##....##...... ....######.......'
PICS={'♠':'......#...... .....###..... ....#####.... ...#######... ..#########.. .###########. ############# ############# ############# .#####.#####. ..###..#..### ......#...... ....#####....','♣':'.....###..... ....#####.... ....#####.... ....#####.... .###.###.###. ############# ############# ############# ####..#..#### .##...#...##. ......#...... ....#####....',
    '☎':'...#######... .###########. #####...##### ###..###..### ....#####.... ...##...##... ..##.###.##.. ..##.###.##.. .###.###.###. .####...####. .###########. .###########.','☏':'...#######... .##.......##. #...#####...# ###.#...#.### ...#.....#... ...#.###.#... ..#..#.#..#.. ..#..###..#.. .#.........#. .#.........#. .###########.',
    '♨':'...#..#..#... ..#..#..#.... ..#..#..#.... ...#..#..#... ...#..#..#... #.#..#..#...# #...........# ##.........## .##.......##. ..#########.. ....#####....','☞':HAND}
def extra(F):
    """F: t b C X D W(온각 칸) w(소문자 너비) V(대문자 너비) lo(온각 글자틀의 바닥) c(가운데 줄) L(글자 -> (칸, 폭)) jamo(닿자를 상자에) T(작은 글자의 굵기와 높이).
    반환: (비례폭 글자, 온각 글자). 온각은 {글자: 칸}, 비례폭은 {글자: (칸, 폭)}"""
    t,b,C,X,D,W,w,V,lo,c,L=(F[k] for k in('t','b','C','X','D','W','w','V','lo','c','L')); N={}; G={}; mv=lambda p,x,y=0:{(i+x,j+y) for i,j in p}
    def norm(p): m=min(x for x,_ in p); return mv(p,-m),max(x for x,_ in p)-m+1
    def mid(p,y=None): y0=min(j for _,j in p); y1=max(j for _,j in p); return mv(p,0,rd((c if y is None else y)-(y0+y1)/2+.01))
    def full(p): x0=min(i for i,_ in p); x1=max(i for i,_ in p); return mv(p,rd((W-1-x0-x1)/2+.01))
    put=lambda ch,p:N.__setitem__(ch,norm(p))
    # ── 그리스 글자
    for a_,b_ in {**dict(zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ','ABEZHIKMNOPTYX')),'ο':'o'}.items(): N[a_]=(set(L[b_][0]),L[b_][1])
    for ch,(z,a) in GREEK.items():
        n=max(map(len,a)); zn=[(7,C)] if z=='U' else ([(2,C-X)] if 'a' in z else [])+[(5,X)]+([(2,D)] if 'd' in z else [])
        wd=(V if n>4 else V-(1 if t<2 else 2)) if z=='U' else (V if n>4 else w if n>3 else t+max(1,t-1))
        if wd<n and t<2: wd=n
        p,v=grow(a,t,b,wd,zn); N[ch]=({(x,y-(D if 'd' in z else 0)) for x,y in p},v)
    ln,sym,up_=F['ln'],(lambda p,v:{q for q in p|{(v-1-x,y) for x,y in p} if 0<=q[0]<v}),(lambda p,h:{(x,h-1-y) for x,y in p}); vee=lambda v,h:sym(ln(0,h-1,(v-t)/2-F['e'],0),v); odd=lambda v:v+(v-t)%2
    v=L['V'][1]; lam=up_(L['V'][0],C); N['Λ']=(lam,v); N['Δ']=(lam|R(0,0,v,b),v); v=odd(w+(1 if t>1 else 0)); m=(v-t)//2; N['γ']=({(x,y+1) for x,y in vee(v,X-1)}|R(m,-D,m+t,3),v); v=odd(w+1); h=X+D; N['χ']=({(x,y-D) for x,y in sym(ln(0,h-1,v-t,0),v)},v)
    v=odd(w+1); N['λ']=({q for q in ln(0,C-1,v-t,0)|ln((v-t)*.52,rd(C*.46),0,0) if 0<=q[0]<v},v)
    N['ν']=L['v']; N['µ']=N['μ']; N['Ω']=N['Ω']; N['Ω']=N['Ω']; N['κ']=({q for q in L['k'][0] if q[1]<X},L['k'][1]); p,v=L['i']; N['ι']=({q for q in p if q[1]<X},v)
    for ch,q in F.get('over',{}).items(): N[ch]=norm(q)
    # ── 셈과 논리
    e,ew=L['=']; pl,pw=L['+']; py=[y for _,y in e]; bar=lambda y,w_=pw:R(0,y,w_,y+b); cy=rd((min(py)+max(py)+1-b)/2); put('−',bar(cy)); g=max(1,b-1)+(1 if t<3 else 2)
    put('≡',bar(cy)|bar(cy+b+g)|bar(cy-b-g)); til,tw=L['~']; h=max(y for _,y in til)-min(y for _,y in til)+1; y0=min(y for _,y in til); put('≈',mid(mv(til,0,-y0)|mv(til,0,-y0+h+(1 if t<3 else 2)),cy+b/2-.5)); put('∽',mid(mirror(til),cy+b/2-.5))
    dt,dw=L['.']; dh=max(y for _,y in dt)+1; dot=lambda x,y:mv(dt,x,y); top=max(py)+1; put('≒',set(e)|dot(0,top+1+(t>2))|dot(ew-dw,min(py)-dh-1-(t>2))); k=max(2*dw+max(2,t),5); o=(k-dw+1)//2; put('∴',mid(dot(0,0)|dot(k+(k-dw)%2-dw if 0 else 2*o,0)|dot(o,dh+max(1,t-1)+1),cy+b/2-.5)); put('∵',mid(dot(0,dh+max(1,t-1)+1)|dot(2*o,dh+max(1,t-1)+1)|dot(o,0),cy+b/2-.5))
    tt=max(1,t-1) if t>3 else t; put('∥',R(0,-1,tt,C+1)|R(2*tt+(1 if t>1 else 1),-1,3*tt+(1 if t>1 else 1),C+1)); MW=pw+(pw%2==0 and t<2); hh=rd(C*.62)
    v=odd(MW); hv=rd(hh*.94); N['∨']=(mid(vee(v,hv),cy+b/2-.5),v); N['∧']=(up_(N['∨'][0],2*cy+b),v); v=odd(MW+(2 if t>1 else 0)); h=rd(C*.74); q=vee(v,h)|R(0,h-b,v,h); N['∇']=(mid(q,cy+b/2-.5),v)
    q,v=L['V']; y=rd(C*.58); N['∀']=(set(q)|R(min(x for x,j in q if j==y),y,max(x for x,j in q if j==y)+1,y+b),v); N['∝']=F['prop']
    for ch,a in MATH.items():
        if ch in '∧∀∇∝': continue
        n=len(a); H={'⌒':rd(C*.34),'∀':C,'∇':rd(C*.72)}.get(ch,hh); H=max(H,n); p,_=grow(a,t,b,max(MW+(1 if ch in '∇∀' and t>1 else 0),len(a[0])) if ch!='∀' else V,H=H); p=p if ch=='∀' else mid(p,cy+b/2-.5); put(ch,p)
    for ch,q in F.get('over',{}).items(): N[ch]=norm(q)
    for a_,b_ in('∈','∋'),('⊂','⊃'): put(b_,mirror(N[a_][0]))
    put('∩',udown(N['∪'][0])); u=N['⊂'][0]; y=min(j for _,j in u); ub=mv(u,0,1 if t<3 else 2)|R(0,y-b-(0 if t<3 else 0),N['⊂'][1],y-(0 if t<3 else 0)); put('⊆',ub); put('⊇',mirror(ub)); p,v=L['E']; put('∃',mirror(p)); put('∂',mirror(L['6'][0])); put('∑',N['Σ'][0]); put('∏',N['Π'][0]|R(-1,C-b,N['Π'][1]+1,C))
    wide=lambda p:max(max(x for x,y in p if y==j)-min(x for x,y in p if y==j)+1 for j in {y for _,y in p if 1}) if p else 0
    for a_,b_ in('≪','<'),('≫','>'):
        p,v=L[b_]; m=(min(y for _,y in p)+max(y for _,y in p))//2; k=wide({q for q in p if q[1]!=m and q[1]!=m+1})+max(2,t//2+1); put(a_,set(p)|mv(p,k))
    q=max(1,t-1) if t>2 else t; r=t+1+(t>2); I=R(r,-D+1,r+q,C+1)|R(r+q,C+1-b,r+q+r-1,C+1)|R(1,-D+1,r+1,-D+1+b)
    if t>2: I=chip(I,r,-99,r+q,C+1,2,['tl']); I=chip(I,-99,-D+1,r+q,99,2,['br'])
    put('∫',I); put('∬',I|mv(I,r+q+(1 if t<3 else 0))); z=r+q//2; k=q+2 if t>1 else 2; ringy=R(z-k,cy-k+1,z+k+(q%2),cy+k+1)-R(z-k+max(1,q-1),cy-k+1+1,z+k+(q%2)-max(1,q-1),cy+k); ringy=chip(ringy,z-k,cy-k+1,z+k+(q%2),cy+k+1,1,['tl','tr','bl','br']); put('∮',I|ringy)
    put('‼',set(L['!'][0])|mv(L['!'][0],L['!'][1]+1+(t>1)))
    for ch,x,y in('⁇','?','?'),('⁈','?','!'),('⁉','!','?'): put(ch,set(L[x][0])|mv(L[y][0],L[x][1]+1+(t>1)))
    put('‾',R(0,C,V,C+b)); put('⁄',L['/'][0])
    p,v=L['%']; right={(x,y) for x,y in p if y<C*.46 and x>v*.45}; right={q for q in right if q[0]>=min(x for x,y in right if y<=C*.2)}; x0=min(x for x,y in p if y<=1 and x>v*.4); rr={(x,y) for x,y in p if x>=x0 and y<C*.46}; put('‰',set(p)|mv(rr,max(x for x,_ in rr)-x0+2))
    # ── 라틴
    x1=max(1,t-1) if t>2 else t; p,v=L['D']; y=(C-b)//2; k=1 if t<2 else 2; put('Đ',mv(p,k)|R(0,y,t+k+max(1,t//2),y+b)); bb=max(1,b-1); p,v=L['d']; y=X+(C-X-bb)//2+(0 if t>1 else 0); y=min(y,C-1); put('đ',set(p)|R(v-t-(2 if t<2 else t),y,v+(1 if t<3 else 2),y+bb)); p,v=L['H']; y=C-b-max(1,rd(C*.12)); put('Ħ',mv(p,k)|R(0,y,v+2*k,y+bb)); p,v=L['h']; y=X+(C-X-bb)//2; put('ħ',mv(p,k)|R(0,y,t+2*k+1,y+bb))
    for a_,b_ in('Ł','L'),('ł','l'):
        p,v=L[b_]; x0=min(x for x,y in p if y==C//2); m=rd(C*.46); k=1 if t<2 else 2 if t<3 else t//2+2; sl=set().union(*[R(x0+i,m+math.floor((i-(t-1)/2)*.62+.5)-b//2,x0+i+1,m+math.floor((i-(t-1)/2)*.62+.5)-b//2+b) for i in range(-k,t+k)]); put(a_,set(p)|sl)
    p,v=L['T']; y=rd(C*.42); put('Ŧ',set(p)|R(max(0,v//2-t-(t<2)),y,v-max(0,v//2-t-(t<2)),y+bb)); p,v=L['t']; y=max(b+1,rd(X*.4)); put('ŧ',set(p)|R(-1 if t<3 else 0,y,v,y+bb))
    for a_,b_,H in('Ŋ','N',C),('ŋ','n',X): p,v=L[b_]; put(a_,set(p)|R(v-t,-D+b,v,1)|R(v-t-max(1,t-1),-D,v-(1 if t>1 else 0),-D+b))
    for a_,x,y in('Ĳ','I','J'),('ĳ','i','j'): put(a_,set(L[x][0])|mv(L[y][0],L[x][1]+1+(t>1)))
    p,v=L['L']; m=rd(C*.46); put('Ŀ',set(p)|mv(dt,t+(1 if t<2 else 2),m)); p,v=L['l']; put('ŀ',set(p)|mv(dt,max(x for x,y in p if y==m)+(2 if t<2 else 3),m)); N['ĸ']=N['κ']; p,v=L['’']; put('ŉ',set(p)|mv(L['n'][0],v+1)); 
    # ── 작은 글자
    tt,tb,TC,TX,TD,ks=F['T']; s_=lambda ch,k:small(ch,tt,tb,TC,TX,TD,k)
    k1=ks[0][0] if isinstance(ks[0],tuple) else ks[0]; p,v=s_('n',k1 if t<2 else min(k1,2)); put('ⁿ',mv(p,0,C-TX))
    for i,q in enumerate(['i','ii','iii','iv','v','vi','vii','viii','ix','x']):
        x=0; p=set(); g=max(1,t-1)+(t<2)*0
        for a_ in q: p|=mv(L[a_][0],x); x+=L[a_][1]+g
        N[chr(0x2170+i)]=(p,x-g)
    for ch,q in UNIT.items():
        if '|' in q:      # rad/s는 분수 꼴로: 위에 rad, 가로줄, 아래에 s
            a_,b_=q.split('|'); h,x_=F.get('frac',(7,5)); e=max(1,min(2,(W-2*h-2)//3)) if W>2*h+4 else 0; z=[word(q_,tt,1,h,x_,1,W-(tt<2)*0,[2,1] if tt<2 else [3,2,1])[0] for q_ in(a_,b_)]; g=1; y=rd(c-.5); G[ch]=full(mv(z[0],0,y+1+g))|R(1,y,W-1,y+1)|full(mv(z[1],0,y-g-max(j for _,j in z[1])-1)); continue
        lim=rd(W*1.25); p,v=word(q,tt,tb,TC,TX,TD,F.get('lim',W-1),ks)
        if v>lim: p,v=word(q,max(1,tt-1),tb,TC,TX,TD,W,[3,2,1])
        if v>W-(tt>1): N[ch]=(mv(p,0,F.get('ub',0)),v)      # 온각에 안 드는 단위는 제 폭을 준다
        else: G[ch]=full(mv(p,0,F.get('ub',0)))
    for ch,(p,v) in F.get('eighth',{}).items(): N[ch]=(p,v)
    put('ℓ',grow(A('..##. .#..# .#..# .#.#. .##.. ##... .#..# ..##.'),t if t<4 else 3,b if b<3 else 2,None if t<2 else w if t<4 else w-1,[(8,C)])[0])
    # ── 동그라미와 괄호
    ring,par,near=F['ring'],F['par'],F['near']; k1=ks[0][0] if isinstance(ks[0],tuple) else ks[0]; k2=min(k1,2); cT=F.get('cT',(tt,tb,TC,TX,TD)); s_=lambda ch,k:small(ch,*cT,k)
    def into(p,y=None): p=mid(full(p),F.get('rc',c) if y is None else y); return F['tilt'](p) if 'tilt' in F else p
    sit=lambda p:mid(full(p),F.get('rc',c))      # 원 안의 가는 글자는 기울이지 않는다: 획이 한 칸이라 기울이면 속이 뭉갠다
    def circ(q): return (set(ring)-near(q))|q
    for i in range(26):
        u,l=chr(65+i),chr(97+i); kk=F.get('kc',k2); G[chr(0x24B6+i)]=circ(sit(s_(u,kk)[0])); G[chr(0x24D0+i)]=circ(sit(s_(l,kk)[0])); G[chr(0x249C+i)]=set(par)|into(s_(l,kk)[0])
    G['㉿']=circ(sit(s_('K',F.get('kc',k2))[0])); jb=F['jamo']; sw,sh=F['syl']      # 작은 글자 '가'의 너비와 높이
    def ga(j):
        st=max(1,tt); arm=max(1,tt); jw=sw-st-arm-1; p=set(jb(j,(0,0,jw,sh))) if j!='ㅍ' or tt<2 else R(0,0,jw,1)|R(0,sh-tb,jw,sh)|R(1,0,2,sh)|R(jw-2,0,jw-1,sh); return p|R(jw+1,-1,jw+1+st,sh+1)|R(jw+1+st,sh//2-(tb-1)//2,jw+1+st+arm,sh//2-(tb-1)//2+tb)
    for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'): q=sit(ga(j)); G[chr(0x326E+i)]=circ(q); G[chr(0x320E+i)]=set(par)|(mv(into(ga(j)),-1) if 'tilt' in F else q); G[chr(0x3200+i)]=set(par)|into(F['one'](j))
    # ── 도형
    n=W-2 if W%2==0 else W-2; x0=1; y0=lo+(W-n)//2; sq=R(x0,y0,x0+n,y0+n); fr=sq-R(x0+tt,y0+tb,x0+n-tt,y0+n-tb); dk=tt+max(1,tt); H=lambda: {q for q in sq if (q[1]-y0)%(tb+max(1,tb))<tb} if t<3 else {q for q in sq if (q[1]-y0)%(tb*2)<tb}
    vv={q for q in sq if (q[0]-x0)%dk<tt}; hz=H(); m_=max(4,2*tt+1) if t<3 else 6; d1={q for q in sq if (q[0]-x0+q[1]-y0)%m_<max(1,m_//2-(t<3))}; d2={q for q in sq if (q[0]-x0-q[1]+y0)%m_<max(1,m_//2-(t<3))}
    G['▤']=fr|hz; G['▥']=fr|vv; G['▦']=fr|hz|vv if t<3 else fr|{q for q in sq if (q[1]-y0)%(tb*3)<tb or (q[0]-x0)%(tt*3)<tt}; G['▧']=fr|d1; G['▨']=fr|d2; G['▩']=fr|{q for q in sq if (q[0]-x0+q[1]-y0)%m_<1+(t>2) or (q[0]-x0-q[1]+y0)%m_<1+(t>2)}; i=tt+max(1,tt); G['▣']=fr|R(x0+i,y0+i,x0+n-i,y0+n-i)
    di=F['dia']; G['◈']=di(1)-di(1-(.34 if t<3 else .3))|di(.38); ci=F['disc']; o_=ci(1)-ci(1-(.2 if t<3 else .18)); G['◐']=o_|{q for q in ci(1) if q[0]<W/2}; G['◑']=o_|{q for q in ci(1) if q[0]>=W/2}; G['⊙']=o_|ci(.3)
    # ── 그림 기호
    def pic(s,h2=None):
        """열다섯 칸 그림을 온각 크기로 키운다"""
        a=s.split(); n=len(a); m=max(map(len,a)); k=(W-1-(W-1)%1)/max(m,n) if W>18 else 1; P=cells(a)
        if k==1: return mid(full(P),lo+(W-1)/2)
        return mid(full({(x,y) for x in range(rd(m*k)) for y in range(rd(n*k)) if (int(x/k),int(y/k)) in P}),lo+(W-1)/2)
    for ch,q in PICS.items(): G[ch]=pic(q)
    ho=F['hollow']
    if 'suit' in F: G['♠'],G['♣']=F['suit']
    G['♤']=ho(G['♠']); G['♧']=ho(G['♣']); G['☜']=full(mirror(G['☞'])); G['⇔']=F['dbl']; G['￢']=mid(full(L2(N,L,'¬',F)),c)
    nt=R(0,0,t+2,max(2,t))|R(t+2-max(1,t-1),0,t+2,C); G['♩']=full(nt); G['♭']=full(R(0,0,tt,C+1)|R(0,0,tt+max(2,t),tb)|R(tt+max(2,t)-1,tb,2*tt+max(2,t)-1,max(3,t+2))|R(0,max(3,t+2),tt+max(2,t),max(3,t+2)+tb)); G['〃']=mid(full(F['ditto']),c)
    ar=F['arrow']; G.update(ar)
    # ── 남녀, Å
    r=F['circ3']; y=min(j for _,j in r); r=mv(r,0,-y); k=max(x for x,_ in r)+1; y=k//2; G1=set(r)|R(k//2-tt//2,-max(4,tt*2+1)-1,k//2-tt//2+tt,0)|R(k//2-tt//2-max(1,tt),-max(3,tt+2),k//2-tt//2+tt+max(1,tt),-max(3,tt+2)+tb); put('♀',mv(G1,0,C-k)); q=max(3,tt*2); put('♂',set(r)|set().union(*[R(k-1-(tt>1)+i,k-1-(tt>1)+i,k-1-(tt>1)+i+tt,k-(tt>1)+i) for i in range(q)])|R(k-1+q-1-max(2,tt+1),k+q-1-(tt>1)-tb,k-1+q-(tt>1)+tt-1,k+q-1-(tt>1))|R(k-1+q-(tt>1)-1,k+q-1-(tt>1)-max(3,tt+2),k-1+q-(tt>1)+tt-1,k+q-1-(tt>1)))
    if 'Å' in L: N['Å']=N['\u212b']=L['Å']
    # ── 실무에서 자주 찾는 것: 가운데 줄임표, 장음표, 확인 칸과 확인표, 가위표, 편지, 게타, 온각 윗줄
    p,v=L['·']; z=v+max(2,t-1); put('⋯',set(p)|mv(p,z)|mv(p,2*z)); m=rd(C/2) if t<4 else 9; n=3 if t>2 else 2; v=2*n+(1 if t<3 else 1); tr=set().union(*[R(n-1-i,m+2+i,v-n+1+i,m+3+i) for i in range(n)]); put('ː',tr|{(x,2*m-y) for x,y in tr})
    n=W-4 if W>18 else 12; x0=(W-n)//2; y0=rd(lo+(W-n)/2); bx=R(x0,y0,x0+n,y0+n)-R(x0+tt,y0+tb,x0+n-tt,y0+n-tb); G['☐']=bx
    def tick(w_,h_,q): a=rd(w_*.34); return {z for z in set().union(*[R(rd(a+(w_-q-a)*i/(h_-1)),i,rd(a+(w_-q-a)*i/(h_-1))+q,i+1) for i in range(h_)])|set().union(*[R(rd(a-a*i/max(1,rd(h_*.45)-1)),i,rd(a-a*i/max(1,rd(h_*.45)-1))+q,i+1) for i in range(rd(h_*.45))])}
    G['☑']=bx|mid(full(tick(rd(n*(.62 if W>18 else .75)),rd(n*(.5 if W>18 else .58)),max(2,t))),lo+(W-1)/2); G['✔']=mid(full(tick(n+1,rd(n*.8),rd(t*1.6) if t>1 else 3)),lo+(W-1)/2); n-=2 if W>18 else 0; G['✕']=mid(full(set().union(*[R(i,i,i+t,i+1)|R(n-1-i,i,n-1-i+t,i+1) for i in range(n)])),lo+(W-1)/2)
    n=W-2; h=rd(n*.72); x0=1; y0=rd(lo+(W-h)/2); fl={(x,y) for x,y in set().union(*[R(x0+i,y0+h-1-rd(i*.62)-tb,x0+i+1,y0+h-rd(i*.62)) for i in range((n+1)//2)]) if y>=y0}; G['✉']=(R(x0,y0,x0+n,y0+h)-R(x0+tt,y0+tb,x0+n-tt,y0+h-tb))|fl|{(2*x0+n-1-x,y) for x,y in fl}
    h=rd(W*.2); G['〓']=R(1,c+2,W-1,c+2+h)|R(1,c-1-h,W-1,c-1); y0=C+1 if W>18 else C; G['￣']=R(0,y0,W,y0+b)
    return N,G
def L2(N,L,ch,F): return F['neg']
# ───── 벌마다의 치수와 바탕 그림
def cellF(M,S):
    """주사선체와 오락실체: cellroman의 Roman과 Signs에서 끌어온다"""
    E=M.E; t,b,C,W=M.t,M.b,M.C,E.W; thin=t<4; tt,bb=max(2,t-1),max(1,b-1); r=S.r; c=rd(S.cy); cx=W//2; O=S.el; lo=S.lo; G=S.all(); fit,dia=M.fit,M.dia
    near=lambda p:{(x+i,y+j) for x,y in p for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))}
    ri=O(r*.98,r*.98)-O(r*.98-tt,r*.98-bb); H0,H1=lo,lo+W-1; pl=chip(R(0,H0+2,tt,H1)|R(0,H0+2,tt+1,H0+2+bb)|R(0,H1-bb,tt+1,H1),0,H0+2,tt+1,H1,1,['tl','bl']); pr={(W-1-x,y) for x,y in pl}
    def one(j):
        k=6 if thin else 5; hj=k+(1 if j in'ㅊㅎㄹ' else 0); bh=2 if not thin and j not in'ㄹㅌㅊㅎㅋㅂㅈ' else 1 if not thin else 2 if j not in 'ㅎㅊㄹㅌ' else 1; return set(E.jamo(j,(cx-k,c-hj,cx+k+1,c+hj+1),2 if thin else 3,bh,'A'))
    n=rd(W*.3); L_=lambda p:{(W-1-x,y) for x,y in p}; u,d=set(G['↑'][0]),set(G['↓'][0]); cut=rd(lo+(W-1)/2); ud={q for q in u if q[1]>=cut}|{q for q in d if q[1]<cut}
    # 빗금 화살표: 오른쪽 위로 가는 것 하나를 그려 뒤집는다
    m=W-4; y0=lo+2; q=rd(W*.5); ne=set().union(*[R(2+i,y0+i,2+i+t,y0+i+1) for i in range(m-1)])|R(2+m-q,y0+m-b,2+m,y0+m)|R(2+m-t,y0+m-q,2+m,y0+m); ne={(x,y) for x,y in ne if x<2+m}; v=lambda p:{(x,2*lo+W-1-y) for x,y in p}
    ar={'↗':ne,'↖':L_(ne),'↘':v(ne),'↙':L_(v(ne)),'↕':ud}
    g=2; k=rd(W*.3); q=tt+(1 if thin else 2); x1=W-1; dbl=set()
    for i in range(-k,k+1): dbl|=R(x1-abs(i)-q,c+i,x1-abs(i),c+i+1)
    dbl|=L_(dbl); dbl|=R(1+g+1,c+g,W-2-g,c+g+bb)|R(1+g+1,c-g-bb+1,W-2-g,c-g+1)
    sc=S.F; r2=S.r; D_=lambda x,y,a,X,Y:((X-x*r2)/(a*r2))**2+((Y-y*r2)/(a*r2))**2<=1; stem=lambda X,Y,h:abs(X)<=r2*(.07+.2*max(0,(h-Y/r2)/(h+.86))**2.2) and -.86*r2<=Y<=h*r2
    spade=sc(lambda X,Y:(lambda u,v:(u*u+v*v-1)**3-u*u*v**3<=0)(X/(r2*.66),-(Y-r2*.17)/(r2*.66)) or stem(X,Y,0)); club=sc(lambda X,Y:D_(0,.46,.4,X,Y) or D_(-.47,-.14,.4,X,Y) or D_(.47,-.14,.4,X,Y) or (abs(X)<=r2*.2 and -.2*r2<=Y<=.3*r2) or stem(X,Y,0))
    dia3=lambda a_,b_:None
    def eig(a_,b_):
        nm=lambda n,x,top:(lambda p,w_:({(i-min(a for a,_ in p)+x,j) for i,j in p},w_))(*s3(n,top)); s3=lambda n,top:S.num(n,0,top); p,w1=nm(a_,0,C); w_=w1+9; q_,w2=nm(b_,w_,10); sl=dia(w_-1,C-1,w1-2,0,2); return p|q_|(sl-near(near(p))-near(near(q_))),w_+w2
    eighth={ch:eig(a_,'8') for ch,a_ in zip('⅛⅜⅝⅞','1357')}
    neg=R(0,0,W-4,b)|R(W-4-t,-(b+4 if thin else b+3),W-4,0); dt=dia(t+1,b*3,0,0,t); ditto=dt|{(x+t+(3 if thin else 2),y) for x,y in dt}; z=2*t+5 if thin else 2*t+4; c3=chip(R(0,0,z,z)-R(tt,bb,z-tt,z-bb),0,0,z,z,3 if thin else 2,['tl','tr','bl','br']); co=2 if thin else 1
    for a,e_ in(((tt,bb),(1,1)),((z-tt-1,bb),(-1,1)),((tt,z-bb-1),(1,-1)),((z-tt-1,z-bb-1),(-1,-1))):
        for i in range(co):
            for j in range(co-i): c3.add((a[0]+e_[0]*i,a[1]+e_[1]*j))
    q=rd(W*.5); i8,_=G['∞']; a=min(x for x,_ in i8); prop={(x-a,y) for x,y in i8}; w8=max(x for x,_ in prop)+1; k=w8//2+max(2,rd(q*.36)); prop=({(x,y) for x,y in prop if x<k},k)
    return dict(t=t,b=b,C=C,X=M.X,D=M.D,W=W,w=M.w,V=M.W,lo=lo,c=c,L=M.G|{ch:(p,w if w is not None else W) for ch,(p,w) in G.items() if ch not in M.G},T=(2,2,13,9,3,[3,2,1]) if thin else (2,2,11,8,3,[3,2,1]),ln=lambda x0,y0,x1,y1:M.dia(x0,y0,x1,y1),e=.6,prop=prop,ub=3 if thin else 3,kc=3 if thin else 2,
        ring=ri,par=pl|pr,near=near,rc=c,jamo=lambda j,B:E.jamo(j,B,2,2 if thin and j not in 'ㄹㅌㅎㅊㅂㅋㅈㅍ' else 1,'A'),syl=(11,9) if thin else (10,8),one=one,dia=lambda k:S.pg([(0,.95*k),(.95*k,0),(0,-.95*k),(-.95*k,0)]),disc=lambda k:O(r*.84*k,r*.84*k),hollow=lambda p:S.line(p,tt,bb if thin else bb),dbl=dbl,neg=neg,ditto=ditto,arrow=ar,circ3=c3,suit=(spade,club),eighth=eighth,frac=(9,6) if thin else (7,5))
def kiF(L):
    """기운모꼴: 바로 선 틀에 짜고 나중에 기울인다. L은 로마자와 부호(바로 선 것)"""
    import kisign as KI, pixroman as PR; KS=PR.KS; t,b,C,X,D,W=2,1,12,8,3,16; lo=-3; c=5
    near=lambda p:{(x+i,y+j) for x,y in p for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))}; off=lambda y:(y-5)//2
    ci=KI.disc; ri=ci(7.2,7.2)-ci(6.15,6.15); lp={(x,10-i) for i,x in enumerate((4,3,2,1,1,0,0,-1,-1,-1,-1,-1))}; par=lp|{(13-x,9-y) for x,y in lp}
    up=KI.up; rot4=lambda p:{(15-x,9-y) for x,y in p}; mir=lambda p:{(15-x,y) for x,y in p}
    ne=up('....########## ....########## ...........### ..........#### .........##.## ........##..## .......##...## ......##....## .....##.....## ....##........ ...##......... ..##.......... .##........... ##............',1,11); ud=up('.......##....... ......####...... .....######..... ....##.##.##.... ...##..##..##... .......##.......*3 ...##..##..##... ....##.##.##.... .....######..... ......####...... .......##.......',0,10)
    ar={'↗':ne,'↖':mir(ne),'↘':{(x,9-y) for x,y in ne},'↙':mir({(x,9-y) for x,y in ne}),'↕':ud}
    dbl=up('....##....##.... ...##......##... ..############## .##..........##. ##............## .##..........##. ..############.. ...##......##... ....##....##....',0,9); dbl-={(14,7),(15,7)}
    i8=L['∞'][0]; y0=min(y for _,y in i8); prop={(x,y) for x,y in i8 if x<10}
    d_=PR.dia; B=lambda x0,x1,y:R(x0,y,x1,y+1); over={'Λ':d_(4.5,11,0,0)|d_(4.5,11,9,0),'Δ':d_(4.5,11,0,0)|d_(4.5,11,9,0)|B(1,10,0),'γ':d_(0,7,3.5,0)|d_(7,7,3.5,0)|R(3,-3,5,1)|R(4,0,5,2),'χ':d_(0,7,6,-3)|d_(7,7,0,-3),'λ':d_(0,11,7,0)|d_(3,6,0,0),'ν':L['v'][0],'∧':d_(3.5,8,0,1)|d_(3.5,8,7,1),'∨':d_(0,8,3.5,1)|d_(7,8,3.5,1),'∇':d_(0,9,4,1)|d_(8,9,4,1)|B(0,10,9),'∀':d_(0,11,4.5,0)|d_(9,11,4.5,0)|B(2,9,7)}
    def tj(j,B,t=1):      # 기울여 얹을 작은 닿자. ㅅㅈㅊ의 다리는 곧은 틀에서 바로 긋는다
        x0,y0,x1,y1=B
        if j not in 'ㅅㅈㅊ': return set(KS.jamo(j,B,t,1,'A'))
        p=set(); m=(x0+x1-t)/2
        if j=='ㅊ': p|=R(rd(m),y1-1,rd(m)+max(2,t),y1); y1-=1
        if j!='ㅅ': p|=R(x0,y1-1,x1,y1); y1-=1
        h=y1-y0; k=rd(h*.3)
        for i in range(h): p|=R(rd(m+(x0-m)*i/(h-1)),y1-1-i,rd(m+(x0-m)*i/(h-1))+t,y1-i)
        for i in range(k,h): z=m-.5+(x1-t-m+.5)*(i-k+1)/(h-k); p|=R(rd(z),y1-1-i,rd(z)+t,y1-i)
        return p
    sp=up('......##......*2 .....####..... ....######.... ...########... ..##########.. .############. ##############*3 .#####..#####. ..###.##.###.. ......##...... ....######....',1,11); cl=up('.....####..... ....######....*3 .....####..... .###..##..###. ######.#######*2 ##############*2 .###..##..###. ......##...... .....####..... ...########...',1,11)
    cl=up('.....####..... ....######....*3 .....####..... .####.##.####. ##############*4 .####.##.####. ......##...... .....####..... ...########...',1,11)
    return dict(t=t,b=b,C=C,X=X,D=D,W=W,w=8,V=9,lo=lo,c=c,L=L,T=(1,1,9,6,2,[(2,2),(1,2),(2,1),(1,1)]),cT=(1,1,8,6,2),lim=20,over=over,ln=lambda x0,y0,x1,y1:PR.dia(x0,y0,x1,y1),e=0,prop=(prop,10),ub=1,kc=2,ring=ri,par=par,near=near,rc=4.5,tilt=lambda p:{(x+(y-4)//2,y) for x,y in p},jamo=tj,syl=(8,7),one=lambda j:tj(j,(0,0,8 if j in 'ㅍㅅㅈㅊ' else 7,7 if j in 'ㅊㅎㄹㅌ' else 6),1 if j=='ㅍ' else 2),
        dia=lambda k:{(x,y) for x in range(16) for y in range(-3,13) if abs(x-7.5)+abs(y-4.5)<=7.5*k},disc=lambda k:ci(7.1*k,7.1*k),hollow=lambda p:KI.hollow(p,2,1),dbl=dbl,neg=R(0,0,12,1)|R(10,-4,12,0),ditto=R(0,0,2,4)|R(4,0,6,4),arrow=ar,circ3=up('..######.. .##....##. ##......##*5 .##....##. ..######..',0,11),suit=(sp,cl),frac=(6,5))
def dropF(L):
    """방울모꼴: 로마자와 같은 칸. 비례폭 글자만 이것으로 짜고, 온각 글자는 make_pixel에서 크기를 맞추어 앉힌다"""
    from bead import line,Grid; G=Grid(11); up=lambda q:cells(q.split()); over={'∇':up('##### #...# #...# .#.#. .#.#. ..#..'),'∈':up('..### .#... ##### .#... ..###'),'⊂':up('..### .#... #.... .#... ..###'),'∪':up('#...# #...# #...# #...# .###.'),'∠':up('....# ...#. ..#.. .#... #####')}
    return dict(t=1,b=1,C=7,X=5,D=2,W=9,w=4,V=5,lo=-1,c=3,L=L,over=over,T=(1,1,7,5,2,[2,1]),ln=lambda x0,y0,x1,y1:line(x0,y0,x1,y1),e=0,prop=({(0,2),(0,4),(1,1),(1,5),(2,2),(2,4),(3,3),(4,2),(4,4),(5,1),(5,5)}|{(0,3)},6),ring=set(),par=set(),near=lambda p:p,jamo=lambda j,B:set(G.jamo(j,B,1,1,'A')),syl=(7,5),one=lambda j:{(0,0)},dia=lambda k:{(0,0)},disc=lambda k:{(0,0)},hollow=lambda p:p,dbl={(0,0)},neg={(x,0) for x in range(6)}|{(5,-1)},ditto={(0,0),(0,1),(2,0),(2,1)},arrow={},circ3={(0,0)})
# ───── 옛한글 낱자 42자: 한글 틀(grid.Cells)의 낱자를 좁은 칸에 나누어 앉힌다
def oldpx(E):
    import han
    from oldjamo import PAIR,DOWN,VOW
    W,H=E.W,E.H; T,B=E.TV,E.TH; G={}
    def wm(j,t): return 2*t+(3 if t<3 else 3) if j in 'ㅿㆁㆆ' else E.wmin(j,t)
    def hm(j,b): return 3*b+3 if j=='ㆆ' else 2*b+4 if j=='ㆁ' else 2*b+3 if j=='ㅿ' else E.hmin(j,b)
    def one(j,x0,y0,x1,y1,t,b):
        w,h=x1-x0,y1-y0; c=(x0+x1)/2
        if j=='ㅿ':
            p=R(x0,y0,x1,y0+b); n=h-1; k=max(t,rd(math.hypot(t,b*w/2/max(1,n))*.95)) if t>1 else 1
            for i in range(h):
                a=x0+rd((w-k)/2*i/n-.01); z=x1-k-rd((w-k)/2*i/n-.01); p|=R(a,y0+i,a+k,y0+i+1)|R(z,y0+i,z+k,y0+i+1)
            return p
        if j=='ㆁ': k=max(1,rd(h*.16)); m=x0+(w-t)//2; q=t if (w-t)%2==0 else t+1; return set(E.jamo('ㅇ',(x0,y0,x1,y1-k),t,b,'A'))|R(m,y1-k-(1 if t>1 else 0),m+q,y1)
        if j=='ㆆ': g=1 if h<14 else 2; return set(E.jamo('ㅇ',(x0,y0,x1,y1-b-g),t,b,'A'))|R(x0,y1-b,x1,y1)
        return set(E.jamo(j,(x0,y0,x1,y1),t,b,'A'))
    def put(js,w,h,x,y):
        n=len(js); g=1 if T<3 else 2; t=T; b=B
        while t>1 and sum(wm(j,t) for j in js)+g*(n-1)>w: t-=1
        if T>2 and t==1: g=1; t=2
        while b>1 and max(hm(j,b) for j in js)>h: b-=1
        b=min(b,t+1); ws=[wm(j,t) for j in js]; left=w-g*(n-1)-sum(ws); k=[1.35 if j in 'ㅁㅂㅇㅎㅍㅅㅈㅊㅿㆁㆆ' else 1 for j in js]
        if left<0: left=0
        add=[rd(left*a/sum(k)) for a in k]; i=0
        while sum(add)>left: add[add.index(max(add))]-=1
        while sum(add)<left: add[i%n]+=1; i+=1
        if n==2 and js[0]==js[1] and add[0]!=add[1]: add=[min(add)]*2
        p=set()
        for j,a,q in zip(js,ws,add): p|=one(j,x,y,x+a+q,y+h,t,b); x+=a+q+g
        return p
    def mid(p):
        xs=[x for x,_ in p]; ys=[y for _,y in p]; dx=math.floor((W-1-max(xs)-min(xs))/2); dy=math.floor((H-1-max(ys)-min(ys))/2); return frozenset((x+dx,y+dy) for x,y in p)
    for j,js in PAIR.items(): n=len(js); w=rd(W*(.8 if n==1 else .94 if n==2 else 1)); h=rd(H*(.76 if not set(js)&set('ㅎㆆㆁ') else .86)); G[j]=mid(put(js,w,h,0,0))
    for j,a in DOWN.items():
        w=rd(W*(.8 if a!='ㅃ' else .94)); g=1 if T<3 else 2; lo=max(hm('ㅇ',1 if B<3 else 2),rd(H*.4)); hi=H-lo-g; hi=max(hi,hm(a if a!='ㅃ' else 'ㅂ',1)); lo=H-g-hi; v=rd(w*.74); v+=(w-v)%2; G[j]=mid(put([a],w,hi,0,lo+g)|put(['ㅇ'],v,lo,(w-v)//2,0))
    p=set(E.alone('ㅣ')); k=max(T,B)+1 if T>1 else 1; y=(H-k)//2; dt=lambda x:chip(R(x,y,x+k,y+k),x,y,x+k,y+k,1,['tl','tr','bl','br']) if k>3 else R(x,y,x+k,y+k); G['ㆍ']=frozenset(dt((W-k)//2)); x=min(i for i,_ in p); g=max(2,T); d=(k+g)//2; G['ㆎ']=frozenset({(i+d,j) for i,j in p}|dt(x+d-g-k))      # 아래아
    for j,a in VOW.items():
        han.CV[j]=a
        try: r=dict(E.rows('ㅇ',j,'')); q=E.cols('ㅇ',j,'',r); o=(q['x0'],r['c0'],q['x1'],r['c1']); G[j]=mid((E.beam('ㅇ','',r,q,o) if r['hv'] else set())|(E.stem('ㅇ',j,'',r,q,o) if r['vv'] else set()))
        finally: del han.CV[j]
    return G
# 기운모꼴에서 바로 세우는 글자(도형, 원, 화살표, 그림)
UPR=set('ː☐☑✔✕✉〓￣▤▥▦▧▨▩▣◈◐◑⊙♠♤♣♧☎☏♨☞☜♩♭⇔↗↖↘↙↕♀♂∮㉿')|{chr(i) for a,b in((0x249C,0x24EA),(0x3200,0x321C),(0x326E,0x327C)) for i in range(a,b)}
