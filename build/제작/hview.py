# 한글 엔진 바로 보기: hview.py 클래스 결과.png 크기 -- 줄...
import sys
from PIL import Image,ImageDraw
import han
from han import *
def glyph(H,ch,f=1):
    i=ord(ch)-0xAC00; return H.syl(CHO[i//588],JUNG[i//28%21],JONG[i%28],f)
def paint(im,p,x,y,k,fill=0):
    """k: 1유닛의 픽셀. y는 기준선"""
    from PIL import ImageChops
    S=3; b=p.bounds
    if not b: return
    X0,Y0=int(x+b[0]*k)-2,int(y-b[3]*k)-2; w,h=int((b[2]-b[0])*k)+6,int((b[3]-b[1])*k)+6
    m=Image.new('1',(w*S,h*S),0)
    for c in p.contours:
        q=Image.new('1',m.size,0); ImageDraw.Draw(q).polygon([((x+a*k-X0)*S,(y-d*k-Y0)*S) for a,d in flatten(c,24)],fill=1); m=ImageChops.logical_xor(m,q)
    g=m.convert('L').resize((w,h),Image.BOX); im.paste(fill,(X0,Y0),g)
def sheet(H,rows,size,out,W=2000,sh=0):
    k=size/1000; im=Image.new('RGB',(W,int(len(rows)*size*1.12)+20),'white')
    for r,t in enumerate(rows):
        x=10
        for ch in t:
            if ch==' ': x+=size*.3; continue
            p=glyph(H,ch); p=p.transform(1,0,sh,1,-74*(sh>0),0) if sh else p; paint(im,p,x,10+r*size*1.12+size*.86,k); x+=H.ADV*k
    im.save(out)
if __name__=='__main__':
    i=sys.argv.index('--'); C=getattr(han,sys.argv[1],None)
    if C is None:
        import importlib; m,c=sys.argv[1].split('.'); C=getattr(importlib.import_module(m),c)
    sheet(C(),sys.argv[i+1:],int(sys.argv[3]),sys.argv[2],sh=.2126 if C.__name__.startswith('Race') else 0)
