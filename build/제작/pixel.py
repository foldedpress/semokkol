# 기운모꼴: 세 줄마다 한 칸씩 밀어 세우는 픽셀 이탤릭
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
def latin(name='latin.txt'):
    G={}
    for ln in open(HERE+'/'+name):
        p=ln.split()
        if not p: continue
        top=int(p[1]); rows=[]
        for r in p[2:]:
            s,_,n=r.partition('*')
            # '*'가 글자 이름인 줄도 있으므로 행만 나눈다
            rows+=[s]*(int(n) if n else 1)
        px={(x,top-1-i) for i,r in enumerate(rows) for x,c in enumerate(r) if c=='#'}
        G[p[0]]=(px,max(map(len,rows)))
    return G
def shear(px,n=3):
    """y=0이 기준선 바로 위 줄. n줄마다 오른쪽으로 한 칸."""
    s=lambda y:(y+1)//n
    out={(x+s(y),y) for x,y in px}
    # '/' 쪽으로 비스듬히 이어지던 획이 밀리면서 끊긴 곳을 한 칸 이어 준다
    for x,y in px:
        if s(y+1)!=s(y) and (x+1,y+1) in px and (x,y+1) not in px and (x+1,y) not in px:
            out.add((x+s(y)+1,y))
    return out
