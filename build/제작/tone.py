"""회색조: 글자마다 농도를 재고 굵기 배율을 정한다.   $PY tone.py [클래스 ...]"""
import sys,statistics as st
from han import *
from grey import H as SAMPLE
def area(p):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for c in p.contours for f in [flatten(c)] for a,b in zip(f,f[1:]+f[:1])))/2
def middle(p):
    """무게중심의 높이"""
    A=Y=0
    for c in p.contours:
        f=flatten(c)
        for a,b in zip(f,f[1:]+f[:1]): k=a[0]*b[1]-b[0]*a[1]; A+=k; Y+=k*(a[1]+b[1])
    return Y/A/3
LIFT=.4,-6,15      # 무게중심이 낮은 글자는 조금 올리고 높은 글자는 조금 내린다: 세기, 아래위 한도
def lift(y,M,k=1): return max(LIFT[1]*k,min(LIFT[2]*k,(M-y)*LIFT[0]))
def dc(i): return CHO[i//588],JUNG[i//28%21],JONG[i%28]
def mean(H): return st.mean(area(H.syl(*dc(ord(c)-0xAC00))) for c in SAMPLE)
def tuned(H,i,T,e,lo,hi):
    """평균 농도 T에 가까워지도록 굵기를 조금 옮긴 글자"""
    l,v,t=dc(i); p=H.syl(l,v,t); f=min(hi,max(lo,(T/area(p))**e)); return (p if abs(f-1)<.004 else H.syl(l,v,t,f)),f
if __name__=='__main__':
    import han,bold
    for n in sys.argv[1:]:
        H=getattr(bold,n,None) or getattr(han,n); H=H(); T=mean(H); A=H.W*H.H; b=H.tone
        a0={c:area(H.syl(*dc(ord(c)-0xAC00)))/A for c in SAMPLE}; a1={}; fs=[]
        for c in SAMPLE: p,f=tuned(H,ord(c)-0xAC00,T,*b); a1[c]=area(p)/A; fs.append(f)
        cv=lambda d:100*st.pstdev(d.values())/st.mean(d.values()); o=sorted(a1,key=a1.get)
        print('%-9s 평균 %.3f  편차 %.1f -> %.1f  배율 %.2f~%.2f  옅은 %s  짙은 %s'%(n,st.mean(a1.values()),cv(a0),cv(a1),min(fs),max(fs),''.join(o[:12]),''.join(o[::-1][:12])))
