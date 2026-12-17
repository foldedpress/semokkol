# 모든 글꼴: 빈 글자, 막힌 속공간, 표 확인
import glob,sys
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
for p in sorted(sys.argv[1:] or glob.glob('../글꼴/*.?tf')):
    f=TTFont(p);gs=f.getGlyphSet();c=f.getBestCmap();e=[];wide=[]
    sig={}
    for u,n in c.items():
        b=BoundsPen(gs);gs[n].draw(b)
        if b.bounds is None:
            if 0xAC00<=u<=0xD7A3 or 33<=u<127:e.append(chr(u))
        if 0xAC00<=u<=0xD7A3:
            r=DecomposingRecordingPen(gs);gs[n].draw(r);sig.setdefault(str(r.value),[]).append(chr(u))
            if b.bounds[3]>f['hhea'].ascent or b.bounds[1]<f['hhea'].descent: wide.append(chr(u))
    dup=[''.join(v) for v in sig.values() if len(v)>1]
    print(p.split('/')[-1],f['name'].getDebugName(4),'한글',sum(0xAC00<=u<=0xD7A3 for u in c),'빈',e[:5],'넘침',len(wide),'같은 모양',len(dup),dup[:6],'kern','GPOS' in f)
