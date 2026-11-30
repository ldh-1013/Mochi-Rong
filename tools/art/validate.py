# -*- coding: utf-8 -*-
"""
모찌롱 생성 아트 검수 스크립트 (GDD 2.9)

사용법:
    python tools/art/validate.py <PNG 파일 또는 폴더> [...] [--skip name,size,palette,outline]

검사 항목:
  ① size    : 파일 크기가 분류별 규격과 맞는지 (예: mochi 32×32, fx 16×16, big 96×96)
  ② palette : 모든 픽셀(완전 투명 제외)이 tools/art/palette.json 안의 색인지 (알파까지 비교)
  ③ outline : 외곽선 1px 규칙 (예외 분류 제외)
               - 몸통 픽셀(불투명, 외곽선 색이 아닌 것)이 바깥(투명·발밑 그림자)과 상하좌우로 맞닿으면 위반
               - 외곽선 색(ink.outline) 픽셀이 몸통에 전혀 닿지 않으면 "2px 이상 외곽선"으로 위반
  ④ name    : 파일 이름 규칙 `<분류>_<이름>_<상태>_<프레임>.png` (소문자·숫자, 프레임은 숫자)
               스프라이트 시트는 `sheet_<분류>_<칸크기>.png`를 허용한다.

동작 원리:
  - Pillow 없이 표준 라이브러리(zlib)로 PNG를 직접 읽는다 (8bit RGBA/RGB/팔레트, 비인터레이스).
  - 분류는 파일 이름의 첫 부분(시트는 두 번째 부분)으로 정한다. 규격·예외는 아래 SPEC 표 하나에서 관리한다.
  - 하나라도 실패하면 종료 코드 1을 돌려준다 (CI·커밋 전 검사에 쓸 수 있게).
"""
import json, os, re, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
PALETTE_PATH = os.path.join(HERE, "palette.json")

# 분류별 규격: 허용 크기 목록, 외곽선 검사 여부. 새 분류를 만들면 여기에 먼저 추가한다 (GDD 2.1·2.9).
SPEC = {
    "mochirong": {"sizes": [(32, 32)], "outline": True},    # 모찌롱
    "mochi":     {"sizes": [(32, 32)], "outline": True},    # 맛 모찌·작은 모찌·v0.1 단면
    "big":       {"sizes": [(128, 128)], "outline": True},  # 큰 모찌 텍스처 (GDD 4.2: 128×128, 96px 이상은 하이라이트 쪽 색 외곽선 허용)
    "section":   {"sizes": [(96, 96)], "outline": True},    # 단면
    "cust":      {"sizes": [(32, 32)], "outline": True},    # 손님
    "asst":      {"sizes": [(32, 32)], "outline": True},    # 조수
    "owner":     {"sizes": [(32, 32)], "outline": True},    # 사장
    "costume":   {"sizes": [(32, 32)], "outline": True},    # 모찌롱 의상 오버레이
    "icon":      {"sizes": [(16, 16), (24, 24), (12, 12)], "outline": True},
    "tool":      {"sizes": [(48, 16), (32, 16), (32, 32), (24, 24)], "outline": True},
    "deco":      {"sizes": None, "outline": True},          # 장식: 크기 자유(16의 배수 권장)
    "tile":      {"sizes": [(16, 16)], "outline": False},   # 배경 타일: 이어 붙이므로 외곽선 없음
    "prop":      {"sizes": None, "outline": True},          # 배경 소품
    "fx":        {"sizes": [(16, 16), (16, 24), (24, 24), (12, 12)], "outline": False},  # 이펙트: 외곽선 없음·반투명 허용 (GDD 2.4)
    "pile":      {"sizes": [(24, 16)], "outline": True},    # 접시·진열대에 쌓인 모찌 더미
    "pattern":   {"sizes": [(16, 16)], "outline": False},   # 반복 무늬(타일처럼 이어 붙임)
    "portrait":  {"sizes": [(64, 64)], "outline": True},    # 사건 초상 (GDD 15.5)
    "logo":      {"sizes": None, "outline": False},         # 로고: 크기 자유
    "store":     {"sizes": None, "outline": False},         # 스토어 등록 이미지: 크기 자유
    "ui":        {"sizes": None, "outline": False},         # 9-slice 패널·버튼은 자체 테두리 규칙(12.9)
}
# v0.1 시트 이름의 분류 별칭 (sheet_flavors_32 → mochi)
SHEET_ALIAS = {"flavors": "mochi"}

NAME_RE  = re.compile(r"^(?P<cat>[a-z0-9]+)_(?P<name>[a-z0-9]+)_(?P<state>[a-z0-9]+)_(?P<frame>[0-9]+)\.png$")
SHEET_RE = re.compile(r"^sheet_(?P<cat>[a-z0-9]+)_(?P<cell>[0-9]+)\.png$")


def load_palette():
    """palette.json을 읽어 {(r,g,b,a): 이름}과 외곽선으로 인정할 색 집합을 만든다."""
    data = json.load(open(PALETTE_PATH, encoding="utf-8"))
    colors = {}
    for name, hx in data["colors"].items():
        h = hx.lstrip("#")
        rgba = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + ((int(h[6:8], 16),) if len(h) == 8 else (255,))
        colors[rgba] = name
    ink = {c for c, n in colors.items() if n == "ink.outline"}
    shadow = {c for c, n in colors.items() if n.startswith("shadow.")}
    return colors, ink, shadow


def read_png(path):
    """PNG를 (폭, 높이, 픽셀 2차원 리스트[y][x] = (r,g,b,a))로 읽는다."""
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNG 파일이 아님")
    pos, idat, plte, trns = 8, b"", None, None
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b"IHDR":
            w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", body)
        elif typ == b"IDAT":
            idat += body
        elif typ == b"PLTE":
            plte = body
        elif typ == b"tRNS":
            trns = body
    if bd != 8 or il != 0:
        raise ValueError(f"지원하지 않는 PNG (bit depth {bd}, interlace {il})")
    ch = {6: 4, 2: 3, 3: 1, 0: 1, 4: 2}[ct]
    raw = zlib.decompress(idat)
    stride, prev, rows, i = w * ch, bytearray(w * ch), [], 0
    for _ in range(h):                                      # 줄마다 필터를 되돌린다 (PNG 표준 5종)
        f, line = raw[i], bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            b = prev[x]
            c = prev[x - ch] if x >= ch else 0
            if f == 1:   line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    px = []
    for line in rows:
        row = []
        for x in range(w):
            if ct == 6:   row.append(tuple(line[x * 4:x * 4 + 4]))
            elif ct == 2: row.append(tuple(line[x * 3:x * 3 + 3]) + (255,))
            elif ct == 3:
                k = line[x]
                row.append(tuple(plte[k * 3:k * 3 + 3]) + ((trns[k] if trns and k < len(trns) else 255),))
            else:
                g = line[x * ch]
                row.append((g, g, g, line[x * ch + 1] if ch == 2 else 255))
        px.append(row)
    return w, h, px


def check_outline(px, x0, y0, w, h, ink, shadow):
    """(x0,y0)부터 w×h 칸에서 외곽선 규칙을 검사하고 위반 설명 목록을 돌려준다."""
    def at(x, y):
        if x < x0 or y < y0 or x >= x0 + w or y >= y0 + h:
            return (0, 0, 0, 0)
        return px[y][x]
    def outside(c):                                          # 바깥 = 완전 투명 또는 발밑 그림자
        return c[3] == 0 or c in shadow
    def body(c):                                             # 몸통 = 바깥도 아니고 외곽선 색도 아닌 픽셀
        return not outside(c) and c not in ink
    leak, thick = [], []
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            c = at(x, y)
            nb = [at(x + 1, y), at(x - 1, y), at(x, y + 1), at(x, y - 1)]
            if body(c) and any(outside(n) for n in nb):
                leak.append((x - x0, y - y0))
            if c in ink and not any(body(n) for n in nb):
                thick.append((x - x0, y - y0))
    errs = []
    if leak:
        errs.append(f"외곽선 없이 바깥과 닿은 몸통 픽셀 {len(leak)}개 (예: {leak[:3]})")
    if thick:
        errs.append(f"몸통에 닿지 않는 외곽선 픽셀 {len(thick)}개 = 2px 이상 의심 (예: {thick[:3]})")
    return errs


def validate(path, palette, ink, shadow, skip):
    """파일 하나를 검사해 (통과 여부, 메시지 목록)을 돌려준다."""
    fn = os.path.basename(path)
    errs, notes = [], []
    if fn.startswith("preview"):
        return True, ["미리보기 이미지라 검사 제외"]
    try:
        w, h, px = read_png(path)
    except Exception as e:
        return False, [f"읽기 실패: {e}"]

    # 분류와 칸 크기 결정
    m_sheet, m_name = SHEET_RE.match(fn), NAME_RE.match(fn)
    cell = None
    if m_sheet:
        cat = SHEET_ALIAS.get(m_sheet["cat"], m_sheet["cat"])
        cell = int(m_sheet["cell"])
    else:
        cat = fn.split("_")[0]
    spec = SPEC.get(cat)

    # ④ 이름
    if "name" not in skip and not (m_name or m_sheet):
        errs.append("이름 규칙 위반: `<분류>_<이름>_<상태>_<프레임>.png` 또는 `sheet_<분류>_<칸크기>.png`이어야 함")
    if spec is None:
        errs.append(f"알 수 없는 분류 '{cat}' (validate.py SPEC에 없음)")

    # ① 크기
    if "size" not in skip and spec is not None:
        if cell:
            if h != cell or w % cell:
                errs.append(f"시트 크기 {w}×{h}가 칸 {cell}×{cell}의 가로 배열이 아님")
        elif spec["sizes"] and (w, h) not in spec["sizes"]:
            errs.append(f"크기 {w}×{h}가 '{cat}' 규격 {spec['sizes']}과 다름")

    # ② 팔레트
    if "palette" not in skip:
        bad = {}
        for row in px:
            for c in row:
                if c[3] != 0 and c not in palette:
                    bad[c] = bad.get(c, 0) + 1
        if bad:
            desc = ", ".join(f"#{r:02x}{g:02x}{b:02x}" + ("" if a == 255 else f"@a{a}") + f"×{n}"
                             for (r, g, b, a), n in sorted(bad.items(), key=lambda kv: -kv[1])[:6])
            errs.append(f"팔레트 밖 색 {len(bad)}종: {desc}")

    # ③ 외곽선
    if "outline" not in skip and spec is not None:
        if spec["outline"]:
            cells = [(i * cell, 0, cell, cell) for i in range(w // cell)] if cell else [(0, 0, w, h)]
            for k, (x0, y0, cw, chh) in enumerate(cells):
                for e in check_outline(px, x0, y0, cw, chh, ink, shadow):
                    errs.append((f"[칸 {k}] " if cell else "") + e)
        else:
            notes.append(f"'{cat}'는 외곽선 예외 분류")
    return not errs, errs + notes


def main(argv):
    skip = set()
    targets = []
    i = 0
    while i < len(argv):
        if argv[i] == "--skip":
            skip = set(argv[i + 1].split(","))
            i += 2
        else:
            targets.append(argv[i])
            i += 1
    if not targets:
        print(__doc__)
        return 2
    palette, ink, shadow = load_palette()
    files = []
    for t in targets:
        if os.path.isdir(t):
            files += sorted(os.path.join(t, f) for f in os.listdir(t) if f.lower().endswith(".png"))
        else:
            files.append(t)
    fail = 0
    for f in files:
        ok, msgs = validate(f, palette, ink, shadow, skip)
        fail += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {os.path.basename(f)}")
        for m in msgs:
            print(f"      - {m}")
    print(f"\n검사 {len(files)}개: 통과 {len(files) - fail}, 실패 {fail}"
          + (f" (건너뛴 검사: {', '.join(sorted(skip))})" if skip else ""))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
