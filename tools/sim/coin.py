# -*- coding: utf-8 -*-
"""
코인 팩(F2) + SP·젬 환율 + 장식·스킨 골드 가격(F11) 계산
실행: python tools/sim/coin.py

핵심 정의:
  D0 = 표준 하루 수입 = 하루 40판매(20분 × 2판/분) × (1 + 팁 9%) SP  (SP는 Stage와 무관하게 같은 값)
  D  = 내 하루 수입 = 최근 7일(활동한 날) 일평균 판매 수입을 [0.5 × D0, 1.5 × D0]로 제한한 값
       (제한 이유: 헤비 유저가 코인 팩으로 골드를 싸게 사서 장식을 골드로 사는 꼼수를 막고, 라이트 유저의 가속도 2배로 묶는다)
  코인 팩 = D의 일정 비율을 골드로 지급. 골드 = SP 비율 × 현재 Stage의 단가(평균 판매가)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import *

D0 = SALES_PER_DAY * (1 + TIP_RATE)              # 표준 하루 수입(SP) = 43.6
D_MIN, D_MAX = 0.5, 1.5                          # D의 제한 (D0 대비)

# ---- 제안 (현재 GDD 값은 비교용) ----
PACKS_CUR = [("한 시간분", "현재 시간당 평균 수입 × 1", 15, 3), ("여섯 시간분", "× 6", 80, 2), ("하루분", "× 24", 280, 1)]
PACKS = [("소", 0.15, 10, 4), ("중", 0.35, 22, 2), ("대", 0.70, 42, 1)]    # (이름, D 비율, 젬, 하루 구매 한도)
PACK_DAILY_CAP = 0.70            # 팩으로 하루에 받을 수 있는 합계 상한 (D 대비)
AD_REFILL_MIN = 2                # '코인 부족 보충' 광고 1회 상한 = 현재 수입 2분치
AD_REFILL_PER_DAY = 3
USER_EX = [("소", 0.25, 15, 4), ("중", 1.00, 80, 2), ("대", 3.00, 280, 1)]  # 사용자 예시 비율 (25/100/300%) + 현재 가격·한도

# v0.3 비교용 (수익화 v0.4에서 폐기된 값. v0.4 계산은 tools/sim/econ_v04.py / income_v04.py): "1젬 ≈ 20원" 기준은 v0.4 결정 26에서 폐기 (기준: 광고 1편 = 2젬)
GEM_WON = 20                    # 1젬 ≈ 20원


def accel(real_income_ratio, d_ratio, bought):
    """진행 가속 배수 = (실제 수입 + 구매·광고로 받는 골드) / 실제 수입. 비율은 모두 D0 대비"""
    return 1 + bought * d_ratio / real_income_ratio


def main():
    print("## F2 코인 팩 (일일 수입 비율 방식)\n")
    print(f"표준 하루 수입 D0 = {SALES_PER_DAY}판매 × {1 + TIP_RATE:.2f} = {D0:.1f} SP/일 (Stage와 무관). "
          f"D = 내 7일 평균 하루 수입을 {D_MIN}×D0 ~ {D_MAX}×D0로 제한\n")
    rows = []
    for name, ratio, gem, cap in PACKS:
        rows.append((name, f"D의 {ratio:.0%}", f"{ratio * D0:.1f} SP (표준 유저)", gem, f"{gem * GEM_WON:,}원", f"{gem / ratio:.0f}젬/D",
                     f"{cap}회", f"{ratio * cap:.0%}"))
    print(table(["팩", "지급량", "표준 유저 기준", "젬 가격", "원화", "D당 젬(단가)", "하루 최대 구매", "그 팩 최대 합계"], rows))
    print(f"\n팩 하루 합계 상한 {PACK_DAILY_CAP:.0%} (공통). '코인 부족 보충' 광고: 부족분 ≤ 현재 수입 {AD_REFILL_MIN}분치(= D의 {AD_REFILL_MIN / 20:.0%}) × 하루 {AD_REFILL_PER_DAY}회 "
          f"= 최대 D의 {AD_REFILL_MIN / 20 * AD_REFILL_PER_DAY:.0%}. 팩 {PACK_DAILY_CAP:.0%} + 광고 {AD_REFILL_MIN / 20 * AD_REFILL_PER_DAY:.0%} = D의 {PACK_DAILY_CAP + AD_REFILL_MIN / 20 * AD_REFILL_PER_DAY:.0%} → 가속 2배 이내\n")
    print("### 현재 GDD 코인 팩과 비교 (표준 유저, '시간당 수입' = 활동 중 수입을 24시간으로 곱한 값이라 하루 20분 유저에게는 과대)\n")
    rows = []
    for name, desc, gem, cap in PACKS_CUR:
        hours = {"한 시간분": 1, "여섯 시간분": 6, "하루분": 24}[name]
        d_equiv = hours * 60 / PLAY_MIN_PER_DAY      # 시간당 활동 수입(= D0/20분×60) × 시간
        rows.append((name, desc, gem, f"{d_equiv:.0%} of D0", cap, f"{d_equiv * cap:.0%}"))
    print(table(["현재 팩", "내용", "젬", "D0 대비 지급량(환산)", "하루 한도", "한도 다 쓰면"], rows))
    print("→ 현재 '시간당 활동 수입' 기준은 1시간분이 하루 수입의 300%라 소형 팩 하루 3회만으로도 9일치가 됩니다.")

    print("\n### 진행 가속 (한도를 전부 써도) — 플레이 시간별\n")
    ad_ratio = AD_REFILL_MIN / 20 * AD_REFILL_PER_DAY
    rows = []
    for label, minutes in (("라이트 10분/일", 10), ("표준 20분/일", 20), ("헤비 40분/일", 40), ("초헤비 80분/일", 80)):
        real = minutes / PLAY_MIN_PER_DAY                      # D0 대비 실제 수입
        d = min(max(real, D_MIN), D_MAX)                       # 제한된 D
        got = d * (PACK_DAILY_CAP + ad_ratio)                  # 팩+광고로 받는 골드 (D0 단위)
        rows.append((label, f"{real:.2f}×D0", f"{d:.2f}×D0", f"{got:.2f}×D0", f"×{1 + got / real:.2f}", "✅" if 1 + got / real <= 2.0001 else "❌"))
    print(table(["유저", "실제 하루 수입", "D(제한 후)", "팩+광고 받는 골드", "진행 가속", "≤2배"], rows))

    print("\n### 사용자 예시 비율 (소 25% / 중 100% / 대 300%) 검토\n")
    rows = []
    for name, ratio, gem, cap in USER_EX:
        best = min(cap, int(PACK_DAILY_CAP / ratio + 1e-9)) if ratio <= PACK_DAILY_CAP else 0
        rows.append((name, f"{ratio:.0%}", f"{ratio * D0:.0f} SP", f"한도 {cap}회", f"하루 상한 {PACK_DAILY_CAP:.0%} 안에서 최대 {best}회"))
    print(table(["팩", "지급량", "표준 유저 기준", "현재 한도", "제안 상한 적용 시"], rows))
    print("→ 중(100%)·대(300%)는 한 번만 사도 하루 수입의 100%를 넘어 가속 2배를 깨므로, 이 비율을 쓰려면 하루가 아니라 주 단위 한도가 필요합니다. "
          "제안은 15/35/70% 세 단계로 낮추고 하루 합계 상한 70%를 둡니다.")

    # ---- SP ↔ 젬 환율 ----
    print("\n## F11 환율: 1 SP ≈ 몇 젬 ≈ 몇 원\n")
    best = max(r / g for _, r, g, _ in PACKS)                  # D당 최저 젬 가격 팩의 D/젬 (비율/젬)
    rows = []
    for label, dr in (("라이트 (D 하한 0.5×D0)", D_MIN), ("표준 (D = D0)", 1.0), ("헤비 (D 상한 1.5×D0)", D_MAX)):
        sp_per_gem = best * D0 * dr                            # 최고 효율 팩으로 젬 1개가 사는 SP
        rows.append((label, f"{sp_per_gem:.3f} SP", f"{1 / sp_per_gem:.2f}젬", f"{GEM_WON / sp_per_gem:.1f}원"))
    print(table(["유저", "1젬으로 살 수 있는 골드(SP)", "1 SP를 사는 데 드는 젬", "1 SP ≈ 원"], rows))
    r_max = best * D0 * D_MAX
    r_std = best * D0

    print("\n## F11 장식·스킨 가격: 같은 아이템의 골드 경로가 젬 경로보다 항상 비싸게\n")
    MULT = 1.25
    print(f"규칙: 골드 가격(SP) = 젬 가격 × {MULT}. 검산: 헤비 유저 최고 환율({r_max:.2f} SP/젬)로 젬→골드→구매해도 젬 가격 이상이어야 한다.\n")
    items = [("장식 소", 50, 20), ("장식 중", 200, 60), ("장식 대", 800, 200)]
    rows = []
    for name, cur_sp, gem in items:
        sp = round(gem * MULT)
        rows.append((name, f"{cur_sp} SP", f"{gem}젬", f"{cur_sp / r_max:.0f}젬", f"{sp} SP", f"{sp / r_std:.0f}젬", f"{sp / r_max:.0f}젬",
                     "✅" if sp / r_max >= gem else "❌"))
    print(table(["아이템", "현재 골드", "젬 가격", "현재 골드 경로(헤비 환산)", "제안 골드(SP)", "표준 환산 젬", "헤비 환산 젬", "꼼수 없음"], rows))
    print("\n현재 GDD(소 50 / 중 200 / 대 800 SP)는 헤비 환산 젬이 28/112/448젬이라 젬 가격(20/60/200)보다 비싸서 꼼수는 없지만, "
          "골드 가격이 구간 수입 대비 너무 큽니다 (대 800 SP = Stage 2 수입의 4배).")
    import econ as E
    stage_income_sp = {s: v[2] for s, v in E.stage_income(E.C).items()}      # 총수입(SP): 판매+팁 + 오프라인·퀘스트·출석·사건·주문표
    rows = []
    for name, cur_sp, gem in items:
        sp = round(gem * MULT)
        rows.append((name, f"{sp} SP") + tuple(f"{sp / stage_income_sp[s]:.0%}" for s in range(1, 5)))
    print("\n제안 골드 가격이 Stage 총수입(SP)에서 차지하는 비율:\n")
    print(table(["아이템", "제안 가격", "Stage 1", "Stage 2", "Stage 3", "Stage 4"], rows))
    print("장식·꾸미기는 Stage 예산의 '남은 10~20%'에서 산다고 보면, 소·중은 Stage 2부터 부담 없이, 대는 Stage 3부터 현실적입니다.")

    print("\n### 골드로만 파는 의상 3종 (젬 경로 없음 → 꼼수 없음). 가격은 젬 의상 30~40젬과 같은 가치대\n")
    rows = [("모찌 귀 머리띠(예)", 25), ("요리사 반창고(예)", 40), ("작은 모자(예)", 60)]
    print(table(["의상", "제안 골드(SP)", "표준 유저 소요(하루 수입 43.6 SP 기준)"], [(n, sp, f"{sp / D0:.1f}일치") for n, sp in rows]))

    print("\n### 젬 상품(스킨)의 젬 가격 대비 골드 환산 (참고: 골드 경로가 없는 상품)\n")
    sk = [("절구·주걱", 80, 150), ("칼 + 컷 이펙트", 100, 200), ("접시·포장", 40, 80), ("단면 프레임", 30, 60), ("시즌 세트", 250, 400)]
    print(table(["스킨", "젬 가격", "표준 환산 골드(SP)", "원화"], [(n, f"{a}~{b}", f"{a * r_std:.0f}~{b * r_std:.0f}", f"{a * GEM_WON:,}~{b * GEM_WON:,}원") for n, a, b in sk]))


if __name__ == "__main__":
    main()
