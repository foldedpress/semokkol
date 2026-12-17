# 픽셀 세 벌의 부호: 직접 그린 것(marks.txt, symbols.txt)과 계산으로 짠 것
from pixel import latin
S=latin('symbols.txt'); M=latin('marks.txt')
R=lambda rows,x,top:{(x+i,top-k) for k,r in enumerate(rows) for i,c in enumerate(r) if c=='#'}
D3={'0':'###|#.#|#.#|#.#|###','1':'.#.|##.|.#.|.#.|###','2':'###|..#|###|#..|###','3':'###|..#|.##|..#|###','4':'#.#|#.#|###|..#|..#','5':'###|#..|###|..#|###','6':'###|#..|###|#.#|###','7':'###|..#|..#|.#.|.#.','8':'###|#.#|###|#.#|###','9':'###|#.#|###|..#|###'}
num=lambda s,x,top:set().union(*[R(D3[c].split('|'),x+4*i,top) for i,c in enumerate(s)])
def ext(L,A,cap=12,xh=8):
    """글자 -> (점, 폭). 점의 왼쪽 끝은 0, 폭은 잉크 폭"""
    G={}; t=cap-1
    for q in (S,M): G.update(q)
    for i,c in enumerate('¹²³'): G[c]=(num(str(i+1),0,t),3)
    G['⁰']=(num('0',0,t),3)
    for i in range(4,10): G[chr(0x2070+i)]=(num(str(i),0,t),3)
    for i in range(10): G[chr(0x2080+i)]=(num(str(i),0,2),3)
    for c,a,b in('½12','¼14','¾34','⅓13','⅔23'): G[c]=(num(a,0,t)|num(b,8,4)|{(3+(i*6+5)//t,i) for i in range(t+1)},11)
    for c,n in('‐',6),('–',8),('—',14),('―',16): G[c]=({(x,y) for x in range(n) for y in((5,) if n>6 else (5,4))},n)
    G['‥']=({(x,y) for x in(0,1,4,5) for y in(0,1)},6)
    for a,b in zip('ˆˇ˚˜˘˙˝','âšåãğżő'): p=[q for q in A[b][0] if q[1]>=xh]; m=min(x for x,_ in p); G[a]=({(x-m,y) for x,y in p},max(x for x,_ in p)-m+1)
    d=R(['.##.','#..#','#..#','.##.'],0,cap-1); p,w=L['F']; G['℉']=(d|{(x+5,y) for x,y in p},w+5)
    for i,q in enumerate(['I','II','III','IV','V','VI','VII','VIII','IX','X']):      # 로마 숫자: 위아래를 이어 한 글자로 묶는다
        x=1; p=set()
        for c in q: z,zw=({(a,b) for a in(0,1) for b in range(cap)},2) if c=='I' else L[c]; p|={(a+x,b) for a,b in z}; x+=zw+(2 if c=='I' else 1)
        x+=1-(2 if q[-1]=='I' else 1); G[chr(0x2160+i)]=(p|{(a,b) for a in range(x) for b in(0,cap-1)},x)
    return G
def wide(L):
    """열여섯 칸 글자: 점은 제자리"""
    G={}; C=lambda f:{(x,y) for x in range(16) for y in range(-3,13) if f(x-7.5,y-4.5)}
    ring=lambda r,t=1.0:(lambda x,y:r-t<=(x*x+y*y)**.5<r)
    egg=lambda a,b:(lambda x,y:(x/a)**2+(y/b)**2<1); ci=C(egg(7.2,7.95))-C(egg(6.1,6.9));      # 옆 원과 닿지 않게 양옆을 한 칸씩 비운다
    G['○']=C(ring(6.6,1.6));G['●']=C(lambda x,y:x*x+y*y<6.6**2);G['◎']=C(ring(7.1,1.1))|C(lambda x,y:x*x+y*y<3.2**2)
    tri=lambda x,y:y>=-5.5 and abs(x)*2<=6.5-y+.6 and y<=6.5
    def two(a,b,f):
        p=C(f); G[a]=p; G[b]={(x,y) for x,y in p if not all((x+i,y+j) in p for i,j in((1,0),(-1,0),(0,1),(0,-1)))}
    two('▲','△',tri);two('▼','▽',lambda x,y:tri(x,-y));two('▶','▷',lambda x,y:tri(y,x));two('◀','◁',lambda x,y:tri(y,-x));two('◆','◇',lambda x,y:abs(x)+abs(y)<=7)
    for i in range(1,21): s=str(i); G[chr(0x245F+i)]=ci|num(s,7 if i<10 else 5 if i<20 else 5,6)
    from pixroman import KS
    for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'):
        h=7 if j in'ㅊㅎ' else 6 if j in'ㄹㅈㅌ' else 5; y=2 if h>5 else 2; G[chr(0x3260+i)]=ci|set(KS.jamo(j,(5 if j!='ㅍ' else 4,y,11 if j!='ㅍ' else 12,y+h),2,1,'A'))
    # 온각 로마자와 부호
    for c in range(33,127):
        px,w=L.get(chr(c)) or S.get(chr(c)) or (set(),0)
        if px: d=(16-w)//2; G[chr(0xFEE0+c)]={(x+d,y) for x,y in px}
    G['、']=R(['##..','.##.','..##'],2,2);G['。']=R(['.###.','##.##','##.##','.###.'],2,2)
    for a,b in('，,','．.'): G[a]={(x+2,y) for x,y in L[b][0]}
    G['〜']=G['～']={(x+3,y) for x,y in S['〜'][0]}; 
    for a,b in('｢「','｣」'): G[a]={(x+(1 if a=='｢' else 6),y) for x,y in S[b][0]}
    for a,b in zip('￠￡￥￦','¢£¥₩'): px,w=M[b]; G[a]={(x+(16-w)//2,y) for x,y in px}
    # 괄호 숫자, 검은 원 숫자, 원 가나다, ㈜
    pl=R(['..#','.#.','#..','#..','#..','#..','#..','#..','#..','.#.','..#'],1,9); pr={(15-x,y) for x,y in pl}
    for i in range(1,21): s=str(i); G[chr(0x2473+i)]=pl|pr|num(s,6 if i<10 else 4,6)
    for i in range(1,11): s=str(i); G[chr(0x2775+i)]=C(egg(7.2,7.95))-num(s,7 if i<10 else 5,6)
    G['㈜']=pl|pr|R(['.######.','...##...','.##..##.','........','########','...##...','...##...'],4,7)
    for i,j in enumerate('ㄱㄴㄷㄹㅁㅂㅅㅇ'): pass
    return G
MIX='┍0102 ┎0201 ┑0120 ┒0210 ┕1002 ┖2001 ┙1020 ┚2010 ┝1102 ┞2101 ┟1201 ┠2201 ┡2102 ┢1202 ┥1120 ┦2110 ┧1210 ┨2210 ┩2120 ┪1220 ┭0121 ┮0112 ┯0122 ┰0211 ┱0221 ┲0212 ┵1021 ┶1012 ┷1022 ┸2011 ┹2021 ┺2012 ┽1121 ┾1112 ┿1122 ╀2111 ╁1211 ╂2211 ╃2121 ╄2112 ╅1221 ╆1212 ╇2122 ╈1222 ╉2221 ╊2212'
def mixed(): return boxes(mix=True)
def boxes(mix=False):
    """선그림과 채움. 칸은 x 0..15(반각은 0..7), y -3..12. 반환: 글자 -> (점, 폭)"""
    G={}
    def lines(u,d,l,r):
        p=set()
        def seg(k,horiz,a,b):
            o={1:(4,),2:(4,5),3:(3,6)}[k] if horiz else {1:(8,),2:(7,8),3:(6,9)}[k]
            return {(t,q) if horiz else (q,t) for t in range(a,b+1) for q in o}
        if l: p|=seg(l,True,0,9 if 3 in(u,d) else 8)
        if r: p|=seg(r,True,6 if 3 in(u,d) else 7 if 2 in(u,d) else 8,15)
        if u: p|=seg(u,False,3 if 3 in(l,r) else 4,12)
        if d: p|=seg(d,False,-3,6 if 3 in(l,r) else 5 if 2 in(l,r) else 4)
        return p
    if mix: return {m[0]:lines(*map(int,m[1:])) for m in MIX.split()}      # 굵기가 다른 선이 만나는 것
    for k,s in((1,'─│┌┐└┘├┤┬┴┼'),(2,'━┃┏┓┗┛┣┫┳┻╋'),(3,'═║╔╗╚╝╠╣╦╩╬')):
        for ch,(u,d,l,r) in zip(s,((0,0,1,1),(1,1,0,0),(0,1,0,1),(0,1,1,0),(1,0,0,1),(1,0,1,0),(1,1,0,1),(1,1,1,0),(0,1,1,1),(1,0,1,1),(1,1,1,1))): G[ch]=(lines(u*k,d*k,l*k,r*k),16)
    for ch,(sx,sy) in zip('╭╮╯╰',((1,-1),(-1,-1),(-1,1),(1,1))):
        p={(8+sx*(3+i),4) for i in range(0,13)}|{(8,4+sy*(3+i)) for i in range(0,13)}|{(8+sx*2,4+sy*0) ,(8+sx*1,4+sy*1),(8,4+sy*2)}
        G[ch]=({(x,y) for x,y in p if 0<=x<16 and -3<=y<=12},16)
    full=[(x,y) for x in range(16) for y in range(-3,13)]
    for i in range(1,9): G[chr(0x2580+i)]=({q for q in full if q[1]<-3+2*i},16)
    for i in range(1,8): G[chr(0x2590-i)]=({q for q in full if q[0]<2*i},16)
    G['▀']=({q for q in full if q[1]>=5},16);G['▐']=({q for q in full if q[0]>=8},16)
    G['░']=({q for q in full if (q[0]+2*(q[1]%2))%4==0},16);G['▒']=({q for q in full if sum(q)%2==0},16);G['▓']=({q for q in full if (q[0]+2*(q[1]%2))%4},16)
    return G
