# LAB 1150 홈페이지 소스

- `build.py` : 모든 페이지를 만듭니다. 앱 정보는 맨 위 `APPS` 목록에 있습니다.
- `src/site.css`, `src/site.js` : 디자인 시스템(색·글꼴·간격 변수)과 작은 동작.
- `prep.py` : 실제 앱 화면·사진을 WebP로 줄입니다.
- `assets.py` : 공유(OG) 이미지, 파비콘, 사이트에 쓰인 글자만 남긴 Pretendard 글꼴을 만듭니다.

순서: `python3 prep.py && python3 build.py final && python3 assets.py` → `site/` 결과를 저장소 맨 위에 복사.
홈의 입시 나침반 칸과 첫 화면의 `지금 바로 써 볼 수 있는 것` 줄, 고객 지원의 입시 나침반 질문 두 개는 결과 파일에 직접 넣었습니다. `build.py`로 다시 만들면 옮겨 넣어야 합니다.
미리보기는 `python3 build.py preview` (검색 제외 표시 포함) → `preview/` 폴더.

## 영어판
`/en/` 아래 일곱 페이지는 한글 페이지에서 `python -X utf8 _src/en.py`로 만듭니다. 한글 페이지를 고치거나 `games.py`, `build.py`를 돌린 뒤에 꼭 다시 돌리세요. 번역이 없는 새 글이 있으면 그 글을 보여 주고 멈추니, `_src/en.json`에 번역을 더하고 다시 돌리면 됩니다. 머리말의 `English` 단추도 이때 들어갑니다. 입시 나침반, 게임 안의 글, 연결되지 않은 시험판 도구(`a4`, `lab`)는 한국어뿐입니다.

## 홈 (2026-12-30 새 디자인)
홈 본문은 `_src/home.py`가 만듭니다. `python -X utf8 _src/games.py` → `python -X utf8 _src/font.py <글꼴>` → `python -X utf8 _src/en.py` 차례로 돌리세요. `index.html`의 본문을 손으로 고치면 다음에 지워집니다.
- 앱 카드와 배너는 `home.py`의 `APPS`, `slides`, 게임 카드의 그림과 글은 `THUMB`(게임을 더하면 여기에도 꼭 더할 것).
- 게임 버전·날짜·링크·업데이트 소식은 `games.py`의 `CATS`, `LOG`에서 가져옵니다.
- `build.py`와 `src/`는 예전 디자인이라 이제 쓰지 않습니다.

## 게임·입시 나침반 숨기기 (2026-12-30)
`_src/show.py`의 `GAMES`, `IPSI`가 스위치입니다. 지금은 둘 다 `False`(숨김)라 홈에는 블굴과 안심정리만 나오고 `/games/` 주소는 홈으로 보냅니다. `True`로 바꾸고 위 차례대로 돌리면 다시 나타납니다.
