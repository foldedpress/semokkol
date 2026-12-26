# 공통: 글꼴 파일 만들기
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','글꼴'); os.makedirs(OUT,exist_ok=True)
VER='0.100'
VERS={'Bangulmo':'1.101','Kiunmo':'1.001','Semokkol':'1.001','Mokkakgi':'1.001','Jilju':'1.101','Gubeungwan':'1.001','Jusaseon':'1.001','Oraksil':'1.001'}      # 글꼴마다 판 번호가 다르다. 여기 없는 벌은 make_pixel.py와 make_vec.py의 VER을 쓴다
OFL='This Font Software is licensed under the SIL Open Font License, Version 1.1. https://openfontlicense.org'
def gn(c): return 'space' if c==32 else 'uni%04X'%c if c<0x10000 else 'u%X'%c
def widths(t,o,hm):
    """CFF 안에 적힌 글자 폭을 hmtx의 폭(hm)에 맞춘다. 인디자인은 안쪽 폭을 본다. 펜에 폭을 0으로 넘긴 방울모꼴과 기운모꼴은 로마자와 숫자가 한자리에 겹쳤다"""
    from fontTools.misc.psCharStrings import T2WidthExtractor
    from fontTools.cffLib.width import optimizeWidths
    cs=t.CharStrings; pr=t.Private; N0=getattr(pr,'nominalWidthX',0); D,N=optimizeWidths([hm[g][0] for g in o])
    for g in o:
        c=cs[g]; c.decompile(); x=T2WidthExtractor([],[],N0,'없음'); x.execute(c); q=c.program if x.width=='없음' else c.program[1:]; w=hm[g][0]; c.setProgram(list(q) if w==D else [w-N]+list(q))
    pr.defaultWidthX=D; pr.nominalWidthX=N
def finish(p):
    """구운 글꼴을 마무리한다. 세로쓰기를 더하고(세로.py), OTF는 안쪽 폭을 맞춘 뒤 되풀이되는 획을 조각으로 나눈다"""
    import 세로
    from fontTools.ttLib import TTFont
    q=p+'~'; 세로.stand(p,q)
    if p.endswith('.otf'):
        import cffsubr
        f=TTFont(q,recalcTimestamp=False,recalcBBoxes=False); t=f['CFF '].cff.topDictIndex[0]; widths(t,f.getGlyphOrder(),TTFont(q,lazy=True)['hmtx']); f.save(p)      # hmtx를 f에서 열면 저장할 때 hhea를 다시 셈하므로 따로 연 사본에서 읽는다
        f=TTFont(p,recalcTimestamp=False,recalcBBoxes=False); cffsubr.subroutinize(f); f.save(q)
    os.replace(q,p)
def build(en,ko,style,upm,asc,desc,glyphs,adv,kern=None,ttf=False,extra=None,italic=0,weight=400,cap=0,xh=0,ver=VER):
    """glyphs: {codepoint: charstring 또는 glyf}, extra: {이름: (글자, 폭)}"""
    ver=VERS.get(en,ver); cps=sorted(glyphs); order=['.notdef']+list(extra or {})+[gn(c) for c in cps]
    fb=FontBuilder(upm,isTTF=ttf); fb.setupGlyphOrder(order)
    fb.setupCharacterMap({c:gn(c) for c in cps})
    G={gn(c):g for c,g in glyphs.items()}; G['.notdef']=glyphs[0x25A1] if 0x25A1 in glyphs else glyphs[32]
    M={gn(c):adv[c] for c in cps}; M['.notdef']=adv.get(0x25A1,adv[32])
    for k,(g,w) in (extra or {}).items(): G[k]=g;M[k]=w
    ps=en.replace(' ','')+'-'+style
    if ttf:
        fb.setupGlyf(G); t=fb.font['glyf']
        fb.setupHorizontalMetrics({n:(M[n],getattr(t[n],'xMin',0) or 0) for n in order})
    else:
        fb.setupCFF(ps,{'FullName':en+' '+style,'FamilyName':en,'Weight':style},G,{})
        fb.setupHorizontalMetrics({n:(M[n],0) for n in order})
        cs=fb.font['CFF '].cff.topDictIndex[0].CharStrings
        for n in order:
            b=cs[n].calcBounds(cs); fb.font['hmtx'][n]=(M[n],round(b[0]) if b else 0)
    fb.setupHorizontalHeader(ascent=asc,descent=-desc,lineGap=0)
    R=style=='Regular'; I=style=='Italic'; B=style=='Bold'; ribbi=R or I or B
    cp='Copyright (c) 2026, foldedpress.'
    def nm(f): return dict(familyName=f if ribbi else f+' '+style,styleName=style if ribbi else 'Regular',uniqueFontIdentifier=ver+';'+ps,fullName=f+' '+style,version='Version '+ver,psName=ps,copyright=cp,licenseDescription=OFL,licenseInfoURL='https://openfontlicense.org',typographicFamily=f,typographicSubfamily=style)
    e=nm(en);k=nm(ko)
    fb.setupNameTable({a:{'en':e[a],'ko':k[a]} for a in e})
    fb.setupOS2(version=4,sTypoAscender=asc,sTypoDescender=-desc,sTypoLineGap=0,usWinAscent=asc,usWinDescent=desc,usWeightClass=weight,
        sCapHeight=cap,sxHeight=xh,fsType=0,achVendID='FOLD',fsSelection=(1 if I else 32 if B else 64)|128,
        ulUnicodeRange1=(1<<0)|(1<<1)|(1<<28),ulUnicodeRange2=(1<<(52-32))|(1<<(56-32)),ulCodePageRange1=(1 if ttf else 0)|(1<<19))      # 이름으로 묶은 OTF에 로마자(0번)와 한글(19번)을 함께 켜면 인디자인이 로마자 글꼴로 읽는다. 이름이 영문으로 뜨고 세로쓰기가 틀어진다. TTF는 함께 켜도 한글로 읽는다. CID로 묶어도 풀리지만, 이미 공개한 글꼴이라 예전 문서에 '누락된 글꼴'이 뜬다(2026-12-25 인디자인 2027에서 잼)
    fb.font['head'].macStyle=2 if I else 1 if B else 0
    fb.setupPost(italicAngle=-italic,keepGlyphNames=False); fb.font['head'].fontRevision=float(ver)
    if kern:
        import hankern; kern=hankern.refine(fb.font,en,kern)
        by={}
        for (a,b),v in kern.items(): by.setdefault((gn(a),v),[]).append(gn(b))
        addOpenTypeFeaturesFromString(fb.font,'languagesystem DFLT dflt;languagesystem latn dflt;languagesystem hang dflt;\nfeature kern {\n'+''.join(f' enum pos {a} [{" ".join(bs)}] {v};\n' for (a,v),bs in by.items())+'} kern;')
        hankern.add(fb.font,en)      # 한글이 든 커닝: 구워진 윤곽을 재어 갈래로
    if ttf:   # 힌트 없는 글꼴이라고 밝혀 둔다. 이 프로그램이 짧으면 프리타입이 자동 힌팅을 걸어 줄마다 굵기가 달라진다
        from fontTools.ttLib import newTable
        from fontTools.ttLib.tables.ttProgram import Program
        pr=newTable('prep'); pr.program=Program(); pr.program.fromAssembly(['PUSHW[]','511','SCANCTRL[]','PUSHB[]','4','SCANTYPE[]','PUSHB[]','0','POP[]','PUSHB[]','0','POP[]']); fb.font['prep']=pr
        ga=newTable('gasp'); ga.gaspRange={0xFFFF:0x000A}; ga.version=1; fb.font['gasp']=ga
        fb.font['maxp'].maxStackElements=max(fb.font['maxp'].maxStackElements,4)
    p=os.path.join(OUT,ps+('.ttf' if ttf else '.otf')); fb.save(p)
    finish(p)
    print(ps,len(cps),'자',round(os.path.getsize(p)/1e6,2),'MB',flush=True); return p
