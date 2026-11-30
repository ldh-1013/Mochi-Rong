# -*- coding: utf-8 -*-
"""
모찌롱 생성 아트 훑어보기용 컨택트 시트 (GDD 2.9 검수 절차: validate.py → contact_sheet.py → 사람 검수)

사용법:
    python tools/art/contact_sheet.py <PNG 폴더> [출력.png] [--scale 4] [--cols 6] [--bg bfe6f2]

동작 원리:
  - 폴더의 PNG를 이름순으로 모아 한 장의 격자 이미지로 묶는다. 사람이 한 번에 수십 장을 훑어보려는 용도다.
  - 각 칸에 스프라이트를 정수 배(기본 4배, 최근접 이웃)로 확대해 그리고, 아래에 파일 이름을 적는다.
  - 칸 크기는 가장 큰 스프라이트에 맞추고, 작은 스프라이트는 칸 가운데 아래쪽 기준선에 놓는다.
  - 배경은 게임 하늘색(기본 #bfe6f2)이라 반투명 그림자·이펙트가 실제처럼 보인다 (--bg로 바꿀 수 있음).
  - sheet_*.png(스프라이트 시트)와 preview*.png는 건너뛴다 (개별 PNG만 모은다).
  - 출력 기본값: tools/art/out/contact_<폴더이름>.png (커밋하지 않는 폴더).
  - 이 스크립트는 판정하지 않는다. 눈으로 보는 것을 돕기만 한다 (판정은 validate.py와 사람).
필요 패키지: Pillow
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))


def parse_args(argv):
    opts = {"scale": 4, "cols": 6, "bg": "bfe6f2"}
    pos = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--scale", "--cols", "--bg"):
            key = a[2:]
            opts[key] = int(argv[i + 1]) if key != "bg" else argv[i + 1].lstrip("#")
            i += 2
        else:
            pos.append(a)
            i += 1
    return pos, opts


def main(argv):
    pos, opts = parse_args(argv)
    if not pos:
        print(__doc__)
        return 2
    folder = pos[0]
    out = pos[1] if len(pos) > 1 else os.path.join(HERE, "out", f"contact_{os.path.basename(os.path.normpath(folder))}.png")
    files = sorted(f for f in os.listdir(folder)
                   if f.lower().endswith(".png") and not f.startswith(("sheet_", "preview")))
    if not files:
        print("PNG가 없습니다:", folder)
        return 1

    scale, cols = opts["scale"], max(1, opts["cols"])
    sprites = [(f, Image.open(os.path.join(folder, f)).convert("RGBA")) for f in files]
    cell_w = max(im.width for _, im in sprites) * scale + 16          # 칸 안쪽 여백 8px씩
    cell_h = max(im.height for _, im in sprites) * scale + 16
    label_h = 14                                                      # 파일 이름 줄 높이
    rows = (len(sprites) + cols - 1) // cols
    bg = tuple(int(opts["bg"][i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    sheet = Image.new("RGBA", (cols * cell_w, rows * (cell_h + label_h)), bg)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for n, (name, im) in enumerate(sprites):
        cx, cy = (n % cols) * cell_w, (n // cols) * (cell_h + label_h)
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)   # 정수 배, 번짐 없음
        x = cx + (cell_w - big.width) // 2
        y = cy + cell_h - 8 - big.height                                        # 아래쪽 기준선 맞춤
        sheet.alpha_composite(big, (x, y))
        draw.rectangle([cx, cy, cx + cell_w - 1, cy + cell_h + label_h - 1], outline=(59, 38, 48, 90))
        label = name if len(name) <= (cell_w // 6) else name[: cell_w // 6 - 1] + "…"
        draw.text((cx + 3, cy + cell_h + 1), label, fill=(42, 26, 34, 255), font=font)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.convert("RGB").save(out)
    print(f"{len(sprites)}장 → {out} ({sheet.width}×{sheet.height}, {scale}배, {cols}열)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
