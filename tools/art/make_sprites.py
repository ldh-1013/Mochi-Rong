"""
MOCHI RONG 픽셀 스프라이트 생성기 (v0.1 기준 스크립트)
- 모든 스프라이트는 32x32 픽셀, 투명 배경 PNG
- 몸통 모양(타원) -> 명암(하이라이트/그림자) -> 외곽선 -> 얼굴 순서로 한 픽셀씩 찍는다
- Unity 설정: Pixels Per Unit 32, Filter Mode Point, Compression None, Mip Maps OFF
- 위치: tools/art/make_sprites.py (예전 위치 art/reference/make_sprites.py에서 옮김)
- 출력: 실행 위치와 상관없이 항상 tools/art/out/v0.1/ 아래에 만든다.
        결과는 art/reference/v0.1/의 레퍼런스 PNG와 같아야 한다 (레퍼런스 폴더는 덮어쓰지 않는다).
- 필요 패키지: Pillow (pip install pillow)
- 색 값은 v0.1과 같게 유지한다. 모든 색은 tools/art/palette.json에 있고, validate.py로 확인한다.
"""
from PIL import Image
import os

W = H = 32
HERE = os.path.dirname(os.path.abspath(__file__))           # 이 스크립트가 있는 폴더 (tools/art)
OUT_ROOT = os.path.join(HERE, "out", "v0.1")                 # 고정 출력 폴더
OUT = os.path.join(OUT_ROOT, "sprites")                      # 개별 PNG·시트
os.makedirs(OUT, exist_ok=True)

def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

# 공통 색 (첨부 이미지처럼 진한 갈색 외곽선)
OUTLINE = hexc("3b2630")
EYE     = hexc("2a1a22")
BLUSH   = hexc("ff8fa3")
WHITE   = hexc("ffffff")
GROUND  = hexc("000000", 55)

# 맛별 팔레트: 기본색, 그림자, 깊은 그림자, 하이라이트
FLAVORS = {
    "plain":      ["f8f1e7", "e2d3c0", "c7b29c", "ffffff"],
    "strawberry": ["ffd0da", "f5a7b8", "dc8199", "fff0f3"],
    "mugwort":    ["b9d98f", "93bd6c", "74a050", "e4f5c9"],
    "choco":      ["a8765a", "875a43", "6a4232", "d1a184"],
    "mango":      ["ffd98a", "f5b95c", "dc9640", "fff2c8"],
}

def blob_mask(a, bt, bb, base=28, cx=16.0):
    """모찌 몸통 마스크. a=가로 반지름, bt=위쪽 높이, bb=아래쪽 높이(작을수록 바닥이 납작)."""
    cy = base - bb
    m = {}
    for y in range(H):
        for x in range(W):
            px, py = x + 0.5, y + 0.5
            u = (px - cx) / a
            if py < cy:   # 위쪽: 둥근 돔
                v = (py - cy) / bt
                inside = u * u + v * v <= 1.0
            else:         # 아래쪽: 4제곱 곡선이라 바닥이 넓고 납작 (떡이 퍼진 느낌, 옆구리 돌기 없음)
                v = (py - cy) / bb
                inside = u * u + v ** 4 <= 1.0
            if inside:
                m[(x, y)] = (u, v)
    # 정리: 위아래 이웃이 하나도 없는 1픽셀 돌기는 지운다 (픽셀아트 '지저분한 점' 제거)
    changed = True
    while changed:
        changed = False
        for (x, y) in list(m):
            if (x, y - 1) not in m and (x, y + 1) not in m:
                del m[(x, y)]
                changed = True
    return m, cx, cy

def draw_body(img, pal, a, bt, bb):
    base, sh, sh2, hi = [hexc(c) for c in pal]
    m, cx, cy = blob_mask(a, bt, bb)
    px = img.load()
    for (x, y), (u, v) in m.items():
        r2 = u * u + v * v
        s = u * 0.45 + v * 0.85          # 빛은 왼쪽 위에서 -> 오른쪽 아래가 어두움
        col = base
        if s > 0.55 or (r2 > 0.80 and s > 0.15):
            col = sh
        if v > 0.55 and r2 > 0.72:       # 바닥 테두리는 한 단계 더 어둡게(무게감)
            col = sh2
        # 왼쪽 위 하이라이트(말랑한 광택)
        if ((u + 0.42) / 0.26) ** 2 + ((v + 0.58) / 0.17) ** 2 <= 1.0:
            col = hi
        px[x, y] = col
    # 반짝임 점 1픽셀
    sx, sy = int(cx - a * 0.62), int(cy - bt * 0.42)
    if (sx, sy) in m:
        px[sx, sy] = WHITE
    return m, cx, cy

def add_outline(img):
    """투명 픽셀 중 몸통과 상하좌우로 맞닿은 곳을 외곽선 색으로 칠한다."""
    px = img.load()
    solid = {(x, y) for y in range(H) for x in range(W) if px[x, y][3] > 200}
    for y in range(H):
        for x in range(W):
            if (x, y) in solid:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) in solid:
                    px[x, y] = OUTLINE
                    break

def ground_shadow(img, a, base=28):
    """발밑 반투명 그림자: 모찌가 납작해질수록 넓어진다."""
    px = img.load()
    cx = 16.0
    for x in range(W):
        u = (x + 0.5 - cx) / (a + 1)
        if abs(u) <= 1.0:
            for y in (base + 1, base + 2):
                if y < H and px[x, y][3] == 0:
                    if y == base + 2 and abs(u) > 0.7:
                        continue
                    px[x, y] = GROUND

def face(img, cx, cy, a, bt, mood="normal"):
    px = img.load()
    ey = int(round(cy - bt * 0.32))  # 눈 높이: 몸통 중앙보다 살짝 위
    lx = int(round(cx - a * 0.40)) - 1
    rx = int(round(cx + a * 0.40))
    def p(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            px[x, y] = c
    for ex in (lx, rx):
        if mood == "normal":          # 세로 2픽셀 눈
            p(ex, ey, EYE); p(ex, ey + 1, EYE)
        elif mood == "blink":         # 감은 눈
            p(ex - 1, ey + 1, EYE); p(ex, ey + 1, EYE); p(ex + 1, ey + 1, EYE)
        elif mood == "happy":         # ^ ^ 눈
            p(ex - 1, ey + 1, EYE); p(ex, ey, EYE); p(ex + 1, ey + 1, EYE)
        elif mood == "squish":        # > < 눈 (눌렸을 때)
            d = 1 if ex == lx else -1
            p(ex - d, ey - 1, EYE); p(ex, ey, EYE); p(ex - d, ey + 1, EYE)
        elif mood == "surprised":     # 동그란 눈
            p(ex, ey - 1, EYE); p(ex, ey, EYE); p(ex, ey + 1, EYE)
            p(ex + 1, ey - 1, EYE); p(ex + 1, ey, EYE); p(ex + 1, ey + 1, EYE)
    # 볼터치 (눈 바깥 아래)
    for bx in (lx - 2, lx - 1, rx + 1, rx + 2):
        p(bx, ey + 2, BLUSH)
    # 입
    mx, my = int(cx) - 1, ey + 2
    if mood == "surprised":
        p(mx, my, EYE); p(mx + 1, my, EYE); p(mx, my + 1, EYE); p(mx + 1, my + 1, EYE)
    elif mood == "squish":
        p(mx - 1, my, EYE); p(mx, my, EYE); p(mx + 1, my, EYE); p(mx + 2, my, EYE)
    else:                             # ω 입
        p(mx - 1, my, EYE); p(mx + 2, my, EYE)
        p(mx, my + 1, EYE); p(mx + 1, my + 1, EYE)

def mochi(pal, a, bt, bb, mood="normal", topping=None):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m, cx, cy = draw_body(img, pal, a, bt, bb)
    if topping:
        topping(img, cx, cy - bt)
    add_outline(img)
    ground_shadow(img, a)
    face(img, cx, cy, a, bt, mood)
    return img

# ---------- 토핑 ----------
def top_strawberry(img, cx, ty):
    """머리 위 딸기 조각"""
    px = img.load()
    R, R2, Y, G, G2 = hexc("ff4d6a"), hexc("d92f50"), hexc("ffe27a"), hexc("6cc04a"), hexc("3f8f33")
    x0, y0 = int(cx) - 3, int(ty) - 4
    shape = [
        "..GgG..",
        ".gRRRg.",
        "RRYRRRR",
        "RRRRYRr",
        ".RYRRr.",
        "..RRr..",
    ]
    cmap = {"R": R, "r": R2, "Y": Y, "G": G, "g": G2}
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            if ch in cmap and 0 <= y0 + j < H:
                px[x0 + i, y0 + j] = cmap[ch]

def top_leaf(img, cx, ty):
    """쑥 모찌 위 잎사귀"""
    px = img.load()
    G, G2 = hexc("5fae46"), hexc("3f8f33")
    x0, y0 = int(cx) - 1, int(ty) - 3
    shape = ["..GG", ".GGg", "GGg.", "g..."]
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            if ch != ".":
                px[x0 + i, y0 + j] = G if ch == "G" else G2

def top_powder(img, cx, ty):
    """초코 모찌 위 슈가파우더"""
    px = img.load()
    for (dx, dy) in [(-3, 2), (0, 1), (2, 2), (-1, 3), (3, 4), (-4, 4), (1, 4)]:
        x, y = int(cx) + dx, int(ty) + dy
        if px[x, y][3] > 0:
            px[x, y] = hexc("fff6ea")

# ---------- 단면 (자르기 연출용) ----------
def cross_section():
    """반으로 자른 과일 찹쌀떡 단면: 떡피 -> 앙금 -> 딸기"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    cx, cy = 16.0, 16.0
    SKIN, SKIN2 = hexc("fbf6ee"), hexc("e6d8c6")
    BEAN, BEAN2 = hexc("f3e2c7"), hexc("dcc39e")
    R, R2, RC, Y = hexc("ff4d6a"), hexc("d92f50"), hexc("ffb3c0"), hexc("ffe27a")
    for y in range(H):
        for x in range(W):
            dx, dy = (x + 0.5 - cx) / 12.5, (y + 0.5 - cy) / 11.5
            r = (dx * dx + dy * dy) ** 0.5
            if r > 1.0:
                continue
            if r > 0.80:
                px[x, y] = SKIN2 if (dx + dy) > 0.6 else SKIN
            elif r > 0.62:
                px[x, y] = BEAN2 if (dx + dy) > 0.5 else BEAN
            else:
                px[x, y] = BEAN
    # 딸기 단면 (가운데 하트형)
    heart = [
        "..RRR.RRR..",
        ".RRccRRccR.",
        "RRcccRcccRr",
        "RcYcccccYcr",
        "RcccccccccR",
        ".RccYcccRr.",
        "..RcccccR..",
        "...RcccR...",
        "....RRr....",
    ]
    cmap = {"R": R, "r": R2, "c": RC, "Y": Y}
    x0, y0 = int(cx) - 5, int(cy) - 4
    for j, row in enumerate(heart):
        for i, ch in enumerate(row):
            if ch in cmap:
                px[x0 + i, y0 + j] = cmap[ch]
    add_outline(img)
    return img

# ---------- 이펙트 ----------
def puff(frame):
    """밀가루 퐁 이펙트 3프레임 (16x16)"""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    C, C2 = hexc("ffffff", 235), hexc("efe6da", 200)
    radius = [2.2, 4.2, 6.0][frame]
    holes = [0.0, 0.0, 3.6][frame]
    for y in range(16):
        for x in range(16):
            r = ((x + 0.5 - 8) ** 2 + (y + 0.5 - 8) ** 2) ** 0.5
            if holes < r <= radius:
                px[x, y] = C2 if (x + y) % 3 == 0 else C
    return img

def sparkle(frame):
    """반짝 이펙트 2프레임 (16x16)"""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    Yc, Wc = hexc("fff4a8"), WHITE
    L = [3, 5][frame]
    for d in range(-L, L + 1):
        px[8 + d, 8] = Yc
        px[8, 8 + d] = Yc
    px[8, 8] = Wc
    if frame == 1:
        for d in (-2, 2):
            px[8 + d, 8 + d] = Yc
            px[8 + d, 8 - d] = Yc
    return img

# ================= 생성 =================
P = FLAVORS["plain"]
sheet_mochirong = [
    ("mochirong_idle_0",    mochi(P, 10.5, 11.0, 4.5, "normal")),
    ("mochirong_idle_1",    mochi(P, 11.1, 10.3, 4.5, "normal")),    # 숨쉬기: 살짝 퍼짐
    ("mochirong_blink",     mochi(P, 10.5, 11.0, 4.5, "blink")),
    ("mochirong_squash",    mochi(P, 13.6, 7.0, 3.2, "squish")),     # 눌림
    ("mochirong_stretch",   mochi(P, 8.4, 14.5, 4.5, "surprised")),  # 늘어남/점프
    ("mochirong_recover",   mochi(P, 11.9, 9.6, 4.0, "happy")),      # 돌아오는 중간(오버슛)
    ("mochirong_happy",     mochi(P, 10.5, 11.0, 4.5, "happy")),
]
sheet_flavors = [
    ("mochi_plain",       mochi(FLAVORS["plain"], 10.0, 10.0, 4.2, "normal")),
    ("mochi_strawberry",  mochi(FLAVORS["strawberry"], 10.0, 10.0, 4.2, "happy", top_strawberry)),
    ("mochi_mugwort",     mochi(FLAVORS["mugwort"], 10.0, 10.0, 4.2, "normal", top_leaf)),
    ("mochi_choco",       mochi(FLAVORS["choco"], 10.0, 10.0, 4.2, "normal", top_powder)),
    ("mochi_mango",       mochi(FLAVORS["mango"], 10.0, 10.0, 4.2, "happy")),
    ("mochi_cut_section", cross_section()),
]
fx = [(f"fx_puff_{i}", puff(i)) for i in range(3)] + [(f"fx_sparkle_{i}", sparkle(i)) for i in range(2)]

def save_strip(items, name, size):
    """개별 PNG + 가로 스프라이트 시트 저장 (Unity에서 Sprite Mode: Multiple로 자르기)"""
    strip = Image.new("RGBA", (size * len(items), size), (0, 0, 0, 0))
    for i, (n, im) in enumerate(items):
        im.save(f"{OUT}/{n}.png")
        strip.paste(im, (i * size, 0))
    strip.save(f"{OUT}/{name}.png")
    return strip

s1 = save_strip(sheet_mochirong, "sheet_mochirong_32", 32)
s2 = save_strip(sheet_flavors, "sheet_flavors_32", 32)
s3 = save_strip(fx, "sheet_fx_16", 16)

# ---------- 미리보기 (8배 확대, 게임 배경 느낌) ----------
SC = 8
rows = [s1, s2, s3]
pw = max(r.width for r in rows) * SC + 64
ph = sum(r.height * SC for r in rows) + 32 * (len(rows) + 1)
prev = Image.new("RGBA", (pw, ph), hexc("bfe6f2"))
pp = prev.load()
y = 32
for i, r in enumerate(rows):
    # 바닥 잔디 띠
    big = r.resize((r.width * SC, r.height * SC), Image.NEAREST)
    for yy in range(y + int(big.height * 0.8), y + big.height + 16):
        for xx in range(pw):
            pp[xx, yy] = hexc("9fd36d") if (xx // 16 + yy // 16) % 2 else hexc("93c962")
    prev.alpha_composite(big, (32, y))
    y += big.height + 32
prev.convert("RGB").save(os.path.join(OUT_ROOT, "preview_x8.png"))   # 미리보기도 고정 폴더에
print("done", os.listdir(OUT))
