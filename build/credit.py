# 글꼴 파일의 이름표에 펴낸 곳, 만든 사람, AI 활용, 주소를 적는다
import sys
from fontTools.ttLib import TTFont
from data import F
for f in F:
    for n,_,_ in f['files']:
        p='../글꼴/'+n; t=TTFont(p); N=t['name']
        for i,s in {8:'Folded Press',9:'Han Haram',10:f"{f['enp']} Made with AI (Claude); direction and selection by Han Haram.",11:f"https://notjust.co.kr/{f['slug']}/",12:'https://notjust.co.kr/'}.items(): N.setName(s,i,3,1,0x409)
        t.save(p); print(n,N.getDebugName(9))
