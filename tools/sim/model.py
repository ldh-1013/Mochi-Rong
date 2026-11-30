# -*- coding: utf-8 -*-
"""
모찌롱 경제 시뮬레이터 공통 모델 (GDD 7·8장, 17.11의 시작점)

표준 라이브러리만 쓴다 (pip 설치 없이 python tools/sim/<스크립트>.py 로 실행).
여기 있는 값은 GDD v1.2의 공식과 확정 수치다. 수치를 바꾸고 싶으면 이 파일의 상수만 고치고
exp_curve.py, econ.py, coin.py, burst.py를 다시 돌린다.

공통 가정 (표에도 적는다):
  - 한 판(모찌 1개) = 30초 (GDD 3.2: 숙련자 23초, 초보 32초)
  - 평균 별 = ★2 (★3 열은 따로 보여 준다)
  - 하루 플레이 = 20분(3세션), 헤비 유저 = 40분
  - EXP는 판매에서만 얻는다 (오프라인 EXP 0, GDD 8.5)
  - 레벨이 오르면 바로 승급한다고 가정한다 (Stage = 레벨 구간)
"""
import math

SEC_PER_MOCHI = 30           # 가정: 모찌 1개 30초
PLAY_MIN_PER_DAY = 20        # 기준 유저
HEAVY_MIN_PER_DAY = 40       # 헤비 유저
SALES_PER_DAY = PLAY_MIN_PER_DAY * 60 // SEC_PER_MOCHI      # 하루 판매 40개

STAGE_EXP = {1: 1.0, 2: 1.3, 3: 1.7, 4: 2.2, 5: 3.0}       # GDD 7.1 단계 EXP 배수
STAR_EXP = {1: 1.0, 2: 1.4, 3: 2.0}                         # 별 EXP 배수
STAR_PRICE = {1: 1.0, 2: 1.3, 3: 1.8}                       # 별 가격 배수 (4.0.2)
STAGE_PRICE = {1: 1, 2: 4, 3: 16, 4: 64, 5: 256}            # 가게 단계 가격 배수 (7.2)
STAGE_CAP = {1: 10, 2: 20, 3: 30, 4: 40, 5: 50}             # 강화 레벨 상한 (7.2)
MAX_LEVEL = 60


def stage_of(level):
    """레벨 → Stage (7.2: 1~9 / 10~19 / 20~34 / 35~49 / 50~60)"""
    return 1 if level < 10 else 2 if level < 20 else 3 if level < 35 else 4 if level < 50 else 5


def exp_per_sale(stage, star=2):
    """판매 1건당 EXP (7.1)"""
    return round(8 * STAR_EXP[star] * STAGE_EXP[stage])


# ---------------- EXP 곡선: EXP_to_next(L) = round(C[Stage(L)] × L^POW) ----------------
POW = 1.35
CURRENT_C = {s: 20.0 for s in range(1, 6)}                  # 현재 GDD 공식 (20 × L^1.35, 구간 계수 없음)


# 초반 보정: 공식만 쓰면 Lv1~3이 판매 1~2건에 끝나 첫 5분 시나리오(15.2: Lv2는 3:30)와 어긋난다.
# 튜토리얼 첫 판매 ★3 강제 = 16 EXP, 둘째 판매 ★2 = 11 EXP → 합 27 ≥ 26 이라 Lv2는 둘째 판매 직후(약 3분)에 온다.
# 바닥값이라 공식 값이 더 크면 공식을 쓴다 (레벨이 오를수록 필요 EXP가 줄어드는 일이 없게).
EARLY_FLOOR = {1: 26, 2: 30, 3: 34, 4: 38, 5: 42}


def exp_to_next_old(level):
    """현재 GDD 7.1 공식 (비교용)"""
    return round(20 * level ** POW)


def exp_to_next(level, C):
    f = round(C[stage_of(level)] * level ** POW)
    return max(f, EARLY_FLOOR.get(level, 0))


def sales_to_level(target, C, star=2):
    """Lv1에서 target 레벨에 도달하기까지 필요한 판매 수 (연속값)"""
    n = 0.0
    for L in range(1, target):
        n += exp_to_next(L, C) / exp_per_sale(stage_of(L), star)
    return n


def minutes_to_level(target, C, star=2):
    return sales_to_level(target, C, star) * SEC_PER_MOCHI / 60


# ---------------- 가격 모델 ----------------
# 단계별 '전형적인 주문'의 재료 가격 합 (5.2 재료 표 평균, 토핑은 40% 확률)
TYPICAL_BASE = {1: 52, 2: 100, 3: 113, 4: 120, 5: 127}
NAMED_AVG = 1.14            # 일반 손님 네임드 70% × 1.2 (6.2) → 평균 1.14
TIP_RATE = 0.09             # 팁 ≈ 판매가 × 0.15 × 만족도 평균 0.61 (6.4)


def price_upgrade_mult(stage):
    """가격표(S4) 강화 평균 레벨 = Stage 구간의 중간 → +2%/Lv (4.0.2)"""
    lo = STAGE_CAP[stage - 1] if stage > 1 else 0
    lv = lo + (STAGE_CAP[stage] - lo) / 2
    return 1 + 0.02 * min(lv, 50)


def avg_price(stage, star=2):
    """그 Stage의 평균 판매가(SP). 4.0.2 공식의 평균 근사"""
    return (TYPICAL_BASE[stage] * STAR_PRICE[star] * NAMED_AVG
            * price_upgrade_mult(stage) * STAGE_PRICE[stage])


def gold_per_sale(stage, star=2):
    return avg_price(stage, star) * (1 + TIP_RATE)


# Stage별 '단가' = 1 SP의 골드값. 고정 표값이다 (GDD 8.2). 가격표 강화·별·네임드로 실제 평균 판매가가 달라져도 바뀌지 않는다.
# 값은 위 평균 판매가 모델(avg_price)을 반올림한 것이다. 비용(SP 단위) × UNIT[Stage] = 골드.
UNIT = {1: 85, 2: 771, 3: 4020, 4: 19400, 5: 91600}


def fmt(x, digits=3):
    """큰 수 표기 (8.1): 1.23K / 1.23M …"""
    for unit, div in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(x) >= div:
            return f"{x / div:.{digits - 1}f}{unit}"
    return f"{x:,.0f}"


def table(headers, rows, aligns=None):
    """마크다운 표 문자열"""
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)
