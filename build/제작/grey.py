# 회색조: 글자마다 농도(잉크 넓이/글자 칸). grey.py 글꼴...
import sys,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont
TXT='''나는 오늘도 새로운 글꼴을 만들었다 활자의 회색조가 고르지 않으면 한 벌처럼 보이지 않는다 빨래를 널고 창문을 열자 서울의 겨울 바람이 훌쩍 들어왔다 꽃잎 같은 종이와 흙냄새 뷁 쮏 값 앉 읽 짧 넓 그 이 스 기 으 사 거리에서 조용히 걷는 사람 텔레비전 속 우주선 월요일 병원 확률 쌀 뜻 했 었 겠 습니다 합 률 룰 를 들 튤립 커피 토끼 코끼리 유리창'''
H=sorted(set(c for c in TXT if '가'<=c<='힣'))
def dens(F,c):
    s=F.size;w=F.getlength(c);i=Image.new('L',(int(s*2),int(s*1.8)),0);ImageDraw.Draw(i).text((s*.3,s*.2),c,font=F,fill=255)
    return np.asarray(i).sum()/255/(w*s*.88)
if __name__=='__main__':
    for p in sys.argv[1:] or sorted(glob.glob('../글꼴/*.?tf')):
        F=ImageFont.truetype(p,200);d={c:dens(F,c) for c in H};v=np.array(list(d.values()));o=sorted(d,key=d.get)
        lat=np.mean([dens(F,c)*.88/.7 for c in 'ABCDEFGHJKLMNOPRSTUVWXYZ'])
        print(f"{p.split('/')[-1]:24} 평균 {v.mean():.3f} 편차 {v.std()/v.mean()*100:4.1f}%  로마자/한글 {lat/v.mean():.2f}  옅음 {''.join(o[:8])} 짙음 {''.join(o[-8:])}")
