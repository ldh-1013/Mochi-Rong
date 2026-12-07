# -*- coding: utf-8 -*-
"""
경제 시뮬레이터: 무료 젬(F1), 강화·조수·연구 비용(F4·D5·D6), Stage 예산표
실행: python tools/sim/econ.py [gems|upgrades|assistants|research|budget|all]

가정은 model.py 머리말과 같다 (하루 20분·모찌 30초·★2). 수치 제안은 이 파일 맨 위 PROPOSAL 블록에 있다.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *
from exp_curve import solve

C = solve()                         # EXP 곡선 계수 (exp_curve.py)


def unit(stage):
    """Stage 단가 (고정 표값, model.UNIT)"""
    return UNIT[stage]

# =============================== PROPOSAL: F1 무료 젬 ===============================
# (현재 GDD 값, 제안 값)
GEM = {
    # v0.3 비교용 (수익화 v0.4에서 폐기된 값. v0.4 계산은 tools/sim/econ_v04.py / income_v04.py): 광고 무료 젬은 v0.4에서 2젬 × 3회 (결정 24)
    "ad_per_day":        (9, 9),                    # 광고 무료 젬 3젬 × 3회 (결정값, 변경 없음)
    "daily_50":          (5, 1),                    # 일일 퀘스트 50점 상자
    "daily_100":         (10, 2),                   # 일일 퀘스트 100점 상자
    "att_cycle":         ({2: 5, 5: 10, 7: 30}, {2: 1, 5: 3, 7: 5}),       # 출석 7일 주기 (누적 일차 → 젬)
    "att_month":         ({10: 20, 20: 40, 28: 100}, {10: 4, 20: 8, 28: 12}),  # 월 누적 10/20/28일
    "weekly_each":       (15, 1),                   # 주간 퀘스트 W1~W5 각각
    "weekly_all":        (50, 9),                   # 주간 올클리어
    "levelup":           (5, 1),                    # 레벨업 젬 (현재 +5)
    "levelup_tens":      (20, 5),                   # 10의 배수 레벨 (현재 +20)
}
# 일회성 (변경 없음. 단골 스토리는 3단계에서 420 → 30으로 줄어 이미 반영)
ONETIME = {
    "튜토리얼(T-03·05·07·08·09·10)": 40,
    "레시피 발견(#1~#20)":            124,
    "메인 스토리 챕터 2·3·4 (8 / 12 / 70)": 90,
    "단골 스토리 챕터 1 (6명 × 5)":    30,
    "도감 완성도 25/50/75%":          20 + 40 + 60,
    "업적 (1.0 첫 60일 도달분, 가정)":  100,
}
DISCOVER = [(1, 2), (2, 2), (3, 3), (4, 3), (5, 3), (5, 3), (7, 4), (9, 4), (10, 5), (12, 5), (13, 5), (15, 6),
            (17, 6), (19, 8), (21, 8), (24, 10), (25, 10), (28, 10), (31, 12), (33, 15)]   # (해금 Lv, 발견 젬) 5.3 #1~#20


def pick(which, key):
    return GEM[key][0 if which == "cur" else 1]


def recurring_per_day(which, ads=True, include_levelup=False, levelups=None):
    """반복 수입 하루 평균(정상 상태, 레벨업 제외). 출석·주간·월 누적은 평균으로 환산"""
    g = lambda k: pick(which, k)
    daily = g("daily_50") + g("daily_100")
    att = sum(g("att_cycle").values()) / 7
    month = sum(g("att_month").values()) / 30
    weekly = (5 * g("weekly_each") + g("weekly_all")) / 7
    ad = g("ad_per_day") if ads else 0
    return {"광고 무료 젬": ad, "일일 퀘스트": daily, "출석(7일 주기)": att, "출석(월 누적)": month, "주간 퀘스트": weekly}


def levelup_gems(which, lv):
    """lv 레벨이 되었을 때 받는 젬"""
    return pick(which, "levelup_tens") if lv % 10 == 0 else pick(which, "levelup")


def level_by_day(day, C, minutes=PLAY_MIN_PER_DAY):
    """하루 minutes분 플레이할 때 day일 끝의 레벨 (1.0 범위 Lv34 상한)"""
    m = day * minutes
    lv = 1
    while lv < 34 and minutes_to_level(lv + 1, C) <= m:
        lv += 1
    return lv


def simulate_days(which, ads, one_time, days=400, minutes=PLAY_MIN_PER_DAY):
    """하루 단위 누적 젬. 반복 수입 + (선택) 레벨업·일회성. 매일 접속·매일 플레이 가정"""
    r = recurring_per_day(which, ads)
    g = lambda k: pick(which, k)
    cum, out, lv = 0.0, [], 1
    for d in range(1, days + 1):
        gain = r["광고 무료 젬"] + r["일일 퀘스트"]
        cyc = d % 7 or 7
        gain += g("att_cycle").get(cyc, 0)
        gain += g("att_month").get(((d - 1) % 30) + 1, 0)
        if d % 7 == 0:
            gain += 5 * g("weekly_each") + g("weekly_all")
        if one_time:
            new_lv = level_by_day(d, C, minutes)
            for L in range(lv + 1, new_lv + 1):
                gain += levelup_gems(which, L)             # 레벨업 젬 (레벨업 2배 광고는 별도, 여기서는 제외)
            for ulv, gem in DISCOVER:
                if lv < ulv <= new_lv:
                    gain += gem                            # 레시피 발견 (해금 Lv에 도달한 날 만든다고 가정)
            if d == 1: gain += 40                          # 튜토리얼 T-03·05·07·08·09·10
            if lv < 8 <= new_lv: gain += 8                 # 메인 스토리 챕터 2 (Lv8)
            if lv < 10 <= new_lv: gain += 12               # 챕터 3 (Stage 2 승급)
            if lv < 20 <= new_lv: gain += 70               # 챕터 4 (Stage 3 승급)
            if lv < 6 <= new_lv: gain += 5                 # 단골 스토리 챕터 1 (근사: Lv6 도달 때 첫 단골 1명분)
            if d in (10, 25, 50): gain += {10: 20, 25: 40, 50: 60}[d]   # 도감 25/50/75% (가정 시점)
            if d % 6 == 0 and d <= 60: gain += 100 / 10    # 업적 100젬을 60일에 걸쳐 분산
            lv = new_lv
        cum += gain
        out.append(cum)
    return out


def days_to(thresh, series):
    for i, v in enumerate(series, 1):
        if v >= thresh:
            return i
    return None


# =============================== 강화 ===============================
# 비용은 "판매 몇 개분(SP)"으로 정의한다. 골드 = SP 단위 비용 × 그 Stage의 단가(평균 판매가).
# 이유: 골드 절대값으로 정의하면 Stage 승급 때 수입이 수십 배 뛰는 것(가격 배수 ×4 × 판매 수 증가)을 비용 곡선이 떠안아
#       Stage 2 첫 레벨이 공짜에 가까워지고(Lv10→11 = 판매 0.03개분) 구간 성장률이 ×1.6까지 올라간다.
# (id, 이름, 최대 Lv, 현재 base(골드), 현재 growth, 열리는 Stage)
UPG = [
    ("C1", "쫀득 손",   50, 25, 1.20, 1), ("C2", "넉넉한 손", 30, 30, 1.20, 1), ("C3", "빠른 접기", 25, 35, 1.21, 1),
    ("C4", "예리한 칼", 30, 40, 1.20, 1), ("C5", "황금 손맛", 20, 120, 1.25, 2), ("C6", "손맛 콤보", 20, 150, 1.25, 3),
    ("S1", "대기석",     6, 200, 2.20, 1), ("S2", "진열대",    4, 500, 2.40, 2), ("S3", "손님 인내심", 30, 60, 1.20, 1),
    ("S4", "가격표",    50, 80, 1.22, 1), ("S5", "유동 인구", 30, 100, 1.22, 1), ("S6", "고급 포장", 25, 90, 1.20, 1),
]
SPECIAL = {"S1": (1.5, 1, 0.12), "S2": (1.6, 2, 0.08)}   # 대기석·진열대: (자체 성장률, 해당 Stage, 그 Stage 총수입 대비 총비용 비율)
TARGET_SHARE = 0.65           # 12항목 합 = 그 Stage 총수입의 65% (목표 60~80%, 승급·조수·연구·장식 몫을 남김)
G0 = 1.15                     # 아이템 Lv 0~9 구간 성장률 (고정)


def stage_sales(C):
    """Stage별 판매 수(★2)"""
    out = {s: 0.0 for s in range(1, 6)}
    for L in range(1, MAX_LEVEL):
        out[stage_of(L)] += exp_to_next(L, C) / exp_per_sale(stage_of(L), 2)
    return out


# =============================== 총수입 모델 (판매+팁 + 판매 외 골드) ===============================
# 판매 외 골드: 오프라인 · 일일 퀘스트 · 출석 · 사건 · 단골 주문표. 강화·승급·조수 예산은 이 총수입 기준으로 잡는다 (GDD 8.1·8.4).
# 가정: 하루 20분(3세션), 하루 40판매. 하루 3번 접속하고 접속 간격은 11h / 5h / 7.67h (합 = 24h − 플레이 20분).
D0 = SALES_PER_DAY * (1 + TIP_RATE)                 # 표준 하루 수입(판매+팁) = 43.6 SP

OFF_BASE = 0.63                  # 조수가 없을 때 시간당 오프라인 SP (= D0의 약 1.44%)
OFF_PER_LV = 0.03                # 조수 레벨 합 1당 보정 +3%
GAPS = (11.0, 5.0, 24 - 20 / 60 - 16.0)
# v0.3 비교용 (수익화 v0.4에서 폐기된 값. v0.4 계산은 tools/sim/econ_v04.py / income_v04.py): 패스 10h·멤버십 12h 상한은 v0.4에서 삭제, 상한은 8h 하나
CAPS = {"기본 8h": 8, "패스 10h": 10, "멤버십 12h": 12}


def eff_hours(cap):
    """하루 3번 복귀 때 상한을 적용한 오프라인 시간 합"""
    return sum(min(g, cap) for g in GAPS)


def off_rate(lv_sum):
    """시간당 오프라인 SP = 0.63 × (1 + 0.03 × 조수 레벨 합)"""
    return OFF_BASE * (1 + OFF_PER_LV * lv_sum)


def off_day(lv_sum, cap=8, ad_double=False):
    """하루 오프라인 SP. ad_double = 가장 긴 복귀 1번을 광고로 2배"""
    h = eff_hours(cap) + (min(max(GAPS), cap) if ad_double else 0)
    return off_rate(lv_sum) * h


QUEST_CUR = {"25점": 3, "75점": 8, "100점": 20}      # 예전 GDD 10.2 (비교용)
QUEST = {"25점": 2, "75점": 4, "100점": 10}          # 확정: 일일 퀘스트 포인트 상자의 골드 (젬 상자 제외)
ATT_DAY = (5 + 10 + 15) / 7                         # 출석 7일 주기의 골드(5 + 10 + 15 SP)
EVENTS_DAY = 3 * 2                                  # 사건 하루 3회 × 평균 +2 SP (임시값, 소프트런칭 때 실측)
ORDER_DAY = 6                                       # 오늘의 단골 주문표 (GDD 6.7): 3명 × 1 SP + 올클리어 3 SP
LV_SUM = {1: 0, 2: 7.5, 3: 30, 4: 52.5, 5: 70}      # Stage별 조수 레벨 합 평균 (예산표의 조수 지출을 따라감)


def quest_day(q, boxes=3):
    """일일 퀘스트 골드. boxes = 받는 상자 수 (25점·75점·100점 순서)"""
    return sum(list(q.values())[:boxes])


def extras_day(stage, lv_sum, q=None):
    """그 Stage의 하루 평균 판매 외 골드 (SP, 무과금·광고 없음)"""
    q = q or QUEST
    if stage == 1:                                   # 첫날: 오프라인 없음, 퀘스트 절반, 출석 첫날 5, 사건·주문표 아직 없음
        return {"오프라인": 0.0, "퀘스트": quest_day(q) * 0.5, "출석": 5.0, "사건": 0.0, "주문표": 0.0}
    return {"오프라인": off_day(lv_sum), "퀘스트": quest_day(q), "출석": ATT_DAY, "사건": EVENTS_DAY, "주문표": ORDER_DAY}


def total_income(C, q=None):
    """Stage별 {판매 수, 일수, 판매+팁 SP, 판매 외 SP(항목별), 판매 외 합, 총수입 SP}"""
    ss = stage_sales(C)
    out = {}
    for s in range(1, 6):
        n = ss[s]
        days = n / SALES_PER_DAY
        play = n * (1 + TIP_RATE)
        ex = {k: v * days for k, v in extras_day(s, LV_SUM[s], q).items()}
        out[s] = dict(n=n, days=days, play=play, ex=ex, extra=sum(ex.values()), total=play + sum(ex.values()))
    return out



def stage_income_play(C):
    """판매+팁만 센 구간 수입 (예전 모델, 비교용): (판매 수, 골드, SP)"""
    ss = stage_sales(C)
    return {s: (ss[s], ss[s] * gold_per_sale(s), ss[s] * (1 + TIP_RATE)) for s in ss}


def stage_income(C):
    """Stage별 (판매 수, 총수입 골드, 총수입 SP). 총수입 = 판매+팁 + 오프라인·퀘스트·출석·사건·주문표 (아래 총수입 모델)"""
    ti = total_income(C)
    return {s: (v["n"], v["total"] * UNIT[s], v["total"]) for s, v in ti.items()}


def P_table(G):
    """P(L) = Π growth(구간). 아이템 레벨 L의 상대 비용 (길이 51)"""
    P = [1.0]
    for j in range(50):
        P.append(P[-1] * G[min(j // 10, 4)])
    return P


def generic_stage_units(s, k, G):
    """Stage s에서 오르는 일반 아이템 비용 합 (SP 단위)"""
    P = P_table(G)
    total = 0.0
    for id_, name, mx, b, g, a in UPG:
        if id_ in SPECIAL or s < a:
            continue
        lo = 0 if s == a else min(mx, STAGE_CAP[s - 1])
        hi = min(mx, STAGE_CAP[s])
        total += sum(k * b * P[L] for L in range(lo, hi))
    return total


def special_units(id_, inc):
    g, st, share = SPECIAL[id_]
    n = next(u[2] for u in UPG if u[0] == id_)
    base = share * inc[st][2] / sum(g ** L for L in range(n))
    return base, g, st, sum(base * g ** L for L in range(n))


S4_SHARE = 0.45               # Stage 4 비율 (1.1). 이 Stage에서는 쫀득 손·가격표 2항목만 더 오를 수 있어 65%로 두면 Stage 5가 수입을 넘는다


def solve_upgrades(C, return_t=False):
    """k(전체 규모)와 구간 성장률 G를 푼다. Stage 1·2·3 = 65%, Stage 4 = S4_SHARE, Stage 5 = 성장률 ×1.0(고정)에서 나오는 값.
    Stage 4·5는 최대 Lv가 낮은 항목들이 이미 상한이라 쫀득 손·가격표 2항목만 오른다 (7.2 '최대 Lv가 더 낮은 항목은 그 값이 우선')."""
    inc = stage_income(C)
    sp_tot = {id_: special_units(id_, inc) for id_ in SPECIAL}
    G = [G0, 1.2, 1.2, 1.2, 1.0001]

    def total(s, kk, GG):
        sp = sum(v[3] for v in sp_tot.values() if v[2] == s)
        return generic_stage_units(s, kk, GG) + sp
    lo, hi = 1e-6, 1e4
    for _ in range(100):                                   # Stage 1: k (전체 규모)
        mid = (lo + hi) / 2
        if total(1, mid, G) < TARGET_SHARE * inc[1][2]: lo = mid
        else: hi = mid
    k = (lo + hi) / 2
    for s, goal_share in ((2, TARGET_SHARE), (3, TARGET_SHARE), (4, S4_SHARE)):   # 구간 성장률
        lo_g, hi_g = 1.0001, 3.0
        for _ in range(100):
            mid = (lo_g + hi_g) / 2
            G2 = list(G); G2[s - 1] = mid
            if total(s, k, G2) < goal_share * inc[s][2]: lo_g = mid
            else: hi_g = mid
        G[s - 1] = round((lo_g + hi_g) / 2, 4)
    if return_t:
        return k, G, sp_tot, inc, S4_SHARE
    return k, G, sp_tot, inc


def item_units(id_, L, k, G, sp_tot):
    """아이템 id를 L → L+1로 올리는 비용 (SP 단위 = 판매 몇 개분)"""
    if id_ in SPECIAL:
        base, g, _, _ = sp_tot[id_]
        return base * g ** L
    b = next(u[3] for u in UPG if u[0] == id_)
    return k * b * P_table(G)[L]


def print_upgrades():
    k, G, sp_tot, inc, T = solve_upgrades(C, return_t=True)
    print("## F4 강화 비용: 비용을 '판매 몇 개분(SP)'으로 정의 (골드 = SP 단위 비용 × 그 Stage의 단가)\n")
    print("가정: 평균 별 ★2, 재료 가격 합(Stage별 전형 주문) = " + ", ".join(f"S{s} {TYPICAL_BASE[s]}" for s in TYPICAL_BASE)
          + f", 네임드 평균 ×{NAMED_AVG}, 팁 +{TIP_RATE:.0%}, 가격표 강화는 구간 중간 레벨\n")
    rows = []
    for s in range(1, 6):
        n, g, spn = inc[s]
        rows.append((s, f"{n:.0f}", fmt(unit(s)), fmt(gold_per_sale(s)), fmt(g), f"{spn:.0f}"))
    print(table(["Stage", "판매 수(★2)", "단가=평균 판매가(=1 SP)", "판매당 골드(팁 포함)", "총수입(골드)", "총수입(SP 단위)"], rows))

    print("\n## 성장률(아이템 레벨 구간별)과 새 base (SP 단위)\n")
    print("제안 구간 성장률: " + ", ".join(f"Lv{j * 10}~{j * 10 + 9}: ×{G[j]}" for j in range(5)) + "  (일반 아이템 공통, 곱셈 누적)")
    print(f"일반 아이템 base(SP) = k × 현재 base,  k = {k:.5f}\n")
    rows = []
    for id_, name, mx, b, g, a in UPG:
        if id_ in SPECIAL:
            base, gg, st, tot = sp_tot[id_]
            rows.append((id_, name, mx, b, g, f"{base:.3f}", f"×{gg} 고정", f"{tot:.1f} SP"))
        else:
            rows.append((id_, name, mx, b, g, f"{k * b:.3f}", "구간별", "-"))
    print(table(["ID", "이름", "최대 Lv", "현재 base(골드)", "현재 growth", "제안 base(SP)", "제안 성장", "(대기석·진열대) 총비용"], rows))

    print("\n## 아이템별 비용표: 그 레벨을 올릴 때 드는 판매 개수 (괄호는 그때 Stage의 골드)\n")
    cols = (0, 5, 9, 10, 19, 20, 29, 30, 39, 40, 49)
    rows = []
    for id_, name, mx, b, g, a in UPG:
        pts = []
        for L in cols:
            if L >= mx:
                pts.append("-")
                continue
            u = item_units(id_, L, k, G, sp_tot)
            st = max(a, min(5, L // 10 + 1))
            pts.append(f"{u:.2f}개 ({fmt(u * unit(st))})")
        rows.append((id_, name) + tuple(pts))
    print(table(["ID", "이름"] + [f"{L}→{L + 1}" for L in cols], rows))

    print("\n## Stage 상한까지 12항목 총비용 vs 총수입 (목표 60~80%)\n")
    rows = []
    for s in range(1, 6):
        u = generic_stage_units(s, k, G) + sum(v[3] for v in sp_tot.values() if v[2] == s)
        cur = 0.0
        for id_, name, mx, b, g, a in UPG:
            if s < a: continue
            lo = 0 if s == a else min(mx, STAGE_CAP[s - 1]); hi = min(mx, STAGE_CAP[s])
            cur += sum(b * g ** L for L in range(lo, hi))
        n, income, spn = inc[s]
        share = u / spn
        rows.append((s, fmt(cur), f"{cur / income:.0%}", f"{u:.0f} SP ({fmt(u * unit(s))})", f"{share:.0%}", fmt(income),
                     f"{u / (1 + TIP_RATE):.0f}개", ("✅" if 0.60 <= share <= 0.80 else "△ (1.1, 2항목뿐)" if s >= 4 else "❌")))
    print(table(["Stage", "현재 공식 총비용(골드)", "수입 대비", "제안 총비용", "수입 대비", "총수입(골드)", "모찌 몇 개분", "목표 60~80%"], rows))
    print("\n(현재 공식 열은 같은 수입 모델에 현재 GDD 8.2 공식을 적용한 값입니다. Stage 1의 대기석 18.7K 문제도 이 열에 포함됩니다.)")
    return k, G, sp_tot, inc


# =============================== 조수 (D5) ===============================
ASSIST = [  # (이름, 해금 Lv, 구매하는 Stage, 현재 고용비, 현재 레벨 base)
    ("말랑이", 8, 2, 1800, 150), ("알알이", 16, 3, 12000, 900), ("꼭꼭이", 24, 3, 58000, 4200), ("슥슥이", 36, 4, 300000, 21000)]
ASSIST_G = 1.17           # 레벨 비용 성장률 (현재 1.22)
ASSIST_HIRE = 0.02        # 고용비 = 구매 Stage 총수입의 2%
ASSIST_LV15 = 0.04        # Lv0→15 합계 = 구매 Stage 수입의 4% (점수 상한 87은 Lv15에서 도달)
ASSIST_MAX = 20


def print_assistants(inc):
    print("\n## D5 조수 (최대 Lv20, 점수는 Lv15에서 상한 87)\n")
    print(f"제안: 고용비 = 구매 Stage 총수입의 {ASSIST_HIRE:.0%}, Lv0→15 합 = {ASSIST_LV15:.0%}, 성장률 ×{ASSIST_G} (현재 ×1.22), 최대 Lv {ASSIST_MAX}\n")
    geo = lambda g, n: (g ** n - 1) / (g - 1)
    rows = []
    for name, lv, st, hire_cur, base_cur in ASSIST:
        income = inc[st][2]                                    # SP 단위 총수입
        hire = ASSIST_HIRE * income
        base = ASSIST_LV15 * income / geo(ASSIST_G, 15)
        c15, c20 = base * geo(ASSIST_G, 15), base * geo(ASSIST_G, 20)
        cur40 = base_cur * geo(1.22, 40)
        sp = unit(st)
        rows.append((name, f"Lv{lv} (Stage {st}에 구매)", f"{hire_cur:,}", f"{hire:.1f} SP ({fmt(hire * sp)})",
                     f"{base:.2f} SP", f"{c15:.1f} SP", f"{c20:.1f} SP", f"{(hire + c15) / income:.1%}", fmt(cur40)))
    print(table(["조수", "해금", "현재 고용비(골드)", "제안 고용비", "제안 레벨 base", "Lv0→15 합", "Lv0→20 합",
                 "구매 Stage 총수입 대비(고용+Lv15)", "현재 Lv0→40 합(골드)"], rows))
    print("\n표의 현재 Lv0→40 합은 현재 GDD(최대 Lv40, ×1.22)의 누적 비용입니다. Lv15 이후 비용은 점수에 영향이 없고 진열대 생산 주기만 줄입니다.")


# =============================== 연구 (D6) ===============================
RESEARCH_OPTIONS = {
    "현재 GDD (15/40/90/200)":      (15, 40, 90, 200),
    "사용자 예시 (5/15/30/70)":      (5, 15, 30, 70),
    "제안 (2/5/10/25)":             (2, 5, 10, 25),
}
RESEARCH_BONUS = (0.08, 0.16, 0.24, 0.32)           # 연구 Lv 2~5 누적 가격 보너스 (8.3)


def print_research(inc):
    ss = stage_sales(C)
    income_sp = {s: v[2] for s, v in stage_income(C).items()}           # SP 단위 총수입
    inc10 = income_sp[1] + income_sp[2] + income_sp[3]                  # 1.0 범위(Lv35 도달까지)
    inc_all = sum(income_sp.values())
    sales10 = ss[1] + ss[2] + ss[3]
    print("\n## D6 레시피 연구 비용 (SP 단위, 연구 Lv1→2→3→4→5)\n")
    print(f"1.0 범위(Lv1~34) 판매 약 {sales10:.0f}개, 수입 약 {inc10:,.0f} SP / 전체(Lv60) 판매 약 {sum(ss.values()):.0f}개, 수입 약 {inc_all:,.0f} SP\n")
    rows = []
    for name, steps in RESEARCH_OPTIONS.items():
        per = sum(steps)
        all20 = per * 20
        pay = [f"{c / (RESEARCH_BONUS[i] - (RESEARCH_BONUS[i - 1] if i else 0)):.0f}" for i, c in enumerate(steps)]
        rows.append((name, per, all20, f"{all20 / inc10:.0%}", f"{all20 / inc_all:.0%}", f"{per * 5 / inc10:.0%}",
                     "/".join(pay)))
    print(table(["안", "1종 Lv5까지 합(SP)", "20종 전체(SP)", "1.0 수입 대비", "전체 게임 수입 대비", "5종만 Lv5(1.0 수입 대비)",
                 "단계별 회수 판매 수(그 레시피)"], rows))
    print("\n회수 판매 수 = 단계 비용 ÷ (그 단계 가격 보너스 증가분 × 1 SP). 그 레시피를 그만큼 팔아야 연구비를 회수합니다.")
    print("1.0 전체 판매는 약 %.0f개이고 레시피 20종이 나눠 팔리므로, 한 레시피의 1.0 판매는 평균 약 %.0f개입니다." % (sales10, sales10 / 20))


# =============================== Stage 예산표 ===============================
PROMO_SHARE = 0.12
PROMO_SP = {1: 7, 2: 52, 3: 203, 4: 357}   # GDD 7.2에 적는 정수 SP (총수입의 약 12%를 반올림)


def print_budget(k, G, sp_tot, inc):
    print("\n## Stage별 예산 (총수입 100% 기준, SP 단위)\n")
    rows = []
    for s in range(1, 5):
        n, gold, sp = inc[s]
        upg = generic_stage_units(s, k, G) + sum(v[3] for v in sp_tot.values() if v[2] == s)
        promo = PROMO_SP[s]
        ass = sum(ASSIST_HIRE + ASSIST_LV15 for a in ASSIST if a[2] == s) * sp
        left = sp - upg - promo - ass
        rows.append((s, f"{sp:.0f}", f"{upg:.0f} ({upg / sp:.0%})", f"{promo:.0f} ({promo / sp:.0%})", f"{ass:.0f} ({ass / sp:.0%})",
                     f"{left:.0f} ({left / sp:.0%})", "✅" if left / sp >= 0.10 else "❌"))
    print(table(["Stage", "총수입(SP)", "강화", "승급 (총수입의 12%)", "조수", "남음(연구·장식)", "남음 ≥ 10%"], rows))
    print("\n승급 비용(GDD 7.2 채택값): 총수입의 약 12%를 정수 SP로 반올림한 값입니다. 예전 '40 SP씩'과 비교합니다.\n")
    rows = []
    for s in range(1, 5):
        sp = inc[s][2]
        rows.append((f"Stage {s} → {s + 1}", "40 SP", f"{PROMO_SP[s]} SP", f"{40 / sp:.0%}", fmt(PROMO_SP[s] * unit(s))))
    print(table(["승급", "현재", "채택", "예전 비용의 총수입 비율", "채택(골드)"], rows))


def print_gems():
    print("## F1 무료 젬\n")
    print("### 출처별 하루·주간·월 합계 (정상 상태, 레벨업 제외)\n")
    rows = []
    cur, new = recurring_per_day("cur", True), recurring_per_day("new", True)
    for key in cur:
        rows.append((key, f"{cur[key]:.2f}", f"{cur[key] * 7:.1f}", f"{cur[key] * 30:.0f}",
                     f"{new[key]:.2f}", f"{new[key] * 7:.1f}", f"{new[key] * 30:.0f}"))
    rows.append(("**합계 (광고 시청)**", f"{sum(cur.values()):.2f}", f"{sum(cur.values()) * 7:.1f}", f"{sum(cur.values()) * 30:.0f}",
                 f"{sum(new.values()):.2f}", f"{sum(new.values()) * 7:.1f}", f"{sum(new.values()) * 30:.0f}"))
    na_c, na_n = sum(recurring_per_day("cur", False).values()), sum(recurring_per_day("new", False).values())
    rows.append(("**합계 (광고 미시청)**", f"{na_c:.2f}", f"{na_c * 7:.1f}", f"{na_c * 30:.0f}", f"{na_n:.2f}", f"{na_n * 7:.1f}", f"{na_n * 30:.0f}"))
    print(table(["출처", "현재 하루", "현재 주", "현재 월", "제안 하루", "제안 주", "제안 월"], rows))

    lv_cur = sum(levelup_gems("cur", L) for L in range(2, 35))
    lv_new = sum(levelup_gems("new", L) for L in range(2, 35))
    print(f"\n레벨업 젬 (Lv2~34 합계): 현재 {lv_cur}, 제안 {lv_new}. 첫 30일 하루 평균: 현재 {lv_cur / 30:.1f}, 제안 {lv_new / 30:.1f} (Lv34는 약 21일째라 이후는 0)")
    print("\n### 목표 대비 (하루 평균 젬)\n")
    rows = []
    for label, ads in (("광고 3회 시청", True), ("광고 미시청", False)):
        steady = sum(recurring_per_day("new", ads).values())
        first30 = steady + lv_new / 30
        tgt = (16, 18) if ads else (7, 9)
        okS = "✅" if tgt[0] <= steady <= tgt[1] + 0.3 else "❌"
        okF = "✅" if tgt[0] <= first30 <= tgt[1] + 1.0 else "△"
        rows.append((label, f"{tgt[0]}~{tgt[1]}", f"{steady:.1f} {okS}", f"{first30:.1f} {okF}"))
    print(table(["경우", "목표", "정상 상태(레벨업 없음)", "첫 30일 평균(레벨업 포함)"], rows))
    print(f"\n(참고) 광고 시청자가 레벨업 보상 2배 광고까지 보면 첫 30일 평균이 약 {lv_new / 30:.1f}젬 더 늘어납니다.")

    print("\n### 일회성 보상 (1.0, 변경 없음)\n")
    rows = [(k, v) for k, v in ONETIME.items()]
    rows.append(("**합계**", sum(ONETIME.values())))
    print(table(["항목", "젬"], rows))
    print("업적 전체(12그룹 × 50젬) 600, 도감 100% 보상 100은 장기 목표라 60일 안에는 일부만 반영했습니다.")

    print("\n### 의상·스킨 가격별 소요 일수\n")
    prices = [("의상 30", 30), ("의상 40", 40), ("의상 100 (왕관)", 100), ("칼 스킨 200", 200), ("시즌 세트 400", 400)]
    rows = []
    sers = {k: simulate_days("new", a, o) for k, (a, o) in
            {"A": (True, False), "B": (False, False), "C": (True, True), "D": (False, True)}.items()}
    cur_ser = {"A": simulate_days("cur", True, False)}
    for name, p in prices:
        rows.append((name, days_to(p, cur_ser["A"]), days_to(p, sers["A"]), days_to(p, sers["B"]), days_to(p, sers["C"]), days_to(p, sers["D"])))
    print(table(["상품", "현재(광고, 반복만)", "제안 광고+반복만", "제안 광고없음+반복만", "제안 광고+일회성·레벨업 포함", "제안 광고없음+일회성 포함"], rows))
    w = sers["C"]
    print(f"\n(참고) 광고 시청 + 일회성 포함 누적 젬: 1일 {w[0]:.0f} / 3일 {w[2]:.0f} / 7일 {w[6]:.0f} / 14일 {w[13]:.0f} / 30일 {w[29]:.0f} / 60일 {w[59]:.0f}")
    print("→ 첫날(약 20분 플레이)에 Lv10까지 오르며 튜토리얼·레벨업·레시피 발견·스토리 젬이 몰려 첫날 약 95젬, 2일째에 100젬을 넘깁니다 (초반 체감용 일회성).")
    print("\n목표: 의상 100젬 약 6~7일, 400젬 세트 약 3~4주 (광고 시청, 반복 수입 기준) →",
          f"제안 {days_to(100, sers['A'])}일 / {days_to(400, sers['A'])}일 "
          + ("✅" if 5 <= days_to(100, sers['A']) <= 7 and 21 <= days_to(400, sers['A']) <= 28 else "❌"))

    catalog = {"의상 젬 5종 (30+30+40+40+100)": 240,
               "장식 세트 4종 (소2·중2·대1 = 360, 가정)": 1440,
               "절구·주걱 4종 (80~150 중간값)": 450, "칼 + 컷 이펙트 3종 (100~200 중간값)": 450,
               "접시·포장 3종 (40~80)": 180, "단면 프레임 3종 (30~60)": 135}
    total = sum(catalog.values())
    print("\n### 1.0 젬 판매 목록 전체와 무과금 소요\n")
    print(table(["분류", "젬"], list(catalog.items()) + [("**합계**", total)]))
    for label, key in (("광고 시청 + 반복만", "A"), ("광고 미시청 + 반복만", "B"), ("광고 시청 + 일회성 포함", "C"), ("광고 미시청 + 일회성 포함", "D")):
        d = days_to(total, sers[key])
        txt = f"{d}일" if d else "400일 이상"
        print(f"- {label}: {txt}" + (" ✅(60일 이상)" if (d is None or d >= 60) else " ❌"))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("gems", "all"):
        print_gems()
    if what in ("upgrades", "assistants", "research", "budget", "all"):
        k, G, sp_tot, inc = (print_upgrades() if what in ("upgrades", "all") else solve_upgrades(C))
        if what in ("assistants", "all"): print_assistants(inc)
        if what in ("research", "all"): print_research(inc)
        if what in ("budget", "all"): print_budget(k, G, sp_tot, inc)
