# 홈페이지에 보일 것 고르기. 아래 두 줄을 True로 바꾸고 games.py → font.py → en.py 차례로 돌리면 다시 나타납니다.
# 숨겨도 게임 정보(games.py의 CATS, LOG)와 사진, 입시 나침반 페이지(/ipsi/) 자체는 그대로 있습니다.
import re

GAMES = False   # 게임: 메뉴, 홈 카드, /games/ 페이지, 업데이트 소식
IPSI = False    # 입시 나침반: 메뉴, 홈 카드, 고객 지원 질문 (주소를 아는 사람은 /ipsi/ 를 그대로 쓸 수 있음)

FIND = '<form class="find" role="search"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg><input type="search" placeholder="앱이나 게임 찾기" aria-label="앱이나 게임 찾기" autocomplete="off"><div class="hits" hidden></div></form>\n'
PAGES = ['index.html', '404.html', 'ansim/index.html', 'ansim/privacy/index.html', 'blurgul/index.html', 'blurgul/privacy/index.html', 'support/index.html']


def stub(home, lang, text):
    """숨긴 동안 /games/ 주소로 들어온 사람을 홈으로 보낸다"""
    return (f'<!DOCTYPE html>\n<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={home}"><title>LAB 1150</title></head>'
            f'<body><p><a href="{home}">{text}</a></p></body></html>\n')


def nav(root, cur):
    items = ([('#apps', 'apps', '소프트웨어'), ('games/', 'games', '게임')] if GAMES else [('blurgul/', 'blurgul', '블굴'), ('ansim/', 'ansim', '안심정리')])
    if IPSI: items.append(('ipsi/', 'ipsi', '입시 나침반'))
    items += [None, ('#about', 'about', '연구소 소개'), ('support/', 'support', '고객 지원')]
    out = ''.join('<i class="bar"></i>' if i is None else f'<a href="{root}{i[0]}" data-sec="{i[1]}"' + (' aria-current="page"' if i[1] == cur else '') + f'>{i[2]}</a>' for i in items)
    return f'<nav class="nav" id="nav" aria-label="주 메뉴">{out}</nav>'


def apply():
    for f in PAGES:
        h = open(f, encoding='utf-8').read()
        root = re.search(r'<a class="logo" href="([^"]*)"', h)[1]
        cur = f.split('/')[0] if f in ('blurgul/index.html', 'ansim/index.html', 'support/index.html') else ''
        h, n = re.subn(r'<nav class="nav".*?</nav>', lambda _: nav(root, cur), h, flags=re.S); assert n == 1, f
        if f == 'index.html':
            # 찾기 칸과 두 줄 머리말은 고를 것이 많을 때만
            h = re.sub(r'<form class="find".*?</form>\n', '', h, flags=re.S)
            h = re.sub(r'<header class="hd[^"]*">', '<header class="hd tall">' if GAMES else '<header class="hd">', h)
            if GAMES:
                i = h.index('</a>', h.index('<a class="logo"')) + 5; h = h[:i] + FIND + h[i:]
        if f == 'support/index.html':
            h = h.replace('<!--숨김 ', '').replace(' 숨김-->', '')
            if not IPSI:
                h, n = re.subn(r'<details><summary>입시 나침반.*?</details>', lambda m: f'<!--숨김 {m[0]} 숨김-->', h, flags=re.S); assert n == 2
        open(f, 'w', encoding='utf-8', newline='\n').write(h)
    s = open('sitemap.xml', encoding='utf-8').read()
    for on, us in ((IPSI, ['ipsi/']), (GAMES, ['games/', 'en/games/'])):
        for u in us:
            line = f'  <url><loc>https://lab1150.com/{u}</loc></url>\n'
            s = s.replace(line, '')
            if on: s = s.replace('</urlset>', line + '</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8', newline='\n').write(s)
    print('메뉴와 사이트 지도: 게임', '보임' if GAMES else '숨김', '· 입시 나침반', '보임' if IPSI else '숨김')
