# 블굴 홈페이지용 이미지 (실제 블굴 앱 화면 + 기존 홈페이지 전후 사진)
# 실제 화면의 영상 부분에는 사람 얼굴 대신, 홈페이지에 이미 공개된 같은 비율의 결과 장면을 넣는다.
import os
from PIL import Image, ImageDraw, ImageFont

OUT = '/home/claude/renew/site/assets/img'
os.makedirs(OUT, exist_ok=True)
PT = '/home/claude/renew/pt/package/dist/public/static/Pretendard-'


def save(img, name, widths, q=82):
    img = img.convert('RGB')
    res = []
    for w in widths:
        h = round(img.height * w / img.width)
        im = img.resize((w, h), Image.LANCZOS) if w != img.width else img
        im.save(f'{OUT}/{name}-{w}.webp', 'WEBP', quality=q, method=6)
        res.append((w, h))
    print(name, img.size, res)


s = Image.open('/mnt/user-data/uploads/a8a2b9af-image.jpg').convert('RGB')   # 블굴 실제 화면 (1189x2576)
after = Image.open('/home/claude/lab1150-site/img/after.jpg').convert('RGB')
before = Image.open('/home/claude/lab1150-site/img/before.jpg').convert('RGB')

# 영상 자리(가운데 세로 영상)에 공개된 결과 장면을 넣는다
vx0, vy0, vx1, vy1 = 177, 398, 1012, 1881
s.paste(after.resize((vx1 - vx0, vy1 - vy0), Image.LANCZOS), (vx0, vy0))
# 안내 문구: 이 장면을 실제 앱에서 처리했을 때의 결과 (6초, 2명)
d = ImageDraw.Draw(s)
d.rectangle((40, 296, 1189, 362), fill=(245, 245, 247))
d.text((50, 302), '얼굴 찾기 완료 (6초, 2명). 아래에서 가릴 사람을 선택하세요.', font=ImageFont.truetype(PT + 'Regular.otf', 36), fill=(89, 89, 91))

screen = s.crop((0, 110, 1189, 2530))          # 상태 표시줄·아래 막대 제외
save(screen, 'blurgul-screen', [360, 720])
save(s.crop((0, 120, 1189, 290)), 'blurgul-open', [600, 1000])          # 위쪽 메뉴
save(s.crop((0, 120, 1189, 1900)), 'blurgul-found', [620])              # 찾기 완료 + 영상
save(s.crop((30, 2025, 1159, 2510)), 'blurgul-tools', [600, 1000])     # 칠하기·지우기 도구 줄
save(before, 'blurgul-before', [420])
save(after, 'blurgul-after', [420])

ic = Image.open('/home/claude/fb-android/store/icon_512.png').convert('RGBA')
for w in (128, 256):
    ic.resize((w, w), Image.LANCZOS).save(f'{OUT}/icon-blurgul-{w}.webp', 'WEBP', quality=90, method=6)
ic.save('/home/claude/renew/icon-blurgul-512.png')
print('ok')
