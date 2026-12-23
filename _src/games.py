# 게임 페이지(/games/)와 홈의 게임 구역 만들기: 저장소 맨 위에서 `python _src/games.py`
# 머리·바닥은 support/index.html에서 가져옵니다. 게임 정보는 CATS, 업데이트 기록은 LOG, 숫자는 STATS만 고치면 됩니다.
# 사진은 assets/img/games/<이름>.webp (높이 480). 새 글자를 썼으면 글꼴도 다시 만듭니다: `python _src/font.py <PretendardVariable.woff2>`
import re, html, os
from PIL import Image

e = html.escape
ARROW = '<svg viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10h12M11 5l5 5-5 5"/></svg>'
GH = 'https://simhyan.github.io'

# 공개 업데이트 횟수: 공개 저장소 네 곳(home-archery-ar, naerimak, sonbal, little-explorer-game)의 origin/main 커밋 수.
# 파일 올리기·지우기만 한 커밋은 뺐습니다. 다시 셀 때는 각 저장소에서 `git rev-list --count origin/main`.
STATS = dict(updates=222, first='12월 7일', last='12월 24일', year=2026)


def S(n, cap, alt): return (n, cap, alt)  # (사진 이름, 설명, 대체 글)


def game(id, en, name, one, desc, tags, shots, links=(), note='', ver='', date='', ups=0, plays=1, news=(), extra=''):
    return dict(id=id, en=en, name=name, one=one, desc=desc, tags=tags, shots=shots, links=links, note=note,
                ver=ver, date=date, ups=ups, plays=plays, news=news, extra=extra)


COMPARE = '''<div class="cmp-wrap"><table class="cmp">
<caption>카메라 버전과 터치 버전, 어느 쪽으로 할까요?</caption>
<thead><tr><th scope="col"></th><th scope="col">카메라 버전</th><th scope="col">터치 버전</th></tr></thead>
<tbody>
<tr><th scope="row">시작하기</th><td>카메라 사용을 허락합니다</td><td>주소만 열면 바로 시작합니다</td></tr>
<tr><th scope="row">겨누기</th><td>휴대폰을 들고 움직여 겨눕니다</td><td>화면을 밀어서 겨눕니다</td></tr>
<tr><th scope="row">배경</th><td>카메라에 비친 우리 집</td><td>활터와 야시장 같은 그림 배경</td></tr>
<tr><th scope="row">게임</th><td>아홉 가지와 카드 세 가지</td><td>아홉 가지와 카드 세 가지</td></tr>
<tr><th scope="row">함께 하기</th><td>각자 휴대폰으로 4명까지</td><td>각자 휴대폰으로 4명까지</td></tr>
<tr><th scope="row">어울리는 곳</th><td>벽이 보이는 거실</td><td>소파, 차 안, 어디서나. PC도 됩니다</td></tr>
</tbody></table></div>'''

CATS = [
 ('play', 'Family Sports', '우리집게임', '양궁에서 시작해 아홉 가지 게임과 카드까지 모은 가족 게임입니다. 카메라로 하는 버전과, 카메라 없이 화면만 눌러 하는 터치 버전 두 가지로 만들고 있습니다.', [
  game('ar', 'OURHOME GAMES · CAMERA', '우리집게임 카메라 버전', '거실 벽에 과녁을 걸고 쏘는 가족 게임 아홉 가지',
       '휴대폰 카메라로 우리 집 거실 벽에 과녁을 걸고 쏘는 양궁에서 시작해, 인형쏘기·임진왜란·대포쏘기·야구·축구·농구·오목·경마까지 아홉 가지로 늘었습니다. 휴대폰 여러 대를 이으면 최대 4명이 겨루고, 세 명 이상이면 토너먼트로 합니다.',
       ['양궁', '인형쏘기', '임진왜란', '대포쏘기', '야구', '축구', '농구', '오목', '경마', '최대 4명', '토너먼트', '4K 화질'],
       [S('g-home', '첫 화면', '우리집게임 첫 화면: 양궁 과녁과 게임 목록'),
        S('g-baseball', '야구: 양쪽 게이지', '야구 게임 화면: 타자와 양쪽 게이지'),
        S('g-basket', '농구: 나무 코트와 관중석', '농구 게임 화면: 골대 앞에서 공을 든 선수'),
        S('g-soccer', '축구: 승부차기', '축구 게임 화면: 골대 앞에 선 선수와 골키퍼'),
        S('g-cannon', '대포쏘기: 설산 맵', '대포쏘기 화면: 설산 위 탱크들'),
        S('g-siege', '임진왜란: 성벽 지키기', '임진왜란 화면: 성벽 위에서 조준')],
       [('카메라 버전 해 보기', f'{GH}/home-archery-ar/')],
       '휴대폰 가로 화면에 맞췄습니다. 카메라 화면은 휴대폰 안에서 벽 찾기와 조준에만 쓰고, 저장하거나 보내지 않습니다.',
       ver='0.20.0', date='12월 23일', ups=51, plays=9,
       news=['축구·농구·야구·오목의 잔디, 나무 코트, 광고판, 그림자, 바둑판을 새로 그렸습니다 (0.20.0)',
             'QR로 들어오면 홈 화면에 바로가기 만드는 방법을 알려 줍니다 (0.19.2)',
             '인형쏘기 인형을 열두 개로 늘리고 강아지·판다·여우 인형을 더했습니다 (0.19.1)',
             '아홉 게임 모두 4K 수준으로 선명해졌고, 양궁 연습장을 실사풍으로 바꿨습니다 (0.19.0)',
             '임진왜란 성벽 맵의 성문 규칙을 다듬고, 혼자 할 때는 조총을 연달아 쏩니다 (0.18.0)',
             '대포쏘기를 실시간 대결로 바꾸고 탱크 열두 종류와 맵 다섯 가지를 넣었습니다 (0.16.0)']),
  game('touch', 'OURHOME GAMES · TOUCH', '우리집게임 터치 버전', '카메라도 AR도 없이 화면만 눌러 하는 버전',
       'AR도 카메라도 쓰지 않는 버전입니다. 주소만 열면 카메라 허락이나 설치 없이 바로 시작하고, 조작은 모두 터치에 맞게 새로 만들었습니다. 양궁은 버튼을 누르면 당기고 떼면 쏘며, 화면을 밀어 조준합니다. 임진왜란은 누르고 있는 동안 계속 쏘고 화면을 밀어 둘러봅니다. 카메라 화면 대신 활터와 야시장 같은 그림 배경이 깔립니다. 카메라 버전의 아홉 게임과 카드 세 가지(포커·고스톱·도리짓고땡)를 모두 담았고, 혼자, 휴대폰 하나로 둘이, 각자 휴대폰으로 4명까지 할 수 있습니다.',
       ['카메라 없음', 'AR 없음', '설치 없음', '게임 열두 가지', '터치 조작', '최대 4명', 'PC는 마우스로'],
       [S('t-arch', '양궁: 누르면 당기고 떼면 쏩니다', '터치 버전 양궁 화면: 활터 배경과 당기기 버튼'),
        S('t-prize', '인형쏘기: 야시장', '터치 버전 인형쏘기 화면: 야시장 사격장과 발사 버튼'),
        S('t-baseball', '야구: 양쪽 게이지', '터치 버전 야구 화면: 타자와 양쪽 게이지'),
        S('t-soccer', '축구: 승부차기', '터치 버전 축구 화면: 골대 앞에 선 선수와 골키퍼'),
        S('t-horse', '경마: 박차와 고삐', '터치 버전 경마 화면: 말 위에서 본 경주로'),
        S('t-omok', '오목', '터치 버전 오목 화면: 나무 오목판'),
        S('g-touch', '첫 화면', '우리집게임 터치 버전 첫 화면')],
       [('터치 버전 해 보기', f'{GH}/home-archery-ar/touch/'), ('카드만 하기', f'{GH}/home-archery-ar/touch/cards/')],
       '카메라와 마이크를 쓰지 않습니다. 이름과 기록은 그 휴대폰에만 저장됩니다. 기본은 가로 화면이고, 카드 게임은 세로로 합니다.',
       ver='0.20.0', date='12월 23일', ups=5, plays=0,
       news=['축구·농구·야구·오목 그림을 카메라 버전과 함께 새로 그렸습니다 (0.20.0)',
             '카메라 없는 터치 버전을 처음 공개했습니다 (0.1.0)',
             '처음 하는 게임은 조작 안내가 한 번 나오고, 멈춤 창에서 조준 빠르기와 발사 버튼 자리를 바꿉니다',
             '좁은 화면과 가로 화면의 결과 창을 다듬었습니다'],
       extra=COMPARE),
 ]),
 ('body', 'Camera Play', '카메라 몸놀이', '카메라 앞에서 온몸을 움직여 노는 가족 게임입니다.', [
  game('arfamily', 'AR FAMILY', 'AR가족 게임', '카메라 앞에서 온몸으로 하는 놀이 열두 가지',
       '카메라가 온몸의 움직임을 읽어 손발이 곧 조종기가 됩니다. 노래 놀이 일곱 가지(동작 따라 하기·공 치기·방울 터뜨리기·쓱싹쓱싹·구구단·테니스·족구)와 탈것 놀이 다섯 가지(썰매차·패러글라이딩·스케이트보드·줄타기·달리기), 모두 열두 가지 놀이가 있습니다. 구구단은 블록 줄을 쌓아 네모를 만들고, 모두 몇 개인지 손으로 고릅니다. 탈것 놀이는 맵 22개 가운데 고르거나 랜덤으로 즐기고, 혼자서도 둘이서도 합니다.',
       ['놀이 12가지', '노래 놀이 7', '탈것 놀이 5', '탈것 맵 22개', '혼자·둘이', '4K 화질'],
       [S('g-sonbal', '첫 화면', 'AR가족 게임 첫 화면: 손발에 원이 표시된 사람 그림'),
        S('a-list', '놀이 고르기', 'AR가족 게임 놀이 고르기 화면: 노래 놀이와 탈것 놀이'),
        S('a-gugu', '구구단: 블록 줄 쌓기', '구구단 놀이 화면: 쌓인 블록과 손으로 고르는 답'),
        S('a-run', '달리기: 숙여서 통나무 피하기', '달리기 놀이 화면: 숲길과 통나무 장애물'),
        S('a-swing', '줄타기: 도시 위를 날기', '줄타기 놀이 화면: 건물 사이를 나는 영웅'),
        S('a-glide', '패러글라이딩: 협곡 통과', '패러글라이딩 놀이 화면: 바위 협곡을 나는 날개'),
        S('a-luge', '썰매차: 두 손이 핸들', '썰매차 놀이 화면: 파란 길과 동전'),
        S('a-skate', '스케이트보드: 몸을 기울여 돌기', '스케이트보드 놀이 화면: 산길과 점프대')],
       [], '지금은 가족끼리 먼저 써 보고 있어 공개 주소가 없습니다.',
       ver='v145', date='12월 23일', ups=53, plays=12,
       news=["열두 번째 놀이 '구구단'을 더했습니다. 블록 줄을 쌓아 네모를 만들며 구구단을 익힙니다",
             '달리기 속도를 20% 올리고, 안 뛰고 있으면 뛰라고 알려 줍니다',
             '줄타기에 급강하와 벽 달리기, 구르며 착지하기를 넣었습니다',
             "열한 번째 놀이 '달리기'를 더했습니다. 제자리에서 뛰면 숲길을 달리고, 옆으로·점프·숙이기로 장애물을 피합니다",
             '모든 놀이를 4K로 그리고, 느린 기기에서는 스스로 낮춥니다',
             "줄타기 건물을 실제 외벽 사진으로 바꾸고 맵 '한낮 마천루'와 '황금 노을'을 더했습니다",
             '탈것 맵의 하늘·땅·나무·건물 벽을 실사 재료로 바꿨습니다']),
 ]),
 ('race', 'Racing & Sports', '레이싱 · 스포츠', '속도감과 손맛을 가장 먼저 생각한 게임입니다.', [
  game('naerimak', 'NAERIMAK', '내리막', '1인칭 산악자전거 내리막 경주',
       '1인칭 시점으로 산악자전거를 타고 산길을 내려가는 경주 게임입니다. 세 고개·밀림·고성·붉은 절벽·피오르 해안·사막 노을·눈과 불·구름 능선·흙 경기장, 코스 아홉 개와 세 단계 난이도가 있습니다. 비슷한 지역 둘을 굴로 이어 붙인 긴 코스는 3분 가까이 달립니다. 휴대폰을 기울여 조종하고, 방 번호로 친구와 최대 6명이 같이 달리고, 빈자리는 컴퓨터 선수가 채웁니다. 총격전을 고르면 오토바이를 타고 몬스터 네 종류를 쏘며 점수를 쌓습니다. 사람과 컴퓨터 선수는 공격할 수 없습니다.',
       ['산악자전거', '몬스터 총격전', '코스 9개', '난이도 3단계', '기울여 조종', '같이 하기 6명', '미니맵', '4K 화질'],
       [S('g-naerimak', '맵과 난이도 고르기', '내리막 첫 화면: 자전거 선수들과 맵 목록'),
        S('n-gun', '총격전: 용', '내리막 총격전 화면: 눈길 위로 날아온 용을 겨누는 총'),
        S('n-gun2', '총격전: 거인과 날개 몬스터', '내리막 총격전 화면: 붉은 절벽 길의 거인과 날개 몬스터'),
        S('g-naerimak2', '설산 출발', '내리막 경주 화면: 눈 덮인 출발선의 선수들'),
        S('n-wide', '사막 노을', '내리막 경주 화면: 붉은 흙길을 달리는 자전거'),
        S('n-arena', '흙 경기장', '내리막 경주 화면: 관중석이 둘러싼 흙길 경기장'),
        S('n-canyon', '사막 노을의 바위와 풀', '내리막 경주 화면: 바위와 길가 풀이 있는 붉은 흙길'),
        S('n-fjord', '피오르 해안', '내리막 경주 화면: 숲 옆으로 굽은 내리막 도로')],
       [('해 보기', f'{GH}/naerimak/')],
       ver='0.3.0', date='12월 23일', ups=38, plays=2,
       news=['총격전을 더했습니다. 오토바이를 타고 몬스터를 쏘며 달리고, 연달아 잡으면 점수가 최대 3배가 됩니다 (0.3.0)',
             '바위 무늬와 길가의 풀·돌, 빛과 먼 공기, 코너와 급경사에서 움직이는 카메라를 새로 넣었습니다 (0.2.0)',
             '같이 하기에서 빈자리를 컴퓨터 선수가 채워 늘 여섯 명이 달립니다',
             "새 코스 '흙 경기장': 관중석이 둘러싼 2km 흙길에서 점프와 둑 턴을 합니다",
             '속도 번짐을 줄이고 먼 산까지 또렷하게, 화면을 더 선명하게 고쳤습니다',
             '4K 화질과 더 큰 바위·눈·돌바닥 무늬를 넣었습니다',
             '비슷한 맵 둘씩을 굴로 이어 긴 코스 세 개(피오르 해안·사막 노을·눈과 불)로 만들었습니다',
             "새 코스 '구름 능선': 구름바다 위 눈 능선을 달립니다"]),
  game('circuit', 'CIRCUIT', '서킷', '포뮬러 자동차 서킷 경주',
       '포뮬러 자동차로 서킷을 도는 경주 게임입니다. 솔숲 서킷·단풍 계곡·햇살 언덕 세 곳이 있고, 출발 신호등이 꺼지면 여러 대의 차와 함께 달립니다. 실제 하늘 사진과 나무, 사진으로 만든 아스팔트와 잔디로 실사에 가깝게 다듬고 있습니다.',
       ['포뮬러', '서킷 3곳', '난이도 3단계', '4K 화질'],
       [S('g-circuit', '출발 직전', '서킷 경주 화면: 출발선의 포뮬러 자동차'),
        S('g-circuit2', '첫 화면', '서킷 첫 화면: 포뮬러 자동차와 난이도 고르기')],
       [('해 보기', f'{GH}/naerimak/race.html')],
       ver='', date='12월 22일', ups=7, plays=1,
       news=["새 서킷 '햇살 언덕'을 더했습니다",
             '4K까지 그리고, 길·잔디·돌 무늬를 2K 사진으로 바꿨습니다',
             "새 서킷 '단풍 계곡': 높은 산 계곡의 2.8km 길"]),
  game('gukdae', 'GUKDAE SOCCER', '국대축구', '손을 떼면 컴퓨터가 대신 뛰는 3D 축구',
       '쉬운 조작으로 하는 3D 축구입니다. 국가대표 24개 팀 가운데 골라 경기합니다. 버튼은 네 개입니다. 공격할 때는 패스·슛·스루패스·달리기, 수비할 때는 선수 바꾸기·수비·태클·달리기로 바뀌고, 수비 버튼을 누르고 있으면 알아서 따라붙어 공을 뺏습니다. 화면은 멀리·중간·가깝게 가운데 고릅니다. 손을 떼고 있으면 컴퓨터가 대신 뛰고, 누르는 순간 내 조작으로 돌아옵니다. 상대 실력을 쉬움으로 낮추면 패스와 슛이 더 잘 통합니다. 7명이나 11명, 2·4·6분 경기를 고르고, 골이 들어가면 느린 화면으로 다시 봅니다. 선수마다 얼굴과 키가 다르고, 낮 경기와 밤 경기를 고를 수 있습니다. 혼자 컴퓨터와 겨루거나 방 번호로 친구와, 또는 한 화면에서 둘이 합니다.',
       ['국가대표 24개', '버튼 4개', '시점 3가지', '낮·밤 경기', '자동 플레이', '7명·11명', '골 다시 보기', '친구와 방 번호', '4K 화질'],
       [S('k-play', '경기: 중계 카메라', '국대축구 경기 화면: 골대 앞 장면과 조작 버튼'),
        S('k-run', '가까이 본 선수', '국대축구 화면: 관중석 앞에서 공을 모는 줄무늬 옷 선수'),
        S('k-night', '밤 경기', '국대축구 화면: 밤 경기장을 달리는 초록 옷 선수'),
        S('k-goal', '골 넣은 뒤', '국대축구 화면: 전광판 앞에 선 9번 선수'),
        S('k-teams', '국가대표 고르기', '국대축구 팀 고르기 화면: 국기 24개'),
        S('k-home', '첫 화면', '국대축구 첫 화면: 혼자 하기와 친구와 하기')],
       [('해 보기', f'{GH}/home-archery-ar/gukdae/')],
       ver='0.8.0', date='12월 24일', ups=13, plays=1,
       news=['선수마다 다른 얼굴, 심판, 입체 잔디, 출렁이는 골대 그물, 밤 경기, 휘는 공 (0.8.0)',
             '한 명씩 선 관중과 새 경기장, 해 질 무렵 빛, 옷 주름, 자연스러운 발놀림, 골 장면 카메라 (0.7.0)',
             '직접 만든 배경음악 세 곡과 골·선방을 말해 주는 해설 (0.6.4)',
             '헤딩, 가슴 트래핑, 오버헤드킥과 아이폰 사파리 창 줄이기 단추 (0.6.3)',
             '실제 사람의 차는 동작, 더 정밀한 선수 모습, 가까이서 보는 골 다시 보기 (0.6.2)',
             '국가대표 팀만 남기고 클럽과 선수 명단을 지웠습니다 (0.6.1)',
             '멀리·중간·가깝게 시점, 실제 사람 동작을 옮긴 선수 움직임, 버튼 네 개와 따라붙어 뺏는 수비 버튼 (0.6.0)',
             '발열을 줄이고, 골키퍼가 몸을 날려 막고 잡아서 던지게 바꿨습니다. 쉬움에서는 패스와 슛이 더 잘 통합니다 (0.5.0)',
             '아이폰에서 홈 화면에 추가하면 전체 화면으로 합니다 (0.4.1)',
             '공격·수비에 따라 바뀌는 버튼 여섯 개, 손을 떼면 컴퓨터가 대신 뜁니다 (0.4.0)',
             '달리기·몸싸움 버튼, 그물이 출렁이는 골대, 골 다시 보기, 중계 카메라를 넣었습니다 (0.3.0)',
             '첫 공개: 국가대표 24개 팀, 방 번호로 친구와 겨루기 (0.1.0)']),
 ]),
 ('world', '3D World', '3D 모험 · 키우기', '넓은 3D 세상을 돌아다니며 싸우거나 무언가를 키우는 게임입니다.', [
  game('dongne', 'URIDONGNE', '우리동네', '걷고 운전하고 보트로 하와이까지 가는 3D 동네',
       '우리 동네를 걷고, 차를 몰고, 노란 화살표를 따라 배달 같은 일거리를 해결하는 3D 동네 모험입니다. 치킨집·편의점·카페·빵집 등 가게 여덟 종류는 문을 열고 들어가 물건을 살 수 있고, 차를 타면 운전석에서 보는 차 안 시점으로 달립니다. 자전거와 오토바이도 탈 수 있습니다. 서쪽으로 가면 관람차가 도는 놀이공원과 지붕 덮인 시장, 호수공원, 축구장이, 북쪽에는 한옥마을이 나옵니다. 동쪽 선착장에서 보트를 몰면 화산과 폭포가 있는 하와이 섬에 닿아 서핑과 훌라를 할 수 있습니다. 방 번호로 둘이 함께 하면 친구를 옆자리에 태웁니다.',
       ['3D 동네', '걷기·운전', '자전거·오토바이', '놀이공원·시장', '보트와 하와이 섬', '서핑', '일거리 10개', '가게 8종', '차 안 시점', '둘이 하기', '4K 화질'],
       [S('g-dongne', '첫 화면', '우리동네 첫 화면: 한낮의 동네 거리'),
        S('d-fair', '놀이공원', '우리동네 화면: 관람차와 회전목마가 보이는 놀이공원 정문'),
        S('d-market', '우리 시장', '우리동네 화면: 지붕 덮인 시장 골목과 과일 판매대'),
        S('d-hanok', '한옥마을', '우리동네 화면: 기와지붕 대문과 돌담이 있는 한옥마을'),
        S('d-hawaii', '하와이 섬', '우리동네 화면: 화산과 폭포, 호텔과 바닷가가 있는 하와이 섬'),
        S('d-boat', '보트 타고 섬으로', '우리동네 화면: 보트를 몰고 야자수가 있는 섬 모래밭으로 다가가는 모습'),
        S('d-drive', '차 안 시점', '우리동네 화면: 운전석에서 본 동네 거리'),
        S('d-shop', '편의점 안', '우리동네 화면: 편의점 계산대 앞의 주인공')],
       [('해 보기', f'{GH}/home-archery-ar/dongne/')],
       ver='0.9.0', date='12월 23일', ups=16, plays=1,
       news=['마을을 넓혀 놀이공원, 시장, 한옥마을, 호수공원, 축구장을 넣고, 하와이 섬에 화산과 서핑, 훌라 공연을 넣었습니다 (0.9.0)',
             '보트를 타고 가는 휴양섬 산호섬, 헤엄, 섬 배달 일거리를 넣었습니다 (0.8.0)',
             '자전거와 오토바이, 한낮의 해변 산책로, 자연스러운 발차기를 넣었습니다 (0.7.0)',
             '가게 안으로 들어가기, 차 안 시점, 옆자리에 탄 친구를 넣었습니다 (0.6.0)',
             '4K 화질: 더 선명한 화면과 그림자, 큰 무늬 (0.5.0)']),
  game('imjin', 'IMJIN WAR', '임진왜란', '성문 앞에서 왜군 대군과 싸우는 3D 액션',
       '조선 장수가 되어 성문 앞 벌판으로 몰려오는 왜군 대군과 싸우는 3D 액션 게임입니다. 화면을 가득 메운 병사들 사이에서 조선군과 함께 싸우고, 선봉대와 대장 둘을 물리치면 왜장이 나섭니다. 베기와 강타를 이어 여러 명을 한꺼번에 쓰러뜨리고, 빛나는 공격은 때맞춰 막아 튕겨 내며, 붉은 공격은 굴러서 피합니다. 기력이 가득 차면 사방을 쓸어버리는 비기 일휘소탕을 씁니다. 우리집게임에 들어 있는 임진왜란과는 다른, 새로 만든 게임입니다.',
       ['3D 액션', '병사 100명 이상', '대장 둘과 왜장', '튕겨 막기·구르기', '비기 일휘소탕', '체력·기력 바', '터치·키보드'],
       [S('i-play', '왜군 선봉대와 싸움', '임진왜란 화면: 왜군 병사들 사이에서 칼을 휘두르는 조선 장수'),
        S('i-ult', '비기 일휘소탕', '임진왜란 화면: 성문 앞에 선 장수의 흑백 장면'),
        S('i-sweep', '사방을 쓸어버리기', '임진왜란 화면: 둥근 칼 빛에 날아가는 병사들'),
        S('i-boss', '왜장과 대결', '임진왜란 화면: 큰 칼을 든 왜장과 마주 선 장수'),
        S('i-home', '첫 화면', '임진왜란 첫 화면: 벌판에서 마주 선 두 군대')],
       [('해 보기', f'{GH}/home-archery-ar/imjin/')],
       '휴대폰은 가로 화면이 가장 잘 보입니다.',
       ver='0.1.0', date='12월 23일', ups=2, plays=1,
       news=['첫 공개: 병사 떼와의 싸움, 대장 둘과 왜장, 체력·기력 바 (0.1.0)']),
  game('moheom', 'MOHEOM', '모험', '검·활·폭탄으로 길을 여는 3D 모험',
       '위에서 내려다보는 3D 모험입니다. 마을·들판·숲·호수·산을 다니며 검·활·폭탄으로 막힌 길을 열고, 보석 세 개를 모아 성문을 연 뒤 마지막 수호자와 싸웁니다.',
       ['검·활·폭탄', '하트 조각', '보석 셋', '지도·저장'],
       [S('g-moheom', '마을', '모험 화면: 위에서 내려다본 마을과 주인공'),
        S('m-forest', '숲', '모험 화면: 나무가 우거진 숲길을 걷는 주인공'),
        S('m-lake', '호수', '모험 화면: 섬이 있는 호수와 물가'),
        S('m-castle', '마지막 수호자', '모험 화면: 돌벽 성 안의 거대한 돌 수호자')],
       [('해 보기', f'{GH}/home-archery-ar/moheom/')],
       ver='0.3.0', date='12월 23일', ups=5, plays=1,
       news=['땅·풀·나무·바위·물·돌벽·횃불까지 배경을 모두 새로 그렸습니다 (0.3.0)',
             '걸어 다니며 길을 여는 3D 모험으로 새로 만들었습니다 (0.2.0)']),
  game('steed', 'FIND THE STEED', '명마를 찾아서', '말을 사고, 키우고, 달리게 하는 목장',
       '시장에서 말을 사고, 교배해 망아지를 키우고, 경주에 내보내는 말 목장 게임입니다. 말의 털빛과 체형, 걸음걸이를 실제 말처럼 다듬고 있습니다.',
       ['말 교배', '키우기', '경주'],
       [S('g-horse', '목장', '명마를 찾아서: 벚꽃 핀 목장의 말 두 마리'),
        S('g-horse2', '말 무리', '명마를 찾아서: 풀을 뜯는 말들과 망아지')],
       [], '아직 공개 주소가 없습니다.',
       ver='0.2.0', date='12월 20일', ups=0, plays=1,
       news=['말의 몸·털·갈기와 걸음걸이를 실제 말에 가깝게 고치고, 소리를 실제 녹음으로 바꿨습니다 (0.2.0)',
             '땅과 언덕 숲, 연못까지 배경을 새로 만들었습니다']),
 ]),
 ('cards', 'Cards', '카드 · 보드', '컴퓨터와 둘 수도 있고, 휴대폰 여러 대로 함께 둘 수도 있습니다.', [
  game('cardgame', 'CARDS', '카드 한판', '포커·고스톱·도리짓고땡',
       '포커(텍사스 홀덤), 고스톱, 도리짓고땡을 담았습니다. 두루미·멧돼지·사슴 같은 컴퓨터 상대와 치거나 휴대폰을 이어 4명까지 함께 칩니다. 고스톱은 둘이면 맞고, 셋이면 고스톱으로 칩니다. 게임 속 칩으로만 노는 게임이며 진짜 돈과 관계없습니다.',
       ['포커', '고스톱', '도리짓고땡', '최대 4명'],
       [S('g-poker', '포커', '카드 한판 포커 화면: 손에 든 하트 K와 J'),
        S('c-gostop', '고스톱', '카드 한판 고스톱 화면: 바닥 패와 손 패'),
        S('c-dori', '도리짓고땡', '카드 한판 도리짓고땡 화면: 다섯 장의 패')],
       [('해 보기', f'{GH}/home-archery-ar/cards/')],
       ver='', date='12월 22일', ups=3, plays=3,
       news=['섯다를 도리짓고땡으로 바꾸고, 패 치는 소리와 관중의 환호·탄식을 넣었습니다',
             '각자 휴대폰으로 4명까지 함께 칩니다']),
 ]),
 ('kids', 'Kids', '어린이 학습', '아이가 스스로 자주 하고 싶어지는 공부 게임을 만듭니다.', [
  game('quiz', 'JUNIOR QUIZ WORLD', '주니어퀴즈월드', '문제를 풀며 이야기를 따라가는 어린이 퀴즈 모험',
       '문제를 풀면서 몬스터를 물리치고 보물과 장비를 모으는 어린이 퀴즈 모험입니다. 유치원·초등학생 눈높이의 문제를 풀수록 길잡이 토리와 아기 용 꼬미의 이야기가 이어지고, 지금 6부 38장까지 나왔습니다. 마을에는 별방울 상점과 대장간이 있고, 구름 탑 오르기, 몬스터 대결 카드, 카메라로 하는 몬스터 숲, 내 옷장 꾸미기까지 문제 풀이 사이사이에 할 거리를 넣었습니다.',
       ['문제 풀기', '이야기 38장', '구름 탑', '몬스터 대결', '몬스터 숲', '별방울 상점', '마을 대장간', '내 옷장'],
       [S('g-quiz', '탐험가 고르기', '주니어퀴즈월드 첫 화면: 탐험가 선택과 이야기 소개'),
        S('q-home', '탐험가의 방', '주니어퀴즈월드 화면: 탐험 시작과 몬스터 숲, 구름 탑'),
        S('q-village', '마을', '주니어퀴즈월드 마을 화면: 대장간과 몬스터 숲 문'),
        S('q-shop', '별방울 상점', '주니어퀴즈월드 상점 화면: 다람쥐 주인과 물건 네 가지'),
        S('q-story', '이야기 장면', '주니어퀴즈월드 이야기 그림: 온실의 아기 용과 친구들'),
        S('q-tower', '구름 탑', '주니어퀴즈월드 구름 탑 화면: 밤하늘의 탑과 전투')],
       [('해 보기', f'{GH}/little-explorer-game/')],
       '태블릿 가로 화면용 앱으로도 준비하고 있습니다.',
       ver='V236.77', date='12월 23일', ups=33, plays=4,
       news=['이야기 6부(33~38장, 별나라 초대장과 하늘 배)를 더했습니다 (V236.76)',
             '이야기 5부(27~32장, 별나라로 보내는 고향 선물)를 더했습니다 (V236.75)',
             '이야기 4부(21~26장)를 더했습니다 (V236.74)',
             '이야기 3부(15~20장)를 더했습니다 (V236.73)',
             '이야기 2부 끝(11~14장)과, 지난 이야기를 다시 보는 퀘스트 창 (V236.72)',
             '몬스터 숲을 따로 만들고 태블릿 두 대로 둘이 하게 했습니다 (V236.71)']),
 ]),
]

# 업데이트 기록: (날짜, 게임, 내용). 최신이 위. 공개 저장소의 커밋 기록에서 주요한 것만 골라 다듬었습니다.
LOG = [
 ('12월 24일', [
  ('국대축구', '선수마다 다른 얼굴, 심판, 입체 잔디, 밤 경기, 휘는 공 (0.8.0)'),
 ]),
 ('12월 23일', [
  ('우리동네', '넓어진 마을과 하와이 섬 (0.9.0)'),
  ('내리막', '오토바이를 타고 몬스터를 쏘는 총격전 (0.3.0)'),
  ('임진왜란', '첫 공개: 왜군 대군과 싸우는 3D 액션 (0.1.0)'),
  ('우리동네', '보트를 타고 가는 휴양섬 산호섬 (0.8.0)'),
  ('우리동네', '자전거와 오토바이, 한낮의 해변 산책로 (0.7.0)'),
  ('우리동네', '실제 사람 동작으로 바꾼 주먹질과 앉은 자세 (0.6.1)'),
  ('국대축구', '한 명씩 선 관중과 새 경기장, 해 질 무렵 빛, 골 장면 카메라 (0.7.0)'),
  ('내리막', '바위 무늬, 길가 풀과 돌, 빛과 먼 공기, 코너와 급경사 카메라 (0.2.0)'),
  ('우리집게임', '축구·농구·야구·오목 그림을 새로 그림 (0.20.0)'),
  ('모험', '땅·나무·물·돌벽까지 배경을 모두 새로 그림 (0.3.0)'),
  ('AR가족 게임', "열두 번째 놀이 '구구단' (v142)"),
  ('주니어퀴즈월드', '이야기 5부와 6부, 38장까지 (V236.76)'),
  ('우리집게임', 'QR로 들어오면 홈 화면 바로가기 안내 (0.19.2)'),
  ('국대축구', '직접 만든 배경음악 세 곡과 골·선방을 말해 주는 해설 (0.6.4)'),
  ('국대축구', '헤딩, 가슴 트래핑, 오버헤드킥, 아이폰 사파리 창 줄이기 단추 (0.6.3)'),
  ('국대축구', '실제 사람의 차는 동작, 더 정밀한 선수 모습, 가까운 골 다시 보기 (0.6.2)'),
  ('국대축구', '국가대표 팀만 남기고 클럽·선수 명단 삭제 (0.6.1)'),
  ('국대축구', '시점 세 가지, 사람 같은 선수 움직임, 버튼 네 개와 수비 버튼 (0.6.0)'),
  ('국대축구', '발열 줄이기, 골키퍼 동작, 쉬움에서 패스·슛이 더 잘 통하게 (0.5.0)'),
 ]),
 ('12월 22일', [
  ('내리막', '같이 하기에서 빈자리를 컴퓨터 선수가 채움'),
  ('내리막', "새 코스 '흙 경기장'"),
  ('국대축구', '아이폰 홈 화면에 추가하면 전체 화면 (0.4.1)'),
  ('국대축구', '공격·수비별 버튼 여섯 개, 손 떼면 자동 플레이 (0.4.0)'),
  ('우리집게임', '인형쏘기 인형을 열두 개로, 강아지·판다·여우 인형 추가 (0.19.1)'),
  ('우리집게임', '아홉 게임 4K 수준 화질, 양궁 연습장 실사풍 (0.19.0)'),
  ('국대축구', '달리기·몸싸움 버튼, 그물 골대, 골 다시 보기, 중계 카메라 (0.3.0)'),
  ('국대축구', '첫 공개: 국가대표 24개 팀, 방 번호로 친구와 (0.1.0)'),
  ('우리동네', '가게 안 들어가기, 차 안 시점, 옆자리 친구 (0.6.0)'),
  ('우리동네', '4K 화질 (0.5.0)'),
  ('내리막', '화면을 더 선명하게, 4K 화질'),
  ('내리막', '비슷한 맵 둘씩 굴로 이은 긴 코스 세 개'),
  ('서킷', "새 서킷 '햇살 언덕', 4K 화질"),
  ('AR가족 게임', "열한 번째 놀이 '달리기' (v137)"),
  ('AR가족 게임', '모든 놀이 4K, 줄타기 건물을 실제 외벽 사진으로 (v130~v132)'),
  ('주니어퀴즈월드', '이야기 4부, 21~26장 (V236.74)'),
  ('주니어퀴즈월드', '이야기 3부, 15~20장 (V236.73)'),
 ]),
 ('12월 21일', [
  ('우리집게임 터치', '카메라 없는 터치 버전 첫 공개 (0.1.0)'),
  ('우리집게임', '임진왜란 성벽 성문 규칙, 혼자 할 때 조총 연발 (0.18.0)'),
  ('모험', '걸어 다니며 길을 여는 3D 모험으로 새로 만듦 (0.2.0)'),
  ('모험', '첫 공개 (0.1.0)'),
  ('내리막', '첫 공개: 1인칭 산악자전거 내리막 경주'),
  ('내리막', '새 맵 해안·밀림·고성·화산, 사막 협곡, 피오르, 붉은 절벽'),
  ('내리막', '새 맵 설산 뱀길·노을 협곡·구름 능선, 미니맵'),
  ('내리막', '방 번호로 최대 6명 같이 하기, 휴대폰 기울여 조종'),
  ('내리막', '길가 바위와 부딪힘, 벼랑 떨어짐 장면, 선수끼리 몸싸움'),
  ('서킷', "새 게임 '서킷' 공개: 솔숲 서킷 3바퀴"),
  ('서킷', "새 서킷 '단풍 계곡', 실사풍 화면"),
  ('AR가족 게임', "열 번째 놀이 '쓱싹쓱싹', 노래 놀이·탈것 놀이 두 묶음 (v124~v125)"),
  ('AR가족 게임', '탈것 맵 열네 개 추가, 실사 하늘과 땅·나무 (v106~v119)'),
  ('AR가족 게임', '패러글라이딩 협곡 비행, 줄타기 벽 오르기 (v112~v121)'),
  ('주니어퀴즈월드', '이야기 11~14장, 이야기 퀘스트 창 (V236.72)'),
 ]),
 ('12월 20일', [
  ('우리집게임', '야구·축구·농구 추가, 모든 게임 가로 화면 (0.10.0)'),
  ('우리집게임', '모든 게임 최대 4명과 토너먼트, 임진왜란 창·조총·폭탄 (0.15.0)'),
  ('우리집게임', '대포쏘기 실시간, 탱크 열두 종류, 맵 다섯 가지 (0.16.0)'),
  ('우리집게임', '야구를 양쪽 게이지로, 데드볼 추가 (0.17.0)'),
  ('우리집게임', '관중 함성을 실제 녹음으로 (0.11.1)'),
  ('카드 한판', '포커·고스톱 추가, 각자 휴대폰으로 4명까지'),
  ('카드 한판', '섯다를 도리짓고땡으로, 패 소리와 관중 환호'),
  ('우리동네', '첫 공개: 부서지는 차, 둘이 하기 (0.3.0)'),
  ('우리동네', '일거리 화살표 안내, 새 그래픽 (0.4.0)'),
  ('AR가족 게임', '첫 공개: 손발로 박자 맞추기, 둘이 동시에 하기'),
  ('AR가족 게임', '방울 터뜨리기, 테니스, 족구 추가 (v085~v099)'),
  ('AR가족 게임', '썰매차, 패러글라이딩, 줄타기, 스케이트보드 추가 (v100~v105)'),
  ('주니어퀴즈월드', '이야기 4~10장, 별방울 상점 (V236.70)'),
  ('주니어퀴즈월드', '몬스터 숲, 태블릿 두 대로 둘이 하기 (V236.71)'),
 ]),
 ('12월 19일', [
  ('우리집게임', '첫 공개: 우리집 양궁 (0.1.0)'),
  ('우리집게임', '먼 과녁과 조준경, 여러 휴대폰으로 같이 하기 (0.2.0)'),
  ('우리집게임', '인형 사격장, 움직이는 과녁과 풍선 (0.3.0)'),
  ('우리집게임', '적 막기, 오목, 말 경주 추가 (0.4.0~0.8.0)'),
  ('주니어퀴즈월드', '내 옷장과 구름 탑 (V236.64)'),
  ('주니어퀴즈월드', '구름 탑 구역과 사냥, 마을 대장간 (V236.67)'),
  ('주니어퀴즈월드', '이야기 3장 바람의 협곡 (V236.69)'),
 ]),
 ('12월 18일', [
  ('주니어퀴즈월드', '이야기 시작: 첫 그림책과 1장 초록빛 숲 (V236.58)'),
  ('주니어퀴즈월드', '이야기 2장 달빛 호수 (V236.59)'),
  ('주니어퀴즈월드', '길잡이 토리와 차례로 열리는 메뉴 (V236.60)'),
  ('주니어퀴즈월드', '오늘의 모험과 새 첫 화면 (V236.61)'),
  ('주니어퀴즈월드', '몬스터 대결 카드와 그림, 전투 다듬기 (V236.57)'),
 ]),
 ('12월 7일~12일', [
  ('주니어퀴즈월드', '크리스마스 특별판: 의상, 캐롤 다섯 곡, 마을 눈 (V236.53)'),
  ('주니어퀴즈월드', '새 캐릭터·펫·몬스터 그림, 마을과 장비실 (V236.32)'),
  ('주니어퀴즈월드', '태블릿 가로 화면 배치 (V236.3)'),
 ]),
]

CSS = '''<style>
.g-hero{padding:clamp(48px,7vw,96px) 0 clamp(28px,4vw,44px)}
.g-hero h1{font-size:clamp(34px,5vw,60px);margin-top:16px}
.g-hero .actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
.g-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:clamp(28px,4vw,40px) 0 0;padding:0;list-style:none}
.g-stats li{background:var(--white);border:1px solid var(--line);border-radius:20px;padding:18px 20px}
.g-stats b{display:block;font-size:clamp(28px,3.6vw,44px);font-weight:800;letter-spacing:-.04em;line-height:1.1;font-variant-numeric:tabular-nums}
.g-stats span{display:block;margin-top:6px;font-size:14.5px;color:var(--mute)}
.g-since{margin-top:12px;font-size:14px;color:var(--mute)}
.g-jump{display:flex;flex-wrap:wrap;gap:8px;margin-top:24px}
.g-jump a{text-decoration:none;font-size:15px;font-weight:700;padding:8px 16px;border-radius:999px;background:var(--white);border:1px solid var(--line)}
.g-jump a:hover{border-color:var(--ink)}
.g-idx{padding:clamp(32px,5vw,56px) 0;border-top:1px solid var(--line);background:var(--white)}
.g-idx h2{font-size:clamp(24px,2.8vw,32px);margin-top:10px}
.idx-wrap{margin-top:22px;overflow-x:auto;-webkit-overflow-scrolling:touch}
.idx{width:100%;border-collapse:collapse;font-size:15.5px;min-width:640px}
.idx th,.idx td{text-align:left;padding:13px 14px 13px 0;border-bottom:1px solid var(--line);vertical-align:middle}
.idx thead th{font-size:13px;color:var(--mute);font-weight:700;letter-spacing:.01em}
.idx tbody th{font-weight:750;white-space:nowrap}
.idx tbody th a{text-decoration:none}
.idx tbody th a:hover{text-decoration:underline}
.idx td.n{font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--mute)}
.idx thead th.n{white-space:nowrap}
.idx td.go{white-space:nowrap;text-align:right;padding-right:0}
.idx td.go a{font-weight:700;text-decoration:none;color:var(--brand)}
.idx td.go a:hover{text-decoration:underline}
.idx td.go span{color:var(--mute);font-size:14px}
.g-cat{padding:clamp(40px,6vw,72px) 0;border-top:1px solid var(--line)}
.g-cat>.wrap>h2{font-size:clamp(26px,3vw,36px);margin-top:10px}
.g-cat>.wrap>p.lead{margin-top:10px;color:var(--mute);max-width:44em}
.game{margin-top:clamp(28px,4vw,44px);background:var(--white);border:1px solid var(--line);border-radius:var(--r-card);padding:clamp(22px,3vw,36px);scroll-margin-top:88px}
.game-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap}
.game h3{font-size:var(--h3)}
.game .en{display:block;font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--mute);margin-bottom:4px}
.game .chips{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end}
.chip.ver{background:var(--bg2);font-variant-numeric:tabular-nums}
.chip.ver::before{display:none}
.g-meta{margin-top:8px;font-size:14px;color:var(--mute)}
.game p.desc{margin-top:14px;max-width:46em;color:#3B3F47}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 0;padding:0;list-style:none}
.tags li{font-size:13.5px;font-weight:600;padding:4px 11px;border-radius:8px;background:var(--bg2)}
.shots{display:flex;gap:12px;overflow-x:auto;margin-top:22px;padding-bottom:6px;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch}
.shots figure{margin:0;flex:none;scroll-snap-align:start}
.shots img{height:240px;width:auto;border-radius:14px;background:var(--bg2);border:1px solid var(--line)}
.shots figcaption{font-size:13px;color:var(--mute);margin-top:6px}
.news{margin-top:22px;padding:18px 20px;border-radius:16px;background:var(--bg)}
.news h4{font-size:14px;letter-spacing:0;color:var(--mute);font-weight:700}
.news ul{margin:10px 0 0;padding:0 0 0 18px}
.news li{font-size:15.5px;line-height:1.6;margin-top:4px;color:#3B3F47}
.play{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.play .btn{padding:12px 20px;font-size:15.5px}
.g-note{margin-top:14px;font-size:14px;color:var(--mute)}
.cmp-wrap{margin-top:22px;overflow-x:auto;-webkit-overflow-scrolling:touch}
.cmp{width:100%;min-width:520px;border-collapse:collapse;font-size:15px}
.cmp caption{text-align:left;font-weight:750;font-size:17px;padding-bottom:10px}
.cmp th,.cmp td{text-align:left;padding:11px 14px;border-bottom:1px solid var(--line);vertical-align:top}
.cmp thead th{font-size:13.5px;color:var(--mute)}
.cmp tbody th{white-space:nowrap;font-weight:700;color:var(--mute);font-size:14px;padding-left:0}
.cmp td:last-child,.cmp thead th:last-child{background:var(--garim-soft)}
.g-log{padding:clamp(40px,6vw,72px) 0;border-top:1px solid var(--line);background:var(--white)}
.g-log h2{font-size:clamp(26px,3vw,36px);margin-top:10px}
.g-log p.lead{margin-top:10px}
.day{display:grid;grid-template-columns:150px 1fr;gap:8px 24px;padding:22px 0;border-top:1px solid var(--line)}
.day:first-of-type{margin-top:28px}
.day h3{font-size:18px;margin:0}
.day h3 small{display:block;font-size:13.5px;font-weight:600;color:var(--mute);margin-top:4px;letter-spacing:0}
.day ul{margin:0;padding:0;list-style:none}
.day li{display:grid;grid-template-columns:128px 1fr;gap:12px;padding:5px 0;font-size:15.5px;line-height:1.55}
.day li b{font-size:13.5px;font-weight:700;color:var(--mute);padding-top:2px}
@media(max-width:820px){.g-stats{grid-template-columns:repeat(2,1fr)}.day{grid-template-columns:1fr}}
@media(max-width:700px){.idx{min-width:0;font-size:15px}.idx .n{display:none}.idx tbody th{white-space:normal}.idx th,.idx td{padding-right:10px}}
@media(max-width:560px){.cmp{min-width:0;font-size:14px}.cmp th,.cmp td{padding:9px 8px}.cmp tbody th{white-space:normal;font-size:13px}.shots img{height:180px}.day li{grid-template-columns:1fr;gap:0;padding:7px 0}.g-stats li{padding:14px 16px}}
</style>
'''


def all_games(): return [g for c in CATS for g in c[4]]


def stats():
    gs = all_games()
    return len(gs), sum(g['plays'] for g in gs), STATS['updates']


def shot(n, cap, alt):
    w, h = Image.open(f'assets/img/games/{n}.webp').size
    return (f'<figure><img src="../assets/img/games/{n}.webp" width="{round(w * 240 / h)}" height="240" alt="{e(alt)}" '
            f'loading="lazy" decoding="async"><figcaption>{e(cap)}</figcaption></figure>')


def game_html(g):
    tags = ''.join(f'<li>{e(t)}</li>' for t in g['tags'])
    shots = ''.join(shot(*s) for s in g['shots'])
    links = ''.join(
        f'<a class="btn {"btn-dark" if i == 0 else "btn-line"}" href="{u}" target="_blank" rel="noopener">{e(t)} {ARROW}</a>'
        for i, (t, u) in enumerate(g['links']))
    play = f'<div class="play">{links}</div>' if links else ''
    note = f'<p class="g-note">{e(g["note"])}</p>' if g['note'] else ''
    ver = f'<span class="chip ver">{e(g["ver"])}</span>' if g['ver'] else ''
    meta = f'최근 업데이트 {STATS["year"]}년 {g["date"]}' + (f' · 공개 업데이트 {g["ups"]}회' if g['ups'] >= 5 else '')
    news = ('<div class="news"><h4>최근 바뀐 것</h4><ul>' + ''.join(f'<li>{e(n)}</li>' for n in g['news']) + '</ul></div>') if g['news'] else ''
    return f'''<article class="game rv" id="{g["id"]}">
<div class="game-top"><div><span class="en">{g["en"]}</span><h3>{e(g["name"])}</h3><p class="g-meta">{meta}</p></div><div class="chips">{ver}<span class="chip wip">개발 중</span></div></div>
<p class="desc">{e(g["desc"])}</p>
<ul class="tags">{tags}</ul>
<div class="shots">{shots}</div>{g["extra"]}{news}{play}{note}
</article>'''


def index_html():
    rows = ''
    for _, _, ko, _, games in CATS:
        for g in games:
            go = (f'<a href="{g["links"][0][1]}" target="_blank" rel="noopener" aria-label="{e(g["name"])} 해 보기">해 보기</a>' if g['links'] else '<span>준비 중</span>')
            rows += (f'<tr><th scope="row"><a href="#{g["id"]}">{e(g["name"])}</a></th><td>{e(g["one"])}</td>'
                     f'<td class="n">{e(g["ver"]) or "–"}</td><td class="n">{g["date"]}</td><td class="go">{go}</td></tr>')
    return f'''<section class="g-idx" aria-labelledby="h-idx">
<div class="wrap"><span class="eyebrow">Lineup</span><h2 id="h-idx">한눈에 보기</h2>
<div class="idx-wrap"><table class="idx">
<thead><tr><th scope="col">게임</th><th scope="col">어떤 게임</th><th scope="col" class="n">버전</th><th scope="col" class="n">최근 업데이트</th><th scope="col"><span style="position:absolute;left:-9999px">바로 가기</span></th></tr></thead>
<tbody>{rows}</tbody></table></div></div>
</section>
'''


def log_html():
    n = sum(len(d[1]) for d in LOG)
    days = ''
    for date, items in LOG:
        lis = ''.join(f'<li><b>{e(g)}</b><span>{e(t)}</span></li>' for g, t in items)
        days += f'<div class="day"><h3>{date}<small>{len(items)}건</small></h3><ul>{lis}</ul></div>'
    return f'''<section class="g-log" id="log" aria-labelledby="h-log">
<div class="wrap"><span class="eyebrow">Updates</span><h2 id="h-log">업데이트 기록</h2>
<p class="lead">{STATS["year"]}년 {STATS["first"]}부터 {STATS["last"]}까지 공개 주소에 올린 업데이트는 모두 {STATS["updates"]}회입니다. 그 가운데 주요한 {n}건을 날짜별로 적었습니다.</p>
{days}
</div></section>
'''


def build():
    src = open('support/index.html', encoding='utf-8').read()
    pre, post = src[:src.index('<main id="main">')], src[src.index('</main>'):]
    n, plays, ups = stats()
    title = f'게임 · 개발 중인 게임 {n}종 | LAB 1150'
    desc = (f'LAB 1150이 개발 중인 게임 {n}종. ' + ', '.join(g['name'] for g in all_games()) +
            '. 카메라 없이 하는 터치 버전, 화면 사진, 체험 링크, 업데이트 기록.')
    pre = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', pre)
    pre = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', pre)
    pre = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', pre)
    pre = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', pre)
    pre = pre.replace('https://lab1150.com/support/', 'https://lab1150.com/games/').replace(' aria-current="page"', '')
    pre = pre.replace('data-sec="games">', 'data-sec="games" aria-current="page">')
    pre = pre.replace('</head>', CSS + '</head>')
    jump = ''.join(f'<a href="#{i}">{e(k)}</a>' for i, _, k, _, _ in CATS) + '<a href="#log">업데이트 기록</a>'
    body = f'''<main id="main">
<section class="g-hero" aria-labelledby="h-g">
<div class="wrap"><span class="eyebrow">Games</span><h1 id="h-g">개발 중인 게임 {n}종</h1>
<p class="lead" style="margin-top:16px;max-width:36em">가족과 친구가 함께 웃을 수 있는 게임을 만들고, 거의 매일 고쳐서 다시 올립니다. 링크가 있는 게임은 설치 없이 바로 해 볼 수 있습니다. 모두 개발 중이라 화면과 내용은 바뀔 수 있습니다.</p>
<div class="actions"><a class="btn btn-dark" href="#touch">카메라 없는 터치 버전 보기 {ARROW}</a><a class="btn btn-line" href="#log">업데이트 기록</a></div>
<ul class="g-stats"><li><b>{n}</b><span>개발 중인 게임</span></li><li><b>{plays}</b><span>게임 속 놀이와 종목</span></li><li><b>{ups}</b><span>공개 업데이트 횟수</span></li><li><b>{STATS["last"]}</b><span>가장 최근 업데이트</span></li></ul>
<p class="g-since">공개 업데이트 횟수는 {STATS["year"]}년 {STATS["first"]}부터 {STATS["last"]}까지 게임 공개 주소에 올린 횟수입니다.</p>
<nav class="g-jump" aria-label="게임 분야">{jump}</nav></div>
</section>
{index_html()}'''
    for i, en, ko, lead, games in CATS:
        body += f'''<section class="g-cat" id="{i}" aria-labelledby="h-{i}">
<div class="wrap"><span class="eyebrow">{e(en)}</span><h2 id="h-{i}">{ko}</h2><p class="lead">{lead}</p>
{''.join(game_html(g) for g in games)}
</div></section>
'''
    body += log_html()
    body += '''<section class="sec" style="border-top:1px solid var(--line)">
<div class="wrap"><p class="lead">개발 중인 시험판이라 오류가 있을 수 있습니다. 의견은 <a href="mailto:contact@lab1150.com" style="font-weight:700">contact@lab1150.com</a>으로 보내 주세요.</p>
<div class="actions" style="margin-top:24px"><a class="btn btn-line" href="../#apps">소프트웨어 보기</a></div></div>
</section>
'''
    os.makedirs('games', exist_ok=True)
    open('games/index.html', 'w', encoding='utf-8', newline='\n').write(pre + body + post)
    print('games/index.html', n, 'games,', plays, 'plays,', ups, 'updates')
    home(n, plays, ups)


# 홈(index.html)의 게임 구역: <section ... id="games"> 부터 그 구역의 </section> 까지를 다시 씁니다.
HOME = [
 ('play', 'g-home', '우리집게임', '카메라 버전 · 터치 버전'),
 ('body', 'a-swing', '카메라 몸놀이', 'AR가족 게임'),
 ('race', 'g-naerimak', '레이싱 · 스포츠', '내리막 · 서킷 · 국대축구'),
 ('world', 'g-dongne', '3D 모험 · 키우기', '우리동네 · 임진왜란 · 모험 · 명마를 찾아서'),
 ('cards', 'g-poker', '카드 · 보드', '카드 한판'),
 ('kids', 'q-village', '어린이 학습', '주니어퀴즈월드'),
]


def home(n, plays, ups):
    s = open('index.html', encoding='utf-8').read()
    a = s.index('<section class="sec" id="games"'); b = s.index('</section>', a) + len('</section>')
    cards = ''.join(
        f'<a class="gcard" href="./games/#{i}"><span class="gimg"><img src="./assets/img/games/{img}.webp" alt="" loading="lazy" decoding="async"></span><b>{e(t)}</b><span>{e(d)}</span></a>'
        for i, img, t, d in HOME)
    sec = f'''<section class="sec" id="games" aria-labelledby="h-games" style="padding-top:0">
<style>.gcards{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}@media(max-width:560px){{.gcards{{grid-template-columns:repeat(2,1fr)}}}}.gcard{{display:flex;flex-direction:column;text-decoration:none;background:var(--white);border:1px solid var(--line);border-radius:20px;overflow:hidden;transition:border-color .2s}}.gcard:hover{{border-color:var(--ink)}}.gcard .gimg{{display:block;aspect-ratio:16/10;background:#111318;overflow:hidden}}.gcard img{{width:100%;height:100%;object-fit:cover;object-position:center 40%}}.gcard b{{padding:14px 16px 0;font-size:17px}}.gcard>span:last-child{{padding:2px 16px 16px;font-size:14px;color:var(--mute)}}.gnum{{display:flex;flex-wrap:wrap;gap:8px 28px;margin:0 0 24px;padding:0;list-style:none;font-size:15px;color:var(--mute)}}.gnum b{{font-size:22px;font-weight:800;color:var(--ink);letter-spacing:-.03em;margin-right:6px;font-variant-numeric:tabular-nums}}</style>
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Games</span><h2 id="h-games">함께 노는 게임들</h2>
<p class="lead">가족과 친구가 함께 즐길 게임을 만들고, 거의 매일 고쳐서 다시 올립니다. 모두 개발 중이며, 대부분 설치 없이 바로 해 볼 수 있습니다.</p></div>
<ul class="gnum rv"><li><b>{n}</b>개발 중인 게임</li><li><b>{plays}</b>게임 속 놀이와 종목</li><li><b>{ups}</b>공개 업데이트 횟수</li></ul>
<div class="gcards rv">{cards}</div>
<div class="actions rv" style="margin-top:28px;display:flex;flex-wrap:wrap;gap:10px;align-items:center"><a class="btn btn-dark" href="./games/">게임 모두 보기 {ARROW}</a><a class="btn btn-line" href="./games/#touch">카메라 없는 터치 버전</a><span class="chip wip">개발 중</span></div>
</div>
</section>'''
    open('index.html', 'w', encoding='utf-8', newline='\n').write(s[:a] + sec + s[b:])
    print('index.html games section')


if __name__ == '__main__':
    build()
