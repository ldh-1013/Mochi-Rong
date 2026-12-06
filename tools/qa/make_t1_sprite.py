"""
T1(Pixel Perfect 정수 배율) 테스트 스프라이트 생성기 (GDD 18.1 T1)
- 한 번 돌리면 270x480 PNG 한 장을 만든다: Assets/_Game/Scenes/Tech/T1_TestFrame.png
- 색은 tools/art/palette.json(v3)에 등록된 색만 쓴다. 쓴 뒤 모든 픽셀이 팔레트 안에 있는지 스스로 확인한다.
- 내용 (좌표는 게임 픽셀, 왼쪽 위가 (0,0)):
    (a) 270x480 전체 프레임 테두리 1px                                  (ink.outline)
    (b) 8px 간격 1px 격자, 가운데 16x16 1px 체커                        (격자 skin.plain.deep, 체커 ink.outline/white.highlight)
    (c) 중앙 십자(2px 굵기, 폭·높이가 짝수라 한가운데는 두 줄) + 네 모서리 8x8 표식 (face.blush / ui.gold.base)
- 배경은 skin.plain.base. 카메라 배경(프레임 밖)은 ink.eye로 따로 칠하므로 이 PNG에는 넣지 않는다.
- 사용법:  python tools/qa/make_t1_sprite.py
- 표준 라이브러리만 쓴다 (zlib, struct).
"""
import json
import os
import struct
import sys
import zlib

W, H = 270, 480                                              # 기준 해상도 (GDD 2.2)
GRID = 8                                                     # 격자 간격 (게임 픽셀)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PALETTE = os.path.join(ROOT, "tools", "art", "palette.json")
OUT = os.path.join(ROOT, "Assets", "_Game", "Scenes", "Tech", "T1_TestFrame.png")


def load_colors():
    """palette.json에서 {이름: (r,g,b,a)}를 읽는다."""
    data = json.load(open(PALETTE, encoding="utf-8"))
    colors = {}
    for name, hx in data["colors"].items():
        h = hx.lstrip("#")
        a = int(h[6:8], 16) if len(h) == 8 else 255
        colors[name] = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
    return colors, data["version"]


def write_png(path, w, h, rows):
    """RGBA 8비트 PNG를 쓴다. rows[y][x] = (r,g,b,a)."""
    raw = b"".join(b"\x00" + bytes(v for px in row for v in px) for row in rows)   # 필터 0(None)

    def chunk(typ, body):
        return struct.pack(">I", len(body)) + typ + body + struct.pack(">I", zlib.crc32(typ + body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(png)


def main():
    colors, version = load_colors()
    bg, line, deep = colors["skin.plain.base"], colors["ink.outline"], colors["skin.plain.deep"]
    white, blush, gold = colors["white.highlight"], colors["face.blush"], colors["ui.gold.base"]
    px = [[bg] * W for _ in range(H)]

    # (b) 1px 격자: x, y가 8의 배수인 줄 (테두리와 겹치는 0 제외)
    for y in range(H):
        for x in range(W):
            if (x % GRID == 0 and 0 < x < W - 1) or (y % GRID == 0 and 0 < y < H - 1):
                px[y][x] = deep

    # (b) 가운데 16x16 1px 체커 (x 127..142, y 232..247)
    cx0, cy0 = W // 2 - 8, H // 2 - 8
    for y in range(16):
        for x in range(16):
            px[cy0 + y][cx0 + x] = line if (x + y) % 2 == 0 else white

    # (c) 중앙 십자: 2px 굵기. 체커 바깥쪽 팔만 그린다 (팔 길이 16)
    xs, ys = (W // 2 - 1, W // 2), (H // 2 - 1, H // 2)       # 두 줄 (134,135) / (239,240)
    for d in range(9, 25):
        for t in xs:
            px[ys[0] - d][t] = blush                          # 위 팔
            px[ys[1] + d][t] = blush                          # 아래 팔
        for t in ys:
            px[t][xs[0] - d] = blush                          # 왼 팔
            px[t][xs[1] + d] = blush                          # 오른 팔

    # (c) 네 모서리 8x8 표식: 안쪽 1px 띄우고 1px 외곽선 + 금색 채움
    for ox, oy in ((2, 2), (W - 10, 2), (2, H - 10), (W - 10, H - 10)):
        for y in range(8):
            for x in range(8):
                edge = x in (0, 7) or y in (0, 7)
                px[oy + y][ox + x] = line if edge else gold

    # (a) 270x480 전체 프레임 테두리 1px
    for x in range(W):
        px[0][x] = line
        px[H - 1][x] = line
    for y in range(H):
        px[y][0] = line
        px[y][W - 1] = line

    # 자기 검사: 모든 픽셀이 팔레트 색인지
    allowed = set(colors.values())
    used = {c for row in px for c in row}
    bad = used - allowed
    if bad:
        print("팔레트 밖 색:", bad)
        sys.exit(1)
    write_png(OUT, W, H, px)
    print(f"만듦: {OUT}  ({W}x{H}, 사용 색 {len(used)}개, palette v{version})")


if __name__ == "__main__":
    main()
