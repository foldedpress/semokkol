"""픽셀 벌의 로마자. 기운모꼴은 두 줄에 한 칸씩 기울고, 대문자 12줄, 소문자 8줄, 밑 3줄이다.
빗금이 든 글자는 기울인 뒤에도 계단이 고르도록 grid.Slant.slope()로 짠다"""
from pixel import latin
from grid import Slant,R
KS=Slant(W=15,H=15,TV=2,TH=1,NORM=4,corner=1,base=5); KS.shy=True
def dia(x0,y0,x1,y1,t=2):
    """위 (x0,y0)에서 아래 (x1,y1)까지 빗금. 좌표는 획의 왼쪽 칸"""
    n=y0-y1; ys=[y0-i for i in range(n+1)]; p=set()
    for (x,w),y in zip(KS.slope([x0+(x1-x0)*i/n for i in range(n+1)],ys,t),ys): p|=R(x,y,x+w,y+1)
    return p
def kiunmo():
    G=dict(latin('kiunmo.txt')); V=lambda x,y0=0,y1=12:R(x,y0,x+2,y1); B=lambda x0,x1,y:R(x0,y,x1,y+1); C=11; X=7
    d={}
    d['A']=dia(4.5,C,0,0)|dia(4.5,C,9,0)|B(2,9,3)
    d['K']=V(0)|dia(7,C,1,5)|dia(2,6,8,0)
    d['M']=V(0)|V(11)|dia(2,C-1,5.5,3)|dia(9,C-1,5.5,3)
    d['N']=V(0)|V(9)|dia(2,C-1,7,1)
    d['R']=set(G['P'][0])|dia(3,5,7,0)
    d['V']=dia(0,C,4.5,0)|dia(9,C,4.5,0)
    d['W']=dia(0,C,3,0)|dia(7,C-2,3,0)|dia(7,C-2,11,0)|dia(14,C,11,0)
    d['X']=dia(0,C,8,0)|dia(8,C,0,0)
    d['Y']=dia(0,C,4,5)|dia(8,C,4,5)|R(4,0,6,6)
    d['Z']=B(0,9,C)|B(0,9,0)|dia(7,C-1,0,1)
    d['k']=V(0)|dia(6,X,1,3)|dia(2,4,6,0)
    d['v']=dia(0,X,3.5,0)|dia(7,X,3.5,0)
    d['w']=dia(0,X,2.5,0)|dia(6,X-1,2.5,0)|dia(6,X-1,9,0)|dia(11.5,X,9,0)
    d['x']=dia(0,X,6,0)|dia(6,X,0,0)
    d['y']=dia(0,X,3.5,0)|dia(7,X,1,-3)|B(-1,2,-3)
    d['z']=B(0,8,X)|B(0,8,0)|dia(6,X-1,0,1)
    d['2']=B(1,7,C)|R(0,9,2,11)|R(6,7,8,11)|dia(6,7,0,1)|B(0,8,0)
    d['4']=dia(5,C,0,4)|B(0,9,3)|R(5,0,7,8)
    d['7']=B(0,8,C)|dia(6,C-1,1,0)
    d['%']=R(0,8,4,12)-R(1,9,3,11)|R(8,0,12,4)-R(9,1,11,3)|dia(8,C,2,0)
    d['&']=B(2,6,C)|R(1,8,3,11)|R(5,8,7,11)|B(2,6,7)|dia(2,7,7,0)|R(0,1,2,5)|B(1,5,0)|dia(8,4,4,0)|B(1,3,5)
    d['/']=dia(6,12,0,-2); d['\\']=dia(0,12,6,-2)
    d['<']=dia(5,9,0,5)|dia(0,5,5,1); d['>']=dia(0,9,5,5)|dia(5,5,0,1)
    d['?']=B(1,7,C)|R(0,9,2,11)|R(6,7,8,11)|dia(6,7,3,4)|R(3,3,5,5)|R(3,0,5,2)
    d['Æ']=dia(5,C,0,0)|V(6)|B(5,14,C)|B(8,13,7)|B(8,14,0)|B(2,8,3)
    d['Ø']=set(G['O'][0])|dia(7,10,2,1,1); d['ø']=set(G['o'][0])|dia(5,6,2,1,1)
    d['¥']=d['Y']|B(0,10,5)|B(0,10,3); d['₩']={(x+1,y) for x,y in d['W']}|B(0,19,7)      # 가로획 둘이면 W의 속이 메워진다
    d['¿']={(8-x,8-y) for x,y in d['?']}
    for k,p in d.items(): G[k]=(p,max(x for x,_ in p)+1)
    return G
BARE=set('#%&@$₩')        # 부리를 붙이지 않는 부호
# ───── 악센트. 픽셀 벌은 모양을 그대로 얹고, 방울모꼴은 한 치수 작은 방울로 얹는다
AC={'\u0301':'..##|##..','\u0300':'##..|..##','\u0302':'..##..|##..##','\u0303':'.##.#|#.##.','\u0308':'##..##|##..##','\u030a':'.####.|##..##|.####.','\u0304':'######','\u030c':'##..##|..##..','\u0306':'##...##|.#####.','\u0307':'##|##','\u030b':'.##.##|##.##.'}
CH={'\u0301':'ÁÉÍÓÚÝáéíóúýĆćĹĺŃńŔŕŚśŹź','\u0300':'ÀÈÌÒÙàèìòù','\u0302':'ÂÊÎÔÛâêîôûĈĉĜĝĤĥĴĵŜŝŴŵŶŷ','\u0303':'ÃÑÕãñõĨĩŨũ','\u0308':'ÄËÏÖÜŸäëïöüÿ','\u030a':'ÅåŮů','\u0304':'ĀĒĪŌŪāēīōū','\u030c':'ŠŽČšžčĎĚěŇňŘřŤ',
 '\u0306':'ĂăĔĕĞğĬĭŎŏŬŭ','\u0307':'ĊċĖėĠġİŻż','\u030b':'ŐőŰű'}
def low(px,k,xh):
    """h와 l의 어센더에서 k줄을 빼서 악센트 자리를 낸다"""
    return {(x,y-k if y>=xh+k else y) for x,y in px if not xh<=y<xh+k}
def barred(L,C,X,D,t,b):
    """라틴 확장 A 가운데 칸만으로 짜는 글자: 획이 가로지르는 것, 묶은 것, 꼬리가 내려가는 것"""
    G={}; sh=lambda p,x,y=0:{(a+x,c+y) for a,c in p}; ov=1 if t<3 else 2; g=2 if t>1 else 1
    bb=b if C-X-b>3 or b==1 else b-1; y=X+(C-X-bb)//2 if t>1 else X+1; up=C+(t==1)      # 방울모꼴은 어센더가 짧아 한 칸 키워 자리를 낸다
    p,w=L['d']; G['đ']=(set(p)|R(w-t,X,w,up)|R(w-t-2*ov-(t>1),y,w+ov,y+bb),w+ov)
    p,w=L['h']; G['ħ']=(sh(p,ov)|R(ov,X,ov+t,up)|R(0,y,2*ov+t+(t>1)*2,y+bb),w+ov)
    p,w=L['H']; m=max(c for a,c in p if t<=a<w-t)+1; y=m+(C-m-b+1)//2; G['Ħ']=(sh(p,ov)|R(0,y,w+2*ov,y+b),w+2*ov)
    p,w=L['T']; x=(w-t)//2; y=round(C*.36); G['Ŧ']=(set(p)|R(x-2*ov+(t<2),y,x+t+2*ov-(t<2),y+b),w)
    p,w=L['t']; x=min(a for a,c in p if c==X//2); y=X//2-b+(t<2); l=max(0,ov-x); G['ŧ']=(sh(p,l)|R(x+l-ov,y,x+l+t+ov+1,y+b),w+l)
    for a,q in('Ł','L'),('ł','l'):
        p,w=L[q]; x=min(z for z,c in p if c==C//2); n=t+1 if t>1 else 1; y=C//2; o=max(0,n-x); z=set()
        for i in range(-n,n+1): z|=R(x+t//2+i,y+i-b//2,x+t//2+i+1,y+i-b//2+b+(t>3))
        G[a]=(sh(set(p)|z,o),max(w,x+t+n)+o)
    for a,u,v in('Ĳ','I','J'),('ĳ','i','j'): p,w=L[u]; q,v_=L[v]; s=0 if a=='ĳ' and t>1 else g-(t<2)+1; G[a]=(set(p)|sh(q,w+s),w+v_+s)
    q=L['·'][0] if '·' in L else R(0,C//2-1,t,C//2-1+t); q=sh(q,-min(a for a,_ in q),0)
    for a,u in('Ŀ','L'),('ŀ','l'): p,w=L[u]; x=max(z for z,c in p if c==C//2)+1+g; G[a]=(set(p)|sh(q,x),max(w,x+t))
    p,w=L['k']; G['ĸ']=({z for z in p if z[1]<X},w)
    for a,u in('Ŋ','N'),('ŋ','n'): p,w=L[u]; G[a]=(set(p)|R(w-t,-D,w,0)|R(w-t-(2 if t<4 else 3),-D,w,-D+b),w)
    p,w=L['f']; x=min(a for a,c in p if c==0+2); y=min(c for a,c in p if a<x and c>2); s={z for z in p if not(y<=z[1]<y+b and not x<=z[0]<x+t)}; l=min(a for a,_ in s); G['ſ']=(sh(s,-l),max(a for a,_ in s)-l+1)
    return G
art=lambda s,x,top:{(x+i,top-1-k) for k,r in enumerate(s.split('|')) for i,c in enumerate(r) if c=='#'}
def squash(px,n):
    """대문자에서 똑같은 줄 n개를 빼서 낮춘다"""
    px=set(px)
    for _ in range(n):
        rw=lambda y:frozenset(x for x,q in px if q==y); top=max(y for _,y in px)
        y=min((y for y in range(1,top-1) if rw(y)==rw(y+1)),key=lambda y:abs(y-top*.42),default=top//2); px={(a,b-(b>y)) for a,b in px if b!=y}
    return px
def short(b,h):
    """빗금이 든 대문자를 h줄로 다시 짠다"""
    B=lambda x0,x1,y:R(x0,y,x1,y+1)
    return {'A':lambda:dia(4.5,h-1,0,0)|dia(4.5,h-1,9,0)|B(2,9,2),'N':lambda:R(0,0,2,h)|R(9,0,11,h)|dia(2,h-2,7,1),'Y':lambda:dia(0,h-1,4,4)|dia(8,h-1,4,4)|R(4,0,6,5),'Z':lambda:B(0,9,h-1)|B(0,9,0)|dia(7,h-2,0,1)}[b]()
def accents(L,cap=12,xh=8,drop=2):
    import unicodedata
    G={}
    for a,chs in CH.items():
        for ch in chs:
            b=unicodedata.normalize('NFD',ch)[0]; px,w=L[b]; px=set(px); m=AC[a]; n=m.count('|')+1
            if b in 'hl': k=drop+(n>2); px=low(px,k,xh); top=cap-k+1+n
            elif b.isupper(): k=drop+(n>2); px=short(b,cap-k) if cap==12 and b in 'ANYZ' else squash(px,k); top=cap-k+1+n
            else:
                if b in 'ij': px={q for q in px if q[1]<xh}
                top=xh+1+n
            k=len(m.split('|')[0]); x=(w-k+1)//2; q=px|art(m,x,top); l=min(x_ for x_,_ in q); G[ch]=({(x_-l,y) for x_,y in q},max(w-min(l,0),max(x_ for x_,_ in q)+1))
    for a,b in('ÇC','çc','ŞS','şs','ŢT','ţt'): px,w=L[b]; G[a]=(set(px)|art('.##|.##|##.',w//2-1,0),w)
    sh=lambda p,x,y=0:{(a+x,b+y) for a,b in p}; B=lambda x0,x1,y:R(x0,y,x1,y+1)      # 아이슬란드 글자와 통화 기호
    if cap==12:
        G.update(barred({**L,'·':(R(0,5,2,7),2)},cap,xh,3,2,1)); ap=L['’'][0]
        for a,b in('ĢG','ĶK','ķk','ĻL','ļl','ŅN','ņn','ŖR','ŗr'): px,w=L[b]; x=0 if b=='r' else w//2-1; G[a]=(set(px)|art('.##|##.',x,-1),w)
        for a,b in('ĄA','ąa','ĘE','ęe','ĮI','įi','ŲU','ųu'): px,w=L[b]; x=w-2 if b in 'Aau' else w//2; G[a]=(set(px)|art('##.|##.|.##',x,0),max(w,x+3))
        G['˛']=(art('##.|##.|.##',0,0),3)
        px,w=L['g']; G['ģ']=(set(px)|art('.##|##.|##.',w//2-1,12),w)
        for a,b in('ďd','ľl','ĽL','ťt'): px,w=L[b]; x={'d':w+1,'l':4,'L':4,'t':5}[b]; G[a]=(set(px)|sh(ap,x),max(w,x+2))
        px,w=L['n']; G['ŉ']=(sh(ap,0)|sh(px,3),w+3)
        G['Ð']=(sh(L['D'][0],2)|B(0,7,6),L['D'][1]+2); G['Đ']=G['Ð']; G['Þ']=({(x,y-2) for x,y in L['P'][0] if y>1}|R(0,0,2,12),L['P'][1]); G['þ']=(set(L['b'][0])|set(L['p'][0]),8)
        G['ð']=(set(L['o'][0])|dia(1,11,6,5)|B(1,7,9),8); G['¤']=(art('##....##|.######.|.##..##.|.##..##.|.##..##.|.######.|##....##',0,9),8)
    px,w=L['i']; G['ı']=({q for q in px if q[1]<xh},w); return G
def lean(px,off=KS.off):
    """기울인 뒤에 끊기는 획을 아래 줄에서 이어 준다"""
    rows={}
    for x,y in px: rows.setdefault(y,[]).append(x)
    def runs(v):
        v=sorted(v); o=[]
        for x in v:
            if o and o[-1][1]==x-1: o[-1][1]=x
            else: o.append([x,x])
        return o
    Q={y:runs(v) for y,v in rows.items()}; p={(x+off(y),y) for x,y in px}
    for y,L in Q.items():
        s=off(y+1)-off(y)
        if not s or y+1 not in Q: continue
        for a,b in Q[y+1]:
            for c,d in L:
                if a<=d+1 and c<=b+1 and a+s>d: p|={(x+off(y),y) for x in range(d+1,a+s+1)}
    return p
