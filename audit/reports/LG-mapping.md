# LG 설계 설명서 v1.1 ↔ 코드 대응 (통합본)

> v1.1 리뷰 반영: astra(코드 정확성)·opus(설계 문서 관점) 모두 PARTIAL. 지적 9건을 코드에서 확인하고 반영했다(`LG-review-astra.md`, `LG-review-opus.md`).

> main 통합(2026-12-11). 원 보고서: `LG-w1-sol.md`(codex gpt-6.2-sol), `LG-w2-hydrogen.md`(agy gemini-4-hydrogen), `LG-w3-sonnet.md`(claude sonnet-5-5). 세 워커가 서로의 결과를 보지 않고 같은 과제를 수행했다. 기준 코드 00583c3, 정적 읽기만. 이 문서는 결정하지 않는다.

## 1. 세 워커가 일치한 사실 (main 원문 확인 ✓)

| 사실 | 근거 | 일치 |
|---|---|---|
| 상위 그래프·서브그래프 없음. **독립 `StateGraph` 3개**를 Backend가 따로 호출 | `entrypoints.py`, 세 `graph.py` | 3/3 ✓ |
| 등록 노드 수 Recognition 13 · Planning 12 · Cooking 20 | `planning/graph.py:36-50` ✓ 등 | 3/3 |
| **LangGraph interrupt·checkpointer·resume 미사용.** 그래프는 1회 실행 후 END, 사용자 대기는 응답 필드 + 새 API 호출 | `agent/` 전체 grep ✓(해당 없음) | 3/3 |
| READY/LIMITED/BLOCKED는 분기 edge가 아니라 `classify()`가 만드는 값. error/system 이슈 또는 단계 없음 → BLOCKED(단계 없고 limitation뿐이면 LIMITED), fixture·이슈 있음 → LIMITED, 나머지 READY | `planning/nodes.py` `classify` ✓ | 3/3 |
| 음식 사진·재료 사진·영상 링크·웹 레시피 탐색은 **Recognition 그래프 밖 함수** | `workers/jobs.py:46-83`, `menu_flow.py`, `video_link.py` | 3/3 |
| Recognition → Planning 자동 연결 없음. 앱 세션 입력은 `recipe_ids`뿐(**`recipe_version` 없음**, 버전 고정 `SelectedMenuInput`은 playground·스크립트 전용), 외부 원문은 `menu-plans` 미리보기에서만 | `contracts.py:36-62` | 3/3, 리뷰 정정 |
| 음성 완료: Backend 음성은 `next_step` 의도만 분류하고, **Flutter가 이를 받아 현재 단계의 `task_completed`를 요청**하면 서버가 완료 조건을 검증한다. 즉 음성 → 완료 검증 경로는 앱(Flutter 경유)에 **있다**. Agent `dialogue`의 완료 제안은 앱에서 쓰지 않음 | `meal_preferences_page.dart:122-133` ✓, `cooking_voice.py` | 리뷰 정정(워커 3명 모두 Flutter 미확인) |
| **ThinQ 상태 조회 호출 없음**, 가전 명령은 제안 객체만(전송·조회 없음) | `app/`·`agent/cooking` grep ✓ | 3/3 |
| **가전 작업은 앱에서 진행할 수 없다.** Backend의 Agent 조리 세션은 `task_completed` 이벤트만 받는다(`EVENT_NOT_SUPPORTED`). 그래서 가전 승인·`appliance_started`가 Agent에 닿지 않고, 승인 여부와 관계없이 가전 작업은 `SETTINGS_NOT_APPLIED`로 시작 불가. (Agent 엔진 자체는 미승인 시 재계획 요구) | `sessions.py:196-197` ✓, `engine.py:108-109,124-128` ✓ | 리뷰 보강. 실제 DB에 가전 작업이 있는지는 미확인 |
| **조리 중 사진 확인은 앱에서 쓸 수 없다.** Agent 조리 세션은 사진을 `PHOTO_CHECK_UNAVAILABLE`로 거절 | `sessions.py:140-141` ✓ | 리뷰 보강 |

## 2. LG ↔ 코드 차이 (요약, 전체 표는 `LG-w3-sonnet.md` 4절)

- **구조**: LG는 세 그래프가 이어진 흐름과 대기 노드를 그렸지만, 코드는 독립 호출 + API 재호출이다. LG 스스로 "논리 노드"라 했으므로 오류라기보다 **논리 설계와 구현 단위가 다르다**는 사실. LG에 "등록 노드" 열을 추가하는 것을 권함.
- **부분 구현**: 취향 기반 추천은 구조화 `RECOMMEND` API에서 `semantic_query`가 있거나 인기도가 켜진 경우에만 동작하고, 자연어 TEXT 추천 요청은 추가 정보 요청(`RECOMMENDATION_DETAILS_REQUIRED`)으로 끝난다(`recommendation_nodes.py:39-46`, `nodes.py:117-118`). LG:113도 "구현 범위는 확인 대상"이라 밝힘.
- **다른 방식으로 구현**: 불명확 메뉴는 대기 노드 대신 `search_by_name`을 돌려주고 사용자가 새 요청으로 메뉴명을 입력. 기준 인분 미확인은 대기 없이 LIMITED.
- **앱에서 미연결**: ThinQ 조회·Mock 전송, 가전 승인 이벤트, 조리 중 사진 확인(위 1절), 참고 영상(별도 `GET /v1/reference-video`, LG:50·163·169와 다름), 기준 인분 사후 보완(`replan`은 인분·취향만 받음, `sessions.py:106-123`).
- Backend는 한 번에 한 작업만 시작(LG:173의 병행 단계와 다름).
- **LG와 다른 우선순위**: `auto_generate`(선택 플래그, 기본 False)가 켜지면 검수 데이터를 읽지 않고 생성한다(`nodes.py:43`, `enrichment.py:13-15`). LG:138 "충분하면 기존 데이터"는 플래그가 꺼진 경우에만 맞다. G16과 연결.
- **LG:10** `docs/oneshot-onecook-plan.md`는 저장소에 없음.

## 3. D-001로 고쳐야 할 LG 문장

LG:33·195·208·212·236·257·271·283·293 — "측정", "측정값", "추가 측정", 중심온도 입력 검증 기록. 방향: 사용자 안전 확인 + 서버 안전 최소 시간(D-002). **단, 지금 자동 생성 계획은 최소 시간이 0으로 고정돼(`autogen.py:415`, `validator.py:85`) 서버 최소 시간 검사가 실제로 걸리지 않는다.** G3 결정 전에는 LG에 "서버 안전 최소 시간"을 동작하는 기능처럼 쓰지 않는다. "사진만으로 속까지 익음을 확정하지 않는다"는 원칙은 유지. 상세는 `LG-w3-sonnet.md` 4절 하단.

## 4. 도면 PNG 3장 ↔ 설명서 (main 직접 확인)

- Recognition·Planning 도면은 설명서 표와 노드·분기 라벨이 일치.
- Recognition 도면: `추천 요청 → 재료 정규화`만 있고 LG:85·113의 취향 기반 경로가 없다(코드도 미구현).
- Cooking 도면: LG:189 "명시적 완료 의도 → 완료 조건 검증"과 LG:198 "상태 정상이나 진행 중 → 계속 조리" 분기가 도면에 없다.
- Cooking 도면 노드 `사용자 추가 질문·측정 요청` → D-001로 이름 변경 대상.

## 5. findings 연결

| G | 이 조사로 보태진 사실 |
|---|---|
| G3 | 가전 작업의 기산 이벤트는 이미 있다: 사용자 확인 `appliance_started`가 `started_at`을 기록(`engine.py:138-145`). 하지만 앱 세션이 이 이벤트를 받지 않으므로(1절) 가전 작업의 최소 시간도 앱에서는 동작하지 않는다. G3에서 정할 것은 적용 작업과 시간값 |
| G5 | 웹 탐색은 그래프 밖 `menu-plans` 경로뿐(R2와 일치) |
| G16 | `auto_generate`가 검수 데이터를 건너뜀 |
| G10 신규 사실 | 가전 작업은 승인 여부와 관계없이 앱에서 진행 불가(1절). LG:180·206 "미승인 → 수동 조리 안내"와도 다름. 가전 흐름을 제출 범위에 넣을지 결정 필요 |
| G12 | 조리 중 사진 확인이 Agent 세션에서 거절됨 → 사진 화면 범위 결정과 연결 |
| G4 | `replan`으로 기준 인분을 나중에 보완할 수 없음 |
| G7 | 작업 상태·계획 판정·세션 상태가 별개 값이라는 LG:257 진술이 코드와 일치 |

## 6. 워커 간 차이와 main 판정

- hydrogen은 handoff가 짧고(29줄) 본문을 결과 파일에 남겼다. 결론은 sol·sonnet과 같다. 미확인 파일 범위가 더 넓다(`planning/state.py` 등 미열람).
- 음성 완료 경로는 세 워커 모두 Flutter를 확인하지 않아 "연결 없음"으로 읽었고, 리뷰(astra)가 Flutter에서 연결을 찾아 정정했다(main 확인).
- 상충하는 사실은 발견하지 못함.

## 7. 확인 못 한 것

코드 실행·테스트, Flutter 쪽 음성 `next_step` 처리, `check_rules.py`·`policy.json` 세부, 실제 DB의 가전 요구 데이터, 배포 플래그, PR #134 이후 main.
