"""
T1(Pixel Perfect 정수 배율) 캡처 판정기 (GDD 18.1 T1)
입력: 캡처 PNG (파일 이름 <가로>x<세로>.png, 예: 1080x1920.png)
출력: 해상도별 통과/실패와 수치 (표준 출력 + judge_result.json)

판정 기준 (GDD 18.1 T1의 세 가지만, 새 기준을 만들지 않았다):
  1. 정수 배율      : 테스트 프레임(270x480)이 가로·세로 같은 정수 배(s)로 그려졌다.
  2. 270폭 중앙 정렬 : 프레임의 왼쪽 여백과 오른쪽 여백이 같다. 남는 폭(W - 270*s)이 홀수면 1px 차이는 피할 수 없으므로 허용한다.
                       (임계값이 아니라 정수 나눗셈의 성질이다)
  3. 반픽셀 어긋남 없음: 아래 세 수치가 모두 0 / 일치여야 한다.
       - 선 두께 일관성 : 테두리 4변·격자선·체커 칸의 두께가 정확히 s픽셀이고 시작 위치가 프레임 기준 s의 배수다
       - 경계 중간색    : 원본 PNG와 카메라 배경색에 없는 색의 픽셀 수 (0이어야 한다)
       - 블록 불일치    : 원본 PNG의 (gx,gy) 픽셀이 캡처에서 s x s 칸 전체와 같은 색이 아닌 칸 수 (0이어야 한다)
임계값은 없다: 위 세 가지는 모두 "정확히 같다 / 0이다"로만 판정한다.
이 스크립트가 판정하지 않는 것 (측정 필요): Screen Space-Camera UI, 카메라 스택·후처리, 비정수 배율의 부드러움(RetroAA 필터),
  입력 좌표, 노치·세이프 에어리어, 실제 Game 뷰·기기 화면.

사용법:  python tools/qa/judge_t1.py [캡처 폴더 또는 PNG 파일들]
         기본 폴더: production/qa/evidence/week1/T1/editor
종료 코드: 모두 통과 0, 하나라도 실패 1, 입력 없음 2.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
import validate as V                                          # noqa: E402  (read_png, 팔레트 읽기 재사용)

SRC = os.path.join(ROOT, "Assets", "_Game", "Scenes", "Tech", "T1_TestFrame.png")
DEFAULT_DIR = os.path.join(ROOT, "production", "qa", "evidence", "week1", "T1", "editor")
FW, FH = 270, 480                                             # 기준 해상도 (프레임 크기, 게임 픽셀)


def palette_color(name):
    """palette.json에서 이름으로 (r,g,b,a)를 찾는다."""
    colors, _, _ = V.load_palette()
    for rgba, n in colors.items():
        if n == name:
            return rgba
    raise KeyError(name)


def runs(seq, color):
    """한 줄에서 color가 이어지는 구간을 [(시작, 길이), ...]로 돌려준다."""
    out, start = [], None
    for i, c in enumerate(seq):
        if c == color and start is None:
            start = i
        elif c != color and start is not None:
            out.append((start, i - start))
            start = None
    if start is not None:
        out.append((start, len(seq) - start))
    return out


def judge(path, src, bg, ink, deep, white):
    m = re.match(r"(\d+)x(\d+)\.png$", os.path.basename(path))
    W, H, px = V.read_png(path)
    exp = (int(m.group(1)), int(m.group(2))) if m else (W, H)
    res = {"file": os.path.basename(path), "size": f"{W}x{H}", "size_ok": (W, H) == exp, "notes": []}

    # 렌더되지 않은 가장자리 띠: 완전 투명(0,0,0,0) 픽셀만 있는 바깥 줄·열. 카메라 viewport 밖이라 아무것도 그려지지 않은 곳이다.
    # 판정 기준이 아니라 측정값이다 (GDD T1은 이 띠를 판정하지 않는다. 실기기에서 어떻게 보이는지는 측정 필요).
    EMPTY = (0, 0, 0, 0)
    erow = [EMPTY] * W
    tb = 0
    while tb < H and px[tb] == erow:
        tb += 1
    bb = 0
    while bb < H - tb and px[H - 1 - bb] == erow:
        bb += 1
    lb = 0
    while lb < W and all(px[y][lb] == EMPTY for y in range(tb, H - bb)):
        lb += 1
    rb = 0
    while rb < W - lb and all(px[y][W - 1 - rb] == EMPTY for y in range(tb, H - bb)):
        rb += 1
    res["unrendered_band_px"] = {"top": tb, "bottom": bb, "left": lb, "right": rb}
    if tb or bb or lb or rb:
        res["notes"].append(f"미렌더 띠(투명) 위{tb} 아래{bb} 왼{lb} 오른{rb}px - 판정 기준 아님, 측정값")

    # 프레임 위치: 카메라 배경(ink.eye)도 미렌더 띠도 아닌 픽셀의 바깥 상자
    nonc = {bg, EMPTY}
    ys = [y for y in range(H) if any(c not in nonc for c in px[y])]
    if not ys:
        res.update(scale=None, scale_ok=False, centered_ok=False, thickness_ok=False, mid_color_px=None, block_mismatch=None, passed=False)
        res["notes"].append("프레임을 찾지 못함 (전부 배경색)")
        return res
    y0, y1 = ys[0], ys[-1]
    xs0 = [next(i for i, c in enumerate(px[y]) if c not in nonc) for y in ys]
    xs1 = [W - 1 - next(i for i, c in enumerate(reversed(px[y])) if c not in nonc) for y in ys]
    x0, x1 = min(xs0), max(xs1)
    fw, fh = x1 - x0 + 1, y1 - y0 + 1
    res["frame_bbox"] = [x0, y0, x1, y1]

    # 1) 정수 배율
    sx, sy = fw / FW, fh / FH
    s = int(sx) if sx == int(sx) and sx == sy and sx >= 1 else None
    res["scale_measured"] = [round(sx, 4), round(sy, 4)]
    res["scale"] = s
    res["scale_ok"] = s is not None
    if s is None:
        res.update(centered_ok=False, thickness_ok=False, mid_color_px=None, block_mismatch=None, passed=False)
        res["notes"].append(f"프레임 {fw}x{fh}px가 270x480의 같은 정수 배가 아님")
        return res

    # 2) 270폭 중앙 정렬
    left, right = x0, W - 1 - x1
    top, bottom = y0, H - 1 - y1
    res["margins_lr"] = [left, right]
    res["margins_tb"] = [top, bottom]                          # 참고용 (GDD는 위 여백을 배경으로 채운다고만 정함)
    res["centered_ok"] = abs(left - right) <= (W - fw) % 2
    res["frame_clipped"] = (x0 == 0 and fw > W) or (y0 == 0 and fh > H)

    # 3-a) 선 두께·위치 일관성
    def center(g0, g):                                         # 게임 픽셀 g의 가운데 화면 픽셀
        return g0 + g * s + s // 2

    bad = []
    for gx in (12, 20, 100, 204, 252):                         # 세로 격자선(8의 배수)을 피한 열
        col = [px[y][center(x0, gx)] for y in range(y0, y1 + 1)]
        for name, r in (("위", runs(col[:3 * s], ink)), ("아래", runs(col[-3 * s:], ink))):
            if [ln for _, ln in r] != [s]:
                bad.append(f"{name} 테두리 gx={gx}: {r}")
    for gy in (12, 100, 204, 300, 412):                        # 가로 격자선을 피한 행
        row = [px[center(y0, gy)][x] for x in range(x0, x1 + 1)]
        for name, r in (("왼", runs(row[:3 * s], ink)), ("오른", runs(row[-3 * s:], ink))):
            if [ln for _, ln in r] != [s]:
                bad.append(f"{name} 테두리 gy={gy}: {r}")
    row = [px[center(y0, 12)][x] for x in range(x0, x1 + 1)]   # 세로 격자선: x = 8k (k=1..33), 폭 s, 시작 8k*s
    got = runs(row, deep)
    want = [(8 * k * s, s) for k in range(1, 34)]
    if got != want:
        bad.append(f"세로 격자선 {len(got)}개 (기대 {len(want)}개, 시작·두께 불일치 {len([g for g in got if g not in want])}개)")
    col = [px[y][center(x0, 12)] for y in range(y0, y1 + 1)]   # 가로 격자선: y = 8k (k=1..59)
    got = runs(col, deep)
    want = [(8 * k * s, s) for k in range(1, 60)]
    if got != want:
        bad.append(f"가로 격자선 {len(got)}개 (기대 {len(want)}개, 시작·두께 불일치 {len([g for g in got if g not in want])}개)")
    row = [px[center(y0, 233)][x] for x in range(x0 + 127 * s, x0 + 143 * s)]   # 체커 16칸: 한 줄에서 ink/white 번갈아
    got = runs(row, ink) + runs(row, white)
    if sorted(ln for _, ln in got) != [s] * 16 or len(got) != 16:
        bad.append(f"체커 칸 두께: {sorted(set(ln for _, ln in got))} (기대 모두 {s}, 16칸)")
    res["thickness_ok"] = not bad
    res["thickness_problems"] = bad

    # 3-b) 경계 중간색 + 3-c) 블록 불일치 (원본 PNG를 s배로 키운 것과 칸 단위 비교)
    allowed = {c for row_ in src for c in row_} | {bg}
    mid = 0
    for y in range(H):
        mid += sum(1 for c in px[y] if c not in allowed and c != EMPTY)      # 미렌더(완전 투명)는 위 띠로 따로 센다
    res["mid_color_px"] = mid
    mism = 0
    for gy in range(FH):
        exp_row = [c for c in src[gy] for _ in range(s)]
        for k in range(s):
            actual = px[y0 + gy * s + k][x0:x0 + fw]
            if actual != exp_row:
                mism += sum(1 for a, b in zip(actual, exp_row) if a != b)
    res["block_mismatch"] = mism                                # 어긋난 화면 픽셀 수 (s x s 칸 안)
    res["passed"] = res["size_ok"] and res["scale_ok"] and res["centered_ok"] and res["thickness_ok"] and mid == 0 and mism == 0
    return res


def main(argv):
    targets = []
    for a in (argv or [DEFAULT_DIR]):
        targets += sorted(glob.glob(os.path.join(a, "*x*.png"))) if os.path.isdir(a) else [a]
    if not targets:
        print("입력 PNG가 없다")
        return 2
    colors, _, _ = V.load_palette()
    by_name = {n: c for c, n in colors.items()}
    _, _, src = V.read_png(SRC)
    results = [judge(t, src, by_name["ink.eye"], by_name["ink.outline"], by_name["skin.plain.deep"], by_name["white.highlight"]) for t in targets]

    print("해상도\t판정\t배율\t좌우 여백\t위/아래 여백\t선두께\t중간색 px\t블록 불일치 px\t비고")
    for r in results:
        print("\t".join(str(x) for x in (
            r["size"], "통과" if r["passed"] else "실패", r.get("scale"), r.get("margins_lr"), r.get("margins_tb"),
            "일치" if r.get("thickness_ok") else "불일치", r.get("mid_color_px"), r.get("block_mismatch"),
            "; ".join(r["notes"] + r.get("thickness_problems", [])[:2]))))
    out = os.path.join(os.path.dirname(targets[0]), "judge_result.json")
    json.dump(results, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("결과 파일:", out)
    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
