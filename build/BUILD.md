# 만드는 법

파이썬 3.14, 맥(Apple Silicon)에서 만들었습니다. 스크립트는 글꼴 여덟 벌이 함께 씁니다.

```
python3 -m venv v && v/bin/pip install -r requirements.txt
cd 제작 && ../v/bin/python make_vec.py trib tri
```

다 구워지면 `글꼴/`에 파일이 생깁니다. 한 벌에 몇 분에서 수십 분쯤 걸립니다. 앞에 `ONLY='가나다'`를 붙이면 그 글자만 넣어 빨리 시험해 볼 수 있습니다.

- `push_bm.py`, `push_od.py`: 1.000에서 더한 질주체, 모깎기체, 굽은관체, 세모꼴의 고침. `bold.py`가 끝에서 불러 씁니다
- `han.py`: 한글의 짜임. 초성, 중성, 종성이 나눠 갖는 자리와 획 굵기
- `bold.py`, `bands.py`: 선으로 그리는 벌들의 규칙(구슬, 세모, 45도 틈, 칼날, 속도선)
- `grid.py`, `bead.py`: 칸으로 짜는 벌들의 한글(기운모꼴, 주사선체, 오락실체, 방울모꼴)
- `latin.py`, `roman.py`, `pixroman.py`, `cellroman.py`: 로마자와 숫자
- `hankern.py`: 구워진 윤곽을 재어 만드는 한글 커닝
- `base.py`: 글꼴 파일로 묶는 곳. 글꼴마다의 버전 번호도 여기에 적습니다
- `세로.py`, `세로부호.py`: 세로쓰기. 세로용 괄호, 줄표, 말줄임표, 따옴표, 쉼표, 마침표와 세로 너비를 더합니다. `base.py`가 끝에서 불러 씁니다
- `check.py`, `grey.py`: 빈 글자와 같은 모양, 글자마다의 짙기 검사

글꼴 이름표의 만든 사람과 주소는 `credit.py`로 나중에 적었습니다.
