"""옛한글 낱자 42자. 한글 엔진의 낱자를 좁은 틀에 나누어 앉히고, 줄기는 한 글자 안에서 같은 굵기로 맞춘다"""
import han
from han import *
from signs import inner
PAIR={'ㅥ':'ㄴㄴ','ㅦ':'ㄴㄷ','ㅧ':'ㄴㅅ','ㅨ':'ㄴㅿ','ㅩ':'ㄹㄱㅅ','ㅪ':'ㄹㄷ','ㅫ':'ㄹㅂㅅ','ㅬ':'ㄹㅿ','ㅭ':'ㄹㆆ','ㅮ':'ㅁㅂ','ㅯ':'ㅁㅅ','ㅰ':'ㅁㅿ','ㅲ':'ㅂㄱ','ㅳ':'ㅂㄷ','ㅴ':'ㅂㅅㄱ','ㅵ':'ㅂㅅㄷ','ㅶ':'ㅂㅈ','ㅷ':'ㅂㅌ','ㅺ':'ㅅㄱ','ㅻ':'ㅅㄴ','ㅼ':'ㅅㄷ','ㅽ':'ㅅㅂ','ㅾ':'ㅅㅈ','ㆀ':'ㅇㅇ','ㆂ':'ㆁㅅ','ㆃ':'ㆁㅿ','ㆅ':'ㅎㅎ','ㅿ':'ㅿ','ㆁ':'ㆁ','ㆆ':'ㆆ'}
DOWN={'ㅱ':'ㅁ','ㅸ':'ㅂ','ㅹ':'ㅃ','ㆄ':'ㅍ'}; VOW={'ㆇ':'ㅛㅑ','ㆈ':'ㅛㅒ','ㆉ':'ㅛㅣ','ㆊ':'ㅠㅕ','ㆋ':'ㅠㅖ','ㆌ':'ㅠㅣ'}
def old(H):
    """반환: 낱자 -> 윤곽"""
    G={}; mx_=H.X0+H.W/2; my=H.Y0+H.H/2; sharp=H.corner=='sharp'
    V=lambda j:(2.2 if j=='ㅿ' else 2 if j in 'ㆁㆆ' else H.vi(j)); HO=lambda j:1.1 if j in 'ㅿㆁㆆ' else VHO(j); rowk=lambda j:2.3 if j=='ㅿ' else 3 if j in 'ㆁㆆ' else INK_(j); hol=lambda j:1.5 if j in 'ㅿㆁㆆ' else mx(HOLE,j)
    def one(j,b,tv,th):
        x0,y0,x1,y1=b; c=(x0+x1)/2
        if j=='ㅿ': e=min(tv,th*1.1); return [inner(H.poly([(x0,y0),(x1,y0),(c,y1)],'sharp') if sharp or H.corner=='cut' else H.poly([(x0,y0,40),(x1,y0,40),(c,y1,30)],'round'),e*.96)]
        if j=='ㆁ': k=(y1-y0)*.16; return H.jamo('ㅇ',(x0,y0,x1,y1-k),tv,th,'A')+[rect(c-tv*.46,y1-k-th*.5,c+tv*.46,y1)]
        if j=='ㆆ': return H.jamo('ㅇ',(x0+(x1-x0)*.04,y0,x1-(x1-x0)*.04,y1-th-H.slit),tv,th,'A')+[rect(x0,y1-th,x1,y1)]
        return H.jamo(j,b,tv,th,'A')
    def put(js,w,h,x,y,lim=1):
        """낱자들을 옆으로 나란히. 흰 공간의 몫으로 너비를 나눈다"""
        n=len(js); g=H.slit; gx=H.grx; W=w-g*(n-1); tv=min(H.tv*lim,*(W/sum(V(j)+HO(j)*gx for j in js),)*2); th=min([H.th*lim]+[(h-(H.slit*H.hgap if j in 'ㅎㆆ' else 0))/(rowk(j)+hol(j)*H.gr) for j in js]); th=min(th,tv*1.25); left=W-sum(V(j) for j in js)*tv; s=sum(HO(j) for j in js); o=[]
        for j in js: q=V(j)*tv+left*HO(j)/s; o+=one(j,(x,y,x+q,y+h),tv,th); x+=q+g
        return o
    for j,js in PAIR.items():
        n=len(js); w=H.W*(.8 if n==1 else .92 if n==2 else .97)*(1+.06*H.fill); h=H.H*(.74 if not set(js)&set('ㅎㆆㆁ') else .82)*(1+.12*H.fill); G[j]=H.union(put(js,w,h,mx_-w/2,my-h/2))
    for j,a in DOWN.items():
        w=H.W*(.8 if a!='ㅃ' else .9); h=H.H*.92; lo=h*.45; g=H.slit*1.1; v=w*.74; G[j]=H.union(put([a],w,h-lo-g,mx_-w/2,my-h/2+lo+g,.92)+put(['ㅇ'],v,lo,mx_-v/2,my-h/2,.92))
    for j,a in VOW.items():
        han.CV[j]=a
        try: G[j]=H.alone(j) if j in JUNG else vowel(H,j)
        except Exception as e: print('홑소리 못 짬',j,e)
        finally: del han.CV[j]
    return G
def vowel(H,j):
    mx_=H.X0+H.W/2; my=H.Y0+H.H/2; o=H.plan('ㅇ',j,''); C=(o['cx0'],o['c0'],o['cx1'],o['c1']); p=H.union((H.beam(o,C) if o['hv'] else [])+(H.stem(o,C) if o['vv'] else [])); b=p.bounds
    return p.transform(1,0,0,1,mx_-(b[0]+b[2])/2,0)
