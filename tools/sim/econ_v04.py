# -*- coding: utf-8 -*-
"""
v0.4 광고 중심 젬 경제 시뮬레이터 (수익화 v0.4 2.3, 3.2, 3.3, 5.1)
실행: python tools/sim/econ_v04.py [report|grid|cloud|all]

무엇을 하나:
  v0.4는 인앱결제를 없애고 젬·스킨을 광고와 플레이로만 얻게 했다. 그래서 광고로 생기는 "꾸미기 구매력"
  (말랑젬 + 스킨 광고 해금 진행)이 v0.3보다 크게 늘었다. 이 파일은
    1) 레버(무료 젬 광고 1편당 젬·횟수, 스킨 광고 1편당 가치·하루 한도, 출석·주간 2배에 젬 포함 여부)의
       모든 조합을 계산해 목표를 만족하는 조합을 찾고 (grid)
    2) 채택한 값으로 소요 일수 표를 출력하고 (report)
    3) 클라우드 저장 우선순위 판단에 쓰는 "기기를 잃을 때 잃는 광고 편수"를 계산한다 (cloud).

기존 econ.py는 바꾸지 않는다. 무료 젬 표(GEM의 "new" 값), 일회성 보상(ONETIME, DISCOVER),
레벨 진행(level_by_day), 젬 판매 목록 합계를 econ.py에서 그대로 가져온다.

가정 (econ.py·model.py와 같음):
  - 하루 20분(3세션), 매일 접속·매일 플레이, 모찌 30초, 평균 ★2
  - "광고 최대 시청자" = 젬·스킨이 나오는 광고를 하루 한도까지 모두 보는 사람 (가장 빠른 경우, 상한)
  - 스킨 광고 해금 진행은 스킨 구매에만 쓰이지만, 1.0 판매 목록이 거의 전부 스킨이므로 젬과 같은 구매력으로 센다
"""
import os, sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from econ import pick, levelup_gems, level_by_day, days_to, DISCOVER, C   # econ.py를 import (econ.py의 C = EXP 곡선)

# =============================== 목표 (v0.3 2.3에서 그대로 가져옴) ===============================
# v0.3은 "광고 3회 시청자"가 의상 100젬을 약 7일, 시즌 세트 400젬을 약 4주에 얻도록 맞췄다.
# v0.4는 결제가 없으므로 같은 목표를 "광고 최대 시청자"(상한)에 건다.
# → 광고를 한도까지 다 봐도 v0.3 설계보다 빨라지지 않는다 = 젬 인플레이션이 없다.
TARGET_STEADY = (16.0, 18.3)       # 정상 상태 하루 구매력 (v0.3 econ.py의 '광고 시청' 목표 16~18, 허용 +0.3)
TARGET_100 = (6, 7)                # 의상 100젬 소요 일수 (반복 수입만)
TARGET_400 = (21, 28)              # 시즌 세트 400젬 소요 일수 (반복 수입만)
TARGET_CATALOG_MIN = 60            # 1.0 판매 목록 전체(2,895젬)는 일회성 포함해도 60일 이상
CATALOG = 2895                     # econ.py print_gems()의 판매 목록 합계와 같은 값

# =============================== 레버 후보 ===============================
GRID = {
    "gem_per_ad":   (2, 3),              # 무료 젬 광고 1편당 젬
    "gem_ads":      (2, 3, 4, 5),        # 무료 젬 광고 하루 횟수
    "skin_value":   (1, 2, 3),           # 스킨 광고 1편 = 젬 몇 개 상당 (진행 1칸의 가치)
    "skin_ads":     (0, 1, 2, 3, 5),     # 스킨 광고 하루 한도
    "double_gems":  (True, False),       # 출석 2배·주간 상자 2배 광고가 젬도 2배로 주는가
}

# =============================== 채택값 (grid 결과로 고른 값, 수익화 v0.4 2.3) ===============================
# 고른 이유: 통과 조합 중 "광고 1편 = 2젬"으로 무료 젬 광고와 스킨 광고의 환율이 같아 설명이 쉽고,
#           하루 구매력 17.1이 목표(16~18)의 가운데이며, 스킨 1편 가치가 1젬인 조합(의상 100젬 = 100편)보다 덜 지루하다.
# 광고 편수를 더 늘리는 대안(2젬×3 + 스킨 1젬×5편 = 하루 8.6편)은 소프트런칭 A/B 후보로 남긴다.
ADOPTED = dict(gem_per_ad=2, gem_ads=3, skin_value=2, skin_ads=2, double_gems=False)
ALT_MORE_ADS = dict(gem_per_ad=2, gem_ads=3, skin_value=1, skin_ads=5, double_gems=False)

# 첫 주 선물·승급 선물의 젬 (일회성, 수익화 v0.4 3.2)
# 0으로 둔다: 첫날에 Lv10까지 올라 첫 주 선물과 Stage 2 승급 선물이 같은 날 겹친다.
# 각 30젬이면 첫날 누적이 134젬(v0.3 95젬)이 되어 초반이 너무 후해진다. 0이면 104젬으로,
# v0.3에서 레벨업 2배 광고까지 본 사람(약 108젬)과 같은 수준이다. 선물은 의상·장식(·골드)만 준다.
GIFT_FIRST_WEEK = 0                # Lv5 이후 첫 광고 뒤 (시뮬레이션에서는 1일째: 첫날 Lv10까지 오른다)
GIFT_STAGE = {10: 0, 20: 0}        # Stage 2 승급(Lv10), Stage 3 승급(Lv20)


def attendance_gems(day):
    """그날 출석으로 받는 젬 (7일 주기 + 월 누적 10/20/28일). econ.py와 같은 규칙"""
    cyc = day % 7 or 7
    return pick("new", "att_cycle").get(cyc, 0) + pick("new", "att_month").get(((day - 1) % 30) + 1, 0)


def weekly_gems(day):
    """그날 받는 주간 퀘스트 젬. 7일마다 개별 5개(각 1) + 올클리어 9"""
    if day % 7:
        return 0, 0
    return 5 * pick("new", "weekly_each"), pick("new", "weekly_all")


def simulate(p, ads=True, one_time=False, days=400):
    """하루 단위 누적 구매력(젬 + 스킨 광고 진행의 젬 환산).

    p        : 레버 값 dict (GRID의 키)
    ads      : True = 광고 최대 시청자, False = 광고를 한 편도 안 보는 사람
    one_time : True = 레벨업·레시피 발견·스토리·도감·업적·선물 같은 일회성 젬도 포함
    반환     : 날짜별 누적값 리스트 (index 0 = 1일째 끝)
    """
    cum, out, lv = 0.0, [], 1
    daily_quest = pick("new", "daily_50") + pick("new", "daily_100")      # 일일 퀘스트 상자 젬 (1 + 2)
    for d in range(1, days + 1):
        gain = daily_quest
        att = attendance_gems(d)
        each, allc = weekly_gems(d)
        gain += att + each + allc
        if ads:
            gain += p["gem_per_ad"] * p["gem_ads"]                         # 무료 젬 광고
            gain += p["skin_value"] * p["skin_ads"]                        # 스킨 광고 해금 진행 (젬 환산)
            if p["double_gems"]:
                gain += att + allc                                         # 출석 2배 + 주간 올클리어 상자 2배
        if one_time:
            new_lv = level_by_day(d, C)
            for L in range(lv + 1, new_lv + 1):
                g = levelup_gems("new", L)
                gain += g * (2 if ads else 1)                              # 레벨업 보상 2배 광고 (광고 시청자만)
                gain += GIFT_STAGE.get(L, 0) if ads else 0                 # 승급 선물 (광고 1편으로 받는다)
            for ulv, gem in DISCOVER:
                if lv < ulv <= new_lv:
                    gain += gem                                            # 레시피 발견
            if d == 1:
                gain += 40                                                 # 튜토리얼
                gain += GIFT_FIRST_WEEK if ads else 0                      # 첫 주 선물 (광고 1편)
            if lv < 8 <= new_lv: gain += 8                                 # 메인 챕터 2
            if lv < 10 <= new_lv: gain += 12                               # 챕터 3
            if lv < 20 <= new_lv: gain += 70                               # 챕터 4
            if lv < 6 <= new_lv: gain += 5                                 # 단골 스토리 근사
            if d in (10, 25, 50): gain += {10: 20, 25: 40, 50: 60}[d]       # 도감
            if d % 6 == 0 and d <= 60: gain += 10                          # 업적 100을 60일에 분산
            lv = new_lv
        cum += gain
        out.append(cum)
    return out


def steady_per_day(p, ads=True):
    """정상 상태 하루 평균 구매력 (레벨업·일회성 제외). 출석·주간은 주기 평균"""
    s = simulate(p, ads, one_time=False, days=420)
    return (s[419] - s[209]) / 210            # 210일 구간 평균 (7·30일 주기가 여러 번 들어가 평균이 안정적)


def ads_per_day(p):
    """젬·스킨·출석 관련 광고의 하루 최대 편수.

    double_gems=True : 출석 2배를 매일 1편 + 주간 상자 2배 주 1편(1/7)으로 센다.
    double_gems=False: 젬을 2배로 주지 않으므로 출석 2배 버튼은 골드·장식 상자가 나오는 날
                       (7일 주기 중 1·3·4·6일차 = 4일)에만 뜬다 → 4/7편. 주간 상자(젬 + 장식 1개)는
                       2배로 줄 것이 없어 광고 위치에서 뺀다.
    """
    if p["double_gems"]:
        return p["gem_ads"] + p["skin_ads"] + 1 + 1 / 7
    return p["gem_ads"] + p["skin_ads"] + 4 / 7


def evaluate(p):
    """레버 조합 하나를 평가해 지표와 통과 여부를 돌려준다"""
    rec = simulate(p, True, one_time=False)
    full = simulate(p, True, one_time=True)
    d100, d400 = days_to(100, rec), days_to(400, rec)
    dcat = days_to(CATALOG, full) or 999
    st = steady_per_day(p, True)
    ok = (TARGET_STEADY[0] <= st <= TARGET_STEADY[1] and d100 is not None and TARGET_100[0] <= d100 <= TARGET_100[1]
          and d400 is not None and TARGET_400[0] <= d400 <= TARGET_400[1] and dcat >= TARGET_CATALOG_MIN)
    return dict(steady=st, d100=d100, d400=d400, dcat=dcat, ads=ads_per_day(p), ok=ok)


def table(head, rows):
    """마크다운 표 문자열"""
    out = ["| " + " | ".join(map(str, head)) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    return "\n".join(out)


def print_grid():
    """모든 조합 중 목표를 통과한 것만, 광고 편수가 많은 순(수익)으로 출력"""
    keys = list(GRID)
    passed = []
    for vals in product(*(GRID[k] for k in keys)):
        p = dict(zip(keys, vals))
        if p["skin_ads"] == 0 and p["skin_value"] != GRID["skin_value"][0]:
            continue                                   # 스킨 광고 0편이면 가치는 의미가 없으니 하나만 센다
        r = evaluate(p)
        if r["ok"]:
            passed.append((p, r))
    # 정렬 기준: ① 젬·스킨 광고 편수 많은 순(광고 수익) ② 스킨 1편 가치 높은 순(체감) ③ 정상 상태가 목표 중앙 17에 가까운 순
    passed.sort(key=lambda x: (-x[1]["ads"], -x[0]["skin_value"], abs(x[1]["steady"] - 17)))
    print("## 레버 조합 탐색 (목표 통과한 조합, 광고 편수 많은 순)\n")
    print(f"목표: 광고 최대 시청자 기준 정상 상태 {TARGET_STEADY[0]}~{TARGET_STEADY[1]}/일, 의상 100젬 {TARGET_100[0]}~{TARGET_100[1]}일, "
          f"세트 400젬 {TARGET_400[0]}~{TARGET_400[1]}일, 판매 목록 전체 {TARGET_CATALOG_MIN}일 이상 (일회성 포함)\n")
    rows = []
    for p, r in passed[:15]:
        rows.append((f"{p['gem_per_ad']}젬×{p['gem_ads']}", f"{p['skin_value']}젬×{p['skin_ads']}편", "예" if p["double_gems"] else "아니오",
                     f"{r['ads']:.1f}", f"{r['steady']:.1f}", r["d100"], r["d400"], r["dcat"]))
    print(table(["무료 젬 광고", "스킨 광고", "출석·주간 2배에 젬", "젬·스킨 광고 편수/일", "하루 구매력", "100젬", "400젬", "목록 전체"], rows))
    print(f"\n통과 {len(passed)}개 조합 (상위 15개만 표시)")


def print_report():
    """채택값과 v0.4 초안·v0.3을 나란히 비교"""
    v03 = dict(gem_per_ad=3, gem_ads=3, skin_value=0, skin_ads=0, double_gems=False)
    draft = dict(gem_per_ad=3, gem_ads=5, skin_value=5, skin_ads=5, double_gems=True)   # v0.4 초안 (2026-12-07 첫 판)
    print("## v0.3 / v0.4 초안 / v0.4 채택 비교 (광고 최대 시청자)\n")
    rows = []
    for name, p in (("v0.3 (무료 젬 3×3)", v03), ("v0.4 초안 (3×5 + 스킨 5×5 + 2배 젬)", draft), ("**v0.4 채택**", ADOPTED),
                    ("대안: 광고 더 많이 (A/B 후보)", ALT_MORE_ADS)):
        r = evaluate(p)
        rows.append((name, f"{r['ads']:.1f}" if p["skin_ads"] else f"{p['gem_ads']}", f"{r['steady']:.1f}", r["d100"], r["d400"], r["dcat"],
                     "✅" if r["ok"] else "❌"))
    print(table(["안", "젬·스킨 광고 편수/일", "하루 구매력(정상)", "100젬(일)", "400젬(일)", "목록 전체(일, 일회성 포함)", "목표"], rows))
    print("\n(v0.3 행의 편수는 무료 젬 광고만. 출석·주간 2배 광고는 v0.3에 없었다)")

    p = ADOPTED
    print("\n## 채택값 상세\n")
    print(f"- 무료 젬 광고: {p['gem_per_ad']}젬 × 하루 {p['gem_ads']}회 = {p['gem_per_ad'] * p['gem_ads']}젬")
    print(f"- 스킨 광고 해금: 1편 = {p['skin_value']}젬 상당, 하루 {p['skin_ads']}편 = {p['skin_value'] * p['skin_ads']}젬 상당")
    print(f"- 출석·주간 2배가 젬도 2배로 주는가: {'예' if p['double_gems'] else '아니오 (출석 2배는 골드·장식 상자가 나오는 날만, 주간 상자 2배 광고는 없음)'}")
    print(f"- 광고 미시청자 하루: {steady_per_day(p, False):.1f}젬 (v0.3과 같음)")

    print("\n### 상품 가격별 소요 일수 (채택값)\n")
    sers = {"A": simulate(p, True, False), "B": simulate(p, False, False), "C": simulate(p, True, True), "D": simulate(p, False, True)}
    rows = []
    for name, price in (("의상 30", 30), ("의상 40", 40), ("의상 100 (왕관)", 100), ("칼 스킨 200", 200), ("시즌 세트 400", 400), ("판매 목록 전체", CATALOG)):
        rows.append((name,) + tuple(days_to(price, sers[k]) or "400+" for k in "ABCD"))
    print(table(["상품", "광고 최대+반복만", "광고 없음+반복만", "광고 최대+일회성 포함", "광고 없음+일회성 포함"], rows))
    w = sers["C"]
    print(f"\n광고 최대 + 일회성 누적: 1일 {w[0]:.0f} / 3일 {w[2]:.0f} / 7일 {w[6]:.0f} / 14일 {w[13]:.0f} / 30일 {w[29]:.0f} / 60일 {w[59]:.0f}")

    print("\n### 스킨 하나를 광고만으로 해금할 때 필요한 편수 (채택값)\n")
    rows = []
    for name, price in (("의상 30", 30), ("의상 100", 100), ("칼 스킨 200", 200), ("시즌 세트 400", 400)):
        n = -(-price // p["skin_value"])                         # 올림 나눗셈: 필요한 편수
        rows.append((name, f"{n}편", f"{-(-n // p['skin_ads'])}일 (하루 {p['skin_ads']}편)"))
    print(table(["상품", "필요 편수", "스킨 광고만으로"], rows))
    print("\n스킨 광고 진행은 젬과 섞어 쓸 수 있다: 남은 칸 × 스킨 1편 가치만큼 젬으로 마저 산다 (수익화 v0.4 3.3).")


def print_cloud():
    """클라우드 저장 우선순위 판단: 기기를 잃으면 사라지는 '광고 편수'와 '플레이 일수'

    v0.4에서는 결제 복원이 없다. 대신 계정 단위 자산(젬, 젬·광고로 얻은 스킨)이 전부 광고 시청과
    플레이 시간으로 쌓인다. 기기를 바꾸거나 앱을 지우면 클라우드 없이는 이것이 모두 사라진다.
    """
    p = ADOPTED
    per_day_ads = ads_per_day(p)
    print("## 클라우드 저장: 기기를 잃을 때 사라지는 것 (광고 최대 시청자, 채택값)\n")
    rows = []
    full = simulate(p, True, True)
    for day in (7, 30, 60, 90):
        rows.append((f"{day}일째", f"{full[day - 1]:.0f}", f"{per_day_ads * day:.0f}편", f"{day * 20 / 60:.0f}시간"))
    print(table(["시점", "누적 구매력(젬 환산)", "그동안 본 젬·스킨 광고", "플레이 시간"], rows))
    print("\n(전체 광고 편수는 오프라인 2배·팁 2배 등까지 더하면 이보다 많다. 목표 하루 5~7편 × 일수)")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("grid", "all"): print_grid(); print()
    if what in ("report", "all"): print_report(); print()
    if what in ("cloud", "all"): print_cloud()
