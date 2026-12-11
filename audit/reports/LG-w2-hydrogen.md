`LangGraph_설계_설명서_v1.1.md`(이하 LG)와 기준 코드(`repos/one-shot-one-cook-audit/code/`, 00583c3) 대조 결과를 정리합니다. (모든 코드 경로는 `repos/one-shot-one-cook-audit/code/` 기준)

---

## 1. 그래프 구조 사실

### 상위 그래프·그래프 수
- **상위 그래프(Supergraph) 및 서브그래프 없음.** 3개의 독립된 `StateGraph`가 각각 별도 진입 함수로 1회 스트리밍 실행된다.
  1. **Recognition Graph**: `backend/agent/recognition/graph.py:14-51` (`build_graph`) → `recognize_menu` / `recognize_menu_state` (`graph.py:54-73`)
  2. **Planning Graph**: `backend/agent/planning/graph.py:15-69` (`build_graph`) → `run_planning` (`graph.py:72-91`)
  3. **Cooking Graph**: `backend/agent/cooking/graph.py:11-57` (`build_graph`) → `execute` (`graph.py:63-71`)
- **참고(그래프 외부 순수 함수/서비스)**: 식재료 사진 단독 인식(`recognition/service.py:11-43`), 유튜브 링크 인식(`recognition/video_link.py:66-95`), 메뉴 요청 오케스트레이션(`recognition/menu_flow.py:60-138`), 메뉴 계획 미리보기(`recognition/app_planning.py:51-56`), 조리 중 음성 질의(`cooking/dialogue.py:97-108`)는 `StateGraph`가 아닌 일반 파이썬 함수다.

### 그래프별 Entry / END / 등록 노드 / 조건부 Edge
1. **Recognition Graph** (`backend/agent/recognition/graph.py:15-51`)
   - **Entry**: `START` → `validate_input` (`graph.py:39`)
   - **END**: `finalize` → `END`, `recommendation_finalize` → `END` (`graph.py:45, 50`)
   - **등록 노드(13개)**: `validate_input`, `inspect_text`, `exact_lookup`, `retrieve_candidates`, `inspect_image`, `validate_vision`, `validate_candidates`, `finalize`, `recommendation_prepare`, `recommendation_retrieve`, `recommendation_rank`, `recommendation_review`, `recommendation_finalize` (`graph.py:16-30`)
   - **조건부 Edge(4개)**:
     - `validate_input`: `request.kind` 매핑(`MENU_ID`→`exact_lookup`, `TEXT`→`inspect_text`, `IMAGE`→`inspect_image`, `INGREDIENTS`/`RECOMMEND`→`recommendation_prepare`) (`graph.py:40`, `nodes.py:10-12`)
     - `inspect_text`: `state['route']` (`finalize` / `validate_candidates` / `recommendation_prepare` / `retrieve_candidates` / `exact_lookup`) (`graph.py:41`, `nodes.py:54-121`)
     - `exact_lookup`: `state['route']` (`validate_candidates` / `retrieve_candidates`) (`graph.py:42`, `nodes.py:128-135`)
     - `recommendation_prepare`: `state['route']` (`recommendation_finalize` / `recommendation_retrieve`) (`graph.py:46`, `recommendation_nodes.py:8-46`)

2. **Planning Graph** (`backend/agent/planning/graph.py:36-69`)
   - **Entry**: `START` → `load_context` (`graph.py:51`)
   - **END**: `validate_plan` → `END` (`graph.py:68`)
   - **등록 노드(12개)**: `load_context`, `resolve_recipes`, `customize_recipes`, `prepare_tools`, `adapt_appliances`, `build_cooking_plan`, `validate_plan`, `limited`, `blocked`, `structure_recipe`, `gather_evidence`, `generate_plan` (`graph.py:37-48`)
   - **조건부 Edge(4개)**:
     - `load_context`: `state["input_valid"]` 참→`resolve_recipes`, 거짓→`blocked` (`graph.py:52-53`)
     - `resolve_recipes`: `route_recipes(s, runtime)` (`enrichment.py:12-21`) → `generate_plan` / `customize_recipes` / `structure_recipe` / `limited` (`graph.py:54-55`)
     - `structure_recipe`: `state["extraction_usable"]` 참→`customize_recipes`, 거짓→`limited` (`graph.py:57-58`)
     - `adapt_appliances`: `needs_evidence(s, runtime)` (`enrichment.py:92-94`) 참→`gather_evidence`, 거짓→`build_cooking_plan` (`graph.py:62-63`)

3. **Cooking Graph** (`backend/agent/cooking/graph.py:12-57`)
   - **Entry**: `START` → `load_context` (`graph.py:32`)
   - **END**: `build_response` → `END`, `reject_request` → `END` (`graph.py:56`)
   - **등록 노드(20개)**: `load_context`, `validate_plan`, `validate_event`, `initialize`, `compute_actions`, `validate_proposal`, `build_response`, `reject_request`, `apply_step_event`, `apply_approval_event`, `apply_progress_event`, `apply_check_answer`, `abort_session`, `check_context`, `resolve_image`, `observe_image`, `decide_check`, `apply_check`, `apply_supplied_result`, `check_placeholder` (`graph.py:13-17`)
   - **조건부 Edge(16개)**:
     - `validate_plan`: `rejected`→`reject_request`, 아니면 `validate_event` (`graph.py:33`)
     - `validate_event`: `route(state)` (`graph.py:34-44`) → `rejected`/`duplicate`면 `reject_request`, `old_state is None`이면 `initialize`, 아니면 `event.type`에 따라 `apply_approval_event` / `apply_progress_event` / `check_context` / `apply_check_answer` / `abort_session` / `apply_step_event`
     - `check_context`: `ok(...)`로 `rejected`면 `reject_request`, `not check['available']`→`check_placeholder`, `check['supplied'] is not None`→`apply_supplied_result`, 그 외 `resolve_image` (`graph.py:47-48`)
     - `resolve_image`→`observe_image`→`decide_check`→`apply_check`: 각각 `ok(next)` (`graph.py:49-51`)
     - `initialize`, 5개 reducer, `apply_check`, `apply_supplied_result`, `check_placeholder` → 모두 `ok('compute_actions')` (`graph.py:52-53`)
     - `validate_proposal` → `ok('build_response')` (`graph.py:55`)

### 호출 주체 (Backend → `entrypoints.py` → 그래프)
| Backend 호출부 | `entrypoints.py` 진입 함수 | 실제 호출 대상 |
| --- | --- | --- |
| `app/services/text_recognition.py:51-60` (`POST /v1/recognitions/text`, `main.py:524-526`) | `run_menu_recognition_detailed` (`41-44`) | Recognition Graph (`TEXT`) |
| `app/services/recommendations.py:110-117` (`POST /v1/recommendations`, `main.py:529-531`) | `run_menu_recognition_detailed` (`41-44`) | Recognition Graph (`RECOMMEND`) |
| `app/workers/jobs.py:48-54` (`kind='ingredients_photo'`) | `run_ingredient_recognition` (`35-38`) | `recognition/service.py:11` (비그래프) |
| `app/workers/jobs.py:62-83` (`kind='dish_photo'`) | *(entrypoints 미경유)* | `recognition/dish.py:recognize_dish` 직접 호출 |
| `app/workers/jobs.py:87-91` (`kind='link'`) | `run_video_link_recognition` (`54-57`) | `recognition/video_link.py:66` (내부에서 `run_menu_recognition_detailed` 호출) |
| `app/workers/jobs.py:110-114` (`type='menu_plan'`, `main.py:619-624`) | `run_menu_plan_preview` (`65-68`) | `recognition/app_planning.py:51` → `menu_plan.py:49` → `run_plan_detailed` |
| `app/workers/jobs.py:190-191` → `app/services/detailed_planning.py:41-44` | `run_plan_detailed` (`83-96`) | Planning Graph (`run_planning`) |
| `app/workers/jobs.py:194-197` (비상세 `plan`) | `run_plan` (`77-80`) | `run_planning` 후 `to_backend_output`에서 `PlanningContractNotSupported` 발생(`71-74`) |
| `app/services/agent_cooking.py:48-63, 78-94` (`start`/`events`, `main.py:309-318`) | `start_cooking_session` (`16-19`), `handle_cooking_event` (`22-32`) | Cooking Graph (`cooking/service.py:8` → `cooking/graph.py:63`) |
| *(Backend 미연결)* | `run_menu_request` (`47-51`), `run_selected_menu_planning` (`60-62`) | `recognition/menu_flow.py:60`, `recognition/planning.py:42` |

---

## 2. LG ↔ 코드 대응표 (노드 및 분기)

### Recognition (LG:65-122)
| LG 노드 (LG:줄) | 실제 노드/함수 (경로:줄) | 상태 |
| --- | --- | --- |
| `Vision 품질 및 메뉴 인식` (69) | `recognition/dish.py:recognize_dish` (`workers/jobs.py:63-69`, `menu_flow.py:76-84`) | 코드에만 있음/그래프 밖 (Recognition `StateGraph` 노드 아님) |
| `지원 콘텐츠 판단 및 분석` / `원본 영상 분석` (70, 82) | `recognition/video_link.py:48-95` (`youtube_video`, `recognize_video_link`) | 그래프 밖 (별도 서비스 함수) |
| `지원 안내 및 직접 입력` (83) | `workers/jobs.py:92-96` (`VideoLinkError` 422 변환) | 이름만 다름 / Backend 처리 |
| `의도 및 조건 분석` (71, 84-87) | `inspect_text` (`recognition/nodes.py:54-121`) | 이름만 다름 |
| `추가 질문` / `안내 후 종료` (86-87) | `inspect_text`의 `issues` 반환 + `finalize` (`nodes.py:117-121, 180-193`) | 여러 노드로 합쳐짐 (실제 `추가 질문` 대기 재실행 루프 없음, `finalize`로 종료) |
| `Vision 품질 및 재료 인식` (72) | `inspect_image` (`nodes.py:158-160`) → `validate_vision` (`nodes.py:163-164`) | 여러 노드로 나뉨 |
| `재촬영 요청` (81, 90) | `finalize`의 `ingredient_result.proposed_status='RETAKE_REQUIRED'` (`nodes.py:180-193`), 또는 `dish.py`/`workers/jobs.py:78-80` | 합쳐짐 (`finalize` 출력) |
| `사용자 메뉴 확인` / `사용자 추가 확인` (80, 89) | *(Recognition Graph에 별도 대기 노드 없음)* | 코드 없음(미구현) (호출자 측 UI 처리) |
| `동일 메뉴 및 별칭 검색` (79, 82, 84, 91) | `exact_lookup` (`nodes.py:128-135`), `inspect_text` 내 `repository.search_titles` (`nodes.py:58-62, 103-110`), `retrieve_candidates` (`nodes.py:138-155`), `validate_candidates` (`nodes.py:167-177`) | 여러 노드로 나뉨 |
| `구성 요리별 후보` (92) | `video_link.py:31-45` (`db_lookup` `COMPONENT_DISHES`), `menu_flow.py:106-118` | 그래프 밖 (별도 함수) |
| `웹 레시피 탐색` / `Tavily 검색 및 본문 추출` / `LLM 구조화 및 원문 검증` / `외부 레시피` (93, 96) | `menu_plan.py:20-46` (`resolve_menu_source`) → `external_recipe.py:find_external_recipe` | 그래프 밖 (`StateGraph`에 없음, `menu_flow.py`·`menu_plan.py`에만 존재) |
| `조회 오류 반환` (95) | `graph.py:70-71` (`CatalogUnavailable` → `RecognitionTemporaryError`) | 예외 처리로 대체 |
| `사용자 재료 확인` / `필수 재료 지정 또는 전체 활용` (73, 88, 103) | `recommendation_prepare` (`recommendation_nodes.py:8-46`, `selection_mode is None`이면 `WAIT_INPUT` 반환) | 합쳐짐 / 이름만 다름 (`WAIT_INPUT` 반환으로 종료) |
| `재료 정규화` ~ `추천 후보 존재` (104, 98-99) | `recommendation_prepare` → `recommendation_retrieve` → `recommendation_rank` → `recommendation_review` → `recommendation_finalize` (`recommendation_nodes.py`, `recommendation_review.py`) | 여러 노드로 나뉨·재구성 |
| `메뉴 후보 반환` / `조건 변경 및 후보 없음 안내` (91, 94, 98-99, 105) | `finalize` (`nodes.py:180-193`) 또는 `recommendation_finalize` (`recommendation_nodes.py:75-101`) | 이름만 다름 |
| `사용자 메뉴 선택` / `Planning 전달` (105) | `recognition/planning.py:42-54` (`plan_selected_menu`) / `sessions.py:15-58` | 그래프 밖 (Backend/호출자가 선택 후 Planning 호출) |

- **LG 분기 vs 코드 차이 (Recognition)**:
  - LG는 음식 사진·외부 콘텐츠·재료 사진·재료 목록·메뉴명 5종이 모두 Recognition Graph에 들어오는 것처럼 기술했으나(LG:67-73), 실제 `MenuRecognitionInput.kind`는 `MENU_ID | TEXT | IMAGE | INGREDIENTS | RECOMMEND` 5종(`recognition/schemas.py:35`)이며, 음식 사진(`DISH_PHOTO`)과 외부 콘텐츠(`link`)는 `StateGraph` 바깥(`workers/jobs.py:62-106`, `menu_flow.py:75-84`)에서 먼저 처리된다.
  - LG `의도 및 조건 분석`의 `정보 부족`→`추가 질문`(대기)→`의도 및 조건 분석` 재실행(LG:86)은 코드에 루프가 없고 `RECOMMENDATION_DETAILS_REQUIRED` 또는 `UNRELATED_OR_UNCLEAR_INPUT` 이슈를 담아 `finalize`로 종료한다(`nodes.py:117-121`).

### Planning (LG:123-170)
| LG 노드 (LG:줄) | 실제 노드/함수 (경로:줄) | 상태 |
| --- | --- | --- |
| `Recognition 결과` / `사용자 인분·취향·가전` / `Planning 입력 구성` (131-132, 136) | `load_context` (`planning/nodes.py:19-33`) | 합쳐짐·이름만 다름 |
| `레시피 출처` / `DB 원본 레시피 조회` / `외부 레시피 원문·출처·검수 상태` (136, 147-148) | `resolve_recipes` (`nodes.py:36-95`), 외부 레시피 주입은 `menu_flow.py:141-161` (`planning_repository`) | 합쳐짐 (`repository` 인터페이스로 일원화) |
| `기준 인분 존재` / `재료 분량 계산` (137, 149) | `customize_recipes` (`nodes.py:98-180`) 및 `autogen.py:compose_recipe` (`autogen.py:295-323`) | 합쳐짐 (별도 분기 노드 없음) |
| `기준 인분 사용자 확인 또는 제한 사유 기록` / `정보 부족 상태 유지` (150-152) | `nodes.py:104-105` (`BASE_SERVINGS_UNKNOWN` 이슈 추가 후 계속 진행), `autogen.py` (`request.base_servings` 참조) | 코드 없음(대기 노드 미구현; Planning 그래프 내 사용자 대기 없이 이슈만 기록) |
| `검수된 상세 조리 데이터` / `기존 조리 데이터 활용` (138, 153) | `route_recipes` (`enrichment.py:12-21`) → `customize_recipes` | 이름만 다름 |
| `LLM 조리 단계 구조화·생성` (138, 154) | `structure_recipe` (`enrichment.py:24-41`) 및 `generate_plan` (`autogen.py:378-437`) | 여러 노드로 나뉨 (일반 구조화 vs `auto_generate` 분기) |
| `사용자 조건 반영` (139) | `customize_recipes` (`nodes.py:132-140`) | 합쳐짐 |
| `조리 도구 및 가전 설정` (139) | `prepare_tools` (`nodes.py:182-185`) → `adapt_appliances` (`nodes.py:188-230`) → `(선택) gather_evidence` (`enrichment.py:97-138`) | 여러 노드로 나뉨 |
| `조리 순서·의존성·병행 계획` / `단계별 원카드 데이터 구성` (139) | `build_cooking_plan` (`nodes.py:233-236`) / `generate_plan` 내 `schedule`·`plan_parallel` (`autogen.py:404-411`) | 이름만 다름 / 합쳐짐 |
| `원문 근거 및 계산 검증` / `가열·완료·안전 조건 검증` / `계획 판정` (140, 155-157) | `validate_plan` (`nodes.py:258-284`, `validator.py:74-82` `classify`) | 합쳐짐 |
| `제한 사유 및 보완 정보` / `차단 사유` (156-157) | `limited` (`nodes.py:239-251`) / `blocked` (`nodes.py:254-255`) → 둘 다 `validate_plan`으로 합류 | 일치/합류 구조 주의 |
| `실행 가능한 계획 데이터` / `Backend 실행 계약 충족` / `계획 미리보기` / `Cooking 전달` (141, 158-159) | `detailed_planning.py:64-66` (`start_allowed`), `jobs.py:77-83`, `sessions.py:91-103` | 그래프 밖 (Backend 계층 처리) |
| `참고 영상 검색 Tool` ~ `참고 영상 정보` (163) | `app/services/reference_video.py:19-46` (`GET /v1/reference-video`, `main.py:559-561`) | Planning Graph에 코드 없음 (별도 API) |

### Cooking (LG:171-215)
| LG 노드 (LG:줄) | 실제 노드/함수 (경로:줄) | 상태 |
| --- | --- | --- |
| `실행 승인된 조리 계획` / `조리 세션 시작` (177) | `load_context` → `validate_plan` → `validate_event` → `initialize` (`cooking/graph.py:32-36`, `nodes.py:6-24`) | 여러 노드로 나뉨 |
| `현재 실행 가능 원카드 선택` (177, 201) | `compute_actions` (`nodes.py:79-80`, `engine.py:247-271`) + Backend `agent_cooking._start_next` (`agent_cooking.py:146-155`) | 이름만 다름 + Backend 분산 |
| `단계 안내 및 음성 재생` (177) | `build_response` (`nodes.py:88-91`) + 별도 `POST /v1/cooking-speech` (`main.py:539-551`) | 그래프 밖 (음성 합성은 별도 API) |
| `가전 사용 여부` / `가전 상태 조회 - ThinQ 실제` (178, 203-204) | *(Cooking Graph에 ThinQ 조회 노드 없음; `cooking/appliances.py:1-11` Protocol만 존재)* | 코드 없음(미구현) |
| `가전 설정안 제시` / `사용자 승인` / `설정 명령 전송 - Mock` / `수동 조리 안내` (178-180, 205-206) | `compute_actions`(`pending_approvals` `transport:'MOCK'`, `engine.py:267-270`) + `apply_approval_event` (`graph.py:38`, `engine.py:118-137`) | 이름만 다름 (대기는 그래프 외부 API 재호출) |
| `사용자 조리 수행` / `사용자 상호작용` (179-181, 189-191) | *(그래프 내 대기 노드 없음; 이벤트마다 `execute()` 1회 실행)* | 코드 없음(API 재호출로 대체) |
| `요청 의도 분석` / `안내·상태 조회·요청 처리` (189) | `cooking/dialogue.py:72-144` (`answer_question`), `app/services/cooking_voice.py:18-31` | 그래프 밖 (별도 동기 API `/questions`, `/voice-intent`) |
| `Vision 품질 및 상태 관찰` / `사진 품질` / `상태 판단 가능` / `코드 기반 상태 판단` (190, 192-197) | `check_context` → `resolve_image` → `observe_image` → `decide_check` → `apply_check` (`graph.py:47-51`, `check_flow.py:94-216`) | 여러 노드로 나뉨·재구성 |
| `재촬영 요청` / `사용자 추가 질문·측정 요청` / `보정 방법 안내` (193, 195, 197, 200) | `apply_check` → `compute_actions` → `build_response` (상태/안내 반환 후 그래프 종료; `RETAKE_REQUIRED`, `PENDING_CONFIRMATION`, `ExtensionRecord`) | 합쳐짐 (그래프 종료 후 재호출) |
| `완료 조건 검증` / `안전 및 완료 조건 충족` (189, 191, 196, 198-200) | `apply_step_event`(`task_completed`, `check_confirmed`) → `engine.py:115-117, 175-211` (`complete`) → `validate_proposal` (`validator.py:251-270`) | 이름만 다름 |
| `Backend 단계 완료 반영` / `남은 단계` / `조리 완료 및 이력 저장` (199-202) | `engine.py:198-199` (`all done`→`finished`), `agent_cooking.py:97-108` CAS 저장, `sessions.py:275-281` (`save`) | 그래프 밖 + `apply_event` 내 상태 전이 |
| *(LG에 없음)* | `apply_progress_event` (`appliance_status`, `timer_elapsed`, `appliance_started`), `apply_check_answer` (`check_confirmed`, `check_cancelled`), `abort_session`, `apply_supplied_result`, `check_placeholder`, `reject_request` | 코드에만 있음 |

---

## 3. LG "코드에서 확인할 점"(LG:276–286) 9개 항목 답변

1. **[P0] 실제 그래프 구조**
   - **결론**: 상위 그래프는 없으며 Recognition(13노드)·Planning(12노드)·Cooking(20노드) 3개의 독립 `StateGraph`가 각각 `entrypoints.py`와 Backend 서비스·Worker를 통해 개별 호출된다.
   - **근거**: `recognition/graph.py:14-51`, `planning/graph.py:15-69`, `cooking/graph.py:11-57`, `entrypoints.py:16-96`, `workers/jobs.py:177-210`, `services/agent_cooking.py:78-94`.
2. **[P0] 사용자 대기**
   - **결론**: LangGraph `interrupt`/`checkpointer`/`resume`은 전혀 쓰지 않으며 모든 그래프가 1회 스트리밍 실행 후 종료되고, 사용자 대기는 Backend API 재호출(세션 스냅샷 재전달)로 복원한다; `RETAKE`와 추가 입력 구분은 레거시 `fixture_agent`의 `photo_check` Job에만 `waiting_input`이 존재한다.
   - **근거**: `planning/graph.py:1, 84-87`, `cooking/graph.py:1, 68-69`, `recognition/graph.py:66-67`; 레거시 `waiting_input`/`resume`: `services/sessions.py:153-164, 221-238`, `services/jobs.py:110-114`, `services/fixture_agent.py:27-53`; Agent Cooking 사진은 현재 HTTP에서 `PHOTO_CHECK_UNAVAILABLE`로 차단(`services/sessions.py:140-141`).
3. **[P0] 그래프 전달 객체**
   - **결론**: Recognition→Planning 자동 직결은 미연결이며 선택 결과는 `SelectedMenuInput`(`recipe_ids`, `selected_recipes[{recipe_id, recipe_version}]`)으로 넘기고, Planning→Cooking은 `DetailedPlanningOutput`(`contract_version='planning-3.0'`, `plan: CookingPlan`, `plan_status`, `task_drafts=[]`)을 `StartInput`/`EventInput`의 `plan` 필드로 전달한다.
   - **근거**: `recognition/planning.py:9-21`, `planning/schemas.py:15-28, 168-214`, `cooking/schemas.py:193-204`, `services/agent_cooking.py:32-45, 57-60`.
4. **[P0] 실행 승인**
   - **결론**: `classify()`가 `error`/`system` 이슈가 있거나 `tasks`가 없으면 `BLOCKED`(단, `limitation`만 있고 `tasks`가 없으면 `LIMITED`), `fixture` 모드이거나 `limitation` 이슈가 있으면 `LIMITED`, 이슈 없는 `live`+비어있지 않은 `tasks`만 `READY`로 판정하며, Backend `detailed_planning.run`이 `start_allowed = agent_cooking.startable(...)`로 dry-run 검증 후 `jobs.apply`에서 `start_allowed is True`일 때만 `state='ready'`로 열어 `/v1/sessions/{id}/start`를 허용한다.
   - **근거**: `planning/validator.py:74-82`, `planning/schemas.py:194-200`, `services/detailed_planning.py:60-66`, `services/agent_cooking.py:48-63`, `services/jobs.py:77-83`, `services/sessions.py:91-98`.
5. **[P0] Cooking 상태**
   - **결론**: 음성 완료 의도(`DONE`)는 `cooking/dialogue.py`가 상태를 바꾸지 않고 `suggested_event={'type': 'task_completed', ...}`만 제안하며(`cooking_voice.py`는 `next_step`만 분류), 사진 정상 관찰(`CHECK_EXPECTED_STATE`)은 `PENDING_CONFIRMATION`으로 남고 완료(`task_completed`)를 확정하지 않으며, 병행 단계는 `can_start()`로 계산되나 `agent_cooking.py`는 직렬(`_start_next`)로 하나씩 시작하고, `plan_version`·`task_revision` CAS + SQLite `receipts` 및 `validate_snapshot_event`로 중복 반영을 막는다.
   - **근거**: `cooking/dialogue.py:40-41, 137-143, 220-234`, `services/cooking_voice.py:18-31`, `cooking/check_flow.py:189, 203-207`, `cooking/engine.py:63-78, 259-271`, `services/agent_cooking.py:100-108, 146-155`, `cooking/nodes.py:16-19`, `cooking/validator.py:238-248`.
6. **[P0] 안전·가전**
   - **결론**: 현재 코드에는 중심온도 측정값 검증(`CORE_MEASUREMENT_REQUIRED`, `SafetyMeasurement`)이 남아 있고(D-001/D-002 반영 전), 가전 승인은 `pending_approvals`→`appliance_approved` 이벤트 시 `Command(transport='MOCK', remote_start=False)`를 제안하며, ThinQ 실시간 상태 조회 API는 미구현(`cooking/appliances.py` Protocol만 정의, `appliance_status` 이벤트와 `settings_failed` 분기·`manual_alternative` 안내만 존재).
   - **근거**: `cooking/schemas.py:28-40, 164, 207-218`, `cooking/engine.py:118-167, 190-195, 203-211, 267-270`, `cooking/appliances.py:1-11`.
7. **[P1] 검색 정책**
   - **결론**: 벡터 검색은 `ingredient_search` 결과 `< 3`일 때 보충 호출되거나(`retrieve_candidates`), 추천에서 `semantic_query`가 있을 때만 호출되며(`recommendation_data`), 동일 메뉴 검증은 `title_order(...) <= 1`(정확 제목·별칭)만 인정하고, 추천은 `fit_tier`·`TRUST`·`popularity_sort_value`·`fit_score`·`recipe_id` 순으로 정렬하며, 취향 단독 추천(`confirmed_ingredients` 없음)은 `semantic_query` 또는 `popularity_enabled`일 때만 허용되고, LLM 검토(`recommendation_review`)는 기본 `RECOGNITION_LLM_REVIEW_MODE='OFF'`이다.
   - **근거**: `recognition/nodes.py:143-155`, `recognition/retrieval.py:80-87`, `recognition/menu_flow.py:36-38`, `recognition/menu_plan.py:14-17`, `recommendation/engine.py:262-327`, `recognition/recommendation_nodes.py:39-43`, `recognition/recommendation_review.py:21-28`.
8. **[P1] 외부 데이터**
   - **결론**: 지원 링크는 YouTube(`youtube.com/watch?v=`, `youtu.be/`)만 지원하며(`INVALID_VIDEO_URL` 차단), 웹 레시피(`external_recipe.py`)는 DB에 저장하지 않고 요청 단위 `InlineRecipeRepository`로만 전달되며(`human_reviewed=False`), 참고 영상 검색(`/v1/reference-video`)은 Planning Graph 밖 별도 API로 격리되어 실패해도 Planning 판정에 영향을 주지 않는다.
   - **근거**: `reference_video/search.py:63-77`, `recognition/external_recipe.py:1-10`, `recognition/menu_flow.py:141-161`, `recognition/app_planning.py:35-38`, `app/services/reference_video.py:19-46`.
9. **[P1] 문서·배포**
   - **결론**: 실제 파일 경로는 `backend/agent/{recognition,planning,cooking,recommendation,reference_video}/` 및 `backend/agent/entrypoints.py`이며 등록 노드 수는 Recognition 13·Planning 12·Cooking 20개다; 최신 main 커밋·CI·ECR·배포 환경 검증은 본 정적 감사에서 미확인.
   - **근거**: `agent/entrypoints.py`, `recognition/graph.py:16-30`, `planning/graph.py:37-48`, `cooking/graph.py:13-17`.

---

## 4. LG 문장 중 코드와 어긋나는 것 & D-001 수정 대상

### 코드와 어긋나는 LG 문장
- **LG:56** ("사진은 세 그래프 중 Recognition과 Cooking에서만 들어오며") → Cooking HTTP 세션에서는 `PHOTO_CHECK_UNAVAILABLE`로 차단되어 있음(`services/sessions.py:140-141`).
- **LG:67-73, 82-83** (음식 사진·외부 콘텐츠를 Recognition Graph 첫 노드로 표기) → 실제 Recognition `StateGraph`에는 `TEXT`/`MENU_ID`/`IMAGE`/`INGREDIENTS`/`RECOMMEND`만 있고 음식 사진·YouTube 링크는 그래프 밖(`workers/jobs.py:62-106`, `menu_flow.py:75-84`)에서 처리됨.
- **LG:86** (`의도 및 조건 분석` `정보 부족` → `추가 질문`(대기) → `의도 및 조건 분석` 재실행) → 코드에 재실행 루프 없음(`nodes.py:117-121`에서 이슈 반환 후 `finalize`로 종료).
- **LG:93, 96** (Recognition Graph 내부에서 `웹 레시피 탐색`→`Tavily`→`LLM 구조화`) → Recognition `StateGraph`에는 웹 탐색 노드가 없고 그래프 밖 `menu_flow.py:120-138`·`menu_plan.py:20-46`에 존재.
- **LG:150-152, 167** (Planning 사용자 대기: `기준 인분 사용자 확인 또는 제한 사유 기록`) → Planning Graph에는 사용자 대기/중단 지점이 없고 1회 실행(`planning/graph.py:1, 84`) 중 `BASE_SERVINGS_UNKNOWN` 이슈만 기록하고 계속 진행(`planning/nodes.py:104-105`).
- **LG:163** (`단계별 원카드 데이터 구성` 뒤에 `참고 영상 검색 Tool` 병행 실행) → Planning Graph에 참고 영상 노드가 없으며 별도 API `GET /v1/reference-video`(`main.py:559-561`)로 분리됨.
- **LG:178, 183, 203** (`가전 상태 조회 - ThinQ 실제` 노드) → Cooking Graph에 ThinQ 상태 조회 구현 없음(`cooking/appliances.py:1-11` Protocol만 존재).
- **LG:189** (음성·텍스트 → `요청 의도 분석` → 완료 의도 시 `완료 조건 검증`) → `cooking/dialogue.py:137-143, 233-234`는 상태를 변경하거나 완료 검증을 실행하지 않고 `suggested_event`만 반환하며, `cooking_voice.py:18-31`은 `next_step`/`cooking_question`/`no_action`만 분류함.

### D-001(중심온도 측정 제거)로 고쳐야 할 LG 문장
- **LG:33** (`재촬영·측정·보정·계속 조리 안내` 중 "측정") → D-001·D-002에 따라 "측정" 제거, 사용자 안전 확인으로 변경.
- **LG:195, 212** (`사용자 추가 질문·측정 요청` 중 "측정 요청") → "측정 요청" 제거.
- **LG:208** ("완료에 필요한 사용자 확인, 경과 시간, 측정값 등은 해당 단계의 계약에 따릅니다. 가열 단계의 안전 하한은 별도 검증하며 사진만으로 중심온도나 식품 안전을 확정하지 않습니다.") → "측정값" 제거(중심온도 측정 대신 사용자 안전 확인 + 서버 안전 최소 시간, 사진 안전 불확정 원칙은 유지).
- **LG:257** ("사진 처리 결과(재촬영·추가 측정 등)") → "추가 측정" 제거.
- **LG:271** ("중심온도 입력 검증 ... 70℃ 거절, 78℃/65초 통과는 해당 테스트 규칙의 결과") → 12/9 당시 보고 기록이나 D-001로 제거된 구 규칙임을 주석/개정 반영 필요.
- **LG:283** ("측정값 검증" 확인 항목) → D-001 반영 후 안전 확인·최소 시간 검증으로 갱신.
- **LG:293** ("재촬영·추가 측정") → "추가 측정" 제거.

---

## 5. 확인 범위 구분 및 확인 못 한 것
- **직접 열어 확인한 것**: `LangGraph_설계_설명서_v1.1.md`, `decisions.md`, `T-C1.md`, `T-C2.md`, `agent/entrypoints.py`, `recognition/{graph,nodes,recommendation_nodes,recommendation_review,service,menu_flow,menu_plan,video_link,planning,app_planning,retrieval,external_recipe,schemas,state}.py`, `planning/{graph,nodes,enrichment,autogen,appliances,validator,schemas}.py`, `cooking/{graph,nodes,service,engine,validator,schemas,check_flow,appliances,dialogue}.py`, `recommendation/engine.py`, `reference_video/search.py`, `app/api/main.py`, `app/services/{detailed_planning,agent_cooking,sessions,jobs,text_recognition,recommendations,reference_video,cooking_voice,fixture_agent}.py`, `app/workers/jobs.py`.
- **추정 없음** (모든 표·근거는 직접 읽은 파일의 코드·주석 기준).
- **확인 못 한 것**:
  - 직접 열지 않은 세부 파일: `planning/{state,parallel,quantity,utensils,scheduler}.py`, `planning/{llm,evidence,appliance}/**`, `recognition/{dish,quality,recommendation_schemas}.py`, `cooking/{check_rules,check_schemas,mock,events}.py`, `app/schemas/contracts.py`, `app/core/config.py`, `app/services/menu.py`, `frontend/**`, `docs/contracts/**`.
  - LG:286 P1의 최신 main 커밋 이후 변경·CI·ECR·실제 배포 환경 동작 및 pytest 실행 결과(명령 실행 금지 조건으로 미확인).

## RESULT
STATUS: success
CHANGED_FILES: handoffs/2026-12-11/0940-agy-audit-lg-w2-hydrogen.md
VERIFICATION: LangGraph_설계_설명서_v1.1.md 및 기준 코드(00583c3)의 agent/entrypoints.py, recognition·planning·cooking graph/nodes/schemas/validator/service, Backend api/main.py·services·workers/jobs.py를 직접 읽어 대조함. 코드 실행, pytest, 네트워크/배포 환경 검증은 계약상 미실행.
RISKS: planning 하위(parallel/quantity/utensils/scheduler/appliance 세부), cooking check_rules/mock/events, app/schemas/contracts.py 및 최신 CI·배포 환경은 직접 열거나 실행하지 않아 unverified.
NEXT: 메인 에이전트가 위 대조 결과(그래프 구조·대응표·9개 확인 답변·불일치 및 D-001 수정 목록)를 바탕으로 LG 설계서 보완 및 D3/D5/에이전트 설계서 정합성 작업에 반영한다.
