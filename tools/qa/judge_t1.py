"""
T1(Pixel Perfect 정수 배율) 캡처 판정기 (GDD 18.1 T1)
입력: 캡처 PNG (파일 이름에 <가로>x<세로>.png가 들어 있으면 그 크기와 맞는지도 본다. 예: 1080x1920.png, s24_1080x2340_t12.png)
출력: 해상도별 통과/실패와 수치 (표준 출력 + judge_result.json)

판정 항목 (GDD 18.1 T1의 세 가지만, 새 기준·임계값을 만들지 않았다):
  1. 정수 배율      : 테스트 프레임(270x480)이 가로·세로 같은 정수 배(s)로 그려졌다.
  2. 270폭 중앙 정렬 : 프레임의 왼쪽 여백과 오른쪽 여백이 같다. 남는 폭(W - 270*s)이 홀수면 1px 차이는 피할 수 없으므로 허용한다
                       (임계값이 아니라 정수 나눗셈의 성질이다).
  3. 반픽셀 어긋남 없음 : 프레임 안쪽의 각 s x s 블록(게임 픽셀 1칸) 안의 픽셀이 서로 정확히 같고(블록 불일치 0),
                       블록 중심 색의 집합에 없는 "중간색"이 경계에 섞여 있지 않다(중간색 0).
                       둘 다 "정확히 같다 / 0이다"로만 판정한다.

프레임 위치는 투명 여부나 배경색이 아니라 1px 테두리 색(팔레트 ink.outline)과 테스트 PNG의 구조로 찾는다:
  테스트 PNG의 테두리는 프레임 전체 높이(480칸)를 이어 가는 ink.outline 세로줄이다. 화면에서 ink.outline이 가장 길게 이어지는 세로 구간(길이 L)을
  가진 열 중 가장 왼쪽·오른쪽 열이 왼쪽·오른쪽 테두리이고, 프레임 높이 = L, 프레임 위쪽 = 그 구간의 시작이다.

측정값 (판정에서 제외, 출력만 한다): 원본 PNG를 s배로 키운 것과 비교한 "최대 채널 차"와 "다른 화면 픽셀 수".
  기기의 sRGB 변환 반올림 때문에 색이 1단계 달라도 판정에는 영향을 주지 않는다.

판정 대상이 아닌 것: 프레임 바깥 전부 (레터박스·위/아래 2px 띠·개발 빌드 워터마크·카메라 배경).
측정 필요(이 스크립트가 보지 않는 것): Screen Space-Camera UI, 카메라 스택·후처리, 비정수 배율의 부드러움(RetroAA 필터),
  입력 좌표, 노치·세이프 에어리어.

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
NOTE = ("※ 판정 대상은 프레임(270x480 x 배율) 안쪽뿐이다. 프레임 바깥(레터박스·위/아래 2px 띠·개발 빌드 워터마크·카메라 배경)은 판정하지 않는다. "
        "원본 PNG와의 색 차이는 측정값이며 판정에 쓰지 않는다.")


def longest_run_in_column(px, x, H, color):
    """열 x에서 color가 이어지는 가장 긴 구간을 (길이, 시작 y)로 돌려준다."""
    best, best_y, cur, start = 0, 0, 0, 0
    for y in range(H):
        if px[y][x] == color:
            if cur == 0:
                start = y
            cur += 1
            if cur > best:
                best, best_y = cur, start
        else:
            cur = 0
    return best, best_y


def find_frame(px, W, H, ink):
    """1px 테두리 색으로 프레임 상자 (x0, y0, x1, y1)를 찾는다. 못 찾으면 None."""
    # 후보 열: 맨 위 줄이 아니라 "ink.outline이 있는 열"만 훑는다 (전부 훑으면 느리다)
    cols = sorted({x for y in range(0, H, max(1, H // 64)) for x in range(W) if px[y][x] == ink})
    if not cols:
        return None
    runs = {x: longest_run_in_column(px, x, H, ink) for x in cols}
    L = max(r[0] for r in runs.values())
    edge = [x for x, r in runs.items() if r[0] == L]
    if L < 2 or not edge:
        return None
    x0, x1 = min(edge), max(edge)
    return x0, runs[x0][1], x1, runs[x0][1] + L - 1


def judge(path, src, ink):
    m = re.search(r"(\d+)x(\d+)(?:_[a-z0-9]+)?\.png$", os.path.basename(path))
    W, H, px = V.read_png(path)
    exp = (int(m.group(1)), int(m.group(2))) if m else (W, H)
    res = {"file": os.path.basename(path), "size": f"{W}x{H}", "size_ok": (W, H) == exp, "notes": []}

    box = find_frame(px, W, H, ink)
    if box is None:
        res.update(scale=None, scale_ok=False, centered_ok=False, mid_color_px=None, block_mismatch=None, passed=False)
        res["notes"].append("1px 테두리(ink.outline)를 찾지 못함")
        return res
    x0, y0, x1, y1 = box
    fw, fh = x1 - x0 + 1, y1 - y0 + 1
    res["frame_bbox"] = [x0, y0, x1, y1]

    # 1) 정수 배율
    sx, sy = fw / FW, fh / FH
    s = int(sx) if sx == int(sx) and sx == sy and sx >= 1 else None
    res["scale_measured"] = [round(sx, 4), round(sy, 4)]
    res["scale"] = s
    res["scale_ok"] = s is not None
    if s is None:
        res.update(centered_ok=False, mid_color_px=None, block_mismatch=None, passed=False)
        res["notes"].append(f"프레임 {fw}x{fh}px가 270x480의 같은 정수 배가 아님")
        return res

    # 2) 270폭 중앙 정렬
    left, right = x0, W - 1 - x1
    res["margins_lr"] = [left, right]
    res["margins_tb"] = [y0, H - 1 - y1]                       # 참고용 (GDD는 위 여백을 배경으로 채운다고만 정함)
    res["centered_ok"] = abs(left - right) <= (W - fw) % 2

    # 3) 반픽셀 어긋남 없음: 프레임 안쪽만 본다
    centers = set()                                            # 블록 중심 색의 집합
    for gy in range(FH):
        centers.update(px[y0 + gy * s + s // 2][x0 + s // 2:x0 + fw:s])
    block_mismatch = 0                                         # 블록 안에서 다른 색인 화면 픽셀 수
    mid = 0                                                    # 중심 색 집합에 없는 색의 화면 픽셀 수
    for gy in range(FH):
        base = px[y0 + gy * s][x0:x0 + fw]
        center_row = px[y0 + gy * s + s // 2][x0:x0 + fw]
        for k in range(s):
            row = px[y0 + gy * s + k][x0:x0 + fw]
            if row != base:                                    # 같은 블록 줄 안에서 세로로 다름
                block_mismatch += sum(1 for a, b in zip(row, base) if a != b)
            rep = [c for c in row[::s] for _ in range(s)]      # 가로로 s칸마다 같아야 한다
            if rep != row:
                block_mismatch += sum(1 for a, b in zip(row, rep) if a != b)
            if any(c not in centers for c in set(row)):
                mid += sum(1 for c in row if c not in centers)
    res["block_mismatch"] = block_mismatch
    res["mid_color_px"] = mid
    res["passed"] = res["size_ok"] and res["scale_ok"] and res["centered_ok"] and block_mismatch == 0 and mid == 0

    # 측정값 (판정 제외): 원본 PNG를 s배로 키운 것과 비교
    max_diff, diff_px = 0, 0
    for gy in range(FH):
        exp_row = [c for c in src[gy] for _ in range(s)]
        for k in range(s):
            row = px[y0 + gy * s + k][x0:x0 + fw]
            if row != exp_row:
                for a, b in zip(row, exp_row):
                    if a != b:
                        diff_px += 1
                        d = max(abs(a[i] - b[i]) for i in range(4))
                        if d > max_diff:
                            max_diff = d
    res["measured_vs_source"] = {"max_channel_diff": max_diff, "differing_px": diff_px}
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
    results = [judge(t, src, by_name["ink.outline"]) for t in targets]

    print("파일\t판정\t배율\t좌우 여백\t위/아래 여백\t블록 불일치 px\t중간색 px\t[측정] 최대 채널 차\t[측정] 다른 px\t비고")
    for r in results:
        mv = r.get("measured_vs_source", {})
        print("\t".join(str(x) for x in (
            r["file"], "통과" if r["passed"] else "실패", r.get("scale"), r.get("margins_lr"), r.get("margins_tb"),
            r.get("block_mismatch"), r.get("mid_color_px"), mv.get("max_channel_diff"), mv.get("differing_px"), "; ".join(r["notes"]))))
    print(NOTE)
    # 폴더를 주면 judge_result.json, PNG 한 장을 주면 <파일이름>_judge.json (이미 있는 judge_result.json을 덮어쓰지 않게)
    if len(argv) == 1 and not os.path.isdir(argv[0]):
        out = os.path.splitext(os.path.abspath(targets[0]))[0] + "_judge.json"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(targets[0])), "judge_result.json")
    json.dump(results, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("결과 파일:", out)
    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
