# -*- coding: utf-8 -*-
"""
v0.4 광고 골드 + 시청률 가정 시뮬레이터 (수익화 v0.4 2.3, 3.5, 5.1, 7.2, 7.4)
실행: python tools/sim/income_v04.py [rates|gold|accel|all]

무엇을 하나:
  1) rates : 광고 위치별 "시청률 가정"을 정하고, 그 가정에서 광고 시청자 1명이 하루 몇 편을 보는지,
             젬을 하루 몇 개 얻는지 계산한다. → KPI(1인당 5~7편)와 수익 추정(7.4의 1인당 6편)이 서로 맞는지 확인.
  2) gold  : 보상형 광고로 생기는 골드(오프라인·팁·골드 부족 보충·광고 코인 + v0.4에 새로 생긴
             대량 주문·사건·출석 2배)를 Stage별 하루 총수입과 비교한다.
  3) accel : v0.3이 약속한 "진행 가속 2배 이내"가 v0.4에서도 지켜지는지, 광고를 한도까지 다 보고
             코인 팩까지 상한으로 사는 최악의 경우로 확인한다.

기존 econ.py·income.py·econ_v04.py는 바꾸지 않는다. 총수입 모델(오프라인·퀘스트·출석·사건·주문표)과
코인 팩 D 정의는 econ.py에서 그대로 가져온다.

핵심 사실 (GDD 8.5·17.11): EXP는 판매에서만 얻는다. 그래서 광고 골드는 레벨·Stage 진행(= 1.0 콘텐츠를
보는 속도)을 빠르게 하지 않는다. 골드가 빨라지는 것은 강화·조수·연구·장식을 사는 속도뿐이다.
→ 1.0 콘텐츠 소진 리스크(GDD 19장 #16)는 광고 골드로 커지지 않는다.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *
import econ as E
import econ_v04 as V
from econ import D0, off_day, quest_day, ATT_DAY, EVENTS_DAY, ORDER_DAY, LV_SUM, QUEST, total_income

# =============================== 광고 위치별 값 (수익화 v0.4 5.1) ===============================
# 하루에 그 광고를 볼 "기회" 수 = min(일일 한도, 그 상황이 실제로 생기는 횟수)
# Stage 2~3 기준. 대량 주문은 Lv17부터라 Stage 2 후반부터 생긴다.
BULK_PER_DAY = 0.8        # 대량 주문 손님 2% (GDD 6.1) × 하루 손님 약 40명 = 0.8회 (한 번에 3~5개 주문)
BULK_SIZE = 4             # 대량 주문 평균 개수 (3~5)
BULK_BONUS = 0.5          # 완료 보너스 = 판매가 합계 × 0.5 (GDD 6.2.1). 광고 2배는 이 "보너스"만 2배로 한다
EVENT_GOLD = 2.0          # 사건 1회 평균 골드 +2 SP (GDD 9.2 임시값). 광고 2배는 "얻는 골드"만 2배 (잃는 선택지는 2배 없음)
TIP_PER_SALE = TIP_RATE   # 팁 = 판매가 × 0.09 → SP 단위로 0.09 (1 SP = 평균 판매가)
TIP_GOLDEN = 5            # 금빛 손님은 팁 ×5 (GDD 6.6). 팁 2배 광고는 금빛 손님 때 자주 뜬다
ATT_SP_WEEK = 5 + 10 + 15 # 출석 1·4·6일차 골드 (GDD 10.6). 3일차 장식 상자는 골드가 아니다

# (이름, 일일 한도, 하루 기회, 시청률 가정, 젬, 골드 계산 함수 키)
#   시청률 = "광고를 보는 사람"이 그 버튼이 떴을 때 실제로 누르는 비율 (가정, 소프트런칭 `ad_offer`→`ad_complete`로 교체)
#   고른 기준: 손해 없이 보상이 큰 것(오프라인 2배·출석·선물)은 높게, 흐름 중간에 뜨는 것(팁·인기 폭발)은 낮게,
#             사용자가 직접 찾아가는 것(스킨·코인)은 중간. 합계가 KPI 가운데(1인당 하루 6편)에 오도록 맞췄다.
PLACEMENTS = [
    ("오프라인 보상 2배",   1,  1.0,  0.80, 0, "offline"),
    ("인기 폭발 타임",      3,  3.0,  0.15, 0, None),        # 손님 수가 늘어 판매가 늘지만 EXP·판매 모델은 burst.py 소관. 여기서는 편수만 센다
    ("팁 2배",             5,  5.0,  0.12, 0, "tip"),
    ("레벨업 보상 2배",     99, 0.5,  0.70, 1, None),        # Stage 2~3은 하루 약 0.5레벨. 젬 +1 (10의 배수는 +5)
    ("무료 말랑젬",         3,  3.0,  0.60, 2, None),
    ("골드 부족 보충",      3,  3.0,  0.15, 0, "refill"),
    ("스킨 광고 해금",      2,  2.0,  0.50, 2, None),        # 2젬 상당 (스킨 전용)
    ("광고로 코인 받기",     1,  1.0,  0.50, 0, "coin"),
    ("출석 보상 2배",       1,  4 / 7, 0.80, 0, "attendance"),
    ("대량 주문 보상 2배",  2,  BULK_PER_DAY, 0.50, 0, "bulk"),
    ("사건 보상 2배",       2,  2.0,  0.40, 0, "event"),     # 사건 하루 3회 중 2회까지
    ("선물 (첫 주·승급)",   1,  0.0,  1.00, 0, None),        # 일회성. 정상 상태에서는 0
    ("광고 휴식",          3,  1.0,  0.25, 0, None),        # 전면광고가 하루 2~3회 나올 때 그중 일부를 휴식으로 바꾼다고 가정
]
# 수익화 7.2 KPI: 광고 시청자 1인당 하루 6~9편.
# v0.4 1차의 "5~7편"은 위치별 근거 없이 잡은 값이었다. 위 위치별 시청률 가정의 합(약 7.9편)을 가운데에 두도록 고쳤다.
KPI_ADS = (6, 9)
REVENUE_ADS = 8           # 수익화 7.4 수익 추정에 쓰는 1인당 보상형 편수 (위 합계 7.9를 반올림)
GOLD_SOFT_CAP = 0.20      # 기준(소프트): 가정 시청률에서 광고 골드 합계가 하루 총수입의 +20% 이내
ACCEL_HARD_CAP = 2.0      # 기준(하드): 이론 상한에서도 진행 가속 2배 이내 (v0.3 3.5의 약속)


def opportunities(cap, chances):
    """하루에 실제로 볼 수 있는 최대 편수 = 한도와 기회 중 작은 값"""
    return min(cap, chances)


def gold_of(key, stage, d):
    """광고 1편이 주는 골드(SP). d = 코인 팩 D (판매 수입 기준, 제한 후)"""
    if key == "offline":                                    # 가장 긴 복귀 1번을 2배 (econ.off_day의 ad_double과 같은 정의)
        lv = LV_SUM[stage]
        return off_day(lv, 8, ad_double=True) - off_day(lv, 8)
    if key == "tip":                                        # 다음 5명 팁 2배. 5명 중 1명은 금빛 손님이라고 보고 평균을 잡는다
        return (4 * TIP_PER_SALE + TIP_GOLDEN * TIP_PER_SALE)
    if key == "refill":                                     # 부족분 ≤ D의 10% (평균은 절반으로 본다)
        return 0.05 * d
    if key == "coin":                                       # D의 15%
        return 0.15 * d
    if key == "attendance":                                 # 그날 출석 골드 1번 더 (1·4·6일차 평균)
        return ATT_SP_WEEK / 3
    if key == "bulk":                                       # 완료 보너스(판매가 합계 × 0.5)를 한 번 더
        return BULK_SIZE * BULK_BONUS
    if key == "event":                                      # 사건 1회 골드를 한 번 더
        return EVENT_GOLD
    return 0.0


def daily_ads(rate_mode):
    """rate_mode = 'typ'(가정 시청률) / 'max'(모든 버튼을 다 누름). 위치별 (편수, 젬)"""
    rows = []
    for name, cap, ch, rate, gem, key in PLACEMENTS:
        n = opportunities(cap, ch) * (rate if rate_mode == "typ" else 1.0)
        rows.append((name, n, n * gem, key))
    return rows


def ad_gold(stage, d, rate_mode, only=None):
    """광고로 생기는 하루 골드(SP). only = 골드 키 집합 (예: v0.4에서 새로 생긴 것만)"""
    tot = 0.0
    for name, n, gem, key in daily_ads(rate_mode):
        if key and (only is None or key in only):
            tot += n * gold_of(key, stage, d)
    return tot


V03_KEYS = {"offline", "tip", "refill"}                    # v0.3에도 있던 골드 광고
V04_NEW = {"coin", "attendance", "bulk", "event"}          # v0.4에서 새로 생긴 골드 광고


def table(head, rows):
    out = ["| " + " | ".join(map(str, head)) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    return "\n".join(out)


def print_rates():
    print("## 1) 시청률 가정과 광고 시청자 1인당 하루 광고 편수\n")
    rows, tot_n, tot_g, max_n = [], 0, 0, 0
    mx = {r[0]: r[1] for r in daily_ads("max")}
    for (name, cap, ch, rate, gem, key), (_, n, g, _) in zip(PLACEMENTS, daily_ads("typ")):
        rows.append((name, cap if cap < 99 else "레벨업마다", f"{opportunities(cap, ch):.2f}", f"{rate:.0%}", f"{n:.2f}", f"{mx[name]:.2f}"))
        tot_n += n; tot_g += g; max_n += mx[name]
    rows.append(("**합계**", "", "", "", f"**{tot_n:.1f}**", f"**{max_n:.1f}**"))
    print(table(["위치", "일일 한도", "하루 기회", "시청률(가정)", "하루 편수(가정)", "하루 편수(전부 누름)"], rows))
    ok = KPI_ADS[0] <= tot_n <= KPI_ADS[1]
    print(f"\n- 가정 시청률에서 광고 시청자 1인당 하루 **{tot_n:.1f}편** → KPI {KPI_ADS[0]}~{KPI_ADS[1]}편 {'✅' if ok else '❌'}, 수익 추정 7.4의 1인당 {REVENUE_ADS}편과 {'맞음 ✅' if abs(tot_n - REVENUE_ADS) <= 0.5 else '다름 ❌'}")
    print(f"- 모든 버튼을 다 누르면 하루 최대 {max_n:.1f}편 (상한)")

    # 가정 시청률에서의 젬 (econ_v04는 '광고 최대'로 목표를 맞췄다. 보통 시청자는 그보다 느리다)
    p = dict(V.ADOPTED)
    gem_rate = next(r for r in PLACEMENTS if r[0] == "무료 말랑젬")[3]
    skin_rate = next(r for r in PLACEMENTS if r[0] == "스킨 광고 해금")[3]
    typ = dict(p, gem_ads=p["gem_ads"] * gem_rate, skin_ads=p["skin_ads"] * skin_rate)   # 평균 편수로 바꿔 넣는다
    st = V.steady_per_day(typ, True)
    rec = V.simulate(typ, True, one_time=False)
    print(f"\n- 가정 시청률의 광고 시청자 하루 구매력: **{st:.1f}** (무료 젬 {typ['gem_ads']:.1f}편 + 스킨 {typ['skin_ads']:.1f}편). "
          f"의상 100젬 {V.days_to(100, rec)}일, 세트 400젬 {V.days_to(400, rec)}일 "
          f"(광고 최대 {V.steady_per_day(p, True):.1f}: 7일/25일, 광고 없음 7.1: 17일/58일)")


def print_gold():
    print("\n## 2) 광고 골드 vs 하루 총수입 (표준 20분 유저, D = D0)\n")
    inc = total_income(E.C)
    rows = []
    for stage in (2, 3):
        day_total = inc[stage]["total"] / inc[stage]["days"]          # 광고·코인 팩 없는 하루 총수입 (SP)
        d = D0
        for mode, label in (("typ", "가정 시청률"), ("max", "전부 누름")):
            old = ad_gold(stage, d, mode, V03_KEYS)
            new = ad_gold(stage, d, mode, V04_NEW)
            rows.append((f"Stage {stage}", label, f"{day_total:.1f}", f"{old:.1f} (+{old / day_total:.0%})",
                         f"{new:.1f} (+{new / day_total:.0%})", f"**+{(old + new) / day_total:.0%}**",
                         ("✅" if (old + new) / day_total <= GOLD_SOFT_CAP else "❌") if mode == "typ" else "(상한, 기준 없음)"))
    print(table(["Stage", "시청", "하루 총수입 SP (광고 없음)", "v0.3에도 있던 광고 골드", "v0.4 새 광고 골드", "합계 증가", f"가정 시청 ≤ +{GOLD_SOFT_CAP:.0%}"], rows))
    print("\n- v0.3에도 있던 것: 오프라인 2배, 팁 2배, 골드 부족 보충. v0.4 새것: 광고 코인, 출석·대량 주문·사건 2배.")
    print("- **광고 골드는 레벨 진행을 빠르게 하지 않는다** (EXP는 판매에서만, GDD 8.5). 빨라지는 것은 강화·조수·연구·장식 구매 속도뿐이다.")
    print("\n### 새 광고 골드의 위치별 크기 (가정 시청률, Stage 3)\n")
    rows = []
    for name, n, g, key in daily_ads("typ"):
        if key in V04_NEW:
            rows.append((name, f"{n:.2f}편", f"{gold_of(key, 3, D0):.2f} SP", f"{n * gold_of(key, 3, D0):.2f} SP"))
    print(table(["위치", "하루 편수", "1편당 골드", "하루 골드"], rows))


def accel_case(minutes, quest_boxes, stage, pack_ratio, rate_mode):
    """진행 가속 배수 = (실제 수입 + 산 골드 + 광고 골드) / 실제 수입.
    pack_ratio = 코인 팩으로 사는 D의 비율 (광고 코인 포함, 상한 0.70)"""
    play = minutes / PLAY_MIN_PER_DAY * D0
    ex = off_day(LV_SUM[stage]) + quest_day(QUEST, quest_boxes) + ATT_DAY + EVENTS_DAY + ORDER_DAY
    real = play + ex
    d = min(max(play / D0, 0.5), 1.5) * D0                          # 코인 팩 D: 판매 수입만, 0.5~1.5 × D0로 제한
    coin_ad = ad_gold(stage, d, rate_mode, {"coin"})                # 광고 코인 (팩 상한 70% 안에 포함)
    packs = max(0.0, pack_ratio * d - coin_ad)                       # 젬으로 사는 팩 = 상한 − 광고 코인
    refill = 0.30 * d if rate_mode == "max" else ad_gold(stage, d, rate_mode, {"refill"})
    others = ad_gold(stage, d, rate_mode, {"offline", "tip", "attendance", "bulk", "event"})
    # 광고 2배 골드는 사용자 플레이량에 비례하는 것(팁·대량 주문·사건)을 플레이 시간 비율로 줄인다
    scale = minutes / PLAY_MIN_PER_DAY
    others_scaled = (ad_gold(stage, d, rate_mode, {"offline", "attendance"})
                     + ad_gold(stage, d, rate_mode, {"tip", "bulk", "event"}) * min(scale, 2.0))
    bought = coin_ad + packs + refill + others_scaled
    return real, d, bought, (real + bought) / real


def gem_budget_pack_ratio():
    """광고 최대 시청자가 무료 젬(스킨 진행 제외)을 전부 코인 팩에 쓰면 살 수 있는 D 비율.
    젬 효율이 가장 좋은 '대'(42젬 → D의 70%) 비율로 계산한다 (= 젬 1개당 D의 1.67%)"""
    p = V.ADOPTED
    gems = V.steady_per_day(p, True) - p["skin_value"] * p["skin_ads"]   # 스킨 진행은 코인 팩에 못 쓴다
    return min(0.70, gems / 42 * 0.70), gems


def print_accel():
    print("\n## 3) 진행 가속 2배 이내 확인 (v0.3 약속 유지)\n")
    gb_ratio, gems = gem_budget_pack_ratio()
    print(f"- 이론 상한: 코인 팩을 하루 상한(D의 70%)까지 사고, 모든 광고를 다 누름 (v0.3 3.5와 같은 최악 가정)")
    print(f"- 젬 예산 안: 광고 최대 시청자의 무료 젬 {gems:.1f}개(스킨 진행 제외)를 **전부** 코인 팩에 쓰면 D의 {gb_ratio:.0%}까지 (스킨을 하나도 안 사는 극단)\n")
    rows = []
    for label, minutes, boxes in (("라이트 10분/일", 10, 1), ("표준 20분/일", 20, 3), ("헤비 40분/일", 40, 3), ("초헤비 80분/일", 80, 3)):
        for stage in (2, 3):
            real, d, b_max, a_max = accel_case(minutes, boxes, stage, 0.70, "max")
            _, _, b_gb, a_gb = accel_case(minutes, boxes, stage, max(gb_ratio, 0.15), "max")
            _, _, b_typ, a_typ = accel_case(minutes, boxes, stage, 0.15 * 0.5, "typ")   # 보통: 팩 안 사고 광고 코인만(시청률 50%)
            rows.append((label, f"Stage {stage}", f"{real:.0f}", f"×{a_typ:.2f}", f"×{a_gb:.2f}", f"×{a_max:.2f}", "✅" if a_max <= ACCEL_HARD_CAP else "❌"))
    print(table(["유저", "Stage", "실제 하루 수입 SP", "보통 시청(가정)", "광고 최대 + 젬 전부 팩", "이론 상한 (팩 70% + 광고 전부)", "≤ 2배"], rows))
    print("\n- 보통 시청 = 가정 시청률, 코인 팩은 사지 않고 광고 코인만. 이론 상한은 젬이 모자라 실제로는 매일 도달할 수 없다.")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("rates", "all"): print_rates()
    if what in ("gold", "all"): print_gold()
    if what in ("accel", "all"): print_accel()
