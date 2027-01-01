"""무위리햅(/MUWI/)만 검색에 나오게 한다. 저장소 맨 위에서: python -X utf8 _src/hide.py
앱을 다시 검색에 나오게 하려면 HIDE = False 로 바꾸고 다시 실행한 뒤, sitemap.xml 에 앱 주소를 되살린다.
games.py, en.py 로 페이지를 다시 만든 뒤에는 꼭 한 번 더 실행할 것."""
import pathlib, re
HIDE = True
TAG = '<meta name="robots" content="noindex" data-hide>'
n = 0
for p in pathlib.Path('.').rglob('*.html'):
    if p.parts[0] in ('.git', '_src', 'MUWI'):
        continue
    s = p.read_bytes().decode('utf-8')
    t = re.sub(re.escape(TAG) + r'\r?\n?', '', s)
    if HIDE and not re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', t, re.I):
        t, k = re.subn(r'(<meta charset=[^>]+>)(\r?\n?)', lambda m: m[1] + (m[2] or '\n') + TAG + (m[2] or '\n'), t, count=1, flags=re.I)
        if not k:
            print('못 넣음:', p)
    if t != s:
        p.write_bytes(t.encode('utf-8')); n += 1
if HIDE:
    s = pathlib.Path('sitemap.xml').read_bytes().decode('utf-8')
    s = re.sub(r'[ \t]*<url><loc>(?!https://lab1150\.com/MUWI/)[^<]*</loc>.*?</url>\r?\n?', '', s, flags=re.S)
    pathlib.Path('sitemap.xml').write_bytes(s.encode('utf-8'))
print('바꾼 페이지', n)
