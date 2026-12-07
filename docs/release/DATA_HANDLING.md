# 모찌롱 데이터 처리 사실표 (개인정보처리방침·Play Data safety 초안용)

- **상태:** 초안 (2026-12-06). 커밋 전.
- **2026-12-07 Play 정책·수출 점검 반영:** 0장 계정·데이터 삭제 요청 URL, 1장 Unity Analytics 제거 기록, 3장 출시 전 검증 절차, 7장 7번.
- **정본:** `docs/MOCHIRONG_GDD_v1.4.md`(이하 GDD), `docs/MOCHIRONG_Monetization_v0.4.md`(이하 수익화 문서, 2026-12-07 4차: 인앱결제 없음·광고 중심, EEA·영국 제외), `project.yaml`. 옛 README 기술 스택 표는 GDD와 다르면 GDD를 따랐다.
- **이 문서는 사실표이고 법률 자문이 아니다.** 법적 판단이 필요한 항목은 7장 "출시 전 확인"에 따로 모았고, 판단은 적지 않았다.
- **표기:** `확인됨` = 아래 출처 URL의 공식 페이지에서 읽은 내용. `확인 필요` = 읽은 공식 페이지에 없거나 읽지 못한 것(단정하지 않는다). 조회일은 모두 **2026-12-06**이다. 페이지에 "마지막 수정" 표시가 없으면 `표시 없음`으로 적었다.
- **결정 (2026-12-06, GDD 반영):** D1 MVP 클로즈드 테스트에도 Firebase Analytics·Crashlytics 포함 / D2 분석 이벤트에 `user_id`·사용자 속성을 붙이지 않음(Firebase 자동 앱 인스턴스 ID는 별개) / D3 푸시는 로컬 알림만, 서버 푸시(FCM)·푸시 토큰 없음 / D4 공유는 시스템 공유 기능만, 갤러리 저장은 1.0 구현 때 권한 없는 방식으로 정함 [후속] / D5 Crashlytics는 SDK 기본 수집만(사용자 ID·사용자 지정 키·사용자 지정 로그 쓰지 않음) / D6 MVP에서는 Firebase Analytics의 광고 ID 수집을 **끄기로 결정**(구현 전 결정, 실제로 꺼졌는지는 구현 후 병합 매니페스트로 검증 필요. 1.0에서 AdMob을 넣을 때 광고 ID 취급을 다시 정함 [후속]).

---

## 0. 서비스 제공자·연락처 (확정, 2026-12-06)

| 항목 | 값 | 쓰이는 곳 |
|---|---|---|
| 서비스 제공자(회사 이름) | **Elysium Works** (이전 값 ShyCompany는 폐기) | 개인정보처리방침의 제공자 표기, 스토어 개발자 이름 후보 |
| 게임 이름 | 모찌롱 (Mochi Rong) | 방침·스토어 |
| 스토어 앱 이름 | **"Mochi Rong: 쫀득 모찌 가게"** (2026-12-06 확정. 글자 수 한도·이름 중복은 확인 필요, 상표 검색은 사용자가 진행) | Play 스토어 등록정보 |
| Android 패키지 이름 | `com.elysiumworks.mochirong` | Play Console, Firebase 앱 등록, OAuth 클라이언트 |
| 공개 연락 이메일 | `elysiumworks1013@gmail.com` | 방침의 문의처, 스토어 연락처 |
| 개인정보처리방침 URL | https://sites.google.com/view/mochirong-privacy/%ED%99%88 (공개 Google Sites, 2026-12-06 게시, 로그인 없이 열림을 사용자가 확인. 게시본은 사용자가 관리) | Play Console 앱 콘텐츠·스토어 등록정보, 앱 안 링크 |
| 계정·데이터 삭제 요청 URL | https://sites.google.com/view/mochirong-data-removal (개인정보처리방침과 **별도** Google Sites, 2026-12-07 게시, 게시본은 사용자가 관리. 이 문서에서 고치지 않는다) | Play Console Data safety 삭제 질문, 방침의 삭제 안내 |
| Play 개발자 계정 | **개인 계정**, 개발자 표시 이름 **Elysium Works** (2026-12-06 확정. 계정 생성일 기준은 확인 필요, `PLAY_CONSOLE_CHECKLIST.md` 0·5장) | Play Console |
| 개인정보 처리 책임자·사업자 정보 | **확인 필요** (방침에 법적으로 적어야 하는 항목은 7장 "출시 전 확인") | 방침 |

---

## 1. 버전별 외부 SDK·서비스

| 영역 | MVP (클로즈드 테스트) | 1.0 (정식 출시) | 1.1 이후 | 근거 |
|---|---|---|---|---|
| 분석 | **Firebase Analytics** (D1) | 같음 | 같음 | GDD 0.1·17.1·17.10 |
| 크래시 | **Firebase Crashlytics** (D1) | 같음 | 같음 | GDD 0.1·17.1 |
| 광고 | 없음 | **AdMob** (보상형 12 + 광고 휴식 1 + 전면 1, **광고 단위 14개**). 광고 SDK 아동 대상 설정은 끔 | 미디에이션은 "수익이 의미 있어지면 검토"(미확정) | GDD 17.1, 수익화 5.4·8.2·9장 |
| 결제 | 없음 | **없음** (인앱결제 없음, 수익화 v0.4 결정 19) | 없음 (멤버십·시즌 패스 유료 트랙·서버 영수증 검증 모두 삭제) | 수익화 3.1·8.3·9장 |
| 클라우드 저장 | 없음 | **Google Play 게임즈 Saved Games**, T7에서 안 되면 **UGS Cloud Save** | iOS 저장은 1.3 | GDD 17.1·17.6 |
| 인증·로그인 | 없음 (로그인 없음) | **구글 계정(Play 게임즈 로그인) 연동 + 게스트 로그인** (2026-12-06 확정, 이메일 방식은 쓰지 않음). 게스트는 기기 안 저장만 되고 클라우드 저장은 안 되며 앱을 삭제하면 진행이 사라진다. 방식 B면 UGS Authentication 익명 로그인 + Play 게임즈 연결이지만, 게스트(구글 계정 미연결) 상태에서는 클라우드에 올리지 않는다 (GDD 17.6) | iOS Apple 로그인은 iOS 출시 때 | GDD 12.8·17.6 |
| 알림 | 시작 버전 **확인 필요**(GDD 16.2에 버전 표기 없음) | 정보성(오프라인 가득)·광고성(복귀 유도) — **로컬 알림만**(Unity Mobile Notifications) | 광고성 중 이벤트 시작은 1.2 | GDD 16.2·17.1, 결정 D3 |
| 자체 서버 | 없음 | 없음 | "검토"만(미확정) | GDD 17.6 |

- 푸시 토큰과 FCM은 **쓰지 않는다**(D3). 서버가 보내는 알림은 없다.
- **Unity Analytics 모듈 제거 (2026-12-07).** `Packages/manifest.json`에서 `com.unity.modules.unityanalytics`를 뺐다(코드 사용처·의존 패키지 없음, `UnityConnectSettings`의 Analytics는 이미 꺼짐). **분석은 Firebase만 쓴다.**

---

## 2. 데이터 종류별 사실표

"기기 안에만?"은 **앱이 기기 밖으로 보내는가**를 뜻한다. Google은 "수집(collect)"을 "데이터를 앱에서 기기 밖으로 전송하는 것"으로 정의한다(Play Data safety 도움말).

| 데이터 종류 | 수집 여부 | 시작 버전 | 처리 주체 | 목적 | 기기 안에만? | Data safety 양식 분류 (조사 결과) | 출처 |
|---|---|---|---|---|---|---|---|
| 게임 진행 데이터(`SaveData`: 레벨·골드·젬·보유 아이템·퀘스트·도감 등. **2026-12-06부터 활성 진행 1개 + 진행 기록 슬롯 최대 5개 + 계정 단위 데이터**(젬·스킨 광고 진행 등)로 나뉜다, GDD 17.6) | 예 | MVP(로컬) / 1.0(클라우드) | 앱(로컬 파일, HMAC). 1.0부터 구글 계정 연동 사용자만 Play 게임즈 또는 UGS Cloud Save (활성 진행 + 슬롯 5개 모두 업로드) | 진행 저장, 기기 이전 | MVP: 예. **1.0: 아니오(클라우드 업로드)** | 로컬만이면 해당 없음. 1.0 클라우드: **UGS Cloud Save 쪽**은 Unity 안내(아래 12번), **Play 게임즈 쪽은 Data safety 안내를 찾지 못함: 확인 필요** | GDD 17.6, 아래 11·12번 |
| 앱이 만든 무작위 ID(`playerId`, `deviceId`) | 예 | MVP(로컬) / 1.0(클라우드 업로드에 포함) | 앱 | 문의 대응, 클라우드 충돌 비교 | MVP: 예. 1.0: 아니오 | **분류 확인 필요** (클라우드로 전송되는 식별자) | GDD 17.6 |
| 사장 이름(`playerName`, 사용자가 입력하는 12자 텍스트, 기본 "사장님") | 예 | MVP(로컬) / 1.0(클라우드 업로드에 포함) | 앱 | 화면 표시 | MVP: 예. 1.0: 아니오 | **분류 확인 필요**. Unity Cloud Save 안내는 임의 데이터에 대해 "기타 사용자 생성 콘텐츠"를 표시하지만 이름이 어느 범주인지는 문서에 없음 | GDD 12.8·17.6, Unity Cloud Save 안내 |
| Play 게임즈 계정 연결(`playGamesId`) | 예 | 1.0 | Google Play 게임즈 서비스 | 로그인, Saved Games | 아니오 | **확인 필요** (Play 게임즈 전용 Data safety 안내 못 찾음). 플레이어 ID는 한 사용자에게 여러 기기에서 일관되고 게임마다 다를 수 있음 | 아래 11번 |
| UGS 플레이어 ID(UAS ID) (방식 B일 때만) | 예 | 1.0 (T7 결과에 따름) | Unity Authentication | 로그인, 계정 관리 | 아니오 | Unity 안내: **개인 식별자**, 수집 Yes / 공유 No / 필수 Yes, 목적 앱 기능·계정 관리, 삭제 수단 Yes. 그 밖의 유형은 No | 아래 13번 |
| 광고 시청·노출 기록(`AdData`: 위치별 오늘 횟수, 전면광고 횟수·세션 횟수, 광고 휴식 끝나는 시각, 스킨·코인 광고 횟수 등, GDD 17.6) | 예 | 1.0 | 앱(로컬, 세이브에 포함 → 클라우드에도) | 일일 한도 | MVP 해당 없음. 1.0: 클라우드 업로드에 포함 | 앱 내부 기록. 분류 확인 필요 | GDD 17.6 |
| **광고 식별자·광고 SDK 수집 데이터** | 예 | 1.0 | **AdMob**(Google Mobile Ads SDK) | 광고, 분석, 부정 방지 | 아니오 | Google 안내: **IP 주소, 사용자 제품 상호작용(앱 실행·탭·동영상 시청), 진단 정보(충돌 로그·앱 실행 시간·행 비율·에너지 사용), 기기·계정 식별자(Android 광고 ID, 앱 세트 ID 등)**를 자동 수집·공유(광고·분석·부정 방지). 전송 중 TLS 암호화. 카테고리별 "공유" 체크는 안내하지 않음("직접 판단") | 아래 5번 |
| **분석 이벤트** | 예 | **MVP**(D1) | **Firebase Analytics** | 지표 | 아니오 | Google Analytics for Firebase 안내(아래 4번): 앱 인스턴스 ID(자동), **Android 광고 ID(SDK 기본은 자동 수집. MVP는 끄기로 결정, D6. 꺼졌는지는 구현 후 병합 매니페스트로 검증 필요)**, 마스킹된 IP에서 얻는 대략적 위치, 인앱 구매 이벤트(상품 ID·이름·가격 — 이 앱은 인앱결제가 없어 해당 없음), 앱 수명주기 이벤트(화면·세션). User-ID는 개발자가 설정할 때만(**우리는 설정하지 않음, D2**). 전송 중 TLS. 공유·삭제는 데이터 유형별로 문서에 없음 | 아래 3·4번 |
| 설치별 식별자(Firebase 설치 ID, FID) | 예(SDK 자동) | MVP | Firebase Installations SDK | 설치 식별 | 아니오 | Firebase 안내: 설치마다 FID를 만들며 "사용자나 물리 기기를 고유하게 식별하지 않는다"고 적음. 양식 분류는 **확인 필요** | 아래 1·3번 |
| **충돌 로그** | 예 | **MVP**(D1) | **Firebase Crashlytics** | 충돌 보고·관리 | 아니오 | Firebase 안내: 충돌 시 **스택 트레이스, 앱 상태, 기기 메타데이터, Crashlytics 설치 UUID**를 자동 수집. 선택(개발자가 붙일 때만): 사용자 지정 키·로그·자유 텍스트 사용자 ID — **우리는 쓰지 않기로 결정(D5)**, SDK 기본 수집만 쓴다(코드에서 호출하지 않는지는 구현 후 확인 필요). 보관: 스택 트레이스와 식별자는 90일 뒤 삭제 절차 시작(Firebase 개인정보 페이지) | 아래 1·2·3번 |
| 푸시 토큰 | **아니오** | — | 쓰지 않음 | — | 해당 없음 | D3: 로컬 알림만 | GDD 16.2 |
| 알림 동의 상태(`adPushConsent`, `adPushConsentUtc`) | 예 | 1.0 | 앱(`settings.json`) | 광고성 알림 동의 기록 | **예**(클라우드에 올리지 않음) | 해당 없음 | GDD 16.2·17.6 |
| 설정(사운드·접근성 등, `settings.json`) | 예 | MVP | 앱 | 사용자 설정 | **예**(클라우드에 올리지 않음) | 해당 없음 | GDD 17.6 |
| 단면 앨범 PNG | 예 | 1.0 | 앱(`persistentDataPath/album/`) | 수집한 단면 보관 | **예**(클라우드에 올리지 않음) | 해당 없음 | GDD 17.6 |
| 공유 이미지(단면 PNG, 워터마크·스토어 링크) | 사용자가 [공유]를 누를 때 | 1.0 | **시스템 공유 기능**(사용자가 고른 앱) | 공유 | 앱은 파일을 건네기만 함 | **확인 필요** (D4, 갤러리 저장은 [후속]) | GDD 4.5(공유 버튼), 결정 D4 |
| 문의 메일(기기·앱 버전·사용자 ID 자동 첨부) | 사용자가 [문의하기]를 누를 때 | MVP | 메일 앱 | 문의 대응 | 보내기 전까지 예 | 사용자가 직접 보내는 것이라 앱이 자동 전송하지 않음. 양식 분류는 **확인 필요** | GDD 12.8 탭5 |
| 광고 동의 상태(UMP) | 예 | 1.0 | Google User Messaging Platform(AdMob) | 광고 동의 | 아니오 | **확인 필요** (일부 지역에서 필요, 7장) | 아래 6번 |
| 정확한 위치 | **아니오** | — | — | — | — | GDD 17.10: "이름·정확한 위치 등은 보내지 않는다". 단 SDK가 IP에서 **대략적 위치**를 얻는다(AdMob: IP로 대략 위치 추정, GA: 마스킹 IP에서 대략적 위치) | GDD 17.10, 아래 3·5·9번 |

---

## 3. Android 광고 ID(AD_ID) 권한: MVP와 1.0

| 항목 | 사실 (확인됨) | 출처 |
|---|---|---|
| 선언 의무 | Google Play 서비스 광고 ID를 쓰고 Android 13(API 33) 이상을 타깃으로 하는 앱은 `AD_ID` 일반 권한을 매니페스트에 선언해야 한다. | 아래 7번 |
| 미선언 시 | API 33 이상 타깃인데 선언하지 않으면 광고 ID가 자동으로 제거되고 0으로 채워진 문자열로 바뀐다. | 아래 7번 |
| SDK가 자동 추가 | `play-services-ads`처럼 SDK가 라이브러리 매니페스트에 이 권한을 이미 선언하면 앱 매니페스트와 기본적으로 병합된다. | 아래 7번 |
| Firebase 쪽 | Firebase Analytics는 Android 광고 ID를 자동 수집하고(GA 안내), 끄려면 매니페스트에 `google_analytics_adid_collection_enabled=false`를 둔다(Firebase 안내). | 아래 3·4번 |
| 확인 필요 | Play Console "광고 ID" 선언 질문의 정확한 문구와 "광고를 쓰지 않는 앱"의 답, 병합 매니페스트에서 권한을 제거하는 공식 방법(`tools:node="remove"`), Firebase Analytics SDK가 `AD_ID`를 자동으로 추가하는지, 아동 대상·가족 앱에서의 취급. 모두 읽은 공식 페이지에 **적혀 있지 않았다.** | 아래 7번 |

| | MVP (광고 없음, Firebase 있음) | 1.0 (AdMob 사용) |
|---|---|---|
| 광고 SDK | 없음 | AdMob → `AD_ID`가 병합됨(Google 설명) |
| 광고 선언(앱 콘텐츠) | "없음" | "예"(Google 도움말: 광고 SDK를 통한 광고도 포함해 선언) |
| 광고 ID 수집 | Firebase Analytics는 SDK 기본으로 수집하지만, **MVP에서는 끄기로 결정(D6)**. 끄는 후보 방법은 Firebase 문서의 `google_analytics_adid_collection_enabled=false`. **구현 후 병합 매니페스트로 검증 필요**(꺼졌다고 단정하지 않는다). 끈 뒤 Data safety 답이 어떻게 달라지는지는 읽은 문서에 없음(확인 필요) | AdMob이 수집(선택 사항: "광고 ID 수집은 선택", 사용자가 재설정·삭제 가능). **1.0에서 AdMob을 넣을 때 광고 ID 취급을 다시 정한다 [후속]** |
| 해야 할 확인 | **빌드 후 병합된 `AndroidManifest.xml`에서 광고 ID 수집 설정과 `AD_ID` 권한이 어떻게 되어 있는지 확인** | 같음 + Data safety의 "기기 또는 기타 ID" 선언 |

**출시 전 검증 절차 (2026-12-07, 상태: 빌드 후 검증)**

| 순서 | 할 일 | 도구 | 기록 |
|---|---|---|---|
| 1 | 릴리스 빌드에서 병합된 `AndroidManifest.xml`을 뽑는다 | AAB: `bundletool dump manifest` / APK: APK Analyzer 또는 `aapt2 dump xmltree` | 날짜·빌드 버전 |
| 2 | `com.google.android.gms.permission.AD_ID` 권한이 있는지 | 위 출력 | 있음/없음 |
| 3 | `google_analytics_adid_collection_enabled` meta-data가 `false`인지 | 위 출력 | 값 |
| 4 | 요청 권한 목록이 Data safety·권한 선언 답과 맞는지 | `aapt2 dump permissions` 등 | 일치/차이 |
| 5 | 결과에 맞춰 Data safety 답을 확정한다 | Play Console | 확정 날짜 |

- 지금은 "꺼졌다"고 쓰지 않는다. 결과는 날짜와 함께 이 표 아래에 적는다.
- **알려진 추가 권한 (2026-12-08, T7):** Play 게임즈 플러그인 v2.2.1을 넣은 시험 APK(sandbox, T7 A1)에 `android.permission.ACCESS_NETWORK_STATE`가 요청 권한으로 들어갔다. 1.0에 플러그인을 넣으면 위 4번 확인 때 이 권한이 목록에 있는지 보고 권한 선언 답과 맞춘다. 이 권한이 Data safety 수집 항목에 해당하는지는 [확인 필요]. 근거 `production/qa/evidence/week1/T7/T7_report.md`. Play 게임즈 SDK가 수집하는 데이터도 Data safety 답에 반영해야 하는지 구글 공식 문서로 확인한다 [확인 필요]
- 1.0에서 AdMob을 넣으면 `AD_ID`가 들어오는 것이 정상이다. 그때 광고 ID 취급(D6 [후속])과 Data safety의 "기기 또는 기타 ID" 선언을 다시 정한다.

---

## 4. 분석 이벤트 규칙 (GDD 17.10)

- 도구: **Firebase Analytics**(+ Crashlytics). 이벤트 목록은 GDD 17.10과 수익화 7.1.
- **`user_id`와 사용자 속성은 붙이지 않는다**(D2). `setUserId`·`setUserProperty`를 쓰지 않고 `playerId`·`deviceId`도 보내지 않는다. Firebase가 자동으로 만드는 앱 인스턴스 ID는 별개다.
- **Crashlytics는 SDK 기본 수집만 쓴다(D5).** 사용자 ID·사용자 지정 키·사용자 지정 로그를 쓰지 않는다. 구현 후 코드에서 이 기능을 호출하지 않는지 확인한다(**확인 필요**).
- **MVP는 Firebase Analytics의 광고 ID 수집을 끈다(D6).** "구현 전 결정"이다. 실제로 꺼졌는지는 **구현 후 병합 매니페스트로 검증 필요**(**확인 필요**). 1.0 AdMob 도입 때 다시 정한다 [후속].
- `interstitial_skip`의 `skip_reason`에 있던 `payer`(결제자라서 건너뜀)는 삭제했다(수익화 v0.4 7.1). 대신 `rest`(광고 휴식 중)를 쓴다. 결제 여부 정보가 이벤트로 전송되던 문제는 사라졌다.

---

## 5. 대상 연령·동의 관련 사실 (판단 없음)

| 항목 | 내용 | 출처 |
|---|---|---|
| 스토어 타깃 연령 | **13세 이상**. 13세 미만 포함 시 Google Play 가족 정책 적용(수익화 8.2). 광고 SDK의 아동 대상 설정은 끔 | 수익화 8.2, GDD 1장·18.4 |
| AdMob 아동·미성년 설정 | `setAgeRestrictedTreatment(CHILD/TEEN/UNSPECIFIED)`가 현재 API이고 `tagForChildDirectedTreatment`·`tagForUnderAgeOfConsent`는 deprecated. 아동 대상 처리를 켜면 광고 ID 전송이 막힌다고 적힘. 문서는 "법률 자문을 받으라"고 함. 개인화 광고 연령 기준의 숫자는 **문서에 없음** | 아래 5번 |
| 광고 동의(UMP) | 앱 시작 때마다 동의 정보를 갱신하고(`requestConsentInfoUpdate`) 필요하면 양식을 띄움. 광고 요청 전 `canRequestAds()` 확인. 디버그 지역으로 EEA·영국·스위스가 나옴, 지원 문서는 GDPR과 미국 주(州) 개인정보법을 언급. **정확한 지역 조건은 읽은 문서에 없음**. 배포 국가에서 EEA·영국은 제외한다(수익화 v0.4 결정 20) | 아래 6번 |
| 광고성 알림 | 기본 OFF, 별도 동의, "(광고)" 표기, 21~08시 발송 금지(GDD 16.2) | GDD 16.2 |

---

## 6. 출처 (조회일 2026-12-06)

| # | 페이지 | 마지막 수정 표시 |
|---|---|---|
| 1 | https://firebase.google.com/docs/android/play-data-disclosure (Firebase Play Data safety 안내) | 표시 없음 |
| 2 | https://firebase.google.com/support/privacy (Firebase 개인정보·보안) | "Last modified: November 16, 2026" |
| 3 | https://firebase.google.com/docs/analytics/android/configure-data-collection, https://firebase.google.com/docs/crashlytics/android/customize-crash-reports | 표시 없음 |
| 4 | https://support.google.com/analytics/answer/11582702 (GA for Firebase: Play 데이터 공개 준비) | 표시 없음 |
| 5 | https://developers.google.com/admob/android/privacy/play-data-disclosure, https://developers.google.com/admob/android/targeting, https://support.google.com/admob/answer/10107561 (Google Mobile Ads SDK, 페이지에 "Legacy" 표기, SDK 25.5.0 기준) | 표시 없음 |
| 6 | https://developers.google.com/admob/ump/android/quick-start | 표시 없음 |
| 7 | https://developer.android.com/about/versions/13/behavior-changes-13, https://support.google.com/googleplay/android-developer/answer/6048248, https://developer.android.com/guide/topics/data/collect-share | 표시 없음 (collect-share 페이지 버전 표의 마지막 행은 2022-12-13) |
| 8 | 삭제됨 (결제 없음, 수익화 v0.4) (Google Play 결제 출처) | — |
| 9 | 삭제됨 (결제 없음, 수익화 v0.4) (Unity IAP 출처) | — |
| 10 | https://support.google.com/googleplay/android-developer/answer/10787469 (Data safety 도움말) | 변경 이력 마지막 항목 2023-12-05 (읽은 부분 일부가 요약본이라 **확인 필요**) |
| 11 | https://developer.android.com/games/pgs/platform-authentication, /overview, /savedgames, /android/android-signin (Saved Games 보관 기간·삭제 수단은 이 페이지들에 **없음, 확인 필요**) | 표시 없음 |
| 12 | https://docs.unity.com/en-us/cloud-save/privacy-and-consent/overview, .../google-data-safety | "10개월 전" / "1년 전" (달력 날짜 없음) |
| 13 | https://docs.unity.com/en-us/authentication/privacy-and-consent/overview, .../google-data-safety | "17일 전" / "1년 전" (달력 날짜 없음) |

**페이지에서 직접 읽은 핵심 인용**
- Play Data safety: "'Collect' means transmitting data from your app off a user's device." SDK가 전송하는 데이터도 포함.
- Firebase Crashlytics: "Collects stack traces when an application crashes." / "Generates and stores the Crashlytics installation UUID to measure the number of users impacted by a crash." (#1)
- Firebase 개인정보 페이지: Crashlytics는 "crash stack traces, extracted minidump data, and associated identifiers ... for 90 days before starting the process of removing it" (#2)
- GA for Firebase: 앱 인스턴스 ID 자동 부여, Android 광고 ID 수집, 마스킹된 IP에서 대략 위치, 인앱 구매 이벤트(이 앱은 해당 없음), 앱 수명주기 이벤트 (#4)
- AdMob: SDK가 광고·분석·부정 방지 목적으로 IP, 상호작용, 진단 정보, 광고 ID 등을 "automatically" 수집 (#5)
- Android 13: "If your app does not declare this permission when targeting Android 13 or higher, the advertising ID is automatically removed and replaced with a string of zeroes." (#7)
- Play 게임즈: "A player ID is an identifier for a Play Games Services player account." / 저장 파일당 최대 3 MB, "You are not charged for saved game data in Google Cloud." (#11)
- UGS Authentication: "By default, personal data is retained until the user or developer deletes the personal data ..." / Cloud Save: "Developers can delete the data through the cloud save API." (#12·#13)

---

## 7. 출시 전 확인 (법적 판단이 필요한 항목 — 이 문서는 판단하지 않는다)

**이 장의 모든 항목(법률 확인 포함)은 게임 출시 전에 전부 진행한다** (2026-12-06 결정).

1. **한국 개인정보보호법의 만 14세 미만 조항과 타깃 연령 13세 이상의 관계.** GDD·수익화 문서에는 이 조항을 직접 다룬 곳이 없다. 가장 가까운 언급은 수익화 8.3("법적 세부 사항은 출시 전 공식 안내로 다시 확인 [확인 권장]")과 GDD 18.4(타깃 연령 13세 이상, 연령 등급 설문은 출시 시점 규정 확인)이다.
2. **광고성 정보 푸시의 KISA 요건** (사전 동의, "(광고)" 표기, 21~08시 발송 금지, 수신 거부). GDD 16.2·18.4가 "출시 전 KISA 광고성 정보 전송 안내서로 확인"으로 정해 둠.
3. **광고 동의(UMP)가 필요한 지역·조건.** 배포 국가에서 EEA·영국을 제외한다(수익화 v0.4 결정 20). 그래도 동의 양식이 필요한 지역과 미국 주 개인정보법 대응이 남는지 출시 지역을 정한 뒤 확인(GDD 18.4). AdMob 문서도 정확한 조건과 연령 기준을 적지 않았고 법률 자문을 권한다.
4. (참고) iOS 추적 투명성 안내: iOS는 1.3, 그때 확인.
5. **구글 계정 연동(1.0) 도입 때 바뀌는 것**: 개인정보처리방침 내용, Data safety 답, 계정 삭제 요건(앱 안·웹 삭제 요청 수단이 필요한지). 공식 문서 확인 필요 (`PLAY_CONSOLE_CHECKLIST.md` 7장 6번과 같은 항목).
6. **광고만 남을 때 Data safety·`AD_ID` 선언 재확인** (수익화 v0.4). 인앱결제가 없어 "구매 내역"·결제 관련 답이 빠진다. AdMob을 넣는 1.0에서 광고 ID 취급(D6 [후속])과 함께 다시 정한다.
7. **개인정보처리방침에 넣을 계정·데이터 삭제 내용 (2026-12-07):** 앱 안 삭제 경로와 웹 삭제 요청 페이지(GDD 17.6). **웹 삭제 요청 페이지는 게시됨**(0장 참조). 삭제 뒤에도 남는 데이터와 보관 사유:
   - **Firebase Analytics**: `user_id`를 쓰지 않아(D2) 앱 인스턴스 ID 기준으로만 집계된다.
   - **Firebase Crashlytics**: 스택 트레이스와 식별자는 90일 뒤 삭제 절차가 시작된다(6장 #2).
   - **사용자 삭제 요청 시 Firebase 쪽 데이터 처리**: [확인 필요].
   - 정책은 보안·사기 방지·법적 의무를 위한 보관을 허용하되, 방침 등에 분명히 알리라고 한다 (Play 도움말 answer/13327111).

---

## 8. 확인 필요 항목 모음

1. 알림(Mobile Notifications)을 어느 버전부터 쓰는지
2. (D6, 끄기로 **결정됨**) MVP에서 Firebase Analytics의 광고 ID 수집이 실제로 꺼졌는지, Firebase SDK가 `AD_ID`를 자동으로 추가하는지, 끈 뒤 Data safety 답 — **구현 후 병합 매니페스트로 검증 필요**
3. (D5, 쓰지 않기로 **결정됨**) Crashlytics 사용자 ID·사용자 지정 키·사용자 지정 로그 호출이 코드에 없는지 — 구현 후 확인 필요
4. Play 게임즈 Saved Games의 Data safety 안내, 보관 기간, 삭제 수단 (읽은 페이지에 없음)
5. 앱이 만든 `playerId`·`deviceId`·`playerName`이 클라우드로 올라갈 때의 양식 분류
6. 공유 이미지(시스템 공유)와 문의 메일의 양식 분류
7. Play Console "광고 ID" 선언의 문구와 답, `AD_ID` 제거 방법, 아동 대상 취급
8. UMP가 필요한 정확한 지역·조건 (AdMob 문서에 없음)
9. 삭제됨 (결제 없음, 수익화 v0.4)
10. 삭제됨 (결제 없음, 수익화 v0.4)
11. Firebase Analytics 데이터의 보관 기간(Firebase 페이지에 없음, GA 쪽 문서 필요)
12. 1.1에 쿠폰·공지를 도입하면 달라지는 처리 주체(자체 서버 생기면 이 표 갱신)
13. 구글 계정 연동(1.0) 도입 때 방침·Data safety·계정 삭제 요건 변경 (7장 5번)
14. 방침의 앱 이름 표기: 모찌롱 / 스토어 이름 "Mochi Rong: 쫀득 모찌 가게" (사용자가 고칠지 결정 중)
15. 진행 기록 슬롯 5개를 클라우드에 올릴 때 크기가 한도 안인지 (Play 게임즈 파일당 3 MB, UGS 접근 등급당 5 MiB — 세이브 실측 크기가 없어 판단 못 함, GDD 17.6·19장)
16. UMP가 필요한 지역이 EEA·영국 제외 뒤에도 남는지 (7장 3번, 수익화 11장 #9)
