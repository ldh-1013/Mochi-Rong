# T7 클라우드 저장 시험 결과 (방식 A: Play 게임즈 Saved Games) — S24 1대

- 기준: GDD 18.1 T7, 17.6. 작성: 2026-12-08.
- 시험 프로젝트: `_sandbox/T7-cloud/` (git 제외). 본 프로젝트의 Packages·ProjectSettings·Assets는 바꾸지 않음.
- 결정(사용자, 2026-12-08): **방식 A 채택, 조건: 두 번째 기기 확인** (GDD 19장 #22).

## 환경
- Unity 6000.3.29f1, IL2CPP, ARM64만, minSdk 26, targetSdk 36, Gradle 9.3.1 / AGP 9.1.1, Development APK.
- 서명: Unity 기본 디버그 서명. SHA-1 A4:F3:E3:91:F0:E2:5F:0A:D3:AC:3A:03:E4:1F:A4:DA:2E:19:5E:05 (APK에서 apksigner로 읽음. 키스토어는 열지 않음).
- 패키지 com.elysiumworks.mochirong, PGS app_id 168890707008, Saved Games 켬 (2026-12-08 00:35 KST), OAuth 테스트 모드, 테스터 계정 1개.
- 기기: Galaxy S24 SM-S921N 1대, Android 17(API 37), 무선 adb (Unity 내장 platform-tools).
- 플러그인: Google Play Games plugin for Unity **v2.2.1**
  - 출처: https://github.com/playgameservices/play-games-plugin-for-unity/raw/v2.2.1/current-build/GooglePlayGamesPlugin-2.2.1.unitypackage
  - SHA-256 09c350e28c6dcab994bde47e9e3d14d77e826b0bdbb179bb6f20851bb09cc817
  - 의존성: play-services-games-v2:22.0.0, play-services-nearby:18.5.0, EDM4U 1.2.182. 배치 모드라 자동 해결이 꺼져 있어 `PlayServicesResolver.ResolveSync(true)`로 해결했고, 결과로 `mainTemplate.gradle`·`settingsTemplate.gradle`이 생성되어 빌드에 쓰임.
- v2.3.0은 쓰지 못함: 배포 unitypackage 안의 파일 이름이 test.unitypackage라 배치 가져오기가 아무것도 가져오지 않음(#3395). 우회 1회(압축을 푼 tar 가져오기)도 "Couldn't decompress package"로 실패해 v2.2.1로 내림.
- 시험용 빌드 버전: 0.0.2-t7a1 → 0.0.3-t7a3 → 0.0.4-t7a5 → 0.0.5-t7a6 → 0.0.6-t7a7.

## 결과
| 항목 | 결과 | 근거 |
|---|---|---|
| A1 빌드 | 통과 | 경고는 CS0618(사용 중단)만. 빌드에 ACCESS_NETWORK_STATE 권한이 추가되고, AD_ID는 없음 |
| A2 로그인 | 통과 | 자동 로그인 Success. 수동 로그인은 첫 탭에 반응 없음(포커스 변경 관측), 두 번째 탭에서 Success |
| A3 저장·불러오기·크기·재설치 | 통과 | 1 KB 1,254 B. 100 KB 102,632 B 0.919초. 1 MB 1,048,809 B 0.953초, 받기 0.958초. 앱 삭제 시 로컬 폴더 삭제, 재설치 뒤 클라우드 rev 3을 받고 선택 화면·`.bak` 동작 |
| A4 PGS 충돌 콜백 | 부분 통과 | 기기 1대로는 PGS 충돌을 만들 수 없음. 앱 쪽 선택 화면과 `.bak`은 A3·A5·A6에서 확인 |
| A5 시각 변경 | 통과 | +1일에서 로그인 Success. 클라우드 rev 4(12-09) 대 로컬 rev 5(12-08)에서 saveRevision 기준으로 로컬 판정(시각 기준이었다면 클라우드). `.bak`=rev 4. [저장]이 두 번 눌려 rev 7이 됐으나 결과에 영향 없음. 자동 시각 복구 확인(auto_time=1, 기기·PC 2초 차) |
| A6 오프라인 저장 | 통과 (걸림 재현 안 됨) | 아래 상세 |
| 삭제 수단 (A7) | 통과 | `ISavedGameClient.Delete(ISavedGameMetadata)`. 아래 상세 |

### A6 상세
- ① 네트워크만(ReadNetworkOnly): 오프라인에서 열기·커밋 모두 Success(0.2초). 같은 시각 GMS 내부 업로드는 `ERR_INTERNET_DISCONNECTED`(Retryable=false). 온라인이 된 뒤 불러오면 rev 8로 같음.
- ② 캐시 우선(ReadCacheOrNetwork): 오프라인 rev 9 Success(0.4초), 업로드 시도 로그 없음. 온라인에서 불러오면 rev 9로 같음. 이어서 온라인 커밋 rev 10 Success(0.9초).
- ③ 오프라인 3회 저장(rev 11~13, 모두 Success) → 비행기 모드 중 강제 중지(무선 adb라 `am force-stop` 대신 설정 → 강제 중지) → 온라인 재실행: 로그인 Success, 불러오기 rev 13으로 같음 → 앱 삭제(폴더 없음)·재설치(실행 전 폴더 없음) → 새 deviceId rev 0에서 클라우드 rev 13을 받음.
- #3379 커밋 걸림: 위 조건에서는 재현되지 않음. 미리 정한 기준("1.0 위험" / "방식 A 위험 높음")에 해당하지 않음.

### A7 상세 (삭제)
- 플러그인 v2.2.1의 `Delete`는 **반환값·결과 콜백이 없다** (AndroidSavedGameClient.cs 354~359줄, Java Task 결과를 버림). 앱은 삭제 성공 여부를 직접 알 수 없다.
- 확인 방법: `FetchAllSavedGames(ReadNetworkOnly)` 목록. 삭제 전 1개(t7_main rev 13) → 삭제 3초 뒤 0개 → 다시 조회해도 0개.
- 삭제 뒤 [불러오기](Open, createIfMissing=true): 열기 Success, 빈 데이터("클라우드에 저장 없음"). 그 뒤 목록은 여전히 0개라, 커밋 없이 열기만 해서는 파일이 생기지 않는다.
- 로컬: 삭제 API는 로컬 파일을 건드리지 않는다. `t7_save.json`(rev 13)과 `.bak`이 그대로 남았다.

## 1.0 구현에 넘길 사실
1. **커밋 Success ≠ 서버 업로드.** 오프라인에서도 열기·커밋이 Success로 돌아온다. 앱 콜백만으로는 "클라우드 저장 안 됨"(17.6.1)을 판단할 수 없다.
2. **삭제 결과를 콜백으로 받을 수 없다.** "실패한 채로 삭제 완료라고 표시하지 않는다"(17.6)를 지키려면 삭제 뒤 목록 재조회 같은 확인 단계가 필요하다.
3. 계정·데이터 삭제는 클라우드 삭제(API)와 로컬 파일 삭제(앱이 직접)를 따로 해야 한다.
4. saveRevision 기준 판단은 기기 시각을 바꿔도 동작했다.
5. 로컬 저장(persistentDataPath = /sdcard/Android/data/<pkg>/files/)은 앱 삭제 때 지워진다. allowBackup은 기본값(true)이지만, 시험 당시 백업된 적이 없어 복원되지 않았다.
6. ACCESS_NETWORK_STATE 권한이 추가된다 → DATA_HANDLING 반영 필요.

## [확인 필요]
1. **두 번째 기기에서 불러오기 (에뮬레이터 후보).** 서버가 실제로 받았는지와 실제로 지웠는지. 재설치 뒤 rev 13이 돌아온 것은 강한 근거지만, GMS 쪽 사본 가능성이 남는다. GDD 18.1 기준인 "기기 2대에서 저장 → 다른 기기에서 불러오기"도 이 항목으로 확인한다.
2. PGS 충돌 콜백(A4): 기기 2대 필요.
3. 긴 오프라인(분·시간 단위)은 미시험.
4. 실제 백업 뒤 자동 복원이 되는지.
5. 로그의 "No player ID"(DataBroker) 경고 의미, JNI Byte→SByte 사용 중단 경고(플러그인).
6. v2.3.0 배포 파일 수정 여부.

## 후속 항목
- **Play 이미지 에뮬레이터를 두 번째 기기로 쓰는 방법:** Android Studio에서 "Google Play" 시스템 이미지 AVD를 만들고, 같은 테스터 계정으로 Play 게임즈에 로그인한 뒤, 같은 PC의 디버그 서명 APK(같은 SHA-1)를 설치해 [불러오기]·충돌 시험을 한다. 시험 APK는 ARM64만 담고 있어 x86_64 이미지에서 실행되는지 [확인 필요].
  - ARM64 APK가 x86_64 이미지에서 실행되지 않으면 시험용 x86_64 빌드를 따로 만든다.

## 파일
- A2 로그인: a2_01_after_launch.png, a2_02_after_manual.png, a2_03_manual_success.png, a2_logcat_auto.txt, a2_logcat_manual.txt
- A3 저장·불러오기·크기·재설치: a3_01_save1.png, a3_02_load1.png, a3_03_size.png, a3_04_load2.png, a3_05_reinstall_t04.png, a3_06_reinstall_t12.png, a3_07_reinstall_load.png, a3_save1_logcat.txt, a3_load1_logcat.txt, a3_size_logcat.txt, a3_load2_logcat.txt, a3_reinstall_logcat.txt
- A5 시각 변경: a5_01_after.png, a5_logcat.txt (선택 화면 자체는 캡처 못함, 로그로 기록)
- A6 오프라인: a6_02_netonly_online_load.png, a6_03_cachefirst.png, a6_04_relaunch_load.png, a6_05_reinstall_load.png, a6_1_netonly_logcat.txt, a6_2_cachefirst_logcat.txt, a6_3_offline_multi_logcat.txt, a6_3_online_reinstall_logcat.txt (오프라인 중 화면은 adb가 끊겨 캡처 못함)
- A7 삭제: a7_01_delete.png, a7_02_load_list.png, a7_logcat.txt
- 로그 발췌에서 계정 이메일·토큰은 가렸다(해당 0건). Wi-Fi BSSID·네트워크 ID도 가렸다.
