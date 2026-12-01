# Assets 디렉터리 (Unity 코드 루트)

이 폴더의 게임 코드를 작성하거나 수정할 때는 아래 기준을 따른다.
(템플릿의 `src/CLAUDE.md`를 Unity용으로 바꾼 파일이다. Unity는 `Assets/`와 `Packages/`만 컴파일한다.)

## 엔진 버전 주의

LLM의 학습 데이터는 고정된 엔진 버전보다 오래됐다.
**엔진 API를 쓰기 전에 항상 `docs/engine-reference/unity/`를 확인한다.**
출시 이후 바뀐 API 시그니처를 추측하지 않는다. 먼저 찾아본다.

## 코딩 기준

- 모든 public API에는 문서 주석(`///`)을 단다.
- 게임플레이 수치는 **데이터 기반**으로 둔다. ScriptableObject나 JSON 등 외부 설정을 쓰고 코드에 하드코딩하지 않는다.
- 싱글톤보다 의존성 주입을 우선한다. 테스트하기 쉬워진다.
- 아키텍처 결정은 `docs/architecture/`에 ADR로 남긴다. 몇 개를 쓸지는 `modes.workflow`에 따른다. `full`은 전부, `standard`는 핵심만, `minimal`은 필수 아님이다.
- 커밋은 관련 스토리 ID나 설계 문서를 참조한다.
- 예시 코드에는 동작을 설명하는 한국어 주석을 충분히 넣는다.

## 파일 라우팅

파일 종류에 맞는 엔진 전문가 에이전트를 쓴다. `/setup-engine`이 코드, 셰이더, UI 담당자를 `project.yaml`의 `specialists` 블록에 기록한다. 헷갈리면 `specialists.code`를 따른다.

| 파일 | 담당 에이전트 |
|---|---|
| 일반 C# 코드 | `unity-specialist` |
| Shader Graph, HLSL, URP 2D 셰이더 | `unity-shader-specialist` |
| UI Toolkit, UGUI | `unity-ui-specialist` |
| Addressables | `unity-addressables-specialist` (필요할 때만) |

`unity-dots-specialist`(DOTS/ECS)는 이 프로젝트에서 쓰지 않는다.

## 테스트

Unity 테스트는 **`Assets/Tests/EditMode/`, `Assets/Tests/PlayMode/`** 에 둔다.
다른 곳에 두면 컴파일되지 않아 "0 tests, Passed"로 나온다.
테스트 틀이 없으면 `/test-setup`으로 만든다. 게임플레이 시스템은 수식과 예외 상황을 단위 테스트로 확인한다.

## 검증 중심 개발

게임플레이 시스템은 테스트를 먼저 쓴다.
UI 변경은 스크린샷으로 확인한다.
작업 완료로 표시하기 전에 기대 결과와 실제 결과를 비교한다.

## 아트 에셋 규칙

`Assets/_Game/Art/Sprites/`에 넣는 PNG의 규칙은 **루트 `CLAUDE.md` 규칙 4·8이 기준**이다 (세부는 GDD 2.4·2.9). 여기에는 다시 적지 않는다.

- 코드에서 큰 연출 시트(`fxbig_`)를 다룰 때는 GDD 17.8의 예산(한 번에 1개만 재생, 화면에 들어갈 때 불러와 나갈 때 해제)을 따른다.

## `.meta` 파일

`.meta` 파일은 항상 에셋과 함께 커밋한다. Unity에서 파일을 옮길 때는 Unity 에디터 안에서 옮긴다.
