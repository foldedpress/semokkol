"""칸으로 짜는 두 벌(주사선체 25칸, 오락실체 21칸)의 로마자와 부호. 한글과 같은 칸, 같은 획 굵기, 같은 모서리로 짠다.
바닥은 0줄, 대문자 C줄, 소문자 X줄, 아래로 D줄."""
import math
from grid import R,chip,rd,ARCADE,SCAN
class Roman:
    def __init__(s,E,C,X,D,W,w,co=4,slab=False,diaA=True,zero=False):
        s.E=E; s.t,s.b=E.TV,E.TH; s.C,s.X,s.D,s.W,s.w,s.co,s.slab,s.diaA,s.zero=C,X,D,W,w,co,slab,diaA,zero; s.G=s.letters(); s.G.update(s.marks()); s.G.update(s.accents())
    def ring(s,x0,y0,x1,y1,k='tl tr bl br',co=None,cut=''):
        """모서리를 깎은 고리. k는 깎을 모서리, cut은 떼어 낼 쪽(l r t b)"""
        t,b=s.t,s.b; w,h=x1-x0,y1-y0; co=min(s.co if co is None else co,max(1,(w-1)//3),max(1,(h-1)//3)); k=k.split(); I=R(x0+t,y0+b,x1-t,y1-b)
        p=chip(R(x0,y0,x1,y1)-I,x0,y0,x1,y1,co,k); ci=max(0,co-rd((t+b)*.42)); ci=min(ci,max(0,(min(w-2*t,h-2*b)-1)//2)); p|=I-chip(set(I),x0+t,y0+b,x1-t,y1-b,ci,k)
        if 'r' in cut: p={q for q in p if not(q[0]>=x1-t and y0+b<=q[1]<y1-b)}
        if 'l' in cut: p={q for q in p if not(q[0]<x0+t and y0+b<=q[1]<y1-b)}
        if 't' in cut: p={q for q in p if not(q[1]>=y1-b and x0+t<=q[0]<x1-t)}|R(x0,y1-b,x0+t,y1)|R(x1-t,y1-b,x1,y1)
        if 'b' in cut: p={q for q in p if not(q[1]<y0+b and x0+t<=q[0]<x1-t)}|R(x0,y0,x0+t,y0+b)|R(x1-t,y0,x1,y0+b)
        return p
    def dia(s,x0,y0,x1,y1,w=None):
        """맨 위 줄 y0의 왼쪽 x0에서 맨 아래 줄 y1의 왼쪽 x1까지"""
        n=max(1,y0-y1); a=abs(x1-x0)/n; w=w or max(s.t,rd(math.hypot(s.t,s.b*a))); p=set()
        for i in range(y0-y1+1): x=rd(x0+(x1-x0)*i/n-(w-s.t)/2); p|=R(x,y0-i,x+w,y0-i+1)
        return p
    def fit(s,p,w): return {(x,y) for x,y in p if 0<=x<w}
    def mir(s,p,w): return p|{(w-1-x,y) for x,y in p}
    def letters(s):
        t,b,C,X,D,W,w=s.t,s.b,s.C,s.X,s.D,s.W,s.w; G={}; ring,dia,fit,mir=s.ring,s.dia,s.fit,s.mir; m=(C-b)//2; S=lambda x,y0=0,y1=C:R(x,y0,x+t,y1); B=lambda x0,x1,y:R(x0,y,x1,y+b)
        A=lambda ch,p,w_=W:G.__setitem__(ch,(set(p),w_))
        # 대문자
        Wa=W+(W-t)%2+(2 if s.diaA else 0)
        if s.diaA: ax=(Wa-t)/2-.6; A('A',fit(mir(dia(ax,C-1,0,0),Wa),Wa)|R(rd(ax*.55),rd(C*.22),Wa-rd(ax*.55),rd(C*.22)+b),Wa)
        else: A('A',ring(0,0,W,C,'tl tr',s.co,'b')|B(0,W,m-1))
        A('B',ring(0,m,W-1,C,'tr br',3)|ring(0,0,W,m+b,'tr br',3)); E1=W-2
        A('C',ring(0,0,W-1,C,'tl bl',s.co,'r'),W-1); A('D',ring(0,0,W,C,'tr br'))
        A('E',chip(S(0)|B(0,E1,0)|B(0,E1,C-b),0,0,E1,C,2,['tl','bl'])|B(0,E1-1,m),E1); A('F',chip(S(0)|B(0,E1,C-b),0,0,E1,C,2,['tl'])|B(0,E1-1,m-1),E1)
        A('G',ring(0,0,W,C,'tl bl br',s.co,'r')|R(W-t,b,W,m+b-1)-R(W-1,0,W,1)|B(W-t-rd(W*.22),W,m-1)); G['G']=(G['G'][0]-R(W-t,0,W,b)|{q for q in ring(0,0,W,C)if q[0]>=W-t and q[1]<b},W)
        A('H',S(0)|S(W-t)|B(0,W,m))
        wi=t*3 if t<4 else t; A('I',S((wi-t)//2)|(B(0,wi,0)|B(0,wi,C-b) if s.slab else set()),wi if s.slab else t)
        J=W-2; A('J',S(J-t,m)|{q for q in ring(0,0,J,C,'bl br') if q[1]<m and (q[0]>=t or q[1]<rd(C*.3))},J)
        kx=t+(1 if t<4 else 0); A('K',fit(S(0)|dia(W-t,C-1,kx-1,m)|dia(kx+1,m+b-1,W-t,0),W)); A('L',chip(S(0)|B(0,W-2,0),0,0,W-2,C,2,['bl']),W-2)
        Wm=W+4+(W-t)%2; v=(Wm-t)/2; M=fit(S(0)|S(Wm-t)|mir(dia(1,C-1,v-.5+.25,rd(C*.36)),Wm),Wm); A('M',M,Wm); A('W',{(x,C-1-y) for x,y in M},Wm)
        A('N',fit(S(0)|S(W-t)|dia(1,C-1,W-t-1,0),W)); A('O',ring(0,0,W,C)); A('P',ring(0,m-1,W,C,'tr br',3)|S(0)); A('Q',ring(0,0,W,C)|R(W-t-2,-2,W+1,b),W+1)
        A('R',G['P'][0]|dia(rd(W*.42),m-1,W-t,0)); A('S',ring(0,m,W-1,C,'tl bl',3,'r')|ring(0,0,W-1,m+b,'tr br',3,'l'),W-1)
        Wt=W+(W-t)%2; A('T',S((Wt-t)//2)|B(0,Wt,C-b),Wt); A('U',ring(0,0,W,C,'bl br',s.co,'t'))
        Wv=Wt+2; vx=(Wv-t)/2; A('V',fit(mir(dia(0,C-1,vx-.6,0),Wv),Wv),Wv); A('X',fit(mir(dia(0,C-1,Wt-t,0),Wt),Wt),Wt)
        A('Y',fit(mir(dia(0,C-1,(Wt-t)/2-.5,m),Wt),Wt)|S((Wt-t)//2,0,m+1),Wt); A('Z',B(0,W-1,0)|B(0,W-1,C-b)|fit(dia(W-1-t,C-1,0,0),W-1),W-1)
        # 숫자
        n=W-2+(W-2-t)%2; z=lambda ch,p:A(ch,p,n); o=ring(0,0,n,C); z('0',o|(R((n-t)//2,m-1,(n-t)//2+t,m+b+1) if s.zero else set()))
        w1=t*2+1; A('1',(S(t-1,0)|chip(R(0,C-b-1,t,C),0,C-b-1,t,C,2,['tl']))if not s.slab else S(t)|chip(R(0,C-b-2,t+1,C),0,C-b-2,t+1,C,2,['tl'])|B(0,3*t,0),(2*t-1) if not s.slab else 3*t)
        z('2',ring(0,m,n,C,'tr br',3,'l')|chip(S(0,0,m+b)|B(0,n,m)|B(0,n,0),0,0,n,m+b,3,['tl'])|B(0,n-2,m)-{(0,m+b-1),(1,m+b-1),(0,m+b-2)}|set()); z('3',(ring(0,m,n,C,'tr br',3,'l')|ring(0,0,n,m+b,'tr br',3,'l'))-R(0,m,2,m+b))
        z('4',chip(S(0,m-1)|B(0,n,m-2),0,m-2,n,C,2,['bl'])|S(n-t-1)); z('5',S(0,m)|B(0,n,C-b)|ring(0,0,n,m+b,'tr br',3,'l')); z('6',{a for a in ring(0,0,n,C,'tl bl',s.co,'r') if a[0]<n//2 or a[1]>=C-b}-R(n-1,C-b,n,C)|ring(0,0,n,m+b,'bl tr br',3)); z('9',{(n-1-x,C-1-y) for x,y in G['6'][0]})
        z('7',B(0,n,C-b)|fit(dia(n-t,C-b,rd(n*.22),0),n)); z('8',ring(0,m,n,C,'tl tr bl br',3)|ring(0,0,n,m+b,'tl tr bl br',3))
        # 소문자
        x=lambda ch,p,w_=w:A(ch,p,w_); q=(X-3*b)//2+b     # q: 가운데 줄의 바닥
        x('a',chip(S(w-t,0,X)|B(1,w,X-b),0,0,w,X,3,['tr'])|ring(0,0,w,q+b,'tl bl',2)); x('b',S(0)|ring(0,0,w,X,'tr br')); x('c',ring(0,0,w-1,X,'tl bl',None,'r'),w-1); x('d',S(w-t)|ring(0,0,w,X,'tl bl'))
        x('e',(ring(0,0,w,X,'tl tr bl')-R(w-t,b,w,q))|B(0,w,q)); f=2*t+2; x('f',chip(S(1)|B(1,f,C-b),1,0,f,C,2,['tl'])|B(0,f,X-b),f)
        x('g',ring(0,0,w,X,'tl bl')|chip(S(w-t,-D,X)|B(1,w,-D),0,-D,w,X,3,['br'])); ar=ring(0,0,w,X,'tr',None,'b'); x('h',S(0)|ar); x('n',ar)
        dh=min(b+1,C-X-1); x('i',S(0,0,X)|R(0,C-dh,t,C),t); j=t+3; x('j',chip(S(j-t,-D,X)|B(0,j,-D),0,-D,j,X,2,['br'])|R(j-t,C-dh,j,C),j)
        y=(X-b)//2; x('k',fit(S(0)|dia(w-t,X-1,t-1,y)|dia(t+1,y+b-1,w-t,0),w)); l=t+2+(t<4); x('l',chip(S(0)|B(0,l,0),0,0,l,C,2,['bl']),l)
        g=max(t-1,5 if t<4 else 3); wm=3*t+2*g; x('m',ring(0,0,wm,X,'tr',None,'b')|S(t+g,0,X),wm); x('o',ring(0,0,w,X)); x('p',S(0,-D,X)|ring(0,0,w,X,'tr br')); x('q',S(w-t,-D,X)|ring(0,0,w,X,'tl bl'))
        r=2*t+2-s.slab; x('r',chip(S(0,0,X)|B(0,r,X-b),0,0,r,X,2,['tl']),r); x('s',ring(0,q,w-1,X,'tl bl',2,'r')|ring(0,0,w-1,q+b,'tr br',2,'l'),w-1)
        x('t',chip(S(1)|B(1,f,0),1,0,f,C,2,['bl'])|B(0,f,X-b),f); G['t']=({a for a in G['t'][0] if a[1]<C-1},f); x('u',ring(0,0,w,X,'bl',None,'t')|S(w-t,0,X))
        wv=w+(w-t)%2+1+(1 if (w+(w-t)%2+1-t)%2 else 0); x('v',fit(mir(dia(0,X-1,(wv-t)/2-.6,0),wv),wv),wv); x('w',ring(0,0,wm,X,'bl br',None,'t')|S(t+g,0,X),wm)
        wx=w+(w-t)%2; x('x',fit(mir(dia(0,X-1,wx-t,0),wx),wx),wx); x('y',ring(0,0,w,X,'bl',None,'t')|chip(S(w-t,-D,X)|B(1,w,-D),0,-D,w,X,3,['br'])); x('z',B(0,w-1,0)|B(0,w-1,X-b)|fit(dia(w-1-t,X-1,0,0),w-1),w-1)
        return G
    def marks(s):
        """아스키 부호"""
        t,b,C,X,D,W,w=s.t,s.b,s.C,s.X,s.D,s.W,s.w; G={}; ring,dia,fit,mir=s.ring,s.dia,s.fit,s.mir; A=lambda ch,p,w_:G.__setitem__(ch,(set(p),w_)); c=rd(C*.46); dh=b if t>3 else b+1
        dot=lambda x,y:R(x,y,x+t,y+dh); com=lambda x,y:dot(x,y)|R(x+t-2,y-1,x+t,y)|R(x+t-3,y-2,x+t-1,y-1)
        A('.',dot(0,0),t); A(',',com(0,0),t); A(':',dot(0,0)|dot(0,X-dh),t); A(';',com(0,0)|dot(0,X-dh),t); A('!',dot(0,0)|R(0,dh+2,t,C),t)
        q=W-3+(W-3-t)%2; k=rd(C*.46); A('?',ring(0,k,q,C,'tr br',3,'l')-R(0,k,(q-t)//2,k+b)|R((q-t)//2,dh+2,(q-t)//2+t,k+b)|dot((q-t)//2,0),q)
        qh=b*2 if t>3 else b*3; A("'",R(0,C-qh,t,C),t); A('"',R(0,C-qh,t,C)|R(t+3,C-qh,2*t+3,C),2*t+3); A('-',R(0,c-b//2,2*t+1,c-b//2+b),2*t+1); A('_',R(0,-b-1,W,-1),W)
        pw=W-2+(W-2-t)%2; ph=pw if t<4 else pw-2; y0=c+b//2-b-(ph-b)//2; A('+',R((pw-t)//2,y0,(pw-t)//2+t,y0+ph)|R(0,y0+(ph-b)//2,pw,y0+(ph-b)//2+b),pw); e=b; A('=',R(0,c+e//2+1,pw,c+e//2+1+b)|R(0,c-e//2-b,pw,c-e//2),pw)
        sl=rd((C+4)*.5); A('/',dia(sl,C+1,0,-3,t),sl+t); A('\\',dia(0,C+1,sl,-3,t),sl+t); A('|',R(0,-3,t-(t>3),C+2),t-(t>3))
        pr=t+3; P=chip(R(0,-2,t,C+1)|R(0,-2,pr,-2+b)|R(0,C+1-b,pr,C+1),0,-2,pr,C+1,3,['tl','bl']); A('(',P,pr); A('[',R(0,-2,t,C+1)|R(0,-2,pr,-2+b)|R(0,C+1-b,pr,C+1),pr)
        n=2; A('{',{(x+n,y) for x,y in chip(R(0,-2,t,C+1)|R(0,-2,pr,-2+b)|R(0,C+1-b,pr,C+1),0,-2,pr,C+1,2,['tl','bl'])}|R(0,c-b//2,n+1,c-b//2+b),pr+n)
        for a,z in('()','[]','{}'): p,v=G[a]; A(z,{(v-1-x,y) for x,y in p},v)
        h=rd(C*.33); lw=rd(h*1.25)+t; L=fit(dia(lw-t,c+h,0,c)|dia(0,c,lw-t,c-h),lw); A('<',L,lw); A('>',{(lw-1-x,y) for x,y in L},lw)
        aw=W-2+(W-2-t)%2; A('*',fit(mir(dia(0,C-1,aw-t-1,C-2*b-3,t),aw),aw)|R((aw-t)//2,C-2*b-4,(aw-t)//2+t,C+1),aw); A('^',fit(mir(dia((aw-t)/2-.5,C-1,0,C-1-b*2,t),aw),aw),aw)
        A('~',R(0,c,t,c+b+1)|R(0,c+b,pw//2+1,c+2*b)|R(pw//2-1,c,pw,c+b)|R(pw-t,c+b-1,pw,c+2*b),pw); A('`',dia(0,C-1,t-1,C-b-1,t),2*t-1)
        g=max(2,t-1); hw=2*t+g+4; A('#',R(2,c-rd(C*.38),2+t-1,c+rd(C*.38)+b)|R(hw-t-1,c-rd(C*.38),hw-2,c+rd(C*.38)+b)|R(0,c+b-1+(t<4),hw,c+2*b-1+(t<4))|R(0,c-b,hw,c),hw)
        p,v=s.G['S']; nx=(v-t)//2; g0=1 if t>3 else 0; A('$',p|R(nx,C+g0,nx+t,C+g0+2)|R(nx,-2-g0,nx+t,-g0),v)
        sm=lambda x,y,w_,h_:chip(R(x,y,x+w_,y+h_)-R(x+t-1,y+b-(b>2),x+w_-t+1,y+h_-b+(b>2)),x,y,x+w_,y+h_,1,['tl','tr','bl','br']); a=2*t+1; hh=rd(C*.42); pc=2*a+t+1; A('%',sm(0,C-hh,a,hh)|sm(pc-a,0,a,hh)|fit(dia(pc-t-1,C-1,1,0),pc),pc)
        # &: 8의 허리에서 오른쪽 아래로 다리를 뻗는다
        aw=W+1; m=(C-b)//2; A('&',ring(1,m,aw-t-1,C,'tl tr bl br',3)|{z for z in ring(0,0,aw-t,m+b,'tl bl br',3) if not(z[0]>=aw-2*t and z[1]>m-2)}|fit(dia(rd(aw*.4),m+b-1,aw-t,0),aw)|R(aw-t-1,rd(m*.62),aw,rd(m*.62)+b),aw)
        # @: 바깥 고리는 오른쪽 아래에서 열리고, 안에는 한 획 가는 a가 든다
        aw=W+6; y0,y1=rd(C*.2),rd(C*.76); tt,bb=t-1,b if t<4 else b-1; ix0,ix1=t+2+(t<4),aw-t-2-(t<4); o=R(0,-1,aw,C)-R(tt,-1+bb,aw-tt,C-bb); o=chip(o,0,-1,aw,C,3,['tl','tr','bl'])|{(tt+i,C-bb-1-j) for i in range(2) for j in range(2-i)}|{(aw-tt-1-i,C-bb-1-j) for i in range(2) for j in range(2-i)}|{(tt+i,-1+bb+j) for i in range(2) for j in range(2-i)}
        o={z for z in o if not(z[0]>=aw-tt and z[1]<y0) and not(z[0]>=ix1 and z[1]<y0-1)}; i=chip(R(ix0,y0,ix1,y1)-R(ix0+tt,y0+bb,ix1-tt,y1-bb),ix0,y0,ix1,y1,1,['tl','bl'])
        A('@',o|i|R(ix1-1,y0,aw-tt,y0+bb),aw)
        return G
    def accents(s):
        """악센트와 다른 나라 글자"""
        import unicodedata
        from pixroman import CH
        t,b,C,X,D,W,w=s.t,s.b,s.C,s.X,s.D,s.W,s.w; L=s.G; G={}; ring,dia,fit,mir=s.ring,s.dia,s.fit,s.mir; q=t; m=(C-b)//2
        def mark(a,w_,up=False):
            p=w_%2
            if a=='\u0301': return dia(t-1,2,0,0,q),2*t-1
            if a=='\u0300': return dia(0,2,t-1,0,q),2*t-1
            k=2*t+2+(0 if (2*t+2-w_)%2==0 else 1)
            if a in'\u0302\u030c': z=fit(mir(dia((k-t)/2-.3,2,0,0,q),k),k); return ({(x,2-y) for x,y in z} if a=='\u030c' else z),k
            if a=='\u0303' and t>3 and up: h=k//2; return R(1,2,h,3)|R(k-2,1,k,3)|R(0,0,2,2)|R(h-1,1,h+1,2)|R(h,0,k-1,1),k      # 큰 글자 위에서는 세 줄
            if a=='\u0303': h=k//2; return R(1,3,h,4)|R(0,2,h+1,3)|R(0,0,2,2)|R(h-1,1,k,2)|R(h,0,k-1,1)|R(k-2,2,k,4),k      # 물결이 두 번 굽어 보이게 네 줄로
            if a=='\u0308': g=t-1+(w_-(3*t-1))%2; return R(0,0,t,2+(t<4))|R(t+g,0,2*t+g,2+(t<4)),2*t+g
            if a=='\u0304': k=t+2 if w_<=t+1 else k; return R(0,0,k,b if t<4 else 2),k      # 한 줄기 글자 위에서는 T로 읽히지 않게 짧게
            if a=='\u0306': return R(0,1,t,3)|R(k-t,1,k,3)|R(1,0,k-1,1+(t>3)),k
            if a=='\u0307': return R(0,0,t,2+(t<4)),t
            if a=='\u030b': e=t-1; return dia(1,2,0,0,e)|dia(e+3,2,e+2,0,e),2*e+3
            if a=='\u030a': k=2*t+1+(w_-(2*t+1))%2; return chip(R(0,0,k,4)-R(t-1,1,k-t+1,3),0,0,k,4,1,['tl','tr','bl','br']),k
        for a,chs in CH.items():
            for ch in chs:
                B_=unicodedata.normalize('NFD',ch)[0]; p,v=L[B_]; p=set(p)
                if B_ in 'ij': p={z for z in p if z[1]<X}
                k,kw=mark(a,v,B_.isupper())
                if ch=='Ů' and t>3: k=chip(R(0,0,kw,3)-R(t-1,1,kw-t+1,2),0,0,kw,3,1,['tl','tr','bl','br'])      # 줄 높이를 넘지 않게 세 줄 고리로
                y=(C if B_.isupper() or B_ in 'hl' else X)+(0 if B_=='A' and a=='\u030a' else 1 if B_.isupper() or B_ in 'hl' else 2 if t<4 else 1); x=(v-kw)//2; p|={(a_+x,b_+y) for a_,b_ in k}; l=min(x,0); G[ch]=({(a_-l,b_) for a_,b_ in p},max(v,x+kw)-l)
        ced=lambda c:R(c,-2,c+t-1,0)|R(c-t+2,-4,c+t-2,-2)
        for a,z in('ÇC','çc','ŞS','şs','ŢT','ţt'): p,v=L[z]; G[a]=(set(p)|ced(v//2 if z not in 'Tt' else (v-t)//2+(z=='t')),v)
        G['ı']=(R(0,0,t,X),t)
        e=W-3; G['Æ']=(chip(R(0,0,t,C)|R(0,C-b,W+e,C)|R(0,m-1,W,m-1+b),0,0,W+e,C,s.co if not s.diaA else 3,['tl'])|R(W-t,0,W,C)|R(W-t,0,W+e,b)|R(W,m-1,W+e-1,m-1+b),W+e)
        G['Œ']=(ring(0,0,W,C,'tl bl')|R(W-t,0,W+e,b)|R(W-t,C-b,W+e,C)|R(W,m,W+e-1,m+b),W+e)
        a,aw=L['a']; o,_=L['o']; ee,ew=L['e']; d=w-t; sh=lambda p,x:{(i+x,j) for i,j in p}
        G['æ']=(set(a)|sh(ring(0,0,w,X,'tr')-R(w-t,b,w,(X-3*b)//2+b)|R(0,(X-3*b)//2+b,w,(X-3*b)//2+2*b),d),w+d); G['œ']=(ring(0,0,w,X,'tl bl')|sh(ring(0,0,w,X,'tr')-R(w-t,b,w,(X-3*b)//2+b)|R(0,(X-3*b)//2+b,w,(X-3*b)//2+2*b),d),w+d)
        G['ß']=((ring(0,m,W-2,C,'tl tr br',3)|ring(0,0,W-1,m+b,'tr br',3)|R(0,0,t,C-3))-R(t,-1,t+rd(W*.22),b),W-1)
        for ch,H,v in(('Ø',C,W),('ø',X,w)): G[ch]=(set(L['O' if H==C else 'o'][0])|fit(dia(v-t,H,0,-1,max(2,t-1)),v+1),v)
        # 아이슬란드 글자와 통화 기호
        p,v=L['D']; d=max(2,t-1); y=(C-b)//2; G['Ð']=(sh(p,d)|R(0,y,d+t+rd(W*.2),y+b),v+d)
        p,v=L['P']; k=rd(C*.17); G['Þ']=({(x,y-k) for x,y in p if y>=k}|R(0,0,t,C),v); G['þ']=(set(L['b'][0])|set(L['p'][0]),L['b'][1])
        p,v=L['o']; bb=max(1,b-1); y=X+(C-X-bb)//2; G['ð']=(set(p)|fit(dia(rd(v*.16),C-1,v-t,X-b-1),v)|R(1,y,v-1,y+bb),v)
        k=t-1; z=2*k+6+(t<4)*2; y=rd(C*.46)-z//2; o=chip(R(0,0,z,z)-R(k,b-(t>3),z-k,z-b+(t>3)),0,0,z,z,1,['tl','tr','bl','br']); f=2
        G['¤']=({(i+f,j+y) for i,j in o}|{(i+a,j+c_+y) for a,c_ in((0,-f),(z+f-1,-f),(0,z+f-2-(t<4)*0),(z+f-1,z+f-2-(t<4)*0)) for i in range(f+1) for j in range(f)},z+2*f)
        # 화폐, 따옴표, 이음표
        c=rd(C*.46); n=2; p,v=L['C']; G['€']=(sh(p,n+1)|R(0,c+1,rd(v*.72),c+1+max(1,b-1))|R(0,c-b+1,rd(v*.72),c),v+n+1)
        p,v=L['c']; G['¢']=(set(p)|R((v-t)//2+1,X,(v-t)//2+1+t,X+2)|R((v-t)//2+1,-2,(v-t)//2+1+t,0),v)
        p,v=L['Y']; y=rd(C*.3); G['¥']=(set(p)|R(0,y,v,y+max(1,b-1))|R(0,y-b-1-(t<4),v,y-b-1-(t<4)+max(1,b-1)),v)
        p,v=L['W']; bb=max(1,b-1); y=C-rd(C*.36)-bb-(3 if t<4 else 2); G['₩']=(sh(p,2)-R(0,y+bb+(t>3),v+4,y+bb+1)-(R(0,y-1,v+4,y) if t>3 else set())|R(0,y,v+4,y+bb),v+4)
        v=W-1; G['£']=(chip(R(2,0,2+t,C)|R(2,C-b,v-1,C),2,0,v-1,C,3,['tl'])|R(0,0,v,b)|R(0,m-1,v-3,m-1+b),v)
        dh=b if t>3 else b+1; r180=lambda p,v,h:{(v-1-x,h-1-y) for x,y in p}; cm=sh(L[','][0],0); hi=lambda p,k:{(x,y+k) for x,y in p}; G['‚']=(cm,t); G['’']=(hi(cm,C-dh),t); G['‘']=(hi(r180(cm,t,dh),C-dh-2),t)
        g=t+2; G['„']=(cm|sh(cm,g),g+t); G['”']=(G['’'][0]|sh(G['’'][0],g),g+t); G['“']=(G['‘'][0]|sh(G['‘'][0],g),g+t)
        # 라틴 확장 A의 나머지
        from pixroman import barred
        G.update(barred({**L,'·':G.get('·') or (R(0,rd(C*.46)-dh//2,t,rd(C*.46)-dh//2+dh),t)},C,X,D,t,b)); G['Đ']=G['Ð']; ap=G['’'][0]; um=lambda c:R(c,-3,c+t-1,-1)|R(c-1,-5,c+t-3,-3)
        for a,z in('ĢG','ĶK','ķk','ĻL','ļl','ŅN','ņn','ŖR','ŗr'): p,v=L[z]; G[a]=(set(p)|um(1 if z=='r' else (v-t)//2+1),v)
        for a,z in('ĄA','ąa','ĘE','ęe','ĮI','įi','ŲU','ųu'):
            p,v=L[z]; c=v-t+1 if z in 'Aau' else (v-t)//2+1; q=R(c,-2,c+t-1,0)|R(c+1,-4,c+2*t-3,-2); G[a]=(set(p)|q,max(v,c+2*t-3))
        p,v=L['g']; G['ģ']=(set(p)|hi({(x+(v-t)//2,y) for x,y in r180(cm,t,dh)},X+1),v)
        for a,z in('ďd','ľl','ĽL','ťt'): p,v=L[z]; x={'d':v+2,'l':t+2,'L':t+2,'t':t+3}[z]; G[a]=(set(p)|sh(ap,x),max(v,x+t))
        p,v=L['n']; G['ŉ']=(set(ap)|sh(p,t+1),v+t+1)
        for a,z in('¡!','¿?'): p,v=L[z]; G[a]=({(v-1-x,X-1-y) for x,y in p},v)
        G['…']=(R(0,0,t,dh)|R(t+3,0,2*t+3,dh)|R(2*t+6,0,3*t+6,dh),3*t+6); G['‥']=(R(0,0,t,dh)|R(t+3,0,2*t+3,dh),2*t+3)
        G['·']=G['‧']=(R(0,c-dh//2,t,c-dh//2+dh),t); G['•']=(chip(R(0,c-3,t+3+(t<4),c+4-(t>3)),0,c-3,t+3+(t<4),c+4-(t>3),2,['tl','tr','bl','br']),t+3+(t<4))
        for ch,k in('‐',2*t+1),('–',W-2),('—',s.E.W-2),('―',s.E.W): G[ch]=(R(0,c-b//2,k,c-b//2+b),k)
        return G
class Signs:
    """온각 기호, 원 숫자, 선그림. 칸 수는 E(한글 틀), 너비 A칸, 글자틀 바닥은 lo줄, 줄 높이는 y0줄에서 y1줄 앞까지"""
    D3={'0':'###|#.#|#.#|#.#|###','1':'##|.#|.#|.#|.#','2':'###|..#|###|#..|###','3':'###|..#|###|..#|###','4':'#.#|#.#|###|..#|..#','5':'###|#..|###|..#|###','6':'###|#..|###|#.#|###','7':'###|..#|..#|..#|..#','8':'###|#.#|###|#.#|###','9':'###|#.#|###|..#|###'}
    def __init__(s,M,A,lo,y0,y1): s.M,s.E,s.A,s.lo,s.y0,s.y1=M,M.E,A,lo,y0,y1; s.W=M.E.W; s.cx=(s.W-1)/2; s.cy=lo+(s.W-1)/2; s.r=s.W/2; s.tune(M)
    def tune(s,M):
        """로마자 쪽에서 온 부호를 한글 곁에 앉힌다: 줄표, 물결, 쌍점의 축과 오락실체의 큰 점"""
        G=M.G; t,C,X=M.t,M.C,M.X; mv=lambda p,x,y=0:{(i+x,j+y) for i,j in p}; art=lambda q,top:{(x,top-k) for k,r in enumerate(q.split()) for x,c in enumerate(r) if c=='#'}
        G['+']=(mv(G['+'][0],0,1),G['+'][1])
        if t<4:
            p=G['='][0]; G['=']=({(x,y+(y>9)) for x,y in p},G['='][1])      # 가로대가 모두 같은 줄에 선다
            for c in '-‐–—―': G[c]=(mv(G[c][0],0,1),G[c][1])
            G['~']=(art('.#####....... #######...### ###...####### .......#####.',11),13); up_=3
        else:
            G['~']=(art('..####........ .#######....## ###..####..### ##....#######. ........####..',10),14); up_=2
            d=R(0,0,5,4); cm=d|R(2,-1,5,0)|R(1,-2,4,-1)|R(0,-3,2,-2); rot=lambda p:{(4-x,-y) for x,y in p}; k=7
            G['.']=(d,5); G[',']=G['‚']=(cm,5); G['·']=G['‧']=(mv(d,0,7),5); G[':']=(d|mv(d,0,X-4),5); G[';']=(cm|mv(d,0,X-4),5); G['…']=(d|mv(d,8)|mv(d,16),21); G['‥']=(d|mv(d,8),13); G['„']=(cm|mv(cm,k),k+5)
            hi=mv(cm,0,C-4); lo=mv(rot(cm),0,C-4); G['’']=(hi,5); G['”']=(hi|mv(hi,k),k+5); G['‘']=(lo,5); G['“']=(lo|mv(lo,k),k+5)
        for c in ':;': G[c]=(mv(G[c][0],0,up_),G[c][1])
    def F(s,f): return {(x,y) for x in range(s.W) for y in range(s.lo,s.lo+s.W) if f(x-s.cx,y-s.cy)}
    def el(s,a,b,x0=0,y0=0): return s.F(lambda x,y:((x-x0)/a)**2+((y-y0)/b)**2<=1)
    def pg(s,P):
        """꼭짓점(가운데가 0, 반지름 1)으로 채운 모양"""
        P=[(x*s.r,y*s.r) for x,y in P]
        def f(x,y):
            k=False
            for (a,b),(c,d) in zip(P,P[1:]+P[:1]):
                if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: k=not k
            return k
        return s.F(f)
    def line(s,p,tx,ty): return p-{(x,y) for x,y in p if all((x+i,y+j) in p for i in range(-tx,tx+1) for j in range(-ty,ty+1) if abs(i)/(tx+.01)+abs(j)/(ty+.01)<=1.01)}
    def art(s,r,x,top,k=2,h=2): return {(x+i*k+a,top-1-j*h-c) for j,q in enumerate(r.split('|')) for i,z in enumerate(q) if z=='#' for a in range(k) for c in range(h)}
    def num(s,n,cx,top,k=2,h=2):
        w=sum(len(s.D3[c].split('|')[0]) for c in n)*k+(len(n)-1); x=rd(cx-w/2+.01); p=set()
        for c in n: p|=s.art(s.D3[c],x,top,k,h)-({(x+e,top-1-2*h-i) for i in range(h) for e in(0,3*k-1)} if c=='8' and k>1 else set()); x+=len(s.D3[c].split('|')[0])*k+1      # 8은 허리를 잘록하게
        return p,w
    def all(s):
        M,E,A,lo,W=s.M,s.E,s.A,s.lo,s.W; t,b,C,X=M.t,M.b,M.C,M.X; G={}; L=M.G; c=rd(s.cy); cx=W//2; tt,bb=max(2,t-1),max(1,b-1); dia,fit,mir=M.dia,M.fit,M.mir; N=lambda ch,p,w=None:G.__setitem__(ch,(set(p),w)); O=s.el
        near=lambda p:{(x+i,y+j) for x,y in p for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))}
        r=s.r
        # 도형
        a=r*.84; N('●',O(a,a)); N('○',O(a,a)-O(a-t,a-b)); N('◎',(O(a,a)-O(a-tt,a-bb))|O(a*.42,a*.42)); sq=s.F(lambda x,y:abs(x)<=r*.78 and abs(y)<=r*.78); N('■',sq); g=int(r*.78); N('□',sq-s.F(lambda x,y:abs(x)<=g-t+.01 and abs(y)<=g-b+.01))
        T=[(-.92,-.74),(.92,-.74),(0,.86)]; rot=lambda P,k:[(x,y) if k==0 else (y,-x) if k==1 else (-x,-y) if k==2 else (-y,x) for x,y in P]
        for k,(f,h) in enumerate(('▲△','▶▷','▼▽','◀◁')):
            p=s.pg(rot(T,k)); N(f,p); N(h,p-s.pg(rot([(x*(.52 if t>3 else .62),(y+.15)*(.52 if t>3 else .62)-.15) for x,y in T],k)))
        Q=[(0,.95),(.95,0),(0,-.95),(-.95,0)]; N('◆',s.pg(Q)); N('◇',s.pg(Q)-s.pg([(x*.6,y*.6) for x,y in Q]))
        S=[((1.0 if i%2==0 else .42)*math.sin(i*math.pi/5),(1.0 if i%2==0 else .42)*math.cos(i*math.pi/5)-.06) for i in range(10)]; st=s.pg(S); N('★',st); k=.5 if t>3 else .54; N('☆',st-s.pg([(x*k,(y+.06)*k-.06) for x,y in S]))
        hf=lambda k:s.F(lambda x,y:(lambda u,v:(u*u+v*v-1)**3-u*u*v**3<=0)(x/(r*.74*k),(y+r*.02)/(r*.74*k))); N('♥',hf(1)); N('♡',hf(1)-hf(.62))
        N('※',fit({(x+1,y) for x,y in mir(dia(0,lo+W-3,W-2-tt,lo+2,tt),W-2)},W)|R(cx-1,lo+W-6,cx+2,lo+W-3)|R(cx-1,lo+3,cx+2,lo+6)|R(2,c-1,5,c+2)|R(W-5,c-1,W-2,c+2))
        h=rd(W*.36); N('♪',R(cx+1,lo+4,cx+1+tt,lo+W-1)|{(x,y) for x,y in O(h*.62,h*.46,-h*.28-.3,-r+h*.5+1)}|dia(cx+1,lo+W-2,cx+1+h-2,lo+W-2-h+1,tt+1)); N('♬',R(5,lo+4,5+tt,lo+W-1)|R(W-3-tt+1,lo+4,W-2,lo+W-1)|R(5,lo+W-1-b,W-2,lo+W-1)|R(5,lo+W-3-2*b,W-2,lo+W-3-b)|O(r*.3,r*.22,-r+4.2,-r+r*.3)|O(r*.3,r*.22,r-5.2,-r+r*.3))
        # 화살표
        n=rd(W*.3); ar=lambda x,y,k:dia(x,y+k,x+k,y,t)|dia(x+k,y,x,y-k,t); rt=R(1,c-b//2,W-1-t//2,c-b//2+b)|{(x,y) for x,y in ar(W-2-t-n+0,c-(0 if b%2 else 0),n)}; rt=fit(rt|{(x,2*c-y) for x,y in rt} if b%2 else rt|{(x,2*c-1-y) for x,y in rt},W)
        N('→',rt); N('←',{(W-1-x,y) for x,y in rt}); k2=rd(W*.2) if t<4 else 3; h2=ar(W-2-t-k2,c,k2); h2|={(x,2*c-(1-b%2)-y) for x,y in h2}; h2|={(W-1-x,y) for x,y in h2}; N('↔',fit(R(2,c-b//2,W-2,c-b//2+b)|h2,W))
        xx=(W-t)//2; z=dia(xx,lo+W-2,xx-n,lo+W-2-n); u=fit(z|{(2*xx+t-1-x,y) for x,y in z}|R(xx,lo+1,xx+t,lo+W-2),W)
        N('↑',u); N('↓',{(x,2*lo+W-1-y) for x,y in u}); gg=2 if t<4 else 1; N('⇒',fit(R(1,c+gg,W-2-t-gg,c+gg+b)|R(1,c-gg-b+1,W-2-t-gg,c-gg+1)|dia(W-2-t-n,c+n,W-2-t,c)|dia(W-2-t,c,W-2-t-n,c-n),W))
        # 셈
        c+=t<4; e=L['+'][1]; x0=(W-e)//2; B=lambda y:R(x0,y,x0+e,y+b); p1=rd(e/2-t/2); V=lambda a_,z_:R(x0+p1,a_,x0+p1+t,z_)
        N('±',B(c+2)|V(c+2-rd(e*.36)+b//2,c+2+rd(e*.36)+b-b//2)|B(c-rd(e*.5))); k=(e-t)//2; xm=fit(mir(dia(0,2*k,2*k,0),2*k+t),2*k+t); N('×',{(x+(W-2*k-t)//2,y+c-k) for x,y in xm}); dv=V(c+b+2,c+2*b+3) if t<4 else V(c+4,c+7); N('÷',B(c-b//2)|dv|{(x,2*(c-b//2)+b-1-y) for x,y in dv})
        eq=B(c+1+b//2)|B(c-1-b//2-b+(b%2)); N('≠',eq|dia(x0+rd(e*.72),c+rd(e*.48),x0+rd(e*.72)-rd(e*.46),c-rd(e*.48),tt)); lt,lw=L['<']; le={(x+(W-lw)//2,y-rd(C*.46)+c+b) for x,y in lt}; ub=min(y for _,y in le)-2-b; N('≤',le|R((W-lw)//2,ub,(W-lw)//2+lw,ub+b)); N('≥',{(W-1-x,y) for x,y in G['≤'][0]})
        q=rd(W*.5); rg=lambda x:chip(R(x,c-q//2+1,x+q,c+q//2)-R(x+t,c-q//2+1+b,x+q-t,c+q//2-b),x,c-q//2+1,x+q,c+q//2,2,['tl','tr','bl','br']); N('∞',rg(1)|rg(W-1-q)); c-=t<4; N('√',R(cx-1,lo+W-3-b,W-1,lo+W-3)|fit(dia(cx-1,lo+W-4,cx-4,lo+2),W)|fit(dia(2,c,cx-4,lo+2),W)); N('✓',fit(dia(W-2-t,lo+W-5,rd(W*.34),lo+4)|dia(2,c-1,rd(W*.34),lo+4),W))
        p,v=L['~']; N('〜',{(x+(W-v)//2,y) for x,y in p}); [N(c,p,v) for c in '〜～∼']
        # 묶음표
        H1=lo+W-1; H0=lo; hb=rd(W*.45); co_=lambda x,y,w_,h_,tx,ty:R(x,y-h_,x+tx,y)|R(x,y-ty,x+w_,y); z=lambda p:{(W-1-x,2*lo+W-1-y) for x,y in p}
        N('「',co_(W-2-hb+0,H1,hb-1,rd(W*.62),t,b)); N('」',z(G['「'][0])); tt_,bb_=tt,bb; tt=2; bb=min(bb,2); w2=2*tt+3; ow=max(hb,w2+4); x1=W-2-ow; hh=rd(W*.66); oo=R(x1,H1-hh,W-2,H1)-R(x1+w2,H1-hh,W-2,H1-2*bb-2); N('『',oo-(R(x1+tt,H1-hh+bb,W-2,H1-bb)-R(x1+w2-tt,H1-hh,W-2,H1-bb-2)|set())if 0 else (oo-(R(x1+tt,H1-hh+bb,x1+w2-tt,H1-bb)|R(x1+tt,H1-bb-2,W-2,H1-bb)))); N('』',z(G['『'][0])); tt,bb=tt_,bb_
        hg=rd(W*.2); hc=rd(W*.42); hx=lambda x:fit(dia(x+hg,c+hc,x,c)|dia(x,c,x+hg,c-hc),W); N('〈',hx(W-3-t-hg)); N('〉',{(W-1-x,y) for x,y in G['〈'][0]}); N('《',hx(W-3-t-hg)|hx(W-3-t-hg-t-2)); N('》',{(W-1-x,y) for x,y in G['《'][0]})
        N('【',{(x,y) for x in range(W-9,W-1) for y in range(H0,H1+1) if x<W-9+3+rd(4*abs((y-c)/(W/2))**1.6)}); N('】',{(W-1-x,y) for x,y in G['【'][0]}); kk=rd(W*.16); N('〔',R(W-2-t-kk,H0+kk,W-2-kk,H1+1-kk)|dia(W-2-t,H1,W-2-t-kk,H1-kk)|dia(W-2-t-kk,H0+kk,W-2-t,H0)); N('〕',{(W-1-x,y) for x,y in G['〔'][0]})
        hh=rd(C*.26); sm=lambda x,c_:fit(dia(x+hh-1,c_+hh,x,c_,tt)|dia(x,c_,x+hh-1,c_-hh,tt),99); sw=hh-1+tt; cc=rd(C*.42); N('‹',sm(0,cc),sw); N('›',{(sw-1-x,y) for x,y in G['‹'][0]},sw); N('«',sm(0,cc)|sm(tt+2,cc),sw+tt+2); N('»',{(sw+tt+1-x,y) for x,y in G['«'][0]},sw+tt+2)
        # 작은 글자를 품은 것
        ri=O(r*.98,r*.98)-O(r*.98-tt,r*.98-bb-(0)); md=c+5+(0 if W%2 else 0)+1; di=O(r*.98,r*.98)
        for i in range(1,21):
            n,_=s.num(str(i),s.cx+.5,md); N(chr(0x245F+i),(ri-near(n))|n)
            if i<11: N(chr(0x2775+i),di-n)
            pl=chip(R(0,H0+2,tt,H1)|R(0,H0+2,tt+1,H0+2+bb)|R(0,H1-bb,tt+1,H1),0,H0+2,tt+1,H1,1,['tl','bl']); pr={(W-1-x,y) for x,y in pl}; nn=s.num(str(i),s.cx+.5,md,2 if i<10 or W>21 or i<20 else 2)[0]; N(chr(0x2473+i),(pl|pr)|{q for q in nn if tt<=q[0]<W-tt})
        e=1 if t<4 else 0; ju=set(E.jamo('ㅈ',(5+e,c-1,W-5-e,c+7+e),2,1,'A'))|R(4,c-4,W-4,c-3)|R(cx-1,c-8-e,cx+1,c-4); N('㈜',pl|pr|ju)
        for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'):
            k=5 if t<4 else 4; hj=k+(1 if j in'ㅊㅎㄹ' else 0); bx=(cx-k,c-hj,cx+k+1,c+hj+1); tb=2; bh=2 if t>3 and j not in'ㄹㅌㅊㅎㅋㅂㅈ' else 1; q=set(E.jamo(j,bx,tb,bh,'A')); N(chr(0x3260+i),(ri-near(q))|q)
        # 온각 로마자
        from pixel import latin
        for k in range(33,127):
            q=L.get(chr(k))
            if q and k!=126: p,v=q; N(chr(0xFEE0+k),{(x+(W-v)//2,y) for x,y in p})
        N('、',dia(1,lo+6,1+rd(W*.2),lo+2,t)); dd=rd(W*.3); N('。',chip(R(1,lo+1,1+dd,lo+1+dd)-R(3,lo+1+min(bb,2),dd-1,lo+1+dd-min(bb,2)),1,lo+1,1+dd,lo+1+dd,2 if dd>6 else 1,['tl','tr','bl','br']))
        for a_,b_ in('，,','．.'): N(a_,{(x+2,y) for x,y in L[b_][0]})
        N('｢',{(x-W//2+1,y) for x,y in G['「'][0]},W//2); N('｣',G['」'][0],W//2)
        for a_,b_ in zip('￠￡￥￦','¢£¥₩'): p,v=L[b_]; N(a_,{(x+(W-v)//2,y) for x,y in p})
        # 위아래 첨자와 분수
        sup=lambda n,top:s.num(n,0,top)[0]; w3=lambda n:(sup(n,0),s.num(n,0,0)[1])
        def nm(n,x,top): p,w_=s.num(n,0,top); l=min(a for a,_ in p); return {(a-l+x,q) for a,q in p},w_
        for ch,n in zip('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789'): p,w_=nm(n,0,C); N(ch,p,w_)
        for k in range(10): p,w_=nm(str(k),0,6); N(chr(0x2080+k),p,w_)
        for ch,a_,b_ in('½12','¼14','¾34','⅓13','⅔23'): p,w1=nm(a_,0,C); w_=w1+9; q,w2=nm(b_,w_,10); sl=dia(w_-1,C-1,w1-2,0,2); N(ch,p|q|(sl-near(near(p))-near(near(q))),w_+w2)
        # 그 밖
        ci=lambda a_,x,h_:chip(R(x,h_,x+a_,h_+a_)-R(x+tt,h_+bb,x+a_-tt,h_+a_-bb),x,h_,x+a_,h_+a_,2 if a_>6 else 1,['tl','tr','bl','br']); da=2*tt+3; N('°',ci(da,0,C-da),da); p,v=L['C']; N('℃',ci(da,0,C-da)|{(x+da+1,y) for x,y in p},v+da+1)
        for ch,q in('©','###|#..|#..|#..|###'),('®','##.|#.#|##.|#.#|#.#'): N(ch,ri|s.art(q,cx-3+(0),md))
        tm=s.art('###.#...#|.#..##.##|.#..#.#.#|.#..#...#|.#..#...#',0,C); N('™',tm,18); p,v=L['N']; N('№',set(p)|{(x+v+1,y) for x,y in ci(da+1,0,rd(C*.4))}|R(v+2,rd(C*.4)-2-bb,v+1+da,rd(C*.4)-2),v+da+2)
        p,v=L['u']; N('µ',set(p)|R(0,-M.D,t,2),v); p,v=L['-']; N('¬',R(0,rd(C*.5),W-5,rd(C*.5)+b)|R(W-5-t,rd(C*.5)-b-2,W-5,rd(C*.5)),W-5); v=t-(t>3); N('¦',R(0,rd(C*.55),v,C+2)|R(0,-3,v,rd(C*.36)),v)
        v=2*t+5; N('†',R((v-t)//2,0,(v-t)//2+t,C)|R(0,C-b-rd(C*.22),v,C-rd(C*.22)),v); N('‡',G['†'][0]|R(0,rd(C*.22),v,rd(C*.22)+b),v)
        v=2*t+4; h1=rd(C*.36); rg=M.ring(0,h1-b+0,v,C-h1+b,'tl tr bl br',2); N('§',M.ring(0,C-h1-b+0,v,C,'tl tr bl',2,'r')-R(v-t,C-h1-b,v,C-h1-b+0)|M.ring(0,h1-1,v,C-h1+1,'tl tr bl br',2)|M.ring(0,0,v,h1+b,'tr bl br',2,'l'),v); v=2*t+t+2; N('¶',chip(R(0,rd(C*.42),v-t-1,C),0,rd(C*.42),v-t-1,C,3,['tl','bl'])|R(v-t-tt-1,0,v-t-1,C)|R(v-tt,0,v,C)|R(v-t-tt-1,C-b,v,C),v)
        f=rd(C*.6); N('ª',s.art('##.|..#|###|#.#|###|...|###',0,C,2,1 if C<19 else 1),6); N('º',s.art('###|#.#|#.#|#.#|###|...|###',0,C,2,1),6)
        p,v=s.M.dia(t-1,C-1,0,C-b-2,t),2*t-1; N('´',p,v); N('′',dia(2,C,0,C-2*b-1,t),t+2); N('″',G['′'][0]|{(x+t+1,y) for x,y in G['′'][0]},2*t+3); N('¨',R(0,C-b,t,C)|R(2*t,C-b,3*t,C),3*t); N('¯',R(0,C-b,2*t+3,C),2*t+3); N('˛',R(0,-2,t-1,0)|R(1,-4,2*t-3,-2),2*t-3 if t>3 else 3); N('¸',R(t-2,-2,2*t-3,0)|R(0,-4,t,-2),2*t-3 if t>3 else 3)
        sb=lambda w_:R(0,0,w_,b)|R(0,C-b,w_,C)
        for k in(1,2,3): v=2*(t-1)+k*t+(k-1)*(t-1 if t>3 else t); N('ⅠⅡⅢ'[k-1],sb(v)|set().union(*[R(t-1+i*(2*t-1 if t>3 else 2*t),0,t-1+i*(2*t-1 if t>3 else 2*t)+t,C) for i in range(k)]),v)
        # 로마 숫자 4~10: 위아래를 이어 한 글자로 묶는다
        gp=t-1 if t>3 else t
        for i,q in enumerate(['IV','V','VI','VII','VIII','IX','X']):
            x=t-1; p=set()
            for c_ in q: z,zw=(R(0,0,t,C),t) if c_=='I' else L[c_]; p|={(a_+x,y) for a_,y in z}; x+=zw+(gp if c_=='I' else 1 if c_=='V' else 1)
            x+=t-1-(gp if q[-1]=='I' else 1); N(chr(0x2163+i),p|sb(x),x)
        p,v=L['F']; N('℉',ci(da,0,C-da)|{(x+da+1,y) for x,y in p},v+da+1)
        for a_,b_ in zip('ˆˇ˚˜˘˙˝','âšåãğżő'): p=[q for q in L[b_][0] if q[1]>=X]; m_=min(x for x,_ in p); N(a_,{(x-m_,y) for x,y in p},max(x for x,_ in p)-m_+1)
        for a_ in '「」『』〈〉《》【】〔〕': p=G[a_][0]; m_=min(x for x,_ in p); G[a_]=({(x-m_,y) for x,y in p},max(x for x,_ in p)-m_+1)      # 묶음표는 앞뒤 빈자리를 두지 않는다
        G.update({a:(p,A) for a,p in s.boxes().items()}); return G
    def mixed(s):
        from pixsigns import MIX
        return s.boxes([(m[0],tuple(map(int,m[1:]))) for m in MIX.split()])
    def boxes(s,mix=None):
        """선그림. 줄과 줄, 글자와 글자가 틈 없이 이어진다"""
        A,y0,y1=s.A,s.y0,s.y1; t,b=s.M.t,s.M.b; G={}; cx=A//2; cy=(y0+y1)//2
        def seg(u,d,l,r):
            p=set(); V={1:[(cx-t//2,t-1)],2:[(cx-t//2-1,t+1)],3:[(cx-t,max(1,t-2)),(cx+t-max(1,t-2),max(1,t-2))]}; H={1:[(cy-b//2,max(1,b-1))],2:[(cy-b//2-(b>2),b+1)],3:[(cy-b-(b>2),max(1,b-1)),(cy+b,max(1,b-1))]}
            lv=max(u,d); lh=max(l,r)
            xl=min(a for a,_ in V[lv]) if lv else cx; xr=max(a+w for a,w in V[lv]) if lv else cx; yl=min(a for a,_ in H[lh]) if lh else cy; yh=max(a+w for a,w in H[lh]) if lh else cy
            if l: p|=set().union(*[R(0,a,xr,a+w) for a,w in H[l]])
            if r: p|=set().union(*[R(xl,a,A,a+w) for a,w in H[r]])
            if u: p|=set().union(*[R(a,yl,a+w,y1) for a,w in V[u]])
            if d: p|=set().union(*[R(a,y0,a+w,yh) for a,w in V[d]])
            if lv==3 and lh==3:      # 겹선은 안쪽을 비운다
                (a0,w0),(a1,_)=V[3]; (c0,h0),(c1,_)=H[3]; p-=R(a0+w0,c0+h0,a1,c1)
                if u and d: 
                    if r: p-=R(a1,c0+h0,a1+w0,c1)
                    if l: p-=R(a0,c0+h0,a0+w0,c1)
                if l and r:
                    if u: p-=R(a0+w0,c1,a1,c1+h0)
                    if d: p-=R(a0+w0,c0,a1,c0+h0)
            return p
        if mix: return {ch:seg(*q) for ch,q in mix}
        for k,g in((1,'─│┌┐└┘├┤┬┴┼'),(2,'━┃┏┓┗┛┣┫┳┻╋'),(3,'═║╔╗╚╝╠╣╦╩╬')):
            for ch,(u,d,l,r) in zip(g,((0,0,1,1),(1,1,0,0),(0,1,0,1),(0,1,1,0),(1,0,0,1),(1,0,1,0),(1,1,0,1),(1,1,1,0),(0,1,1,1),(1,0,1,1),(1,1,1,1))): G[ch]=seg(u*k,d*k,l*k,r*k)
        tv=t-1; th=max(1,b-1); vx=cx-t//2; hy=cy-b//2; q=3
        for ch,(sx,sy) in zip('╭╮╯╰',((1,-1),(-1,-1),(-1,1),(1,1))):
            p=seg(*((0,1,0,1) if (sx,sy)==(1,-1) else (0,1,1,0) if (sx,sy)==(-1,-1) else (1,0,1,0) if (sx,sy)==(-1,1) else (1,0,0,1))); x0=vx if sx>0 else vx+tv-1; yy=hy+th-1 if sy<0 else hy
            for i in range(q):
                for j in range(q-i): p.discard((x0+sx*i,yy+sy*j))
            x1=vx+tv if sx>0 else vx-1; y2=hy-1 if sy<0 else hy+th
            for i in range(q-1):
                for j in range(q-1-i): p.add((x1+sx*i,y2+sy*j))
            G[ch]=p
        f=R(0,y0,A,y1); h=y1-y0
        for i in range(1,9): G[chr(0x2580+i)]=R(0,y0,A,y0+rd(h*i/8))
        for i in range(1,8): G[chr(0x2590-i)]=R(0,y0,rd(A*i/8),y1)
        G['▀']=R(0,y0+h//2,A,y1); G['▐']=R(A//2,y0,A,y1); G['░']={q for q in f if (q[0]+2*(q[1]%2))%4==0}; G['▒']={q for q in f if sum(q)%2==0}; G['▓']={q for q in f if (q[0]+2*(q[1]%2))%4}
        return G
CR=Roman(SCAN,20,14,5,15,13,co=4,slab=True,diaA=False,zero=False)
AR=Roman(ARCADE,17,13,5,16,14,co=4)
CS=Signs(CR,27,-3,-7,25); AS=Signs(AR,22,-2,-6,21)
if __name__=='__main__':
    import sys
    from PIL import Image,ImageDraw
    M={'cr':CR,'ar':AR}[sys.argv[1]]; E=M.E; SG={'cr':CS,'ar':AS}[sys.argv[1]]; ALL={**SG.all(),**M.G}; u=int(sys.argv[3]); T=sys.argv[4].split('|'); H=(E.H+9)*u; im=Image.new('L',(1900,H*len(T)+10),255); d=ImageDraw.Draw(im)
    from grid import key
    for r,l in enumerate(T):
        x=10; y0=(r+1)*H-8*u
        for ch in l:
            if ch==' ': x+=7*u; continue
            if '가'<=ch<='힣': p=E.syl(*key(ord(ch)-0xAC00)); p={(a,b-(3 if E is SCAN else 2)) for a,b in p}; w=E.W-1
            elif ch in ALL: p,w=ALL[ch]; w=w if w is not None else E.W
            else: continue
            for a,b in p: d.rectangle((x+a*u,y0-(b+1)*u,x+(a+1)*u-1-(u>4),y0-b*u-1-(u>4)),fill=0)
            x+=(w+2)*u
    im.save(sys.argv[2])
