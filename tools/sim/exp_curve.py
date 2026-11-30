# -*- coding: utf-8 -*-
"""
EXP 곡선 구간별 계수 풀이 + 진행 시간 표 (5단계 F3)
실행: python tools/sim/exp_curve.py

EXP_to_next(L) = round(C[Stage(L)] × L^1.35)  — 계수 C를 Stage마다 따로 둔다.
목표(하루 20분, ★2, 모찌당 30초): Lv10 약 20분, Lv20 약 115분, Lv34 약 420분, Lv49 약 950분(보간), Lv60 약 1,600분.
계수는 위 목표를 정확히 맞추도록 Stage 1부터 차례로 이분 탐색으로 푼다.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *

TARGET_MIN = {10: 20, 20: 115, 34: 420, 49: 950, 60: 1600}      # 누적 분 (49는 34와 60 사이 보간)


def solve(target_min=TARGET_MIN):
    """Stage 1부터 순서대로 C를 풀어 목표 레벨 도달 시간을 맞춘다."""
    C = dict(CURRENT_C)
    order = [(10, 1), (20, 2), (34, 3), (49, 4), (60, 5)]       # (목표 레벨, 그 구간을 지배하는 Stage)
    for lv, st in order:
        lo, hi = 0.05, 200.0
        for _ in range(80):
            mid = (lo + hi) / 2
            C[st] = mid
            if minutes_to_level(lv, C) < target_min[lv]:
                lo = mid
            else:
                hi = mid
        C[st] = round((lo + hi) / 2, 2)
    return C


if __name__ == "__main__":
    C = solve()
    if "--table" in sys.argv:                       # Lv1~60 레벨별 EXP 표 (GDD 7.1 데이터 정본)
        print("Lv,exp_to_next,cumulative_exp,stage")
        cum = 0
        for L in range(1, MAX_LEVEL + 1):
            e = exp_to_next(L, C) if L < MAX_LEVEL else 0
            print(f"{L},{e},{cum},{stage_of(L)}")
            cum += e
        sys.exit(0)
    print("## 구간별 계수 (EXP_to_next(L) = round(C × L^1.35))\n")
    print(table(["Stage", "레벨 구간", "현재 C", "제안 C"],
                [(s, {1: "1~9", 2: "10~19", 3: "20~34", 4: "35~49", 5: "50~59"}[s], 20, C[s]) for s in range(1, 6)]))

    print("\n## 도달 시간 (분 / 일). 가정: 모찌 30초, 하루 20분(기준)·40분(헤비)\n")
    rows = []
    for lv, goal in [(5, "첫 세션(7분) 안"), (8, ""), (10, "첫날(약 20분) 안"), (20, "110~120분(5~6일)"),
                     (34, "400~440분(약 3주)"), (49, "(보간) 약 950분"), (60, "1,400~1,800분")]:
        m2, m3 = minutes_to_level(lv, C), minutes_to_level(lv, C, 3)
        mc = sum(exp_to_next_old(L) / exp_per_sale(stage_of(L), 2) for L in range(1, lv)) * 0.5
        tgt = {5: 7, 10: 20, 20: 117, 34: 420, 60: 1600}.get(lv)
        ok = ""
        if lv == 5: ok = "✅" if m2 <= 7 else "❌"
        elif lv == 10: ok = "✅" if m2 <= 20.5 else "❌"
        elif lv == 20: ok = "✅" if 110 <= m2 <= 120 else "❌"
        elif lv == 34: ok = "✅" if 400 <= m2 <= 440 else "❌"
        elif lv == 60: ok = "✅" if 1400 <= m2 <= 1800 else "❌"
        rows.append((f"Lv{lv}", goal, f"{mc:.0f}분", f"{m2:.1f}분", f"{m2 / 20:.1f}일", f"{m2 / 40:.1f}일",
                     f"{m3:.1f}분 ({m3 / 20:.1f}일)", ok))
    print(table(["도달", "목표", "현재 공식(★2)", "제안(★2) 분", "일(20분/일)", "일(헤비 40분/일)", "★3 분(일)", "달성"], rows))

    print("\n## 레벨별 EXP와 레벨업까지 판매 개수 (★2 / ★3)\n")
    rows = []
    for L in list(range(1, 11)) + [12, 14, 15, 17, 19, 20, 22, 25, 28, 30, 33, 34, 35, 40, 45, 49, 50, 55, 59]:
        e = exp_to_next(L, C)
        s = stage_of(L)
        rows.append((L, s, e, exp_to_next_old(L), exp_per_sale(s, 2), f"{e / exp_per_sale(s, 2):.1f}",
                     f"{e / exp_per_sale(s, 3):.1f}"))
    print(table(["Lv", "Stage", "제안 EXP", "현재 EXP", "★2 판매당 EXP", "필요 판매(★2)", "필요 판매(★3)"], rows))

    print("\n## 누적 판매 수와 Stage별 소요\n")
    rows = []
    prev = 0
    for lv in (5, 10, 20, 34, 49, 60):
        s2 = sales_to_level(lv, C)
        rows.append((f"Lv{lv}", f"{s2:.0f}", f"{s2 - prev:.0f}", f"{s2 * 0.5:.0f}분"))
        prev = s2
    print(table(["도달", "누적 판매(★2)", "직전 구간 판매", "누적 분"], rows))
    print("\n※ Lv49 목표 950분은 Lv34(420분)와 Lv60(1,600분) 사이를 이은 제 보간값입니다 (요청 목표에는 없음).")
