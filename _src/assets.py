# 공유 이미지·파비콘·글꼴 줄이기 (build.py 다음에 실행)
import glob, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont

OUT = '/home/claude/renew/site'
PT = '/home/claude/renew/pt/package/dist/public/static'
IMG = f'{OUT}/assets/img'
os.makedirs(f'{OUT}/assets/og', exist_ok=True)
os.makedirs(f'{OUT}/assets/fonts', exist_ok=True)

F = lambda w, s: ImageFont.truetype(f'{PT}/Pretendard-{w}.otf', s)
INK, MUTE, BG, DARK, BRAND, GREEN = '#17191D', '#646975', '#FAFAF8', '#111318', '#4455D9', '#19856A'


def rr(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.paste(im.convert('RGBA'), (0, 0), m); return o


def logo(d, x, y, s, light=False):
    k = s / 26
    d.rounded_rectangle((x + 1 * k, y + 1 * k, x + 25 * k, y + 25 * k), 7 * k, fill='#FAFAF8' if light else INK)
    d.rounded_rectangle((x + 7 * k, y + 7 * k, x + 12 * k, y + 19 * k), 1.2 * k, fill=INK if light else '#FAFAF8')
    d.rounded_rectangle((x + 14 * k, y + 14 * k, x + 19 * k, y + 19 * k), 1.2 * k, fill=BRAND)


# LAB 1150
im = Image.new('RGB', (1200, 630), DARK); d = ImageDraw.Draw(im)
logo(d, 80, 76, 52, light=True)
x = 148
for part in ('LAB', '1150'):
    for ch in part:
        d.text((x, 80), ch, font=F('ExtraBold', 40), fill='#F4F5F7'); x += d.textlength(ch, font=F('ExtraBold', 40)) - 1.5
    x += 7
d.text((80, 250), '일상의 불편을 해결하는', font=F('ExtraBold', 72), fill='#F4F5F7')
d.text((80, 345), '작은 앱 연구소.', font=F('ExtraBold', 72), fill='#F4F5F7')
d.text((80, 480), '필요한 기능은 더 편리하게. 소중한 개인정보는 더 안전하게.', font=F('Medium', 30), fill='#A7ACB8')
im.save(f'{OUT}/assets/og/og-lab1150.jpg', quality=88)

# 블굴
im = Image.new('RGB', (1200, 630), '#EEF0FC'); d = ImageDraw.Draw(im)
ic = Image.open('/home/claude/renew/icon-blurgul-512.png').convert('RGBA').resize((96, 96), Image.LANCZOS)
im.paste(rr(ic, 24), (80, 80), rr(ic, 24))
d.text((196, 92), '블굴', font=F('ExtraBold', 44), fill=INK)
d.text((196, 146), 'BLURGUL · LAB 1150', font=F('Bold', 22), fill=MUTE)
d.text((80, 260), '영상 얼굴', font=F('ExtraBold', 62), fill=INK)
d.text((80, 340), '자동 모자이크.', font=F('ExtraBold', 62), fill=INK)
d.text((80, 430), '가리고 싶은 사람만, 원본 화질 그대로.', font=F('Bold', 30), fill=INK)
d.text((80, 530), '인터넷 권한 없음 · 회원가입 없음 · 광고 없음', font=F('SemiBold', 26), fill='#2F3DB0')
for i, n in enumerate(('blurgul-before-420', 'blurgul-after-420')):
    p = Image.open(f'{IMG}/{n}.webp').convert('RGB'); p = p.resize((230, int(p.height * 230 / p.width)), Image.LANCZOS).crop((0, 20, 230, 470))
    im.paste(rr(p, 22), (700 + i * 250, 90), rr(p, 22))
im.save(f'{OUT}/assets/og/og-blurgul.jpg', quality=88)

# 안심정리
im = Image.new('RGB', (1200, 630), '#E8F4F0'); d = ImageDraw.Draw(im)
ic = Image.open('/home/claude/renew/icon-ansim-512.png').convert('RGBA').resize((260, 260), Image.LANCZOS)
im.paste(rr(ic, 64), (840, 185), rr(ic, 64))
d.text((80, 92), '안심정리', font=F('ExtraBold', 44), fill=INK)
d.text((80, 150), 'ANSIM · LAB 1150 · 개발 중', font=F('Bold', 22), fill='#2D5E52')
d.text((80, 270), '당신의 스마트폰,', font=F('ExtraBold', 62), fill=INK)
d.text((80, 350), '개인정보는 안전한가요?', font=F('ExtraBold', 62), fill=INK)
d.text((80, 480), '휴대폰 속 개인정보 사진을 찾아 정리하도록 돕는 앱', font=F('Medium', 28), fill='#2D5E52')
im.save(f'{OUT}/assets/og/og-ansim.jpg', quality=88)

# 파비콘
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 26 26"><rect x="1" y="1" width="24" height="24" rx="7" fill="#17191D"/><rect x="7" y="7" width="5" height="12" rx="1.2" fill="#FAFAF8"/><rect x="14" y="14" width="5" height="5" rx="1.2" fill="#4455D9"/></svg>'
open(f'{OUT}/favicon.svg', 'w').write(svg)
for size, name, pad in ((32, 'favicon-32.png', False), (180, 'apple-touch-icon.png', True)):
    S = size * 4
    im = Image.new('RGBA', (S, S), (250, 250, 248, 255) if pad else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if pad:
        logo(d, S * 0.15, S * 0.15, S * 0.7)
    else:
        logo(d, -S / 26, -S / 26, S * 28 / 26)
    im.resize((size, size), Image.LANCZOS).save(f'{OUT}/{name}')

# 글꼴: 사이트에 실제로 쓰인 글자만 남긴 Pretendard (가변 굵기)
text = set()
for f in glob.glob(f'{OUT}/**/*.html', recursive=True) + [f'{OUT}/assets/site.js']:
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    text |= set(s)
text |= set(' 0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.,:;!?·—–-_()[]{}/\\@#%&*+=<>"\'‘’“”…→←%')
open('/tmp/chars.txt', 'w', encoding='utf-8').write(''.join(sorted(text)))
src = '/home/claude/renew/pt/package/dist/web/variable/woff2/PretendardVariable.woff2'
subprocess.run(['python3', '-m', 'fontTools.subset', src, '--text-file=/tmp/chars.txt', '--flavor=woff2',
                '--layout-features=kern,liga,tnum,pnum,calt', f'--output-file={OUT}/assets/fonts/pretendard-subset.woff2'], check=True)
open(f'{OUT}/assets/fonts/LICENSE-Pretendard.txt', 'w').write(
    'Pretendard (c) 2021 Kil Hyung-jin, with Reserved Font Name Pretendard.\n'
    'Licensed under the SIL Open Font License, Version 1.1. https://openfontlicense.org\n'
    'This copy is a subset containing only the characters used on lab1150.com.\n')
print('font', os.path.getsize(f'{OUT}/assets/fonts/pretendard-subset.woff2'), 'bytes,', len(text), 'chars')
