# 줄무늬 판에서 망가진 글자: 흰 줄을 메운 뒤 기본 글꼴과 덩어리 수, 속공간 수를 견준다. lost.py 기본 줄무늬 틈(유닛)
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
P=[f'../글꼴/{n}' for n in sys.argv[1:3]]; GAP=int(sys.argv[3]) if len(sys.argv)>3 else 14
A,B=[ImageFont.truetype(n,250) for n in P]   # 1px=4유닛
def im(F,c):
    i=Image.new('L',(330,380),0);ImageDraw.Draw(i).text((40,50),c,font=F,fill=255);return np.array(i)>127
def close(b,n):
    p=b.copy()
    for k in range(1,n+1): p[k:]|=b[:-k]
    q=p.copy()
    for k in range(1,n+1): q[:-k]&=p[k:]
    return q
def count(m,least):
    """가로 토막을 이어 덩어리를 센다"""
    par=[];size=[];prev=[]
    def f(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    d=np.diff(np.pad(m,((0,0),(1,1))).astype(int),axis=1)
    for y in range(m.shape[0]):
        cur=[]
        for s,e in zip(np.flatnonzero(d[y]==1),np.flatnonzero(d[y]==-1)):
            i=len(par);par.append(i);size.append(e-s);cur.append((s,e,i))
            for a,b,j in prev:
                if a<e and s<b:
                    r,q=f(i),f(j)
                    if r!=q: par[r]=q;size[q]+=size[r]
        prev=cur
    return sum(1 for i in range(len(par)) if par[i]==i and size[i]>=least)
ink=[];hole=[]
for u in sorted(TTFont(P[0]).getBestCmap()):
    a,b=im(A,chr(u)),close(im(B,chr(u)),GAP//4+2)
    if count(a,20)!=count(b,20): ink.append(chr(u))
    elif count(~a,24)>count(~b,12): hole.append(chr(u))
print('획 덩어리가 달라진 글자',len(ink),''.join(ink[:90])); print('속공간이 막힌 글자',len(hole),''.join(hole[:90]))
