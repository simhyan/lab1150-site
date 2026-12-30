# 영어판 만들기: 한글 페이지를 읽어 글만 영어로 바꾼 /en/ 페이지를 씁니다.
# 저장소 맨 위에서 `python -X utf8 _src/en.py`. 한글 페이지를 고친 뒤에 꼭 다시 돌립니다.
# 번역은 _src/en.json ({"한글": "English"}). 아직 번역이 없는 글이 있으면 그 글을 보여 주고 아무것도 쓰지 않습니다.
# <1> </1> 은 문장 안의 태그(굵은 글씨, 링크) 차례입니다.
import json, os, posixpath
import re
import show
INL={'b','strong','em','br','a','i','code','small','span','sup','kbd','mark','u','wbr'}
KO=re.compile('[가-힣]')
ATTR=re.compile(r'\b(alt|aria-label|title|content|placeholder|aria-valuetext|data-label|label)="([^"]*[가-힣][^"]*)"')
TOK=re.compile(r'(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>|<[^>]+>)',re.S)
name=lambda t:(re.match(r'</?([a-zA-Z0-9]+)',t) or [None,''])[1].lower()
def segs(html):
    """[(시작 토큰, 끝 토큰)] : 글 한 덩어리"""
    T=TOK.split(html);out=[];run=[]
    def flush():
        nonlocal run
        r=run;run=[]
        # 앞뒤에서, 짝이 이 덩어리 안에 없거나 덩어리 전체를 감싼 태그만 떼어 낸다
        while r:
            M={};st=[]
            for i in r:
                if i%2 and name(T[i]) not in('br','wbr'):
                    if T[i].startswith('</'):
                        if st:j=st.pop();M[i]=j;M[j]=i
                    else:st.append(i)
            f,l=r[0],r[-1]
            if f%2==0 and not T[f].strip() or f%2 and (f not in M):r=r[1:]
            elif l%2==0 and not T[l].strip() or l%2 and (l not in M):r=r[:-1]
            elif f%2 and M[f]==l:r=r[1:-1]
            else:break
        if not r or not any(KO.search(T[i]) for i in r if i%2==0):return
        # 뒤에 짝 없는 태그가 가운데 있으면 거기서 자른다(단추 안의 단추처럼 서로 다른 칸)
        st=[];bad=None
        for i in r:
            if i%2 and name(T[i]) not in('br','wbr'):
                if T[i].startswith('</'):
                    if not st:bad=i;break
                    st.pop()
                else:st.append(i)
        if bad is None and st:bad=st[0]
        if bad is not None:
            k=r.index(bad)
            for part in(r[:k],r[k+1:]):
                run=part;flush()
            return
        # 칸 모양(span)끼리 글 없이 붙어 있으면 따로 뽑는다
        out.append((r[0],r[-1]))
    for i,t in enumerate(T):
        if i%2 and name(t) not in INL:flush()
        else:run.append(i)
    flush();out.sort();return T,out
def key(T,a,b):
    tags=[];s='';st=[]
    for i in range(a,b+1):
        if i%2==0:s+=T[i]
        elif name(T[i])=='br':tags.append(T[i]);s+='<br>'
        elif T[i].startswith('</'):k=st.pop();s+=f'</{k}>'
        else:tags.append(T[i]);k=len([x for x in tags if name(x)!='br']);st.append(k);s+=f'<{k}>'
    return re.sub(r'\s+',' ',s).strip(),tags

def ldk(t):
    import json
    m=re.match(r'<script type="application/ld\+json">(.*)</script>',t,re.S)
    if not m:return None,[]
    o=json.loads(m[1]);L=[]
    def w(x):
        if isinstance(x,dict):
            for v in x.values():w(v)
        elif isinstance(x,list):
            for v in x:w(v)
        elif isinstance(x,str) and KO.search(x):L.append(x)
    w(o);return o,L

PAGES = ['index.html', 'games/index.html', 'blurgul/index.html', 'ansim/index.html', 'support/index.html', 'blurgul/privacy/index.html', 'ansim/privacy/index.html']
if not show.GAMES: PAGES.remove('games/index.html')
SITE = 'https://lab1150.com'
DIRS = {'/' + p[:-10] for p in PAGES}
EN = json.load(open('_src/en.json', encoding='utf-8'))
missing = []
# 게임과 입시 나침반 화면 글은 한국어뿐이라 영어 페이지에서 먼저 알려 준다
NOTICE = {'games/index.html': 'This page is in English, but the games themselves are in Korean.'}

def en(k):
    if k not in EN: missing.append(k); return k
    return EN[k]

def put(k, tags):
    """번역문의 <1> </1> <br> 을 원래 태그로 되돌린다"""
    real = [t for t in tags if name(t) != 'br']
    if not tags and '<' not in en(k): return en(k)
    s = en(k)
    want = sorted(x for x in re.findall(r'</?\d+>', k)); got = sorted(re.findall(r'</?\d+>', s))
    assert want == got, ('태그가 다름', k, s)
    s = re.sub(r'<(\d+)>', lambda m: real[int(m[1]) - 1], s)
    return re.sub(r'</(\d+)>', lambda m: f'</{name(real[int(m[1]) - 1])}>', s)

def link(tag, page):
    base = '/' + posixpath.dirname(page)
    def one(u):
        if re.match(r'^(#|[a-z]+:|//|data:)', u): return u
        path, sep, h = u.partition('#'); path = path.partition('?')
        p = posixpath.normpath(posixpath.join(base, path[0])) if path[0] else base
        p = p.replace('//', '/')
        if path[0].endswith('/') and not p.endswith('/'): p += '/'
        if p in DIRS: p = '/en' + p
        return p + path[1] + path[2] + sep + h
    tag = re.sub(r'\b(href|src)="([^"]*)"', lambda m: f'{m[1]}="{one(m[2])}"', tag)
    return re.sub(r'\bsrcset="([^"]*)"', lambda m: 'srcset="' + ', '.join(' '.join([one(x.split()[0])] + x.split()[1:]) for x in m[1].split(',')) + '"', tag)

def fresh(h):
    """전에 넣은 언어 단추와 검색용 표시를 뺀 한글 페이지"""
    h = re.sub(r'<link rel="alternate" hreflang="[^>]*>\n?', '', h)
    return re.sub(r'<a class="lang"[^>]*>[^<]*</a>', '', h)

def dress(h, page, lang):
    d = '/' + page[:-10]
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{u}">\n' for l, u in (('ko', d), ('en', '/en' + d), ('x-default', d)))
    h, n = re.subn(r'(<link rel="canonical"[^>]*>\n)', lambda m: m[1] + alt, h); assert n == 1, page
    b = f'<a class="lang" href="/en{d}" lang="en" hreflang="en">English</a>' if lang == 'ko' else f'<a class="lang" href="{d}" lang="ko" hreflang="ko">한국어</a>'
    h, n = re.subn(r'(<button class="menu-btn")', lambda m: b + m[1], h); assert n == 1, page
    return h

def english(h, page):
    keep = {}
    def hide(m): keep['ko'] = m[0]; return '<div data-keep></div>'
    h = re.sub(r'<div class="policy" id="pol-ko".*?(?=<div class="policy" id="pol-en")', hide, h, flags=re.S)
    T, S = segs(h)
    for a, b in S:
        k, tags = key(T, a, b); s = put(k, tags)
        lead = re.match(r'\s*', T[a])[0] if a % 2 == 0 else ''; tail = re.search(r'\s*$', T[b])[0] if b % 2 == 0 else ''
        for i in range(a, b + 1): T[i] = ''
        T[a] = lead + s + tail
    h = ''.join(T); T = TOK.split(h)
    for i in range(1, len(T), 2):
        t = T[i]
        if t.startswith('<script type="application/ld+json"'):
            o, L = ldk(t)
            def w(x):
                if isinstance(x, dict): return {k: w(v) for k, v in x.items()}
                if isinstance(x, list): return [w(v) for v in x]
                return en(x) if isinstance(x, str) and KO.search(x) else x
            o = w(o)
            if isinstance(o.get('url'), str) and o['url'].replace(SITE, '') in DIRS: o['url'] = o['url'].replace(SITE, SITE + '/en')
            if 'inLanguage' in o: o['inLanguage'] = 'en'
            T[i] = '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'
        elif t.startswith('<script') and '</script>' in t:
            m = re.match(r'<script[^>]*>', t); T[i] = link(m[0], page) + t[m.end():]
        elif not t.startswith(('<svg', '<style', '<!--')):
            T[i] = link(ATTR.sub(lambda m: f'{m[1]}="{en(m[2])}"', t), page)
    h = ''.join(T)
    h = h.replace('<html lang="ko"', '<html lang="en"').replace('content="ko_KR"', 'content="en_US"')
    d = '/' + page[:-10]
    for a in ('<link rel="canonical" href="', '<meta property="og:url" content="'): h = h.replace(a + SITE + d + '"', a + SITE + '/en' + d + '"')
    if page in NOTICE: h, n = re.subn(r'(</h1>)', lambda m: m[1] + f'\n<p class="note" style="margin-top:14px">{NOTICE[page]}</p>', h, count=1); assert n == 1
    if keep:   # 처리방침은 영어 칸을 먼저 연다
        h = h.replace('<div data-keep></div>', keep['ko'].replace('aria-labelledby="tab-ko"', 'aria-labelledby="tab-ko" lang="ko" hidden', 1))
        h = h.replace('aria-labelledby="tab-en" lang="en" hidden', 'aria-labelledby="tab-en" lang="en"')
        h = h.replace('aria-selected="true" aria-controls="pol-ko"', 'aria-selected="false" aria-controls="pol-ko" tabindex="-1"').replace('aria-selected="false" aria-controls="pol-en" tabindex="-1"', 'aria-selected="true" aria-controls="pol-en"')
    return h

if __name__ == '__main__':
    W = {}
    for p in PAGES:
        h = fresh(open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n'))
        W['en/' + p] = dress(english(h, p), p, 'en'); W[p] = dress(h, p, 'ko')
    W = {p: re.sub(r'<!--숨김 .*? 숨김-->', '', h, flags=re.S) if p.startswith('en/') else h for p, h in W.items()}
    if missing:
        print('번역이 없는 글', len(set(missing)));print('\n'.join(dict.fromkeys(missing)));raise SystemExit(1)
    for p, h in W.items():
        if p.startswith('en/'):
            x = re.sub(r'<div class="policy" id="pol-ko".*?(?=<div class="policy" id="pol-en")|<!--.*?-->|>한국어<', '', h, flags=re.S)
            assert not KO.search(x), ('한글이 남음', p, re.findall('.{0,40}[가-힣]+.{0,40}', x)[:5])
            os.makedirs(posixpath.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8', newline='\n').write(h)
    print('영어 페이지', len(PAGES), '번역', len(EN))
