"""벡터 벌의 그리스 글자. 로마자와 꼴이 같은 것은 그대로 쓰고, 나머지는 그 벌의 뼈대(굽은관체는 반원, 모깎기체와 질주체는 깎은 네모, 세모꼴은 마름모)로 짠다"""
from vec import *
from signs import mv,poly,inner
SAME=dict(zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ','ABEZHIKMNOPTYX')); LOW=dict(zip('ικνορ','ikvop'))
def greek(st,LT,E,XH,DS=-190,C=700):
    t,h=st.tv,st.th; tri=st.kind=='tri'; cir=st.circle; G={}; e=(t+h)/2; R=rect
    bd=lambda ps:union(ps).bounds; ud=lambda ps,y:[orient(p.transform(1,0,0,-1,0,y)) for p in ps]; flip=lambda ps,w:[orient(p.transform(-1,0,0,1,w,0)) for p in ps]
    box=lambda polys,w,y0,y1:strokes(polys,(0,y0,w,y1),t,min(h,(y1-y0)/4.2),st,C,DS)      # 벌의 모서리를 그대로 쓰는 네모 뼈대
    if cir:
        from bold import Orb; O=Orb(); half=lambda x0,y0,x1,y1,s:O.half(x0,y0,x1,y1,t,h,s); ring=lambda cx,cy,q:minus(ell(cx,cy,q,q),ell(cx,cy,q-e,q-e))
        def cup(w,y0,y1): q=w/2; p=minus(R(0,0,w,y1-y0,(q,q,0,0)),R(t,-9,w-t,y1-y0-h,(q-t,q-t,0,0))); return orient(p.transform(1,0,0,-1,0,y1))
    for a,b in {**SAME,**LOW}.items(): G[a]=LT[b]
    ps,w=LT['i']; G['ι']=([clip(union(ps),R(-99,-9,w+99,XH))],w); b=bd(G['ι'][0]); G['ι']=(mv(G['ι'][0],-b[0]),b[2]-b[0])
    G['κ']=([clip(union(LT['k'][0]),R(-9,-9,LT['k'][1]+9,XH))],LT['k'][1]); G['μ']=E['µ']
    # ── 대문자
    ps,w=LT['L']; G['Γ']=(ud(ps,C),w); w=640 if not tri else 620; G['Δ']=([inner(poly([(0,0),(w,0),(w/2,C)]),e*.96)],w)
    ps,w=LT['O']; k=w*.17; G['Θ']=(list(ps)+[R(w/2-k,C/2-h*.46,w/2+k,C/2+h*.46)],w); ps,w=LT['V']; G['Λ']=(ud(ps,C),w)
    w=470; G['Ξ']=([R(0,C-h,w,C),R(55,C/2-h/2,w-55,C/2+h/2),R(0,0,w,h)],w); w=560; G['Π']=([R(0,C-h,w,C),R(0,0,t,C-9),R(w-t,0,w,C-9)],w)
    w=490; z=e*.62; G['Σ']=([clip(line([(w+99,C-h/2),(z,C-h/2),(w*.6,C/2),(z,h/2),(w+99,h/2)],e,e,S(e,e,'sharp',0,miter=6)),R(-99,0,w,C))],w); b=bd(G['Σ'][0]); G['Σ']=(mv(G['Σ'][0],-b[0]),b[2]-b[0])
    if cir: w=620; q=[minus(R(0,C*.16,w,C*.84,(C*.34,)*4),R(t,C*.16+h,w-t,C*.84-h,(C*.34-e,)*4))]
    elif tri: w=700; q=[minus(poly([(0,C/2),(w/2,C*.86),(w,C/2),(w/2,C*.14)]),poly([(e*1.5,C/2),(w/2,C*.86-e*1.16),(w-e*1.5,C/2),(w/2,C*.14+e*1.16)]))]
    else: w=max(600,t*3+170); q=box([[(0,0,'r'),(0,1,'r'),(1,1,'r'),(1,0,'r'),(0,0,'r')]],w,C*.14,C*.86)
    G['Φ']=(list(q)+[R(w/2-t/2,0,w/2+t/2,C)],w)
    if cir: w=620; q=[cup(w,C*.26,C)]
    elif tri: w=640; q=[line([(t*.5,C+99),(t*.5,C*.62),(w/2,C*.3),(w-t*.5,C*.62),(w-t*.5,C+99)],t,t,st,(0,C))]
    else: w=max(600,t*3+170); q=box([[(0,1),(0,0,'r'),(1,0,'r'),(1,1)]],w,C*.26,C)
    G['Ψ']=(list(q)+[R(w/2-t/2,0,w/2+t/2,C)],w)
    w=640 if not tri else 700; f=w*.235
    if cir: r=w/2-18; o=minus(ell(w/2,C-r*1.04,r,r*1.04),ell(w/2,C-r*1.04,r-t,r*1.04-h)); x=w*.2; q=[minus(o,R(x+t*.6,-99,w-x-t*.6,C*.36)),R(0,0,x+t,h),R(w-x-t,0,w,h),R(x,0,x+t,C*.2),R(w-x-t,0,w-x,C*.2)]; q=[minus(union(q[:1]),R(-9,-99,w+9,C*.14))]+q[1:]
    elif tri: q=[line([(0,h/2),(w*.27,h/2),(t*.95,C*.5),(w/2,C-e*.72),(w-t*.95,C*.5),(w*.73,h/2),(w,h/2)],e,e,S(e,e,'sharp',0,miter=6),(0,C+20))]
    else: x=70; q=mv(box([[(0,0),(0,1,'r'),(1,1,'r'),(1,0)]],w-2*x,0,C),x)+[R(0,0,x+t*.9,h),R(w-x-t*.9,0,w,h)]
    G['Ω']=(q,w); G['Ω']=G['Ω']
    # ── 소문자
    X=XH; w=500
    if cir: r=X/2+3; a=[ring(r,X/2,r),clip(line([(r,X-h/2),(r+40,X-h/2),(2*r+96-t*.4,h/2),(2*r+140,h/2)],t,h,st),R(r,0,2*r+110,X)),clip(line([(r,h/2),(r+40,h/2),(2*r+96-t*.4,X-h/2),(2*r+140,X-h/2)],t,h,st),R(r,0,2*r+110,X))]; w=2*r+110; hole=ell(r,X/2,r-e,r-e); a=[minus(union(a),hole)]
    elif tri: w=600; a=[line([(w+60,X+60),(w*.46,e*.75),(e*.75,X/2),(w*.46,X-e*.75),(w+60,-60)],e,e,S(e,e,'sharp',0,miter=6),(0,X))]
    else:
        w=max(540,t*3.9); q=min(t,h*1.18); k=min(h,X/5); a=[line([(w,X-k/2),(w*.86,X-k/2),(w*.5,k/2),(q*.5,k/2),(q*.5,X-k/2),(w*.5,X-k/2),(w*.86,k/2),(w,k/2)],q,k,S(q,k,'sharp',0,miter=6))]; r=46 if t>100 else 34
        a=[minus(union(a),union([poly([(-9,X+9),(r,X+9),(-9,X-r)]),poly([(-9,-9),(r,-9),(-9,r)])]))]
    b=bd(a); G['α']=(mv(a,-b[0]),b[2]-b[0])
    ps,w=LT['B']; G['β']=(list(ps)+[R(0,DS,t,40)],w); ps,w=LT['v']; b=bd(ps); m=w/2; G['γ']=([union(list(ps)+[R(m-t/2,DS,m+t/2,h*1.1)])],w)
    ps,w=LT['o']; m=min(t,96 if t>100 else 99); G['δ']=(list(ps)+[clip(line([(w*.9,C-h/2),(w*.2+t/2,C-h/2),(w*.2+t/2,C*.86),(w-t*.62,X*.62)],t,h,S(t,h,'sharp',0,miter=3)),R(0,X*.55,w,C))],w)
    w=400 if not tri else 390
    if cir: a=[half(0,0,w,X,'l'),R(t*.5,X/2-h/2,w*.84,X/2+h/2)]
    elif tri: a=[line([(w+80,X-e*.5),(e*.62,X-e*.5),(w*.5,X/2),(e*.62,e*.5),(w+80,e*.5)],e,e,S(e,e,'sharp',0,miter=6),(0,X))]; a=[clip(a[0],R(-99,0,w,X))]
    else: a=box([[(1,1),(0,1,'c'),(0,0,'r'),(1,0)],[(0,.5),(.84,.5)]],w,0,X)
    b=bd(a); G['ε']=(mv(a,-b[0]),b[2]-b[0])
    w=420; q=[clip(line([(0,C-h/2),(w-e*.6,C-h/2),(t/2,C*.36),(t/2,h/2),(w-t/2,h/2),(w-t/2,DS-99)],t,h,S(t,h,'sharp',0,miter=4)),R(0,DS,w,C))]; G['ζ']=(q,w)
    ps,w=LT['n']; G['η']=(list(ps)+[R(w-t,DS,w,30)],w); ps,w=LT['0']; b=bd(ps)
    if cir or tri: G['θ']=([union([minus(LT['0'][0][0] if len(LT['0'][0])==1 else union(LT['0'][0]),R(0,0,0.1,0.1))]+[R(t*.6 if cir else w*.16,C/2-h/2,w-(t*.6 if cir else w*.16),C/2+h/2)])],w)
    else: w=max(430,t*2.7); G['θ']=(box([[(0,0,'r'),(0,1,'r'),(1,1,'r'),(1,0,'r'),(0,0,'r')],[(0,.5),(1,.5)]],w,0,C),w)
    w=500; a=e*math.hypot(w*.8,C)/C; s=.56; k=(w-a)/(C); q=[poly([(0+30,C),(a+30,C),(w,0),(w-a,0)]),clip(poly([(0,0),(a,0),(w*.5+a*.5,C*.56),(w*.5-a*.5,C*.56)]),poly([(0,-9),(w-a*.6,0),(30+a*.4,C),(-99,C)]))]; G['λ']=([union(q)],w)
    w=430; q=[R(0,C-h,w,C),R(0,0,t,C),R(0,C*.5-h/2+30,w*.88,C*.5+h/2+30),R(0,0,w,h),R(w-t,DS,w,h)]; G['ξ']=([union(q)],w)
    w=540 if not tri else 520; G['π']=([R(0,X-h,w,X),R(62,0,62+t,X-9),R(w-62-t,0,w-62,X-9)],w); ps,w=LT['o']; G['σ']=(list(ps)+[R(w/2,X-h,w+60,X)],w+60)
    ps,w=LT['c']; b=bd(ps); G['ς']=(list(ps)+[R(b[2]-min(t,110),DS+20,b[2],h)],w); 
    if tri: w=400; G['ς']=([clip(line([(w*.78,X-e*.2),(e*.75,X/2+20),(w-e*.75,X*.06),(w-e*.75-90,DS-60)],e,e,S(e,e,'sharp',0,miter=6)),R(0,DS,w,X))],w)
    w=430; G['τ']=([R(0,X-h,w,X),R(w/2-t/2,0,w/2+t/2,X-9)],w)
    if cir: w=470; a=[cup(w,0,X)]
    elif tri: w=500; a=[line([(t*.5,X+99),(t*.5,X*.5),(w/2,e*.62),(w-t*.5,X*.5),(w-t*.5,X+99)],t,t,S(t,t,'sharp',0,miter=4),(0,X))]
    else: w=max(450,t*2.75); a=box([[(0,1),(0,0,'r'),(1,0,'r'),(1,1)]],w,0,X)
    G['υ']=(a,w); ps,w=LT['o']
    if not cir and not tri: w=max(600,t*3+170); ps=box([[(0,0,'r'),(0,1,'r'),(1,1,'r'),(1,0,'r'),(0,0,'r')]],w,0,X)
    G['φ']=(list(ps)+[R(w/2-t/2,DS,w/2+t/2,C)],w); ps,w=LT['x']; k=(X-DS)/X; G['χ']=([p.transform(1,0,0,k,0,DS) for p in ps],w)
    if cir: w=600; a=[cup(w,0,X)]
    elif tri: w=640; a=[line([(t*.5,X+99),(t*.5,X*.5),(w/2,e*.62),(w-t*.5,X*.5),(w-t*.5,X+99)],t,t,S(t,t,'sharp',0,miter=4),(0,X))]
    else: w=max(600,t*3+170); a=box([[(0,1),(0,0,'r'),(1,0,'r'),(1,1)]],w,0,X)
    G['ψ']=(list(a)+[R(w/2-t/2,DS,w/2+t/2,C)],w); G['ω']=LT['w']; G['Ω'.replace('Ω','Ω')]=G['Ω']
    return G
