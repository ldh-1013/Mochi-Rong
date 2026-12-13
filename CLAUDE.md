# 모찌롱 (Mochi Rong) — Claude Code Game Studios

Claude Code 서브에이전트 49개로 운영하는 인디 게임 개발 프레임워크를 Unity 모바일 게임 「모찌롱」에 적용한 구성이다.
각 에이전트는 자기 영역만 맡아 책임을 분리하고 품질을 지킨다.

## 프로젝트 정보

- **게임**: 모찌롱 (Mochi Rong)
- **장르/형태**: 모바일 2D 픽셀 아트 게임, 솔로 개발
- **기준 문서**: `docs/MOCHIRONG_GDD_v1.5.md` (수익화 정책은 `docs/MOCHIRONG_Monetization_v0.5.md`. 파일이 없으면 사용자에게 알리고 임의로 만들지 않는다)
- **수익화 없음 (2026-12-13)**: 완전 무료 게임이다. 광고 SDK·인앱결제 패키지·후원 링크·광고 코드(`IAdService` 등)를 넣지 않는다. v1.4·v0.4의 광고 설계는 이력이며 구현하지 않는다
- **저장소**: https://github.com/ldh-1013/Mochi-Rong.git (브랜치 `main`)

## 기술 스택

- **엔진**: Unity 6000.3.29f1 (6.3 LTS, URP 2D). 2026-12-01 `/setup-engine unity 6000.3.29f1`로 확정
- **언어**: C#
- **대상 플랫폼**: 모바일 (Android/iOS)
- **버전 관리**: Git, 트렁크 기반 개발. Unity 에셋은 Git LFS 사용
- **LFS 대상**: `*.png *.psd *.wav *.mp3 *.ogg *.ttf *.otf`
- **코드 루트**: `Assets/` (Unity는 `Assets/`와 `Packages/`만 컴파일한다. 규칙은 `Assets/CLAUDE.md` 참고)
- **테스트 루트**: `Assets/Tests/EditMode/`, `Assets/Tests/PlayMode/`

> **엔진 제한**: 이 프로젝트는 Unity만 사용한다. `godot-*`, `ue-*`, `unreal-specialist` 에이전트와 `docs/engine-reference/godot`·`unreal`은 사용하지 않는다. (템플릿 업그레이드 때 병합이 쉽도록 파일은 지우지 않고 그대로 둔다.)

## 작업 규칙 (항상 지킬 것)

1. **대화는 항상 한국어로 한다.**
2. **예시 코드에는 동작 설명 주석을 충분히 넣는다.** 주석도 한국어로 쓴다.
3. **Git**
   - 커밋과 push는 **올릴 내용(변경 파일 목록)을 먼저 보여주고 사용자 확인을 받은 뒤에** 실행한다.
   - **`git add`는 경로를 지정해서만 한다** (`git add .`·`-A` 금지). `Library`, `Logs`, `UserSettings`, `Temp`, `tools/art/out/`, 옛 폴더, `My project/`, `My project (1)/`, `모찌롱/`은 add하지 않는다.
   - **force push는 금지**한다. `reset --hard`, 원격 브랜치 삭제처럼 되돌릴 수 없는 명령도 쓰지 않는다.
   - **커밋 메시지에는 `Co-Authored-By` 줄과 `Claude-Session` 줄을 넣지 않는다** (제목과 본문만 쓴다). Claude/Anthropic 관련 끝 줄도 넣지 않는다. 이미 push된 커밋은 바꾸지 않는다 (이력 재작성·force push 금지). (2026-12-07)
4. **픽셀 스프라이트, 타일, UI 도트는 `tools/art/`의 생성 스크립트로 Claude가 생성할 수 있다. 사진형·일러스트형 이미지 생성은 하지 않는다.** 생성한 픽셀 아트는 `tools/art/validate.py`를 통과하고 사용자가 검수한 뒤에만 프로젝트에 넣고, `art/generated/LOG.md`에 기록한다 (GDD 2.9). 그 밖의 이미지가 필요하면 사용자에게 먼저 확인하고, 사용자가 직접 찾으라고 한 경우에만 웹에서 찾은 실제 자료를 쓰며 출처와 라이선스를 기록한다.
5. **이 프로젝트의 작업 폴더는 `C:\Users\ohhhm\Desktop\Mochi-Rong` 하나뿐이다.** 파일 검색도 이 폴더 안으로만 한정한다.
6. **이전 폴더 `C:\Users\ohhhm\Mochi-Rong`는 사용하지 않는다.** 읽기 전용 참고도 사용자가 요청할 때만 한다.
7. **OneDrive 경로에는 접근하지 않는다.** 읽기, 쓰기, 검색, 삭제, 이동을 모두 하지 않고 `%OneDrive%`도 경로에 쓰지 않는다. (`C:\Users\ohhhm\Desktop`은 실제 로컬 폴더라 괜찮다.)
8. **새로 만드는 모든 아트는 `art/reference/v0.1/`과 나란히 놓고 비교한다.** 외곽선 `#3b2630` 1px, 32x32 기준, 3단 음영, 색은 `tools/art/palette.json` 안에서만 쓴다. 예외는 GDD 2.4 표의 범위만 허용한다: 발밑 그림자 `#000000` α55, 이펙트(`fx_`)의 외곽선 없음·반투명(퐁 포함), 96px 이상 큰 모찌·단면의 하이라이트 쪽 색 외곽선(DEEP), 배경 타일(`tile_`)의 외곽선 없음, UI 9-slice의 테두리 규칙, **큰 연출 이펙트(`fxbig_`: 레벨업·★★★ 결과·승급 폭죽만)**. 큰 연출은 pixelfx를 `light: 0`으로 렌더해 팔레트 스냅·그림자 제거를 거친 것만 쓰고, 외곽선 `#3b2630`, 알파 0·200·235·255만 허용한다 (GDD 2.4·2.8·2.9). 작은 이펙트(12~24px)에는 pixelfx를 쓰지 않고 생성 스크립트로 만든다.

## 프로젝트 구조

@.claude/docs/directory-structure.md

## 엔진 버전 참고

<!-- ENGINE-REFERENCE-IMPORT: 아래 줄은 엔진별 항목이다. 엔진이 정해지기 전에는 비어 있다.
     /setup-engine, 기록 단계, /project-settings(engine.name)가
     @docs/engine-reference/<engine>/VERSION.md 를 여기에 쓴다. -->
@docs/engine-reference/unity/VERSION.md


## 기술 설정

`project.yaml`(저장소 루트)이 설정의 기본 저장소다. 엔진, 전문가, 명명 규칙, 플랫폼, 성능, 모드를 담는다.
스킬은 `resolve_config`로 읽는다(`.claude/docs/config-resolution.md` 참고).

`.claude/docs/technical-preferences.md`는 **예전 방식의 대체 설정**이다. `project.yaml`에 키가 없을 때만 필요할 때 읽는다.

## 협업 규칙

@.claude/docs/coordination-rules.md

## 협업 프로토콜

**자율 실행이 아니라 사용자 주도 협업이다.**
모든 작업은 `질문 -> 선택지 -> 결정 -> 초안 -> 승인` 순서로 진행한다.

- Write/Edit를 쓰기 전에 항상 "[파일 경로]에 써도 될까요?"라고 묻는다.
  (예외: `active.md` 추가, 에이전트 메모리, 오케스트레이션 스킬이 지정한 경로의 서브에이전트 새 파일. `.claude/rules/agent-memory.md` 참고)
- 승인을 요청하기 전에 초안이나 요약을 보여준다.
- 여러 파일을 바꾸는 작업은 전체 변경 목록에 대해 명시적 승인을 받는다.
- 사용자 지시 없이 커밋하지 않는다.
- 질문을 건너뛰거나 닫은 것은 답이 아니다. 아무것도 실행하지 말고 다시 물어보고 기다린다.
- 이 파일이 있는 폴더(프로젝트 루트)가 아닌 곳에서 시작했다면 먼저 경고한다. 훅과 deny 규칙은 여기서 시작할 때만 적용된다.

자세한 내용은 `docs/COLLABORATIVE-DESIGN-PRINCIPLE.md`를 본다.

> **첫 세션이라면** `/start`로 안내형 온보딩을 시작한다.
> 단, `/setup-engine unity`는 Unity 프로젝트를 만들고 버전을 정한 뒤에 실행한다.

## 코딩 기준

@.claude/docs/coding-standards.md

## 컨텍스트 관리

`.claude/docs/context-management.md`는 필요할 때만 읽는 참고 문서다. 아래 두 규칙은 다른 곳에서 이름으로 인용하므로 여기에 다시 적는다.

- **`production/session-state/active.md`가 세션 체크포인트다.** 파일이 기억이고 대화는 아니다. 압축, 중단, `/clear` 뒤에는 이 파일을 가장 먼저 읽는다.
- **`.claude/scripts/`의 도우미는 관찰만 내놓고 판정하지 않는다.** 점수를 매기거나 판단하는 스크립트는 결국 모드나 재정의와 어긋난다.
