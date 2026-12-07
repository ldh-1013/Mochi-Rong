# 모찌롱 Google Play Console 준비 체크리스트 (초안)

- **상태:** 초안 (2026-12-06). 커밋 전.
- **2026-12-07 Play 정책·수출 점검 반영:** 2장 빌드 후 확인, 3장 계정 삭제·타깃층, 8장 23~25번, 9장 출처 12~16, 10장 수출 규정(EAR) 메모.
- **정본:** `docs/MOCHIRONG_GDD_v1.4.md`(GDD), `docs/MOCHIRONG_Monetization_v0.4.md`(수익화 문서, 2026-12-07 4차: 인앱결제 없음·광고 중심·배포는 한국·아시아, EEA·영국 제외), `docs/release/DATA_HANDLING.md`(데이터 사실표).
- **표기:** `확인됨` = 아래 출처의 공식 페이지에서 읽은 내용. `확인 필요` = 읽은 공식 페이지에 없거나 읽지 못한 것(단정하지 않는다). 조회일은 모두 **2026-12-06**. 도움말 페이지는 대부분 "마지막 수정" 표시가 없다.
- **항목 형식:** 각 항목은 `필요한 정보 / 얻는 방법 / 시점`으로 적는다. 시점 값: **MVP 전**(클로즈드 테스트 올리기 전) / **1.0 전**(정식 출시 전) / **T7**(1주 차 기술 검증, GDD 18.1) / **상시**.
- 이 문서는 체크리스트이고 법률 자문이 아니다. 법적 판단이 필요한 항목은 7장에 따로 모았고 판단은 적지 않았다.
- **사용자 방향 (이번 요청에서 받은 것):** 개인정보처리방침 URL은 **공개 Google Sites 페이지**, 광고 선언은 MVP **"없음"** / 1.0 **"예"**, 타깃 연령 **13세 이상**, 콘텐츠 등급은 **IARC 설문**, Data safety는 `DATA_HANDLING.md` 기준.

---

## 0. 확정된 것과 먼저 정할 것

| 항목 | 필요한 정보 | 얻는 방법 | 시점 |
|---|---|---|---|
| **패키지 이름 (확정됨, 2026-12-06)** | **`com.elysiumworks.mochirong`**. 회사 이름 **Elysium Works**. 이전 값(ShyCompany, com.shycompany.mochirong)은 폐기. GDD는 "출시 후 바꿀 수 없다"고 적음 | 확정 완료. `ProjectSettings.asset`·GDD 1장 표·수익화 8.5에 반영. Play Console 앱 만들기·T7 OAuth·SHA-1 등록은 이 이름으로 한다 | 확정됨 (MVP 전 앱 만들기에 사용) |
| 공개 연락 이메일 (확정됨, 2026-12-06) | `elysiumworks1013@gmail.com`. 스토어 등록정보 연락처와 개인정보처리방침 문의처에 쓴다 | 확정 완료. 앱 안 [문의하기] 메일(GDD 12.8)의 받는 주소와 같은지는 **확인 필요** | MVP 전 |
| 개발자 계정 종류 (확정됨, 2026-12-06) | **개인 계정**. 비공개 테스트 12명·14일 연속 요건의 적용 대상이다(5장). 요건이 "2023-11-13 이후 만든 개인 계정"에 걸리므로 **계정 생성일 기준은 확인 필요** | 사용자가 Play Console 계정 정보에서 생성일 확인. 계정 등록 요건·수수료·본인 확인 절차는 **이번에 조사하지 않았다(확인 필요)** | MVP 전 |
| 개발자 표시 이름 (확정됨, 2026-12-06) | **Elysium Works** | Play Console 계정 설정에서 입력. 화면에 표시되는 항목 목록은 **확인 필요** | MVP 전 |
| 스토어 앱 이름 (확정됨, 2026-12-06) | **"Mochi Rong: 쫀득 모찌 가게"**. 글자 수 한도·같은 이름 앱 존재 여부는 **확인 필요**. 상표 검색(KIPRIS 등)은 **사용자가 진행** (GDD 18.4) | Play Console 앱 만들기·스토어 등록정보에 입력 | MVP 전 |
| 개인정보처리방침 URL (게시됨, 2026-12-06) | https://sites.google.com/view/mochirong-privacy/%ED%99%88 — 사용자가 게시하고 **로그인 없이 열리는 것을 확인함**. 게시본은 사용자가 관리한다(이 문서에서 고치지 않는다) | 3장 "개인정보처리방침" 행에 입력 | MVP 전 |

---

## 1. 앱 만들기

| 항목 | 필요한 정보 | 얻는 방법 | 시점 |
|---|---|---|---|
| 앱 이름 | **"Mochi Rong: 쫀득 모찌 가게"** (0장, 2026-12-06 확정). 게임 이름은 모찌롱 그대로(GDD 1장). 글자 수 한도·이름 중복은 **확인 필요** | 0장 | MVP 전 |
| 기본 언어 | 한국어(GDD 기준이면 `ko`) | GDD·출시 지역 결정 | MVP 전 |
| 앱 또는 게임 / 무료 또는 유료 | 게임 / 무료 (광고 포함, 인앱 구매 없음, 수익화 v0.4 결정 19) | 수익화 문서 | MVP 전 |
| 앱 서명 방식 | **Play 앱 서명** (새 앱은 자동 등록. 업로드 키는 우리가 만든다) | 5장·2장 참고 | MVP 전 |

---

## 2. 빌드 요건

점검일 2026-12-06. 현재 값은 `ProjectSettings/ProjectSettings.asset` 파일 값이다. 상태: **확인됨**(파일·코드·공식 문서로 확인) / **설정함**(이번에 바꿈) / **확인 필요** / **빌드 후 검증**(빌드 결과물로만 알 수 있음).

| 항목 | 기준 | 현재 값 (2026-12-06) | 상태 | 근거·얻는 방법 | 시점 |
|---|---|---|---|---|---|
| **스크립팅 백엔드** | Android IL2CPP | `scriptingBackend: Android: 1` (IL2CPP) | 확인됨 | 파일 값. 숫자 해석(0 = Mono, 1 = IL2CPP)은 에디터 Player Settings 화면과 한 번 대조 권장 | MVP 전 |
| **타깃 아키텍처** | ARM64 포함 (Play는 64비트 필요) | `AndroidTargetArchitectures: 2` (ARM64만, **ARMv7 미포함**) | 확인됨 | 파일 값. ARMv7 포함 여부는 지시대로 **바꾸지 않았다**. 숫자 해석(플래그 1 = ARMv7, 2 = ARM64)은 에디터 화면과 대조 권장 | MVP 전 |
| **최소 API** | 26 (기존 결정, 커밋 `d504c12`) | `AndroidMinSdkVersion: 26` | 확인됨 | 파일 값 | MVP 전 |
| **대상 API** | Play 요건: 새 앱과 업데이트는 2026-08-31부터 **API 36 이상**(연장 기한 2026-11-01은 지남) | `AndroidTargetSdkVersion: 36` (**이전 값 0 = 자동**) | **설정함** | 자동이면 설치된 가장 높은 SDK(`android-37.0`)가 선택될 수 있어 36으로 고정했다. Unity 6000.3 문서: "You can now target Android API levels 35 and 36" (#10). 6000.3.29f1 에디터에 `AndroidApiLevel36` 선택값이 있다(에디터 DLL 확인) | MVP 전 |
| **Android SDK 플랫폼** | android-36 설치 | Unity 내장 SDK `platforms/`: android-34, 35, **36**(Platform 16, Pkg.Revision 2), 37.0 / `build-tools/36.0.0` | 확인됨 | `C:/Program Files/Unity/Hub/Editor/6000.3.29f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/` 폴더 확인. 설치는 하지 않았다 | MVP 전 |
| **AAB** | 새 앱은 AAB로 올려야 함(2021-08부터), 릴리스 AAB는 개발 빌드가 아니어야 함 | `BuildScript`: `MOCHIRONG_BUILD_AAB=1` 또는 `-aab`이면 `EditorUserBuildSettings.buildAppBundle = true`, 옵션은 `BuildOptions.None`(개발 빌드 아님). AAB는 환경 변수 4개(커스텀 키스토어)가 없으면 빌드 전에 실패 | 확인됨 (코드 기준) | `Assets/_Game/Scripts/Editor/BuildScript.cs`. 실제 AAB 산출은 **빌드 후 검증** | MVP 전 |
| **16 KB 페이지 크기** | API 35 이상 타깃 앱은 64비트 기기에서 16 KB 지원 필수. **2027-02-01부터** 미지원 업데이트는 출시 불가 | 빌드 결과물이 없어 알 수 없음 | **빌드 후 검증** | Unity 6000.3 문서(#10): "Unity supports devices with 16 KB memory page sizes, a feature introduced in Android 15", "Update the Unity Editor to the most recent patch version", 4 KB 정렬 `.so`가 있으면 빌드 중 경고. **6000.3 문서에는 지원 시작 패치 번호가 적혀 있지 않다**(6000.0.38f1은 6000.0 문서 기준, #8). 검증 방법은 표 아래 | MVP 전 (SDK·플러그인 추가할 때마다 재확인) |
| **Play 앱 서명** | 새 앱은 자동 가입. 업로드 키는 RSA 2048비트 이상. API 제공자(Firebase·Google 로그인·Play 게임즈)에는 **앱 서명 키의 SHA-1/SHA-256**을 등록 | 첫 AAB 업로드 때 등록. 업로드 키스토어는 사용자가 직접 만든다 | 확인됨 (기존 결정과 일치) | GDD 18.1 "서명 시점": T1~T6은 디버그 서명, 커스텀 키스토어는 T7 전 또는 Play 업로드 전에 사용자가 만들고 Claude Code 환경에 두지 않는다. 앱 서명 SHA는 Play Console "앱 무결성"에서 확인(업로드 키 SHA와 다르다) | 첫 AAB 업로드 때 |
| **버전 이름·코드** | 업로드할 때마다 버전 코드가 커져야 함 | `bundleVersion: 1.0`, `AndroidBundleVersionCode: 1` | 확인 필요 | GDD·수익화 문서에 규칙이 없다. **[제안]** 버전 이름은 MVP 동안 `0.x.y`, 버전 코드는 업로드마다 +1 정수. 제안을 채택하면 `bundleVersion`을 바꿔야 한다(이번에는 바꾸지 않음) | 첫 업로드 전 |
| 병합 매니페스트 | `AD_ID` 권한·광고 ID 수집 설정(D6) 확인 (`DATA_HANDLING.md` 3장) | 빌드 결과물 없음 | **빌드 후 검증** | 빌드 후 병합된 `AndroidManifest.xml` 열람 | MVP 전, 1.0 전 |

**16 KB 빌드 후 검증 방법** (Android 문서 #3 "Support 16 KB page sizes", 페이지 표시 "Last updated 2026-11-30 UTC"에 나온 명령. 실행은 빌드 뒤에 한다)
- **APK Analyzer**(Android Studio, 문서가 "Recommended"로 표시): 공유 라이브러리 정렬 문제를 표시한다.
- **ELF 세그먼트 정렬**: `llvm-objdump -p <파일>.so | grep LOAD` 또는 `llvm-readelf -Wl <파일>.so`(NDK 도구). Unity 내장 NDK(`AndroidPlayer/NDK`, Pkg.Revision 27.2.12479018)에 `llvm-objdump.exe`·`llvm-readelf.exe`가 있다.
- **APK zip 정렬**: `zipalign -v -c -P 16 4 <APK>`. 문서 예시는 build-tools 35.0.0 경로이고 Unity 내장은 build-tools 36.0.0(`zipalign.exe` 있음). 같은 옵션으로 동작하는지는 실행 때 확인.
- **AAB 정렬 설정**: `bundletool dump config --bundle=<my .aab> | grep alignment` → `PAGE_ALIGNMENT_16K`면 16 KB 정렬 요청. bundletool은 Unity 내장 폴더에서 찾지 않았다(**확인 필요**, 설치하지 않음).
- `check_elf_alignment.sh`는 Linux·macOS용이라 이 PC(Windows)에서는 위 명령을 쓴다.

**빌드 후 확인 (2026-12-07, 사용자가 출시 전에 확인)**

- [ ] 병합 매니페스트: 광고 ID 설정(`AD_ID` 권한, `google_analytics_adid_collection_enabled`)과 권한 목록 (`DATA_HANDLING.md` 3장 검증 절차)
- [ ] 릴리스 빌드에서 `T1DebugOverlay`와 디버그 전용 코드가 빠지는지
- [ ] 업로드 키스토어로 서명한 AAB인지 (디버그 서명 금지)
- [ ] 16 KB 페이지 정렬 (위 검증 방법)
- [ ] Crashlytics 사용자 ID·사용자 지정 키·로그를 코드에서 호출하지 않는지 (D5)

---

## 3. 앱 콘텐츠 선언

Play Console "앱 콘텐츠" 목록에는 개인정보처리방침, 광고, 앱 액세스(로그인 정보), 타깃층·콘텐츠, 권한 선언, 콘텐츠 등급 등이 있다(확인됨, 2번 출처). Data safety는 별도 양식이다.

| 항목 | 필요한 정보 | 얻는 방법 | 시점 |
|---|---|---|---|
| **개인정보처리방침** | 공개 URL. Google 요건: 스토어 등록정보와 앱 안에 링크, 공개 http(s) URL·유효한 SSL·지역 제한 없음·로그인 없음·**PDF 아님**. **URL: https://sites.google.com/view/mochirong-privacy/%ED%99%88** (공개 Google Sites, 2026-12-06 게시, 로그인 없이 열림을 사용자가 확인). 방침 안 앱 이름 표기(모찌롱 / 스토어 이름)는 사용자가 고칠지 결정 중(8장) | 방침 본문은 `DATA_HANDLING.md` 사실표로 작성. 앱 안 링크 위치는 GDD 12.8 설정 탭(**확인 필요**: 해당 화면에 링크가 있는지) | MVP 전 (클로즈드 테스트에도 Firebase를 쓰므로 필요) |
| **광고** | MVP: **"없음"** / 1.0: **"예"**. Google 도움말: 서드파티 SDK로 나오는 광고도 포함해 선언 | MVP에 AdMob SDK가 없으므로 "없음". 1.0 AdMob 추가 시 **"예"로 바꾸고 새 버전 올림** | MVP 전 / 1.0 전 |
| **광고 ID(AD_ID) 선언** | 선언 질문의 정확한 문구·"광고 없는 앱"의 답은 **읽은 페이지에 없음(확인 필요)**. 사실: API 33 이상 타깃 앱이 광고 ID를 쓰면 `AD_ID` 권한 선언 필요, 미선언 시 0으로 채워짐 | Play Console의 해당 질문을 실제로 열어 문구 확인. `DATA_HANDLING.md` 3장 참고. **MVP는 Firebase Analytics의 광고 ID 수집을 끄기로 결정(D6, 2026-12-06)**. 구현 전 결정이라 실제로 꺼졌는지, `AD_ID`가 병합 매니페스트에 남는지는 **빌드 후 확인 필요**. 1.0 AdMob 도입 때 광고 ID 취급을 다시 정한다 [후속] | MVP 전 / 1.0 전 |
| **앱 액세스** | 로그인 필요한 기능이 있으면 심사용 계정 안내. **MVP: 로그인 없음.** **1.0: 구글 계정(Play 게임즈 로그인) 연동 + 게스트 로그인**(2026-12-06 확정). 게스트도 끝까지 플레이할 수 있고(기기 안 저장), 클라우드 저장만 안 되며 앱을 삭제하면 진행이 사라진다. 이메일 방식은 쓰지 않는다 | GDD 12.8·17.6. 로그인 없이 모든 기능에 접근할 수 있으므로 심사용 계정이 필요한지는 Play Console 질문을 열어 **확인 필요** | MVP 전 / 1.0 전 |
| **타깃층·콘텐츠** | 사용자 방향: **13세 이상**. 13세 미만 포함 시 가족 정책이 적용된다(수익화 8.2). **어린이 대상이 아니다 (2026-12-07):** 장르와 그림체상 어린이가 좋아할 수 있다는 점을 알지만 어린이를 대상으로 만든 게임이 아니다. 주 타깃은 15~35세이고, 13세 미만을 유인하거나 겨냥하는 요소를 두지 않는다 (GDD 1.4·18.4) | 선택지 화면에서 연령 구간 확인(구간 이름은 **확인 필요**). 가족 정책이 적용되면(13세 미만 포함 선택 등) 광고는 Families 자체 인증 광고 SDK만, 관심 기반 광고·리마케팅 금지 등 광고·분석 SDK 제한이 생긴다 (#15). 아동용이 아닌 앱이라도 스토어 그래픽의 어린 느낌 요소만으로 거부될 수 있다 (#14) | MVP 전 |
| **콘텐츠 등급** | **IARC 설문** 응답. 설문 문구·질문 구성은 읽은 페이지에 없음(**확인 필요**). 폭력·재화 구매·광고 등 질문 대비 GDD 근거를 모아둔다 | Play Console 설문. 답할 근거: GDD(전투 없음 등은 **GDD에서 확인 필요**), 수익화 문서(1.0 광고) | MVP 전 (설문 결과는 1.0 광고 추가 때 **재응답 필요 여부 확인 필요**) |
| **Data safety** | 앱이 데이터를 수집하지 않아도 양식은 필요(확인됨). 내용은 `DATA_HANDLING.md` 2장 기준. Firebase·AdMob 분류는 SDK 쪽 안내를 근거로 하되 **최종 답은 개발자 책임**(Firebase 문서가 명시) | `DATA_HANDLING.md`의 `확인 필요` 항목을 먼저 닫는다. Play Console 양식과 1:1 대응 표는 **확인 필요**(이번에 양식 화면을 열어 보지 않음) | MVP 전 / 1.0 전(AdMob·클라우드 추가로 답이 바뀜. 인앱결제가 없어 "구매 내역" 항목은 빠진다, 수익화 8.4) |
| **권한 선언** | 앱이 요청하는 권한 목록. 갤러리 저장은 안 쓰므로 저장소 권한 없음(D4). 알림 권한(Android 13+ `POST_NOTIFICATIONS`)은 로컬 알림에 필요할 수 있음 | 병합 매니페스트에서 실제 권한 목록 추출. 알림 권한 필요 여부는 **확인 필요** | MVP 전, 1.0 전 |
| 뉴스·정부·금융·건강 앱 등 | 해당 없음으로 보이나 목록 질문은 열어서 확인 | Play Console | MVP 전 |
| **광고 ID가 필요한 광고 SDK 아동 설정** | AdMob `setAgeRestrictedTreatment` 값 | 법률 판단 항목(7장) | 1.0 전 |
| **계정 삭제** (2026-12-07) | 앱 안 삭제 경로 + 웹 삭제 요청 링크 (Play 계정 삭제 정책, #12). 구글 계정·게스트가 정책상 "앱 계정"인지는 **[확인 필요]**이나 해당한다고 보고 준비 (GDD 12.8 탭 4·17.6) | 웹 삭제 요청 페이지 **게시 완료(2026-12-07)**: https://sites.google.com/view/mochirong-data-removal (개인정보처리방침과 별도 Google Sites). Data safety의 데이터 삭제 질문에 답하고 이 URL을 입력하는 것은 **1.0 전 사용자 작업** | 1.0 전 |

빌드 후 확인 항목(병합 매니페스트·디버그 코드 제외·서명·16 KB·Crashlytics 호출)은 2장 체크박스를 따른다.

---

## 4. 스토어 등록정보

| 항목 | 필요한 정보 | 얻는 방법 | 시점 |
|---|---|---|---|
| 짧은 설명·자세한 설명 | 글자 수 한도는 **확인 필요** | 직접 작성. 광고 표기 포함 | MVP 전 (클로즈드 테스트 등록정보는 간략해도 되는지 **확인 필요**) |
| 앱 아이콘·그래픽 이미지·스크린샷 | 규격(크기·장수)은 **확인 필요** | 아트는 `tools/art/`로 만들고 `validate.py` 통과 + 사용자 검수 후에만 사용(CLAUDE.md 규칙 4). 스크린샷은 실기기 캡처 | MVP 전 / 1.0 전 |
| 카테고리·태그 | 게임 > (하위 분류 **확인 필요**) | 사용자 결정 | 1.0 전 |
| 연락처 | 이메일(스토어 공개): `elysiumworks1013@gmail.com` (확정됨, 2026-12-06) | 0장. 문의하기 메일(GDD 12.8)과 같은 주소인지 확인 | MVP 전 |
| 개인정보처리방침 링크 | 3장과 동일 | 3장 | MVP 전 |
| 번역 | 1.0에서 영어 등 지원 여부 | GDD 범위 확인(**확인 필요**) | 1.0 전 |

---

## 5. 비공개 테스트 (클로즈드 테스트)

| 항목 | 요건 (확인됨) | 필요한 정보 / 얻는 방법 | 시점 |
|---|---|---|---|
| 테스터 수·기간 | **2023-11-13 이후 만든 개인 계정**: 테스터 **12명 이상**이 **14일 이상 연속** 옵트인해야 함. 우리 계정은 **개인 계정**(0장, 생성일 기준은 확인 필요) | 필요: 12명의 Google 계정 이메일(또는 그룹). 얻는 방법: **친구·커뮤니티에서 모집**(2026-12-06 결정). 모집·진행 시기는 추후 정한다 | MVP 전 모집 시작 |
| 출시 일정 영향 | 14일 **연속** 조건이라, 12명이 모인 날부터 최소 14일이 지나야 프로덕션 신청을 할 수 있다. 중간에 인원이 12명 아래로 내려가면 연속 기간이 끊길 수 있는지는 **확인 필요** | 1.0 출시일을 잡을 때 비공개 테스트 시작일 + 14일 이상을 앞에 둔다 | MVP 전 |
| 조직 계정 예외 | 우리는 개인 계정이라 해당 없음. 예외 조건 자체는 **읽은 페이지에 없음** | 0장 | — |
| 테스트 트랙 종류 | 내부 테스트 / 비공개 / 공개 구분. 내부 테스트만 쓰는 앱은 Data safety 면제(확인됨) | 이번 MVP는 비공개 테스트가 목적 | MVP 전 |
| 테스터 안내 | 옵트인 링크, 피드백 경로, 개인정보처리방침 링크 | 직접 작성 | MVP 전 |
| 정식 출시 신청 | 12명·14일을 채운 뒤 프로덕션 신청 절차. 신청서 문항은 **확인 필요** | Play Console 안내 | 1.0 전 |
| 클로즈드 테스트 빌드의 SDK | Firebase Analytics + Crashlytics 포함(D1), 광고·클라우드 저장 없음 | `DATA_HANDLING.md` 1장 | MVP 전 |

---

## 6. T7 준비 (결제 준비는 삭제: 인앱결제 없음, 수익화 v0.4)

### 6.1 T7 (클라우드 저장, GDD 18.1·17.6)

| 항목 | 필요한 정보 | 얻는 방법 | 시점 |
|---|---|---|---|
| 패키지 이름 (확정됨) | `com.elysiumworks.mochirong` (0장) | 확정 완료. OAuth 클라이언트·SHA-1 등록에 그대로 사용 | T7 |
| Play 게임즈 연결 앱·OAuth 클라이언트 | 패키지 이름 + **앱 서명 키 SHA-1**(업로드 키 SHA-1과 구분) | Play Console / Google Cloud 설정 화면. 개발 중에는 디버그·업로드 키 SHA-1도 따로 등록해야 할 수 있음(**확인 필요**) | T7 |
| Play 게임즈 플러그인 | GitHub unitypackage(v2.3.0이 최신, UPM 설치 안내는 읽은 페이지에 없음). Unity Authentication으로 Play 게임즈 로그인하려면 플러그인 v11.01 이상 필요(확인됨) | 사용자가 설치를 지시할 때만 설치(패키지 설치 금지 규칙) | T7 |
| Saved Games | 스코프 `games-lite`·`drive.appdata`(Drive 앱 데이터 영역 접근), 저장 파일당 3 MB·표지 이미지 800 KB, 비용 없음(확인됨). **파일 개수**: "A game can write any number of Saved Games for a single player, subject to file size restrictions"(#11) — 진행 기록(활성 1 + 슬롯 5, GDD 17.6)을 파일 여러 개로 올릴 수 있다. 같은 페이지: 게스트 모드는 진행이 저장·복원되지 않는다(기기 하나에 묶임) — 우리 게스트 결정과 같다 | 사용자가 동의 화면에서 보게 되는 권한 문구가 GDD·방침에 반영돼야 함. 요청 빈도 한도("Quota and rate limits" 페이지)는 읽지 않았다(**확인 필요**) | T7, 1.0 전 |
| UGS 프로젝트 | Unity Cloud 프로젝트 ID, Authentication·Cloud Save 활성화. 한도·요금은 GDD 17.6(조회일 2026-12-01) | Unity Dashboard | T7(방식 B일 때만) |
| 두 경로 모두 같은 플러그인에 의존 | Play 게임즈 로그인이 둘 다 필요 | GDD 18.1 T7 | T7 |
---

## 7. 출시 전 확인 (법적 판단이 필요한 항목 — 판단하지 않는다)

**이 장의 모든 항목(법률 확인 포함)은 게임 출시 전에 전부 진행한다** (2026-12-06 결정).

1. **한국 개인정보보호법 만 14세 미만 조항**과 타깃 연령 13세 이상의 관계.
2. **광고성 정보 푸시 요건**(KISA): 사전 동의·"(광고)" 표기·야간 발송 금지·수신 거부. GDD 16.2·18.4가 출시 전 안내서 확인으로 정해 둠.
3. **광고 동의(UMP)가 필요한 지역·조건.** 배포 국가에서 EEA·영국을 제외한다(수익화 v0.4 결정 20). 그래도 동의 양식이 필요한 지역과 미국 주 개인정보법 대응이 남는지 확인한다. AdMob 문서는 정확한 조건과 연령 기준을 적지 않고 법률 자문을 권한다.
4. **연령 설정 값**(AdMob `setAgeRestrictedTreatment`)을 어떤 값으로 할지.
5. 개인정보처리방침에 반드시 들어가야 할 법정 항목(보관 기간·위탁·국외 이전 등). 이번에 조사하지 않았다.
6. **구글 계정 연동(1.0) 도입 때 바뀌는 것**: 개인정보처리방침 내용, Data safety 답, 계정 삭제 요건(앱 안·웹에서 계정 삭제 요청 수단이 필요한지). 공식 문서 확인 필요.

---

## 8. 확인 필요 항목 모음

(패키지 이름은 2026-12-06에 확정되어 이 목록에서 뺐다. 0장 참고.)

1. 개인 계정 생성일이 2023-11-13 이후인지 (계정 종류는 개인으로 확정됨, 0장)
2. Play Console "광고 ID" 선언 질문의 문구와 답 (D6 결정은 3장에 반영됨, 병합 매니페스트 확인은 구현 후)
3. 16 KB 정렬 실제 결과(빌드 후 검증, 2장). Unity 6000.3 문서의 지원 문장과 API 36 문장은 찾았다(2026-12-06, #10). 지원 시작 패치 번호는 6000.3 문서에 없다
4. IARC 설문 질문 구성과 재응답 조건
5. Play Data safety 양식 화면과 SDK 안내의 1:1 대응
6. 스토어 등록정보 글자 수·이미지 규격
7. 알림 권한(`POST_NOTIFICATIONS`) 필요 여부
8. Play 게임즈 Saved Games 데이터 보관·삭제·Data safety
9. 삭제됨 (결제 없음, 수익화 v0.4)
10. 앱 안 개인정보처리방침 링크 위치(GDD 12.8)와 [문의하기] 받는 주소가 공개 연락 이메일과 같은지
11. 클로즈드 테스트에서 정식 출시 신청 문항
12. 스토어 앱 이름 "Mochi Rong: 쫀득 모찌 가게"의 글자 수 한도와 같은 이름 앱 존재 여부 (상표 검색은 사용자가 진행)
13. 구글 계정 연동(1.0) 도입 때 방침·Data safety·계정 삭제 요건 변경 (7장 6번, 공식 문서 확인 필요)
14. 방침의 앱 이름 표기: 모찌롱 / 스토어 이름 "Mochi Rong: 쫀득 모찌 가게" (사용자가 고칠지 결정 중)
15. 비공개 테스트 중 인원이 12명 아래로 내려가면 14일 연속 기간이 끊기는지 (5장)
16. 앱 액세스 심사용 계정이 필요한지 (게스트로 모든 기능 접근 가능, 3장)
17. 버전 이름·코드 규칙 (2장 [제안] 채택 여부)
18. bundletool 사용 가능 여부 (AAB 16 KB 정렬 확인용, 2장)
19. 트레이더/비트레이더 신고 화면의 질문 문구 (2027-02-01까지. 광고 수익 앱 + EEA·영국 미배포로 비트레이더를 고를 수 있는지, 수익화 8.1·11장 #1)
20. 배포 국가에서 EEA·영국을 빼는 설정 화면 (출시 단계, 기본값이 전 세계일 수 있음, 수익화 8.1·11장 #2)
21. 트레이더로 신고하면 앱 페이지에 공개되는 개발자 정보 범위 (2027-03-01부터, 수익화 8.1)
22. AdMob 결제 정보(주소 포함)와 구글 플레이 공개 정보가 연결되는지 (수익화 8.3)
23. 구글 계정(Play 게임즈 연동)·게스트가 Play 정책상 "앱 계정"에 해당하는지 (3장 계정 삭제)
24. 병합 매니페스트에서 불필요한 권한이 들어오는지 (Unity 기본 모듈 vr·xr·wind·terrain·vehicles·cloth 등은 이번에 건드리지 않음)
25. 사용자 삭제 요청 시 Firebase 쪽 데이터 처리 (`DATA_HANDLING.md` 7장 7번)

---

## 9. 출처 (조회일 2026-12-06)

| # | 페이지 | 마지막 수정 표시 |
|---|---|---|
| 1 | https://support.google.com/googleplay/android-developer/answer/11926878 (대상 API 요건) | 표시 없음 |
| 2 | https://support.google.com/googleplay/android-developer/answer/9859455 (앱 콘텐츠 선언) | 표시 없음 |
| 3 | https://developer.android.com/guide/practices/page-sizes (16 KB, 검증 명령) | "Last updated 2026-11-30 UTC" (2026-12-06 다시 조회) |
| 4 | https://developer.android.com/guide/app-bundle (AAB) | 표시 없음 |
| 5 | https://support.google.com/googleplay/android-developer/answer/9842756 (Play 앱 서명) | 표시 없음 |
| 6 | https://support.google.com/googleplay/android-developer/answer/14151465 (비공개 테스트 요건) | 표시 없음 |
| 7 | https://support.google.com/googleplay/android-developer/answer/10787469 (Data safety) | 변경 이력 마지막 2023-12-05 |
| 8 | https://docs.unity.com/en-us/engine/6000.0/manual/platform-specific/android/introducing/requirements-and-compatibility (Unity Android 요건, **6000.0 문서**) | 표시 없음 |
| 9 | 데이터 쪽 출처는 `docs/release/DATA_HANDLING.md` 6장 | — |
| 10 | https://docs.unity.com/en-us/engine/6000.3/manual/platform-specific/android/introducing/requirements-and-compatibility (Unity Android 요건, **6000.3 문서**. `docs.unity3d.com/6000.3/...android-requirements-and-compatibility.html`에서 이 주소로 넘어감) | "Last updated a month ago" (달력 날짜 없음) |
| 11 | https://developer.android.com/games/pgs/savedgames (Play 게임즈 Saved Games: 파일 개수·크기 한도, 게스트 모드) | "Last updated 2026-11-26 UTC" |
| 12 | https://support.google.com/googleplay/android-developer/answer/13327111 (계정 삭제 요건, 조회 2026-12-07) | 표시 없음 |
| 13 | https://support.google.com/googleplay/android-developer/answer/113770 (수출 규정, 조회 2026-12-07) | 표시 없음 |
| 14 | https://support.google.com/googleplay/android-developer/answer/9867159 (타깃층·앱 콘텐츠 설정, 조회 2026-12-07) | 표시 없음 |
| 15 | https://support.google.com/googleplay/android-developer/answer/9893335 (가족 정책, 조회 2026-12-07) | 표시 없음 |
| 16 | https://www.bis.gov/learn-support/encryption-controls/encryption-items-not-subject-ear (BIS 암호화 비적용 항목, 조회 2026-12-07) | **본문을 읽지 못함** (스크립트로 그려지는 페이지) |

---

## 10. 수출 규정(EAR) 메모 (2026-12-07)

**법률 자문이 아니다. 판단은 개발자 책임이다.**

- Play에 올리면 Google이 미국 회사이므로 미국 밖 다운로드도 미국 수출로 취급된다. 개발자가 한국에 있어도 마찬가지다 (확인됨, #13).
- 제재(금수) 대상 국가는 Google이 다운로드를 차단한다 (확인됨, #13).
- 이 게임은 자체 암호 기능이 없다. 세이브 변조 방지용 HMAC(GDD 17.6)과 SDK(Firebase·AdMob·Play 게임즈)의 표준 TLS만 쓴다.
- 이런 상용 모바일 앱은 mass market(5D992.c) 자체 분류로 보는 것이 일반적이고, 무료로 배포하면 EAR 적용 대상에서 빠진다고 BIS가 안내한다 — **BIS 페이지를 읽지 못해 [확인 필요]** (#16). Google 페이지는 암호화 분류에 "mass market" 등이 있다는 것까지만 적었다 (#13).
- 연간 자체 분류 보고는 2021년 규정 개정으로 크게 줄었다 — **[확인 필요]**.
- 표준 암호화 사용 시의 구체적 예외 조항(Cat 5 Part 2 Note 4 등)은 읽은 BIS 페이지에 없었다 — **[확인 필요]**. 출시 전에 BIS 안내를 확인한다.
- iOS(1.3)는 App Store Connect의 수출 규정 질문에 답해야 하므로 그때 다시 연다.
