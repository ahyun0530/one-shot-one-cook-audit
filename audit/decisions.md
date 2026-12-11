# 반영 기록 (결정표)

- 각 팀원이 자기 파트(역할)대로 올린 내용을 임시 개발 명세서에 반영한 기록이다(D-005). 파트끼리 다르면 팀장 안지성이 조율한다. 한부용은 저장소를 관리하고 반영을 기록한다.
- 여기 기록된 내용이 명세에 들어가고, 각 담당자가 명세를 보고 코드를 고친다. D-001~D-004는 역할 기준을 정하기 전에 팀 논의로 정한 것이다.

## D-001 중심온도 측정 제거 (B2) — 결정됨

| 항목 | 내용 |
|---|---|
| 결정 | **중심온도 측정 단계를 명세와 코드에서 제거한다.** 온도계 측정값 없이도 조리를 진행할 수 있어야 한다 |
| 결정일·결정자 | 2026-12-10, 한부용 |
| 근거 | 12/10 팀 논의에서 가정에 온도계가 없을 수 있다는 문제 제기와 팀 의견(팀 채팅 요약 "중심온도 단계"(비공개, `private/60_chat/`)), 김아현·김민 진술(원 요청). 기획서 v5에는 중심온도 측정 요구가 없다(397행(로컬 사본 399행)은 "사진만으로 내부 온도나 식품 안전을 확정하지 않는다"만 있음) |
| 경위 | 메뉴를 가라아게로 바꾼 뒤 D2·D3에 들어갔고, PR #81에서 식약처 기준 75℃·1분 규칙이 됐다. #134(12/10)는 422 오류를 해결하려고 Flutter에 측정 입력을 추가했고, 같은 날 김아현은 로컬에서 입력창을 제거했다 |
| 유지하는 원칙 | 앱은 사진만으로 속까지 익었는지 확정하지 않는다(v5 397행(Notion 최종본 기준, 로컬 사본은 399행)). 익힘 확인은 사용자가 하고, 단계 진행도 사용자가 결정한다(김민 정리) |
| 후속 결정 | D-002에서 결정됨 |

### 명세 반영 대상

| 문서 | 위치 | 할 일 |
|---|---|---|
| D2 화면 설계서 | 101행(Notion 원본 103행) "가라아게 안전 확인" | 측정 입력 제거, 사용자 확인으로 변경 |
| D3 API Contract | 259행(Notion 원본 261행) "중심 온도 기준 … `verified: true`" | 삭제 |
| D3 계약의 `EVT-13` 관련 정의 | (조사에서 위치 확인) | 측정 검증 이벤트 제거 또는 사용자 확인으로 변경 |
| D6 테스트·검증 | `TC-19` 가라아게 필수 안전 확인(v0.3 추가) | 측정 없는 확인으로 수정 |
| 모노레포 `docs/contracts/cooking-session-contract.md` | 219·221·231·239행 | 측정 확인 계약 제거 |

### 담당자별 코드 작업 (`origin/main` 00583c3 기준, 코드는 담당자가 수정)

| 영역 | 파일 | 담당 |
|---|---|---|
| Agent Cooking | `backend/agent/cooking/engine.py`, `schemas.py`(`CORE_TEMPERATURE`, `FOOD_THERMOMETER`), `validator.py`, `backend/playground/cooking_panel.py`, `backend/agent/tests/test_cooking_generated_policy.py` | 한부용(Cooking 예외) |
| Agent Planning | `backend/agent/planning/autogen.py`, `backend/agent/tests/test_autogen.py`, Planning WIP의 온도계 분기(#149·#152) | 안지성(12/11 확인). Recommendation `engine.py`·`policy.json`은 키워드 오탐이라 제외(안지성 Q07) |
| Backend | `backend/app/schemas/contracts.py`, `backend/app/services/agent_cooking.py`, `backend/tests/test_agent_cooking.py` | 김민 |
| Flutter | `frontend/lib/plan/cooking_plan_api.dart`, `frontend/lib/prototype/prototype_flow.dart`, `frontend/assets/prototype_v7/navigation.js`(226행 측정 전송, T-C5), `frontend/test/agent_cooking_flow_test.dart`, `frontend/test/cooking_plan_api_test.dart` | 김아현(로컬 제거분 push) |

- 파일 목록은 `CORE_TEMPERATURE|FOOD_THERMOMETER|SAFETY_MEASUREMENT|measurement_required|minimum_c` 키워드 검색 결과다. 정확한 수정 범위는 조사(T-C1·C2·C4)에서 확정한다.
- 순서: 생산자(Agent·Backend)가 측정 없이 완료를 허용 → 소비자(Flutter) 입력 제거 → 측정 필드 정리(작업 명세 8장 2번).

## D-002 중심온도 대신 사용자 안전 확인 (B2 후속) — 결정됨

| 항목 | 내용 |
|---|---|
| 결정 | 가라아게 익힘 단계를 측정 확인(`CORE_MEASUREMENT_REQUIRED` → `MEASUREMENT`)에서 **기존 사용자 안전 확인**(`SAFETY_CONFIRMATION` 확인 대화상자)으로 바꾼다. 문구 예: "닭고기 속까지 익었는지 확인하세요". **서버 시각 기준 안전 최소 시간 검사(`SAFETY_MINIMUM_UNMET`)는 유지**한다. 사진은 보조 안내로만 쓰고 익음을 확정하지 않는다(v5 397행(Notion 최종본 기준, 로컬 사본은 399행)) |
| 결정일·결정자 | 2026-12-10, 한부용 |
| 근거 | 새 기능 없이 이미 있는 경로를 쓴다. 위생 확인 단계가 같은 방식으로 동작 중이다: Agent `validator.py:41`(`HYGIENE_CONFIRMED`→`SAFETY_REQUIRED`), Backend `agent_cooking.py:115-116·180`(`SAFETY_CONFIRMATION`, 미확인 시 `SAFETY_CONFIRMATION_REQUIRED`), Flutter `cooking_plan_api.dart:447`, `prototype_flow.dart:1208-1217`. 최소 시간 검사는 `engine.py:206`(메시지 문구는 22행) |
| 확인 결과(T-C1, main 검증) | **걸려 있지 않다.** 자동 생성 정책은 모든 단계의 `min_elapsed_sec`를 0으로 둔다(`backend/agent/planning/autogen.py:415`). 육류 75℃·60초(`safety_rules.json:7`)는 측정 유지 시간이라 서버 경과 시간으로 옮길 근거가 없다. → **최소 시간 값과 기산 이벤트를 새로 결정해야 한다(안전·개별 결정, findings G3)** |

### 명세 반영
- D-001의 반영 대상 문서에서 측정 확인 대신 "사용자 안전 확인 + 안전 최소 시간"으로 쓴다(D2 101행, D3 `EVT-13`·259행 및 T-S1 보완절의 추가 위치, D6 `TC-19`, `cooking-session-contract.md`).

### 담당자별 코드 작업 (D-001 표에 더해)
| 영역 | 할 일 | 담당 |
|---|---|---|
| Agent Cooking | 가라아게 익힘 단계가 사용자 확인 코드를 쓰도록 변경, 측정 스키마·검증 정리, 안내 문구 | 한부용(Cooking 예외) |
| Backend | `MEASUREMENT` 분기 정리, `SAFETY_CONFIRMATION` 그대로 사용 | 김민 |
| Flutter | 측정 입력 제거, 기존 안전 확인 대화상자 사용 | 김아현 |

## D-003 개발 명세 정본은 Notion (G6, 원래 기준 확인) — 결정됨

| 항목 | 내용 |
|---|---|
| 결정 | **개발 명세(D1~D6)의 정본은 Notion 개발 명세서**다. 이 저장소의 `standard/`는 Notion에 반영할 수정안이다(D-004로 `standard/specs/`는 진행 중 개발 기준인 임시 개발 명세서가 됨). 한부용 로컬(`D:\final_project`)의 명세는 개인 정리본이라 Notion과 다를 수밖에 없고 기준이 아니다 |
| 경위 | 팀 공식 명세는 처음부터 Notion이었다. 새로 정한 것이 아니라, audit 문서가 정본을 "결정 대기"로 적고 모노레포 `docs/specs/`를 추천했던 것을 바로잡는 확인이다 |
| 결정일·결정자 | 2026-12-11, 한부용 |
| 기준 순서 | 기획서 v5 → 결정표 → Notion 개발 명세서 → `standard/` 수정안 → `sources/` 사본 |
| 남은 것 | 승인된 수정안을 Notion에 옮기는 담당·방식. 타입의 기준(OpenAPI·`app.schemas.contracts`·모노레포 계약서 중 무엇을 따를지)은 G6에 남겨 G1과 함께 정한다 |

## D-004 진행 중 개발은 임시 개발 명세서로 — 결정됨

| 항목 | 내용 |
|---|---|
| 결정 | 진행 중 개발 기준은 **임시 개발 명세서**(`standard/specs/`, D1~D6 양식)다. 맨 위에 **최종 아님**을 표시하고, 결정과 개발 진행에 따라 계속 최신화한다. 최종 확정 시 공식본인 Notion 개발 명세서(D-003)에 반영한다 |
| 결정일·결정자 | 2026-12-11, 한부용 |
| 임시값 | `〔임시·G〕` 값은 임시로 구현할 수 있다(담당자가 올리면 바꿈). **안전 G3 최소 시간 값·G12는 담당자가 올리기 전에 구현하지 않는다**(G16은 D-006으로 반영됨) |
| 기준 순서 | 기획서 v5 → 결정표 → 임시 개발 명세서 → Notion 공식본 → `sources/` 사본 |
| 관리 | 바뀔 때마다 `standard/specs/README.md`의 판·갱신일과 변경 이력을 고친다 |

## D-005 각자 역할대로 올린 내용을 명세에 반영 — 확인됨

| 항목 | 내용 |
|---|---|
| 내용 | 이 저장소는 승인 절차가 아니다. 각 팀원이 **자기 파트 문서에 올린 내용대로** 임시 개발 명세서를 고친다. 파트끼리 걸친 항목은 관련 담당끼리 맞추고, 다르면 **팀장 안지성**이 조율한다. 한부용은 저장소 관리(PR 검토·머지, 명세 반영·기록)와 자기 파트(인프라·Cooking)를 맡는다 |
| 확인일 | 2026-12-11, 한부용 |
| 경위 | audit 문서가 "결정권자 한부용·승인 뒤 확정" 틀로 쓰여 있었으나 저장소 목적(각자 올린 내용에 맞춰 명세 정리)과 맞지 않았다 |
| 영향 | 파트 문서의 "결정:"을 "담당:"으로 바꿨다. 명세 표시에 `〔반영·이름〕`을 추가했다 |

## D-006 안지성 제출(#3) 반영 — 반영됨

| 항목 | 내용 |
|---|---|
| 근거 | `standard/parts/agent.md` 1~4절(PR #3, 12/11 머지) |
| G2 단계 카드 | Planning이 단계 제목·상세 설명·단계별 재료와 분량을 만든다. 작업 분류용 Planning `label`은 화면 제목으로 쓰지 않고 원문에 없는 단계별 분량은 추정하지 않는다. 재료 분할·재사용 표시 규칙과 최종 필드 이름·자료형은 김민·김아현과 합의 대기. |
| G5 메뉴 인식 | 메뉴명·자연어·완성 음식 사진에 같은 메뉴 판정 정책을 적용한다. DB를 먼저 조회하고 같은 메뉴가 없으면 허용 조건에 따라 자동 외부 검색한다. 알레르기·제외 조건에는 웹 제안을 하지 않는다. TEXT 응답에 `decision`·`menu`·`decision_reason`을 전달하는 계약과 사진 입력의 기존 Celery Job 확장 방식은 김민과 합의 대기. `allow_external` 기본값은 False, 허용 경로에서는 명시적으로 True를 넘기는 안을 제안했다. 외부 검색 비동기 처리 가능 여부는 김민과 확인한다. dev 플래그는 한부용 확인 대기. 기존 `menu-plans` 경로를 쓰면 임시 구현으로 기록한다. |
| G16 조리 시작 | 이번 제출에서 사전 생성·사람 검수를 거친 시연 계획은 레시피 ID·버전·계획 지문을 확인하고 명시적 안전 승인 후 실행한다. 시연에도 D-002·G3 안전 조건을 적용한다. 검수된 일반 레시피는 승인된 실행 조건에 따르고, 미검수 자동 생성 계획은 미리보기로 제공한다. 안전 승인 주체는 팀 확인 대기(안지성 원문 표현: "한부용 개별 안전 승인 필요"). Cooking 시작 검사는 한부용 담당. |
| G3 최소 시간 | 안지성은 실제 가열 작업에 적용하고 가열 시작 시각부터 재는 방향을 제안했다. 적용 작업·최소 시간 값·기산 이벤트는 팀 안전 결정 대기이며 최소 시간 값은 비워 둔다. 승인된 값은 Planning 생성기에 반영 가능하며 적용 시 한부용의 Cooking 검증도 함께 변경한다. |
| D-001 | Planning 쪽 측정 요구 제거는 안지성 담당(Recommendation 파일 제외). |
| 명세 | 임시 개발 명세서 v0.4. 담당자 제출 반영과 제안·합의 대기를 구분한다. |
| 안지성에게 확인할 것 | WIP 스택(`claude/planning-p1-*`) 인정 여부, #149 온도계 분기의 측정 절차를 D-001에 맞게 정리, 대표 가라아게 레시피(#137 근거 `maff-chicken-karaage-v1`) |
