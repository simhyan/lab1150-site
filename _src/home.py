# 홈(index.html)의 본문 만들기. `python -X utf8 _src/games.py`를 돌리면 함께 돌아갑니다.
# 앱 카드는 APPS, 게임 카드의 그림과 글은 THUMB만 고치면 됩니다. 버전·날짜·링크·업데이트 소식은 games.py의 CATS와 LOG에서 가져옵니다.
import html
import show

e = html.escape
IMG = './assets/img/'
G = IMG + 'games/'


def svg(d, box=24, w=1.7):
    return f'<svg viewBox="0 0 {box} {box}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'


CHEV = svg('<path d="M9 5l7 7-7 7"/>')

# 바로가기 줄: (주소, 이름, 아이콘 그림 또는 선 그림)
QUICK = [q for q in [
 ('./blurgul/', '블굴', 'icon-blurgul-128.webp'),
 ('./ansim/', '안심정리', 'icon-ansim-128.webp'),
 ('./ipsi/', '입시 나침반', 'icon-ipsi-128.webp'),
 ('./games/#play', '우리집게임', '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/>'),
 ('./games/#race', '레이싱 · 스포츠', '<path d="M5 21V4"/><path d="M5 4.5c4-2 7 2 14 0v9c-7 2-10-2-14 0"/><path d="M12 5v9M5 9c4-2 7 2 14 0"/>'),
 ('./games/#world', '3D 모험', '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>'),
 ('./games/#cards', '카드', '<rect x="8" y="4" width="11" height="15" rx="2"/><path d="M8 7l-3.4 1a1.6 1.6 0 0 0-1 2l3 9.4a1.6 1.6 0 0 0 2 1L13 19"/><path d="M13.5 8.8l2 2.7-2 2.7-2-2.7z"/>'),
 ('./games/#kids', '어린이 학습', '<path d="M12 6.5C10 5 7 4.5 3.5 5v13.5c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5C17 4.5 14 5 12 6.5z"/><path d="M12 6.5V20"/>'),
] if (show.GAMES or 'games/' not in q[0]) and (show.IPSI or 'ipsi/' not in q[0])]
if not show.GAMES:
    QUICK += [
     ('#h-privacy', '개인정보 약속', '<path d="M12 3l7 2.6v5.6c0 4.6-3 8-7 9.8-4-1.8-7-5.2-7-9.8V5.6z"/><path d="M8.8 12l2.3 2.2 4.2-4.3"/>'),
     ('#about', '연구소 소개', '<path d="M9.5 3h5M10.5 3v6L5 18.2A1.8 1.8 0 0 0 6.6 21h10.800a1.8 1.8 0 0 0 1.6-2.800L13.5 9V3"/><path d="M7.6 14.500h8.8"/>'),
     ('./support/#faq', '자주 묻는 질문', '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.500a2.5 2.5 0 1 1 3.6 2.200c-.8.4-1.1.9-1.1 1.8"/><path d="M12 16.500v.1"/>'),
     ('./support/#contact', '문의하기', '<rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="M4 7l8 6 8-6"/>'),
    ]

# 앱 카드: 주소, 작은 글, 첫 줄, 색 줄, 바탕색, 글자색, 화면 사진, 아이콘, 아래 제목, 곁말, 상태, 지금 쓸 수 있는지
APPS = [
 dict(id='blurgul', href='./blurgul/', small='블굴', l1='얼굴은 블러,', l2='영상은 그대로.', c='#4455D9', t='#E9ECFD',
      img='blurgul-screen-720.webp', icon='icon-blurgul-128.webp', title='영상 얼굴 자동 모자이크', sub=['안드로이드', '회원가입·광고 없음'], state='출시 준비 중', on=0),
 dict(id='ansim', href='./ansim/', small='안심정리', l1='잊고 있던', l2='개인정보까지', c='#19856A', t='#E3F3EE',
      img='ansim-hub-720.webp', icon='icon-ansim-128.webp', title='개인정보 사진 정리와 암호화 지갑', sub=['안드로이드', '인터넷 권한 없음'], state='개발 중', on=0),
 dict(id='ipsi', href='./ipsi/', small='2028학년도 대입 안내', l1='한 걸음씩,', l2='입시 나침반', c='#14707C', t='#E0F1F3',
      img='ipsi-home-420.webp', icon='icon-ipsi-128.webp', title='학교나 학과를 고르면 할 일이 보입니다', sub=['대학 204곳', '설치와 가입 없음'], state='무료로 바로 쓰기', on=1),
]

# 게임 카드 그림: id -> (작은 글, 첫 줄, 색 줄, 색, 바탕색, 사진, 사진 위치, 어두운 전체 사진인지)
THUMB = {
 'gukdae': ('3D 축구', '국가대표로 뛰는', '국대축구', '#B3202A', '#FBE9EA', 'k-run', '46% 50%', 0),
 'dongne': ('3D 동네', '걷고 운전하고', '우리동네', '#B4541A', '#FDEFE4', 'd-boat', '50% 60%', 0),
 'touch': ('화면만 눌러 하는', '우리집게임', '터치 버전', '#2F7D32', '#E9F5E6', 'h-arch', '50% 50%', 0),
 'imjin': ('3D 액션', '왜군 대군과 맞서는', '임진왜란', '#F0B35A', '#1A120B', 'h-imjin', '50% 50%', 1),
 'naerimak': ('1인칭 자전거', '바람을 가르는', '내리막', '#1769B5', '#E5F0FB', 'g-naerimak2', '100% 60%', 0),
 'ar': ('카메라로 하는', '우리집게임', '카메라 버전', '#A3352A', '#FBEAE6', 'h-baseball', '50% 50%', 0),
 'quiz': ('어린이 학습', '이야기를 따라가는', '주니어퀴즈월드', '#6A3FC0', '#F0EAFB', 'q-story', '30% 50%', 0),
 'moheom': ('3D 모험', '검·활·폭탄으로', '길을 여는 모험', '#2E7A3B', '#E8F4E6', 'g-moheom', '48% 50%', 0),
 'circuit': ('포뮬러 자동차', '한 바퀴 승부', '서킷', '#FF6B5E', '#15171C', 'g-circuit', '50% 60%', 1),
 'cardgame': ('각자 휴대폰으로', '포커·고스톱', '카드 한판', '#1C6B4A', '#E4F3EC', 'c-gostop', '50% 88%', 0),
 'arfamily': ('카메라 몸놀이', '온몸으로 노는', 'AR가족 게임', '#1D5FC4', '#E6EEFC', 'a-luge', '50% 60%', 0),
 'steed': ('목장 키우기', '말과 함께 달리는', '명마를 찾아서', '#8A5A1C', '#F8F0E1', 'g-horse', '38% 60%', 0),
}

TABS = [('all', '전체'), ('play', '우리집게임'), ('race', '레이싱 · 스포츠'), ('world', '3D 모험'), ('body', '카메라 몸놀이'), ('cards', '카드'), ('kids', '어린이 학습')]


def phone(img, cls=''):
    return f'<span class="ph {cls}"><img src="{IMG}{img}" alt="" decoding="async"></span>'


def slides(n):
    S = [
     ('s-lab', '#apps', f'<h1 id="h-hero">일상의 불편을 해결하는<br>작은 앱 연구소</h1><p>필요한 기능은 더 편리하게, 개인정보는 더 안전하게</p>',
      phone('ansim-hub-720.webp', 'a') + phone('ipsi-home-420.webp', 'b') + phone('blurgul-screen-720.webp', 'c') + phone('games/g-poker.webp', 'd')),
     ('s-game', '#games', f'<h2>온 가족이 함께 노는<br>게임 {n}종</h2><p>대부분 설치 없이 바로 해 볼 수 있습니다</p>',
      ''.join(f'<span class="shot {c}"><img src="{G}{i}.webp" alt="" decoding="async"></span>' for c, i in (('a', 'd-boat'), ('b', 'n-fjord'), ('c', 'k-night')))),
     ('s-blur', './blurgul/', '<h2>얼굴은 블러,<br>영상은 그대로</h2><p>가리고 싶은 사람만 골라 흐려 주는 앱, 블굴</p>',
      f'<span class="cut a"><img src="{IMG}blurgul-before-420.webp" alt="" decoding="async"><i>원본</i></span><span class="cut b"><img src="{IMG}blurgul-after-420.webp" alt="" decoding="async"><i>블굴 적용</i></span>'),
     ('s-ipsi', './ipsi/', '<h2>학교나 학과를 고르면<br>한 걸음씩</h2><p>2028학년도 대입 안내, 입시 나침반</p>',
      phone('ipsi-step-420.webp', 'a') + phone('ipsi-home-420.webp', 'b')),
    ]
    if show.GAMES and show.IPSI: return S
    lab = ('s-lab trio', '#apps', S[0][2], phone('ansim-backup-620.webp', 'a') + phone('ansim-hub-720.webp', 'b') + phone('blurgul-screen-720.webp', 'c'))
    ansim = ('s-ansim', './ansim/', '<h2>잊고 있던<br>개인정보까지</h2><p>개인정보가 담긴 사진을 찾아 정리하는 앱, 안심정리</p>',
             phone('ansim-backup-620.webp', 'a') + phone('ansim-hub-720.webp', 'b'))
    return [lab] + ([S[1]] if show.GAMES else []) + [S[2], ansim] + ([S[3]] if show.IPSI else [])


def hero(n):
    S = slides(n)
    li = ''.join(f'<a class="slide {c}" href="{h}"><div class="wrap"><div class="tx">{t}</div><div class="art" aria-hidden="true">{a}</div></div></a>\n' for c, h, t, a in S)
    dots = ''.join(f'<button type="button" aria-label="{i + 1} / {len(S)}"{" aria-current=true" if not i else ""}></button>' for i in range(len(S)))
    return f'''<section class="banner" aria-labelledby="h-hero">
<div class="track" tabindex="-1">
{li}</div>
<div class="ctl"><button type="button" class="pause" aria-label="배너 멈추기" aria-pressed="false"><svg viewBox="0 0 20 20" aria-hidden="true" fill="currentColor"><path class="p1" d="M6 4h3v12H6zM11 4h3v12h-3z"/><path class="p2" d="M6 4l10 6-10 6z"/></svg></button><div class="dots">{dots}</div></div>
</section>'''


def quick():
    out = ''
    for h, t, ic in QUICK:
        pic = f'<img src="{IMG}{ic}" width="128" height="128" alt="" decoding="async">' if ic.endswith('.webp') else svg(ic)
        out += f'<li><a href="{h}"><i class="{"ap" if ic.endswith(".webp") else "ln"}">{pic}</i><p>{e(t)}</p></a></li>'
    return f'<nav class="quick" aria-label="바로가기"><ul class="wrap{" six" if len(QUICK) == 6 else ""}">{out}</ul></nav>'


def app_card(a):
    badge = '<b class="burst">무료</b>' if a['on'] else f'<img class="ic" src="{IMG}{a["icon"]}" width="128" height="128" alt="" loading="lazy" decoding="async">'
    sub = ''.join(f'<li>{e(x)}</li>' for x in a['sub'])
    return f'''<article class="card" id="{a["id"]}" data-find><a class="hit" href="{a["href"]}">
<div class="th" style="--c:{a["c"]};--t:{a["t"]}"><div class="tt"><small>{e(a["small"])}</small><p>{e(a["l1"])}</p><p class="ac">{e(a["l2"])}</p></div><i class="disc"></i>{phone(a["img"])}{badge}</div>
<h3>{e(a["title"])}</h3></a><ul class="meta">{sub}</ul><p class="st{" on" if a["on"] else ""}">{e(a["state"])}</p></article>'''


def game_card(g, cat):
    small, l1, l2, c, t, img, pos, dark = THUMB[g['id']]
    ver = f'<li>{e(g["ver"])}</li>' if g['ver'] else ''
    st = (f'<a class="st on" href="{g["links"][0][1]}" target="_blank" rel="noopener"><span class="sr">{e(g["name"])}</span> 바로 해 보기</a>'
          if g['links'] else '<p class="st">준비 중</p>')
    return f'''<article class="card" data-cat="{cat}" data-find><a class="hit" href="./games/#{g["id"]}">
<div class="th{" full" if dark else ""}" style="--c:{c};--t:{t}"><div class="tt"><small>{e(small)}</small><p>{e(l1)}</p><p class="ac">{e(l2)}</p></div><img class="pic" src="{G}{img}.webp" style="object-position:{pos}" alt="" loading="lazy" decoding="async"></div>
<h3>{e(g["one"])}</h3></a><ul class="meta">{ver}<li>최근 업데이트</li><li>{g["date"]}</li></ul>{st}</article>'''


def main_html(cats, log, stats):
    n, plays, ups = stats
    games = {g['id']: (g, c[0]) for c in cats for g in c[4]}
    assert set(games) == set(THUMB), ('THUMB에 없는 게임', set(games) ^ set(THUMB))
    cards = '\n'.join(game_card(*games[i]) for i in THUMB)
    tabs = ''.join(f'<button type="button" data-tab="{i}" aria-pressed="{"true" if i == "all" else "false"}">{e(t)}</button>' for i, t in TABS)
    news = [(d, g, t) for d, items in log for g, t in items][:14]
    tick = ''.join(f'<li><p><b>{e(g)}</b><span>{e(t)}</span></p><time>{d}</time></li>' for d, g, t in news)
    promise = [
     ('blurgul-screen-720.webp', '#3346C8', '#0E1746', '기기 내부 처리', '가능한 기능은 사용자의 기기 안에서 처리합니다.'),
     ('ipsi-home-420.webp', '#17808D', '#072C33', '불필요한 정보 수집 최소화', '서비스에 필요하지 않은 개인정보를 요구하지 않습니다.'),
     ('ansim-hub-720.webp', '#1E8F72', '#06291F', '사용자 중심의 정보 관리', '개인정보의 보관과 공유는 사용자가 직접 결정합니다.')]
    if not show.IPSI: promise[1] = ('ansim-backup-620.webp', '#17808D', '#072C33') + promise[1][3:]
    pv = ''.join(f'<li><div class="pv" style="--a:{a};--b:{b}">{phone(i)}<h3>{t}</h3></div><p>{d}</p></li>' for i, a, b, t, d in promise)
    apps = [a for a in APPS if show.IPSI or a['id'] != 'ipsi']
    games = f'''<section class="shelf" id="games" aria-labelledby="h-games"><div class="wrap">
<div class="sh"><h2 id="h-games">함께 노는 게임</h2><a href="./games/">모두보기</a></div>
<div class="tabrow" role="group" aria-label="게임 분야">{tabs}</div>
<div class="grid less">
{cards}
</div>
<button type="button" class="more">게임 더 보기</button>
</div></section>

''' if show.GAMES else ''
    ticker = f'''<section class="shelf ticker" id="updates" aria-labelledby="h-up">
<div class="wrap"><div class="sh"><h2 id="h-up">업데이트 소식</h2><a href="./games/#log">모두보기</a></div>
<ul class="gnum"><li><b>{n}</b>개발 중인 게임</li><li><b>{plays}</b>게임 속 놀이와 종목</li><li><b>{ups}</b>공개 업데이트 횟수</li></ul></div>
<div class="belt" tabindex="0" role="region" aria-labelledby="h-up"><ul>{tick}</ul></div>
</section>

''' if show.GAMES else ''
    return f'''<main id="main" class="home">
{hero(n)}
{quick()}

<section class="shelf" id="apps" aria-labelledby="h-apps"><div class="wrap">
<div class="sh"><h2 id="h-apps">직접 만든 앱</h2><a href="./support/#faq">출시 일정</a></div>
<div class="grid{" two" if len(apps) == 2 else ""}">
{chr(10).join(app_card(a) for a in apps)}
</div>
</div></section>

{games}<section class="promise" aria-labelledby="h-privacy">
<div class="wrap">
<div class="sh"><div><h2 id="h-privacy">당신의 정보는 당신의 것</h2><p>편리함을 위해 개인정보를 포기할 필요는 없습니다.</p></div></div>
<ul class="pvs">{pv}</ul>
<p class="fine">앱마다 처리 방식이 다를 수 있습니다. 자세한 내용은 <a href="./blurgul/privacy/">블굴</a>, <a href="./ansim/privacy/">안심정리</a> 개인정보처리방침에서 확인할 수 있습니다.</p>
<p class="mid"><a class="pill" href="./blurgul/">얼굴 가리기 전후 비교 보기 {svg('<path d="M12 5v14M5 12h14"/>', 24, 2)}</a></p>
</div>
</section>

{ticker}<section class="shelf who" id="about" aria-labelledby="h-about"><div class="wrap">
<div class="sh"><h2 id="h-about">필요해서 만들고, 쓸 만해지면 내놓습니다</h2></div>
<p class="intro">LAB 1150은 일상에서 마주하는 작은 불편함을 발견하고, 이를 해결하는 소프트웨어를 만드는 독립 개발 스튜디오입니다.</p>
<ul class="three" id="philosophy">
<li><h3>불편에서 출발합니다</h3><p>거창한 계획보다 일상과 일터에서 직접 겪은 불편을 먼저 봅니다.</p></li>
<li><h3>직접 써 보고 고칩니다</h3><p>만든 사람이 먼저 써 봅니다. 쓸 만하다고 느낄 때까지 다듬은 뒤에 내놓습니다.</p></li>
<li><h3>필요한 것만 담습니다</h3><p>기능도, 요구하는 정보도 꼭 필요한 만큼만. 앱이 할 수 없는 일은 할 수 있다고 말하지 않습니다.</p></li>
</ul>
<a class="first" href="./support/"><svg class="arcs" viewBox="0 0 1160 180" preserveAspectRatio="xMaxYMid slice" aria-hidden="true" fill="none"><g stroke-linecap="round"><path d="M1180 168C860 176 560 120 560 60S700-30 760-40" stroke="#4455D9" stroke-width="5"/><path d="M1180 150C900 150 640 110 640 50S740-30 800-40" stroke="#8FD8C1" stroke-width="2"/><path d="M1180 128C940 126 720 96 720 44S800-26 850-40" stroke="#7F8CF5" stroke-width="8"/><path d="M1180 104C980 100 810 80 810 36S880-26 920-40" stroke="#fff" stroke-width="1.5" opacity=".7"/></g></svg>
<h2>LAB 1150이 처음이라면</h2><p>자주 묻는 질문 보기 {CHEV}</p></a>
</div></section>
<a class="talk" href="./support/#contact" aria-label="문의하기">{svg('<path d="M4 5.5h11a2 2 0 0 1 2 2V13a2 2 0 0 1-2 2H9l-4 3.5V15H4a2 2 0 0 1-2-2V7.5a2 2 0 0 1 2-2z" fill="currentColor"/><path d="M19.5 9.5H20a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2h-.5v2.5L16.5 19H12" opacity=".55"/>')}</a>
</main>'''


def write(cats, log, stats):
    s = open('index.html', encoding='utf-8').read()
    a = s.index('<main'); b = s.index('</main>') + len('</main>')
    open('index.html', 'w', encoding='utf-8', newline='\n').write(s[:a] + main_html(cats, log, stats) + s[b:])
    print('index.html')
