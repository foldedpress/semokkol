"""벡터 벌의 세 번째 부호 묶음: 셈과 논리, 단위, 동그라미와 괄호 속 글자, 그림 기호, 로마 숫자 소문자, 그 밖의 라틴 글자.
앞선 두 묶음(signs, more)이 벌마다의 꼴로 바꾼 뒤의 윤곽을 재료로 쓴다"""
import math
from vec import *
from signs import mv,poly,inner,AX,gash
from greek import greek
UNIT={'㎕':'µl','㎖':'ml','㎗':'dl','㎘':'kl','㏄':'cc','㎣':'mm³','㎤':'cm³','㎥':'m³','㎦':'km³','㎙':'fm','㎚':'nm','㎛':'µm','㎜':'mm','㎝':'cm','㎞':'km','㎟':'mm²','㎠':'cm²','㎡':'m²','㎢':'km²','㏊':'ha','㎍':'µg','㎎':'mg','㎏':'kg','㏏':'kt','㎈':'cal','㎉':'kcal','㏈':'dB','㎧':'m/s','㎨':'m/s²',
'㎰':'ps','㎱':'ns','㎲':'µs','㎳':'ms','㎴':'pV','㎵':'nV','㎶':'µV','㎷':'mV','㎸':'kV','㎹':'MV','㎀':'pA','㎁':'nA','㎂':'µA','㎃':'mA','㎄':'kA','㎺':'pW','㎻':'nW','㎼':'µW','㎽':'mW','㎾':'kW','㎿':'MW','㎐':'Hz','㎑':'kHz','㎒':'MHz','㎓':'GHz','㎔':'THz','㏀':'kΩ','㏁':'MΩ','㎊':'pF','㎋':'nF','㎌':'µF',
'㏖':'mol','㏅':'cd','㎭':'rad','㎮':'rad/s','㎯':'rad/s²','㏛':'sr','㎩':'Pa','㎪':'kPa','㎫':'MPa','㎬':'GPa','㏝':'Wb','㏐':'lm','㏓':'lx','㏃':'Bq','㏉':'Gy','㏜':'Sv','㏆':'C/kg','㏇':'Co.','㏘':'p.m.','㏂':'a.m.','℡':'TEL'}
SYL='가나다라마바사아자차카타파하'
def extra(st,LT,E,SM,M,H,A,XH,syl,alone,blade,s2,slant=0):
    """LT E M: 앞선 묶음(글자 -> (윤곽들, 폭)), SM: 줄여 쓰는 굵은 작은 판, syl: 글자 -> 윤곽, blade: 질주체의 왼쪽 끝. 반환: 글자 -> (윤곽들, 폭 또는 None)"""
    t,h=st.tv,st.th; tri=st.kind=='tri'; cir=st.circle; C=700; hy=AX; cx,cy=A/2,350; big=t>100; G={}
    g=min(t,106 if big else 92); gh=min(h,96 if big else 84); ph=min(h,120); lt=max(34,min(t*.7,64)); s=min(t,92 if big else 74)
    bd=lambda ps:union(ps).bounds; L=lambda pts,w=g,y=None:line(pts,w,w,st,y); flip=lambda ps,w:[orient(p.transform(-1,0,0,1,w,0)) for p in ps]; ud=lambda ps,y:[orient(p.transform(1,0,0,-1,0,y)) for p in ps]; half=lambda ps,w,y:[orient(p.transform(-1,0,0,-1,w,y)) for p in ps]
    def cen(ps,x=cx,y=None): b=bd(ps); return mv(ps,x-(b[0]+b[2])/2,0 if y is None else y-(b[1]+b[3])/2)
    get=lambda c:M.get(c) or E.get(c) or LT[c]
    dot=lambda x,y,k=1:(lambda b:mv(LT['.'][0],x-(b[0]+b[2])/2*k,y-(b[1]+b[3])/2*k,k))(bd(LT['.'][0])); b=bd(LT['.'][0]); dr=(b[2]-b[0])/2
    octa=lambda x,y,r:poly([(x+r*a,y+r*b) for a,b in((.414,1),(1,.414),(1,-.414),(.414,-1),(-.414,-1),(-1,-.414),(-1,.414),(-.414,1))]); gem=lambda x,y,r:poly([(x,y+r*1.2),(x+r*1.2,y),(x,y-r*1.2),(x-r*1.2,y)])
    ball=(lambda x,y,r:ell(x,y,r,r)) if cir else gem if tri else octa; ring=lambda x,y,r,w:minus(ball(x,y,r),ball(x,y,r-w))
    G.update(greek(st,LT,E,XH)); SG=greek(s2,SM,{'µ':E['µ']},XH) if SM is not LT else G
    # ── 셈
    bar=lambda x0,y0,x1,y1:blade(rect(x0,y0,x1,y1))
    G['−']=([bar(0,hy-ph/2,400,hy+ph/2)],400)
    ps,w=LT['~']; b=bd(ps); k=.8; H_=(b[3]-b[1])*k; gap=max(40,ph*.42); G['≈']=(mv([p.transform(1,0,0,k,0,0) for p in ps],0,hy+gap/2-b[1]*k)+mv([p.transform(1,0,0,k,0,0) for p in ps],0,hy-gap/2-H_-b[1]*k),w); G['∽']=(flip(ps,w),w)
    q=min(ph,82 if big else 70); d=q+max(52,q*.72); G['≡']=([bar(0,hy+i*d-q/2,400,hy+i*d+q/2) for i in(-1,0,1)],400)
    ps,w=LT['=']; b=bd(ps); z=.8; e=dr*z; G['≒']=(ps+dot(b[0]+e,b[3]+44+e,z)+dot(b[2]-e,b[1]-44-e,z),w)
    w=max(400,dr*6.2); G['∴']=(dot(dr,hy-150)+dot(w-dr,hy-150)+dot(w/2,hy+170),w); G['∵']=(dot(dr,hy+150)+dot(w-dr,hy+150)+dot(w/2,hy-170),w)
    G['∥']=([rect(0,-40,s,C+40),rect(s+max(80,s),-40,2*s+max(80,s),C+40)],2*s+max(80,s)); G['∠']=([L([(330,hy+250),(30,hy-200),(440,hy-200)],g,(hy-200-g/2,hy+230))],450); G['⊥']=([bar(0,hy-230,440,hy-230+gh),rect(220-g/2,hy-230,220+g/2,hy+230)],440)
    if cir: q=[clip(minus(ell(240,hy-90,240,240),ell(240,hy-90,240-g,240-g)),rect(-9,hy-90,600,999))]
    else: q=[L([(g*.4,hy-200),(130,hy+90,'r'),(370,hy+90,'r'),(500-g*.4,hy-200)] if not tri else [(0,hy-180),(250,hy+120),(500,hy-180)],g,(hy-110,hy+400))]
    b=bd(q); G['⌒']=(mv(q,-b[0]),b[2]-b[0])
    ps,w=LT['6']; G['∂']=(flip(ps,w),w); G['∇']=([inner(poly([(0,C),(640,C),(320,0)]),g*.9)],640)
    for a,b_,c in('≪','≫','<'),: ps,w=LT[c]; x=g*1.35+64; q=mv([p.transform(.86,0,0,.9,0,hy*.1) for p in ps],0)+mv([p.transform(.86,0,0,.9,0,hy*.1) for p in ps],x); b=bd(q); q=mv(q,-b[0]); w=b[2]-b[0]; G[a]=(q,w); G[b_]=(flip(q,w),w)
    q=min(g,92 if big else 76); r=168-q/2; ps=L([(620,hy+r),(500,hy+r),(300,hy-r),(g*.5,hy-r),(g*.5,hy+r),(300,hy+r),(500,hy-r),(620,hy-r)] if not cir and not tri else [(640,hy+r),(330,hy-r+40),(q*.72,hy),(330,hy+r-40),(640,hy-r)] if tri else [(620,hy+r)],q,(hy-r-q/2,hy+r+q/2))
    if cir: u=r+q/2; ps=union([minus(ell(u,hy,u,u),ell(u,hy,u-q,u-q)),clip(line([(u-9,hy+r),(u+50,hy+r),(u+190,hy-r),(u+340,hy-r)],q,q,st),rect(u,0,u+330,999)),clip(line([(u-9,hy-r),(u+50,hy-r),(u+190,hy+r),(u+340,hy+r)],q,q,st),rect(u,0,u+330,999))]); ps=minus(ps,ell(u,hy,u-q,u-q))
    b=bd([ps]); G['∝']=(mv([ps],-b[0]),b[2]-b[0])
    w=max(300,g*2.9); q=min(g,96 if big else 76); I=strokes([[(1,.87),(1,1,'r'),(.5,1,'r'),(.5,0,'r'),(0,0,'r'),(0,.13)]] if not tri else [[(1,1),(.62,.94),(.38,.06),(0,0)]],(0,-120,w,C+110),q,q,st); b=bd(I); I=mv(I,-b[0]); w=b[2]-b[0]
    G['∫']=(I,w); x=w*.5+q*.62; G['∬']=(I+mv(I,x),w+x); r=q*.5+92; G['∮']=(mv(I,max(0,r-w/2))+[ring(max(w/2,r),hy-6,r,q*.62)],max(w,2*r))
    y0,y1=hy-225,hy+225; w=430
    if cir: from bold import Orb; U=[Orb().half(0,y0,w,y1,g,gh,'l')]
    elif tri: U=[L([(w+99,y1-g/2),(w*.42,y1-g/2),(g*.6,hy),(w*.42,y0+g/2),(w+99,y0+g/2)],g)]; U=[clip(U[0],rect(-9,y0-9,w,y1+9))]
    else: U=strokes([[(1,1),(0,1,'r'),(0,0,'r'),(1,0)]],(0,y0,w,y1),g,gh,st)
    G['⊂']=(U,w); G['⊃']=(flip(U,w),w); q=U+[rect(g*.5,hy-gh*.42,w-20,hy+gh*.42)]; G['∈']=(q,w); G['∋']=(flip(q,w),w); V=[p.transform(1,0,0,.8,0,hy*.2+86) for p in U]; b=bd(V); q=V+[bar(0,b[1]-46-gh*.8,w,b[1]-46)]; G['⊆']=(q,w); G['⊇']=(flip(q,w)[:-1]+q[-1:],w)
    R=[orient(p.transform(0,1,1,0,-y0,hy-w/2)) for p in U]; w=y1-y0; G['∪']=(R,w); G['∩']=(ud(R,2*hy),w); q=[L([(g*.2,y0-60),(225,y1-g*.55),(450-g*.2,y0-60)],g,(y0,y1+60))]; b=bd(q); q=mv(q,-b[0]); G['∧']=(q,b[2]-b[0]); G['∨']=(ud(q,2*hy),b[2]-b[0])
    ps,_=E['⇒']; b=bd(ps); m=(b[0]+b[2])/2-40; a=clip(union(ps),rect(m,-999,2999,999)); G['⇔']=(mv([union([a]+flip([a],2*m))],0),None); G['￢']=(E['¬'][0],None)
    if tri: ps,w=LT['A']; G['∀']=(half(ps,w,C),w)
    else: ps,w=LT['V']; y=C*.6; q=w*.24*(C-y)/C; G['∀']=([union(ps),rect(w*.5*(1-y/C)+g*.5,y-gh/2,w-w*.5*(1-y/C)-g*.5,y+gh/2)],w)
    ps,w=LT['E']; G['∃']=(flip(ps,w),w)
    if cir: G['∃']=(flip(Orb().half(0,0,470,C,t,h,'l') if isinstance(Orb().half(0,0,470,C,t,h,'l'),list) else [Orb().half(0,0,470,C,t,h,'l'),rect(t*.5,C/2-h/2,440,C/2+h/2)],470),470)
    w=540; q=min(t,120); G['∑']=([L([(w+60,C+60-gh/2),(q*.62,C+60-gh/2),(w*.56,cy),(q*.62,gh/2-60),(w+60,gh/2-60)],gh)],w); G['∑']=([clip(G['∑'][0][0],rect(-99,-60,w,C+60))],w); G['∏']=([bar(0,C+60-gh,620,C+60),rect(66,-60,66+q,C+60-9),rect(554-q,-60,554,C+60-9)],620)
    G['〃']=(cen([p.transform(1.15,0,0,1.15,0,0) for p in E['″'][0]],cx,cy),None); G['Å']=E['Å']; r=205; q=min(t,104 if big else 74); G['♂']=([ring(r,r-30,r,q),L([(r*1.62,r*1.62-30),(560,540)],q),rect(560+q*.4-250,600-q*.1,560+q*.4,600+q*.8),rect(560-q*.5,600+q*.8-250,560+q*.4,600+q*.8)],560+q*.4); G['♀']=([ring(r,C-r+30,r,q),rect(r-q/2,-60,r+q/2,C-2*r+44),rect(r-165,80,r+165,80+min(gh,q))],2*r)
    ps,w=LT['%']; cs=[c for c in union(ps).contours if c.bounds[0]>w*.45 and c.bounds[3]<C*.66]; o=Path(); [c.draw(o.getPen()) for c in cs]; b=o.bounds; x=b[2]-b[0]+max(34,g*.4); G['‰']=(ps+[orient(o).transform(1,0,0,1,x,0)],w+x)
    G['⊙']=([ring(475,350,385,min(g,74 if big else 58)),ball(475,350,86)],None); k=.5; f=max(34,min(t*.62,60))
    for a,x,y in('⅛','1','8'),('⅜','3','8'),('⅝','5','8'),('⅞','7','8'): x1=SM[x][1]*k; sl=clip(line([(x1-75,-200),(x1+245,C+200)],f,f,st),rect(-300,0,2000,C)); G[a]=(mv(SM[x][0],0,C*(1-k),k)+[sl]+mv(SM[y][0],x1+170,0,k),x1+170+SM[y][1]*k)
    k=.54; G['ⁿ']=(mv(SM['n'][0],0,C-XH*k,k),SM['n'][1]*k); G['‾']=([bar(0,C+40,480,C+40+min(ph,84))],480); G['⁄']=([clip(line([(-75,-200),(245,C+200)],g,g,st),rect(-300,0,2000,C))],170)
    for a,x,y in('‼','!','!'),('⁇','?','?'),('⁈','?','!'),('⁉','!','?'): z=max(40,g*.5); G[a]=(LT[x][0]+mv(LT[y][0],LT[x][1]+z),LT[x][1]+z+LT[y][1])
    # ── 로마 숫자 소문자
    for i,q in enumerate(['i','ii','iii','iv','v','vi','vii','viii','ix','x']):
        x=0; o=[]; gp=max(44,t*.4)
        for c in q: o+=mv(LT[c][0],x); x+=LT[c][1]+gp
        G[chr(0x2170+i)]=(o,x-gp)
    # ── 단위: 온각 안에 되도록 크게
    mu=union([union(SM['u'][0]),rect(0,-185,SM['l'][0] and min(s2.tv,SM['u'][1]/2.4),XH*.6)])
    def word(s,wide):      # 높이는 KY 하나로 맞추고, 넓은 것만 옆으로 누른다
        S_=SM; x=0; o=[]; gp=40 if big else 34
        for c in s:
            if c in '²³': ps,w=SM[{'²':'2','³':'3'}[c]]; z=.56; b=bd(ps); o+=mv(ps,x-gp*.3-b[0]*z,C-C*z+34,z); x+=(b[2]-b[0])*z+gp*.7; continue
            ps,w=([mu],SM['u'][1]) if c=='µ' else SM.get(c) or SG.get(c) or LT.get(c) or E.get(c); b=bd(ps); o+=mv(ps,x-b[0]); x+=b[2]-b[0]+gp
        w=x-gp; ky=.76; kx=min(ky,wide/w)
        if kx<ky*.7: ky=kx/.7
        return [p.transform(kx,0,0,ky,0,0) for p in o],w*kx
    for a,q in UNIT.items():
        if any(c not in LT and c not in E and c not in G and c not in '²³' for c in q): continue
        ps,w=word(q,A-70); G[a]=(cen(ps),None)
    w=300; q=min(g,96); G['ℓ']=(strokes([[(0,.28),(1,.68,'r'),(1,1,'r'),(.34,1,'r'),(.34,0,'r'),(1,0,'r'),(1,.1)]],(0,0,w,C),q,min(gh,q),st),w) if not tri else ([L([(-40,130),(270,470),(200,C-40),(110,C-120),(120,60),(300,60)],q,(0,C))],300); b=bd(G['ℓ'][0]); G['ℓ']=(mv(G['ℓ'][0],-b[0]),b[2]-b[0])
    # ── 동그라미와 괄호 속 글자
    O=M['①'][0][0]; kr=.78 if tri else .92; P=M['⑴'][0][:2]; b=P[0].bounds; room=A-2*b[2]-20
    def into(ps,w,hh,k0): b=bd(ps); k=min(k0,w/(b[2]-b[0]),hh/(b[3]-b[1])); return cen(mv(ps,0,0,k),cx,cy)
    for i in range(26):
        u,l=chr(65+i),chr(97+i); desc=l in 'gjpqy'; G[chr(0x24B6+i)]=([O]+into(SM[u][0],500*kr,430*kr,.62),None); G[chr(0x24D0+i)]=([O]+into(SM[l][0],500*kr,460*kr,.66),None); G[chr(0x249C+i)]=(P+into(SM[l][0],room,560,.8),None)
    ring_=O
    for i,c in enumerate(SYL): p=syl(c); G[chr(0x326E+i)]=([ring_]+into([p],500*kr,480*kr,.58),None); G[chr(0x320E+i)]=(P+into([p],room,620,.62),None)
    for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'): G[chr(0x3200+i)]=(P+into([alone(j,1 if big else 1.3)],room,520,.66),None)
    G['㉿']=([O]+into(SM['K'][0],460*kr,430*kr,.62),None)
    # ── 도형
    sq=lambda a,b_:rect(cx-a,cy-b_,cx+a,cy+b_); W_=380; k=max(34,min(t*.55,56)); box=minus(sq(W_,W_),sq(W_-k,W_-k)); n=4 if big else 5; pit=2*(W_-k)/(n*2+1)
    hz=[rect(cx-W_+9,cy-W_+k+pit*(2*i+1),cx+W_-9,cy-W_+k+pit*(2*i+2)) for i in range(n)]; vt=[orient(p.transform(0,1,-1,0,cx+cy,cy-cx)) for p in hz]
    dg=[clip(line([(cx-900+i*pit*2.83,cy-900),(cx+900+i*pit*2.83,cy+900)],pit*1.0,pit*1.0,S(pit,pit,'sharp',0)),sq(W_-9,W_-9)) for i in range(-n*2,n*2+1)]; dg=[p for p in dg if abs(p.area)>400]
    G['▤']=([union([box]+hz)],None); G['▥']=([union([box]+vt)],None); G['▦']=([union([box]+hz+vt)],None); G['▨']=([union([box]+dg)],None); G['▧']=([union(flip([box]+dg,A))],None); G['▩']=([union([box]+dg+flip(dg,A))],None)
    G['▣']=([box,sq(W_-k-max(60,k*1.3),W_-k-max(60,k*1.3))],None); ps=cen(E['◇'][0],cx,cy); G['◈']=(ps+cen(mv(E['◆'][0],0,0,.46),cx,cy),None); r=385; disc=ell(cx,cy,r,r); rg=minus(disc,ell(cx,cy,r-k,r-k)); G['◐']=([union([rg,clip(disc,rect(0,-99,cx,999))])],None); G['◑']=([union([rg,clip(disc,rect(cx,-99,A,999))])],None)
    # ── 가는 선과 굵은 선이 만나는 선그림: 위 아래 왼쪽 오른쪽의 굵기
    X0,X1,Y0,Y1=0,A,-240,880; my=(Y0+Y1)/2; t1=max(34,min(t*.6,62)); W2={0:0,1:t1/2,2:t1*2.1/2}
    MIX='┍0102 ┎0201 ┑0120 ┒0210 ┕1002 ┖2001 ┙1020 ┚2010 ┝1102 ┞2101 ┟1201 ┠2201 ┡2102 ┢1202 ┥1120 ┦2110 ┧1210 ┨2210 ┩2120 ┪1220 ┭0121 ┮0112 ┯0122 ┰0211 ┱0221 ┲0212 ┵1021 ┶1012 ┷1022 ┸2011 ┹2021 ┺2012 ┽1121 ┾1112 ┿1122 ╀2111 ╁1211 ╂2211 ╃2121 ╄2112 ╅1221 ╆1212 ╇2122 ╈1222 ╉2221 ╊2212'
    for m in MIX.split():
        u,d,l,r=map(int,m[1:]); hh=W2[max(l,r)]; hv=W2[max(u,d)]; ps=[rect(cx-hv,my-hh,cx+hv,my+hh)]
        if l: ps.append(rect(X0,my-W2[l],cx,my+W2[l]))
        if r: ps.append(rect(cx,my-W2[r],X1,my+W2[r]))
        if u: ps.append(rect(cx-W2[u],my,cx+W2[u],Y1))
        if d: ps.append(rect(cx-W2[d],Y0,cx+W2[d],my))
        G[m[0]]=(ps,None)
    # ── 카드 무늬
    hp=cen(E['♥'][0],cx,cy)[0]; b=hp.bounds; k=.9; sp=hp.transform(k,0,0,-k,cx*(1-k),b[3]+k*b[1]+(b[3]-b[1])*(1-k)*0+0); bb=sp.bounds; sp=sp.transform(1,0,0,1,0,b[3]+40-bb[3]); stem=poly([(cx-34,cy+60),(cx+34,cy+60),(cx+70,-20),(cx+150,-40),(cx-150,-40),(cx-70,-20)])
    G['♠']=([union([sp,stem])],None); G['♤']=([inner(union([sp,stem]),min(g*.62,52))],None); c=lambda x,y,q:ball(x,y,q); q=178 if not tri else 158; cl=union([c(cx,540,q),c(cx-205,262,q),c(cx+205,262,q),rect(cx-60,200,cx+60,520),stem]); G['♣']=([cl],None); G['♧']=([inner(cl,min(g*.58,48))],None)
    # ── 화살표
    def turn(p,a): c_,s_=math.cos(a),math.sin(a); return orient(p.transform(c_,s_,-s_,c_,cx-c_*cx+s_*cy,cy-s_*cx-c_*cy))
    ar=cen(LT['→'][0],cx,cy)[0]; G['↕']=([turn(cen(E['↔'][0],cx,cy)[0],math.pi/2)],None)
    up=lambda p:p.transform(1,0,-slant,1,slant*cy,0)
    ne=turn(ar,math.pi/4)
    for a,(sx,sy) in zip('↗↖↘↙',((1,1),(-1,1),(1,-1),(-1,-1))): G[a]=([up(orient(ne.transform(sx,0,0,sy,cx*(1-sx),cy*(1-sy))))],None)
    if slant:
        for a in '↕': G[a]=([up(G[a][0][0])],None)
    # ── 음표, 온천, 전화, 손가락
    q=min(t,76); hd=lambda x,y:ell(x,y,128,98); G['♩']=(cen([hd(128,80),rect(256-q,80,256,C+40)],cx,cy),None); G['♭']=([rect(0,0,q,C+90)]+strokes([[(0,0),(1,.5,'r'),(1,1,'r'),(0,1)]] if not cir else [[(0,0),(1,.4,'r'),(1,1,'r'),(0,1)]],(0,0,270,380),q,q,st),None); G['♭']=(cen([clip(union(G['♭'][0]),rect(0,0,999,C+90))],cx,cy),None)
    q=max(40,min(t*.6,70)); wv=lambda x:line([(x-30,290),(x-30,330),(x+34,430),(x-30,540),(x+34,650),(x+34,690)],q,q,st); G['♨']=([clip(minus(ell(cx,230,390,270),ell(cx,262,390-q*1.05,236)),rect(0,-99,A,258))]+[wv(cx+i*190) for i in(-1,0,1)],None)
    hs=poly([(cx-400,470),(cx-400,600),(cx-270,735),(cx+270,735),(cx+400,600),(cx+400,470),(cx+200,470),(cx+180,575),(cx-180,575),(cx-200,470)]); bo=poly([(cx-150,530),(cx+150,530),(cx+190,425),(cx+330,250),(cx+330,-20),(cx-330,-20),(cx-330,250),(cx-190,425)]); ph_=[hs,minus(bo,ball(cx,220,120))]; G['☎']=(ph_+[ball(cx,220,58)],None); q=min(g*.6,44); G['☏']=([inner(hs,q),inner(bo,q),ring(cx,220,122,q)],None)
    fin=[rect(cx-60,462,cx+400,572),rect(cx-60,352,cx+170,444),rect(cx-60,246,cx+150,334),rect(cx-60,140,cx+110,228)]; palm=poly([(cx-250,140),(cx-40,140),(cx-40,572),(cx+60,572),(cx+60,610),(cx-60,700),(cx-120,700),(cx-120,640),(cx-250,540)]); hnd=union(fin+[palm]); cuff=rect(cx-390,100,cx-290,580); G['☞']=([minus(hnd,union([rect(cx-20,444,cx+600,462),rect(cx-20,334,cx+600,352),rect(cx-20,228,cx+600,246)])),cuff],None); G['☜']=(flip(G['☞'][0],A),None)
    # ── 그 밖의 라틴 글자
    b1=min(h,82); ps,w=E['Ð']; G['Đ']=(ps,w); ps,w=LT['d']; x=50; G['đ']=(ps+[bar(w-t*1.0-170,C-150-b1*.6,w+x,C-150+b1*.4)],w+x); ps,w=LT['H']; G['Ħ']=(mv(ps,44)+[bar(0,C*.72-b1*.35,w+88,C*.72+b1*.35)],w+88); ps,w=LT['h']; G['ħ']=(mv(ps,60)+[bar(0,C-150-b1*.5,t+190,C-150+b1*.4)],w+60)
    ps,w=LT['L']; q=min(g,88); G['Ł']=(mv(ps,50)+[L([(-20,C*.36),(50+t+130,C*.62)],q,None)],w+50); b=bd(G['Ł'][0]); G['Ł']=(mv(G['Ł'][0],-b[0]),b[2]-b[0]); ps,w=LT['l']; b=bd(ps); x=70; q_=[L([(-30,C*.36),(x+min(t,b[2]-b[0])+50,C*.62)],q,None)]; G['ł']=(mv(ps,x)+q_,w+x); b=bd(G['ł'][0]); G['ł']=(mv(G['ł'][0],-b[0]),b[2]-b[0])
    ps,w=LT['T']; G['Ŧ']=(ps+[bar(w*.14,C*.4-b1*.4,w*.86,C*.4+b1*.4)],w); ps,w=LT['t']; G['ŧ']=(ps+[bar(-20,XH*.42-b1*.4,max(t+130,w*.86),XH*.42+b1*.4)],w); b=bd(G['ŧ'][0]); G['ŧ']=(mv(G['ŧ'][0],-b[0]),b[2]-b[0])
    for a,c,H_ in('Ŋ','N',C),('ŋ','n',XH): ps,w=LT[c]; q=min(t,w/2.6); G[a]=(ps+[rect(w-q,-150,w,20),bar(w-q-110,-190,w,-190+min(h,90))],w)
    for a,x,y in('Ĳ','I','J'),('ĳ','i','j'): z=max(50,t*.5); G[a]=(LT[x][0]+mv(LT[y][0],LT[x][1]+z),LT[x][1]+z+LT[y][1])
    for a,c in('Ŀ','L'),('ŀ','l'): ps,w=LT[c]; b=bd(ps); x=max(w,t+50+2*dr); G[a]=(ps+dot(t+44+dr,hy+40),x)
    ps,w=LT['k']; G['ĸ']=([clip(union(ps),rect(-9,-9,w+9,XH))],w); ps,w=LT['’']; z=30; G['ŉ']=(ps+mv(LT['n'][0],w+z),w+z+LT['n'][1])
    # ── 실무에서 자주 찾는 것: 가운데 줄임표, 편지, 확인 칸, 굵은 확인표와 가위표, 장음표, 게타, 온각 윗줄
    p,w=LT['·']; b=bd(p); G['⋯']=(sum((mv(p,i*max(w*1.85,w+64)) for i in range(3)),[]),w+2*max(w*1.85,w+64))
    z=max(78,min(dr*1.3,104)); m=AX; e=z*.42; G['ː']=([poly([(0,m+e+z*1.5),(2*z,m+e+z*1.5),(z,m+e)]),poly([(0,m-e-z*1.5),(z,m-e),(2*z,m-e-z*1.5)])],2*z)
    k=min(t,92) if big else max(34,min(t*.82,66)); W_,H_=410,300; box=minus(rect(cx-W_,cy-H_,cx+W_,cy+H_),rect(cx-W_+k,cy-H_+k,cx+W_-k,cy+H_-k)); fl=clip(line([(cx-W_-200,cy+H_+190),(cx,cy-30),(cx+W_+200,cy+H_+190)],k,k,S(k,k,'sharp',0,miter=8)),rect(cx-W_+9,cy-H_+9,cx+W_-9,cy+H_-9)); G['✉']=([union([box,fl])],None)
    W_=345; box=minus(rect(cx-W_,cy-W_,cx+W_,cy+W_),rect(cx-W_+k,cy-W_+k,cx+W_-k,cy+W_-k)); box=box if st.corner!='cut' else minus(box,union([tri_((cx+sx*(W_+2),cy+sy*(W_+2)),(cx+sx*(W_+2),cy+sy*(W_-k*.8)),(cx+sx*(W_-k*.8),cy+sy*(W_+2))) for sx in(1,-1) for sy in(1,-1)])); G['☐']=([box],None)
    tk=lambda x,y,z,q,f:line([(x-z*.52,y+z*.02),(x-z*.14,y-z*.36),(x+z*.52,y+z*.44)],q,q,S(q,q,'sharp',0,miter=8)); G['☑']=([box,tk(cx,cy,430,max(58,min(t,100)),0)],None); q=170 if big else 118 if t>50 else 84; G['✔']=([tk(cx,cy,700,q,0)],None); r=290; q=min(t,118); G['✕']=([line([(cx-r,cy-r),(cx+r,cy+r)],q,q,st),line([(cx-r,cy+r),(cx+r,cy-r)],q,q,st)],None)
    G['〓']=([bar(30,cy+60,A-30,cy+60+170),bar(30,cy-60-170,A-30,cy-60)],None); G['￣']=([rect(0,C+60,A,C+60+min(ph,84))],None); G['\u212b']=G['Å']
    from oldjamo import old
    G.update({j:([p],None) for j,p in old(H).items()})
    r=dr*1.15; G['ㆍ']=(cen([ball(cx,cy,max(r,84 if big else 62))],cx,hy+40),None); p=alone('ㅣ',1); b=p.bounds; q=G['ㆍ'][0][0]; c=q.bounds; G['ㆎ']=([p.transform(1,0,0,1,190,0),q.transform(1,0,0,1,b[0]+190-c[2]-max(60,(b[2]-b[0])*.7),0)],None); G['ㆎ']=(cen(G['ㆎ'][0],cx,(b[1]+b[3])/2),None)
    return G
