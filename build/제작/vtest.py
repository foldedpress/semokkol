import sys
from vec import *
from PIL import Image,ImageDraw
def draw(d,p,ox,oy,k):
    # 4배로 곡선을 쪼개 채운다
    cs=[]
    for c in p.contours:
        pts=[];cur=None
        for v,a in c.segments:
            if v in('moveTo','lineTo'): cur=a[0];pts.append(cur)
            elif v=='curveTo':
                for i in range(1,13):
                    t=i/12;pts.append(tuple((1-t)**3*cur[j]+3*t*(1-t)**2*a[0][j]+3*t*t*(1-t)*a[1][j]+t**3*a[2][j] for j in(0,1)))
                cur=a[2]
            elif v=='qCurveTo':
                off=list(a[:-1]);
                for m,q in enumerate(off):
                    e=a[-1] if m==len(off)-1 else tuple((q[j]+off[m+1][j])/2 for j in(0,1))
                    for i in range(1,9):
                        t=i/8;pts.append(tuple((1-t)**2*cur[j]+2*t*(1-t)*q[j]+t*t*e[j] for j in(0,1)))
                    cur=e
        cs.append([(ox+x*k,oy-y*k) for x,y in pts])
    return cs
from PIL import ImageChops
def sheet(st,text,out,k=.12,cols_=14):
    n=len(text);im=Image.new('1',(int(cols_*960*k*2)+20,int((n//cols_+1)*1050*k*2)+20),0)
    for i,ch in enumerate(text):
        if ch==' ':continue
        s=ord(ch)-0xAC00;p=syllable(CHO[s//588],JUNG[s//28%21],JONG[s%28],st)
        for c in draw(None,p,10+(i%cols_)*960*k*2,10+((i//cols_)*1050+850)*k*2,k*2):
            m=Image.new('1',im.size,0);ImageDraw.Draw(m).polygon(c,fill=1);im=ImageChops.logical_xor(im,m)
    im=ImageChops.invert(im.convert('L'));im=im.resize((im.width//2,im.height//2),Image.LANCZOS);im.save(out)
TUBE=S(88,66,'round',125,circle=True,dot='circle')
CUT=S(84,74,'cut',70); CUTB=S(190,150,'cut',80,gap=.4)
RACE=S(210,165,'cut',34,arch=False,gap=.36)
TRIL=S(34,34,'sharp',0,kind='tri',dot='circle',arch=False,miter=8)
if __name__=='__main__':
    T='귀여운 불안과 다람쥐 헌쳇바퀴에 타고파 동해물과 백두산이 웹뷁흙값삶 뛰쁜꽃 최형원 의왜워예야'
    T=T.replace(' ','')
    D='/private/tmp/claude-501/s/643195643766/scratchpad/'
    ims=[]
    for n in ['TUBE','CUT','CUTB','RACE','TRIL']: sheet(globals()[n],T,D+n+'.png',k=.1 );ims.append(Image.open(D+n+'.png'))
    o=Image.new('L',(ims[0].width,sum(i.height for i in ims)));y=0
    for i in ims:o.paste(i,(0,y));y+=i.height
    o.save(D+'v1.png');print(o.size)
