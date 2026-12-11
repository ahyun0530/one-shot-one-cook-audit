> 2차 조사 결과(main 표본 검증 완료).

# 보강 조사 C2 — D6 테스트 ↔ 실제 테스트 파일 대응

## Purpose
결정표의 "합격 테스트" 칸을 채우기 위해 D6 v0.3 및 Validation v1.1의 TC·E2E 항목을 코드 테스트에 대응시킨다. 판정·결정은 하지 않고 추천만 한다.

## Status
완료(정적 대조). 테스트는 실행하지 않았다. 기준 커밋 00583c3. 경로 접두 `repos/one-shot-one-cook-audit/`.

### 조사 범위
- 대상: `sources/20_spec/D6_테스트_검증_명세서_v0_3.md`(TC-01~20, E2E-01~04, 2-4절), `sources/20_spec/Validation.md`(TC-API-01~06, TC-E2E-01~08, TC-CC-01~24, D절)
- 코드: `code/backend/tests/`, `code/backend/agent/tests/`, `code/frontend/test/`, `code/.github/workflows/ci.yml`

### 읽은 파일
- 전문: 작업 명세, decisions.md, findings.md, sources/README.md, D6 v0.3, Validation.md, ci.yml, Dockerfile, .dockerignore; backend/tests의 test_contract, test_agent_cooking, test_guest_tokens, test_text_recognition, test_video_link_job, smoke, inputs; agent test_cooking_generated_policy; frontend의 agent_cooking_flow_test, cooking_plan_api_test, prototype_flow_test, cooking_task_progression_test, menu_recognition_api_test; app/services의 sessions, agent_cooking, jobs, photos, guests, fixture_agent
- 일부: test_recommendations, agent tests(test_autogen, cooking_appliance_safety, cooking_contract, cooking_engine, cooking_vision, parallel_cooking, menu_flow), app/api/main.py, app/schemas/contracts.py, openapi.json(검색), API_-_Contract.md(검색), 기획서 v5(검색), audit/reports(검색)
- 이름·검색 결과만: 그 밖의 agent tests, 나머지 frontend 테스트

### 표기
- TC=`code/backend/tests/test_contract.py`, AC=`.../tests/test_agent_cooking.py`, SM=`.../tests/smoke.py`, GT=`.../tests/test_guest_tokens.py`, RC=`.../tests/test_recommendations.py`, TR=`.../tests/test_text_recognition.py`
- AG/x=`code/backend/agent/tests/test_x.py`, FE/x=`code/frontend/test/x.dart`
- ★=CI에서 실행(TC, SM, FE). 그 밖(AC, GT, RC, TR, AG)은 CI에서 실행하지 않음(ci.yml:96,112,168)
- 상태: 대응 / 부분 / 없음 / 폐기(명세 폐기·개정 대상)
- 대응 관계는 내용으로 맞춘 것이다. 코드에는 TC- ID 표기가 없다(code/ 검색 0건).

## 1. D6 TC-01~20

| ID | 요구 | 대응 테스트 `파일::테스트:줄` | 상태 / 빠진 것 |
|---|---|---|---|
| TC-01 (D6:36) | 가전 조회·등록·삭제 | ★TC::test_appliance_registration_contract_and_idempotency:41 (카탈로그 mock) | 부분: 후보 503, 사용 중 삭제 409 없음 |
| TC-02 (:37) | 메뉴 검색·미지원 제안 | ★TC::test_curry_rice_title_is_ranked_above_other_curry_dishes:108, ★TC::test_independent_menu_job_and_link_validation:821 (`items==[]` 837) | 부분: `suggestions` 미검증 |
| TC-03 (:38) | 2메뉴 계획→시작 | ★SM::main:26 (PLAN 13-18), ★TC::start:681, AG/parallel_cooking::test_two_menus_merge_into_one_ready_plan_with_one_call_per_menu:82 | 부분: `planned_*`, `alerts` 미검증 |
| TC-04 (:39) | 입력 오류·활성 세션·미검증 규칙 | ★TC::test_schema_and_owner:741 (422 742), ★TC::test_planning_preview_is_opt_in_and_cannot_start_cooking:636 (422 641) | 부분: ACTIVE_SESSION_EXISTS, servings 0, demo PLAN_RULE_MISSING 없음 |
| TC-05 (:40) | 시작·조건 미충족·confirm_unmet | ★TC::test_version_and_idempotent_event:749, AG/cooking_contract::test_safety_uses_server_clock_not_client_time_or_timer:158 | 부분: `task_started`·CONDITION_UNMET+remaining_s 없음 |
| TC-06 (:46) | 정상 사진→GO_NEXT | ★TC::test_old_job_and_duplicate_delivery:767 (GO_NEXT 778) | 부분: 후속 완료 EVT-01 미검증, 고정 응답 |
| TC-07 (:47) | ADJUST·연장·재계산 | AG/cooking_vision::test_not_yet_extension_inside_recipe_range_and_plan_unchanged:139 | 폐기 후보(재계산, v5:629). 연장 요청 API 없음 |
| TC-08 (:48) | 판단 보류→질문·답변 | ★SM::main:100-115 | 부분: 두 번째 답 409 없음 |
| TC-09 (:49) | 위험 신호→안전 보류·해제 | 없음. 참고: AG/cooking_dialogue::test_safety_is_answered_first_without_llm_and_without_state_change:71 (보류 아님) | 없음: `SAFETY_HOLD` 코드 검색 0건 |
| TC-10 (:50) | 5MB 초과·미지원 형식 | ★TC::test_image_and_multipart_idempotency:793 (415 795, 413 796) | 부분: 오류 코드·작업 미생성 미검증 |
| TC-11 (:51) | 가전 설정 승인·거절·가열 시작 | AG/cooking_appliance_safety::test_explicit_approval_is_distinct_from_heating_start_and_supports_rejection:65, ::test_sending_settings_produces_mock_command_only_without_remote_start:133 | 부분(Agent 단위만): API 경로, SETTING_OUT_OF_RANGE 승인 없음 |
| TC-12 (:52) | 불량 사진→RETAKE | ★TC::test_reference_session_photo_uses_current_step_and_supports_retake:286 (331-332), ★SM:95-98 | 부분: BLUR만. DARK·STEAM 불가, plan_version 충돌(F-C2-104) |
| TC-13 (:53) | 재촬영 복귀·횟수 제한 | ★TC::…supports_retake:286 (334-337), AG/cooking_vision::test_three_consecutive_retakes_switch_to_user_question:175 | 부분: API의 2회 제한(sessions.py:165) 미검증 |
| TC-14 (:59) | 중복 방지 | ★TC::test_queue_receipt_replay_and_conflict:728, ★TC::test_parallel_deliveries_only_call_agent_once:535, ★TC::test_old_job_and_duplicate_delivery:767 | 대응 |
| TC-15 (:60) | 버전 충돌·오래된 작업 | ★TC:760-763 (VERSION_CONFLICT), ★TC:767-773 (STALE_JOB) | 부분: 완료 후 ADJUST, 사진 중 가열·설정 변경 없음 |
| TC-16 (:61) | 재접속 복원 | ★FE/prototype_flow_test:93, :144; AG/cooking_engine::test_restore_keeps_start_times_receipts_and_pending_commands:118 | 부분: 처리 중 작업 2개·답변 대기·설정 대기 복원 없음 |
| TC-17 (:62) | 완료·저장·이력 | ★TC::test_reference_recipe_runs_through_completion_and_history:194, ★TC::test_history_requires_its_own_consent:504, ★SM:128-133 | 부분: 2회 저장 200, 요약 내용 없음. 코드값 다름(F-C2-105) |
| TC-18 (:63) | 인증·소유권·게스트 | ★TC::test_auth_required:854, ★TC:744-746, GT::test_guest_token_lifecycle:10 | 부분: 발급 닫힘 상태의 기존 토큰 401 없음. GT는 CI 밖 |
| TC-19 (:64) | 가라아게 안전 확인(온도) | AC::test_ready_generated_plan_cooks_through_session_endpoints:54 (74-80) | 폐기(측정 부분, D-001·D-002). 4절·5절 |
| TC-20 (:65) | 재료 사진·재촬영·추천 | ★TC::test_ingredient_recognition_preserves_the_versioned_result:462, ★TC:82, RC::test_graph_api_and_pages_have_identical_order_and_no_extra_graph_calls:50, ★FE/menu_recognition_api_test:110-151 | 부분: 실제 Gemini 1·2는 D6의 수동 기록만, 수정→확정→추천 연속 흐름 없음 |

집계: 대응 1, 부분 16, 없음 1(TC-09), 폐기 2(TC-07, TC-19).

### 2-4절 TC-FR-*(D6:67-78)
D6:69가 "아직 작성하지 않았다"고 밝힘 → 상태는 "명세 케이스 없음". 인접 테스트: ONB-01 ★TC:445 / IN-01 `test_video_link_job.py`:17(CI 밖) / PLAN-04 AG/appliance_guidance / COOK-03 ★TC:712, ★FE/cooking_voice_command_test:5 / COOK-05 ★TC:194(질문 215-220) / SYS-02·03 ★TC:564, :801. FR-DONE-04, FR-COOK-01·02·10, ONB-02, IN-02·06, PLAN-03·06은 전수 확인하지 않음(미조사).

## 2. D6 E2E-01~04

| ID | 대응 | 상태 |
|---|---|---|
| E2E-01 (D6:91) | ★SM::main:26 (compose, 고정 응답) | 부분: 배포 환경·가전 승인·재계산 없음 |
| E2E-02 (:92) | ★TC::test_outbox_replay_and_replan:801, ★TC:564, ★TC::test_liveness_and_readiness_with_redis_outage:595 | 부분: POST 503→같은 키 재시도, 재시작 후 복원 없음 |
| E2E-03 (:93) | ci.yml:198-217 (ci-pass), 219-299 (ecr-push) | 부분: 롤백·배포 검증 테스트는 저장소 테스트에 없음. D6 PASS 기록은 재확인 안 함 |
| E2E-04 (:94) | 자동 테스트 없음 | 없음(D6 수동 기록만) |

## 3. Validation TC-API / TC-E2E / TC-CC / D

| ID | 대응 | 상태 |
|---|---|---|
| TC-API-01 (VAL:15) | ★TC 전반, main.py:180-183 모델 검증 | 부분: 전 응답 목록 확인 아님 |
| TC-API-02 (:16) | ★TC:742 | 부분: 422만, INVALID_INPUT·Enum 미검증 |
| TC-API-03 (:17) | 없음. ★TC:609는 실행 중 스키마 일부만 봄 | 없음 |
| TC-API-04 (:18) | ★FE의 손작성 mock 파싱 | 부분: 공유 fixture·모르는 Enum 중단 없음 |
| TC-API-05 (:74) | 처리기 main.py:125-127, ★TC:742 | 부분: envelope 미단언 |
| TC-API-06 (:75) | ★TC::test_failed_agent_result_is_not_applied:840 | 대응 |
| TC-E2E-01 (:24) | ★SM, ★TC:681 | 부분 |
| TC-E2E-02 (:25) | ★TC:767-778 | 부분 |
| TC-E2E-03 (:26) | 없음 | 폐기 후보(병행 일정 이동, v5:629) |
| TC-E2E-04 (:27) | ★SM:95-115 | 부분: 2회 재촬영·NORMAL/ADJUST 분기 없음 |
| TC-E2E-05 (:28) | AC:74-80, AG/cooking_generated_policy:64 | 폐기(D-001) |
| TC-E2E-06 (:29) | AG/cooking_appliance_safety:133 | 부분(Agent만) |
| TC-E2E-07 (:30) | ★TC:194, ★SM:128-133 | 부분 |
| TC-E2E-08 (:31) | 없음 | 없음 |

| TC-CC | 대응 | 상태 |
|---|---|---|
| 01, 02 | ★TC:728, :759, :41(56-57) | 대응 |
| 03 | ★TC:535, :774-776 | 대응 |
| 04 | 없음 | 없음 |
| 05 | ★TC:767-773 | 대응 |
| 06 | AG/cooking_vision::test_confirming_result_after_task_revision_change_is_stale:223 | 부분(API는 ADJUST 불가) |
| 07 | ★TC::test_cancel_discards_late_result:783 | 대응 |
| 08 | 없음 | 없음 |
| 09 | AG/cooking_vision::test_not_yet_beyond_allowed_range_asks_about_heat:155 | 부분(결과 코드 다름, EXTENSION_LIMIT 없음) |
| 10 | ★FE/prototype_flow_test:144 | 부분 |
| 11 | 없음 | 없음 |
| 12 | AG/cooking_engine::test_mock_outbox_and_duplicate_approval_never_send_twice:99 | 부분(API 없음) |
| 13 | ★TC:744-746, :231 | 대응 |
| 14 | 없음 | 없음 |
| 15 | AC:70-73 | 부분: confirm_unmet 미전송, 코드 SAFETY_CONFIRMATION_REQUIRED |
| 16, 17, 18 | 없음 | 없음 |
| 19 | AG/cooking_appliance_safety::test_unknown_emits_notice_and_blocks_completion:264 | 부분 |
| 20 | 없음(확인 범위) | 없음 |
| 21 | ★TC:801-814 | 대응 |
| 22 | ★SM:103-115, ★TC:564 | 부분: 답 재전송·체크포인트 없음 |
| 23 | 없음 | 없음 |
| 24 | AG/cooking_generated_policy:75-78(약한 값), contracts.py:285-288 | 폐기(D-001) |

집계: TC-CC 대응 7, 부분 7, 없음 9, 폐기 1.

D절(VAL:55-59, 모두 AG, CI 밖): 결정성 AG/scheduler::test_merge_namespaces_and_determinism:49 대응 / 연장 한도·시작 시각 AG/cooking_engine:238,:250 부분 / 의존·점유 AG/parallel_cooking:92,:103 대응 / 알림·alert_id 없음 / min·max·step AG/appliance_engine:184-199 부분(전 범위 미확인).

## 4. 차단 쟁점별 합격 테스트 후보

| 건 | 재사용 가능한 테스트 | 새로 필요 |
|---|---|---|
| G1 / TC-API-03 | 없음 | 라우터에서 생성한 스키마와 `backend/openapi.json` 비교 CI 단계. 이미지에 openapi.json이 없으므로(Dockerfile:6-8) 호스트에서 돌리거나 파일을 마운트 |
| G2 단계 필드(B1) | AC:59(작업 ID 일치), AG/autogen:130(분량 중복 억제), ★FE/recipe_instruction_test:5 | Session `tasks[]`의 제목·단계 재료 필드, 같은 재료 재사용·분량 미상 시 총량 중복 없음(Backend★+Flutter★) |
| G3 안전(B2) | AG/cooking_contract:158, AG/cooking_engine:127,:238, AG/cooking_appliance_safety:283, AG/cooking_contract:186, AG/cooking_vision:198, AC:70-73 | 아래 TC-19 대체안 |
| G4 기준 인분(B3) | AG/autogen:54,:68,:75; AG/quantity:45,:51; ★FE/cooking_plan_api_test:133 | HTTP `base_servings` 전달, 출처(SOURCE/USER_CONFIRMED/UNKNOWN), 입력 범위 경계 |
| G5 메뉴 인식(B4) | AG/menu_flow:65,:74,:94,:131; TR:31-90; ★TC:129,:859; ★FE/menu_recognition_api_test:10, ★FE/prototype_flow_test:10 | Backend가 `allow_external=False`를 명시해 호출하는지, `decision`·`decision_reason` 응답, 알레르기 조건에 웹 제안 없음 |

### TC-19 대체안(추천, 결정 아님)
1. 가라아게 익힘 단계의 required_confirmations가 `SAFETY_CONFIRMATION`이고 미확인 완료는 422 `SAFETY_CONFIRMATION_REQUIRED`.
2. 확인해도 서버 시각 최소 시간 전에는 `SAFETY_MINIMUM_UNMET`(값·기산 작업은 G3 결정 대기).
3. `confirm_unmet: true`로 우회 불가.
4. 사진 결과만으로 완료되지 않음.
5. 측정 입력 없이 serve까지 완료. 이 5개를 ★CI에 넣는다.

## 5. D-001로 바뀌어야 할 테스트

| 테스트 | 줄 | 바꿀 내용 |
|---|---|---|
| AC::test_ready_generated_plan_cooks_through_session_endpoints:54 | 74-80 | MEASUREMENT 분기 제거, 안전 확인으로 |
| AC::test_core_step_without_its_temperature_rule_cannot_start:117 | 118-129 | "안전 단계가 위생 확인으로 약화되지 않음"으로 다시 정의 |
| AG/cooking_generated_policy:53 | 56-58 | CORE_MEASUREMENT_REQUIRED, (75,60) |
| 같은 파일 :64, :89, :131 | 72-86, 89-96, 131-150 | 측정 필수·거절·상태 검증 |
| 같은 파일 :99 | 103-109 | CORE 온도 규칙 변조 항목 |
| AG/autogen:54 / :153 / :180 | 60 / 155-156 / 182 | 75℃ 문구, SAFETY_MEASUREMENT_MISSING, 85℃(규칙표 유지 여부에 따름) |
| ★FE/agent_cooking_flow_test:10 | 15, 121-132 | 측정 입력 대신 안전 확인 |
| ★FE/cooking_plan_api_test:164 | 164-216 | 측정 요청 테스트 삭제·대체 |

AG/parallel_cooking:112의 `safety-core-temperature`는 작업 ID 이름뿐이다. AG/cooking_vision:209의 "중심 온도" 안내(사진 확인 불가)는 D-002와 어긋나지 않는다. `playground/cooking_panel.py`:116-120은 테스트가 아니라 화면 코드다.

## 6. 불일치
번호는 1차 T-C2의 F-C2-01~29와 겹치지 않게 101부터 쓴다. 현재 동작은 모두 코드 정적 확인(로컬 실행·배포 미확인). 참조 판은 전부 D6 v0.3·VAL v1.1 대비이며, 작성자가 본 판의 진술은 확인하지 않았다.

| 번호 | 대상 | 범위 | 유형 | 근거 A / B | 현재 동작 | 참조 판(추정) | 영향 | 추천 |
|---|---|---|---|---|---|---|---|---|
| F-C2-101 | CI 테스트 범위 | 기술상 필요(v5:568,618) | 명세-코드 | VAL:9 "A·C·D PR마다" / ci.yml:96,112 | 미확인(CI 정의만) | 추정 VAL v1.1 미반영 | 제출 필수 | CI에 backend/tests 전체와 agent/tests 추가. 통과 여부 미확인이므로 먼저 1회 실행 |
| F-C2-102 | `backend/openapi.json` 차이 검사 | 기술상 필요 | 미구현 | VAL:17 / ci.yml:83-112, Dockerfile:6-8, .dockerignore:1-9 | 검사 없음 | 미확인 | 제출 필수 | G2~G5·D-001 반영 뒤 재생성과 함께 추가 |
| F-C2-103 | PhotoOutput `judgement`·`unknown_reason` | v5 포함(v5:215,391) | 명세-코드 | D6:47,52,106-110 / contracts.py:439,445 | ADJUST·DARK·STEAM·TARGET_MISSING 표현 불가 | 추정 D3 v1.1 이전 스텁 | 제출 필수 | 제출 범위 enum을 한부용 결정(v5 필드 미정) |
| F-C2-104 | 사진 작업 후 `plan_version` | 기술상 필요 | 명세-코드 | D6:52 "변경 없음" / jobs.py:116-118, TC:334, :777 | 작업 적용 때 증가 | 추정: 의미 차이(G7) | 제출 필수 | G7 결정에 맞춰 D6 문구 수정(맞물린 구현·테스트가 코드 쪽) |
| F-C2-105 | `INCOMPLETE_TASKS`, `UNSUPPORTED_TYPE`, `PREREQUISITE_UNMET` | 기술상 필요 | 명세-코드 | D6:50,62,64, API:288,290,291 / sessions.py:252(CONDITION_UNMET), photos.py:30(UNSUPPORTED_MEDIA_TYPE), agent_cooking.py:180 | 다른 코드 문자열 | 미확인 | 제출 필수 | 합격 테스트에 쓸 코드값을 먼저 확정. Flutter 의존 확인 후 결정 |
| F-C2-106 | `POST /v1/sessions/{id}/events`의 type | 미정(v5 필드 미정) | 미구현 | D6:40,47,49,51,61 (EVT-07·09·10·11·08·03) / contracts.py:311, sessions.py:197 | task_completed·ack·answer만. Agent 세션은 task_completed만 | 미확인 | 제출 필수(범위 결정) | 미구현 EVT의 TC는 "범위 밖/보류"로 표시. 안전 보류(EVT-10·11)는 개별 결정(G12) |
| F-C2-107 | `confirm_unmet`, CONDITION_UNMET `remaining_s` | 기술상 필요 | 명세-코드 | D6:40, API:184,287 / contracts.py:293, sessions.py:203-213, agent_cooking.py:167-188 | 필드는 받지만 두 경로 모두 읽지 않음 | 미확인 | 제출 필수 | 안전 항목이므로 개별 결정. 우회 불가 테스트를 TC-19 대체에 포함 |
| F-C2-108 | AC::test_agent_session_rejects_photo_and_unsupported_events | 기술상 필요 | 명세-코드(테스트 이름↔내용) | AC:105(이름) / AC:106-114(사진 요청 없음), 거절 구현 sessions.py:140-141 | 사진 거절 미검증 | - | 제출 후 | G12 합격 테스트로 쓰지 말 것. 사진 거절 단언 추가 |

## 7. B1~B5 관련 사실 (테스트 범위만)
- B1: 명세 케이스에 단계 제목·분량 필드를 검증하는 TC 없음(D6:36-65). 선택지: D6에 새 TC 추가 / 테스트 파일만 지정. 추천: G2 결정 뒤 TC 추가.
- B2: D6:64·VAL:28,73은 측정 전제, 테스트(AC:74-80 등)도 측정 필수. 결정됨(D-001·002). 영향 위치는 5절. 명세 쪽 추가 위치: D6:48의 `MEASURE`, VAL:27-28,51,73.
- B3: D6에 기준 인분 TC 없음. 코드 테스트는 AG/autogen:54-77. 추천: D6에 TC 추가.
- B4: D6:37, :74에 메뉴 지정 연동 3건의 합격 기준 없음. 코드 테스트는 4절. 추천: G5 결정과 함께 TC 추가.
- B5: D6:63은 게스트 인증만, GT:10이 대응(CI 밖). 소셜 로그인 테스트 없음. 추천: 게스트 인증 TC 유지.

## 8. 1차 findings에 추가·수정할 것
1. 추가: F-C2-101(CI가 합격 테스트 다수를 실행하지 않음). 결정표 "합격 테스트" 칸에 AC·AG를 적으면 CI 보장이 없다.
2. G1에 추가: 검사 단계가 없고 이미지에 openapi.json이 없다(F-C2-102).
3. G7에 추가: D6 TC-12 "plan_version 변경 없음"(F-C2-104).
4. G13에 추가: F-C2-105, 107.
5. G12에 추가: PhotoOutput enum(F-C2-103), 사진 거절 테스트 부재(F-C2-108).
6. G3에 추가: 최소 시간 테스트는 AG의 시험 fixture에 이미 있어 틀로 쓸 수 있다(AG/cooking_contract:158). Backend API 수준의 `SAFETY_MINIMUM_UNMET` 테스트는 backend/tests 검색에서 없음.
7. decisions.md D-001 작업 표의 테스트 파일 목록은 5절과 일치한다(추가 파일 없음).

## Decisions and why
- 판정·결정 없음. 상태 구분은 "D6 기대 결과를 단언하는가"를 기준으로 했고, Agent 단위 테스트만 있고 API 경로가 없으면 "부분"으로 했다.

## Verification (what you checked, what you could not)
- 확인: 위 파일의 해당 줄을 직접 열거나 검색 결과로 확인.
- 확인 못 함: 테스트 실행·통과 여부, CI 실행 이력, 배포 동작, 저장소 밖 CI(Jenkins 등), D6의 PASS 기록.
- "없음"은 테스트 이름·키워드 검색과 위에서 읽은 파일 기준이다. 일부만 읽은 agent 테스트에 부분 대응이 더 있을 수 있다(unverified).

## Unfinished (미조사 목록)
- AG 테스트 본문 전수 읽기(recognition*, recommendation*, appliance_integration, phase3, reference_video*, video*, playground류 등)
- FE의 api_config, cooking_photo_camera, guest_auth, guest_photo_entry, recipe_instruction, share*, tts, widget 본문
- 2-4절 일부 FR의 인접 테스트
- 지표 M-01~21, D6 4·6절: TC가 아니므로 비적용
- D1~D5 원문과의 FR 연결 재대조

## Next
- main: F-C2-101~108을 V 검증 후 findings에 반영, 결정표 "합격 테스트" 칸에 4절 후보 기입(CI 실행 여부 ★ 함께).
