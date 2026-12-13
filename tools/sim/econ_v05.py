# -*- coding: utf-8 -*-
"""
v0.5 완전 무료 젬 경제 시뮬레이터 (광고·결제 없음)
실행: python tools/sim/econ_v05.py

동작 원리:
  - econ.py의 무료 젬 표에서 일일 퀘스트 상자 값(50점·100점)만 v0.5 값으로 바꿔 끼운다.
  - 계산식은 econ_v04.simulate()의 '광고를 안 보는 사람' 경로(ads=False)를 그대로 쓴다.
  - 따라서 econ.py·econ_v04.py 파일은 고치지 않고 이력으로 남는다.
"""
import os, sys

# 출력 인코딩을 UTF-8로 고정한다.
#  - Windows 기본 콘솔은 cp949라서, 그대로 print하면 표의 한글이 깨져 보인다 (숫자는 맞지만 읽을 수 없다).
#  - reconfigure는 Python 3.7+의 표준 기능이다. 파일로 리다이렉트할 때도 UTF-8로 써진다.
#  - 콘솔이 아닌 객체로 바뀌어 reconfigure가 없으면(예: 일부 IDE) 아무것도 하지 않는다.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import econ_v04 as v4                      # v4.pick 은 econ.py 에서 가져온 젬 표 조회 함수

DAILY_BOX_GEMS = {"daily_50": 3, "daily_100": 6}   # v0.5 채택값 (예전 1 / 2)
_original_pick = v4.pick


def _pick_v05(version, key):
    """일일 퀘스트 상자만 v0.5 값을 돌려주고 나머지는 원래 표를 그대로 쓴다"""
    return DAILY_BOX_GEMS[key] if key in DAILY_BOX_GEMS else _original_pick(version, key)


v4.pick = _pick_v05


def main():
    p = v4.ADOPTED                                  # ads=False 라서 광고 레버 값은 쓰이지 않는다
    repeat = v4.simulate(p, ads=False, one_time=False)   # 반복 수입만
    full = v4.simulate(p, ads=False, one_time=True)      # 일회성 보상 포함
    print(f"하루 반복 젬: {v4.steady_per_day(p, ads=False):.1f}\n")
    print("| 상품 | 반복 수입만(일) | 일회성 포함(일) |\n|---|---|---|")
    for name, price in (("의상 30", 30), ("의상 100", 100), ("칼 스킨 200", 200),
                        ("시즌 세트 400", 400), ("판매 목록 전체", v4.CATALOG)):
        print(f"| {name} | {v4.days_to(price, repeat) or '400+'} | {v4.days_to(price, full) or '400+'} |")
    print("\n일회성 포함 누적: " + " / ".join(f"{d}일 {full[d - 1]:.0f}" for d in (1, 3, 7, 14, 30, 60)))


if __name__ == "__main__":
    main()
