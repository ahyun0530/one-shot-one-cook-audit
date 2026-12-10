> 워커: codex gpt-6.2-sol medium (crew `audit-tc4-sol`, PARTIAL). main 표본 검증: agent_cooking.py:71 label←instruction, cooking_plan_api.dart:407·479 label 소비, api_config.dart:9–15 /v1 접두어 — 모두 일치.

# T-C4 Flutter↔API 정합성 조사

## Purpose

- 조사 범위는 Flutter 화면·API 클라이언트·응답 모델과 D2·D3·Backend 경계다. 기준은 `00583c3` 로컬 스냅숏이다(작업 명세 146–147, 사전 메모 6). 커밋 무결성은 미검증이다.
- 판은 `sources/README.md:24–36`을 따랐다. v5(12/10), D1 v4, D2 D1 v4·D3 v1.1 반영판, D3 API v1.1, D6 v0.3을 대조했다.
- 실제 읽은 파일과 근거 경로는 아래 약칭 및 목록에 있다. 읽기 범위는 파일별 관련 구간과 검색 결과를 포함한다.
  - `audit/`의 `정합성_전수조사_작업명세.md`, `decisions.md`, `prep-notes.md`, `id-index-summary.md`, `id-index.csv`, `reports/T-C2.md`, `prs.tsv`, `prs/114.md`, `prs/134.md`.
  - `sources/README.md`, `sources/10_plan/기획_V5_원샷원쿡_(최종본).md`(v5), `sources/20_spec/`의 `D1_요구사항_명세서(최종_확정_개발본).md`(D1), `D2_화면_설계서(D1_v4·D3_v1_1_반영_완료).md`(D2), `API_-_Contract.md`(D3), `D6_테스트_검증_명세서_v0_3.md`(D6). 팀 전달 `sources/50_team_delivery/recognition_안지성/recognition-integration-contract.md`(R).
  - **P** `code/frontend/lib/plan/cooking_plan_api.dart`, **F** `code/frontend/lib/prototype/prototype_flow.dart`, **M** `code/frontend/lib/share/menu_recognition_api.dart`, **G** `code/frontend/lib/auth/guest_auth_api.dart`, **N** `code/frontend/assets/prototype_v7/navigation.js`, **H** 같은 폴더 `index.html`, 같은 폴더 `bridge.js` 검색. `code/frontend/lib/` 아래 Dart 28개를 경로·호출·화면 키로 검색했고 `main.dart`, `config/api_config.dart`, `prototype/appliance_api.dart`, `prototype/prototype_surface_{web,native}.dart`, `menu/{live_menu_page,meal_preferences_page}.dart`, `share/share_page.dart`, `auth/guest_photo_entry_page.dart`, `voice/cooking_speech_service.dart`의 해당 구간을 확인했다.
  - **A** `code/backend/app/api/main.py`, **S** `code/backend/app/schemas/contracts.py`, **AC** `code/backend/app/services/agent_cooking.py`, **SS** 같은 폴더 `sessions.py`, **T** 같은 폴더 `text_recognition.py`, 같은 폴더 `guests.py`·`cooking_voice.py`, **W** `code/backend/app/workers/jobs.py`, **OA** `code/backend/openapi.json`, `code/backend/agent/cooking/engine.py`.
  - **I** `code/docs/evidence/integration/pr129-130-integration.md`, 같은 폴더 `final-integration-report.md`, `code/frontend/test/{agent_cooking_flow_test,cooking_plan_api_test}.dart` 관련 검색 결과.

## Status

기본 진입은 PrototypeSurface다. `USE_LIVE_FRONTEND`가 참일 때 별도 Flutter 화면이 열리므로, 아래 표는 기본 WebView/iframe 화면을 기준으로 한다(`code/frontend/lib/main.dart:14–22`, `prototype_surface_native.dart:38–66`). 선택형 Flutter 화면의 진입·카드·오류 분기는 표본 확인, 전체 동선은 미조사다.

| D2 ID | 실제 대응과 상태 | 근거 |
|---|---|---|
| S01 / SCR-01 | **불일치**. `s01`에서 개인정보·선택 동의를 제출한다. 복원 성공은 가전 유무와 무관하게 S03으로 가고, 새 동의는 S02로 간다. OS 권한 전체 흐름은 미조사. | D2:40,57 ↔ H:220–235, N:288–310, F:579–623 |
| S02 / SCR-02 | **불일치**. `s02`에서 지원 모델·등록 목록·모델 코드 수동 등록과 이번 조리용 선택을 제공한다. ThinQ 후보 조회·등록 삭제는 미구현. | D2:58 ↔ H:236–250, N:326–387, A:476–502 |
| S03 / SCR-03 | **불일치**. `s03`·사진 화면 `s03i/r/rs/k/c`, 이름·문장·링크 대화상자. 입력은 존재하며 B4와 Instagram 지원 차이가 남는다. | D2:59 ↔ H:259–336, F:295–319,343–375,722–844, I:78–81 |
| S04 / SCR-04 | **불일치**. `s04`의 목표 1–4인분과 공통 맵기·짠맛. 서버 옵션·메뉴별 저장 기본값 없음. 원본 인분 별도 입력은 S06 제한 미리보기에서만. | D2:60 ↔ H:337–352, N:926–952,1065–1078,1226–1238, F:925–934,983–1004 |
| S05 / SCR-05 | **불일치**. `s05`의 요청/수신 2단계 및 다시 확인·돌아가기. 명세의 작업별 진행·완료 알림·2초 주기와 다르다. | D2:41,61,111–113 ↔ N:1025–1063, F:862–887,1024–1056 |
| S06 / SCR-06 | **불일치**. `s06`에 단계 목록·일부 재료량·가전 설정·참고 영상·시작. 서버 모드 타임라인은 순서/단계 수이며 예정 시각·전체 소요 시간 표시는 확인되지 않았다. | D2:62 ↔ H:366–377, N:1214–1297,1999–2018 |
| S07 / SCR-07 | **불일치**. `s07/s07t/s07v`의 전체·메뉴별 진행률과 이전/다음·음성·영상은 연결. 카드 내용·시간·위험 대응 차이가 있다. | D2:69,78–90,102–103 ↔ H:378–412, N:1562–1592, F:1184–1241,1318–1366 |
| S08 / SCR-08 | **미구현에 따른 불일치**. `s08`은 빈 가전 안내와 복귀 버튼. 상태 조회·설정 승인·가열 시작 연결 없음. | D2:70 ↔ H:413–419, N:2109–2113, S:280–311 |
| S09 / SCR-09 | **불일치**. `s09`에서 활성 단계 촬영·업로드·재시도. 상세 Agent 세션은 서버가 사진을 거절한다. | D2:71 ↔ N:2125–2177, F:1370–1423, SS:138–145 |
| S10 / SCR-10 | **불일치**. 별도 ID 대신 S09의 결과 영역에서 재촬영·예/아니요·결과 확인. 계약의 보정 일정·안전 보류 표시는 미구현. | D2:72,94–103 ↔ N:2115–2120,2192–2259, S:437–467 |
| S11 / SCR-11 | **불일치**. `s11`은 메뉴·화면 시작 기준 경과분·완료 단계 수와 저장. 완성 사진은 화면 미리보기. | D2:73 ↔ N:1484–1506,2263–2271, F:554–571,1170–1173 |
| S12 / SCR-12 | **불일치**. `s12/s12e`의 저장 목록·빈 화면·메뉴 재선택은 연결. 상세 응답에서 메뉴와 날짜만 표시에 사용하고 이전 취향은 전달하지 않는다. | D2:74 ↔ H:439–455, N:2281–2316, F:1485–1514 |
| 마이페이지 | **미구현에 따른 불일치**. 기본 취향 조회·저장 연결이 없다. | D2:63, D3:138–139 ↔ H:183–455, A:428–458 |
| 로그인(추가 화면) | **명세없음에 따른 불일치**. `login`의 제공자 버튼은 준비 안내를 표시한다. 체험 인증은 별도 실행 경로다. | D3:325 ↔ H:192–219, N:283–310, G:18–40 |
| 운영·관리 | **비적용**. `GET /health`, `GET /ready`는 앱 제품 흐름에 없고 벡터 샘플·가전 카탈로그 단건은 확인한 앱 호출에 없다. | A:235–251,461–473,497–502, 아래 경로 검산 |

**HTTP 경계에서 일치한 부분.** `ApiConfig.endpoint`가 경로 세그먼트에 `/v1`을 붙인다(`config/api_config.dart:9–15`). 경로 파라미터 이름을 정규화하면 아래 29개 고유 직접 호출에 대응하는 라우터가 모두 있다. 현행 `Session`의 `state/plan_version/tasks[].task_id/label/state/recipe_id`와 Job의 `status/result/error` 기본 외피, 수동 가전의 `items/appliance_id`, 게스트·동의에서 소비하는 주요 키가 맞는다(P:93–105,458–483, M:126–148, G:29–40,70–107, S:73–96,471–484, A:423–494). 상세 동작 차이는 다음 표에 있다.

| 호출군 | `/v1` 뒤 경로(공통 접두어 생략) | 앱 ↔ 서버 |
|---|---|---|
| 조리·계획 12개 | POST sessions, POST sessions/{id}/{start,events,photos,finish,save,cancel,replan,questions,voice-intent}, GET sessions, GET sessions/{id} | P:40–124,128–249,279–383 ↔ A:254–290,309–420 |
| 작업 1개 | GET jobs/{id} | P:93–102,163–164, M:126–130 ↔ A:267–270 |
| 인증·가전 6개 | POST guest-tokens, GET me, POST me/consents, GET appliance-models, GET·POST user-appliances | G:18–107, F:262–288, `prototype/appliance_api.dart:32–52` ↔ A:423–458,476–494 |
| 메뉴·음성 10개 | GET recipes, GET catalog/recipes, GET reference-video, POST menu-recognitions, POST recipe-recommendations, POST recognitions/text, POST recommendations, GET recommendations/{set_id}, POST menu-plans, POST cooking-speech | M:51–125,206–364, `voice/cooking_speech_service.dart:25–44` ↔ A:505–624 |

## Decisions and why

새 프로젝트 결정은 없다. 아래 영향은 추천 우선순위다. 각 행의 현재 동작은 정적 확인이며 실행은 미확인(unverified)이다. 기존 로컬 실행 기록은 B1~B5에 따로 표시했다. 코드의 작성자가 실제 참조한 명세 판은 미검증이다. PR·통합 기록은 채택 경로를 전한 진술이다.

| ID | 대상 | 범위 분류 | 유형 | 근거 A·B | 현재 동작 | 참조 판 추정 | 영향 | 추천안 |
|---|---|---|---|---|---|---|---|---|
| F-C4-01 | `Session.tasks[].label`, `Session.cooking.current_actions[].instruction`, 단계별 분량 | v5 포함(344–354) | 영역간 | D2:62,69 ↔ AC:66–74,111–129, P:407,449–483, F:1158–1168,1241, N:1577–1580 | 미확인. Backend가 계획 instruction을 label로 복사. 앱은 label을 카드와 TTS에 쓰고 current_actions 첫 항목의 확인 목록만 읽는다. S06에 전체 재료량이 있으며 N:1095–1100,1292–1297에 근거가 있다. | I:9,16 채택 진술 | 개발 재개 차단 | 3.3 영역간 결정. Planning의 근거 있는 제목·설명·단계별 분량을 Backend가 같은 task ID로 투영. 기존 label을 호환용으로 두는 안. |
| F-C4-02 | `task_completed.measurement`, `FOOD_THERMOMETER`, `SAFETY_CONFIRMATION` | 기술상 필요(v5:397, D-001·002) | 명세-코드 | 결정표:10,37,43–49, D2:101, D3:234–259, D6:64 ↔ S:285–311, AC:114–128,172–185, P:315–340,447–453, F:1195–1233, N:195–227 | 미확인. 별도 EVT-13 대신 완료 본문에 측정값을 보낸다. 기존 사용자 확인 버튼은 safety_confirmed를 보낸다. | I:10–11,16 채택 진술 | 제출 필수 | 기존 결정 반영. 생산자 확인 방식 전환 이후 소비자 측정 폼·필드·테스트 정리. |
| F-C4-03 | `POST /v1/sessions.base_servings`, `BASE_SERVINGS_UNKNOWN` | 기술상 필요(v5:272,293,328) | 명세-코드 | D2:60, D3:116,132 ↔ S:58–70, F:925–934,983–1004, N:1043–1049,1226–1237 | 미확인. 단일 메뉴 제한 미리보기에서 1·2·3·4·6만 선택. 서버는 선택 ID별 1–20 정수 매핑 허용, 기존 replan 요청은 base_servings 미전송. | #134:25 채택 진술 | 개발 재개 차단 | 3.3 필드 결정. 원본 근거 우선, 결측만 사용자 확인. 단일·복수 메뉴와 값 범위, 조회 전용 안내를 고정. |
| F-C4-04 | `GET /v1/catalog/recipes?q`, `POST /v1/recognitions/text`, `decision/menu` | v5 포함(175–186,634) | 영역간 | D3:130, R:38–39,50–60 ↔ A:505–526, T:23,40,58, F:343–368, M:283–295, N:483–495 | 미확인. 짧은 이름은 부분 일치, 문장은 TEXT. 빈 결과의 일반 이름만 웹 제안, 문장은 안내. 503이면 100자 이하 전체 문구를 제목으로 조회한다. | #134:24 진술 | 개발 재개 차단 | 3.3 합의. 기존 동기 TEXT를 확장해 메뉴 결정·정규 메뉴명을 전달하고 재료 추천과 장애 분기를 보존. |
| F-C4-05 | `POST /v1/menu-recognitions[dish_photo]`, `Job.result.candidates/next_action` | v5 포함(167–173,634) | 영역간 | D2:59, R:40,66–73 ↔ W:62–83, M:178–203, F:752–779,815–844, N:560–573,763–772,841–849 | 미확인. 서버가 이름과 빈 recipe_ids를 반환. 앱은 이름을 쪼개 부분 일치 재검색. job parser의 candidates 지원은 사진 화면에서 서버 후보 우선 전달로 이어지지 않고 next_action도 읽지 않는다. | R:40 현행 진술 | 개발 재개 차단 | 3.3 합의. 기존 비동기 작업에서 서버 후보·분기 제공, 앱은 복합 메뉴 확인과 미등록·재촬영을 계약대로 표시. |
| F-C4-06 | `POST /v1/guest-tokens`, `AUTH_REQUIRED`, `CONSENT_REQUIRED`, `login` | 게스트 기술상 필요(v5:131–141), 로그인 미정 | 명세없음·명세-코드 | D2:40,57, D3:281–282,325 ↔ A:139–147,423–458, G:18–40,63–82, F:235–248,579–623, N:283–310 | 미확인. 403/429 발급 안내, 저장 토큰 /me 401 시 제거. 조리 401은 새로고침 안내, 메뉴 401은 일반 인증 안내, 403은 자동 S01 복귀 없음. 소셜 버튼은 안내만. | #114:14–24 당시 UI 진술 | 제출 후(로그인), 제출 필수(인증 복구) | 3.3 인증 계약 결정. 게스트 만료/동의 복구 합의, 소셜 로그인 제출 여부는 별도 결정. |
| F-C4-07 | `GET /v1/appliance-candidates`, `DELETE /v1/user-appliances/{id}`, `GET /v1/user-appliances/{id}/status`, `setting_decided/heating_started` | v5 포함(135–137,399–413), 삭제 기술상 필요 | 미구현 | D2:58,70, D3:125–129,142,169–172 ↔ A:476–502, S:280–311, F:262–288, H:413–419 | 미확인. 카탈로그 등록·목록만 연결. S08은 안내만. | 미검증 | 제출 필수(상태·승인), 제출 후(삭제) | 3.3 범위·안전 결정. 수동/Mock/실조회/승인 계약을 화면에 명시. |
| F-C4-08 | `GET /v1/preference-options`, `GET·PUT /v1/me/preferences`, `PUT /v1/me/preferences/recipes/{id}`, `preferences` | v5 포함(138–141,293–294) | 미구현 | D2:60,63,90, D3:131,138–139,143 ↔ A:428–458, F:905–922,983–1004, N:926–952 | 미확인. 공통 값을 선택 메뉴들에 적용. 옵션·기본값·저장 API 호출 없음. | 미검증 | 제출 필수(검증 옵션), 제출 후(저장) | 3.3 범위 결정. 메뉴별 유효 옵션 생산자와 기본값 순서를 고정. |
| F-C4-09 | `Job.stage/status`, `Session.active_jobs/alerts` | 기술상 필요(v5:416–422,616) | 명세-코드 | D2:61,111–118, D3:311,317 ↔ S:89–90,471–484, P:93–102,458–483, F:862–887,1024–1038,1059–1073, N:1025–1063 | 미확인. 일반 폴링 1초 간격·80초 조건, 미리보기 2초×150회 상한(F:391–403). 단계 메타데이터 사용 없음. 재접속은 Session만 읽음. | 미검증 | 제출 필수 | 3.3 소비자 계약 결정. 작업 단계·복원·상태/알림 전이와 모드별 시간 한도 합의. |
| F-C4-10 | `GET /v1/sessions/{id}/videos` ↔ `GET /v1/reference-video`, `plan` 시간표 | v5 포함(327–332,428–434) | 명세-코드 | D2:62, D3:140 ↔ A:559–561, M:235–250, N:1255–1272,1982–2018 | 미확인. 원본 영상은 UI 상태, 참고 영상은 메뉴 질의. S06 막대는 단계 수 중심. | 대응은 추정 | 제출 필수 | 3.3 정합 결정. 원본/추천의 저장 범위와 신뢰 가능한 예정 시각 필드를 합의. |
| F-C4-11 | `POST /v1/sessions/{id}/utterances` ↔ `/voice-intent`·`/questions`, `POST /v1/cooking-speech`, `SAFETY_REPORT` | v5 포함(358–372,614) | 명세-코드 | D2:78–87,103, D3:141,153, A:279–290,539–551 ↔ P:218–249, F:1318–1366, `cooking_voice.py:18–31`, `voice/cooking_speech_service.dart:25–44` | 미확인. 앱이 다음·이전·반복·사진을 분기. 서버 분류와 질문/음성 전송은 별도. 위험 분류는 no_action. | 분리 대응은 추정 | 제출 필수 | 3.3 안전 개별 결정. 구현 3경로와 실패 대체를 명세화하고 위험 신고 계약은 별도 확정. |
| F-C4-12 | `POST /v1/sessions/{id}/photos`, `PHOTO_CHECK_UNAVAILABLE`, `PhotoOutput.judgement/next_action` | v5 포함(374–397,426), 전체 자동 재계산은 v5 명시 제외(424,629) | 영역간 | D2:71–72,94–103, D3:121 ↔ SS:138–145, S:437–467, F:1370–1482, N:2192–2253 | 미확인. 상세 Agent 세션에서 화면은 촬영 경로를 열지만 서버가 거절. 지원 경로는 질문·재촬영·결과 확인. ADJUST·위험 보류 응답/화면 없음. | 미검증 | 제출 필수 | 3.3 안전 결정. 실행 모드별 지원 능력을 명시하고 사진 불가 시 직접 확인 경로와 단계 보정 범위 합의. |
| F-C4-13 | `POST /v1/sessions/{id}/finish`, `/final-photo`, `GET /v1/sessions` | 요약·이력 v5 포함(438–450), 완성 사진 미정 | 명세-코드·미구현 | D2:73–74, D3:122,134,144 ↔ A:359–405, P:195–207,355–382, F:554–571,1485–1514, N:1484–1506,2263–2316 | 미확인. finish는 Session. 목록 20건 기본 첫 페이지, 앱은 페이지 정보 미사용. 요약은 타이머·단계 수, 완성 사진 네트워크 저장 없음. | 미검증 | 제출 필수(요약), 제출 후(선택 사진) | 3.3 경계 결정. 서버 실제 시간·취향·가전·보정의 필드 및 재조리 기본값 합의. |
| F-C4-14 | `KEY_CONFLICT`, `VERSION_CONFLICT`, `SAFETY_MINIMUM_UNMET`, `error.details` | 기술상 필요(v5:614–618) | 명세-코드 | D2:118, D3:284–300 ↔ A:114–136,186–218, AC:95–106, P:300–302,376–401,487–508, M:367–378, F:235–249,1124–1131 | 미확인. 래퍼 일부는 상태만, 일부는 code만 보존. start/next/finish의 모든 409는 최신 상태 조회 후 반환하여 분기 이유가 사라질 수 있음. 최소 시간·직접 확인 오류는 전용 안내 없음. | 미검증 | 제출 필수 | 3.3 실패 계약 결정. 키/버전/상태/안전 분리를 유지하고 안전 미충족에는 서버 사유와 현재 단계 표시. |
| F-C4-15 | `backend/openapi.json`, `Complete`, `CreateSession`, `Session` | 기술상 필요(v5:616–618) | 영역간 | OA:8–3050,3366,3505,4368 ↔ A:279–290,423–425,524–535,619–624, S:58–62,82–96,291–296 | 미확인. 앱이 쓰는 guest·questions·voice-intent·text·추천 POST/GET·menu-plans 7경로가 빠지고 상세/안전 모델도 뒤처짐. | 생성 판 미검증 | 개발 재개 차단(계약) | 3.3 영역간 결정 후 승인 라우터에서 OpenAPI 갱신과 앱 계약 검증. |
| F-C4-16 | `POST /v1/recommendations`, `GET /v1/recommendations/{set_id}`, `POST /v1/menu-plans` | v5 포함(231–243,321,633) | 명세없음 | D3:116–144, R:35,41 ↔ A:529–535,619–624, M:265–280,299–335, F:376–455, N:810–813,1333–1365 | 미확인. 추천 세트/더보기와 별도 읽기 전용 웹 계획. D3 API-21 재료 매칭과 별개 계약. | R:35,41 현행 진술 | 제출 필수 | 3.3 제출 범위 결정. 추천 페이지와 비실행 미리보기의 키·한도·오류를 문서화. |

### B1~B5 관련 사실

- **B1 단계 카드.** v5:344–354, D2:62,69. `POST /sessions` → 상세 계획 → AC:66–74의 `tasks[].label ← cooking_tasks[].instruction` → start/event에서 AC:111–143의 current_actions → P:449–483 → F:1161–1168 → N:1577–1579. `planning_result.plan.ingredients`는 N:1095–1100에서 계획용으로 보이며 카드의 특정 단계에 결합되지 않는다. 완료 거절은 AC:95–106,167–187에서 반환한다. 선택지는 Planning 생산/Backend 투영 또는 Backend의 근거 데이터 결합이다. **추천**은 Planning이 근거를 유지하고 Backend가 같은 task ID로 구조화된 제목·설명·분량을 투영하는 안. READY·시작·다음·이어하기 및 결측 카드에서 동일 ID와 표시를 계약 테스트한 뒤 재개.
- **B2 D-001·D-002.** 수정 경계는 D2:101(결정표의 103과 다름), D3:176,234–259, D6:64 ↔ C4-02와 F:240–243,1221–1233, N:2199–2201·2243–2245의 사진 결과 측정 문구다. 사진 결과의 수동 직접 확인 의미도 검토 대상이다. `SAFETY_CONFIRMATION`은 N:198–203에서 기존 버튼 → P:335의 `safety_confirmed` → AC:180–185 확인·완료 → SS:193–200 저장. 미확인/최소 시간 전에는 거절(AC:95–99,180–181, `engine.py:203–208`). 테스트의 기존 측정 기대는 `agent_cooking_flow_test.dart:14–15,114–130`, `cooking_plan_api_test.dart:172–175,212`. **추천**은 결정표:37 순서와 기존 대화상자 재사용, 최소 시간 미충족 안내·단계 유지·확인 없이 완료 불가·정상 사진 단독 완료 불가를 검증. 실제 가라아게 정책 최소 시간 값과 WIP는 미검증. I:74–77은 이전 방식 로컬 검증.
- **B3 기준 인분.** D2:60은 목표 인분, D3:116·132에는 원본 인분 입력이 없다. S:58–70·F:925–934,995–1004에서 별도 원본 인분을 쓰고, 제한 미리보기는 시작 버튼이 비활성이다(N:1218–1237). I:15,57,74–75는 카탈로그 결측과 로컬 재계획 결과 진술이다. **추천**은 DB 근거 우선+결측 사용자 확인. 화면이 선택할 수 있는 값과 서버 1–20, 복수 메뉴·DB 결측, 기존 READY 재계획을 구분해 합격 기준 설정.
- **B4 메뉴 판정.** R:38–41,50–73이 메뉴명·자연어 메뉴 지정·완성 사진 세 건을 협의 대상으로 둔다. 현행은 이름 부분 검색, 문장 TEXT·503 폴백, 사진 Job에 메뉴명부터 받아 앱 재검색이다(C4-04·05). 이름 미등록은 별도 클릭으로 웹 계획, 사진 그룹 후보가 없을 때도 같은 미리보기를 제공한다(N:483–495,841–849,1333–1365). 문장에는 확인된 메뉴명으로 이어지는 계약이 없다. **추천**은 기존 TEXT에 필드 추가 또는 새 동기 API 중 전자, 사진은 기존 Job 확장. `allow_external=False`의 동일 메뉴 결정과 별도 사용자 선택 웹 미리보기 유지. 동일/유사 다른 메뉴, 문장 미등록, 재료 추천, 복합 사진, 불명확·재촬영, DB 장애, TEXT 비활성을 각각 검증. 실제 음식 사진은 I:86–87에서 미검증.
- **B5 로그인과 체험.** v5:131–141·D2:57은 동의·환경, 고정 Bearer/로그인 API 없음 제안은 D3:325(327은 멱등 키). #114:14–24와 N:283–310은 소셜 연결 준비 안내와 별도 체험 흐름을 확인시킨다. 서버 A:423–458·`guests.py:13–37` 발급 → G:35–40 Bearer 값 → 동의 저장·/me → 세션 호출. 웹은 sessionStorage(`prototype_surface_web.dart:35–59`), 네이티브는 동일 저장 콜백을 제공하지 않는다(`prototype_surface_native.dart:23–27`). **추천**은 체험 인증 유지 및 401 재진입·403 동의 흐름 계약화. 별도 로그인은 범위 결정으로 올리고 개발 재개 조건에서 제외. 로컬 체험 토큰 검증은 I:67–71.

## Verification

- T-C2의 라우터 차이·B1~B5와 앱 호출을 먼저 대조하고 앱 호출은 현재 라우터와, 화면 기대는 D2/D3와, 결과 키는 Pydantic 및 대표 생산자와 교차 확인했다. 사전 정규식 색인은 탐색에 사용했다.
- 기록상 로컬 웹·API 확인은 I:47–88에 있다. 이번 조사는 실행 없이 로컬 파일로 확인했다. 네트워크·DB·Git·실기기·배포·테스트 실행 및 WIP 접근은 없었다. 통합 기록의 조건을 기준 스냅숏 실측으로 확대하지 않았다(`final-integration-report.md:90–96`).

## Unfinished

- **미조사 목록.** 현재 dev 이미지와 플래그, 실제 통신·실기기 OS 권한·알림·Android 공유, WIP 중심온도 제거 범위, 사진 파일 포맷 및 장기 복원 세부, 선택형 Flutter 화면 전체 E2E, 모든 PR 판 참조와 전체 테스트 실제 성공 여부는 미검증. 동일 task ID의 실제 단계별 양 생산 여부와 가라아게 최소 시간 정책 값도 미검증.
- **다른 트랙에 넘길 영역간 의심.** T-C2에 단계 카드 projection, 사진 활성 버튼 대비 `PHOTO_CHECK_UNAVAILABLE`, 409 이유 손실과 OpenAPI 7경로 누락, 게스트 만료 복구, TEXT·사진 후보 소비 확인 요청. T-C1에 독립 instruction/분량의 근거와 안전 확인·최소 시간/사진 모드 경계. T-C3에 원본 인분 결측·복수 메뉴 매핑, T-C5에 #114/#134 이후 변경과 승인 플래그·배포 증거.

## Next

총괄이 B1의 task 필드와 생산자, B3의 원본 인분 우선순위, B4의 공통 메뉴 응답과 전환 순서를 결정표에 올리고 T-C2와 교차 확인한다. B2는 기존 결정의 생산자→소비자 전환 및 회귀 검증으로 진행하고, B5 로그인 범위는 별도 결정한다.
