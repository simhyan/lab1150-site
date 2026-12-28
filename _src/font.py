# 글꼴 다시 만들기: 사이트에 실제로 쓰인 글자만 남긴 Pretendard (가변 굵기).
# 저장소 맨 위에서 `python _src/font.py <PretendardVariable.woff2 경로>`
# 원본은 npm의 pretendard 1.3.9 (dist/web/variable/woff2/PretendardVariable.woff2). 페이지 글을 고친 뒤에 돌립니다.
import glob, os, re, subprocess, sys, tempfile

src = sys.argv[1]
text = set()
for f in glob.glob('**/*.html', recursive=True) + ['assets/site.js']:
    if f.replace('\\', '/').startswith(('_src/', 'ipsi/')): continue  # ipsi는 이 글꼴을 쓰지 않음
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    text |= set(s)
text |= set(' 0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.,:;!?·—–-_()[]{}/\\@#%&*+=<>"\'‘’“”…→←%')
text -= set('\r\n\t')
t = os.path.join(tempfile.mkdtemp(), 'chars.txt')
open(t, 'w', encoding='utf-8').write(''.join(sorted(text)))
out = 'assets/fonts/pretendard-subset.woff2'
subprocess.run([sys.executable, '-m', 'fontTools.subset', src, f'--text-file={t}', '--flavor=woff2',
                '--layout-features=kern,liga,tnum,pnum,calt', f'--output-file={out}'], check=True)
print('font', os.path.getsize(out), 'bytes,', len(text), 'chars')
