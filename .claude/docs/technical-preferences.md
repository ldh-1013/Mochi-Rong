# Technical Preferences

<!-- project.yaml at the repo root is the machine-readable source of truth for
     engine, specialists, naming, performance, platform, and testing.framework.
     This file is the human-readable LEGACY FALLBACK: agents and skills resolve
     each key from project.yaml first and fall back here only when the
     project.yaml key is absent. /setup-engine dual-writes both.
     Forbidden patterns and allowed libraries are NOT migrated — they live only
     in this file. Populated by /setup-engine; updated as decisions are made. -->

## Engine & Language

- **Engine**: Unity 6000.3.29f1 (6.3 LTS)
- **Language**: C#
- **Rendering**: URP (2D Renderer)
- **Physics**: PhysX (엔진 기본값). 쫀득 스프링은 코드로 직접 시뮬레이션한다 (GDD 4.12.2 "용수철 하나를 시뮬레이션한다")

## Input & Platform

<!-- Written by /setup-engine. Read by /ux-design, /ux-review, /test-setup, /team-ui, and /dev-story -->
<!-- to scope interaction specs, test helpers, and implementation to the correct input methods. -->

- **Target Platforms**: Android (iOS는 GDD 0.1 범위표 기준 1.3이라 지금은 대상 아님)
- **Input Methods**: Touch
- **Primary Input**: Touch
- **Gamepad Support**: None
- **Touch Support**: Full
- **Platform Notes**: 엄지 한 손 조작, 최소 터치 24×24 game px(자주 누르는 버튼은 높이 32 이상), 호버 전용 상호작용 없음, 세로 고정(270×480 기준). 근거: GDD 12.1, 2.2

## Naming Conventions

- **Classes**: PascalCase (예: `PlayerController`)
- **Variables**: camelCase (project.yaml `naming.variables`). 비공개 필드는 `_camelCase`. 직렬화 데이터 클래스의 공개 필드도 camelCase (GDD 17.6 `SaveData` 등의 예시와 같다)
- **Signals/Events**: PascalCase `On<Event>`
- **Files**: PascalCase, 클래스 이름과 같게 (예: `PlayerController.cs`)
- **Scenes/Prefabs**: PascalCase
- **Constants**: 확인 필요 — PascalCase 또는 UPPER_SNAKE_CASE (`docs/engine-reference/unity/`로 확인되지 않음, project.yaml `naming.constants`는 `SCREAMING_SNAKE`이고 UNVERIFIED 표시)

## Performance Budgets

<!-- 실기기 측정 전 잠정값 (GDD 17.8 기준). 측정 뒤 GDD 17.8과 함께 고친다. -->

- **Target Framerate**: 60fps 유지, 절전 모드 30fps (실기기 측정 전 잠정값, GDD 17.8 기준)
- **Frame Budget**: CPU 프레임 ≤ 8ms, 블롭 재그리기 한 번 ≤ 0.5ms (128×128) (잠정, GDD 17.8)
- **Draw Calls**: ≤ 40, 스프라이트 아틀라스 필수 (잠정, GDD 17.8)
- **Memory Ceiling**: ≤ 300MB (잠정, GDD 17.8). 같은 표의 설치 용량 ≤ 80MB(AAB)와 콜드 스타트 ≤ 3초도 잠정값

## Testing

- **Framework**: Unity Test Framework (NUnit). EditMode는 `Assets/Tests/EditMode/`, PlayMode는 `Assets/Tests/PlayMode/`
- **Minimum Coverage**: [TO BE CONFIGURED]
- **Required Tests**: Balance formulas, gameplay systems, networking (if applicable)

## Forbidden Patterns

<!-- Add patterns that should never appear in this project's codebase -->
- [None configured yet — add as architectural decisions are made]

## Allowed Libraries / Addons

<!-- Add approved third-party dependencies here -->
- [None configured yet — add as dependencies are approved]

## Architecture Decisions Log

<!-- Quick reference linking to full ADRs in docs/architecture/ -->
- [No ADRs yet — use /architecture-decision to create one]

## Engine Specialists

<!-- Written by /setup-engine when engine is configured. -->
<!-- Read by /code-review, /architecture-decision, /architecture-review, and team skills -->
<!-- to know which specialist to spawn for engine-specific validation. -->

- **Primary**: unity-specialist
- **Language/Code Specialist**: unity-specialist (C# review — primary covers it)
- **Shader Specialist**: unity-shader-specialist (Shader Graph, HLSL, URP materials)
- **UI Specialist**: unity-ui-specialist (UI Toolkit UXML/USS, UGUI Canvas, runtime UI)
- **Additional Specialists**: unity-addressables-specialist (asset loading, memory management, content catalogs — 필요할 때만)
- **Routing Notes**: Invoke primary for architecture and general C# code review. Invoke shader specialist for rendering and visual effects. Invoke UI specialist for all interface implementation. Invoke Addressables specialist for asset management systems (필요할 때만).
- **제외**: `unity-dots-specialist`는 라우팅에서 뺐다. 이유: `Assets/CLAUDE.md`에서 이 프로젝트가 DOTS/ECS를 쓰지 않는다고 정했다.

### File Extension Routing

<!-- Skills use this table to select the right specialist per file type. -->
<!-- If a row says [TO BE CONFIGURED], fall back to Primary for that file type. -->

| File Extension / Type | Specialist to Spawn |
|-----------------------|---------------------|
| Game code (.cs files) | unity-specialist |
| Shader / material files (.shader, .shadergraph, .mat) | unity-shader-specialist |
| UI / screen files (.uxml, .uss, Canvas prefabs) | unity-ui-specialist |
| Scene / prefab / level files (.unity, .prefab) | unity-specialist |
| Native extension / plugin files (.dll, native plugins) | unity-specialist |
| General architecture review | Primary |
