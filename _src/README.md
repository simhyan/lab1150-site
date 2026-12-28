# LAB 1150 홈페이지 소스

- `build.py` : 모든 페이지를 만듭니다. 앱 정보는 맨 위 `APPS` 목록에 있습니다.
- `src/site.css`, `src/site.js` : 디자인 시스템(색·글꼴·간격 변수)과 작은 동작.
- `prep.py` : 실제 앱 화면·사진을 WebP로 줄입니다.
- `assets.py` : 공유(OG) 이미지, 파비콘, 사이트에 쓰인 글자만 남긴 Pretendard 글꼴을 만듭니다.

순서: `python3 prep.py && python3 build.py final && python3 assets.py` → `site/` 결과를 저장소 맨 위에 복사.
홈의 입시 나침반 칸과 첫 화면의 `지금 바로 써 볼 수 있는 것` 줄, 고객 지원의 입시 나침반 질문 두 개는 결과 파일에 직접 넣었습니다. `build.py`로 다시 만들면 옮겨 넣어야 합니다.
미리보기는 `python3 build.py preview` (검색 제외 표시 포함) → `preview/` 폴더.
