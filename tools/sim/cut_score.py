# -*- coding: utf-8 -*-
"""
자르기 점수 분포와 '자동 완료 점수' 안전성 검사 (GDD 4.5.3)
실행: python tools/sim/cut_score.py

자르기 점수 = straight × 0.6 + speed × 0.4
  straight = clamp(1 − dev/tol, 0, 1) × 100   (dev = 경로 평균 편차 px, tol = 10 + 0.5 × '예리한 칼' Lv)
  speed    = 속도 < 120 → 40 / < 250 → 70 / 250~700 → 100 / > 700 → 85
2번 다시 시도한 뒤에도 미달이면 자동 완료. 그 점수가 정상 컷이 흔히 받는 낮은 점수보다 높으면
'일부러 실패하는 게 이득'이 되므로, 정상 컷 점수 분포의 하위 10%보다 낮아야 한다.

플레이어 모델(가정, 시드 고정):
  dev  ~ 반정규분포(스케일 σ_dev px)      잘함 2 / 보통 4 / 서툼 7
  속도 ~ 로그정규(중앙값 m px/s, σ=0.5)    빠른 손 450 / 보통 330 / 조심스러운 손 220
"""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import table

TOL0 = 10.0


def speed_score(v):
    return 40 if v < 120 else 70 if v < 250 else 100 if v <= 700 else 85


def cut_score(dev, v, tol):
    return max(0.0, min(1.0, 1 - dev / tol)) * 100 * 0.6 + speed_score(v) * 0.4


def sample(n, sigma_dev, med_v, tol, rng):
    out = []
    for _ in range(n):
        dev = abs(rng.gauss(0, sigma_dev))
        v = med_v * math.exp(rng.gauss(0, 0.5))
        out.append(cut_score(dev, v, tol))
    return sorted(out)


def pct(xs, q):
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def main():
    rng = random.Random(20261201)
    N = 200000
    print("## 정상 컷 점수 분포 (예리한 칼 Lv0, tol 10px)\n")
    rows, p10s = [], []
    for name, sd in (("잘함", 2), ("보통", 4), ("서툼", 7)):
        for vname, vm in (("빠른 손", 450), ("보통 손", 330), ("조심스러운 손", 220)):
            xs = sample(N, sd, vm, TOL0, rng)
            p10s.append(pct(xs, .10))
            rows.append((f"{name} / {vname}", f"{pct(xs, .10):.0f}", f"{pct(xs, .25):.0f}", f"{pct(xs, .50):.0f}", f"{pct(xs, .90):.0f}",
                         f"{sum(1 for x in xs if x < 60) / len(xs):.0%}", f"{sum(1 for x in xs if x < 70) / len(xs):.0%}"))
    print(table(["플레이어", "하위 10%", "하위 25%", "중앙값", "상위 10%", "60점 미만 비율", "70점 미만 비율"], rows))
    # 전체 혼합: 잘함 25% / 보통 50% / 서툼 25%, 속도 빠른 25% / 보통 50% / 조심 25%
    mix = []
    for sd, ws in ((2, .25), (4, .5), (7, .25)):
        for vm, wv in ((450, .25), (330, .5), (220, .25)):
            mix += sample(int(N * ws * wv * 3), sd, vm, TOL0, rng)
    mix.sort()
    p10 = pct(mix, .10)
    print(f"\n혼합(잘함 25% / 보통 50% / 서툼 25% × 속도 25/50/25): 하위 10% = {p10:.0f}, 하위 5% = {pct(mix, .05):.0f}, "
          f"60점 미만 {sum(1 for x in mix if x < 60) / len(mix):.0%}, 70점 미만 {sum(1 for x in mix if x < 70) / len(mix):.0%}")
    print("\n## 자동 완료 점수 후보 비교\n")
    cands = [60, 55, 50, 45, 40]
    rows = []
    for c in cands:
        worse_than = sum(1 for x in mix if x < c) / len(mix)
        rows.append((c, f"{worse_than:.0%}", "이득 없음 ✅" if c <= round((p10 - 10) / 5) * 5 else "일부러 실패가 이득일 수 있음 ❌"))
    print(table(["자동 완료 점수", "정상 컷 중 그보다 낮은 비율", f"기준: 하위 10%({p10:.0f}) − 10 = {p10 - 10:.0f} → 5점 단위 {round((p10 - 10) / 5) * 5} 이하"], rows))
    print(f"\n제안 기준값 = 하위 10% − 10 = {p10 - 10:.0f}점 (정수로 {int(round((p10 - 10) / 5) * 5)}점)")


if __name__ == "__main__":
    main()
