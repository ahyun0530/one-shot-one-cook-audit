# 파트 명세: Backend API·세션·DB

- 담당: 김민 (`alsdldhkdwk3-commits`)
- 상태: **초안 — 담당 제출 대기**. 올린 내용이 임시 개발 명세서에 반영되면 `audit/decisions.md`에 기록된다(D-005).
- 코드 범위(`one-shot-one-cook`): `backend/app/**`, `backend/migrations/**`, `backend/openapi.json`

## 확정된 기준 (결정표)

- D-003·D-004: 진행 중 개발 기준은 [임시 개발 명세서](../specs/README.md)(최종 아님)와 [결정표](../../audit/decisions.md), 공식본은 팀 Notion `개발 명세서`. 이 문서는 내 할 일·의견 기록용이다.
- D-001·D-002: `app/schemas/contracts.py`, `app/services/agent_cooking.py` 측정 분기 제거, `safety_confirmed` 유지

## 담당 제출 대기 (내가 올릴 것)

- 내 파트에 걸린 항목: G2(Session 투영 — 안지성 생산 쪽은 반영됨 D-006, 필드 이름·자료형은 합의 대기), G4(`base_servings`), G5(TEXT 응답 필드 — 안지성 제안 반영됨 D-006, HTTP·사진 계약은 김민과 합의 대기), G7(`plan_version`), G8(SQLite 알려진 차이), G10·G11(API 목록), G13(오류 코드) → [임시 개발 명세서](../specs/README.md)

★G1 OpenAPI 재생성 절차, G8 D4 저장 구조, G10·G11 API 목록, G13 오류 코드, G17 폴링·완료 요약 — 자세한 사실·선택지는 [findings](../../audit/findings.md), 배분은 [assignments](../../audit/assignments.md).

### 참고 자료 (12/11 한부용, 코드 저장소 PR·팀 기록에서 확인)

김민이 12/9~12/10에 이미 한 작업 중 아래 결정과 관련된 것. 의견을 쓸 때 참고하고, 틀린 내용이 있으면 고쳐 준다.

| PR (병합일) | 내용 | 관련 |
|---|---|---|
| #137 (12/10) | Planning 검증 실패 후 재시도 개선. **치킨 가라아게 `maff-chicken-karaage-v1` 2인분**을 실제 OpenAI `gpt-4.1-mini`로 단독 2회 READY, FastAPI → Redis → Celery 1회 READY, 같은 세션 `/start` 200. dev 화면·조리 완료는 미검증 | 대표 가라아게 레시피 선택(안지성 2절 2-1), G16 |
| #139 (12/10) | 상세 Planning에서 검수 표시된 amount·unit을 우선 적용, 기존 레시피는 원문 수량 해석. MF-8-v2 1~4인분 READY | G4 기준 인분·분량 |
| #127 (12/10) | 사용자 가전 모델 등록·조회 API | G10 가전 API, G11 코드에만 있는 API |
| #126 (12/9) | 맞춤 계획 503 오류 해결, dev 배포(`gpt-4.1-mini`) | G17 작업 폴링 |

- 팀 기록(12/8): 영상 분석·조리 중 음성은 Gemini, 나머지는 OpenAI로 정리. 12/10 조리 시작 검증용 `AGENT_COOKING_ENABLED` 켜기로 함(#141).
- 확인 필요: #137의 READY는 `maff-chicken-karaage-v1`(공유 DB, 검수 표시 `imported`) 기준이다. audit이 적은 다른 후보 `ext-b474ad2f3d840b82`와 어느 쪽을 시연에 쓸지 의견을 4절에 적어 준다.

## 12/11 내가 할 일 (모든 팀원 같은 형식)

순서대로 하고, 결과와 의견을 이 문서에 적어 PR로 올린다(브랜치 `spec/backend-1211`, 한부용이 검토·머지). git이 어려우면 단톡으로 한부용에게 보내면 한부용이 기록한다. **마감: 12/12 11:00** — WIP push, 실행 결과, 결정 의견 모두(12/12 15:00 1차 리허설 전) (전체 일정은 [assignments](../../audit/assignments.md)).

### 1. 작업 중인 코드 올리기 (WIP 브랜치)

- 로컬에만 있는 작업을 `one-shot-one-cook` 저장소에 브랜치 `wip/min-<주제>`로 push한다. **main에 merge하지 않는다.** PR을 열 필요도 없다.
- 브랜치가 없으면 "없음"이라고 적는다.

> **내 WIP 브랜치**:
> - 브랜치 이름:
> - 담긴 작업 한 줄:

### 2. 코드 실행 확인

audit은 코드를 실행하지 않고 읽기만 했다. 아래를 **main(00583c3)과 내 WIP 브랜치**에서 실행해 결과를 적는다. 접속 정보·키·IP는 적지 않는다.

| # | 실행 | 확인할 것 | main 결과 | WIP 결과 |
|---|---|---|---|---|
| 1 | `backend\test.cmd` (= compose api 컨테이너에서 `pytest tests/test_contract.py`) | 계약 테스트 통과 여부 |  |  |
| 2 | `cd backend; docker compose -f compose.yaml exec -T api python -m pytest -q tests/test_agent_cooking.py` | Agent 세션 테스트 통과 여부 |  |  |
| 3 | Agent 조리 세션에 `appliance_approved` 이벤트 전송 | HTTP 이벤트 타입에 없어 **입력 검증에서 422 `INVALID_INPUT`**으로 막히는지(`contracts.py:291-311`). 타입에 있는 다른 이벤트는 서비스에서 `EVENT_NOT_SUPPORTED`(`sessions.py:197`)인지 구분(G10) |  |  |
| 4 | Agent 조리 세션에 조리 사진 업로드 | `PHOTO_CHECK_UNAVAILABLE`로 거절되는지(G12) |  |  |
| 5 | 실행 서버 `/openapi.json`을 받아 커밋된 `backend/openapi.json`과 diff | 누락 경로·필드 목록이 audit 결과(경로 7개)와 같은지(G1) |  |  |
| 6 | dev DB 조회: 레시피 중 `base_servings` 있는 건수, 가전 요구 단계가 있는 레시피 수 | G4·G10 실제 데이터 규모(값만 기록, 접속 정보는 적지 않음) |  |  |

### 3. 결정 의견 (내 담당)

#### G1. openapi.json이 코드보다 뒤처짐(경로 7개·필드 누락)

- 선택지: G2~G5·D-001 반영 뒤 라우터에서 재생성 + CI 차이 검사
- audit 추천: 절차 동의 여부만
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G8. D4 PostgreSQL 16표 ↔ 실제 SQLite `records`

- 선택지: 제출 전 이전 안 함, D4에 '알려진 차이' 명시, 이전은 제출 후
- audit 추천: 좌측
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G10. 명세에만 있는 API 10개 + **가전 작업이 앱 세션에서 진행 불가**

- 선택지: ① 가전 흐름 제출 포함(Backend 이벤트 전달 + 화면) ② 제외하고 v5·명세 문구 정리
- audit 추천: 결정 필요(작업량 고려)
- 담당: 공동: 김민(API·이벤트 전달)·김아현(가전 화면)·한부용(Cooking 가전 처리), 다르면 안지성 조율. API 쪽은 이 문서에 올린 내용대로 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G11. 코드에만 있는 API + 음성

- 선택지: 명세에 추가 또는 코드 제거
- audit 추천: 명세에 추가
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G13. 오류 코드·멱등·동의

- 선택지: 코드 기준으로 명세 정리
- audit 추천: 코드 기준
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G17. 작업 폴링·완료 요약·추천 소비 계약

- 선택지: 코드 기준 명세화
- audit 추천: 코드 기준
- 담당: 김민. 이 문서에 올린 내용대로 명세에 반영한다
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (김민)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G2 (Backend 투영). Planning이 만든 단계 제목·분량을 같은 task ID로 Session에 옮기는 일

> **내 의견**
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G4 (생성 요청). 새 세션 생성 시 `base_servings` 전달(지금은 `auto_generate`일 때만, `contracts.py:62-69`)

> **내 의견**
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G5 (HTTP 응답). Agent `run_menu_request`는 `decision`을 반환하지만 HTTP TEXT 응답엔 없음 — 노출 방식

> **내 의견**
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G7 (버전). `plan_version`·`task_revision` 의미와 초기값

> **내 의견**
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G12 (사진 거절). Agent 세션 사진 `PHOTO_CHECK_UNAVAILABLE` 유지 또는 연결

> **내 의견**
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

### 4. 다른 파트 항목 의견 (선택)

다른 사람 담당 G에 의견이 있으면 G 번호와 함께 적는다.

> - G?:

### 5. 제출

1. 위 칸을 채운다.
2. 브랜치에서 PR로 올린다(GitHub 웹·로컬·AI 중 편한 방법). AI로 작업했다면 handoff도 함께 올린다.
3. 한부용이 PR을 검토·머지하고, 올린 내용을 임시 개발 명세서에 반영해 `audit/decisions.md`에 기록한다(D-005). 다른 파트와 다르면 팀장 안지성이 조율한다.

- 코드 작업 목록이 채워져 개발을 시작할 때: 이 세션에서 handoff를 쓰고, 코드 저장소에서 **새 개발 세션**을 연다(AGENTS.md 1-7, 에이전트가 시작 프롬프트를 준다).
- 언제든: 막히거나 다른 사람이 정해야 할 것이 생기면 Issue(결정 요청·전달 사항)와 단톡 메시지 초안을 에이전트에게 쓰게 하고, 확인 후 올린다(AGENTS.md 1-5)

## LangGraph 대조에서 나온 내 항목 (12/11, 근거: [LG-mapping](../../audit/reports/LG-mapping.md))

- **G10**: Agent 조리 세션이 `task_completed`만 받는다(`sessions.py:196-197`). 가전 승인·`appliance_started`가 Agent에 닿지 않아 **가전 작업은 앱에서 시작 불가**. 가전 흐름을 제출 범위에 넣으면 이벤트 전달 필요.
- **G12**: Agent 조리 세션이 사진을 `PHOTO_CHECK_UNAVAILABLE`로 거절(`sessions.py:140-141`).
- **G4**: `replan`은 인분·취향만 받아 기준 인분을 나중에 보완할 수 없다(`sessions.py:106-123`).
- **G1·G2 관련**: 세션 생성 입력에 `recipe_version` 없음(`contracts.py:36-62`).
- 참고: Backend는 한 번에 한 작업만 시작(설명서의 병행 단계와 다름).

## 이 파트의 명세

(결정 후 작성: API·필드·상태·오류·화면 등 이 파트가 지켜야 할 계약)

## 코드 작업 목록

(결정 후 작성: 파일, 바꿀 내용, 합격 테스트)

## 다른 파트와의 경계

(결정 후 작성: 생산자·소비자, 필드 이름, 전환 순서)
