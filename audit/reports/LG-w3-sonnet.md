# W3 — LangGraph 설계 설명서 v1.1 ↔ 기준 코드 대조

## Purpose

`LangGraph_설계_설명서_v1.1.md`(이하 LG)의 논리 노드·분기를 기준 코드(main 00583c3, 로컬 사본)와 대조하고, LG "코드에서 확인할 점"(LG:276–286)에 답한다. 결정은 하지 않는다.

표기: `A/` = `repos/one-shot-one-cook-audit/code/backend/agent/`, `B/` = `repos/one-shot-one-cook-audit/code/backend/app/`. 근거는 직접 연 파일의 줄 번호다. `[추정]`·`[미확인]`을 붙인 것은 확정이 아니다.

## Status

정적 대조 완료. 코드·테스트는 실행하지 않았다.

**요약**
- 서로 독립된 `StateGraph` 3개(Recognition 13노드, Planning 12노드, Cooking 20노드). 상위 그래프·서브그래프·checkpointer·interrupt 없음.
- LG의 "대기" 노드는 그래프에 하나도 없다. 응답 필드를 돌려주고 END, 다음 입력은 새 API 호출이다.
- 음식·재료 사진, 영상 링크, 웹 레시피 탐색은 Recognition 그래프 밖의 함수다.
- Planning의 READY/LIMITED/BLOCKED는 edge가 아니라 `validate_plan`이 만드는 값이다.
- Cooking의 ThinQ 조회, Mock 전송 소비, 음성 의도→완료 검증 연결은 앱 경로에 없다.

---

## 1. 그래프 구조 사실

### 1.1 Recognition
- 정의 `A/recognition/graph.py:14-51`(`StateGraph(RecognitionState)`), `compile()` 51. State `A/recognition/state.py:4-25`.
- entry: `START → validate_input`(39). END: `finalize`(45), `recommendation_finalize`(50).
- 노드 13개(17-29): `validate_input`, `inspect_text`, `exact_lookup`, `retrieve_candidates`, `inspect_image`, `validate_vision`, `validate_candidates`, `finalize`, `recommendation_prepare`, `recommendation_retrieve`, `recommendation_rank`, `recommendation_review`, `recommendation_finalize`.

| 조건부 edge | 조건 → 목적지 | 근거 |
|---|---|---|
| `validate_input` | `route`=입력 kind. MENU_ID→`exact_lookup`, TEXT→`inspect_text`, IMAGE→`inspect_image`, INGREDIENTS·RECOMMEND→`recommendation_prepare` | graph.py:40, nodes.py:10-12 |
| `inspect_text` | `s['route']`: `finalize` / `validate_candidates` / `recommendation_prepare` / `retrieve_candidates` / `exact_lookup` | graph.py:41, nodes.py:54-121 |
| `exact_lookup` | `validate_candidates` / `retrieve_candidates` | graph.py:42, nodes.py:128-135 |
| `recommendation_prepare` | `recommendation_finalize` / `recommendation_retrieve` | graph.py:46, recommendation_nodes.py:8-46 |

- 고정 edge(43-49): `inspect_image→validate_vision→finalize`, `retrieve_candidates→validate_candidates→finalize`, `recommendation_retrieve→rank→review→finalize`.
- 실제 Catalog 저장소(`search_titles` 보유)에서는 `exact_lookup`은 MENU_ID로만 도달한다(nodes.py:103-110). `retrieve_candidates`로 가는 분기(nodes.py:71-74, 134-135)는 이 저장소에서 도달하지 않는 것으로 읽힌다 `[정적 추론]`: nodes.py:58이 짧은 메뉴명을 먼저 처리하고, 쉼표 입력은 63-70에서 끝난다.

### 1.2 Planning
- 정의 `A/planning/graph.py:15-69`(`StateGraph(PlanningState)`), `compile()` 69. State `A/planning/state.py:5-31`.
- entry: `START → load_context`(51). END: `validate_plan` 하나(68).
- 노드 12개(37-48): `load_context`, `resolve_recipes`, `customize_recipes`, `prepare_tools`, `adapt_appliances`, `build_cooking_plan`, `validate_plan`, `limited`, `blocked`, `structure_recipe`, `gather_evidence`, `generate_plan`.

| 조건부 edge | 조건 → 목적지 | 근거 |
|---|---|---|
| `load_context` | `input_valid` → `resolve_recipes`, 아니면 `blocked` | graph.py:52-53 |
| `resolve_recipes` | `route_recipes`: ① `auto_generate`이고 원본 있고 error/system 이슈 없음→`generate_plan` ② `curated_complete`→`customize_recipes` ③ LLM 있고 원본 있고 error/system 없음→`structure_recipe` ④ 그 외→`limited` | graph.py:54-55, enrichment.py:12-21 |
| `structure_recipe` | `extraction_usable` → `customize_recipes` / `limited` | graph.py:57-58 |
| `adapt_appliances` | `needs_evidence`(web provider 있고 미검증 설정 있음) → `gather_evidence` / `build_cooking_plan` | graph.py:62-63, enrichment.py:92-94 |

- 고정 edge: `generate_plan→validate_plan`(56), `customize→prepare_tools→adapt_appliances`(59-61), `gather_evidence→build_cooking_plan→validate_plan`(64-65), `limited·blocked→validate_plan`(66-67).

### 1.3 Cooking
- 정의 `A/cooking/graph.py:11-57`(`StateGraph(CookingGraphState)`), `compile()` 57. State `A/cooking/state.py:5-29`.
- entry: `START → load_context → validate_plan`(32). END: `build_response`, `reject_request`(56).
- 노드 20개(13-17, 8): `load_context`, `validate_plan`, `validate_event`, `initialize`, `compute_actions`, `validate_proposal`, `build_response`, `reject_request`, `apply_step_event`, `apply_approval_event`, `apply_progress_event`, `apply_check_answer`, `abort_session`, `check_context`, `resolve_image`, `observe_image`, `decide_check`, `apply_check`, `apply_supplied_result`, `check_placeholder`. 가운데 reducer 5개는 같은 함수 `nodes.apply_event`다.

| 조건부 edge | 조건 → 목적지 | 근거 |
|---|---|---|
| `validate_plan` | rejected→`reject_request`, 아니면 `validate_event` | graph.py:33 |
| `validate_event` | rejected·duplicate→`reject_request`; state 없음→`initialize`; appliance_approved·rejected→`apply_approval_event`; appliance_status·timer_elapsed·appliance_started→`apply_progress_event`; check_requested→`check_context`; 그 외 check_*→`apply_check_answer`; abort→`abort_session`; 나머지(task_started·task_completed·view_previous)→`apply_step_event` | graph.py:34-44 |
| `check_context` | 불가→`check_placeholder`; 제공된 결과→`apply_supplied_result`; 아니면 `resolve_image` | graph.py:47-48 |
| `resolve_image`·`observe_image`·`decide_check` | 정상→다음, 거절→`reject_request` | graph.py:49-51 |
| `initialize`·reducer·`apply_check`·`apply_supplied_result`·`check_placeholder` | 정상→`compute_actions` | graph.py:52-53 |
| `validate_proposal` | 정상→`build_response` | graph.py:55 |

- `COOKING_ENGINE` 기본 `graph`, `mock`은 테스트 환경만(`A/cooking/service.py:10-12`). mock은 그래프를 거치지 않는다.

### 1.4 호출 주체

| Backend 함수 | 진입 함수 | 그래프 |
|---|---|---|
| `B/services/text_recognition.py:50-60` (`POST /v1/recognitions/text`, `B/api/main.py:524-526`) | `run_menu_recognition_detailed`(TEXT) (`A/entrypoints.py:41-44`) | Recognition |
| `B/services/recommendations.py:109-119` (`POST /v1/recommendations`, main.py:529-531; 호환 경로 122-146) | 같은 함수(RECOMMEND) | Recognition |
| `B/workers/jobs.py:86-106` `recognize_link` | `run_video_link_recognition` → 내부 DB 조회만 `run_menu_recognition_detailed`(`A/recognition/video_link.py:85-88`) | 일부만 Recognition |
| `B/workers/jobs.py:46-59` `recognize_ingredients` | `run_ingredient_recognition` | 그래프 아님(`A/recognition/service.py:11-43`) |
| `B/workers/jobs.py:62-83` `recognize_dish` | `A/recognition/dish.py:27-52` 직접 | 그래프 아님 |
| `B/services/detailed_planning.py:41-44` (jobs.py:190-191) | `run_plan_detailed`(`A/entrypoints.py:83-96`) | Planning |
| `B/workers/jobs.py:109-114` 메뉴 계획 미리보기 | `run_menu_plan_preview` → `plan_menu` → `run_plan_detailed`(`A/recognition/menu_plan.py:49-64`) | Planning(Recognition 그래프 미경유) |
| `B/services/planning_preview.py:8-15` (jobs.py:192-193) | `run_plan_detailed`(fixture) | Planning |
| `B/workers/jobs.py:194-197` | `agent.run_plan`(`AGENT_MODULE`, 기본 `fixture_agent`; `B/core/config.py:8`) | 기본값이면 그래프 아님. `agent.entrypoints.run_plan`은 항상 예외(`A/entrypoints.py:71-80`) |
| `B/services/agent_cooking.py:48-63` `startable`, `:78-108` `_call` | `start_cooking_session`, `handle_cooking_event`(`A/entrypoints.py:16-32`) | Cooking |

- Backend에서 `kind=IMAGE`·`MENU_ID`·`INGREDIENTS`로 Recognition 그래프를 부르는 곳은 찾지 못했다.
- `run_menu_request`, `run_selected_menu_planning`의 호출처는 playground·scripts뿐이다(grep).

---

## 2. 대응표

상태 약어: 일치 / 이름 다름 / 나뉨·합쳐짐 / 그래프 밖(함수는 있으나 등록 노드 아님) / 미구현 / 코드에만.

### 2.1 Recognition

| LG 노드·분기 (LG 줄) | 실제 노드/함수 | 상태·분기 조건 차이 |
|---|---|---|
| 입력 유형 (67-73) | `validate_input` nodes.py:10-12, graph.py:40 | 이름 다름. 실제 kind는 MENU_ID/TEXT/IMAGE/INGREDIENTS/RECOMMEND(`A/recognition/schemas.py:34-48`). 음식 사진·영상 링크 kind 없음 |
| Vision 품질 및 메뉴 인식 (69), 인식 상태(메뉴) (79-81) | `recognize_dish` dish.py:27-52; jobs.py:62-83 | 그래프 밖. identified→confirm_menu, retake→retake, unclear→search_by_name(jobs.py:79-80). DB 검색 자동 연결 없음 |
| 사용자 메뉴 확인 (80) | 없음 | 미구현(앱이 응답을 받아 재요청) |
| 지원 콘텐츠 판단·원본 영상 분석 (70, 82) | video_link.py:48-83 | 그래프 밖 |
| 지원 안내 및 직접 입력 (83) | jobs.py:92-96 실패 메시지 | 그래프 밖. API는 instagram 링크도 받으나(`B/services/menu.py:37-43`) 분석은 `VIDEO_UNSUPPORTED`. 직접 입력 전환 노드 없음 |
| 의도 및 조건 분석 (71, 84-87) | `inspect_text` nodes.py:54-121 | 이름 다름·합쳐짐(제목 검색 포함). 짧은 메뉴명은 LLM 없이 제목 검색(58-62). MENU는 `exact_lookup`이 아니라 `inspect_text` 안에서 검색 |
| 추가 질문 (86) | `RECOMMENDATION_DETAILS_REQUIRED`(nodes.py:117-118), `WAIT_INPUT`(recommendation_nodes.py:21-22) | 미구현(노드 아님, END 후 새 요청) |
| 안내 후 종료 (87) | `finalize` + `UNRELATED_INPUT`(nodes.py:56-57, 119-121), `OUT_OF_SCOPE`(recommendation_nodes.py:19-20) | 합쳐짐 |
| Vision 품질 및 재료 인식 (72) | `inspect_image`+`validate_vision`(nodes.py:158-164) | 나뉨. `validate_vision`은 값을 그대로 돌려줌. 운영 Worker는 그래프를 거치지 않음 |
| 인식 상태(재료) (88-90), 재촬영 요청 (81, 90) | 결과 필드 `SUCCESS/RETAKE_REQUIRED/NOT_INGREDIENT`(schemas.py:30) | 분기 edge·대기 노드 미구현 |
| 사용자 재료 확인·추가 확인 (73, 88-89, 103) | 없음 | 미구현(클라이언트 확인 후 RECOMMEND 호출) |
| 필수 재료 지정 또는 전체 활용 (103) | `recommendation_prepare` 23-27 `WAIT_INPUT`+modes | 합쳐짐. 재료 2개 이상이고 mode 없을 때만 |
| 재료 정규화 (104) | `recommendation_prepare` 17-18 | 합쳐짐 |
| DB 재료 조합 검색 (104) | `recommendation_retrieve`; retrieval.py:70-90 | 이름 다름. 조합 검색이 아니라 단계 있는 레시피 전체를 읽음 |
| 필수 조건·역할 필터, 활용도·충족도, 정렬 (104) | `recommendation_rank`; engine.py:161-327 | 합쳐짐 |
| 선택적 인기도·LLM 검토 (104) | 인기도는 `rank`, 검토는 `recommendation_review` | 나뉨. 둘 다 기본 꺼짐(recommendation_nodes.py:38, recommendation_review.py:23) |
| 추천 후보 존재 (98-99) | `rank` 66, `finalize` 93 | 분기 없음. `REVIEW_REQUIRED`, `WAIT_INPUT` 상태가 추가로 있음 |
| 동일 메뉴·별칭 검색 (63, 79) | `inspect_text`/`exact_lookup` | 나뉨 |
| 동일 메뉴 검색 결과 (91-95) | `validate_candidates`(nodes.py:167-177)→`finalize`(180-193) | 분기 노드 없음. DB 장애는 예외(graph.py:70-71) |
| 구성 요리별 후보 (92) | `db_lookup` video_link.py:31-45; menu_flow.py:106-118 | 그래프 밖. NO_MATCH, 단어 2개 이상, uncertain=False일 때만 |
| 웹 레시피 탐색·Tavily·LLM 구조화·외부 레시피 (93-97) | `find_external_recipe` external_recipe.py:380-565; menu_plan.py:20-46 | 그래프 밖. 앱에서는 `menu-plans` 미리보기 경로에서만 |
| 조건 변경·후보 없음 / 조회 오류 / 레시피 확보 실패 (94-97) | status `NO_MATCH`·`LIMITED` / `CATALOG_UNAVAILABLE` 예외 / status `NOT_FOUND`·`INSUFFICIENT`·`UNAVAILABLE` | 노드 아님 |
| 메뉴 후보 반환 (105) | `finalize`, `recommendation_finalize` | 이름 다름 |
| 사용자 메뉴 선택, Planning 전달 (105) | 없음 | 미구현(`POST /v1/sessions`의 `recipe_ids`) |
| — | `validate_candidates`(DB 버전 재검증, retrieval.py:148-177), `retrieve_candidates`(벡터) | 코드에만 |

### 2.2 Planning

| LG 노드·분기 (LG 줄) | 실제 노드/함수 | 상태·분기 조건 차이 |
|---|---|---|
| Recognition 결과, 레시피 출처 (131, 147-148) | `load_context`, `resolve_recipes` | 출처 분기 없음. 저장소 구현이 DB/인라인을 고름(`A/planning/repository.py:109-118, 179-190`) |
| DB 원본 조회 / 외부 원문 (136) | `resolve_recipes` nodes.py:36-95 | 합쳐짐 |
| Planning 입력 구성 (132, 136) | `load_context` nodes.py:19-33 | 이름 다름 |
| 기준 인분 존재 (149-150) | `customize_recipes` 104-105; autogen.py:196-201 | 분기 없음. 없으면 `BASE_SERVINGS_UNKNOWN` 이슈 |
| 기준 인분 사용자 확인 (151) | 없음 | 미구현. 대기 없음 |
| 정보 부족 상태 유지 (152) | 이슈 목록 | 노드 아님. 계획은 계속 생성되나 LIMITED |
| 재료 분량 계산 (149) | `customize_recipes` 98-115; autogen.py:211-217 | 합쳐짐 |
| 검수된 상세 조리 데이터 (153-154) | `route_recipes` | 조건 다름: `auto_generate`면 검수 데이터를 읽지 않고(nodes.py:43) `generate_plan` 우선 |
| 기존 조리 데이터 활용 (153) | `customize_recipes` | 이름 다름 |
| LLM 조리 단계 구조화·생성 (154) | `structure_recipe` / `generate_plan` | 나뉨. `structure_recipe` 결과는 `LLM_EXTRACTED_UNVERIFIED` 이슈가 붙어 READY 불가(enrichment.py:32) |
| 사용자 조건 반영 (139) | `customize_recipes` 132-140; autogen.py:316-317 | 합쳐짐 |
| 조리 도구 및 가전 설정 (139) | `prepare_tools`, `adapt_appliances`(+`gather_evidence`) | 나뉨. 자동 생성 경로는 `appliance_settings=[]`와 안내만(autogen.py:424-436) |
| 순서·의존성·병행 (139) | `build_cooking_plan` nodes.py:233-236; autogen.py:403-410 | 나뉨 |
| 원카드 데이터 구성 (139) | `validate_plan`의 `CookingPlan` 생성 274-283 | 합쳐짐 |
| 원문·계산 검증, 안전 조건 검증, 계획 판정 (140, 155-157) | `validate_plan` nodes.py:258-284; validator.py:74-82 | 합쳐짐. READY/LIMITED/BLOCKED 분기 edge 없음 |
| 실행 가능한 계획 데이터, Backend 실행 계약 (141, 158-159) | `B/services/detailed_planning.py:63-66`, `agent_cooking.py:48-63` | 그래프 밖(Backend) |
| 계획 미리보기 (159) | `B/services/jobs.py:82-83`(`plan_failed`+`planning_result`) | 이름 다름. 별도로 `menu-plans` 미리보기(`executable: False`, app_planning.py:38) |
| 참고 영상 검색→선별→정보 (163) | `GET /v1/reference-video`(`B/services/reference_video.py:19-44`) | Planning에 없음(grep 0건). `Cooking 전달`에도 포함되지 않음 |
| — | `blocked`(입력 오류), `limited`(검수 데이터 없음), `gather_evidence` | 코드에만. `limited`/`blocked` 노드는 LG의 LIMITED/BLOCKED 안내 노드와 다름. 앱 상세 경로는 `evidence_calls=0`, web 없음(detailed_planning.py:37-43)이라 `gather_evidence`에 도달하지 않음 |

### 2.3 Cooking

| LG 노드·분기 (LG 줄) | 실제 노드/함수 | 상태·분기 조건 차이 |
|---|---|---|
| 실행 승인된 계획, 조리 세션 시작 (177) | `load_context`, `validate_plan`, `initialize`(engine.py:81-87) | 나뉨 |
| 현재 실행 가능 원카드 선택 (177) | `compute_actions` engine.py:247-271; Backend `_start_next` agent_cooking.py:146-155 | 나뉨 |
| 단계 안내 및 음성 재생 (177) | `build_response`; 음성은 `POST /v1/cooking-speech` | 음성은 그래프 밖 |
| 가전 사용 여부 (177, 203-204) | `task.appliance_setting_ref` | 분기 노드 없음 |
| ThinQ 실제 상태 조회 (178) | 없음 | 미구현 |
| 가전 설정안 제시 (178) | `pending_approvals`(engine.py:267-270) | 합쳐짐 |
| 사용자 승인 (178, 205-206) | `apply_approval_event`; engine.py:118-137 | 대기 노드 아님(이벤트) |
| 설정 명령 전송 Mock (179) | `Command(transport='MOCK')` 제안(engine.py:132-137, schemas.py:207-218) | 전송 코드 없음. Backend는 `proposed_commands`를 읽지 않음 |
| 수동 조리 안내→사용자 조리 수행 (180, 206) | notice + `APPLIANCE_REJECTED_REPLAN_REQUIRED`(engine.py:124-128) | 불일치. 미승인 작업은 `task_started`가 `SETTINGS_NOT_APPLIED`로 거절(engine.py:108-109) |
| 사용자 조리 수행 (179-181) | 없음 | 호출과 호출 사이 |
| 사용자 상호작용 (189-191) | `validate_event`+`route` | 입력은 음성·텍스트가 아니라 정형 이벤트 12종(schemas.py:151-152) |
| 요청 의도 분석, 안내·상태 조회 (189) | `answer_question` dialogue.py:97-108 | 그래프 밖, Backend 미연결(playground·tests만 호출). 앱은 `cooking_voice.py:18-31`, `sessions.py:75-88` 규칙 |
| 명시적 완료 의도→완료 검증 (189) | 없음 | 불일치. dialogue는 `suggested_event`만 제안(233-234), Backend voice-intent는 `next_step/cooking_question/no_action` |
| Vision 품질·상태 관찰 (190) | `resolve_image`+`observe_image` | 나뉨. 앱의 agent 세션은 사진 거절(sessions.py:140-141) |
| 사진 품질, 상태 판단 가능, 코드 기반 상태 판단 (192-197) | `decide_check`, `apply_check` | 합쳐짐. 분기가 아니라 `assessment` 값(check_flow.py:188-216) |
| 재촬영 요청 (193) | `RETAKE_REQUIRED` | 대기 노드 아님 |
| 추가 질문·측정 요청 (195) | 결과의 `user_question`(check_flow.py:185) | 노드 아님 |
| 보정 방법 안내 (197, 200) | notices·extension 제안 | 노드 아님 |
| 정상→완료 조건 검증 (196) | 자동 연결 없음 | 불일치. 사용자의 `check_confirmed`(ACCEPT_COMPLETION)가 있어야 `complete`(engine.py:221-225) |
| 완료 조건 검증, 안전·완료 충족 (198-200) | `apply_step_event`→`complete` engine.py:203-211 | 합쳐짐. 조건: active, 시작 확인, `min_elapsed_sec`, 필수 확인, 가전 종료(`appliance_finish_required`) |
| Backend 단계 완료 반영 (199) | agent_cooking.py:97-108, 137-143 | 그래프 밖 |
| 남은 단계 (201-202) | engine.py:198-199 | 분기 노드 아님 |
| 조리 완료 및 이력 저장 (202, 213) | `session_status='finished'`; `sessions.py:245-257`, `275-281` | 나뉨. finish·save는 별도 요청, 저장은 동의 필요(main.py:374-381) |
| — | `validate_plan`, `validate_proposal`, `reject_request`, `apply_progress_event`(타이머·가전 시작·상태), `abort_session`, `check_placeholder`, `apply_supplied_result` | 코드에만 |

---

## 3. LG "코드에서 확인할 점" 9개

**1) 실제 그래프 구조 (P0)** — 독립 그래프 3개, 상위·서브그래프 없음. 세 단계를 잇는 것은 클라이언트의 연속 API 호출이다. 근거: §1.

**2) 사용자 대기 (P0)** — interrupt/checkpointer/resume 없음. API 재호출 방식이다.
- 세 그래프 모두 `compile()`에 checkpointer 없음(recognition graph.py:51, planning 69, cooking 57; cooking graph.py:1 주석).
- Recognition: 매 호출 새 state(graph.py:64). 추천은 `request_context_id/revision`을 Backend가 관리(recommendations.py:40-99), 응답 `WAIT_INPUT`.
- Planning: 대기 없음. `replan`은 servings·preferences만 받는다(`B/schemas/contracts.py:203-205`, sessions.py:106-135). 기준 인분(`base_servings`)은 새 세션 생성 때만 넣을 수 있고(contracts.py:58-70), `plan_failed` 세션은 먼저 취소해야 새로 만들 수 있다(sessions.py:35-40, 262).
- Cooking: Backend가 `session['_cooking']['state']`를 보관하고 매번 넘긴다(agent_cooking.py:74, 86-94).
- RETAKE와 추가 입력은 별개: RETAKE는 완료된 photo job의 `next_action`이고 `retake_of_job_id`로 새 업로드(sessions.py:152-165, 최대 2회). 추가 입력은 `waiting_input`+`answer_submitted`로 같은 job을 `resume=True` 재큐(sessions.py:221-238, jobs.py:205-210). 이 resume 대상은 `AGENT_MODULE`의 `resume_photo_check`(기본 fixture)이며 LangGraph resume이 아니다.

**3) 그래프 전달 객체 (P0)** — 앱 경로에서 Recognition→Planning은 `recipe_ids`만 넘어간다.
- Recognition 출력 `MenuRecognitionOutput`: status, ingredient_result, candidates[dish_id, recipe_id, recipe_version, menu_name, matched/additional_ingredients, retrieval_method, cosine_distance, review_status], issues, statistics, execution_trace(`A/recognition/schemas.py:81-100`). 문장 검색 앱 응답은 status/items/issues/message/safety_notice(text_recognition.py:34-47).
- Planning 입력 `PlanningRequest`: recipe_ids(1~2), servings(1~4), preferences, appliance_ids, guide_mode, job_id, session_id, task_id, auto_generate, base_servings(contracts.py:36-70, `A/planning/schemas.py:15-28`). `recipe_version`·외부 원문·출처·검증 상태 필드 없음. 버전 고정 입력 `SelectedMenuInput`(`A/recognition/planning.py:14-21`)은 playground·scripts만 사용.
- Planning 출력 `DetailedPlanningOutput`: contract_version `planning-3.0`, task_drafts, plan(`CookingPlan` schemas.py:168-200), plan_status, execution_trace(203-214). Backend가 `start_allowed` 추가(contracts.py:411-426).
- Cooking 입력 `StartInput`: session_id, plan_id, plan_version, plan(=start_allowed 제거), context{data_origin, capacities, task_source_refs}; 이벤트는 state, event, receipt 추가(`A/cooking/schemas.py:17-20, 193-204`; agent_cooking.py:23-45). 참고 영상 필드 없음.

**4) 실행 승인 (P0)** — READY는 이슈 0건 + live + 작업 있음. `start_allowed`는 기능 플래그 + READY + Cooking 시작 dry-run 수락.
- `classify`(`A/planning/validator.py:74-82`): error/system 이슈가 있거나 작업이 없으면 BLOCKED(단, 작업이 없고 이슈가 모두 limitation이면 LIMITED). 그 외에 fixture 모드이거나 이슈가 하나라도 있으면 LIMITED. 나머지 READY. 모델 불변식 schemas.py:193-200.
- `startable`: `AGENT_COOKING_ENABLED` 및 READY, 이후 `start_cooking_session` 수락(agent_cooking.py:48-63; 저장 안 함).
- Cooking 쪽 추가 게이트: execution_ready, data_mode live, 이슈 없음, 구조 검증, 등록 가전, 조리 정책(검수 `recipe.cooking` 또는 자동 생성 handoff)(`A/cooking/validator.py:131-154, 93-120`).
- 사용자 시작: `POST /v1/sessions/{id}/start` → sessions.py:91-96 → agent_cooking.py:158-164(버전 확인, state ready).

**5) Cooking 상태 (P0)**
- 음성 완료 의도 분기: 앱에 없음(2.3 표).
- 정상 관찰과 완료 구분: 구분됨. 사진 결과는 단계 상태를 바꾸지 않고 확인 대기로 기록(check_flow.py:188-216), 완료는 사용자 확인 후 `complete`.
- 병행 단계: Agent는 의존성·자원이 맞으면 복수 active 허용(engine.py:63-78). Backend는 active가 있으면 다음을 시작하지 않는다(agent_cooking.py:148-149).
- 버전: 필드명은 `task_version`이 아니라 `task_revision`, 세션은 `plan_version`. 불일치 시 `TASK_REVISION_CONFLICT`(validator.py:238-248). Backend는 Agent 버전·revision 비교 후 저장(agent_cooking.py:100-107). Agent `plan_version`과 세션 `plan_version`은 별도.
- 중복 방지: Backend의 `Idempotency-Key`·`event_id` receipt(main.py:186-232, 314-318)와 세션 버전 검사(sessions.py:193-194). Agent의 `receipt` 중복 판정(events.py:7-12)은 Backend가 receipt를 넘기지 않아 앱 경로에서 쓰이지 않음(agent_cooking.py:89-94).

**6) 안전·가전 (P0)**
- 측정값: 현재 코드는 측정을 요구한다. 생성(autogen.py:303-314, 415-418), 검증(validator.py:81-83, 166-168, 200-202), 입력(engine.py:190-195), Backend(agent_cooking.py:115-116, 175-178). D-001·D-002 미반영. 서버 최소 시간 검사는 있으나(engine.py:206) 자동 생성 정책 값은 0(autogen.py:415; validator.py:85가 0이 아니면 거절).
- 가전 승인·Mock: Agent에 승인 이벤트와 MOCK Command 제안은 있으나 앱 경로는 `task_completed`만 받는다(sessions.py:196-198). 승인·설정 결과·가전 시작 이벤트를 만드는 Backend 코드가 없다. `[정적 추론]` 가전 설정이 있는 작업이 포함된 검수 계획은 `_start_next`가 그 작업을 시작하지 못한다(engine.py:265). 그런 데이터가 실제로 있는지는 `[미확인]`.
- ThinQ 조회 실패 처리: ThinQ 호출 코드 자체가 없어 실패 처리도 없다. 확인된 흔적은 DB 컬럼·플래그(`A/planning/repository.py:152-172`)와 연결 상태 값 `not_connected/status_only`(contracts.py:245). `appliance_status` 이벤트는 `trusted_appliance_event`가 필요한데(engine.py:147) Backend는 전달하지 않는다(agent_cooking.py:94).
- 가전 중단: `sessions.cancel`은 Agent `abort`를 부르지 않고 세션만 취소한다(sessions.py:260-272).

**7) 검색 정책 (P1)**
- 벡터: 특정 메뉴 문장 검색은 앱 저장소에서 벡터를 호출하지 않는 경로로 읽힌다(§1.1) `[정적 추론]`. 추천에서 `semantic_query`가 있을 때 호출(retrieval.py:80-87). 규칙으로 해석 못 한 preference는 자동으로 semantic_query가 된다(recommendation_schemas.py:35-42).
- 동일 메뉴: `title_order(...)[0] <= 1`(menu_plan.py:14-17, menu_flow.py:36-38). `title_order` 본문(quality.py)은 열지 않음 `[미확인]`.
- 점수·구간: `coverage_weight*충족 + utilization_weight*활용`, tier는 policy(engine.py:248-251). `policy.json` 수치는 열지 않음.
- 정렬(engine.py:303-317): 제약 확인 필요 여부 → tier → 역할 근거(trust) → [ALL_AVAILABLE이면 핵심 일치 수] → 인기도 → 점수 → recipe_id. semantic_query가 있으면 tier·취향·의미 점수 우선. 알레르기 미확인 후보는 분리(319-321).
- 취향 단독: 재료가 없어도 semantic_query 또는 인기도 활성 시 검색(recommendation_nodes.py:39-43). semantic_query 없는 알려진 취향어만 있고 인기도가 꺼져 있으면 `WAIT_INPUT`.
- LLM 검토: `RECOGNITION_LLM_REVIEW_MODE` 기본 OFF, CONDITIONAL/ALWAYS, 최대 10건(recommendation_review.py:22-32). 배포 설정값은 `[미확인]`.

**8) 외부 데이터 (P1)**
- 링크: API 허용 호스트 youtube 4종+instagram 2종(menu.py:37-43), 분석은 YouTube만(video_link.py:48-63). `VIDEO_LINK_RECOGNITION_ENABLED` 필요(jobs.py:184).
- 웹 레시피: 미검수(`external_unreviewed`, external_recipe.py:542; app_planning.py:36), DB에 쓰지 않음(menu_plan.py:3-6, menu_flow.py:6). DB 축적 시점 코드는 찾지 못함.
- 영상 검색 실패 격리: 별도 GET 엔드포인트라 계획 판정에 영향 없음(reference_video.py:33-46, main.py:559-561).

**9) 문서·배포 (P1)** — 등록 노드 13/12/20. `A/recommendation/`은 존재. `code/docs/oneshot-onecook-plan.md`는 없음(Glob 0건, `code/docs/` 해당 경로 기준). `AGENT_MODULE` 코드·compose 기본값은 `fixture_agent`(config.py:8, `code/backend/compose.yaml:8`). 최신 main·CI·ECR·배포 환경은 `[미확인]`.

---

## 4. LG와 코드가 어긋나는 것

| LG 줄 | LG 서술 | 코드 |
|---|---|---|
| 7, 16, 20-24 | 세 그래프가 순서대로 이어짐 | 독립 호출. 연결 edge 없음. 상위 그래프 유무는 "없음"으로 확정 가능 |
| 49 | 외부 레시피 원문·출처·검증 상태를 Planning에 전달 | 앱 세션 입력은 recipe_ids만(contracts.py:36-70). 외부 원문은 `menu-plans` 미리보기에서만 쓰이고 실행 불가 |
| 50, 163 | Cooking 전달·미리보기에 참고 영상 포함 | 영상은 별도 GET. Planning·Cooking 입력에 없음 |
| 56 | 사진은 두 그래프에 들어오며 품질 확인을 거침 | 음식·재료 사진은 그래프 밖 함수(jobs.py:46-83). agent 조리 세션은 사진 거절(sessions.py:140) |
| 60, 69-70 | 5종 입력이 Recognition 그래프에 진입 | 음식 사진·영상 링크는 그래프 kind가 아님 |
| 62, 93 | 그래프가 동일 메뉴 없고 웹 허용 시 외부 탐색 | 그래프는 웹 탐색 없음(menu_flow.py:3-4) |
| 80, 92 | 불명확→사용자 확인→검색 / 복합 메뉴→구성 후보 | dish unclear는 search_by_name으로 끝남. 구성 후보는 영상 링크·`run_menu_request` 경로만 |
| 85 | 추천 요청→재료 정규화 또는 취향 추천 | TEXT의 RECOMMEND는 `RECOMMENDATION_DETAILS_REQUIRED`로 종료(nodes.py:117-118) |
| 104 | DB 재료 조합 검색 | 전체 레시피 로드 후 코드 점수화(retrieval.py:70-90) |
| 109 | 정확·별칭 → 필요 시 벡터 → 동일 검증 | 앱의 특정 메뉴 검색은 벡터에 도달하지 않음 `[정적 추론]` |
| 112 | tier, 인기도, 종합 점수, 식별자 | tier 뒤 역할 근거(trust)와 (모드별) 핵심 일치 수가 인기도보다 앞(engine.py:317) |
| 118, 167 | 사용자 대기 노드들 | 그래프에 대기 노드 없음 |
| 120 | `조건 변경…` → 향후 확장 점선 | 해당 노드 없음. `NO_MATCH` 상태 |
| 136, 147-148 | 레시피 출처 분기 | 분기 없음 |
| 138, 153-154 | 검수 데이터 충분하면 기존 데이터 | `auto_generate`면 검수 데이터를 건너뛰고 생성(nodes.py:43, enrichment.py:13-15) |
| 150-151, 167 | 기준 인분 없음→사용자 확인 대기 | 대기 없음. 이슈 기록 후 LIMITED |
| 155-159 | 계획 판정 분기 노드 | 상태 값. `validate_plan → END` |
| 177-181, 203-204 | 가전 사용 분기·ThinQ 조회 | 분기 노드·ThinQ 호출 없음 |
| 180, 206 | 미승인→수동 조리 수행 | 해당 작업 시작 불가(engine.py:108-109, 128) |
| 183 | 상태 조회는 ThinQ 실제 API 경로, 실패 시 수동 안내 | 미구현 |
| 189 | 음성·텍스트→의도 분석→(완료 의도면) 완료 검증 | 그래프·앱 경로에 없음 |
| 196 | 정상 판단→완료 조건 검증 | 사용자 확인 이벤트가 있어야 함 |
| 214, 202 | 이력 저장까지 그래프 종료 | 저장은 Backend의 별도 finish/save |
| 239 | 승인 뒤에만 명령 전송, 조회는 ThinQ 실제, 전송은 Mock | 제안 객체만 있고 전송·조회 없음 |
| 10 | `docs/oneshot-onecook-plan.md` 후보 | 해당 경로에 파일 없음 |
| 272 | PR #134 병합 여부 미확인 | decisions.md는 기준 00583c3에서 #134(12/10)를 언급. 병합 상태 자체는 이번에 확인하지 않음 `[미확인]` |

### D-001(·D-002)로 고쳐야 할 LG 문장

| LG 줄 | 내용 | 방향 |
|---|---|---|
| 34 | 도식 `재촬영·측정·보정·계속 조리 안내` | "측정" 삭제, 사용자 확인 |
| 195 | `사용자 추가 질문·측정 요청` | "측정 요청" 삭제 |
| 208 | 완료에 필요한 "측정값" / "사진만으로 중심온도…" / "안전 하한 별도 검증" | 측정값 삭제, "사용자 안전 확인 + 서버 안전 최소 시간". 사진만으로 속까지 익음을 확정하지 않는다는 원칙은 유지 |
| 212 | 대기 `사용자 추가 질문·측정 요청` | 같음 |
| 236 | `추가 질문·측정 요청` | 같음 |
| 257 | 사진 처리 결과 `추가 측정` | 삭제·교체 |
| 271 | 중심온도 입력 검증, 70℃ 거절·78℃/65초 통과 | D-001 이전 기록임을 표시하거나 삭제 |
| 283 | 확인 항목 `측정값 검증` | 사용자 안전 확인·최소 시간 검증으로 |
| 293 | 수용 기준 `추가 측정` | 삭제 |

(LG:112의 "측정값"은 인기도 측정값이라 대상 아님.) D-002의 안전 최소 시간 값과 기산 이벤트는 decisions.md에서 아직 정해지지 않았다.

## Decisions and why

결정 없음. D-001·D-002는 기존 결정을 대조에만 사용했다. "그래프 밖"은 함수가 존재하지만 `add_node`에 등록되지 않은 경우를 "미구현"과 구분하려고 둔 표기다.

## Verification

**직접 연 것**: LG 전체; `audit/decisions.md`; `audit/reports/T-C1.md` 앞 60줄(근거로 쓰지 않음); `A/entrypoints.py`; 세 `graph.py`와 `state.py`; recognition `nodes, recommendation_nodes, recommendation_review, recommendation_schemas, menu_flow, menu_plan, app_planning, planning, video_link, retrieval, schemas, service, dish`; `external_recipe` 380-567; `recommendation/engine.py`; planning `nodes, enrichment, schemas, validator`, `autogen` 180-486; cooking `nodes, engine, schemas, validator, events, service, check_flow, dialogue`; `B/` `workers/jobs.py`, `services/{agent_cooking, detailed_planning, planning_preview, sessions, jobs, menu, recommendations, text_recognition, cooking_voice, fixture_agent, reference_video, reference_photo}`, `api/main.py`, `schemas/contracts.py` 25-485; `cooking-session-contract.md` 200-241.

**검색(grep)으로만 확인**: ThinQ 호출 부재, 진입 함수 호출처, `answer_question` 호출처, planning의 영상 코드 부재, `proposed_commands`·`trusted_appliance_event` 미사용(`B/`), config 플래그, `planning/repository.py`.

**하지 않은 것**: 코드·테스트 실행, 네트워크·DB·gh, `.env*`·`private/`·infra·data-research 열람.

## Unfinished (확인 못 한 것)

- `check_rules.py`, `check_schemas.py`, `recognition/{quality, vision, images, runtime}.py`, `planning/{scheduler, parallel, appliances, utensils}.py`, `appliance/`, `evidence/`, `llm/`, `policy.json`, `safety_rules.json`을 열지 않았다. 사진 판정의 세부 분기, 점수 가중치·tier·벡터 거리 임계치, `title_order` 규칙은 미확인.
- Flutter는 키워드 검색만 했다. `next_step` 음성 의도가 `task_completed`로 이어지는지, 참고 영상 표시 위치는 미확인.
- 계약 문서(`code/docs/contracts/`) 전체 대조는 하지 않았다.
- 실제 DB에 `recipe.cooking`·가전 요구 데이터가 있는지, 배포 환경의 기능 플래그·`AGENT_MODULE` 값은 미확인.
- `[정적 추론]` 표시 항목(벡터 미도달, 가전 작업 시작 불가)은 실행으로 확인하지 않았다.

## Next

1. LG를 고칠 때 "논리 노드"와 "등록 노드" 열을 나누고 §2 대응표를 부록으로 넣을지 안지성이 판단.
2. 담당 확인이 필요한 간극: 가전 승인·ThinQ·Mock 전송(Backend 미연결), 음성 의도→완료, Recognition→Planning의 버전·외부 원문 전달, 기준 인분 보완 동선(`replan`에 필드 없음).
3. 가전 작업이 있는 검수 계획의 앱 진행 가능 여부와 벡터 미도달을 로컬 테스트로 확인.
