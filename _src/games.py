# 게임 페이지(/games/) 만들기: 저장소 맨 위에서 `python _src/games.py`
# 머리·바닥은 support/index.html에서 가져오고, 게임 정보는 아래 CATS만 고치면 됩니다.
# 사진은 assets/img/games/<이름>.webp (높이 480).
import re, html, os
from PIL import Image

e = html.escape
ARROW = '<svg viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10h12M11 5l5 5-5 5"/></svg>'
GH = 'https://simhyan.github.io'

# (사진 이름, 설명, 대체 글)
def S(n, cap, alt): return (n, cap, alt)

def game(en, name, desc, tags, shots, links=(), note=''):
    return dict(en=en, name=name, desc=desc, tags=tags, shots=shots, links=links, note=note)

CATS = [
 ('play', 'Camera Play', '카메라 몸놀이', '휴대폰이나 노트북 카메라 앞에서 몸을 움직여 노는 가족 게임입니다.', [
  game('OURHOME GAMES', '우리집게임',
       '휴대폰 카메라로 거실 벽에 과녁을 걸고 쏘는 양궁에서 시작해, 인형쏘기·임진왜란·대포쏘기·야구·축구·농구·오목·경마와 카드까지 한곳에 모았습니다. 휴대폰 여러 대를 이어 최대 4명이 함께 겨루고, 카메라 없이 화면만 눌러 하는 터치 버전도 있습니다.',
       ['양궁', '인형쏘기', '임진왜란', '대포쏘기', '야구', '축구', '농구', '오목', '경마', '최대 4명', '터치 버전'],
       [S('g-home', '카메라 버전', '우리집게임 첫 화면: 양궁 과녁과 게임 목록'),
        S('g-touch', '터치 버전', '우리집게임 터치 버전 첫 화면'),
        S('g-baseball', '야구: 스윙 힘과 타이밍', '야구 게임 화면: 타자와 스윙 게이지'),
        S('g-cannon', '대포쏘기: 설산 맵', '대포쏘기 화면: 설산 위 탱크들'),
        S('g-siege', '임진왜란: 성벽 지키기', '임진왜란 화면: 성벽 위에서 쇠뇌로 조준')],
       [('카메라로 해 보기', f'{GH}/home-archery-ar/'), ('터치로 해 보기', f'{GH}/home-archery-ar/touch/')],
       '휴대폰 가로 화면에 맞췄습니다. 카메라 버전은 카메라 사용을 허락해야 합니다.'),
  game('AR FAMILY', 'AR가족 게임',
       '카메라가 온몸의 움직임을 읽습니다. 노래 놀이에서는 손발로 박자를 맞추고 공을 치고 김 서린 창문을 닦고 테니스·족구를 하고, 탈것 놀이에서는 몸을 기울여 썰매차·패러글라이딩·스케이트보드·줄타기를 합니다.',
       ['노래 놀이 6가지', '탈것 놀이 4가지', '쓱싹쓱싹', '테니스', '족구', '썰매차', '패러글라이딩', '줄타기'],
       [S('g-sonbal', '첫 화면', 'AR가족 게임 첫 화면: 손발에 원이 표시된 사람 그림')],
       [], '지금은 가족끼리 먼저 써 보고 있어 공개 주소가 없습니다.'),
 ]),
 ('race', 'Racing', '레이싱', '속도감을 가장 먼저 생각한 경주 게임입니다.', [
  game('NAERIMAK', '내리막',
       '1인칭 시점으로 산악자전거를 타고 산길을 내려가는 경주 게임입니다. 해안·밀림·고성·피오르·화산·설산 뱀길·구름 능선 등 맵 11개와 세 단계 난이도가 있고, 휴대폰을 기울여 조종하거나 방 번호로 친구와 최대 6명이 같이 달립니다.',
       ['산악자전거', '맵 11개', '난이도 3단계', '기울여 조종', '같이 하기 6명'],
       [S('g-naerimak', '맵과 난이도 고르기', '내리막 첫 화면: 자전거 선수들과 맵 목록'),
        S('g-naerimak2', '설산 출발', '내리막 경주 화면: 눈 덮인 출발선의 선수들')],
       [('해 보기', f'{GH}/naerimak/')]),
  game('CIRCUIT', '서킷',
       '솔숲 서킷을 세 바퀴 도는 포뮬러 자동차 경주입니다. 출발 신호등이 꺼지면 여러 대의 차와 함께 달립니다.',
       ['포뮬러', '3바퀴', '난이도 3단계'],
       [S('g-circuit', '출발 직전', '서킷 경주 화면: 출발선의 포뮬러 자동차'),
        S('g-circuit2', '첫 화면', '서킷 첫 화면: 포뮬러 자동차와 난이도 고르기')],
       [('해 보기', f'{GH}/naerimak/race.html')]),
 ]),
 ('world', '3D World', '3D 모험 · 키우기', '넓은 3D 세상을 돌아다니거나 무언가를 키우는 게임입니다.', [
  game('URIDONGNE', '우리동네',
       '우리 동네를 걷고, 차를 타고, 노란 화살표를 따라 배달 같은 일거리를 해결하는 3D 동네 모험입니다. 둘이 함께 할 수도 있습니다.',
       ['3D 동네', '걷기·운전', '일거리', '둘이 하기'],
       [S('g-dongne', '첫 화면', '우리동네 첫 화면: 늦은 오후의 동네 거리')],
       [('해 보기', f'{GH}/home-archery-ar/dongne/')]),
  game('MOHEOM', '모험',
       '위에서 내려다보는 3D 모험입니다. 마을·들판·숲·호수·산을 다니며 검·활·폭탄으로 막힌 길을 열고, 보석 세 개를 모아 성문을 연 뒤 마지막 수호자와 싸웁니다.',
       ['검·활·폭탄', '하트 조각', '보석 셋', '지도·저장'],
       [S('g-moheom', '마을', '모험 화면: 위에서 내려다본 마을과 주인공')],
       [('해 보기', f'{GH}/home-archery-ar/moheom/')]),
  game('FIND THE STEED', '명마를 찾아서',
       '시장에서 말을 사고, 교배해 망아지를 키우고, 경주에 내보내는 말 목장 게임입니다. 말의 털빛과 체형, 걸음걸이를 실제 말처럼 다듬고 있습니다.',
       ['말 교배', '키우기', '경주'],
       [S('g-horse', '목장', '명마를 찾아서: 벚꽃 핀 목장의 말 두 마리'),
        S('g-horse2', '말 무리', '명마를 찾아서: 풀을 뜯는 말들과 망아지')],
       [], '아직 공개 주소가 없습니다.'),
 ]),
 ('cards', 'Cards', '카드 · 보드', '컴퓨터와 둘 수도 있고, 휴대폰 여러 대로 함께 둘 수도 있습니다.', [
  game('CARDS', '카드 한판',
       '포커(텍사스 홀덤), 맞고(고스톱), 도리짓고땡을 담았습니다. 두루미·멧돼지·사슴 같은 컴퓨터 상대와 치거나 휴대폰을 이어 4명까지 함께 칩니다. 게임 속 점수로만 노는 게임입니다.',
       ['포커', '고스톱', '도리짓고땡', '최대 4명'],
       [S('g-poker', '포커', '카드 한판 포커 화면: 손에 든 하트 K와 J')],
       [('해 보기', f'{GH}/home-archery-ar/cards/')]),
 ]),
 ('kids', 'Kids', '어린이 학습', '아이가 스스로 자주 하고 싶어지는 공부 게임을 만듭니다.', [
  game('JUNIOR QUIZ WORLD', '주니어퀴즈월드',
       '문제를 풀면서 몬스터를 물리치고 보물과 장비를 모으는 어린이 퀴즈 모험입니다. 14장까지 이어지는 이야기를 따라가며 유치원·초등학생 눈높이의 문제를 풀고, 이야기 창에서 본 장면을 다시 볼 수 있습니다.',
       ['문제 풀기', '몬스터 물리치기', '보물·장비', '이야기 14장'],
       [S('g-quiz', '탐험가 고르기', '주니어퀴즈월드 첫 화면: 탐험가 선택과 이야기 소개')],
       [('해 보기', f'{GH}/little-explorer-game/')],
       '태블릿 가로 화면용 앱으로도 준비하고 있습니다.'),
 ]),
]

CSS = '''<style>
.g-hero{padding:clamp(48px,7vw,96px) 0 clamp(24px,4vw,40px)}
.g-hero h1{font-size:clamp(34px,5vw,60px);margin-top:16px}
.g-jump{display:flex;flex-wrap:wrap;gap:8px;margin-top:28px}
.g-jump a{text-decoration:none;font-size:15px;font-weight:700;padding:8px 16px;border-radius:999px;background:var(--white);border:1px solid var(--line)}
.g-jump a:hover{border-color:var(--ink)}
.g-cat{padding:clamp(40px,6vw,72px) 0;border-top:1px solid var(--line)}
.g-cat>.wrap>h2{font-size:clamp(26px,3vw,36px);margin-top:10px}
.g-cat>.wrap>p.lead{margin-top:10px;color:var(--mute)}
.game{margin-top:clamp(28px,4vw,44px);background:var(--white);border:1px solid var(--line);border-radius:var(--r-card);padding:clamp(22px,3vw,36px)}
.game-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap}
.game h3{font-size:var(--h3)}
.game .en{display:block;font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--mute);margin-bottom:4px}
.game p.desc{margin-top:12px;max-width:46em;color:#3B3F47}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 0;padding:0;list-style:none}
.tags li{font-size:13.5px;font-weight:600;padding:4px 11px;border-radius:8px;background:var(--bg2)}
.shots{display:flex;gap:12px;overflow-x:auto;margin-top:22px;padding-bottom:6px;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch}
.shots figure{margin:0;flex:none;scroll-snap-align:start}
.shots img{height:240px;width:auto;border-radius:14px;background:var(--bg2);border:1px solid var(--line)}
.shots figcaption{font-size:13px;color:var(--mute);margin-top:6px}
.play{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.play .btn{padding:12px 20px;font-size:15.5px}
.g-note{margin-top:14px;font-size:14px;color:var(--mute)}
@media(max-width:560px){.shots img{height:180px}}
</style>
'''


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
    return f'''<article class="game rv">
<div class="game-top"><div><span class="en">{g["en"]}</span><h3>{e(g["name"])}</h3></div><span class="chip wip">개발 중</span></div>
<p class="desc">{e(g["desc"])}</p>
<ul class="tags">{tags}</ul>
<div class="shots">{shots}</div>{play}{note}
</article>'''


def build():
    src = open('support/index.html', encoding='utf-8').read()
    pre, post = src[:src.index('<main id="main">')], src[src.index('</main>'):]
    n = sum(len(c[4]) for c in CATS)
    title = '게임 · 개발 중인 게임 | LAB 1150'
    desc = ('LAB 1150이 개발 중인 게임 ' + str(n) + '종. ' +
            ', '.join(g['name'] for c in CATS for g in c[4]) + '. 화면 사진과 체험 링크.')
    pre = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', pre)
    pre = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', pre)
    pre = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', pre)
    pre = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', pre)
    pre = pre.replace('https://lab1150.com/support/', 'https://lab1150.com/games/').replace(' aria-current="page"', '')
    pre = pre.replace('data-sec="games">', 'data-sec="games" aria-current="page">')
    pre = pre.replace('</head>', CSS + '</head>')
    jump = ''.join(f'<a href="#{i}">{e(k)}</a>' for i, _, k, _, _ in CATS)
    body = f'''<main id="main">
<section class="g-hero" aria-labelledby="h-g">
<div class="wrap"><span class="eyebrow">Games</span><h1 id="h-g">개발 중인 게임</h1>
<p class="lead" style="margin-top:16px;max-width:34em">가족과 친구가 함께 웃을 수 있는 게임을 만들고 있습니다. 모두 개발 중이라 화면과 내용은 바뀔 수 있습니다. 링크가 있는 게임은 바로 해 볼 수 있습니다.</p>
<nav class="g-jump" aria-label="게임 분야">{jump}</nav></div>
</section>
'''
    for i, en, ko, lead, games in CATS:
        body += f'''<section class="g-cat" id="{i}" aria-labelledby="h-{i}">
<div class="wrap"><span class="eyebrow">{en}</span><h2 id="h-{i}">{ko}</h2><p class="lead">{lead}</p>
{''.join(game_html(g) for g in games)}
</div></section>
'''
    body += '''<section class="sec" style="background:var(--white);border-top:1px solid var(--line)">
<div class="wrap"><p class="lead">개발 중인 시험판이라 오류가 있을 수 있습니다. 의견은 <a href="mailto:contact@lab1150.com" style="font-weight:700">contact@lab1150.com</a>으로 보내 주세요.</p>
<div class="actions" style="margin-top:24px"><a class="btn btn-line" href="../#apps">소프트웨어 보기</a></div></div>
</section>
'''
    os.makedirs('games', exist_ok=True)
    open('games/index.html', 'w', encoding='utf-8').write(pre + body + post)
    print('games/index.html', n, 'games')


if __name__ == '__main__':
    build()
