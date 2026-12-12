# 홈페이지용 이미지 만들기 (실제 앱 화면·실제 촬영 사진만 사용)
import os
from PIL import Image, ImageFilter, ImageDraw, ImageFont

OUT = '/home/claude/renew/site/assets/img'
os.makedirs(OUT, exist_ok=True)
UP = '/mnt/user-data/uploads'


def save(img, name, widths, q=82):
    img = img.convert('RGB')
    res = []
    for w in widths:
        h = round(img.height * w / img.width)
        im = img.resize((w, h), Image.LANCZOS) if w != img.width else img
        fn = f'{name}-{w}.webp'
        im.save(f'{OUT}/{fn}', 'WEBP', quality=q, method=6)
        res.append((fn, w, h))
    print(name, res)


# 1) 가림 앱 실제 화면 (상태 표시줄·아래 막대 잘라냄)
s = Image.open('/home/claude/store/full_2.0.png').convert('RGB')
screen = s.crop((0, 92, 1080, 2340 - 70))
save(screen, 'garim-screen', [360, 720])

# 2) 얼굴 찾기 완료 화면, 칠하기·지우기 화면
save(Image.open('/home/claude/lab1150-site/img/app-found.jpg'), 'garim-found', [620])
save(Image.open('/home/claude/lab1150-site/img/app-erase.jpg'), 'garim-erase', [620])

# 3) 전후 비교 (같은 장면, 같은 자르기)
# 같은 순간의 원본/결과 한 쌍 (기존 홈페이지 사진)
save(Image.open('/home/claude/lab1150-site/img/before.jpg'), 'garim-before', [420])
save(Image.open('/home/claude/lab1150-site/img/after.jpg'), 'garim-after', [420])

# 4) 사람 고르기 화면 (다른 분 얼굴은 흐리게 가림)
p = Image.open(f'{UP}/64eef95d-image.jpg').convert('RGB')
sel = p.crop((0, 1830, 1189, 2430))
reg = (290, 72, 527, 310)  # 2번 썸네일 (sel 기준)
face = sel.crop(reg).filter(ImageFilter.GaussianBlur(18))
sel.paste(face, reg[:2])
save(sel, 'garim-select', [600, 1000])

# 5) 영상 열기 버튼이 보이는 머리 부분
head = s.crop((0, 92, 1080, 318))
save(head, 'garim-open', [600, 1000])

# 6) 앱 아이콘
gi = Image.open('/home/claude/store/out/아이콘_512.png').convert('RGBA')
ai = Image.open('/home/claude/renew/ansim_icon_full.png').convert('RGBA')
c = (432 - 312) // 2
ai = ai.crop((c, c, c + 312, c + 312)).resize((512, 512), Image.LANCZOS)
for nm, im in (('icon-garim', gi), ('icon-ansim', ai)):
    for w in (128, 256):
        im.resize((w, w), Image.LANCZOS).save(f'{OUT}/{nm}-{w}.webp', 'WEBP', quality=90, method=6)
ai.save('/home/claude/renew/icon-ansim-512.png')
print('icons ok')
