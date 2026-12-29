# LAB 1150 홈페이지 생성기
# 사용: python3 build.py preview   → site/ (검색 제외 표시, /preview/ 에 올릴 용도)
#       python3 build.py final     → site/ (운영용)
# 새 앱은 아래 APPS 목록에 한 덩어리를 추가하고, 제품 페이지 함수를 하나 만들면 됩니다.
import html, json, os, shutil, sys, urllib.parse

MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'
OUT = os.environ.get('SITE_OUT', '/home/claude/renew/site')
SRC = os.environ.get('SITE_SRC', '/home/claude/renew/src')
BASE = 'https://lab1150.com'
EMAIL = 'contact@lab1150.com'
YEAR = 2026

# ---------------------------------------------------------------- 앱 데이터
APPS = [
    dict(
        id='blurgul', name='블굴', en='BLURGUL', color='garim',
        status='ready', status_text='출시 준비 중',
        slogan='얼굴은 블러, 영상은 그대로.',
        desc='블굴: 영상 얼굴 자동 모자이크. 영상과 사진 속 얼굴을 자동으로 찾고, 가리고 싶은 사람만 골라 자연스럽게 흐려 주는 앱입니다.',
        points=['영상·사진 속 얼굴 자동 탐지', '가릴 사람만 골라서 블러', '눈만 가리기, 사람별 모양·크기 조절', '원본 해상도·프레임 그대로 저장', '인터넷 연결 없이 휴대폰 안에서 처리', '회원가입·광고 없음'],
        note='안드로이드 · 스토어 출시 준비 중',
        icon='icon-blurgul',
    ),
    dict(
        id='ansim', name='안심정리', en='ANSIM', color='ansim',
        status='wip', status_text='개발 중',
        slogan='잊고 있던 개인정보까지, 안심할 수 있도록.',
        desc='휴대폰 속 사진에서 신분증·카드·계좌·택배 송장처럼 개인정보가 담긴 사진을 찾아 정리하고, 중요한 정보는 암호화한 지갑에 보관하는 앱입니다. 기간 지난 쿠폰·영수증과 중복 사진 정리도 함께 합니다.',
        points=['개인정보가 찍힌 사진 찾기', '한 번에 정리: 지갑으로·지우기·확인 필요', '쿠폰·영수증·택배 송장 정리', '중복 사진·파일 정리', '지문·PIN으로 여는 암호화 지갑', '인터넷 권한 없이 휴대폰 안에서만'],
        note='개발 중인 기능이며 출시 전에 바뀔 수 있습니다.',
        icon='icon-ansim',
    ),
]

# ---------------------------------------------------------------- 아이콘 (선 아이콘, 직접 그림)
ICON = {
    'check': '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="9" fill="currentColor" opacity=".14"/><path d="M6 10.4l2.6 2.5L14.2 7.4" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'arrow': '<svg viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10h12M11 5l5 5-5 5"/></svg>',
    'mail': '<svg viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="4.5" width="15" height="11" rx="2"/><path d="M3 5.5l7 5.5 7-5.5"/></svg>',
    'plus': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
    'shield': '<svg viewBox="0 0 20 20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2.5l6 2.2v4.6c0 3.8-2.6 6.6-6 8.2-3.4-1.6-6-4.4-6-8.2V4.7z"/><path d="M7.3 10l1.9 1.8 3.6-3.6"/></svg>',
    'info': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/><path d="M12 11v6M12 7.5v.01"/></svg>',
    'lr': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/></svg>',
    'menu': '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 8h16M4 16h16"/></svg>',
    # 사용 상황
    'u-rehab': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="5.5" r="2.5"/><path d="M14 8.5v8M14 11l-6 3M14 11l6-4M14 16.5l-4 7M14 16.5l4 7"/></svg>',
    'u-class': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><rect x="3.5" y="4.5" width="21" height="14" rx="2"/><path d="M9 23.5h10M14 18.5v5M8 10h8M8 13.5h5"/></svg>',
    'u-event': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M6 24V4.5M6 5h14l-3 4.5 3 4.5H6"/></svg>',
    'u-family': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><circle cx="10" cy="8" r="3"/><circle cx="19.5" cy="11" r="2.3"/><path d="M4 23c0-4 2.7-7 6-7s6 3 6 7M15.5 23c.3-3 1.8-5.3 4-5.3s3.7 2.3 4 5.3"/></svg>',
    'u-sns': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><rect x="3.5" y="5.5" width="21" height="17" rx="4"/><path d="M12 10.5v7l6-3.5z"/></svg>',
    'u-guard': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M14 3.5l8.5 3v6.3c0 5.3-3.6 9.2-8.5 11.7-4.9-2.5-8.5-6.4-8.5-11.7V6.5z"/><circle cx="14" cy="11.5" r="2.6"/><path d="M9.8 18.5c.8-2 2.3-3.2 4.2-3.2s3.4 1.2 4.2 3.2"/></svg>',
    # 안심정리 흐름
    'f-find': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><circle cx="12.5" cy="12.5" r="7"/><path d="M17.5 17.5l6 6"/></svg>',
    'f-check': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><rect x="4.5" y="5.5" width="19" height="17" rx="3"/><path d="M9.5 14l3 3 6-6"/></svg>',
    'f-tidy': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M3.5 8.5a2 2 0 012-2h5l2.5 2.5h9.5a2 2 0 012 2v10a2 2 0 01-2 2h-17a2 2 0 01-2-2z"/><path d="M10.5 15.5h7"/></svg>',
    'f-lock': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><rect x="5.5" y="12.5" width="17" height="11" rx="2.5"/><path d="M9.5 12.5V9a4.5 4.5 0 019 0v3.5M14 17v2.5"/></svg>',
    'f-ticket': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M4.5 9.5a2 2 0 012-2h15a2 2 0 012 2v2.5a2.5 2.5 0 000 5V19.5a2 2 0 01-2 2h-15a2 2 0 01-2-2V17a2.5 2.5 0 000-5z"/><path d="M11 8v13" stroke-dasharray="2 2"/></svg>',
    'f-box': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M4.5 9l9.5-4.5L23.5 9v10L14 23.5 4.5 19z"/><path d="M4.5 9L14 13.5 23.5 9M14 13.5v10"/></svg>',
    'f-copy': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><rect x="9.5" y="9.5" width="13" height="13" rx="2.5"/><path d="M18.5 9.5V7a2 2 0 00-2-2h-9.5a2 2 0 00-2 2v9.5a2 2 0 002 2h2.5"/></svg>',
    'f-backup': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M8 20.5a5 5 0 01-.6-10 6.5 6.5 0 0112.6 1.5 4.3 4.3 0 01.5 8.5z"/><path d="M14 18v-6M11.5 14.5L14 12l2.5 2.5"/></svg>',
    'f-wand': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M5 23l12-12M15 9l4 4M20 4v3M18.5 5.5h3M23.5 9.5v2M22.5 10.5h2M8.5 5v2M7.5 6h2"/></svg>',
    'f-check2': '<svg class="ico" viewBox="0 0 28 28" aria-hidden="true"><path d="M14 3.5l8.5 3v6.3c0 5.3-3.6 9.2-8.5 11.7-4.9-2.5-8.5-6.4-8.5-11.7V6.5z"/><path d="M10 14l3 3 5.5-5.5"/></svg>',
}

LOGO_SVG = '<svg viewBox="0 0 26 26" aria-hidden="true"><rect x="1" y="1" width="24" height="24" rx="7" fill="#17191D"/><rect x="7" y="7" width="5" height="12" rx="1.2" fill="#FAFAF8"/><rect x="14" y="14" width="5" height="5" rx="1.2" fill="#4455D9"/></svg>'

e = html.escape


def mailto(subject):
    return 'mailto:' + EMAIL + '?subject=' + urllib.parse.quote(subject)


def img(r, name, widths, sizes, alt, w, h, cls='', eager=False):
    srcset = ', '.join(f'{r}assets/img/{name}-{x}.webp {x}w' for x in widths)
    src = f'{r}assets/img/{name}-{widths[-1]}.webp'
    lazy = '' if eager else ' loading="lazy" decoding="async"'
    fp = ' fetchpriority="high"' if eager else ''
    c = f' class="{cls}"' if cls else ''
    return f'<img src="{src}" srcset="{srcset}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"{c}{lazy}{fp}>'


def icon_img(r, a, size=128, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<img src="{r}assets/img/{a["icon"]}-{size}.webp" srcset="{r}assets/img/{a["icon"]}-256.webp 2x" width="{size}" height="{size}" alt="{e(a["name"])} 앱 아이콘"{c} loading="lazy" decoding="async">'


def header(r, current=''):
    items = [('앱 소개', f'{r}#apps', 'apps'), ('개발 철학', f'{r}#philosophy', 'philosophy'),
             ('연구소 소개', f'{r}#about', 'about'), ('고객 지원', f'{r}support/', 'support')]
    links = ''.join(
        f'<a href="{href}" data-sec="{sec}"' + (' aria-current="page"' if current == sec else '') + f'>{t}</a>'
        for t, href, sec in items)
    return f'''<a class="skip" href="#main">본문 바로가기</a>
<header class="hd"><div class="wrap">
<a class="logo" href="{r}" aria-label="LAB 1150 홈">{LOGO_SVG}<span class="wm"><span>LAB</span><span class="n">1150</span></span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="메뉴 열기">{ICON['menu']}</button>
<nav class="nav" id="nav" aria-label="주 메뉴">{links}</nav>
</div></header>'''


def footer(r):
    return f'''<footer class="ft"><div class="wrap">
<div class="ft-grid">
<div><a class="logo" href="{r}" aria-label="LAB 1150 홈">{LOGO_SVG}<span class="wm"><span>LAB</span><span class="n">1150</span></span></a>
<p class="about-s">일상의 작은 불편을 해결하는 앱을 만드는 독립 개발 스튜디오입니다.</p></div>
<div><h2>앱</h2><ul><li><a href="{r}blurgul/">블굴</a></li><li><a href="{r}ansim/">안심정리</a></li></ul></div>
<div><h2>고객 지원</h2><ul><li><a href="{r}support/#faq">자주 묻는 질문</a></li><li><a href="{r}support/#contact">문의하기</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li></ul></div>
<div><h2>개인정보처리방침</h2><ul><li><a href="{r}blurgul/privacy/">블굴</a></li><li><a href="{r}ansim/privacy/">안심정리</a></li></ul></div>
</div>
<p class="biz">상호 랩일일오공(LAB1150) · 대표 심향섭 · 사업자등록번호 404-10-17323<br>주소 164 Hwajung-ro, Deogyang-gu, Goyang-si, Gyeonggi-do, Republic of Korea · 이메일 {EMAIL}</p>
<div class="bottom"><span>© {YEAR} LAB 1150. All rights reserved.</span><span>방문 기록 수집·광고 스크립트를 쓰지 않습니다.</span></div>
</div></footer>'''


def page(path, title, desc, body, current='', og='og-lab1150.jpg', jsonld=None, extra_head='', absolute=False):
    depth = path.count('/')
    r = '/' if absolute else ('../' * depth or './')
    url = BASE + '/' + (path[:-len('index.html')] if path.endswith('index.html') else path)
    if absolute:
        url = BASE + '/'
    robots = '<meta name="robots" content="noindex, nofollow">\n' if MODE == 'preview' else ''
    ld = ''
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>\n'
    doc = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="LAB 1150">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FAFAF8">
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{r}favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="preload" href="{r}assets/fonts/pretendard-subset.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/site.css">
{extra_head}{ld}</head>
<body>
{header(r, current)}
<main id="main">
{body(r)}
</main>
{footer(r)}
<script src="{r}assets/site.js" defer></script>
</body>
</html>
'''
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(doc)
    return url


# ---------------------------------------------------------------- 메인
def product_block(r, a):
    checks = ''.join(f'<li>{ICON["check"]}<span>{e(p)}</span></li>' for p in a['points'])
    chip = f'<span class="chip {a["status"]}">{e(a["status_text"])}</span>'
    if a['id'] == 'blurgul':
        media = f'''<div class="pair">
<figure>{img(r, 'blurgul-before', [420], '(max-width:900px) 42vw, 210px', '블굴 적용 전: 얼굴이 그대로 보이는 운동 영상 장면', 420, 741)}<figcaption>원본</figcaption></figure>
<figure>{img(r, 'blurgul-after', [420], '(max-width:900px) 42vw, 210px', '블굴 적용 후: 같은 장면에서 얼굴만 흐리게 가려진 모습', 420, 741)}<figcaption>블굴 적용</figcaption></figure>
</div>'''
    else:
        media = f'''{icon_img(r, a, 256, 'big-icon')}
<p class="soon">앱 화면은 출시에 맞춰 공개합니다.</p>'''
    return f'''<article class="product p-{a['id']} rv" aria-labelledby="t-{a['id']}">
<div>
<div class="pi">{icon_img(r, a, 128)}<div><span class="en">{a['en']}</span><span class="nm">{e(a['name'])}</span></div></div>
<h3 id="t-{a['id']}">{e(a['slogan'])}</h3>
<p class="desc">{e(a['desc'])}</p>
<ul class="checks">{checks}</ul>
<div class="actions"><a class="btn btn-dark" href="{r}{a['id']}/">{e(a['name'])} 자세히 보기 {ICON['arrow']}</a>{chip}</div>
<p class="note" style="margin-top:14px">{e(a['note'])}</p>
</div>
<div class="media">{media}</div>
</article>'''


def home(r):
    blurgul, ansim = APPS
    products = ''.join(product_block(r, a) for a in APPS)
    return f'''
<section class="hero" aria-labelledby="h-hero">
<div class="wrap home">
<div>
<span class="eyebrow">Independent Software Studio</span>
<h1 id="h-hero" class="home-h1">일상의 불편을 해결하는<br>작은 앱 연구소.</h1>
<p class="lead">필요한 기능은 더 편리하게.<br>소중한 개인정보는 더 안전하게.</p>
<div class="actions"><a class="btn btn-dark" href="#apps">앱 둘러보기 {ICON['arrow']}</a><a class="btn btn-line" href="#philosophy">개발 철학</a></div>
</div>
<div class="hero-visual">
<div class="phone">
<div class="scr">{img(r, 'blurgul-screen', [360, 720], '300px', '블굴 앱 실제 화면: 영상 속 사람의 얼굴이 흐리게 가려져 있습니다', 360, 733, eager=True)}</div>
</div>
<div class="floating f2">{icon_img(r, blurgul, 128)}<div><b>블굴</b><span>출시 준비 중</span></div></div>
<div class="floating f1">{icon_img(r, ansim, 128)}<div><b>안심정리</b><span>개발 중</span></div></div>
</div>
</div>
</section>

<section class="sec" id="apps" aria-labelledby="h-apps" style="padding-top:0">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Our Apps</span><h2 id="h-apps">작은 불편에서 시작된 앱들</h2>
<p class="lead">직접 겪은 불편을 하나씩 해결하는 앱을 만듭니다. 아직 출시 전인 앱은 상태를 그대로 표시합니다.</p></div>
{products}
<div class="product next rv"><div><h3>다음 앱</h3><p>지금 구상하고 있습니다. 준비되면 이곳에 먼저 소개합니다.</p></div><span class="chip">준비 중</span></div>
</div>
</section>

<section class="sec dark" aria-labelledby="h-privacy">
<div class="wrap">
<div class="sec-head rv" style="max-width:820px"><span class="eyebrow">Privacy First</span>
<h2 id="h-privacy" class="quote" style="font-size:var(--h1)">당신의 정보는<br>당신의 것.</h2>
<p class="lead" style="margin-top:24px">편리함을 위해 개인정보를 포기할 필요는 없습니다.</p></div>
<ol class="values rv">
<li><span class="no">01</span><h3>기기 내부 처리</h3><p>가능한 기능은 사용자의 기기 안에서 처리합니다.</p></li>
<li><span class="no">02</span><h3>불필요한 정보 수집 최소화</h3><p>서비스에 필요하지 않은 개인정보를 요구하지 않습니다.</p></li>
<li><span class="no">03</span><h3>사용자 중심의 정보 관리</h3><p>개인정보의 보관과 공유는 사용자가 직접 결정합니다.</p></li>
</ol>
<p class="fine">앱마다 처리 방식이 다를 수 있습니다. 자세한 내용은 <a href="{r}blurgul/privacy/">블굴</a>, <a href="{r}ansim/privacy/">안심정리</a> 개인정보처리방침에서 확인할 수 있습니다.</p>
</div>
</section>

<section class="sec" id="philosophy" aria-labelledby="h-ph">
<div class="wrap">
<span class="eyebrow">Our Philosophy</span>
<h2 id="h-ph" class="quote rv" style="margin-top:20px">필요해서 만들고,<br><em>쓸 만해지면 내놓습니다.</em></h2>
<div class="ph-grid">
<div class="rv"><span class="k">01</span><h3>불편에서 출발합니다</h3><p>거창한 계획보다 일상과 일터에서 직접 겪은 불편을 먼저 봅니다.</p></div>
<div class="rv"><span class="k">02</span><h3>직접 써 보고 고칩니다</h3><p>만든 사람이 먼저 써 봅니다. 쓸 만하다고 느낄 때까지 다듬은 뒤에 내놓습니다.</p></div>
<div class="rv"><span class="k">03</span><h3>필요한 것만 담습니다</h3><p>기능도, 요구하는 정보도 꼭 필요한 만큼만. 앱이 할 수 없는 일은 할 수 있다고 말하지 않습니다.</p></div>
</div>
</div>
</section>

<section class="sec" id="about" aria-labelledby="h-about" style="background:var(--white);border-top:1px solid var(--line);border-bottom:1px solid var(--line)">
<div class="wrap about">
<div class="rv"><span class="eyebrow">About</span><h2 id="h-about" style="font-size:var(--h2);margin-top:12px">LAB 1150</h2></div>
<div class="body rv">
<p>LAB 1150은 일상에서 마주하는 작은 불편함을 발견하고, 이를 해결하는 소프트웨어를 만드는 독립 개발 스튜디오입니다.</p>
<p>복잡한 기능보다 실질적인 편리함을, 불필요한 정보 수집보다 사용자의 프라이버시를 중요하게 생각합니다.</p>
<ul class="status" style="margin-top:24px" aria-label="지금 만들고 있는 앱">
<li><div><b>블굴</b><span class="t">영상 얼굴 자동 모자이크</span></div><span class="chip ready">출시 준비 중</span></li>
<li><div><b>안심정리</b><span class="t">개인정보 사진 정리 · 암호화 지갑</span></div><span class="chip wip">개발 중</span></li>
<li><div><b>다음 앱</b><span class="t">구상 중</span></div><span class="chip">준비 중</span></li>
</ul>
</div>
</div>
</section>

<section class="sec" aria-labelledby="h-sup">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Support</span><h2 id="h-sup">도움이 필요하신가요?</h2></div>
<div class="links rv">
<a class="link-card" href="{r}support/#faq"><b>자주 묻는 질문</b><span>출시 일정, 사용 방법, 개인정보 처리</span><span class="ar">보기 →</span></a>
<a class="link-card" href="{mailto('[LAB 1150] 앱 사용 문의')}"><b>앱 사용 문의</b><span>{EMAIL}</span><span class="ar">메일 쓰기 →</span></a>
<a class="link-card" href="{mailto('[LAB 1150] 오류·개선 의견')}"><b>오류·개선 의견</b><span>불편한 점을 알려 주세요</span><span class="ar">메일 쓰기 →</span></a>
<a class="link-card" href="{r}blurgul/privacy/"><b>개인정보처리방침</b><span>앱별 방침 확인</span><span class="ar">보기 →</span></a>
</div>
</div>
</section>'''


# ---------------------------------------------------------------- 블굴
def blurgul_page(r):
    a = APPS[0]
    uses = [('u-rehab', '재활운동·운동 지도 영상', '회원 얼굴은 가리고 동작은 그대로'),
            ('u-class', '교육·강의 영상', '수강생 얼굴이 나온 수업 기록'),
            ('u-event', '행사·모임 영상', '여러 사람이 함께 나온 현장'),
            ('u-family', '어린이·가족 영상', '아이와 가족의 얼굴 보호'),
            ('u-sns', '유튜브·SNS 콘텐츠', '올리기 전에 지나가는 사람까지'),
            ('u-guard', '타인 보호가 필요한 영상', '동의받지 못한 얼굴 가리기')]
    uses_html = ''.join(f'<li>{ICON[i]}<b>{t}</b><span>{s}</span></li>' for i, t, s in uses)
    return f'''
<section class="hero p-hero" aria-labelledby="h-g">
<div class="wrap">
<div>
<div class="app-id">{icon_img(r, a, 128)}<div><b>블굴</b> <span class="chip ready" style="margin-left:6px">{a['status_text']}</span></div></div>
<h1 id="h-g">영상 속 얼굴,<br>가리고 싶은 사람만 가리세요.</h1>
<p class="tagline" style="font-weight:700;color:#2F3DB0;margin-top:14px">블굴: 영상 얼굴 자동 모자이크</p>
<p class="lead">수업, 운동, 행사 영상 속 얼굴을 자동으로 찾고 원하는 사람의 얼굴만 골라 자연스럽게 흐려 줍니다. 사진도 됩니다.</p>
<div class="badges">
<span class="badge">{ICON['shield']}원본 해상도 그대로</span>
<span class="badge">{ICON['shield']}인터넷 권한 없음</span>
<span class="badge">{ICON['shield']}회원가입 없음</span>
<span class="badge">{ICON['shield']}광고 없음</span>
</div>
<p class="status-line">안드로이드 앱 · 스토어 출시를 준비하고 있습니다. 출시되면 이 페이지에서 안내합니다.</p>
</div>
<div class="hero-visual"><div class="phone"><div class="scr">{img(r, 'blurgul-screen', [360, 720], '300px', '블굴 앱 실제 화면: 영상 속 사람의 얼굴이 흐리게 가려져 있습니다', 360, 733, eager=True)}</div></div></div>
</div>
</section>

<section class="sec" aria-labelledby="h-cmp" style="background:var(--white);border-top:1px solid var(--line);border-bottom:1px solid var(--line)">
<div class="wrap compare-wrap">
<div class="rv"><span class="eyebrow">Before &amp; After</span><h2 id="h-cmp" style="font-size:var(--h2);margin-top:12px">얼굴만 가리고,<br>동작은 그대로.</h2>
<p class="lead" style="margin-top:16px">같은 장면을 좌우로 밀어 비교해 보세요. 운동 동작과 배경은 그대로 두고 얼굴 부분만 흐리게 처리합니다.</p>
<p class="compare-hint">마우스로 끌거나, 손가락으로 밀거나, 이미지를 선택한 뒤 ← → 키로 움직일 수 있습니다.</p></div>
<div class="compare rv" style="--pos:50%">
{img(r, 'blurgul-after', [420], '(max-width:820px) 90vw, 440px', '블굴 적용 후 장면', 420, 741)}
{img(r, 'blurgul-before', [420], '(max-width:820px) 90vw, 440px', '블굴 적용 전 원본 장면', 420, 741, cls='before')}
<span class="lab l" aria-hidden="true">원본</span><span class="lab r" aria-hidden="true">블굴 적용</span>
<span class="bar"></span><span class="knob">{ICON['lr']}</span>
<label class="sr" for="cmp">원본과 블굴 적용 비교 위치</label>
<input id="cmp" type="range" min="0" max="100" value="50" step="1">
</div>
</div>
</section>

<section class="sec" aria-labelledby="h-how">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">How It Works</span><h2 id="h-how">네 단계면 끝납니다</h2></div>
<ol class="steps" style="padding:0;margin:0;list-style:none">
<li class="step rv"><div><span class="no">STEP 01</span><h3>영상·사진 불러오기</h3><p>화면 위쪽의 ‘열기’를 누르고 영상 또는 사진을 고릅니다. 처음 쓰는 분을 위해 앱이 순서대로 안내해 줍니다.</p></div>
<figure class="step-media">{img(r, 'blurgul-open', [600, 1000], '(max-width:820px) 90vw, 520px', '블굴 앱 위쪽 메뉴: 꼼꼼하게, 열기, 저장 버튼', 600, 86)}</figure></li>
<li class="step rv"><div><span class="no">STEP 02</span><h3>얼굴 자동 탐지</h3><p>영상을 열면 얼굴을 찾아 사람별로 묶습니다. 끝나면 몇 명을 찾았는지 알려 줍니다.</p></div>
<figure class="step-media tall">{img(r, 'blurgul-found', [620], '(max-width:820px) 80vw, 400px', '얼굴 찾기 완료 화면: 6초, 2명을 찾았다는 안내와 얼굴이 가려진 영상', 620, 928)}</figure></li>
<li class="step rv"><div><span class="no">STEP 03</span><h3>가릴 얼굴 선택</h3><p>‘사람·설정’을 누르면 찾은 사람이 얼굴 사진과 함께 목록으로 나옵니다. 스위치로 사람마다 블러를 켜고 끄고, ‘선택한 사람을 제외하고 모두 블러’도 고를 수 있습니다. 각 사람이 영상의 어디에 나오는지 막대로 보여 주고, ‘⋯’를 누르면 그 사람만 얼굴에 꼭 맞게·눈만 가리기·크기를 바꿀 수 있습니다.</p></div>
<figure class="step-media">{img(r, 'blurgul-eyes', [600, 1000], '(max-width:820px) 90vw, 520px', '블굴 적용 예: 가운데 분은 블러에서 빼고, 양쪽 두 분은 눈만 가린 장면', 600, 393)}<figcaption>가운데 분만 빼고, 양쪽 두 분은 ‘눈만 가리기’로 처리한 예</figcaption></figure>
</li>
<li class="step rv"><div><span class="no">STEP 04</span><h3>영상 저장</h3><p>‘저장’을 누르면 얼굴이 가려진 새 영상이 휴대폰의 Movies/BLURGUL 폴더에, 사진은 Pictures/BLURGUL 폴더에 저장됩니다. 원본은 바뀌지 않고, 해상도와 프레임 수도 원본 그대로입니다.</p></div>
<figure class="step-media tall">{img(r, 'blurgul-after', [420], '(max-width:820px) 70vw, 340px', '저장된 결과 영상의 한 장면: 얼굴만 흐리게 가려짐', 420, 741)}</figure></li>
</ol>
</div>
</section>

<section class="sec" aria-labelledby="h-manual" style="background:var(--bg2)">
<div class="wrap step">
<div class="rv"><span class="eyebrow">Manual Touch-up</span><h2 id="h-manual" style="font-size:var(--h2);margin-top:12px">놓친 얼굴은<br>손으로 다듬습니다.</h2>
<p class="lead" style="margin-top:16px">‘칠하기’로 가릴 곳을 문지르고, ‘지우기’로 필요 없는 부분을 지웁니다. 두 손가락으로 벌리면 화면을 크게 확대할 수 있습니다.</p></div>
<figure class="step-media rv" style="background:var(--white)">{img(r, 'blurgul-tools', [600, 1000], '(max-width:820px) 90vw, 520px', '블굴 앱 아래쪽 도구: 이전, 재생, 다음, 단위, 배속, 원래 크기, 칠하기, 지우기, 흑채, 되돌리기, 다시 살리기, 사람·설정', 600, 258)}</figure>
</div>
</section>

<section class="sec" aria-labelledby="h-feat">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Features</span><h2 id="h-feat">이런 것도 됩니다</h2></div>
<ul class="uses rv">
<li>{ICON['u-sns']}<b>원본 해상도·프레임 그대로</b><span>저장 화질을 고르는 메뉴가 없습니다. 원본 크기와 프레임 수 그대로 저장합니다.</span></li>
<li>{ICON['u-family']}<b>사진도 가능</b><span>사진 속 얼굴도 같은 방식으로 찾아서 가립니다.</span></li>
<li>{ICON['u-guard']}<b>눈만 가리기</b><span>표정은 살리고 눈만 띠로 가릴 수 있습니다.</span></li>
<li>{ICON['u-rehab']}<b>사람별 모양·크기</b><span>손이 얼굴 가까이 있으면 그 사람만 ‘얼굴에 꼭 맞게’로 바꿔 손동작을 살립니다.</span></li>
<li>{ICON['u-rehab']}<b>옆모습·뒤돌아서도 따라가기</b><span>얼굴이 안 보이는 동안에는 몸 자세로 머리 자리를 짐작해 블러가 계속 따라갑니다. 옆모습은 머리 크기에 맞춰 블러를 넓힙니다.</span></li>
<li>{ICON['u-class']}<b>클로즈업도 확실하게</b><span>얼굴이 화면을 가득 채우면 블러도 그만큼 세게 넣습니다.</span></li>
<li>{ICON['u-event']}<b>자동차 번호판 (시험 기능)</b><span>켜면 번호판도 찾아 가립니다. 아직 시험 중이라 결과를 꼭 확인해 주세요.</span></li>
</ul>
<figure class="step-media rv" style="margin-top:28px;max-width:640px">{img(r, 'blurgul-photo', [600, 1000], '(max-width:820px) 90vw, 600px', '사진에 블굴을 적용한 예: 음료를 마시는 아이와 뒤쪽 사람들의 얼굴이 흐리게 가려짐', 600, 523)}<figcaption>사진에 적용한 예: 아이 얼굴과 뒤쪽 사람들 얼굴까지 가렸습니다.</figcaption></figure>
</div>
</section>

<section class="sec" aria-labelledby="h-use">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Use Cases</span><h2 id="h-use">이런 영상에 씁니다</h2></div>
<ul class="uses rv">{uses_html}</ul>
</div>
</section>

<section class="sec" aria-labelledby="h-note" style="padding-top:0">
<div class="wrap">
<h2 id="h-note" class="sr">사용 전 꼭 확인해 주세요</h2>
<div class="notice rv">{ICON['info']}<div><b>자동 얼굴 찾기는 모든 얼굴을 완벽하게 찾지 못할 수 있습니다.</b>
<p>올리기 전에 결과 영상을 꼭 직접 확인해 주세요. 사람이 많거나 움직임이 큰 영상은 자동 찾기 뒤에 수동(칠하기)으로 보완하는 것을 권장합니다.</p></div></div>
</div>
</section>

<section class="sec dark" aria-labelledby="h-gp">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Privacy</span><h2 id="h-gp">영상은 휴대폰 밖으로<br>나가지 않습니다.</h2></div>
<ol class="values rv">
<li><span class="no">01</span><h3>인터넷 권한 없음</h3><p>앱에 인터넷 접속 권한이 없어 기기 밖으로 정보를 보낼 수 없습니다.</p></li>
<li><span class="no">02</span><h3>얼굴 정보는 잠시만</h3><p>얼굴 위치와 특징값은 블러를 넣는 데에만 쓰고, 앱을 닫거나 다른 파일을 열면 사라집니다.</p></li>
<li><span class="no">03</span><h3>가입·광고·통계 없음</h3><p>회원 가입, 광고, 이용 통계 수집 기능이 없습니다.</p></li>
</ol>
<p class="fine">자세한 내용은 <a href="{r}blurgul/privacy/">블굴 개인정보처리방침</a>에 있습니다.</p>
</div>
</section>

<section class="sec" aria-labelledby="h-gcta">
<div class="wrap" style="text-align:center">
<h2 id="h-gcta" style="font-size:var(--h2)" class="rv">출시 소식이 궁금하신가요?</h2>
<p class="lead rv" style="margin:16px auto 0;max-width:30em">출시되면 이 페이지에 바로 안내합니다. 궁금한 점은 메일로 물어봐 주세요.</p>
<div class="rv" style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:24px">
<a class="btn btn-brand" href="{mailto('[블굴] 문의')}">{ICON['mail']} 메일로 문의하기</a>
<a class="btn btn-line" href="{r}support/">자주 묻는 질문</a></div>
</div>
</section>'''


# ---------------------------------------------------------------- 안심정리
def ansim_page(r):
    a = APPS[1]
    return f'''
<section class="hero p-hero" aria-labelledby="h-a">
<div class="wrap">
<div>
<div class="app-id">{icon_img(r, a, 128)}<div><b>안심정리</b> <span class="chip wip" style="margin-left:6px">{a['status_text']}</span></div></div>
<h1 id="h-a">당신의 스마트폰,<br>개인정보는 안전한가요?</h1>
<p class="lead">잊고 있던 신분증 사진부터 통장 사본, 비밀번호 메모, 택배 송장까지. 스마트폰 속 개인정보를 찾아 정리하고, 꼭 필요한 정보는 암호화한 지갑에 보관하세요.</p>
<div class="badges">
<span class="badge">{ICON['shield']}인터넷 권한 없음</span>
<span class="badge">{ICON['shield']}휴대폰 안에서만 처리</span>
<span class="badge">{ICON['shield']}지문·PIN 잠금</span>
<span class="badge">{ICON['shield']}회원가입·광고 없음</span>
</div>
<p class="status-line">지금 개발하고 있는 앱입니다. 보안과 안정성을 다듬고 있으며, 출시일은 아직 정해지지 않았습니다.</p>
</div>
<div class="hero-visual"><div class="phone"><div class="scr">{img(r, 'ansim-hub', [360, 720], '300px', '안심정리 개발 버전 화면: 사진 검사, 한 번에 정리, 쿠폰·영수증, 중복 사진·파일, 휴지통에서 되살리기 메뉴', 360, 727, eager=True)}</div></div></div>
</div>
</section>

<section class="sec" aria-labelledby="h-flow" style="background:var(--bg2)">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">How It Works</span><h2 id="h-flow">찾고, 고르고, 안전하게.</h2>
<p class="lead">개발 버전에 들어 있는 기능을 기준으로 설명합니다. 출시 전에 바뀔 수 있습니다.</p></div>
<ol class="flow rv" style="padding:0;margin:0">
<li>{ICON['f-find']}<span class="k">01 찾기</span><b>사진 검사</b><p>사진 속 글자를 휴대폰 안에서 읽어 신분증·카드·계좌번호·비밀번호 메모·증명서·택배 송장이 찍힌 사진을 찾고, 종류별로 나눠 보여 줍니다.</p></li>
<li>{ICON['f-check']}<span class="k">02 고르기</span><b>직접 확인</b><p>사진을 눌러 크게 보고 여러 장을 한 번에 고릅니다. 잘못 찾은 사진은 ‘그대로 두기’로 빼면 다음 검사부터 나오지 않습니다.</p></li>
<li>{ICON['f-tidy']}<span class="k">03 정리</span><b>한 번에 정리</b><p>중요한 사진은 지갑으로, 필요 없는 사진은 휴지통으로, 헷갈리는 사진은 직접 고르도록 세 가지로 나눠 줍니다.</p></li>
<li>{ICON['f-lock']}<span class="k">04 보관</span><b>안심 지갑</b><p>번호·메모·사진·서류를 암호화해 보관합니다. 지갑 저장이 확인된 뒤에만 갤러리 원본을 지우도록 묻습니다.</p></li>
</ol>
</div>
</section>

<section class="sec" aria-labelledby="h-feat">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Features</span><h2 id="h-feat">정리할 것은 개인정보만이 아닙니다</h2></div>
<ul class="uses rv">
<li>{ICON['f-ticket']}<b>쿠폰·영수증 정리</b><span>곧 만료·기간 지남·유효기간 확인 필요·오래된 영수증으로 나누고, 쿠폰 만료 3일 전에 알려 줍니다. 경비·병원 서류는 지우기를 권하지 않습니다.</span></li>
<li>{ICON['f-box']}<b>택배 송장 찾기</b><span>이름·주소·전화번호가 찍힌 송장 사진을 따로 모아, 받은 택배라면 지우도록 안내합니다.</span></li>
<li>{ICON['f-copy']}<b>중복 사진·파일 정리</b><span>똑같은 사진·영상, 비슷한 연속 사진, 용량 큰 파일을 찾아 공간을 정리합니다.</span></li>
<li>{ICON['f-backup']}<b>지갑 백업</b><span>지갑 내용을 백업 비밀번호로 암호화한 파일 하나로 만들고, 만든 뒤 다시 열어 확인합니다. 앱을 지우기 전에 옮기도록 안내합니다.</span></li>
<li>{ICON['f-wand']}<b>되살리기</b><span>안심정리로 지운 사진은 휴지통에서 30일 동안 되살릴 수 있습니다.</span></li>
<li>{ICON['f-check2']}<b>보안 상태 점검</b><span>내 휴대폰에서 암호화·잠금·검사 규칙이 제대로 동작하는지 앱이 스스로 점검한 결과를 보여 줍니다.</span></li>
</ul>
<div class="notice green rv" style="margin-top:28px">{ICON['info']}<div><b>찾은 결과는 꼭 직접 확인해 주세요.</b>
<p>사진 속 글자 모양을 보고 판단하므로 모든 개인정보를 찾아내지는 못하고, 날짜나 번호를 잘못 읽을 수도 있습니다. 삼성 보안 폴더로 옮기고 싶다면 안심정리가 사진을 한 앨범에 모아 주고, 실제 이동은 갤럭시 갤러리에서 직접 합니다.</p></div></div>
</div>
</section>

<section class="sec" aria-labelledby="h-det" style="background:var(--bg2)">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Detection</span><h2 id="h-det">이런 사진을 찾습니다</h2>
<div class="tags">
<span>주민등록증</span><span>운전면허증</span><span>여권</span><span>외국인등록증</span><span>주민등록번호</span><span>카드번호</span><span>보안카드</span><span>계좌번호·통장 사본</span><span>비밀번호 메모</span><span>주민등록등본·가족관계 서류</span><span>보험·병원 서류</span><span>쿠폰</span><span>영수증</span><span>택배 송장</span>
</div></div>
</div>
</section>

<section class="sec" aria-labelledby="h-wal">
<div class="wrap step">
<div class="rv"><span class="eyebrow">Wallet</span><h2 id="h-wal" style="font-size:var(--h2);margin-top:12px">필요할 땐 바로,<br>안 쓸 땐 단단하게.</h2>
<p class="lead" style="margin-top:16px">지문 한 번으로 열고, 앱을 나가거나 화면이 꺼지면 바로 잠깁니다. 지갑 안에서 사진과 서류를 미리 보고 크게 볼 수 있고, 여러 항목을 골라 한 번에 지울 수 있습니다.</p>
<ul class="checks" style="margin-top:20px">
<li>{ICON['check']}휴대폰 보안 칩의 열쇠로 암호화</li>
<li>{ICON['check']}화면 캡처·녹화 차단</li>
<li>{ICON['check']}비밀번호를 여러 번 틀려도 자동 삭제하지 않음</li>
<li>{ICON['check']}다른 앱으로 내보낼 때는 보호가 풀린다는 안내</li>
</ul></div>
<figure class="step-media tall rv">{img(r, 'ansim-backup', [360, 620], '(max-width:820px) 80vw, 340px', '안심정리 개발 버전의 백업 관리 화면: 백업 만들기 3단계 안내', 360, 727)}<figcaption>백업 관리 화면 (개발 버전)</figcaption></figure>
</div>
</section>

<section class="sec dark" aria-labelledby="h-ap">
<div class="wrap">
<div class="sec-head rv"><span class="eyebrow">Privacy</span><h2 id="h-ap">찾는 일도, 보관하는 일도<br>휴대폰 안에서.</h2></div>
<ol class="values rv">
<li><span class="no">01</span><h3>인터넷 권한 없음</h3><p>앱에 인터넷 접속 권한이 없어 사진과 정보를 기기 밖으로 보낼 수 없습니다. 글자 인식도 휴대폰 안에서 합니다.</p></li>
<li><span class="no">02</span><h3>원문은 남기지 않음</h3><p>사진에서 읽은 글자는 저장하지 않고, 다시 검사할 때 쓰는 기록도 ‘찾은 종류’만 암호화해 둡니다.</p></li>
<li><span class="no">03</span><h3>결정은 사용자가</h3><p>무엇을 지우고 무엇을 남길지는 사용자가 정합니다. 지우기 전에 항상 확인을 묻습니다.</p></li>
</ol>
<p class="fine">자세한 내용은 <a href="{r}ansim/privacy/">안심정리 개인정보처리방침(개발 버전 기준)</a>에 있습니다.</p>
</div>
</section>

<section class="sec" aria-labelledby="h-acta">
<div class="wrap" style="text-align:center">
<h2 id="h-acta" style="font-size:var(--h2)" class="rv">출시되면 알려 드릴게요</h2>
<p class="lead rv" style="margin:16px auto 0;max-width:30em">출시 일정이 정해지면 이 페이지에 먼저 안내합니다.</p>
<div class="rv" style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:24px">
<a class="btn btn-dark" href="{mailto('[안심정리] 문의')}">{ICON['mail']} 메일로 문의하기</a>
<a class="btn btn-line" href="{r}support/">고객 지원</a></div>
</div>
</section>'''


# ---------------------------------------------------------------- 고객 지원
FAQ = [
    ('블굴은 어디서 받을 수 있나요?', '지금은 스토어 출시를 준비하고 있습니다. 출시되면 <a href="{r}blurgul/">블굴 페이지</a>에 바로 안내합니다.'),
    ('블굴은 영상을 서버로 보내나요?', '아니요. 블굴에는 인터넷 접속 권한이 없어 영상과 얼굴 정보를 기기 밖으로 보낼 수 없습니다. 자세한 내용은 <a href="{r}blurgul/privacy/">블굴 개인정보처리방침</a>에 있습니다.'),
    ('영상 속 얼굴을 모두 찾아 주나요?', '자동 얼굴 찾기는 모든 얼굴을 완벽하게 찾지 못할 수 있습니다. 사람이 많거나 움직임이 큰 영상은 자동 찾기 뒤에 칠하기로 보완하고, 올리기 전에 결과를 꼭 직접 확인해 주세요.'),
    ('어떤 휴대폰에서 쓸 수 있나요?', '블굴은 안드로이드 8.0 이상에서 쓸 수 있도록 만들고 있습니다. 아이폰 버전은 아직 없습니다.'),
    ('저장한 영상은 어디에 있나요?', '영상은 Movies/BLURGUL, 사진은 Pictures/BLURGUL 폴더에 새 파일로 저장됩니다. 원본은 바뀌지 않습니다.'),
    ('안심정리는 언제 나오나요?', '지금 개발하고 있으며 출시일은 아직 정해지지 않았습니다. 정해지면 <a href="{r}ansim/">안심정리 페이지</a>에 안내합니다.'),
    ('오류를 발견했어요.', f'어떤 휴대폰에서 어떤 상황에 생겼는지 적어 <a href="{mailto("[LAB 1150] 오류 신고")}">{EMAIL}</a>로 보내 주세요. 화면 사진이 있으면 원인을 찾는 데 큰 도움이 됩니다.'),
]


def support_page(r):
    faq = ''.join(
        f'<details><summary>{e(q)}{ICON["plus"]}</summary><div class="a"><p>{a.format(r=r)}</p></div></details>'
        for q, a in FAQ)
    return f'''
<section class="sec" style="padding-bottom:clamp(40px,6vw,72px)" aria-labelledby="h-s">
<div class="wrap"><span class="eyebrow">Support</span><h1 id="h-s" style="font-size:clamp(34px,5vw,60px);margin-top:16px">고객 지원</h1>
<p class="lead" style="margin-top:16px;max-width:32em">LAB 1150 앱에 대해 궁금한 점, 불편한 점을 알려 주세요.</p></div>
</section>
<section style="padding-bottom:clamp(64px,9vw,120px)" aria-labelledby="faq">
<div class="wrap"><h2 id="faq" style="font-size:clamp(26px,3vw,34px);margin-bottom:24px">자주 묻는 질문</h2><div class="faq">{faq}</div></div>
</section>
<section class="sec" style="background:var(--white);border-top:1px solid var(--line)" aria-labelledby="contact">
<div class="wrap">
<h2 id="contact" style="font-size:clamp(26px,3vw,34px);margin-bottom:24px">문의하기</h2>
<div class="links">
<a class="link-card" href="{mailto('[LAB 1150] 앱 사용 문의')}"><b>앱 사용 문의</b><span>사용 방법이 궁금할 때</span><span class="ar">메일 쓰기 →</span></a>
<a class="link-card" href="{mailto('[LAB 1150] 오류·개선 의견')}"><b>오류·개선 의견</b><span>오류 신고, 있었으면 하는 기능</span><span class="ar">메일 쓰기 →</span></a>
<a class="link-card" href="{r}blurgul/"><b>블굴 지원</b><span>사용 방법과 주의할 점</span><span class="ar">보기 →</span></a>
<a class="link-card" href="{r}ansim/"><b>안심정리 지원</b><span>개발 상태와 기능 안내</span><span class="ar">보기 →</span></a>
</div>
<p style="margin-top:28px;color:var(--mute)">이메일: <a href="mailto:{EMAIL}" style="color:var(--ink);font-weight:700">{EMAIL}</a></p>
<p style="margin-top:8px;color:var(--mute)">개인정보처리방침: <a href="{r}blurgul/privacy/" style="color:var(--ink)">블굴</a> · <a href="{r}ansim/privacy/" style="color:var(--ink)">안심정리</a></p>
</div>
</section>'''


# ---------------------------------------------------------------- 개인정보처리방침
def policy_blocks():
    s = open('/home/claude/lab1150-site/privacy.html', encoding='utf-8').read()
    ko0 = s.index('<div class="policy" id="pol-ko"')
    en0 = s.index('<div class="policy" id="pol-en"')
    # 영어 블록 끝 = 그 뒤 첫 번째 '</div>' 다음 (방침 블록 안에는 div가 없음)
    en1 = s.index('</div>', en0) + len('</div>')
    ko1 = s.index('</div>', ko0) + len('</div>')
    ko, en = s[ko0:ko1], s[en0:en1]
    # 글 내용은 그대로 두고, 제목 단계만 h1 다음에 맞게 h2로 바꿈
    ko, en = [x.replace('<h3>', '<h2>').replace('</h3>', '</h2>') for x in (ko, en)]
    assert '<div' not in ko[5:] and '<div' not in en[5:]
    return ko, en


BLURGUL_POLICY_KO = """
<p class="date">시행일: 2026-12-15 · 이 앱의 이전 이름은 '가림(Garim)'입니다.</p>
<p>LAB 1150(이하 "운영자")은 블굴(BLURGUL) 앱(이하 "앱")을 제공합니다. 앱은 이용자의 개인정보를 수집하지 않으며, 모든 처리를 이용자의 기기 안에서만 합니다.</p>
<h2>1. 수집하는 개인정보</h2>
<p>앱은 개인정보를 수집하거나 외부로 전송하지 않습니다. 앱에는 인터넷 접속 권한과 네트워크 상태 권한이 없어, 기기 밖으로 정보를 보낼 수 없습니다. 회원 가입, 광고, 이용 통계 수집 기능이 없습니다.</p>
<h2>2. 영상·사진의 처리</h2>
<ul><li>이용자가 직접 고른 영상과 사진만 열며, 처리는 모두 기기 안에서 이루어집니다.</li>
<li>원본 영상과 사진은 바뀌지 않습니다. 결과는 새 파일로 저장됩니다.</li></ul>
<h2>3. 얼굴 찾기·따라가기·같은 사람 묶기</h2>
<ul><li>얼굴 찾기: 기기 안의 얼굴 찾기 모델(YuNet)로 얼굴의 위치와 눈·코·입의 대략적 위치를 계산합니다.</li>
<li>따라가기: 얼굴이 잠시 안 보이는 동안에는 앞 화면과 비교하거나, 기기 안의 자세 인식 모델(Google MediaPipe Pose Landmarker)로 코·눈·귀의 위치를 계산해 머리 위치를 추정합니다. 옆모습일 때는 이 위치로 블러 크기를 맞춥니다. 자세 정보도 기기 메모리에서만 쓰고 저장하거나 전송하지 않습니다.</li>
<li>같은 사람 묶기: 기기 안의 얼굴 비교 모델(SFace)로 얼굴 특징값(숫자 목록)을 계산해, 같은 사람의 장면을 한 사람으로 묶습니다.</li>
<li>얼굴 위치, 특징값, 사람 목록에 보이는 작은 얼굴 사진, 이용자가 붙인 이름은 기기 메모리에만 잠시 있으며 파일로 저장하지 않습니다. 앱을 닫거나 다른 파일을 열면 사라집니다.</li>
<li>이 정보는 특정인이 누구인지 확인하는 데 쓰이지 않으며, 운영자를 포함한 누구에게도 전송되지 않습니다.</li></ul>
<h2>4. 자동차 번호판 찾기 (선택, 시험 기능)</h2>
<p>이용자가 켠 경우에만 기기 안의 번호판 찾기 모델(LPD-YuNet)로 번호판 위치를 찾아 가립니다. 번호판의 글자를 읽지 않으며, 위치 정보도 저장하거나 전송하지 않습니다.</p>
<h2>5. 임시 파일</h2>
<p>영상을 저장할 때 앱 전용 임시 공간에 결과 파일을 만든 뒤 갤러리로 옮기고 바로 지웁니다. 저장 중 오류가 나면 임시 파일이 남을 수 있으며, 다음 저장 때 또는 앱을 삭제할 때 지워집니다. 사진은 임시 파일 없이 바로 저장합니다.</p>
<h2>6. 결과물 저장 위치</h2>
<ul><li>영상: 기기의 Movies/BLURGUL 폴더</li><li>사진: 기기의 Pictures/BLURGUL 폴더</li></ul>
<h2>7. 사진·영상 정보(메타데이터)</h2>
<ul><li>사진: 화면의 그림만으로 새 JPG 파일을 만들기 때문에, 원본의 촬영 위치(GPS)나 촬영 기기 등 EXIF 정보가 결과 사진에 담기지 않습니다.</li>
<li>영상: 앱이 위치나 기기 정보를 일부러 넣지는 않지만, 영상 변환 과정에서 원본 영상의 일부 정보(예: 촬영 위치)가 남을 수 있습니다. 공유 전에 확인이 필요한 경우 갤러리의 '세부 정보'에서 확인해 주세요.</li></ul>
<h2>8. 기기 접근 권한</h2>
<p>앱은 사진·동영상 전체를 보는 권한을 요청하지 않습니다. 영상을 저장할 때 진행률을 보여 주기 위해 알림 권한만 묻고, 거절해도 저장할 수 있습니다. 영상과 사진은 이용자가 시스템 선택 화면에서 고른 것만 엽니다.</p>
<h2>9. 앱 안에 남는 정보</h2>
<p>찾는 방식(꼼꼼하게·빠르게), 번호판 찾기 켜짐 여부, 사용 안내 진행 단계 같은 설정값만 기기 안에 저장합니다. 이 설정값은 클라우드 백업에 포함되지 않습니다. 앱이 비정상 종료되면 오류 내용이 앱 전용 공간에 기록되며, 자동으로 전송되지 않고 이용자가 직접 복사해 보낼 때에만 운영자에게 전달됩니다. 앱을 삭제하면 모두 지워집니다.</p>
<h2>10. 제3자 제공 및 처리 위탁</h2>
<p>운영자는 개인정보를 수집하지 않으므로 제3자에게 제공하거나 처리를 위탁하지 않습니다.</p>
<h2>11. 아동</h2>
<p>앱은 아동을 대상으로 만들어지지 않았으며, 아동을 포함한 누구의 개인정보도 수집하지 않습니다.</p>
<h2>12. 영상에 나온 다른 사람</h2>
<p>영상·사진에 나온 사람의 초상과 개인정보를 보호할 책임은 촬영하고 게시하는 이용자에게 있습니다. 자동 찾기와 검수 기능은 모든 얼굴이나 번호판을 찾지 못할 수 있으므로, 게시하기 전에 결과를 직접 확인해야 합니다.</p>
<h2>13. 방침의 변경</h2>
<p>이 방침이 바뀌면 이 페이지에 새 내용과 시행일을 올립니다. 앱이 정보를 수집하게 되는 변경이 있을 때에는 앱 업데이트 전에 알립니다.</p>
<h2>14. 문의</h2>
<p>LAB 1150 · contact@lab1150.com</p>
"""

BLURGUL_POLICY_EN = """
<p class="date">Effective date: 2026-12-15 · This app was previously named Garim.</p>
<p>LAB 1150 ("we") provides the BLURGUL app (the "app"). The app collects no personal data and does all processing on your device.</p>
<h2>1. Data we collect</h2>
<p>None. The app has no internet or network-state permission, so it cannot send information off your device. There are no accounts, ads or usage analytics.</p>
<h2>2. Videos and photos</h2>
<p>Only the files you pick are opened, and they are processed on your device. Originals are not changed; results are saved as new files.</p>
<h2>3. Face detection, tracking and grouping</h2>
<p>An on-device model (YuNet) calculates the position of each face and the approximate positions of the eyes, nose and mouth. While a face is briefly not visible, its head position is estimated by comparing with earlier frames or with an on-device pose model (Google MediaPipe Pose Landmarker) that locates the nose, eyes and ears; for side views, these positions are also used to set the blur size. Pose data is used in memory only and is never stored or sent. An on-device model (SFace) computes numeric face features to group scenes of the same person. Positions, features, the small face images in the people list and any names you type stay in memory only, are not written to files, and disappear when you close the app or open another file. They are not used to identify anyone and are never sent to us or anyone else.</p>
<h2>4. Licence plate finding (optional, beta)</h2>
<p>Only when you turn it on, an on-device model (LPD-YuNet) locates plates to blur them. Plate text is not read, and plate positions are not stored or sent.</p>
<h2>5. Temporary files</h2>
<p>When saving a video, the app creates the result in its private temporary space, moves it to your gallery, and then immediately deletes the temporary file. If saving fails, a temporary file may remain until the next save or until you uninstall the app. Photos are saved directly.</p>
<h2>6. Where results are saved</h2>
<p>Videos: Movies/BLURGUL. Photos: Pictures/BLURGUL.</p>
<h2>7. Metadata</h2>
<p>Photos are re-created from pixels, so EXIF data such as GPS location and camera model is not included in the result. For videos, the app does not add location or device data, but some information from the original video (for example, the recording location) may remain after conversion. Check the file details in your gallery if needed before sharing.</p>
<h2>8. Permissions</h2>
<p>The app does not request access to your photo library. It asks only for notification permission, to show progress while a video is saving; you can decline and still save. It opens only files you pick in the system picker.</p>
<h2>9. Data kept in the app</h2>
<p>Only settings (search mode, plate finding on/off, guide progress) are kept on the device and excluded from cloud backup. If the app crashes, error details are written to its private storage and sent to us only if you copy and send them. Everything is deleted when you uninstall the app.</p>
<h2>10. Third parties and outsourced processing</h2>
<p>We collect no personal data, so we do not provide it to third parties or outsource its processing to anyone.</p>
<h2>11. Children</h2>
<p>The app is not directed at children and collects no personal data from anyone.</p>
<h2>12. Other people in your media</h2>
<p>As the person who films and posts, you are responsible for protecting the likeness and personal data of the people in your videos and photos. Automatic finding and the review feature can miss faces or plates, so check the result before posting.</p>
<h2>13. Changes</h2>
<p>If this policy changes, we will post the new version and effective date here, and notify you before any update that would collect data.</p>
<h2>14. Contact</h2>
<p>LAB 1150 · contact@lab1150.com</p>
"""


def blurgul_privacy(r):
    return f'''
<section class="sec"><div class="wrap doc">
<p class="crumbs"><a href="{r}">LAB 1150</a> / <a href="{r}blurgul/">블굴</a> / 개인정보처리방침</p>
<h1>개인정보처리방침 · 블굴(BLURGUL)</h1>
<div class="tabs" role="tablist" aria-label="언어"><button id="tab-ko" role="tab" type="button" aria-selected="true" aria-controls="pol-ko">한국어</button><button id="tab-en" role="tab" type="button" aria-selected="false" aria-controls="pol-en" tabindex="-1">English</button></div>
<div class="policy" id="pol-ko" role="tabpanel" aria-labelledby="tab-ko">{BLURGUL_POLICY_KO}</div>
<div class="policy" id="pol-en" role="tabpanel" aria-labelledby="tab-en" lang="en" hidden>{BLURGUL_POLICY_EN}</div>
</div></section>'''


def redirect_page(path, to):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>블굴 페이지로 이동합니다</title>
<link rel="canonical" href="{BASE}{to}"><meta http-equiv="refresh" content="0; url={to}"><meta name="robots" content="noindex">
</head><body style="font-family:sans-serif;padding:40px"><p>이 앱의 이름이 블굴(BLURGUL)로 바뀌었습니다. <a href="{to}">새 페이지로 이동</a></p></body></html>
''')


def ansim_privacy(r):
    return f'''
<section class="sec"><div class="wrap doc">
<p class="crumbs"><a href="{r}">LAB 1150</a> / <a href="{r}ansim/">안심정리</a> / 개인정보처리방침</p>
<h1>개인정보처리방침 · 안심정리</h1>
<div class="policy">
<p><b>안심정리는 아직 출시 전입니다.</b> 아래 내용은 출시 준비 버전(0.5.1)을 기준으로 하며, 출시 전에 바뀌면 이 페이지를 고칩니다.</p>
<h2>1. 수집하는 정보</h2><p>안심정리는 이용자의 개인정보를 회사 서버로 수집하거나 전송하지 않습니다. 앱에는 인터넷 연결 권한이 없습니다.</p><h2>2. 기기 안에서 처리하는 정보</h2><p>사진 속 글자 읽기, 개인정보·쿠폰·영수증·택배 송장 분류, 중복 사진 비교, 영상 줄이기는 모두 이용자의 휴대폰 안에서만 이루어집니다. 사진에서 읽은 글자 원문은 저장하지 않습니다. 영수증의 날짜·금액과 쿠폰의 유효기간만 남깁니다.</p><h2>3. 기기에 저장하는 정보</h2><ul><li>안심 지갑: 이용자가 넣은 번호·메모·사진·서류. 휴대폰 보안 칩의 열쇠로 암호화해 저장합니다.</li><li>검사 기록: 다시 검사할 때 빠르게 하기 위해 사진 번호, 찾은 종류(예: 주민등록번호), 영수증의 날짜·금액을 저장하며, 이 기록도 암호화합니다.</li><li>영수증함: 이용자가 정한 분류와 고친 금액을 암호화해 저장합니다.</li><li>넘기며 정리: 사진 번호와 남김·버림 표시를 앱 전용 공간에 저장합니다.</li><li>쿠폰 알림: 사진 번호와 유효기간, 사용 여부를 앱 전용 공간에 저장합니다.</li><li>중복 정리 기록: 같은 사진을 다시 비교하지 않도록 파일의 지문값(해시)과 크기를 저장합니다.</li><li>영상 줄이기 기록: 이어서 하고 되돌릴 수 있도록 줄인 영상의 번호·이름·크기를 앱 전용 공간에 저장합니다. 줄인 영상은 갤러리에 새 파일로 저장되고, 원본은 이용자가 확인한 뒤에만 지웁니다.</li></ul><h2>4. 사용하는 권한</h2><ul><li>사진·동영상 읽기: 검사와 정리</li><li>사진 위치 정보 읽기: 중복 사진을 원본 그대로 비교하고, 줄인 영상에 촬영 위치를 그대로 남기기</li><li>알림: 검사와 영상 줄이기 진행 상황, 쿠폰 만료 알림(개수만 표시)</li><li>지문: 지갑 열기</li><li>부팅 후 실행: 쿠폰 알림 예약과 임시 파일 정리</li></ul><h2>5. 외부로 나가는 경우</h2><p>이용자가 [보내기]로 다른 앱에 전달하거나, 백업 파일을 만들어 다른 곳에 저장한 경우에만 기기 밖으로 나갑니다. 다른 앱으로 내보낸 파일은 안심정리의 암호화 보호를 받지 않으며, 그 앱에 저장된 사본은 안심정리가 지울 수 없습니다. 백업 파일은 이용자가 정한 백업 비밀번호로 암호화됩니다.</p><h2>6. 보관 기간과 삭제</h2><p>정보는 이용자가 지우거나 앱을 삭제할 때까지 이용자의 휴대폰에만 남습니다. 앱을 삭제하면 지갑과 기록이 모두 지워지며 되살릴 수 없습니다. 클라우드 자동 백업은 사용하지 않습니다.</p><h2>7. 광고·통계</h2><p>광고, 이용 통계 수집, 원격 로그 기능이 없습니다.</p><h2>8. 문의</h2><p>LAB 1150 · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
</div></section>'''


def notfound(r):
    return f'''
<section class="sec"><div class="wrap" style="text-align:center">
<p class="eyebrow">404</p><h1 style="font-size:clamp(32px,5vw,56px);margin-top:16px">페이지를 찾을 수 없습니다.</h1>
<p class="lead" style="margin-top:16px">주소가 바뀌었거나 없는 페이지입니다.</p>
<div style="margin-top:32px;display:flex;gap:12px;justify-content:center;flex-wrap:wrap"><a class="btn btn-dark" href="/">홈으로</a><a class="btn btn-line" href="/support/">고객 지원</a></div>
</div></section>'''


# ---------------------------------------------------------------- 만들기
def build():
    if os.path.isdir(OUT):
        for n in os.listdir(OUT):
            if n == 'assets':
                continue
            p = os.path.join(OUT, n)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(f'{OUT}/assets', exist_ok=True)
    shutil.copy(f'{SRC}/site.css', f'{OUT}/assets/site.css')
    shutil.copy(f'{SRC}/site.js', f'{OUT}/assets/site.js')

    org = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'LAB 1150', 'url': BASE + '/',
           'email': EMAIL, 'logo': BASE + '/apple-touch-icon.png',
           'description': '일상의 불편을 해결하는 앱을 만드는 독립 개발 스튜디오'}
    urls = []
    urls.append(page('index.html', 'LAB 1150 · 일상의 불편을 해결하는 작은 앱 연구소',
                     '개인정보 보호를 먼저 생각하는 독립 개발 스튜디오 LAB 1150. 영상 얼굴 자동 모자이크 앱 블굴, 개인정보 사진 정리 앱 안심정리를 만듭니다.',
                     home, og='og-lab1150.jpg', jsonld=org))
    sw = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': '블굴 (BLURGUL)',
          'alternateName': '블굴: 영상 얼굴 자동 모자이크',
          'operatingSystem': 'Android', 'applicationCategory': 'MultimediaApplication',
          'description': '영상과 사진 속 얼굴을 자동으로 찾아 원하는 사람만 흐리게 가리는 앱. 원본 해상도 그대로, 인터넷 권한 없이 휴대폰 안에서 처리합니다.',
          'url': BASE + '/blurgul/', 'publisher': {'@type': 'Organization', 'name': 'LAB 1150'}}
    urls.append(page('blurgul/index.html', '블굴: 영상 얼굴 자동 모자이크 | LAB 1150',
                     '동영상·사진 얼굴 블러·모자이크 앱 블굴. 영상 속 얼굴을 자동으로 찾고 가리고 싶은 사람만 골라 가립니다. 원본 해상도 그대로, 인터넷 권한 없음, 회원가입·광고 없음. 출시 준비 중.',
                     blurgul_page, og='og-blurgul.jpg', jsonld=sw))
    urls.append(page('blurgul/privacy/index.html', '블굴: 영상 얼굴 자동 모자이크 — 개인정보처리방침 | LAB 1150',
                     '블굴: 영상 얼굴 자동 모자이크 앱의 개인정보처리방침. 앱은 인터넷 권한이 없고 모든 처리를 기기 안에서 합니다.',
                     blurgul_privacy, og='og-blurgul.jpg'))
    for old, new in (('garim/index.html', '/blurgul/'), ('garim/privacy/index.html', '/blurgul/privacy/'),
                     ('bluron/privacy/index.html', '/blurgul/privacy/')):
        redirect_page(old, new)
    urls.append(page('ansim/index.html', '안심정리 · 개인정보 사진 정리 앱 (개발 중) | LAB 1150',
                     '휴대폰 속 신분증·카드·계좌·택배 송장 사진을 찾아 정리하고, 지문으로 여는 암호화 지갑에 보관하는 앱. 쿠폰·영수증·중복 사진 정리까지. 인터넷 권한 없음. 현재 개발 중입니다.',
                     ansim_page, og='og-ansim.jpg'))
    urls.append(page('ansim/privacy/index.html', '안심정리 개인정보처리방침 | LAB 1150',
                     '안심정리 앱의 개인정보처리방침(개발 버전 기준). 인터넷 권한이 없고 사진 검사와 보관을 휴대폰 안에서만 합니다.', ansim_privacy, og='og-ansim.jpg'))
    urls.append(page('support/index.html', '고객 지원 · 자주 묻는 질문 | LAB 1150',
                     'LAB 1150 앱 자주 묻는 질문과 문의 방법. 블굴, 안심정리 사용 문의와 오류·개선 의견을 받습니다.',
                     support_page, current='support'))
    page('404.html', '페이지를 찾을 수 없습니다 | LAB 1150', '요청한 페이지를 찾을 수 없습니다.', notfound, absolute=True)

    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    open(f'{OUT}/sitemap.xml', 'w').write(sm)
    open(f'{OUT}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nDisallow: /preview/\nDisallow: /lab/\nSitemap: {BASE}/sitemap.xml\n')
    print('built', MODE, len(urls), 'pages')


if __name__ == '__main__':
    build()
