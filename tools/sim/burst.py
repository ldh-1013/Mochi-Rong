# -*- coding: utf-8 -*-
"""
속 넣기 터짐 기준(F5)과 Lv10~19 반복 변주(F7) 계산
실행: python tools/sim/burst.py

터짐 기준(GDD 4.3.3): 현재 burstRisk = clamp((fill - 1.08) × 4, 0, 0.9)  → 합격 상한이 1.05 + 0.004 × C2Lv (최대 1.17)까지 넓어지면
'100점을 받고도 터지는' 구간이 생긴다. 확정: 터짐 시작 = 합격 상한 + 0.05 (특수 요청은 그 요청의 목표 구간 상한 기준). 마진은 0.05로 확정.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *
from exp_curve import solve

BAND_LO, BAND_HI = 0.85, 1.05
C2_PER_LV = 0.004
OLD_THR = 1.08
MARGIN = 0.05                       # 확정: 터짐 시작 = 상한 + 0.05
FILL_SPEED = lambda f: 0.30 + 0.20 * min(f, 1.0)      # 4.3.3: lerp(0.30, 0.50, fill) /초 (fill 1.0 초과분은 0.50 유지)


def band_hi(c2, hi=BAND_HI):
    return hi + C2_PER_LV * c2


def risk(fill, thr):
    return min(0.9, max(0.0, (fill - thr) * 4))


def score(fill, lo, hi):
    if fill < lo:
        return 100 * (fill / lo) ** 2
    if fill <= hi:
        return 100.0
    return max(0.0, 100 - (fill - hi) * 300)


def expected_burst(mu, sigma_s, thr):
    """손을 뗀 시각 오차(초)가 정규분포일 때 평균 터짐 확률. 목표 fill = mu, fill 오차 = 시간 오차 × fill 속도"""
    sigma = sigma_s * FILL_SPEED(mu)
    n, tot = 4000, 0.0
    for i in range(n):
        z = -5 + 10 * (i + 0.5) / n
        w = math.exp(-z * z / 2) / math.sqrt(2 * math.pi) * (10 / n)
        tot += w * risk(mu + z * sigma, thr)
    return tot


DOUGH_SHIFT = {"단단": -0.10, "보통": 0.0, "말랑": +0.10}   # 반죽 상태가 속 넣기 합격 구간을 옮기는 양 (GDD 4.3.3)


def print_dough():
    """반죽 상태 (Lv26~): 속 넣기 합격 구간 [하한, 상한]이 통째로 ±0.1 이동. 터짐 시작 = (이동한 합격 상한) + 0.05"""
    print("\n## 반죽 상태 변주 (Lv26~): 합격 구간 ±0.1 이동 → 터짐 시작도 같이 이동\n")
    print("규칙: 합격 구간 = (요청별 기본 구간 + 반죽 이동) ± 넉넉한 손 보정, 터짐 시작 = 그 합격 상한 + 0.05. "
          "퍼펙트 = 구간 중앙 ±0.05도 같이 움직인다.\n")
    rows, bad = [], 0
    for state, sh in DOUGH_SHIFT.items():
        for name, lo, hi in (("보통", BAND_LO, BAND_HI), ("크게", 1.00, 1.20), ("달지 않게", 0.70, 0.90)):
            for c2 in (0, 30):
                lo_s, hi_s = lo + sh - C2_PER_LV * c2, hi + sh + C2_PER_LV * c2
                thr = hi_s + MARGIN
                r_hi = risk(hi_s, thr)                              # 합격 상한(100점의 끝)에서 터질 확률
                r_top = max(risk(f, thr) for f in (lo_s + i * (hi_s - lo_s) / 100 for i in range(101)))   # 구간 안 어디서든
                ok = r_hi == 0 and r_top == 0 and score(hi_s, lo_s, hi_s) == 100
                bad += 0 if ok else 1
                rows.append((state, name, c2, f"{lo_s:.2f} ~ {hi_s:.2f}", f"{thr:.2f}", f"{r_top:.0%}", "✅" if ok else "❌"))
    print(table(["반죽", "요청", "넉넉한 손 Lv", "합격 구간 (100점)", "터짐 시작", "100점 구간에서 터질 확률", "0%"], rows))
    print(f"\n100점 구간 안에서 터지는 경우: {'없음 (전부 0%)' if not bad else str(bad) + '건 있음 ❌'}")
    # 평균 터짐 확률: 합격 구간 중앙 가까이를 노리는 플레이 (중앙 = 상한 − 0.10, 퍼펙트 중앙은 상한보다 낮다)
    print("\n실력별 평균 터짐 확률 (보통 요청, 구간 중앙 노림: fill = 합격 상한 − 0.10, 손 뗀 시각이 ±σ로 흔들림):\n")
    rows = []
    for label, sigma in (("잘함 σ=80ms", 0.08), ("보통 σ=150ms", 0.15), ("서툼 σ=250ms", 0.25)):
        cells = [label]
        for state, sh in DOUGH_SHIFT.items():
            hi_s = BAND_HI + sh
            cells.append(f"{expected_burst(hi_s - 0.10, sigma, hi_s + MARGIN):.2%}")
        rows.append(tuple(cells))
    print(table(["실력", "단단 (−0.1)", "보통", "말랑 (+0.1)"], rows))
    print("\n단단한 반죽은 목표 fill이 낮아져(0.75~0.95) fill 속도 보정(0.30 + 0.20 × fill)도 느려서 시간 여유가 오히려 커집니다. 말랑한 반죽은 반대로 약간 빡빡합니다.")


def main():
    print("## F5 터짐 기준\n")
    print("현재: 터짐 시작 fill 1.08 고정 (합격 구간 1.05가 넉넉한 손 Lv30에서 1.17까지 넓어져도 1.08에서 터짐 시작)")
    print(f"확정: 터짐 시작 = 합격 상한 + {MARGIN}. '크게'는 목표 구간 [1.00, 1.20] 상한 기준, '달지 않게' [0.70, 0.90] 상한 기준\n")
    rows = []
    for c2 in (0, 5, 10, 15, 20, 25, 30):
        hi = band_hi(c2)
        old_at_hi = risk(hi, OLD_THR)
        rows.append((c2, f"{BAND_LO - C2_PER_LV * c2:.2f} ~ {hi:.2f}", f"{old_at_hi:.0%}", f"{OLD_THR:.2f}", f"{hi + MARGIN:.2f}",
                     f"{risk(hi, hi + MARGIN):.0%}", f"{score(hi + MARGIN, 0, hi):.0f}점"))
    print(table(["넉넉한 손 Lv", "합격 구간", "현재: 100점(상한)에서 터질 확률", "현재 터짐 시작", "제안 터짐 시작", "제안: 100점(상한)에서 터질 확률",
                 "제안: 터짐 시작 직전 점수"], rows))

    print("\n### 특수 요청 (넉넉한 손 Lv0 / Lv30)\n")
    rows = []
    for name, lo, hi in (("보통", BAND_LO, BAND_HI), ("크게", 1.00, 1.20), ("달지 않게", 0.70, 0.90)):
        for c2 in (0, 30):
            h = band_hi(c2, hi)
            rows.append((name, c2, f"{lo - C2_PER_LV * c2:.2f} ~ {h:.2f}", f"{risk(h, OLD_THR):.0%}", f"{risk(h, h + MARGIN):.0%}",
                         "✅" if risk(h, h + MARGIN) == 0 else "❌"))
    print(table(["요청", "Lv", "목표 구간", "현재: 상한에서 터질 확률", "제안: 상한에서 터질 확률", "목표 0%"], rows))

    print("\n### 플레이 실력별 평균 터짐 확률 (손 뗀 시각이 ±σ초로 흔들린다고 가정, 합격 구간 중앙 가까이를 노림)\n")
    print("노리는 fill = 퍼펙트 중앙 0.95 (넉넉한 손 Lv에 따라 합격 상한이 달라지므로 터짐 시작도 달라짐)\n")
    rows = []
    for label, sigma in (("잘함 σ=80ms", 0.08), ("보통 σ=150ms", 0.15), ("서툼 σ=250ms", 0.25)):
        r = [label]
        for c2 in (0, 15, 30):
            hi = band_hi(c2)
            r.append(f"{expected_burst(0.95, sigma, OLD_THR):.2%} → {expected_burst(0.95, sigma, hi + MARGIN):.2%}")
        rows.append(tuple(r))
    print(table(["실력", "Lv0 (현재 → 제안)", "Lv15", "Lv30"], rows))

    print("\n### 마진 +0.03이 시간으로 얼마인가 (사람의 반응 여유)\n")
    rows = []
    for m in (0.03, 0.05, 0.08):   # 0.05 확정, 나머지는 비교용
        ms = lambda f: m / FILL_SPEED(f) * 1000
        rows.append((f"+{m:.2f}", f"{ms(0.95):.0f} ms", f"점수 {score(1.05 + m, 0, 1.05):.0f}점",
                     f"{expected_burst(0.95, 0.15, 1.05 + m):.2%}", f"{expected_burst(0.95, 0.25, 1.05 + m):.2%}"))
    print(table(["마진", "상한 → 터짐 시작까지 시간(fill 0.95 속도)", "터짐 시작 직전 점수", "보통(150ms) 터짐", "서툼(250ms) 터짐"], rows))
    print("\n'잘한 플레이(100점 구간)가 터지는 일 0%'는 성립합니다 (100점 구간 안에서는 확률 0). 마진 0.05는 약 100ms입니다.")

    # ---------------- F7 ----------------
    C = solve()
    print("\n## F7 Lv10~19 반복 변주\n")
    cum, rows_lv = 0.0, {}
    for L in range(10, 20):
        cum += exp_to_next(L, C) / exp_per_sale(stage_of(L), 2)
        rows_lv[L + 1] = cum                       # Lv(L+1)에 도달할 때까지의 Stage 2 누적 판매
    print(f"Stage 2(Lv10→20) 판매 약 {cum:.0f}개 (★2, 30초/개 → 약 {cum / 2:.0f}분). 레벨별 도달 누적 판매:\n")
    print(table(["도달", "Lv10부터 누적 판매", "누적 분"], [(f"Lv{L}", f"{v:.0f}", f"{v / 2:.0f}분") for L, v in rows_lv.items()]))
    print("\n새 조작·규칙이 나오는 시점 (판매 개수 간격이 작을수록 반복이 덜 지루함. 목표: 새 규칙 사이 간격 ≤ 30판매 ≈ 15분)\n")
    cur = [(10, "2층 속 (속 A + 속 B)"), (20, "특수 요청 '달지 않게/크게'"), (22, "대각선 컷")]       # 현재 GDD: Lv10~19에는 Lv10 하나뿐
    prop = [(10, "2층 속 (속 A + 속 B)"), (12, "특수 요청 '달지 않게/크게' (현재 Lv20)"), (14, "대각선 컷 (현재 Lv22)"),
            (16, "감싸기 포인트 6개 (현재 Lv25)"), (17, "대량 주문 손님 (연속 3~5개)"), (19, "곰돌: 같은 모찌 3개 주문 (MVP 단골)")]
    def at(L):
        return rows_lv.get(L, 0.0) if L > 10 else 0.0
    def gaps(lst):
        pts = [at(L) for L, _ in lst if 10 <= L < 20]
        pts = sorted(set(pts))
        g = [b - a for a, b in zip(pts, pts[1:])]
        g.append(rows_lv[20] - pts[-1])
        return pts, g
    for name, lst in (("현재", [x for x in cur if x[0] < 20 or True]), ("제안", prop)):
        in_range = [(L, t) for L, t in lst if 10 <= L < 20]
        pts, g = gaps(lst)
        print(f"- **{name}**: Lv10~19 안의 새 규칙 {len(in_range)}개, 가장 긴 공백 {max(g):.0f}판매 (약 {max(g) / 2:.0f}분)")
    print()
    print(table(["Lv", "새 조작·규칙 (제안)", "Lv10부터 누적 판매", "직전 규칙과 간격(판매)"],
                [(L, t, f"{at(L):.0f}", f"{at(L) - (at(prop[i - 1][0]) if i else 0):.0f}") for i, (L, t) in enumerate(prop)]))
    print("\n그 밖의 변주 후보 (데이터로 정할 수 있는 것):")
    print("- 대량 주문 등장 Lv: 현재 명시 없음 → Lv17 (특수 손님 2%, 6.6)")
    print("- 손님 '이어 만들기' 콤보 보너스는 새 규칙이 아니라 점수 표시 변주라 제외")
    print("- 사건 E10(Lv12), E05(Lv14), E08(Lv16)은 이미 Lv10~19에 있어 이야기 변주는 충분함")
    print("- 새 조작 후보(미정): 속 넣기 2층의 B 위치 놓기 목표 원 반지름 8→6px (Lv16), 치대기 '역방향 전환' 구간 표시 (Lv18)")


if __name__ == "__main__":
    main()
    print_dough()
