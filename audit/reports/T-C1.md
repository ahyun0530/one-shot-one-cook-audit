> 워커: codex gpt-6.2-sol high (crew `audit-tc1-sol`, DONE). main 표본 검증: autogen.py:415 자동 생성 정책 min_elapsed_sec=0, safety_rules.json:7 육류 75℃·60초, engine.py:203–208 시간 게이트 — 모두 일치. 그 밖의 근거는 V 단계에서 교차 검증.

# T-C1 Agent 명세·코드 정합성 조사

- 조사 범위 — Cooking, Planning, Recognition, Recommendation, Agent 진입점과 경계 호출부 확인. Backend↔Agent 결정 주관은 T-C2.
- 기준 커밋 — origin/main 00583c3. 작업 명세 146–147행, audit/prs/144.md:7을 확인했다. SHA는 로컬 자료 표기 기준이다.
- 읽은 파일 — 감사 저장소 기준 경로. 검색으로 해당 파일의 키·필드만 확인한 파일도 포함한다.
  - audit/ — decisions.md, id-index-summary.md, id-index.csv, prep-notes.md, prs.tsv, 정합성_전수조사_작업명세.md
  - audit/prs/ — 129.md, 130.md, 134.md, 144.md
  - code/backend/agent/cooking/ — __init__.py, appliances.py, check_cli.py, check_flow.py, check_rules.py, check_schemas.py, checks.py, clock.py, dialogue.py, engine.py, events.py, graph.py, mock.py, nodes.py, openai_vision.py, schemas.py, service.py, state.py, validator.py, vision.py
  - code/backend/agent/ — entrypoints.py
  - code/backend/agent/planning/ — __init__.py, appliances.py, autogen.py, autogen_models.py, enrichment.py, graph.py, nodes.py, parallel.py, quantity.py, repository.py, runtime.py, safety_rules.json, scheduler.py, schemas.py, state.py, utensils.py, validator.py
  - code/backend/agent/recipes/ — README.md
  - code/backend/agent/recognition/ — __init__.py, app_planning.py, candidate_review.py, cli.py, dish.py, errors.py, external_recipe.py, graph.py, images.py, menu_flow.py, menu_plan.py, nodes.py, planning.py, quality.py, recommendation_nodes.py, recommendation_review.py, recommendation_schemas.py, retrieval.py, runtime.py, schemas.py, service.py, state.py, validator.py, video_link.py, vision.py
  - code/backend/agent/recommendation/ — __init__.py, constraints.py, engine.py, labels.py, name_policy.json, normalization.py, policy.json, safety_policy.json
  - code/backend/agent/tests/ — conftest.py, test_app_planning.py, test_appliance_engine.py, test_appliance_guidance.py, test_appliance_integration.py, test_appliance_playground.py, test_autogen.py, test_catalog_environment.py, test_cooking_appliance_safety.py, test_cooking_contract.py, test_cooking_dialogue.py, test_cooking_engine.py, test_cooking_generated_policy.py, test_cooking_openai_vision.py, test_cooking_playground.py, test_cooking_vision.py, test_development_budget.py, test_external_recipe.py, test_graph.py, test_menu_flow.py, test_parallel_cooking.py, test_phase3.py, test_phase3_playground.py, test_playground.py, test_quantity.py, test_recognition.py, test_recognition_contract.py, test_recognition_playground.py, test_recognition_quality.py, test_recognition_text_conditions.py, test_recommendation_adapter.py, test_recommendation_data_loader.py, test_recommendation_engine.py, test_recommendation_graph.py, test_recommendation_migration.py, test_recommendation_review_tools.py, test_reference_video_analysis.py, test_reference_video_search.py, test_repository_contract.py, test_review_candidates.py, test_scheduler.py, test_video_adapter.py, test_video_link.py
  - code/backend/app/api/ — main.py
  - code/backend/app/core/ — config.py
  - code/backend/app/repositories/ — catalog.py
  - code/backend/app/schemas/ — contracts.py, ingredient_recognition.py
  - code/backend/app/services/ — agent_cooking.py, detailed_planning.py, fixture_agent.py, photos.py, recommendations.py, sessions.py, text_recognition.py
  - code/backend/app/workers/ — jobs.py
  - code/backend/ — openapi.json
  - code/backend/playground/ — cooking_panel.py
  - code/backend/tests/ — test_agent_cooking.py
  - code/docs/contracts/ — agent-backend-handoff.md, cooking-event.schema.json, cooking-response.schema.json, cooking-session-contract.md, cooking-start.schema.json, generated-planning-cooking-draft.md, ingredient-recognition-contract.md, ingredient-recognition-input.schema.json, ingredient-recognition-output.schema.json, planning-backend-integration.md, planning-contract.schema.json, planning-input.schema.json
  - code/docs/evidence/agent-service/ — local-e2e-20261210.json, local-e2e-20261210.md
  - code/docs/evidence/cooking/ — generated-plan-replay.json
  - code/docs/evidence/integration/ — final-integration-report.md, pr129-130-integration.md
  - code/docs/evidence/recognition/final/ — recognition-integration-contract.md
  - code/frontend/lib/prototype/ — prototype_flow.dart
  - sources/10_plan/ — 기획_V5_원샷원쿡_(최종본).md
  - sources/20_spec/ — AGENT_-_Contract.md, API_-_Contract.md, D1_요구사항_명세서(최종_확정_개발본).md, D2_화면_설계서(D1_v4·D3_v1_1_반영_완료).md, D5_Agent_기능_명세.md, D6_테스트_검증_명세서_v0_3.md
  - sources/50_team_delivery/recognition_안지성/ — recognition-integration-contract.md
  - sources/50_team_delivery/servings_김주원/ — 인분조절_규칙_팀장전달.md
  - sources/ — README.md
- 판 기준 — sources/README.md:24–36의 v5(12/10), D1 v4, D2 최신, D3 API v1.1 및 미승인 AGENT v1.1, D5 v2.3, D6 v0.3. Recognition 연동안은 36e62ef 기준이며 팀 전달 사본과 00583c3의 증거 디렉터리 사본이 줄바꿈 정규화 후 동일하다. 참조자 진술은 작업 명세 128행에 기록된 Backend의 D5 v2.3 참조에 한정한다. 개별 구현의 출처는 PR 진술 또는 추정으로 표시한다.
- 표기 — V5/D1/D2/D3/D5/D6는 sources/10_plan·20_spec의 위 판. RC는 code/docs/evidence/recognition/final/recognition-integration-contract.md. 아래 코드 표의 A/는 code/backend/agent/, B/는 code/backend/app/, C/는 code/docs/contracts/를 뜻한다. 동작은 정적 확인이며, 로컬 실행 이력이 있는 곳은 기존 보고서로 표시한다.

## Purpose

12/11 개발 재개 판단에 필요한 Agent 입력·출력과 B1~B4 근거를 묶었다. 안전 변경은 이미 채택된 D-001·D-002의 영향만 대조했다.

## Status

| 대상 | 상태 | 정적 확인 요약 |
|---|---|---|
| Planning 입력·출력 / run_plan, run_plan_detailed | 불일치 | C0는 명시적으로 거절하고 실제 상세 호출은 planning-3.0. JSON Schema와 모델의 CookingTask 필수 필드는 일치하지만 guide_mode 및 D5 C1 출력 형태가 어긋난다. |
| Cooking start/event/response, 단계와 안전 | 불일치 | 시작 입력의 상위 필드·필수값 및 응답 제안 구조는 대조 범위에서 일치. 단계 표시, 결정 반영, 측정 필드를 누락한 이벤트·응답 Schema가 다르다. |
| Cooking 사진 / run_photo_check, resume_photo_check | 불일치 | 레거시 진입점은 fixture 재수출. 새 Cooking 도메인의 선택형 사진 경로는 구현돼 있으나 현재 Agent 세션의 HTTP 경계는 사진을 거절한다. |
| 식재료 사진 / ingredient-recognition/v1 | 일치 | 저장소 키 입력과 필수값·선택값, 공유 Pydantic 출력, Worker 검증 일치. 모델의 상태 조합 검사는 JSON Schema 외 검증이다. 입력: A/recognition/schemas.py:6–21, C/ingredient-recognition-input.schema.json:2–52. 출력: B/schemas/ingredient_recognition.py:38–61, C/ingredient-recognition-output.schema.json:80–127, A/recognition/service.py:11–43, B/workers/jobs.py:46–59. |
| Recognition 메뉴명·자연어 지정·완성 음식 사진 | 불일치 | 공통 함수의 DB-only 분기 구현. 기존 앱 경로 세 건은 연결되지 않았으며 알레르기 제한 분기 차이도 있다. |
| Recognition 영상 공유 및 웹 레시피 미리보기 | 불일치 / 일치 | YouTube 경로 연결은 RC와 일치. D5 링크 원본 분석 출력의 일부가 공유 API 결과에 없다. 웹 미리보기는 C1 범위에서 별도 Agent 진입점·검증·실행 불가 계약 일치(RC:77–85, A/entrypoints.py:65–68, B/workers/jobs.py:109–114). |
| Recommendation / recommendation/v1 | 불일치 | 선택 방식, 제약, 순위, 첫 5개·더 보기 경로는 확인. D5가 설명한 기본 벡터 검색과 실제 선택적 벡터 검색이 다르다. |
| 조리 중 전체 일정 자동 재계산 / B5 로그인 | 비적용 | V5:627–635, D5:786–796의 재계산 제외 유지 권고. B5는 이 트랙 범위 밖이다. |
| 별도 모듈 전수조사 및 배포 | 미조사 | 하단 목록 참조. |

## Decisions and why

D-001·D-002 외 새 결정을 내리지 않았다. 영향은 제출·재개 관점의 추천이다. 아래 표의 현재 동작은 직접 읽은 파일에서 확인한 경로다.

| ID | 대상 | 범위 분류 | 유형 | 근거 A·B | 현재 동작 | 참조 판 | 영향 | 추천안 |
|---|---|---|---|---|---|---|---|---|
| F-T-C1-01 | plan.cooking_tasks[].{label,instruction}, Session.tasks[].label, 단계별 재료량 | v5 포함(344–353), 필드명 기술상 필요 | 영역간 | D1:46,56, D5:627,740–760 / A/planning/schemas.py:115–132,168–182, A/planning/autogen.py:245–257, A/cooking/engine.py:251, B/services/agent_cooking.py:66–73,122–127, code/frontend/lib/prototype/prototype_flow.dart:1161–1168 | 자동 계획의 label은 작업 분류값이며 instruction에 환산량을 붙인다. 계산된 재료는 계획 전체에도 들어간다. 세션 label은 instruction 복사본이고 별도 제목·단계별 구조화 분량 필드는 없다. | #134 채택 범위는 통합 보고서 9행. 팀원의 표시 계약 참조 판은 unverified. | 개발 재개 차단(B1) | §3.3 영역간·필드 결정. Agent가 검증된 제목·안내·단계별 분량을 제공하고 Backend가 호환 필드를 보존해 전달하는 안을 우선 비교한다. |
| F-T-C1-02 | CORE_MEASUREMENT_REQUIRED, CORE_TEMPERATURE, SAFETY_CONFIRMATION | v5 포함(374–397,611–614), 측정 제거 결정 | 명세-코드 | decisions.md:10,43–46, API Contract:176,246–249, D6:64 / A/planning/autogen.py:301–314,412–418,464–476, A/cooking/schemas.py:28–61,76,164, A/cooking/validator.py:65–89,166–168,194–202, A/cooking/engine.py:185–196, B/services/agent_cooking.py:172–184 | 생성 단계가 온도계를 도구로 요구한다. Backend는 측정만 특별 처리하고 그 외 필수 안전은 safety_confirmed를 사용한다. 가라아게 측정 성공까지의 기존 로컬 실행 기록은 통합 결과 57–63행. | #130 채택은 #134:19–23 및 통합 결과 9–11행. | 개발 재개 차단(B2) | §3.3 기록된 결정. 생성·정적 검증·상태 해시·확인 계약·소비자·회귀 테스트를 함께 바꾸는 D-001·D-002 반영 대상으로 올린다. |
| F-T-C1-03 | min_elapsed_sec, SAFETY_MINIMUM_UNMET | 기술상 필요(V5:349–354,397) | 명세-코드 | decisions.md:43–46, C/cooking-session-contract.md:75–79,96 / A/planning/autogen.py:304–313,412–418, A/cooking/validator.py:85–89,194–202, A/cooking/engine.py:203–210 | 자동 계획 전 단계에 값 0. 서버 시간 비교는 실행되지만 양의 최소 시간으로 차단하지 않는다. 60초는 duration_sec 및 별도 측정 유지값이다. | #134:22의 폐기 기록은 #129 측정 오류명. 같은 코드명이 현재 Engine의 시간 게이트에 쓰이는 것은 직접 확인. | 개발 재개 차단(B2) | §3.3 안전 항목 개별 확인. D-002 반영 전에 승인된 기준값·기산 단계·기산 이벤트를 계약에 명시하고 가짜 Clock으로 경계 테스트한다. |
| F-T-C1-04 | event.payload.measurement, proposed_state.tasks[].checks[].measurement | 기술상 필요(V5:397,613–614) | 명세-코드 | C/cooking-event.schema.json:1214–1324,1826–1936, C/cooking-response.schema.json:1055–1165 / A/cooking/schemas.py:66–76,155–164, A/cooking/service.py:22–25, C/cooking-session-contract.md:219–221 | 모델은 필드를 받거나 출력한다. 두 저장 Schema의 해당 object는 extra 금지이며 필드가 없다. strict Schema로 검증하면 측정 필드가 있는 이벤트와 상태·응답에 차이가 난다. 파서 실행은 unverified. | 추정: #130/#134 모델 변경 후 내보내기 누락. 해당 파일은 #130:82–111, #134:82–121 목록에 없다. | 제출 필수 | §3.3 경계 결정. D-001 반영 모델을 바탕으로 기계 계약 재생성 및 대표 요청·응답 검증. 구 스냅샷 호환은 별도 명시. |
| F-T-C1-05 | guide_mode, base_servings, POST /v1/sessions | 기술상 필요(V5:267–293) | 명세-코드 | C/planning-input.schema.json:63–75,112–136, code/backend/openapi.json:71–77,3505 이후 CreateSession / A/planning/schemas.py:15–28, B/schemas/contracts.py:36–41,58–70,265–266, B/api/main.py:255, B/services/detailed_planning.py:20–44 | Planning JSON은 guide_mode를 reference/null로 제한하지만 호출 모델은 detailed를 받는다. 내부 Agent는 선택 ID의 양의 유한 Decimal을, HTTP는 상세 자동 생성 요청의 선택 ID별 정수 1–20을 받는다. OpenAPI 세션 생성은 구 CreateSession을 참조한다. | base_servings 채택 #129→#134:24–25. 구 Schema 판 사용은 추정. | 제출 필수(B3 경계) | §3.3 두 경계 타입을 따로 명시하고 실제 전달되는 detailed 및 기준 인분 제약을 기계 계약에 반영한다. |
| F-T-C1-06 | base_servings, BASE_SERVINGS_UNKNOWN, BASE_SERVINGS_MISMATCH, 계산 표시 규칙 | v5 포함(267–293) | 명세-코드 | D5:335–363, 팀 전달 인분 조절 규칙:22–42 / A/planning/autogen.py:195–223,318–322, A/planning/nodes.py:86–89,98–151, A/planning/quantity.py:70–106 | 자동 생성은 원본→사용자→결측 순. 결측이면 원본량 유지·LIMITED(다른 치명 오류면 BLOCKED). 검수 경로는 DB와 검수 인분 비교, 검수 분량 이용. 팀 전달의 포장 인분 문구·고정 배치 등은 공통 scale_ingredient 적용 경로에서 확인되지 않았다. | #129 사용자 입력 채택. 팀 전달 수치·규칙의 병합은 unverified. | 개발 재개 차단(B3), 표시 정책 제출 후 후보 | §3.3 데이터·표시 계약 결정. 검수된 원본을 우선하며 결측 사용자 입력을 유지하는 안, 이후 데이터 보강을 비교한다. 매핑 확인 전 팀 전달 일괄 병합은 보류 권고. |
| F-T-C1-07 | GET /v1/catalog/recipes?q=, run_menu_request(TEXT) | v5 포함(175–185,221–229,634) | 영역간 | RC:17–25,38,50–60 / B/api/main.py:505–521, B/repositories/catalog.py:53–68, A/recognition/menu_flow.py:36–38,93–99,119–137, code/frontend/lib/prototype/prototype_flow.dart:350–374 | 앱의 짧은 메뉴명은 카탈로그 부분 일치 결과를 받아 같은 메뉴 판정 결과를 소비하지 않는다. | RC 36e62ef 제안. 현재 경로가 이 제안을 따랐다는 근거 없음. | 개발 재개 차단(B4) | §3.3 영역간 결정. 기존 text API의 응답을 확장해 같은 메뉴 판정을 공통 적용하는 안을 우선 비교한다. |
| F-T-C1-08 | POST /v1/recognitions/text, TextRecognitionResult.{decision,menu} | v5 포함(175–185,221–229) | 영역간 | RC:39,50–60 / B/services/text_recognition.py:20–62, B/schemas/contracts.py:115–124, A/entrypoints.py:41–51 | 현 Backend는 TEXT 상세 인식의 후보를 변환한다. 메뉴명·decision이 없고 결과 없음은 NO_MATCH다. 등록 별칭으로 확정된 메뉴·웹 작업으로 넘길 이름을 공통 출력으로 전달하지 않는다. | #129→#134:24. RC는 후속 협의안. | 개발 재개 차단(B4) | §3.3 협의. 기존 필드를 보존하는 확장과 새 API를 비교한다. 미등록·일반 추천·조회 실패를 별개로 검증한다. |
| F-T-C1-09 | POST /v1/menu-recognitions kind=dish_photo, recipe_ids, candidates, lookup_basis | v5 포함(167–173,221–229) | 영역간 | D5:210–231, RC:40,62–75 / B/workers/jobs.py:62–83, B/schemas/contracts.py:126–138, A/recognition/menu_flow.py:75–86,106–118, code/frontend/lib/prototype/prototype_flow.dart:762–774,815–837 | Worker는 요리명과 재촬영 정보를 주고 recipe_ids는 빈 값이다. 앱이 이름을 나눠 다시 카탈로그를 검색한다. 공통 Agent에는 복합 메뉴 분기가 있다. | RC 36e62ef 협의안. | 개발 재개 차단(B4) | §3.3 영역간 결정. 기존 Celery에서 DB-only 판정을 호출하는 안 검토. 링크 전용으로 정의된 후보 필드의 사진 확장과 실패 분기를 먼저 합의한다. |
| F-T-C1-10 | menu-request/v1 decision_reason=CONDITIONS_FILTERED_DB_MENU | 기술상 필요(V5:185,235) | 명세-코드 | RC:93–97 / A/recognition/nodes.py:30–51,100–109,180–192, A/recognition/menu_flow.py:50–57,88–105 | 알레르기 불확실 후보만 있어 상세 인식이 LIMITED + ALLERGY_CHECK_REQUIRED이면, 공통 함수는 menu=null 및 RECOGNITION_ISSUES로 일찍 반환한다. 계약이 별도 표기한 CONDITIONS_FILTERED_DB_MENU에는 도달하지 않는다. 웹 미실행과 하위 인식 경고 보존은 확인. 이 입력 실행은 unverified. | 36e62ef 문서와 00583c3 정적 차이. | 제출 필수(B4 분기 계약) | §3.3 안전·필드 결정. 기존 알레르기 경고와 웹 차단을 유지하면서 밖으로 드러낼 reason/menu를 확정하고 회귀 확인한다. |
| F-T-C1-11 | run_plan, run_photo_check, resume_photo_check, task_drafts, PHOTO_CHECK_UNAVAILABLE | v5 포함(374–397,613–614) | 미구현 / 명세-코드 | AGENT Contract:20–29,41–50, D5:694–709,731–771,800–824 / A/entrypoints.py:7–9,71–96, A/cooking/check_flow.py:94–118,229–243, B/services/detailed_planning.py:41–48, B/services/sessions.py:138–141,196–198, B/workers/jobs.py:204–212 | 진입점의 C0 Planning은 변환을 거절한다. 운영 코드에 상세 경로가 있고 task_drafts는 빈 배열이다. 레거시 사진·resume은 fixture이며 상세 Agent 세션의 HTTP 사진·이벤트는 제한된다. 내부 선택형 사진 구현은 존재한다. | 모노레포 planning-backend-integration.md:15–26의 C0 거절은 일치, agent-backend-handoff.md:104의 상세 연결 미구현 문구는 현재 일부 지난 상태. D5가 참조된 사실과 이 구현의 구현 판은 별개. | 제출 필수 후보(대표 흐름) | §3.3 미구현 범위와 정식 C0/C1 분리 결정. fixture 결과와 실제 사진·재개 검증을 구분한다. |
| F-T-C1-12 | recommendation/v1, semantic_query, video-link-recognition/v1 | v5 포함(188–202,231–255) | 명세-코드 | D5:17,171–202,245–263,318–331 / A/recognition/retrieval.py:70–90, A/recognition/recommendation_nodes.py:37–68, A/recognition/video_link.py:48–95, B/services/recommendations.py:15,110–131 | 추천은 DB 후보와 결정론적 랭킹, 벡터는 semantic_query 있을 때. 링크는 동영상 정체성과 DB 후보 및 차이 안내를 반환하고 D5가 나열한 구조화 원본 재료·단계·시간/설정이 이 응답에서 확인되지 않는다. | 추정: 이후 서비스 경로가 우선. YouTube 방식 채택은 #134:23. | 제출 후 후보 | §3.3. V5와 최신 경계 계약으로 지원 범위를 정의하고, 벡터·원본 분석 필드의 제출 필요 여부를 결정한다. |

### B1 — 조리 단계 표시

- 근거는 V5:344–354, D1:46,56, D2:62,69, D5:627,740–760. 계획 모델 필수 필드가 label과 instruction으로 일치하는 것은 C/planning-contract.schema.json:572–578 및 A/planning/schemas.py:115–132에서 확인했다. 현재 label은 자동 계획 작업 분류, Session.label은 사람이 읽는 지시문이다. plan.ingredients 및 recipe_analysis[].tasks[task_id].ingredient_keys에 필요한 원재료 근거가 있지만 자동 생성은 아직 사용량을 instruction 문자열에 붙인다.
- 경로는 Planning 생성·정적 검증 → 전체 planning_result와 Task 투영 저장 → Session.tasks 및 current_actions → Flutter. READY라도 Agent dry-run 거절 또는 플래그가 꺼지면 시작 불가(B/services/agent_cooking.py:48–74, B/services/detailed_planning.py:63–67). 상세 계획의 실제 DB 저장·재조회 계약은 T-C2/C3에서 확인한다.
- 안 A는 Agent가 title, instruction, ingredient_amounts를 단계에 일관되게 제공하고 Backend가 기존 label과 함께 보존·노출하는 것. 안 B는 Backend가 이미 있는 계산 행과 task 참조를 결합해 표시 모델을 제공하는 것. 검수 레시피와 자동 생성 모두에 같은 계약을 적용할 수 있는지 확인한 뒤 A를 우선 추천한다. 재개 기준은 단계별 제목·상세·분량 매핑, 양 없는 단계의 표현, 구 계획 표시·재조회, 같은 재료를 여러 단계에서 쓸 때 중복 표시 여부를 합의하고 세 화면(계획·조리·이어하기)에서 검증하는 것이다.

### B2 — D-001·D-002 영향

- 가라아게 자동 생성 경로는 원본 가열 작업 뒤에 안전 확인을 두고 서빙을 막는다. 해당 경로의 기존 값은 sqlite/로컬 HTTP 기록의 레시피 ID와 측정 시나리오(code/docs/evidence/agent-service/local-e2e-20261210.json:191–201 및 .md:9–15), A/planning/safety_rules.json:7 및 autogen.py:301–314로 대조했다. 육류 데이터의 75℃·60초는 현재 정책 값이다. 모든 자동 생성 TaskPolicy.min_elapsed_sec는 0이다. 양의 서버 최소 시간은 이 경로에 적용돼 있지 않으며 duration_sec=60으로 대체되지 않는다. 검수 경로는 레시피의 정책 값을 받는다(A/cooking/validator.py:107–119). 저장소 공용 검수 레시피는 README:3–6 및 해당 목록에서 미확보이며, 다른 환경 데이터는 unverified.
- 직접 영향은 Planning의 위험 판정·안전 단계 ID·온도계 도구·정책 생성·검증(autogen.py:301–314,412–418,464–476, safety_rules.json:6–10), 병행 일정 도구 점유·안전 확인 우선순위(parallel.py:81–97,155–160), Cooking 정책 재구성·해시·상태 검증(validator.py:65–89,158–171,174–202), EventPayload/TaskPolicy/TaskCheck(schemas.py:28–76,155–164), Engine 확인·완료(engine.py:185–210), Playground(cooking_panel.py:112–121) 및 위 표의 JSON Schema다. Recommendation의 minimum_core_use는 필수 재료 사용량 정책이고 측정 규칙이 아니다(추천 engine.py:262–284, policy.json:11–12).
- HYGIENE_CONFIRMED → SAFETY_REQUIRED → Backend SAFETY_CONFIRMATION가 기존 사용자 확인 경로다. Backend는 해당 확인 누락을 422로 보내며 Engine은 user_confirmed 및 진행 상태를 확인한다. 최소 시간 위반은 Engine 완료에서 SAFETY_MINIMUM_UNMET이며, 상태 재검증도 같은 시간 조건을 사용한다. 현재 발생 조건이 양의 정책값이라는 점과 #129의 동일 문자열 측정 오류명은 구분한다.
- 결정된 교체 경로를 진행하되, 시간 기준은 검수된 값과 기산 이벤트를 별도로 확정한다. 60초 측정 유지값을 서버 경과 시간으로 자동 전용할 근거는 확인하지 못했다. 안전 확인 없음, 확인했지만 최소 시간 전, 시각 변조, 시간 경과 후 확인, 사진만 제출, 서빙 의존성, 기존 계획·세션 재개를 회귀 사례로 제안한다. 기존 테스트는 측정 필수·값 부족·탬퍼링을 적어 둔다(A/tests/test_cooking_generated_policy.py:53–113, B/../tests/test_agent_cooking.py:54–87,117–148). 실제 대응 알림·저장은 T-C2, Flutter 표시·구 UI는 T-C4.

### B3 — 기준 인분

- 목표 servings는 1–4. 원본 기준은 Planning의 원본 데이터, 결측이면 생성 요청의 base_servings[recipe_id]에서 읽으며 provenance는 SOURCE / USER_CONFIRMED / UNKNOWN이다. 충돌하면 SOURCE_SERVINGS_PRIORITY 안내, 결측이면 BASE_SERVINGS_UNKNOWN과 원본 분량 보존. 계산은 scale_ingredient에서 target/base 적용 및 정성량 원문 유지. 검수 DB 경로는 BASE_SERVINGS_MISMATCH도 별도 기록한다. Agent가 계산 생산자, Backend가 요청·저장 경계, Flutter가 재입력·표시 소비자다.
- 카탈로그 1,676건 중 1건만 기준 인분을 담았다는 수치는 당시 로컬/통합 보고서 기록이다(통합 결과:15,57–60, 로컬 E2E 메모:15). 팀 전달 문서는 2,700건 규모를 기록하며 실제 파일 목록은 설명 문서와 일부 다르다(작업 명세:114–116, 팀 전달 안내:3–10). 현재 DB의 결측 수, 2,700건 조인 키의 유일성 및 실제 반영 여부는 unverified.
- DB 채움만, 사용자 입력만, 둘 다가 선택지다. 필드와 검수 기준을 합의한 뒤 검수 원본 우선 + 결측 사용자 입력을 추천한다. 재개 시험은 기준 누락→LIMITED·원본량, 유효한 입력→환산·재계획, 원본과 입력 충돌→원본 유지, 타 recipe_id 및 범위 밖 입력의 거절, READY와 시작 가능의 구분이다.

### B4 — 메뉴 판정 연동

- 메뉴명은 카탈로그 부분 일치, 자연어는 상세 TEXT 후 Backend의 기존 shape, 완성 사진은 Vision 요리명 후 앱의 재검색. Agent 공통 엔진은 exact/alias 판정(title_order 첫 요소 ≤1)과 복합 사진 DB 후보를 제공하며 allow_external=False로 웹 호출을 건너뛴다(A/recognition/menu_flow.py:36–38,60–70,75–137, menu_plan.py:20–40). 카탈로그 오류는 NO_MATCH와 구분한다. 계약 안은 협의·필수이며 개발 승인 전 상태다(RC:9–13,38–40).
- 안 A는 기존 동기 text API 유지 및 decision/menu 추가, 음식 사진 Worker는 같은 Celery 작업에서 결과 확장. 안 B는 새 동기 API. 기존 호출자와 추천 동작을 보존하기 쉬운 A를 추천한다. DB_MATCH 및 COMPONENT_DISHES는 사용자 레시피 선택 뒤 계획, 미등록 단일 메뉴(NO_FALLBACK / EXTERNAL_SEARCH_DISABLED)는 별도 /v1/menu-plans, 조건 탈락·알레르기·재촬영·DB 장애는 각각 안내하며 자동 웹 제안을 억제한다. F-T-C1-10의 제한 분기 매핑은 승인 전에 계약·테스트로 명확히 한다.
- 합격은 정확명·별칭, 부분 일치만 있는 메뉴, 자연어에서 인식된 미등록 메뉴, 조건 및 알레르기 탈락, 추천 기존 Shape, 단일·복합·흐린 음식 사진, DB 장애, 웹 실행 횟수 0을 포함한다. 내부 테스트 소스는 A/tests/test_menu_flow.py:87–107,122–147. 모바일 및 current dev는 unverified.

### B5 — 로그인

해당 없음. 작업 명세:174의 범위 판단은 Agent 계약 밖이다.

### #129·#130 잔여분

- #129는 Backend·Flutter 중심 변경이며 Agent 경로 직접 변경은 파일 목록에서 확인되지 않았다(#129:81–107). #130의 Agent 변경 7개는 #134:84–90에 모두 있다. #134는 825fb0f로 MERGED(#134:4–8). #129·#130은 로컬 PR 자료에서 OPEN(#129·#130:4–7). #134의 채택·제거 범위는 통합 결과:7–33에서 확인된다. #129의 generated_cooking.py·link_recognition.py는 폐기된 대안이며, #130의 조리·영상 경로와 #129의 문장·인분은 현재 파일에서 확인했다.
- #129 파일 목록의 generated-planning-cooking-draft.md는 #134 변경 목록에 없으며 현존 문서에는 구 초안의 측정·역할 설명이 남아 있다(C/generated-planning-cooking-draft.md:3–10,24–37). checked-in Cooking event/response Schema도 #130·#134 목록에 없다. 두 PR의 브랜치 SHA 조상 여부, 파일별 patch 동등성, 후속 main 전체 diff 및 현 원격 OPEN 상태는 unverified. 문서상의 병합 권고와 이 확인을 합쳐 PR 종료를 결정해야 한다.

## Verification

- 지정 snapshot의 문서·Python 소스·기계 Schema·PR 파일 목록을 읽었으며, JSON은 파싱해 루트 및 관련 정의의 필수/허용 키를 확인했다. 실측·로컬 실행·회귀 통과 수치는 기존 통합 보고서의 기록이다. 해당 구현을 직접 실행하지 않았다.
- 추가 안전 영향 위치는 코드와 테스트에 매칭했고, 풀컬렉션 검색 결과는 근거 원문을 다시 열어 확인했다. 구 Notion 판 원문·실제 배포 SHA·플래그·DB 및 최신 네트워크 상태는 unverified.

## Unfinished

### 미조사 목록

- Agent 하위 appliance_guides, appliance_rules, reference_video, review, recipes의 전수 계약, 모든 모델·enum·runtime provider별 동작, 전체 공용 모듈과 재시작 영속 데이터 검증은 unverified. D5의 package_photo는 706행에서 계약 확장 후 제안으로 표기되어 신규 지원은 미확인이다.
- 검수 레시피가 다른 실제 환경에 있는지, 현재 가라아게 검수 정책과 값, DB 인분 자료의 실제 ID 교집합·검수 여부, 현재 배포 플래그·실폰·카레+가라아게 병행 E2E 및 구 스냅샷 마이그레이션은 unverified.
- 체크인 JSON Schema의 모든 하위 정의·외부 소비자 전수 검증, PR 브랜치 SHA·patch 비교 및 실제 원격 상태는 unverified.

### 다른 트랙에 넘길 영역간 의심

- T-C2 — B1의 Session.label 투영과 화면 소비, B2의 안전·시간 오류 및 이벤트의 원자 적용, B3 HTTP base_servings/guide_mode와 stale OpenAPI, B4 text와 dish Worker의 필드·플래그·실패 매핑, Agent 세션 사진 422 및 C0 fixture·실제 C1의 경계. Recommendation 라우터와 Scope는 현 OpenAPI에 반영됐는지 함께 확인.
- T-C3 — 원본 기준 인분과 사용자 입력 provenance의 저장·재조회, 1,676/2,700 데이터 간 recipe_id/recipe_key 매핑 및 검수.
- T-C4 — 짧은 제목·분리 재료량 표시, 안전 확인과 이전 측정 UI 교체, 음식 사진의 분리 검색 제거, 메뉴명 입력/자연어 입력/웹 제안 상태의 연결.
- T-C5/V — #129·#130 조상·후속 변경의 확증, D3·D5·D6·기계 계약 판 재현, 로컬과 dev 검증 범위 표기.

## Next

D-002 반영 의사결정의 첫 단계로, 가라아게의 현재 생성 정책 값 0과 종전 측정 유지값 60의 차이를 결정표에 반영하고 사용자 확인과 함께 적용할 서버 최소 시간의 값과 기산 이벤트를 담당자가 확인하도록 전달한다.
