# 세모꼴 Semokkol 1.001

![세모꼴](images/og.png)

홀소리의 짧은 곁줄기를 모두 검은 세모로 바꾼 글꼴입니다. ㅏ와 ㅗ의 곁줄기는 화살촉처럼 한쪽을 가리키게 했고, ㅇ은 마름모로, ㄴ과 ㄷ은 비스듬히 기운 획으로 맞췄습니다.

가는 Light에서는 세모만 검게 튀어 보여서, 세모의 크기를 Bold보다 줄였습니다. 긴 글에서도 세모가 점처럼 먼저 보이지 않도록 하려는 뜻입니다. Bold와 Light 두 굵기를 준비했습니다.

소개와 써 보기: https://notjust.co.kr/semokkol/

## 내려받기

[Semokkol.zip](https://github.com/foldedpress/semokkol/releases/latest/download/Semokkol.zip): OTF, 웹용 WOFF2, 라이선스 전문

맥의 크롬 브라우저와 인디자인 2027에서 확인했습니다. 종이에 찍어 보거나 일러스트레이터, 포토샵, 윈도에서 써 보지는 못했습니다.

## 1.001에서 바뀐 내용

- 인디자인 글꼴 메뉴에 한글 이름이 뜨도록 했습니다.
- 세로쓰기에 맞춰 괄호, 줄표, 말줄임표, 따옴표, 쉼표, 마침표를 따로 준비했습니다.
- 글자 모양과 가로 폭, 커닝은 1.000과 같습니다.

전체 기록은 [FONTLOG](FONTLOG.txt)에 있습니다.

## 1.000을 받으셨다면

인디자인을 끄고 앞 판의 파일을 새 파일로 바꿔 설치해 주세요. 이미 짜 둔 문서도 그대로 열립니다. 가로로 짠 글은 글자와 줄이 제자리에 있고, 세로로 짠 글은 부호와 글자 사이가 달라지니 줄 길이를 한번 살펴봐 주세요.

맥에서 글꼴 이름이 계속 영문으로 보이면 인디자인을 끄고, 파인더의 '폴더로 이동'에서 `~/Library/Caches/Adobe InDesign`을 연 뒤 그 안의 `AdobeFnt_OSFonts.lst`를 찾아 지워 주세요. 지워도 인디자인이 켜지면서 새로 만드는 파일입니다.

## 견본

![Bold, Light](images/styles.png)

![이어 쓴 글](images/text.png)

## 규칙

- 곁줄기를 세모로 바꿨습니다. 세모의 꼭짓점이 홀소리가 뻗는 쪽을 가리키게 했습니다. 받침이 있어 자리가 좁으면 세모도 함께 낮아집니다.
- ㅇ은 마름모로 그렸습니다. 마름모의 너비는 높이의 두 배를 넘지 않게 해서 납작한 자리에서도 ㅇ으로 읽히도록 했습니다.
- 두 줄기 사이를 비웠습니다. ㅔ와 ㅖ는 세모와 기둥이 붙기 쉬워서 안쪽 기둥을 가늘게 하고 세모를 낮췄습니다.

## 글자

한글 11,172자를 모두 넣었습니다. 여기에 한글 낱자 93자, 로마자와 유럽 글자, 그리스 글자, 숫자, 문장부호와 기호를 더해 모두 12,322자입니다. 한자와 가나, 키릴 글자는 넣지 않았습니다.

## 쓰는 법

Bold는 18pt 이상 제목, Light는 30pt 이상 큰 제목. 행간 130~150%. 한글과 로마자에 커닝을 넣었으니, 쓰는 프로그램에서 커닝을 '메트릭'으로 두세요.

## 라이선스

[SIL 오픈 폰트 라이선스 1.1](OFL.txt)을 따릅니다. 인쇄, 웹, 영상, 로고에 무료로 쓸 수 있고, 고치거나 다시 나눠도 됩니다. 글꼴 파일만 따로 팔 수는 없습니다. 고친 글꼴을 나눌 때는 같은 라이선스를 붙여야 합니다.

## AI 활용

이 글꼴은 AI(Claude)를 써서 만들었습니다. 글자를 그리는 스크립트와 글꼴 파일, 검사, 소개 페이지와 이 문서를 Claude와 함께 작업했습니다. 글꼴의 방향을 잡고 시안을 고르고 고칠 곳을 짚은 사람은 한하람입니다.

이미지 생성 AI는 쓰지 않았습니다. 글자의 윤곽은 모두 [build](build/BUILD.md)의 스크립트로 계산했습니다.

## 함께 만든 여덟 벌

- **세모꼴**: 곁줄기를 세모로 바꾼 글꼴
- [모깎기체](https://github.com/foldedpress/mokkakgi): 꺾이는 곳마다 45도 틈을 낸 글꼴
- [질주체](https://github.com/foldedpress/jilju): 획의 왼쪽 끝을 칼날로 깎은 기운 글꼴
- [굽은관체](https://github.com/foldedpress/gubeungwan): 둥글게 휜 관에 구슬을 꿴 글꼴
- [기운모꼴](https://github.com/foldedpress/kiunmo): 두 줄에 한 칸씩 기운 픽셀 이탤릭
- [방울모꼴](https://github.com/foldedpress/bangulmo): 픽셀 칸마다 방울을 놓아 이은 글꼴
- [주사선체](https://github.com/foldedpress/jusaseon): 브라운관의 주사선으로 그은 글꼴
- [오락실체](https://github.com/foldedpress/oraksil): 아래로 갈수록 점이 작아지는 글꼴

## 만든 곳

접힌프레스, 한하람디자인스튜디오 (https://notjust.co.kr)

## English

A Hangul display face that turns every short vowel stroke into a solid triangle. Circles become diamonds and the corners lean. Two weights.

- All 11,172 modern Hangul syllables, Latin with European accents, Greek, figures, punctuation and symbols: 12,322 characters
- Styles: Bold, Light
- 1.001 makes the Korean name show up in InDesign's font menu and adds forms for vertical setting. Letterforms, widths and kerning are the same as 1.000. Checked in Chrome and InDesign 2027 on macOS, not in print, Illustrator, Photoshop or Windows.
- Free for commercial use under the SIL Open Font License 1.1

This font was made with AI. Claude was used for the drawing scripts, font production, checks, web page and this document. Han Haram set the direction, chose between versions and pointed out what to fix. No image-generation AI was used.
