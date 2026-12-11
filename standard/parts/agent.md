# 파트 명세: Agent (Planning·Cooking·Recognition·Recommendation)

- 담당: 안지성 (`Ahnjiseong`)
- 상태: **초안 — 결정 대기**. 결정표에 기록되는 대로 채운다.
- 코드 범위(`one-shot-one-cook`): `backend/agent/**` (Cooking 엔진은 한부용 담당)

## 확정된 기준 (결정표)

- D-001·D-002: Planning 생성(`autogen.py`)의 측정 요구 제거 대상

## 결정 대기 (내가 답할 것)

★G2 단계 제목·분량 생산, ★G5 메뉴 인식 3건 연결, ★G16 시연 허용 범위 안 — 자세한 사실·선택지는 [findings](../../audit/findings.md), 배분은 [assignments](../../audit/assignments.md).

## 12/11 내가 할 일 (모든 팀원 같은 형식)

순서대로 하고, 결과와 의견을 이 문서에 적어 PR로 올린다(브랜치 `spec/agent-1211`). **마감: WIP push·★ 결정 의견 12/11 13:00, 실행 결과·나머지 의견 18:00** (전체 일정은 [assignments](../../audit/assignments.md)).

### 1. 작업 중인 코드 올리기 (WIP 브랜치)

- 로컬에만 있는 작업을 `one-shot-one-cook` 저장소에 브랜치 `wip/jiseong-<주제>`로 push한다. **main에 merge하지 않는다.** PR을 열 필요도 없다.
- 브랜치가 없으면 "없음"이라고 적는다.

> **내 WIP 브랜치**:
> - 브랜치 이름:
> - 담긴 작업 한 줄:

### 2. 코드 실행 확인

audit은 코드를 실행하지 않고 읽기만 했다. 아래를 **main(00583c3)과 내 WIP 브랜치**에서 실행해 결과를 적는다. 접속 정보·키·IP는 적지 않는다.

| # | 실행 | 확인할 것 | main 결과 | WIP 결과 |
|---|---|---|---|---|
| 1 | `cd backend; python -m pytest -q agent/tests` | Agent 테스트 전체 통과 여부(실패 목록 기록) |  |  |
| 2 | 가라아게 대표 시연 계획 생성(playground 또는 평가 스크립트) | 생성 정책의 `min_elapsed_sec`가 0인지, `db_registered=false`인지(G3·G16) |  |  |
| 3 | `auto_generate=True`로 검수 레시피 하나 계획 생성 | 검수 데이터를 건너뛰는지(`nodes.py:43`) |  |  |
| 4 | `run_menu_request`를 TEXT 3종(메뉴명·자연어·추천)과 `DISH_PHOTO`로 호출 | Agent 반환에는 `decision`·`decision_reason`이 있다(`menu_flow.py:69`). **HTTP TEXT 응답에는 없다**는 점과 `allow_external` 기본값 True 동작을 구분해 기록(G5) |  |  |

### 3. 결정 의견 (내 담당)

#### G2. 조리 카드의 단계 제목·상세·단계별 분량(생산자 없음)

- 선택지: ① Planning에 `title`·단계별 `ingredients[{name,amount_text}]` 추가, Backend가 같은 task ID로 투영 ② Backend가 기존 데이터로 조합
- audit 추천: ①
- 결정: 한부용
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (안지성)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G5. 메뉴 인식 3건(메뉴명·자연어·완성 사진) 연결과 웹 검색 허용

- 선택지: TEXT 응답에 `decision`·`menu`·`decision_reason` 추가, 사진은 기존 Celery Job 확장, 호출부에서 `allow_external=False` 명시, 알레르기 조건엔 웹 제안 금지. 3건 제출 포함 여부·dev 플래그
- audit 추천: 안1
- 결정: 한부용 + 인프라 확인
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (안지성)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G16. 미검수 자동 생성 계획으로 조리 시작(가라아게 시연은 DB 미등록 외부 레시피)

- 선택지: ① 시연 메뉴만 허용(플래그·표시 문구) ② 검수된 레시피만 ③ 현행 유지
- audit 추천: ①
- 결정: 안전 — 한부용 개별 승인
- 자세히: [findings](../../audit/findings.md)

> **내 의견** (안지성)
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### G3 (생성기 연동). 자동 생성 정책이 `min_elapsed_sec=0` 고정(`autogen.py:415`). 최소 시간 결정 시 Planning 생성기 쪽 변경 가능 여부

> **내 의견**
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

#### D-001 담당 확인. `autogen.py`·`recommendation/engine.py`·`policy.json`의 측정 요구 제거 담당이 안지성이 맞는지(decisions.md 담당표 '확인 필요')

> **내 의견**
> - 고른 안:
> - 이유:
> - 우려·추가로 필요한 정보:

### 4. 다른 파트 항목 의견 (선택)

다른 사람 담당 G에 의견이 있으면 G 번호와 함께 적는다.

> - G?:

### 5. 제출

1. **먼저 `git pull`** → 브랜치 `spec/agent-1211` 생성 (커밋·push는 에이전트가 명령을 안내하고 본인이 실행, AGENTS.md 1-4)
2. 위 칸을 채우고 handoff(`handoffs/YYYY-MM-DD/HHMM-<GitHub 계정>-<주제>.md`, 형식은 [handoffs/README](../../handoffs/README.md))를 함께 커밋·push → PR 생성(템플릿에 G 번호)
3. 한부용이 검토·승인하면 결정표(`audit/decisions.md`)에 기록된다

- 코드 작업 목록이 채워져 개발을 시작할 때: 이 세션에서 handoff를 쓰고, 코드 저장소에서 **새 개발 세션**을 연다(AGENTS.md 1-7, 에이전트가 시작 프롬프트를 준다).
- 언제든: 막히거나 다른 사람이 정해야 할 것이 생기면 Issue(결정 요청·전달 사항)와 단톡 메시지 초안을 에이전트에게 쓰게 하고, 확인 후 올린다(AGENTS.md 1-5)

## LangGraph 대조에서 나온 내 항목 (12/11, 근거: [LG-mapping](../../audit/reports/LG-mapping.md))

- **설명서 수정**: D-001 반영 9곳(LG:33·195·208·212·236·257·271·283·293). "서버 안전 최소 시간"은 G3 결정 전까지 동작하는 기능처럼 쓰지 않는다(자동 생성 계획은 지금 0초).
- **설명서 수정**: 노드 표에 "실제 등록 노드" 열 추가(독립 StateGraph 3개, 13/12/20, interrupt 없음, 대기는 API 재호출).
- **설명서·도면 수정**: Cooking 도면에 없는 분기 2개(완료 의도 → 완료 검증, 진행 중 → 계속 조리), 취향 기반 추천은 "구조화 RECOMMEND에서만 동작"으로, 참고 영상은 별도 `GET /v1/reference-video`로.
- **G16 관련**: `auto_generate`가 켜지면 검수 데이터를 읽지 않는다(`nodes.py:43`). 검수 데이터 우선 여부 제안.
- **확인 요청**: 가전 미승인 시 Agent 엔진은 재계획 요구(`engine.py:124-128`) — LG:180 "수동 조리 안내"와 어느 쪽이 의도인지.

## 이 파트의 명세

(결정 후 작성: API·필드·상태·오류·화면 등 이 파트가 지켜야 할 계약)

참고: LangGraph 설계 설명서 v1.1과 실제 코드의 대응표·D-001 수정 대상 줄은 [LG-mapping](../../audit/reports/LG-mapping.md).

## 코드 작업 목록

(결정 후 작성: 파일, 바꿀 내용, 합격 테스트)

## 다른 파트와의 경계

(결정 후 작성: 생산자·소비자, 필드 이름, 전환 순서)
