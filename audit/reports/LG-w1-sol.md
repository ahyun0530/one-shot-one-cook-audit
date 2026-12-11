# LangGraph 설계 설명서 v1.1 코드 대조

## Purpose

LG는 `repos/one-shot-one-cook-audit/sources/50_team_delivery/agent_graph_안지성/LangGraph_설계_설명서_v1.1.md`다. 아래 `LG:번호`는 이 문서의 줄이고, `code/`는 같은 감사 저장소의 기준 체크아웃이다. 코드에서 확인된 연결과 설계상 동선을 비교했다.

## Status

### 1. 그래프 구조와 호출 주체

**독립 StateGraph 3개, 총 등록 노드 45개(13+12+20).** 각 그래프는 자체 State로 컴파일하고 각각 stream한다. 상위 StateGraph, 등록된 서브그래프, 그래프 간 edge는 조사 범위에 없다. 추천은 Recognition의 분기이며 `recommendation/`은 정책 모듈이다. 개발용 Cooking Mock은 같은 규칙을 호출하는 별도 실행기다. 근거는 아래 각 정의와 `code/backend/agent/recognition/recommendation_nodes.py:1`, `code/backend/agent/cooking/service.py:8–25`.

**Recognition (13)** — `code/backend/agent/recognition/graph.py:14–51,59–73`, State `code/backend/agent/recognition/state.py:4–25`.

- 전체 등록명: `validate_input, inspect_text, exact_lookup, retrieve_candidates, inspect_image, validate_vision, validate_candidates, finalize, recommendation_prepare, recommendation_retrieve, recommendation_rank, recommendation_review, recommendation_finalize`.
- START → `validate_input`. `validate_input`의 익명 함수: MENU_ID → `exact_lookup`, TEXT → `inspect_text`, IMAGE → `inspect_image`, INGREDIENTS/RECOMMEND → `recommendation_prepare` (40).
- `inspect_text`의 `lambda s:s['route']` → `validate_candidates`(제목 검색/정확 일치/제목 조건 필터), `exact_lookup`(해당 검색 인터페이스 없는 repository에서 명시 메뉴), `retrieve_candidates`(일부 repository 제목 검색 실패), `recommendation_prepare`(유효 쉼표 목록/근거 있는 재료 의도), `finalize`(범위 밖/모호/입력 또는 모델 오류/자연어 일반 추천에 추가 정보 필요). `code/backend/agent/recognition/nodes.py:54–121`.
- `exact_lookup`의 route → `validate_candidates`(ID 또는 제목 일치) / `retrieve_candidates`(정확 제목 실패). `code/backend/agent/recognition/nodes.py:128–155`. `recommendation_prepare`의 route → `recommendation_finalize`(범위 밖이나 추가 입력) / `recommendation_retrieve`(진행 가능). `code/backend/agent/recognition/recommendation_nodes.py:8–46`.
- 고정 edge: `inspect_image → validate_vision → finalize → END`, `retrieve_candidates → validate_candidates → finalize`, `recommendation_retrieve → recommendation_rank → recommendation_review → recommendation_finalize → END`. `exact_lookup`/텍스트 또한 `validate_candidates`로 직접 갈 수 있다.
- Backend: `text_recognition._run`과 `recommendations.execute` → `run_menu_recognition_detailed`(각각 TEXT/RECOMMEND). `workers.jobs.recognize_link` → `run_video_link_recognition` → `video_link.db_lookup`의 TEXT 호출 → 같은 detailed entrypoint. Worker의 `recognize_ingredients` → `run_ingredient_recognition`(그래프 밖), `recognize_dish` → `recognition.dish.recognize_dish` 직접(그래프 밖), 나머지 분기 → 설정 모듈 `run_menu_recognition`(기본 fixture). `code/backend/app/services/text_recognition.py:50–62`, `code/backend/app/services/recommendations.py:109–119`, `code/backend/app/workers/jobs.py:46–106,169–187`, `code/backend/app/core/config.py:8`, `code/backend/agent/entrypoints.py:8,35–57`, `code/backend/agent/recognition/video_link.py:31–45,85–94`.

**Planning (12)** — `code/backend/agent/planning/graph.py:15,36–69,72–91`, State `code/backend/agent/planning/state.py:5–31`.

- 전체 등록명: `load_context, resolve_recipes, customize_recipes, prepare_tools, adapt_appliances, build_cooking_plan, validate_plan, limited, blocked, structure_recipe, gather_evidence, generate_plan`.
- START → `load_context`; 익명 함수에서 `input_valid`이면 `resolve_recipes`, 아니면 `blocked` (51–53).
- `resolve_recipes`의 `route_recipes(s,runtime)`: 자동 생성 요청·원본 존재·error/system 없음 → `generate_plan`; 그 외 검수 데이터 완비 → `customize_recipes`; 그 외 LLM 런타임·원본 존재·error/system 없음 → `structure_recipe`; 나머지 → `limited`. `code/backend/agent/planning/enrichment.py:12–21`.
- `structure_recipe`의 익명 함수: `extraction_usable` → `customize_recipes`, 아니면 `limited` (57–58). `customize_recipes → prepare_tools → adapt_appliances` (59–61). `adapt_appliances`의 `needs_evidence`: web 런타임·가전 사양·미검증 설정이 있으면 `gather_evidence`, 아니면 `build_cooking_plan`; `gather_evidence → build_cooking_plan`. `code/backend/agent/planning/graph.py:62–65`, `code/backend/agent/planning/enrichment.py:92–94`.
- `generate_plan, build_cooking_plan, limited, blocked → validate_plan → END` (56,65–68). READY/LIMITED/BLOCKED는 최종 반환값이며 상태별 후속 edge가 없다.
- Backend: `workers.jobs.process` → `detailed_planning.run` → `run_plan_detailed`(live); 샘플 분기 → `planning_preview.run` → 동일 entrypoint(fixture); menu_plan 분기 → `workers.jobs.menu_plan_preview` → `run_menu_plan_preview` → `app_planning.menu_plan_preview` → `menu_plan.plan_menu` → `run_plan_detailed`. Reference 가이드는 `reference_plan`에서 원본 단계로 응답한다. C0 기본 분기는 구성 모듈의 `run_plan`; `agent.entrypoints`의 동명 entrypoint를 지정하더라도 변환 단계에서 예외를 낸다. `run_selected_menu_planning`은 별도 호출 가능한 버전 고정 helper이며 조사한 Backend에서 호출하는 곳은 확인되지 않았다. `code/backend/app/workers/jobs.py:109–138,153–154,169–197`, `code/backend/app/services/detailed_planning.py:8–44`, `code/backend/app/services/planning_preview.py:8–16`, `code/backend/agent/entrypoints.py:60–96`, `code/backend/agent/recognition/app_planning.py:51–56`, `code/backend/agent/recognition/menu_plan.py:49–64`.

**Cooking (20)** — `code/backend/agent/cooking/graph.py:8–57,63–71`, State `code/backend/agent/cooking/state.py:5–29`.

- 전체 등록명: `load_context, validate_plan, validate_event, initialize, compute_actions, validate_proposal, build_response, reject_request, apply_step_event, apply_approval_event, apply_progress_event, apply_check_answer, abort_session, check_context, resolve_image, observe_image, decide_check, apply_check, apply_supplied_result, check_placeholder`. 이벤트 reducer 5개는 같은 `nodes.apply_event` 함수에 연결된다(13–17).
- START → `load_context → validate_plan`. 익명 함수에서 rejected → `reject_request`, 그 외 → `validate_event` (32–33).
- `validate_event`의 `route`: rejected/duplicate → `reject_request`; old_state 없음 → `initialize`; appliance_approved/rejected → `apply_approval_event`; appliance_status/started 또는 timer_elapsed → `apply_progress_event`; check_requested → `check_context`; 그 외 check_* → `apply_check_answer`; abort → `abort_session`; 나머지 단계 이벤트 → `apply_step_event` (34–44).
- `ok(target)`의 공통 실패 목적지는 `reject_request`. 성공 시 `check_context`: 사진 검사 불가 → `check_placeholder`; 공급된 결과 있음 → `apply_supplied_result`; 나머지 → `resolve_image`. 이후 `resolve_image → observe_image → decide_check → apply_check`에 각 `ok` 적용 (45–51).
- `initialize`, reducer 5개, `apply_check, apply_supplied_result, check_placeholder` → `ok(compute_actions)`; `compute_actions → validate_proposal`; `validate_proposal` → `ok(build_response)`; `build_response, reject_request → END` (52–57). 사용자 대기 및 되돌림 edge 없음.
- Backend: `detailed_planning.run → agent_cooking.startable → start_cooking_session`(READY dry-run); `sessions.start → agent_cooking.start → _call → start_cooking_session`, 이어서 가능한 첫 단계의 `task_started` → `handle_cooking_event`; `sessions.event → agent_cooking.complete → _call → handle_cooking_event`(필요 확인, 완료, 이후 가능한 다음 단계). 각 entrypoint → `cooking.service.invoke` → 기본 graph.execute. `code/backend/app/services/detailed_planning.py:63–67`, `code/backend/app/services/sessions.py:91–103,193–200`, `code/backend/app/services/agent_cooking.py:48–63,78–108,146–187`, `code/backend/agent/entrypoints.py:16–32`, `code/backend/agent/cooking/service.py:8–25`.

### 2. LG 논리 노드 대응표

표의 상태는 기능이 확인된 계층을 기준으로 한다. Backend/UI 동선 또는 Agent 계약 수준이면 근거 칸에 해당 계층을 표시했다. LG가 설명하는 별도 노드/기능이 없으면 미구현으로 표시했다.

#### Recognition

| LG 노드(LG:줄) | 실제 노드/함수(경로:줄) | 상태 |
|---|---|---|
| 입력 유형 65–73,223 | `validate_input` → MENU_ID/TEXT/IMAGE/INGREDIENTS/RECOMMEND. `code/backend/agent/recognition/graph.py:17,39–40`; `code/backend/agent/recognition/schemas.py:34–48` | 이름만 다름 |
| Vision 품질 및 메뉴 인식, 인식 상태(메뉴) 69,79–81 | Worker `recognize_dish`의 identified/retake/unclear → confirm_menu/retake/search_by_name. `code/backend/app/workers/jobs.py:62–83`; `code/backend/agent/recognition/dish.py:13–39` | 여러 노드로 나뉨·합쳐짐 |
| 사용자 메뉴 확인, 재촬영 요청(메뉴) 80–81,118 | confirm_menu는 identified, 불명확은 search_by_name. 별도 사용자 요청 동선. `code/backend/app/workers/jobs.py:74–83` | 여러 노드로 나뉨·합쳐짐 |
| 지원 콘텐츠 판단 및 분석, 원본 영상 분석 70,82 | `youtube_video → identify_shared_video → db_lookup`. `code/backend/agent/recognition/video_link.py:48–94` | 여러 노드로 나뉨·합쳐짐 |
| 지원 안내 및 직접 입력 83,119 | 미지원은 422, 분석 결과에 DB 후보가 없으면 search_by_name. `code/backend/app/workers/jobs.py:86–106` | 여러 노드로 나뉨·합쳐짐 |
| 의도 및 조건 분석 71,84–87 | `inspect_text`의 사전 검색, 구분자 기반 재료 분리, 필요시 구조화 의도 및 근거 검증. `code/backend/agent/recognition/nodes.py:54–121` | 이름만 다름 |
| 추가 질문, 안내 후 종료 86–87,118–119 | `inspect_text → finalize`에서 이슈와 LIMITED 반환. 질문 ID·재개는 없음. `code/backend/agent/recognition/nodes.py:93–121,180–193`; `code/backend/app/services/text_recognition.py:38–46` | 여러 노드로 나뉨·합쳐짐 |
| Vision 품질 및 재료 인식, 인식 상태(재료) 72,88–90 | 그래프 `inspect_image → validate_vision → finalize`; 실제 인식·품질 처리 `recognize_ingredients`는 worker도 직접 사용. `code/backend/agent/recognition/graph.py:40–45`; `code/backend/agent/recognition/nodes.py:158–164`; `code/backend/agent/recognition/service.py:11–41`; `code/backend/app/workers/jobs.py:46–59` | 여러 노드로 나뉨·합쳐짐 |
| 사용자 재료 확인, 사용자 추가 확인, 재촬영 요청(재료) 73,88–90,103,118 | SUCCESS의 확정/불확실 배열과 RETAKE_REQUIRED/NOT_INGREDIENT 반환. 다음 요청이 confirmed_ingredients를 전달. `code/docs/contracts/ingredient-recognition-contract.md:33–51,169`; `code/backend/agent/recognition/recommendation_schemas.py:7–30` | 여러 노드로 나뉨·합쳐짐 |
| 동일 메뉴 및 별칭 검색, 동일 메뉴 검색 결과 62,79–84,91–95 | `inspect_text / exact_lookup → validate_candidates`, 특정 메뉴 판별·웹 여부는 `menu_flow` 또는 별도 preview `resolve_menu_source`. `code/backend/agent/recognition/nodes.py:54–74,100–110,128–135`; `code/backend/agent/recognition/menu_flow.py:88–137`; `code/backend/agent/recognition/menu_plan.py:14–46` | 여러 노드로 나뉨·합쳐짐 |
| 구성 요리별 후보 92 | `video_link.db_lookup`: 전체 NO_MATCH, 두 토큰 이상, uncertain=False일 때 앞 토큰 묶음+마지막 토큰을 각각 조회·검증. 공통 사진 helper도 재사용. `code/backend/agent/recognition/video_link.py:31–45`; `code/backend/agent/recognition/menu_flow.py:106–118` | 이름만 다름 |
| 웹 레시피 탐색, Tavily 검색 및 본문 추출, LLM 구조화 및 원문 검증, 외부 레시피, 레시피 확보 실패 안내 93,96–97,119 | `resolve_menu_source → find_external_recipe`의 도구·검증·출력. 조건은 정확/별칭 DB 미일치와 allow_external. graph 외부. `code/backend/agent/recognition/menu_plan.py:20–46`; `code/backend/agent/recognition/external_recipe.py:249–320,335–354,380–558` | 여러 노드로 나뉨·합쳐짐 |
| 조건 변경 및 후보 없음 안내, 조회 오류 반환 94–95,98–99,119 | NO_MATCH/LIMITED/WAIT_INPUT, 웹 해제 시 NOT_FOUND. CatalogUnavailable은 별도 예외, text 서비스 503. `code/backend/agent/recognition/graph.py:65–73`; `code/backend/agent/recognition/menu_plan.py:36–40`; `code/backend/agent/recognition/recommendation_nodes.py:60–68`; `code/backend/app/services/text_recognition.py:50–62` | 여러 노드로 나뉨·합쳐짐 |
| 필수 재료 지정 또는 전체 활용, 재료 정규화 85,103–104,118 | `recommendation_prepare`: 2개 이상+미선택 WAIT_INPUT, 1개 미선택 자동 MAIN_SELECTED, legacy ALL_AVAILABLE, pantry-only WAIT_INPUT. `code/backend/agent/recognition/recommendation_nodes.py:8–46` | 여러 노드로 나뉨·합쳐짐 |
| DB 재료 조합 검색 104 | `recommendation_retrieve` / `CatalogRepository.recommendation_data`에서 레시피·역할·인기도 조회 후 rank에 전달. `code/backend/agent/recognition/recommendation_nodes.py:49–57`; `code/backend/agent/recognition/retrieval.py:70–90` | 이름만 다름 |
| 필수 조건 및 재료 역할 필터, 활용도 및 충족도 계산, 적합도 구간 및 신뢰도 정렬 104 | `recommendation_rank → rank_recipes`의 하드 조건·역할·적합도·정렬. `code/backend/agent/recommendation/engine.py:141–255,262–321` | 여러 노드로 나뉨·합쳐짐 |
| 선택적 인기도·LLM 검토 104 | 인기도는 rank 계산·정렬, `recommendation_review`는 등록상 항상 통과하지만 OFF면 호출 생략. `code/backend/agent/recommendation/engine.py:269,288–317`; `code/backend/agent/recognition/recommendation_review.py:21–35` | 여러 노드로 나뉨·합쳐짐 |
| 취향 기반 후보 검색, 추천 후보 존재 85,98–99,113 | prepare/retrieve/rank/review의 결과 플래그. 자연어 일반 추천은 별도 텍스트 경로에서 추가 정보 요청. `code/backend/agent/recognition/recommendation_nodes.py:37–71`; `code/backend/agent/recognition/nodes.py:117–121`; `code/backend/agent/recommendation/engine.py:184–203` | 여러 노드로 나뉨·합쳐짐 |
| 메뉴 후보 반환 91–92,96,98,105 | `finalize` / `recommendation_finalize`, 영상은 worker가 MenuResult 구성. `code/backend/agent/recognition/nodes.py:180–193`; `code/backend/agent/recognition/recommendation_nodes.py:75–101`; `code/backend/app/workers/jobs.py:97–106` | 여러 노드로 나뉨·합쳐짐 |
| 사용자 메뉴 선택, Planning 전달 49,60,105,118,121 | API 소비자가 선택한 recipe_ids로 별도 세션 생성, 버전 고정 helper도 별도 호출. 외부 소스는 별도 preview. `code/backend/app/schemas/contracts.py:36–69`; `code/backend/app/services/sessions.py:15–58`; `code/backend/agent/recognition/planning.py:9–21,24–54`; `code/backend/agent/recognition/app_planning.py:24–56` | 여러 노드로 나뉨·합쳐짐 |
| 향후 웹 기반 추천 확장 120 | 추천 경로는 catalog 데이터 조회·rank 후 종료. `code/backend/agent/recognition/graph.py:46–50`; `code/backend/agent/recognition/retrieval.py:70–90` | 코드 없음(미구현) |
| — | 직접 MENU_ID 경로, 후보 원본 검증, 별도 `validate_vision` 통과 노드. `code/backend/agent/recognition/graph.py:39–45`; `code/backend/agent/recognition/nodes.py:128–135,163–177` | 코드에만 있음 |

#### Planning

| LG 노드(LG:줄) | 실제 노드/함수(경로:줄) | 상태 |
|---|---|---|
| Recognition 결과, 사용자 인분·취향·가전, Planning 입력 구성 49,131–132,136 | 별도 요청 구성과 Graph의 `load_context`. `code/backend/app/schemas/contracts.py:36–69`; `code/backend/agent/recognition/menu_plan.py:49–64`; `code/backend/agent/planning/nodes.py:19–35` | 여러 노드로 나뉨·합쳐짐 |
| 레시피 출처, DB 원본 레시피 조회, 외부 레시피 원문·출처·검수 상태 136,147–148 | 출처 선택은 `resolve_menu_source`와 repository 주입, `resolve_recipes`는 공통 원본/검수 레코드 조회. `code/backend/agent/recognition/menu_plan.py:20–46`; `code/backend/agent/planning/nodes.py:36–97` | 여러 노드로 나뉨·합쳐짐 |
| 기준 인분 존재, 재료 분량 계산, 기준 인분 사용자 확인 또는 제한 사유 기록, 정보 부족 상태 유지 137,149–152,167 | `customize_recipes` 또는 `generate_plan → compose_recipe`. 기준 인분 없음은 limitation과 환산 불가, 자동 생성에서 원본 인분 우선·없을 때 재요청의 `base_servings`. 대기 edge 없음. `code/backend/agent/planning/nodes.py:98–121`; `code/backend/agent/planning/autogen.py:195–219,393–396`; `code/backend/app/schemas/contracts.py:58–69` | 여러 노드로 나뉨·합쳐짐 |
| 검수된 상세 조리 데이터, 기존 조리 데이터 활용, LLM 조리 단계 구조화·생성 138,153–154 | `route_recipes` → `generate_plan` 우선, 또는 `customize_recipes / structure_recipe / limited`; 추출 실패는 limited. `code/backend/agent/planning/enrichment.py:12–41`; `code/backend/agent/planning/graph.py:54–58` | 여러 노드로 나뉨·합쳐짐 |
| 사용자 조건 반영, 조리 도구 및 가전 설정 139 | 검수 경로 `customize_recipes → prepare_tools → adapt_appliances`; 자동 생성의 compose/도구·가전 안내는 `generate_plan` 내부. `code/backend/agent/planning/nodes.py:98–232`; `code/backend/agent/planning/autogen.py:315–318,393–436` | 여러 노드로 나뉨·합쳐짐 |
| 조리 순서·의존성·병행 계획, 단계별 원카드 데이터 구성 139,163 | `build_cooking_plan → schedule` 또는 자동 생성 내부 `plan_parallel/schedule`, 최종 `CookingTask` 및 `CookingPlan`. `code/backend/agent/planning/nodes.py:233–236,274–283`; `code/backend/agent/planning/autogen.py:397–411`; `code/backend/agent/planning/schemas.py:115–132` | 여러 노드로 나뉨·합쳐짐 |
| 원문 근거 및 계산 검증, 가열·완료·안전 조건 검증, 계획 판정 140,155–157 | `validate_plan`이 생성 증빙, 장비, 구조, 환산 검증 및 classify를 묶고, 실행용 Cooking 정책은 시작 dry-run에서도 검증. `code/backend/agent/planning/nodes.py:258–284`; `code/backend/agent/planning/autogen.py:440–476`; `code/backend/agent/cooking/validator.py:131–154` | 여러 노드로 나뉨·합쳐짐 |
| 실행 가능한 계획 데이터, 제한 사유 및 보완 정보, 차단 사유 141,155–157,168–169 | 동일 `validate_plan` 응답의 plan_status/validation_issues/missing_fields. `limited`/ `blocked`는 일부 분기의 사전 처리. `code/backend/agent/planning/graph.py:51–68,88–91`; `code/backend/agent/planning/nodes.py:239–284` | 여러 노드로 나뉨·합쳐짐 |
| Backend 실행 계약 충족, 계획 확인, 사용자 조리 시작 요청, Backend 확인, Cooking 전달 50,141,158 | Backend `detailed_planning.run → startable`, 상태 반영 `jobs.apply`, 사용자 POST start → `sessions.start → agent_cooking.start`. `code/backend/app/services/detailed_planning.py:45–67`; `code/backend/app/services/jobs.py:74–84`; `code/backend/app/api/main.py:293–311`; `code/backend/app/services/sessions.py:91–103` | 여러 노드로 나뉨·합쳐짐 |
| 계획 미리보기 159,163,168 | 상세 세션은 결과를 보존하고 `plan_failed`; 별도 메뉴 미리보기는 항상 executable=false. `code/backend/app/services/jobs.py:74–84`; `code/backend/agent/recognition/app_planning.py:24–48` | 여러 노드로 나뉨·합쳐짐 |
| 참고 영상 검색 Tool, YouTube 후보 검색 및 선별, 참고 영상 정보 163 | 독립 GET /v1/reference-video 및 `reference_video.find`; Planning fan-out 및 Cooking payload 첨부 경로 없음. `code/backend/app/api/main.py:559–561`; `code/backend/app/services/reference_video.py:19–46`; `code/backend/agent/planning/graph.py:51–68`; `code/backend/agent/planning/schemas.py:168–208` | 여러 노드로 나뉨·합쳐짐 |
| — | 가전의 선택적 공식 근거 수집 `gather_evidence`; 입력 무효 즉시 `blocked` 사전 처리. `code/backend/agent/planning/graph.py:51–53,62–67`; `code/backend/agent/planning/enrichment.py:92–138` | 코드에만 있음 |

#### Cooking

| LG 노드(LG:줄) | 실제 노드/함수(경로:줄) | 상태 |
|---|---|---|
| 실행 승인된 조리 계획, 조리 세션 시작 50,177 | StartInput → `load_context / validate_plan / validate_event → initialize`와 Backend start. `code/backend/agent/cooking/schemas.py:193–204`; `code/backend/agent/cooking/graph.py:32–44`; `code/backend/app/services/agent_cooking.py:158–164` | 여러 노드로 나뉨·합쳐짐 |
| 현재 실행 가능 원카드 선택, 단계 안내 및 음성 재생 177,201 | `compute_actions`·`can_start`, Backend `_start_next`·`_view`; 음성 합성은 별도 API. `code/backend/agent/cooking/engine.py:63–78,247–273`; `code/backend/app/services/agent_cooking.py:111–155`; `code/backend/app/api/main.py:539–551` | 여러 노드로 나뉨·합쳐짐 |
| 가전 사용 여부, 가전 설정안 제시, 사용자 승인 177–178,203–206,212 | appliance_setting_ref, pending_approvals, `apply_approval_event`; Agent 계약만 연결. `code/backend/agent/cooking/engine.py:81–86,118–137,247–273`; `code/backend/app/services/sessions.py:193–200` | 여러 노드로 나뉨·합쳐짐 |
| 가전 상태 조회 - ThinQ 실제 178,183,203 | `ApplianceStatusReader`는 Protocol, Agent는 신뢰된 `appliance_status` 입력만 처리. `code/backend/agent/cooking/appliances.py:1–11`; `code/backend/agent/cooking/engine.py:146–167`; `code/docs/contracts/cooking-session-contract.md:208` | 코드 없음(미구현) |
| 설정 명령 전송 - Mock 179,205 | 승인 후 `Command` 제안은 있음. Backend 전송/상태 이벤트 연결은 확인되지 않음. `code/backend/agent/cooking/engine.py:129–137`; `code/backend/agent/cooking/schemas.py:207–218`; `code/backend/app/services/agent_cooking.py:78–108`; `code/backend/app/services/sessions.py:193–200` | 코드 없음(미구현) |
| 수동 조리 안내 180,206 | 승인 거절 또는 설정 실패에서 검수된 대안/재계획·중단 안내. 자동 수동 전환 없음. `code/backend/agent/cooking/engine.py:108–109,124–128,146–167` | 이름만 다름 |
| 사용자 조리 수행, 사용자 상호작용 179–191,212 | 저장된 상태에서 다음 요청을 받음. `validate_event`는 이벤트로 분기하며 공개 상세 세션 이벤트는 task_completed만 허용. `code/backend/agent/cooking/graph.py:34–44`; `code/backend/app/services/sessions.py:138–141,193–200` | 여러 노드로 나뉨·합쳐짐 |
| 요청 의도 분석, 안내·상태 조회·요청 처리 189 | Backend `cooking_voice.classify`와 `sessions.answer_step_question`; 별도 Agent `Dialogue.done`은 완료 요청 제안만 반환. `code/backend/app/api/main.py:279–291`; `code/backend/app/services/cooking_voice.py:18–31`; `code/backend/app/services/sessions.py:75–88`; `code/backend/agent/cooking/dialogue.py:220–234` | 여러 노드로 나뉨·합쳐짐 |
| Vision 품질 및 상태 관찰, 사진 품질, 상태 판단 가능, 코드 기반 상태 판단 190,192–197 | Agent `check_context → resolve_image → observe_image → decide_check → apply_check`, 별도 Backend 상세 세션은 photo 차단. `code/backend/agent/cooking/graph.py:46–53`; `code/backend/agent/cooking/check_rules.py:85–152`; `code/backend/app/services/sessions.py:138–141` | 여러 노드로 나뉨·합쳐짐 |
| 재촬영 요청, 사용자 추가 질문·측정 요청 193,195,212 | RETAKE_REQUIRED/RETAKE, 한도·불확실이면 UNCERTAIN/ASK_USER. 열 안전 측정 입력은 별개 필수 확인. `code/backend/agent/cooking/check_rules.py:117–152`; `code/backend/app/services/agent_cooking.py:167–184` | 여러 노드로 나뉨·합쳐짐 |
| 보정 방법 안내, 계속 조리 안내 197–200 | 과조리 REDUCE_HEAT_OR_ADJUST, 최소 시간 KEEP_MINIMUM_TIME, 미달 상태 EXTEND_AND_RECHECK 등의 응답. `code/backend/agent/cooking/check_rules.py:134–156` | 여러 노드로 나뉨·합쳐짐 |
| 완료 조건 검증, 안전 및 완료 조건 충족 189,191,196,198–200,208 | `apply_step_event` 또는 사진 제안에 대한 `apply_check_answer`가 명시적 사용자 확인 후 `engine.complete` 호출; 미충족은 코드 반환/거부 또는 선행 안내. `code/backend/agent/cooking/engine.py:115–117,203–225` | 여러 노드로 나뉨·합쳐짐 |
| Backend 단계 완료 반영, 남은 단계 199–202,214 | Agent `apply_event → compute_actions` 및 완료 상태 계산, Backend CAS로 저장 후 다음 시작 가능 단계 판단. `code/backend/agent/cooking/engine.py:198–211`; `code/backend/app/services/agent_cooking.py:100–108,146–155,185–187`; `code/backend/app/services/sessions.py:193–200` | 여러 노드로 나뉨·합쳐짐 |
| 조리 완료 및 이력 저장 202,213–214 | Agent all done → finished, 공개 Backend POST finish와 이력 save는 별도. `code/backend/agent/cooking/engine.py:198–199`; `code/backend/app/services/sessions.py:245–257,275–281`; `code/backend/app/api/main.py:359–385` | 여러 노드로 나뉨·합쳐짐 |
| — | `validate_proposal/reject_request`, 종료 `abort_session`, 검사 기준 없음 `check_placeholder`, 신뢰된 결과 재적용 `apply_supplied_result`. `code/backend/agent/cooking/graph.py:8–17,34–56`; `code/backend/agent/cooking/nodes.py:40–52,83–96` | 코드에만 있음 |

### 3. LG:278–286 확인 항목 9개

1. **실제 그래프 구조 (278).** §1의 독립 3개. `code/backend/agent/recognition/graph.py:14–51`, `code/backend/agent/planning/graph.py:36–69`, `code/backend/agent/cooking/graph.py:8–57`.
2. **사용자 대기 (279).** 세 graph는 checkpointer 인자 없는 `compile()`과 새 입력 `stream()`을 사용한다. Recognition은 재촬영을 새 업로드, 사용자 선택/질문 보완을 별도 API 요청으로 받는다. Planning의 기준 인분은 새 상세 자동 생성 세션 입력으로 전달할 수 있다. 공개 replan은 목표 인분·취향만 갱신하고 이전 입력의 기준 인분을 그대로 쓴다. Cooking Agent는 Backend가 저장한 `state/plan_version/task_revision`을 다시 넘긴다. 레거시 사진만 RETAKE=completed 새 업로드(parent 검증), ANSWER_QUESTION=waiting_input, POST events의 answer_submitted가 같은 Job을 새 attempt로 재큐잉하고 fixture의 `resume_photo_check`를 호출한다. 이 함수 이름은 LangGraph 재개를 나타내지 않는다. `code/backend/agent/recognition/graph.py:45–51,59–73`, `code/backend/agent/planning/graph.py:68–91`, `code/backend/agent/cooking/graph.py:54–71`, `code/backend/app/services/sessions.py:106–137,138–179,221–242`, `code/backend/app/services/jobs.py:101–117`, `code/backend/app/workers/jobs.py:203–210,216–220`, `code/backend/app/services/fixture_agent.py:27–53`, `code/docs/contracts/ingredient-recognition-contract.md:169`.
3. **그래프 전달 객체 (280).** Recognition State의 `output`은 menu-recognition/v1의 status/ingredient_result/candidates/issues/statistics/trace, 후보 핵심은 dish_id/recipe_id/recipe_version/menu_name/retrieval_method/review_status. 추천은 recommendation/v1. 버전 고정 helper는 selected_recipes의 recipe_id+recipe_version을 검사 후 Planning payload에서 제거. 공개 세션 요청 필수 필드는 recipe_ids(1–2), servings(1–4), appliance_ids이며 preference map·guide_mode·auto_generate·base_servings는 선택 필드. AgentPlanInput은 세션/Job 문맥을 추가하고 Planning State는 input request와 원본·파생 데이터를 유지. 외부 preview의 입력은 menu/servings/allow_external, InlineRecipeRepository가 source의 ext- ID, 원본 재료·단계·기준 인분·URL/해시/검수 표시를 공급. Planning 결과는 planning-3.0 `contract_version, plan_status, task_drafts=[], plan, execution_trace`; plan에는 cooking_tasks, depends_on/dependencies/stages, duration/resources/tools, appliance_settings/reference, execution_ready, 검증 결과와 생성 policy가 있다. Cooking StartInput 필수 `session_id, plan_id, plan_version, plan, context`; Backend가 start_allowed 제거, LIVE+capacities+task_source_refs 세팅. EventInput에 `state,event` 필수, `receipt` 선택. `code/backend/agent/recognition/state.py:4–25`, `code/backend/agent/recognition/schemas.py:81–100`, `code/backend/agent/recognition/recommendation_nodes.py:98–101`, `code/backend/agent/recognition/planning.py:9–54`, `code/backend/app/schemas/contracts.py:36–69,259–267`, `code/backend/agent/planning/state.py:5–31`, `code/backend/agent/recognition/menu_plan.py:40–64`, `code/backend/agent/recognition/external_recipe.py:335–354`, `code/backend/agent/planning/schemas.py:115–132,168–214`, `code/backend/agent/planning/autogen.py:412–423`, `code/backend/app/services/agent_cooking.py:23–45,82–94`, `code/backend/agent/cooking/schemas.py:17–25,193–204`.
4. **실행 승인 (281).** READY=live+비어 있지 않은 단계+이슈 없음. BLOCKED=error/system 또는 단계 없음(이슈가 있으며 모두 limitation이면 LIMITED). LIMITED=위 예외 또는 태스크는 있으나 fixture/이슈 존재. 상세 Backend는 등록 가전·모델/소스, recipe membership·인분·data_mode·빈 C0 drafts를 확인. AGENT_COOKING_ENABLED와 READY를 충족하고 초기 Cooking dry-run ACCEPTED여야 start_allowed=true. Agent dry-run은 실행 DAG·스테이지·가전·Cooking policy 재검증. Job 적용 시 ready 또는 plan_failed, 실제 POST start는 버전 및 ready 상태를 재검증해 저장. `code/backend/agent/planning/validator.py:74–82`, `code/backend/agent/planning/nodes.py:258–284`, `code/backend/app/services/detailed_planning.py:20–67`, `code/backend/agent/cooking/validator.py:131–154`, `code/backend/app/services/agent_cooking.py:48–75,158–164`, `code/backend/app/services/jobs.py:74–84`, `code/backend/app/api/main.py:293–317`, `code/backend/app/services/sessions.py:91–103`.
5. **Cooking 상태 (282).** Backend 음성의 명시적 다음 요청은 조건을 만족하면 next_step 의도만 반환하며 상태 변경 없음. Agent Dialogue.DONE은 시간/필수 확인 후 task_completed 제안을 반환. 사진 정상은 완료 제안까지, check_confirmed의 명시적 ACCEPT_COMPLETION 또는 task_completed가 동일 complete 검증을 실행. DAG/동시 자원 지원은 Agent에 있고 Backend는 현재 active가 없을 때 하나씩 시작. 공개 plan_version, Agent plan_version, task_revision을 구분. 공개 API는 키와 event_id receipt를 같은 트랜잭션에서 재사용하며 다른 내용은 충돌. Agent는 전달받은 receipt 해시·버전·revision 검사, Backend adapter는 예상 버전과 revision CAS. `code/backend/app/services/cooking_voice.py:18–31`, `code/backend/agent/cooking/dialogue.py:220–234`, `code/backend/agent/cooking/check_flow.py:188–216`, `code/backend/agent/cooking/engine.py:63–78,115–117,203–225`, `code/backend/app/services/agent_cooking.py:78–108,146–155`, `code/backend/app/api/main.py:186–232,314–317`, `code/backend/agent/cooking/events.py:5–14`, `code/backend/agent/cooking/validator.py:238–248`.
6. **안전·가전 (283).** 00583c3은 CORE_MEASUREMENT_REQUIRED에서 measurement 입력과 온도·유지시간 양쪽 하한을 검사하고, 그 외 SAFETY_REQUIRED는 사용자 확인을 요구한다. 서버 최소 시간 계산은 started_at 기반이며 자동 생성 정책값은 모두 0이다. 수동 시작은 비가전 task_started 또는 가전의 사용자 appliance_started 확인 시 기록. Appliance approval은 검증된 설정일 때 MOCK/remote_start=false 명령 제안만 반환한다. ThinQ 조회 및 조회 실패 연결은 미구현. 신뢰된 settings_failed/unknown 상태 입력에는 각각 대안 또는 직접 확인 안내가 있고, 현재 상세 API가 승인/상태 입력을 허용하지 않는다. `code/backend/app/services/agent_cooking.py:111–116,167–186`, `code/backend/agent/cooking/validator.py:166–169`, `code/backend/agent/cooking/engine.py:104–167,186–211`, `code/backend/agent/planning/autogen.py:304–314,413–418`, `code/backend/agent/cooking/appliances.py:1–11`, `code/backend/agent/cooking/schemas.py:207–218`, `code/backend/app/services/sessions.py:193–200`.
7. **검색 정책 (284).** Live 특정 메뉴는 정상 `search_titles` 경로에서 제목/별칭을 사용하고, 공통 메뉴 출처 결정은 title_order 관계 0/1만 동일로 인정. 드문 대체 repository 분기에는 제목 실패 후 벡터가 있으며, retrieve_candidates의 재료 경로는 결과 3개 미만일 때 벡터 보충. 통합 추천은 semantic_query 있을 때만 벡터(최대 거리 0.5, 미검색 후보는 취향 키워드 근거 필요). 필수재료 충족률 60%+활용률 40%, 구간 A≥80/B≥60/C≥40. 정렬은 제약 확인 필요 여부가 먼저, 일반 재료는 구간→역할 신뢰→(ALL_AVAILABLE일 때 일치 핵심 수)→인기도→점수→ID. 의미 검색은 취향 적중·의미점수 우선순위가 별도로 있다. 재료 없는 structured RECOMMEND는 semantic_query 또는 활성 인기도로 진입, 비교 가능한 인기도도 없으면 대기. preferences 일부는 semantic_query로 변환되며 일반 자연어 RECOMMEND는 추가 정보 요구. LLM 검토 기본 OFF, CONDITIONAL은 의미 검색 또는 낮은 역할 근거, ALWAYS는 상위 10개, 하드 필터 탈락 후보를 복원하지 않는다. `code/backend/agent/recognition/nodes.py:54–74,100–155`, `code/backend/agent/recognition/quality.py:64–69`, `code/backend/agent/recognition/menu_plan.py:14–17`, `code/backend/agent/recognition/retrieval.py:70–90`, `code/backend/agent/recommendation/policy.json:2–16`, `code/backend/agent/recommendation/engine.py:184–255,303–321`, `code/backend/agent/recognition/recommendation_nodes.py:19–46,60–68`, `code/backend/agent/recognition/recommendation_schemas.py:35–42`, `code/backend/agent/recognition/recommendation_review.py:21–35,64–81`.
8. **외부 데이터 (285).** 링크 parser는 youtu.be와 youtube.com/www/m의 /watch?v= 형식을 처리하며 기타 URL은 VIDEO_UNSUPPORTED. 검증된 웹 원문은 external_unreviewed, db_registered=false/human_reviewed=false로 InlineRecipeRepository에 공급한다. DB 축적 시점은 구현에서 발견되지 않았다. 참고 영상은 독립 GET에 502/503 오류를 반환하고 Planning 판정과 호출 경로를 공유하지 않는다. `code/backend/agent/reference_video/search.py:63–79`, `code/backend/agent/recognition/video_link.py:48–62`, `code/backend/app/workers/jobs.py:86–96`, `code/backend/agent/recognition/external_recipe.py:335–354`, `code/backend/agent/recognition/menu_plan.py:1–5,40–46`, `code/backend/app/api/main.py:559–561`, `code/backend/app/services/reference_video.py:19–46`.
9. **문서·배포 (286).** §1의 구현 위치와 등록 노드 수를 확인했다. 로컬 worktree의 detached HEAD는 계약의 00583c3으로 시작한다. 최신 원격 main, PR #134의 상태, CI/ECR/배포 및 해당 환경의 설정은 미확인.

### 4. 코드와 어긋나는 문장

| LG 줄 | 00583c3 관찰 |
|---|---|
| 49,60,105,121 | 후보 선택과 Planning 시작은 각 요청이다. Recognition Graph가 선택 메뉴를 다음 Graph로 전송하지 않는다. 외부 레시피 미리보기와 상세 세션 요청도 별개다. `code/backend/agent/recognition/graph.py:39–51`; `code/backend/app/schemas/contracts.py:36–69`; `code/backend/agent/recognition/app_planning.py:24–56` |
| 62,69–73,79–97,109–110 | 음식 사진·링크는 Backend에서 일반 IMAGE 그래프와 별도 경로. 불명확 음식 사진은 search_by_name, text recognition은 자동 웹 호출 없이 결과 반환, 외부 검색은 별도 common helper/preview. 합성 후보 분기는 전체 NO_MATCH·두 토큰 이상·확실한 식별이 전제. Live 제목 경로에 벡터 보충 없음. `code/backend/app/workers/jobs.py:62–114,179–187`; `code/backend/app/services/text_recognition.py:50–62`; `code/backend/agent/recognition/nodes.py:54–74,100–110,158–164`; `code/backend/agent/recognition/video_link.py:31–45`; `code/backend/agent/recognition/menu_flow.py:88–137` |
| 86,118,224 | 모호한 텍스트는 이슈와 종료, 선택과 재촬영은 요청 밖 동선. 실제 실행 정지·재진입 묘사라면 다르다. `code/backend/agent/recognition/nodes.py:117–121,180–193`; `code/backend/agent/recognition/graph.py:45–51,65–73` |
| 112 | 구간 뒤 인기도→종합 점수로만 단순화할 수 없다. 제약 여부가 먼저, 일반 재료에서 역할 신뢰도와 ALL_AVAILABLE 일치 핵심 수가 인기도 앞, 의미 검색은 별도 순서. `code/backend/agent/recommendation/engine.py:303–321` |
| 50,125,136–159,167–169 | 출처 선택 및 기준 인분 확인은 등록 분기가 아니며 기준 인분 없음은 제한 이슈. 자동 생성 경로가 조건에 따라 검수 경로보다 먼저 선택되고, plan_status는 validate_plan에서 반환한다. 실행 계약과 전달은 Backend/API 단계. `code/backend/agent/recognition/menu_plan.py:20–64`; `code/backend/agent/planning/enrichment.py:12–21`; `code/backend/agent/planning/autogen.py:195–203`; `code/backend/agent/planning/graph.py:51–69`; `code/backend/app/services/agent_cooking.py:48–75` |
| 50,163,169 | Planning 내부 참고 영상 병행 edge 및 Cooking에 영상 결과 첨부 없음. 별도 조회만 확인. `code/backend/agent/planning/graph.py:51–68`; `code/backend/agent/planning/schemas.py:168–208`; `code/backend/app/api/main.py:559–561` |
| 173,189–202,212–214,224 | 대기·반복은 API 동선. 음성으로 완료 이벤트 직접 실행하지 않으며, 상세 세션 사진 확인 경로가 차단되어 있다. Agent 병행 조건이 있어도 현재 Backend는 한 단계씩 시작. 완료 이력은 별도 finish/save. `code/backend/agent/cooking/graph.py:32–57`; `code/backend/app/services/cooking_voice.py:18–31`; `code/backend/app/services/sessions.py:138–141,193–200,245–257,275–281`; `code/backend/app/services/agent_cooking.py:146–155` |
| 178–183,203–206,227,239,253 | 실제 ThinQ 조회 경로 없음. Agent는 승인 후 Mock 명령 제안만 반환. 승인 거절은 재계획 필요, 조회 실패로 자동 수동 조리 전환 경로 없음. `code/backend/agent/cooking/appliances.py:1–11`; `code/backend/agent/cooking/engine.py:118–167`; `code/backend/app/services/sessions.py:193–200` |
| 193,236 | 사진 품질 불량은 항상 재촬영이 아니다. 연속 한도 도달 시 ASK_USER. `code/backend/agent/cooking/check_rules.py:117–133` |
| 195–199,208 | 정상 관찰은 코드 안전 안내 또는 사용자 완료 제안. 공개 상세 세션은 사진 확인을 차단하고 Agent 내부에서도 사진 관찰 자체가 complete를 실행하지 않으며, 불확실성은 사용자 질문으로 보내고 중심온도 입력은 별도 필수 확인에서 검사. `code/backend/agent/cooking/check_rules.py:125–152`; `code/backend/agent/cooking/engine.py:186–225` |

### D-001/D-002 반영 대상 문장

- **LG:33,195,212,236,257,293** — 현재 흐름·분기·대기·계약/요구사항 반영 표의 측정/추가 측정 표현을 사용자 확인 또는 보정·계속 조리 안내로 수정할 위치. 사진 불확실성은 사용자 질문이며 중심온도 입력과 분리한다.
- **LG:208** — 필수 측정값을 삭제하고 명시적 사용자 안전 확인과 서버 안전 최소 시간 검사를 명시할 위치. 사진만으로 내부 익힘·식품 안전을 확정할 수 없다는 제한은 유지한다. **LG:235,238**의 코드 검증/완료 확정 원칙도 유지한다.
- **LG:271** — 과거 테스트의 중심온도 입력 및 70℃/78℃·65초 수치는 역사적 보고다. 현재 수용 기준과 혼동되지 않도록 D-001 전 구버전 검증임을 표시할 위치.
- **LG:283** — 감사 질문에는 기준 코드의 측정 검증 결과를 남기고, 갱신된 설계 확인 기준을 사용자 안전 확인과 서버 기준 시간으로 바꿀 위치.
- **구현 격차** — D-001/D-002는 `audit/decisions.md:6–14,39–49`. 기준 코드에는 측정 정책과 스키마가 남아 있다. `code/backend/agent/planning/autogen.py:304–314,413–418,464–476`; `code/backend/agent/cooking/validator.py:41,65–87,166–169`; `code/backend/app/services/agent_cooking.py:111–116,167–186`; `code/docs/contracts/cooking-session-contract.md:219–239`. 생성 정책 min_elapsed_sec=0이라 현재 코드가 양의 안전 하한을 실효적으로 적용한다고 말할 수 없다. 측정 유지 시간은 서버 경과 시간의 값으로 전용할 근거가 확인되지 않았다.

## Decisions and why

새 결정 없음. 현재 구현의 판정은 코드에 근거했고, 개정 대상 판단은 기존 D-001/D-002의 적용 범위에 한정했다.

## Verification

- LG 본문, 결정표, 세 Graph·State·entrypoints, 관련 Agent 노드/규칙·DTO·도구 및 Backend API/서비스/worker/DTO·계약을 직접 읽었다. 함수 연결, 등록 수, edge, 분기, DTO 필드와 호출 지점을 정적 대조했다. worktree 메타데이터를 직접 읽어 detached HEAD `00583c307e9ae6fe0de4c0241fcd8dae120bd1e2`를 확인했다.
- 인수인계에 적은 243개 경로·줄 표기가 로컬 파일 범위 안에 있는지 확인했다. 유관 모듈에서 StateGraph, checkpointer, interrupt, 앱 호출 및 ThinQ 어댑터 사용을 텍스트 검색했다. 미연결 판정은 조사 범위 내 정의·호출 증거에 한정한다. 코드/테스트 실행, 네트워크/gh/DB 접속, 비밀 파일 읽기를 하지 않았다.

## Unfinished

### 확인 못 한 것

- 미확인(unverified): 원격 최신 main, PR #134의 실제 병합/CI/ECR/배포 상태, 배포 환경의 기능 플래그와 API·기기 동작, DB 데이터와 활성 설정, Flutter 화면의 실제 동선.
- 미확인(unverified): LG:267–271의 과거 평가 수치 및 통합 실행 재현, D-002의 안전 최소 시간 값과 기산점. 안전 값·기산점을 결정할 실행 근거를 이 감사에서 확인하지 않았다.
- LG와 코드 및 계약 파일은 수정하지 않았다. 도면 HTML은 계약 범위에 따라 읽지 않았다.

## Next

메인은 §4와 D-001/D-002 적용 위치를 정합성 조사 결정표 및 문서 수정 범위에 대조한다. 에이전트 계약과 상세 Backend에서 실제로 연결된 동선을 각각의 근거와 함께 전달한다.
