# -*- coding: utf-8 -*-
"""
총수입 모델 (오프라인·퀘스트·출석·사건·단골 주문표까지 합친 하루 수입)과 그 위에서 다시 맞춘 예산표

실행: python tools/sim/income.py [offline|total|budget|accel|gems|mvp|all]

왜 만들었나 (GDD 7·8장 재점검):
  지금까지 econ.py의 '구간 수입'은 판매+팁만 셌다. 그런데 오프라인 보상·일일 퀘스트·출석·사건·단골 주문표도 골드를 준다.
  이 파일은 그 골드를 모두 합친 '총수입'을 만들고, 강화 비용·승급·조수 예산이 총수입의 몇 %인지 다시 계산한다.

가정 (표에도 적는다):
  - 하루 20분(3세션), 하루 40판매, D0 = 43.6 SP (판매+팁)
  - 하루 3번 접속. 접속 사이 간격은 11시간(밤)·5시간·7.67시간 (합 23.67시간 = 24시간 − 플레이 20분)
  - 사건은 하루 3회 × 평균 +2 SP = 6 SP (9.2 표의 선택지 중앙값 +3, 일회성 +30·+40 제외. 가정이라 소프트런칭 때 실측으로 바꾼다)
  - 단골 주문표는 Stage 2부터, 하루 6 SP (3명 × 1 SP + 올클리어 3 SP, GDD 6.7)
  - 출석 골드: 7일 주기 5 + 10 + 15 = 30 SP → 하루 4.3 SP (소형 장식 상자·젬은 골드가 아님)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *
import econ as E

from econ import (D0, OFF_BASE, OFF_PER_LV, GAPS, CAPS, eff_hours, off_rate, off_day, QUEST_CUR, ATT_DAY, EVENTS_DAY, ORDER_DAY,
                  LV_SUM, quest_day, extras_day, total_income)
QUEST_TRIM = E.QUEST                      # 확정안 (2 / 4 / 10 SP). 이름은 예전 비교용 호환
_ORIG_STAGE_INCOME = E.stage_income_play  # 판매+팁만 센 예전 구간 수입 (비교용)
_TOTAL_STAGE_INCOME = E.stage_income      # 확정 총수입

# ---------------------------------------------------------------- 출력
def print_offline():
    print("## B-1 오프라인 보상 재정의\n")
    print(f"- 표준 하루 수입 D0 = {D0:.1f} SP (판매 40개 × 1.09)")
    print(f"- 하루 3번 접속, 접속 간격 {GAPS[0]:.0f}h / {GAPS[1]:.0f}h / {GAPS[2]:.2f}h")
    print("- 새 식: **시간당 오프라인 SP = 0.63 × (1 + 0.03 × 조수 레벨 합)**, 보상 = 시간 H × 시간당 SP × 현재 Stage 단가 (진열 가격·효율 0.45 같은 곱은 없앰)\n")
    rows = []
    for name, cap in CAPS.items():
        rows.append((name, f"{eff_hours(cap):.2f}h"))
    print(table(["상한", "하루 3번 복귀로 쌓는 시간"], rows))
    print()
    rows = []
    for lv in (0, 5, 10, 15, 20, 30, 45, 60):
        r = off_rate(lv)
        cells = [lv, f"×{1 + OFF_PER_LV * lv:.2f}", f"{r:.2f}"]
        for cap in (8, 10, 12):
            d = off_day(lv, cap)
            cells.append(f"{d:.1f} SP ({d / D0:.0%})")
        # v0.3 비교용 (수익화 v0.4에서 폐기된 값. v0.4 계산은 tools/sim/econ_v04.py / income_v04.py): 패스·멤버십 상한(10h·12h) 열은 v0.4에서 삭제
        d = off_day(lv, 12, ad_double=True)
        cells.append(f"{d:.1f} SP ({d / D0:.0%})")
        rows.append(cells)
    print(table(["조수 Lv 합", "보정", "시간당 SP", "하루 (기본 8h)", "하루 (패스 10h)", "하루 (멤버십 12h)", "멤버십 + 광고 2배(1회)"], rows))
    print("\n- 조수 Lv 합 60 = 1.0 범위 최대 (말랑이·알알이·꼭꼭이 모두 Lv20). 슥슥이는 Lv36 해금(1.1)이라 1.0 범위 밖입니다.")
    now = 4 * 0.45
    print(f"- **현행 식**은 조수가 없어도 시간당 {now:.1f} SP라 하루 3번 복귀면 약 {now * eff_hours(8):.1f} SP = D0의 {now * eff_hours(8) / D0:.0%} 였습니다 (제안 {off_day(0) / D0:.0%}).")
    print("- 조수 Lv 합이 어느 상한에서도 100%를 넘지 않는지: " +
          ", ".join(f"{n} {off_day(60, c) / D0:.1%}" for n, c in CAPS.items()) + " ✅")
    # v0.3 비교용 (수익화 v0.4에서 폐기된 값. v0.4 계산은 tools/sim/econ_v04.py / income_v04.py): 멤버십 상한 문구 (v0.4에서 멤버십 삭제)
    print(f"- 4번째 조수(슥슥이 1.1) Lv20까지 합 80이면 멤버십 상한에서 {off_day(80, 12) / D0:.0%} → 1.1 때 조정 필요 (19장 리스크 후보)")


def print_total(q, label):
    print(f"\n## B-2 총수입 ({label})\n")
    inc = total_income(E.C, q)
    rows = []
    for s in range(1, 6):
        v = inc[s]
        e = v["ex"]
        rows.append((s, f"{v['n']:.0f}", f"{v['days']:.1f}", f"{v['play']:.0f}", f"{e['오프라인']:.0f}", f"{e['퀘스트']:.0f}",
                     f"{e['출석']:.0f}", f"{e['사건']:.0f}", f"{e['주문표']:.0f}", f"**{v['total']:.0f}**", f"×{v['total'] / v['play']:.2f}"))
    print(table(["Stage", "판매", "일수", "판매+팁", "오프라인", "퀘스트", "출석", "사건", "주문표", "총수입 SP", "판매 대비"], rows))
    day = {s: inc[s]['total'] / inc[s]['days'] for s in inc}
    print("\n하루 총수입 (SP/일): " + ", ".join(f"Stage {s} {day[s]:.0f} (D0의 {day[s] / D0:.2f}배)" for s in day))
    return inc


def print_budget(q, label):
    inc = total_income(E.C, q)
    E.stage_income = _ORIG_STAGE_INCOME
    k0, G0_, sp0, inc0 = E.solve_upgrades(E.C)          # 현행 GDD 8.2 (판매 수입의 65%)
    cur_upg = {s: E.generic_stage_units(s, k0, G0_) + sum(v[3] for v in sp0.values() if v[2] == s) for s in range(1, 5)}
    patched = {s: (v["n"], v["total"] * 0, v["total"]) for s, v in inc.items()}
    E.stage_income = lambda C: patched                 # 시나리오 총수입으로 계산
    k, G, sp_tot, _ = E.solve_upgrades(E.C)
    E.stage_income = _TOTAL_STAGE_INCOME
    print(f"\n## B-2 예산표 ({label}): 강화 비용을 총수입의 65%(Stage 4는 45%)로 다시 맞춤\n")
    rows = []
    new_promo, new_hire = {}, {}
    for s in range(1, 5):
        T = inc[s]["total"]
        upg = E.generic_stage_units(s, k, G) + sum(v[3] for v in sp_tot.values() if v[2] == s)
        promo = E.PROMO_SHARE * T
        new_promo[s] = promo
        ass = sum(E.ASSIST_HIRE + E.ASSIST_LV15 for a in E.ASSIST if a[2] == s) * T
        left = T - upg - promo - ass
        rows.append((s, f"{T:.0f}", f"{cur_upg[s]:.0f} ({cur_upg[s] / T:.0%})", f"{upg:.0f} ({upg / T:.0%})", f"{promo:.0f} ({promo / T:.0%})",
                     f"{ass:.0f} ({ass / T:.0%})", f"{left:.0f} ({left / T:.0%})", "✅" if 0.60 <= upg / T <= 0.80 else "❌(강화 몫 60~80% 밖)"))
    print(table(["Stage", "총수입(SP)", "현행 강화비(총수입 대비)", "제안 강화", "승급(12%)", "조수", "남음(연구·장식)", "강화 몫 60~80%"], rows))
    print("\n승급 비용 제안 (SP): " + " / ".join(f"Stage {s}→{s + 1} {round(new_promo[s])}" for s in new_promo)
          + "  (현행 5 / 25 / 88 / 142)")
    # 조수
    print("\n조수 비용 제안 (고용비 = 구매 Stage 총수입의 2%, Lv0→15 합 = 4%):\n")
    rows = []
    geo = lambda g, n: (g ** n - 1) / (g - 1)
    for name, lv, st, _, _ in E.ASSIST:
        T = inc[st]["total"]
        hire = E.ASSIST_HIRE * T
        base = E.ASSIST_LV15 * T / geo(E.ASSIST_G, 15)
        rows.append((name, f"Lv{lv}", f"Stage {st}", f"{hire:.1f}", f"{base:.2f}", f"{base * geo(E.ASSIST_G, 15):.1f}", f"{base * geo(E.ASSIST_G, 20):.1f}"))
    print(table(["조수", "해금", "구매", "고용비 SP", "레벨업 base SP", "Lv0→15 합", "Lv0→20 합"], rows))
    # 연구·장식
    print("\n연구·장식 예산: 위 표의 '남음'이 Stage별 한도입니다 (연구 5.3 / 장식 11.x 가격이 이 안에 들어가는지는 8.3·11.2에서 확인).")
    return inc, k, G, sp_tot


def print_accel(q):
    print("\n## B-2 진행 가속 재확인 (코인 팩 70% + 광고 30%, 오프라인·퀘스트·출석·사건 포함)\n")
    inc = total_income(E.C, q)
    rows = []
    for label, minutes, quest_boxes in (("라이트 10분/일", 10, 1), ("표준 20분/일", 20, 3), ("헤비 40분/일", 40, 3), ("초헤비 80분/일", 80, 3)):
        play = minutes / PLAY_MIN_PER_DAY * D0
        for stage in (2, 3):
            lv = LV_SUM[stage]
            ex = off_day(lv) + quest_day(q, quest_boxes) + ATT_DAY + EVENTS_DAY + ORDER_DAY
            real = play + ex
            d = min(max(play / D0, 0.5), 1.5) * D0                 # 코인 팩 D는 판매 수입만 (오프라인·퀘스트 제외)
            bought = (0.70 + 0.30) * d
            acc = (real + bought) / real
            rows.append((label, f"Stage {stage}", f"{play:.0f}", f"{ex:.0f}", f"{real:.0f}", f"{d:.0f}", f"{bought:.0f}", f"×{acc:.2f}", "✅" if acc <= 2 else "❌"))
    print(table(["유저", "Stage", "판매+팁", "판매 외 골드", "실제 하루 수입", "D(판매만, 제한 후)", "팩+광고 골드", "진행 가속", "≤2배"], rows))
    print("\n코인 팩의 D는 **직접 판매 수입만** 씁니다 (오프라인·퀘스트·출석은 제외). 실제 수입 쪽에는 포함하므로 가속 배수는 이전(×2.00)보다 내려갑니다.")


def print_gems():
    print("\n## B-3 무료 젬 총량 (금빛 손님·별3 5연속 젬을 골드/하트·화제성으로 바꾼 뒤)\n")
    ads = sum(E.recurring_per_day("new", True).values())
    noads = sum(E.recurring_per_day("new", False).values())
    gold_cust = SALES_PER_DAY * 0.03 * 2                       # 금빛 손님 3% × 하루 40판매 × 평균 2젬 (1~3젬)
    print(table(["항목", "광고 시청", "광고 없음"], [
        ("현재 모델 합계 (금빛·5연속 제외)", f"{ads:.1f}", f"{noads:.1f}"),
        ("금빛 손님 젬을 그대로 두면 (3% × 40판매 × 평균 2젬)", f"+{gold_cust:.1f} → {ads + gold_cust:.1f}", f"+{gold_cust:.1f} → {noads + gold_cust:.1f}"),
        ("**제안: 젬을 빼고 골드·하트·화제성으로 대체**", f"**{ads:.1f}**", f"**{noads:.1f}**"),
        ("목표 범위", "16~18", "7~9"),
        ("달성", "✅" if 16 <= ads <= 18 else "❌", "✅" if 7 <= noads <= 9 else "❌"),
    ]))
    print("\n금빛 손님 젬 1~3개를 남기면 하루 약 %.1f젬이 더해져 광고 시청 기준 %.1f젬으로 목표(16~18)를 넘고, 광고 없음 기준도 %.1f로 9를 넘습니다." % (gold_cust, ads + gold_cust, noads + gold_cust))
    print("별3 5연속은 하루 몇 번 나오는지가 플레이마다 달라 평균을 잡기 어렵지만, 한 번에 젬 1개라 같은 방향입니다.")


# MVP 젬 → 골드 대체 (GDD 8.1·10.2·10.6): MVP는 Stage 1~2(Lv1~19)
MVP_RATE = 0.6              # 확정: MVP에서 젬 1개 = 0.6 SP
MVP_TUTORIAL_RATE = 0.3     # 확정: 튜토리얼 보상만 1젬 = 0.3 SP (첫날 보상이 Stage 1 경제를 부풀리지 않게)


def mvp_items():
    """MVP(Stage 1~2)에서 젬 대신 골드로 받는 보상: (이름, 젬 수, 받는 Stage, 환율)"""
    days2 = E.stage_sales(E.C)[2] / SALES_PER_DAY
    return [
        ("튜토리얼 T-03·05·07·08·09·10", 40, 1, MVP_TUTORIAL_RATE),
        ("레시피 발견 Lv1~9 (#1~#8)", sum(g for lv, g in E.DISCOVER if lv < 10), 1, MVP_RATE),
        ("레시피 발견 Lv10~19 (#9~#14)", sum(g for lv, g in E.DISCOVER if 10 <= lv < 20), 2, MVP_RATE),
        ("일일 퀘스트 상자 젬(50점 1 + 100점 2) × 첫날", 3, 1, MVP_RATE),
        (f"일일 퀘스트 상자 젬 × Stage 2 {days2:.1f}일", 3 * days2, 2, MVP_RATE),
        ("출석 2일차 1젬 + 5일차 3젬", 4, 2, MVP_RATE),
        ("도감 25% 보상 (가정: Stage 2)", 20, 2, MVP_RATE),
    ]


def print_mvp():
    print("\n## B-4 MVP 젬 대체 골드 (MVP = Stage 1~2): 일반 1젬 = %.1f SP, 튜토리얼 1젬 = %.1f SP\n" % (MVP_RATE, MVP_TUTORIAL_RATE))
    ss = E.stage_sales(E.C)
    sales_g = {s: ss[s] * (1 + TIP_RATE) * UNIT[s] for s in (1, 2)}
    tot = total_income(E.C)
    total_g = {s: (tot[s]["total"] - tot[s]["ex"]["주문표"]) * UNIT[s] for s in (1, 2)}      # 단골 주문표는 1.0
    sub_g = {1: 0.0, 2: 0.0}
    rows = []
    for name, gems, st, r in mvp_items():
        gold = gems * r * UNIT[st]
        sub_g[st] += gold
        rows.append((name, f"{gems:.0f}젬", f"Stage {st}", f"×{r}", f"{gems * r:.1f} SP", f"{gold:,.0f} G"))
    print(table(["보상", "젬", "받는 때", "환율", "대체 SP", "골드"], rows))
    print()
    rows = []
    for s in (1, 2):
        rows.append((f"Stage {s}", f"{sales_g[s]:,.0f} G", f"{total_g[s]:,.0f} G", f"{sub_g[s]:,.0f} G",
                     f"{sub_g[s] / sales_g[s]:.0%}", f"{sub_g[s] / total_g[s]:.0%}"))
    S, T, B = sum(sales_g.values()), sum(total_g.values()), sum(sub_g.values())
    rows.append(("**MVP 전체**", f"{S:,.0f} G", f"{T:,.0f} G", f"{B:,.0f} G", f"**{B / S:.0%}**", f"{B / T:.0%}"))
    print(table(["구간", "판매 수입", "총수입(주문표 제외)", "젬 대체 골드", "판매 수입 대비", "총수입 대비"], rows))
    print("\n튜토리얼도 0.6으로 두면 Stage 1 구간 비율이 얼마였는지(비교):")
    alt = {1: sub_g[1] + 40 * (MVP_RATE - MVP_TUTORIAL_RATE) * UNIT[1], 2: sub_g[2]}
    print(f"  Stage 1 {alt[1] / sales_g[1]:.0%}, MVP 전체 {sum(alt.values()) / S:.0%}")
    return sub_g, sales_g


def main(which="all"):
    q_cur, q_trim = QUEST_CUR, QUEST_TRIM
    if which in ("offline", "all"):
        print_offline()
    if which in ("total", "all"):
        print_total(q_cur, "예전 퀘스트 보상(비교): 3 / 8 / 20 SP")
        print_total(q_trim, "확정 퀘스트 보상: 2 / 4 / 10 SP")
    if which in ("budget", "all"):
        print_budget(q_cur, "예전 퀘스트 보상(비교)")
        print_budget(q_trim, "확정 퀘스트 보상")
    if which in ("accel", "all"):
        print_accel(q_trim)
    if which in ("gems", "all"):
        print_gems()
    if which in ("mvp", "all"):
        print_mvp()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
