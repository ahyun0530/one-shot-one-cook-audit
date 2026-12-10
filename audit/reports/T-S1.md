> 워커: claude sonnet-5-5 high (crew `audit-ts1-sonnet`, DONE, $2.74). main 표본 검증: v5:421·424·629(경과 시간 표시, 재계산 제외), D2:69, API:325(로그인 API 없음), D4:11(세션당 레시피 1개) — 모두 일치. 그 밖의 근거는 V 단계에서 교차 검증.

# T-S1 명세 내부 모순 조사 handoff (2026-12-11)

## Purpose
기획서 v5 ↔ D1 ↔ D2~D6, D 판끼리, 모노레포 계약서 ↔ D3·D5의 모순을 근거 줄과 함께 보고한다. 판정·결정은 하지 않고 추천안만 낸다.

## Status
완료(부분 미조사 있음). 코드·명세 수정 없음. 만든 파일은 이 handoff 하나다. 기준 코드 커밋 00583c3.

## Decisions and why
- 판 판단은 `sources/README.md` 표를 따랐다. D1 v4, D6 v0.3을 최신으로 보고 D1 원본·D6 v1/v2는 대체본으로 두었다.
- D-001·D-002는 재논의하지 않고 영향 위치만 보완했다.
- 안전 관련 항목은 3.3 규칙에 따라 "개별 결정"으로만 표시했다.

## 조사 보고

### 약어
`v5`=sources/10_plan/기획_V5_원샷원쿡_(최종본).md, `D1`/`D2`/`D4`/`D5`/`D6`=sources/20_spec의 최신판, `API`=API_-_Contract.md, `AGENT`=AGENT_-_Contract.md, `VAL`=Validation.md, `SCR김`=30_context/화면_설계서(김주원).md, `RIC`=50_team_delivery/recognition_안지성/recognition-integration-contract.md. 아래는 `code/docs/contracts/`: `CS`=cooking-session-contract.md, `HO`=agent-backend-handoff.md, `GEN`=generated-planning-cooking-draft.md, `EXT`=external-recipe-source.md, `ING`=ingredient-recognition-contract.md, `PBI`=planning-backend-integration.md. `OA`=code/backend/openapi.json, `CT`=code/backend/app/schemas/contracts.py.

### 대상별 상태
| 대상 | 상태 | 항목 |
|---|---|---|
| v5 ↔ D1 | 불일치 | 11, 12, 14, 21, 29 |
| v5 ↔ D2·D5 | 불일치 | 11, 12, 27 |
| D1 ↔ D2 | 조사한 화면·API 연결은 일치. D2 부속 문서는 불일치 | 26 |
| D2 ↔ API(화면의 API·EVT ID) | 일치(대조한 범위) | 측정·재계산은 11, 보완절 |
| API ↔ AGENT ↔ D5 | 불일치 | 08, 09, 10 |
| API ↔ D4 | 불일치 | 01~04, 18~20 |
| API ↔ VAL | 일치(대조한 범위) | 재계산·측정은 11, 보완절 |
| API·D1 ↔ D6 | 부분 불일치 | 26, 30, B5 |
| 계약서 ↔ API·D5 | 불일치 | 06, 13, 15, 17, 23, 24, 30 |
| 계약서끼리·JSON Schema | 불일치 | 25, 31 |
| 식재료 인식 JSON Schema ↔ ING | 일치(필드·enum) | - |
| OA ↔ API·계약서 | 불일치 | 05, 06, 07, 24 |
| D1 원본, D6 v1·v2 | 비적용(대체본) | - |

### 불일치 표
"동작" 열: 명세 대조라 실행·배포 확인은 하지 않았다. "미확인"은 그 뜻이고 "로컬코드"는 소스 줄만 본 것이다. "판"은 참조 판 추정이며 모두 추정이다.

| F | 대상 | 범위 | 유형 | 근거 A / B | 동작 | 판(추정) | 영향 | 추천안 |
|---|---|---|---|---|---|---|---|---|
| F-S1-01 | `sessions.recipe_id`, `API-01 recipe_ids` | v5 포함(v5:257, 482 검증 조건부) | 명세내부 | D4:11,199 "세션당 기준 레시피 1개", tasks에 recipe_id 없음(D4:233-259) / API:116, D1:33,48, D5:377 최대 2개 | 미확인 | D4 v1.2가 병행 미반영 | 차단 | D4에 세션-레시피 1:N과 tasks.recipe_id. D1·D3·D5가 일치 |
| F-S1-02 | `plan_version`, `state_version`, `task_version`/`task_revision` | 기술상 필요 | 명세내부 | D4:207-208,214 plan_version 기본 1·state_version 별도, D4:246 task_version / API:67 생성 0·상태 버전 하나, API:215 task_revision, CS:22,36 | 미확인 | D4가 v1.1 계약 이전 | 차단 | API·CS 의미로 통일하고 D4 수정. 소비자 계약이 그쪽 |
| F-S1-03 | `session.state`, `hold`, `safety_check_records` | 기술상 필요 | 명세내부 | API:82-83,251 / D4:474,489 `abandoned` 있고 plan_failed·saved·cancelled 없음, sessions에 hold 없음(D4:196-214), 테이블 목록에 기록 테이블 없음(D4:22-38). OA:4393-4399 `waiting_setting` 없음(D6:61은 사용) | 미확인 | 동일 | 차단(DB) | D4를 D3 상태로 맞춤. waiting_setting 유지 여부 결정 |
| F-S1-04 | `job.type/status`, `task.state`, `judgement` | 기술상 필요 | 명세내부 | API:84,86,88 / D4:476 `skipped`, D4:478-479 purpose·`running/done/needs_retake`, D4:481 decision 6종 | 미확인 | 동일 | 차단(DB) | D3 enum 기준, DB 내부값을 따로 두면 대응표 명시 |
| F-S1-05 | `PhotoOutput.judgement/next_action/unknown_reason`, `safety.level` | v5 포함(v5:387-391) | 명세내부 | API:88-91 / OA:3995-4035 ADJUST·STOP_FOR_SAFETY 없음, reason 2종. D5:876 `STOP` ↔ API:91 `stop` | 로컬코드 미대조 | OA가 C0 | 제출 필수. STOP 관련은 안전·개별 결정 | D3 값 유지, OA에 없는 값은 제출 범위 결정. 대소문자는 소문자 |
| F-S1-06 | 이벤트 `type` | 기술상 필요 | 명세내부 | API:104,165-176 EVT-01~13 / CS:38-48 다른 이름(check_*, appliance_*, abort) / OA:723-725 3종만(EVT-10·11 없음) | 미확인 | CS는 Agent 내부용 | 차단 | API=앱↔Backend, CS=Backend↔Agent로 층을 명시하고 대응표 작성 |
| F-S1-07 | `Complete`, `Session`, `CreateSession`, 누락 경로 | 기술상 필요 | 명세내부 | CS:229-234, HO:122 `safety_confirmed`·`cooking`·`base_servings` / OA:3366-3401,3505-3546,4368-4443에 없음(extra 금지). CT:58-70,82-96,291-296에는 있음. OA에 guest-tokens·recognitions/text·recommendations·menu-plans·questions·voice-intent 없음 | 로컬코드 | OA 재생성 누락(원인 미확인) | 차단 | openapi.json 재생성(VAL:17 TC-API-03). Flutter 모델 기준이 됨 |
| F-S1-08 | `agent.entrypoints`, `TaskDraft` | 기술상 필요 | 명세내부 | AGENT:41-46 `run_utterance` 포함 / D5:693-698 `run_menu_recognition`, utterance 없음 / CS:8-11, PBI:20-23 다른 함수. AGENT:48 TaskDraft ↔ PBI:76 `task_drafts` 항상 [] | 미확인 | AGENT·D5가 구현 이전 | 차단 | 실제 진입점 목록(계약서)을 D3 AGENT에 반영. T-C1·C2 확인 후 |
| F-S1-09 | 계약 정본 선언 | 기술상 필요 | 명세내부 | API:12 schemas.py·agent_contract.py(자료 폴더에 없음), D5:33 `app.schemas.contracts`, HO:3 소스·JSON Schema 우선, 개발_문서_목록.md:99 저장소 docs/ | 미확인 | - | 차단 | D-0에서 단일 출처 하나로 확정(모노레포 docs/specs + 생성 OpenAPI) |
| F-S1-10 | `cooking_core`, checkpointer, `thread_id` | 기술상 필요 | 명세내부 | AGENT:31-37 packages/cooking_core·build_timeline / D5:842-864 app/core, 다른 함수. D4:555,559 PostgreSQL·`cooking:{session_id}` / D5:802,812 SqliteSaver·job_id, CS:28 Cooking은 checkpointer 없음 | 미확인 | AGENT v1.1 미승인 | 제출 후 | D5 v2.3 기준으로 D4·AGENT 문구 수정 |
| F-S1-11 | 전체 일정 재계산(EVT-09, `changes`, `alerts`) | **v5 명시 제외**(v5:424,629) | 명세내부 | D5:19,594-599,786-796 제외 / D1:66,75,85(FR-VIS-04 필수),131,134-135, D2:70,99, API:172,216, AGENT:33-35, VAL:26, D6:47,91,167 | 미확인 | D1·D3(12/2)가 D5(12/3) 이전 | 차단 | 현재 단계 보정만 남기고 후속 일정 재계산 삭제. 범위 밖(3.3), 제거는 한부용 결정 |
| F-S1-12 | 경과 시간 표시 | v5 포함(v5:421) | 명세내부 | v5:421, D5:572 표시 / D1:57, D2:69 "남은·경과 시간 상시 표시하지 않음" | 미확인 | D1 v4가 v5 이전 | 제출 필수 | v5대로 경과 시간 표시, 남은 시간은 미표시(상위 기준) |
| F-S1-13 | 미검수 계획의 조리 시작 | v5 제한(v5:633 "무조건 실행" 제외), 코드 검증으로 충분한지 미정 | 명세내부 | CS:216-219 자동 생성 READY면 시작 가능 / CS:32, GEN:26, EXT:53, D4:165,529, D1:36, v5:319 검수 필요 | 로컬코드 미대조 | CS §11(12/10)만 갱신 | 차단. **안전·개별 결정** | 시연 허용 범위(플래그·표시 문구)를 한부용이 명시 승인. 승인 전 확대 금지 |
| F-S1-14 | DB 미등록 메뉴 | 검색은 v5 포함(v5:226,625), 실행은 미정 | 명세내부 | v5:226 외부 검색 / D1:36 FR-IN-10 계획 미생성·지원 메뉴 제안, D5:263. RIC:162-163 미리보기만(executable=false) | 미확인 | D1이 v5 이전 | 제출 필수 | 검색·미리보기 허용, 조리 시작은 DB 레시피만. D1 FR-IN-10 문구 수정 |
| F-S1-15 | `plan_status` READY/LIMITED/BLOCKED | v5 포함(v5:311-321) | 명세없음 | v5:313-317 / API:82,86 plan_failed뿐, D4 없음. PBI:114-120, OA:4134-4140에는 있음 | 로컬코드 미대조 | D3·D4가 이전 | 제출 필수 | D3·D4에 plan_status 추가 |
| F-S1-17 | 재촬영 연속 한도 | 미정 | 명세내부 | API:205,331, VAL:27, D6:53 2회 / CS:116, HO:95 기본 3 | 미확인 | 계약서가 D3 미반영 | 제출 필수 | 2회로 통일(D1·D3 흐름 기준, 설정값 변경만) |
| F-S1-18 | 상태 사진 보존 | 기술상 필요(D1:125 NFR-11) | 명세내부 | API:329 7일 후 삭제 / D4:557,560 처리 종료 후 삭제·TTL 30분 제안 | 미확인 | 둘 다 제안값 | 제출 필수 | 개인정보 안내 문구와 함께 하나로 결정. 짧은 보존(D4) 우선 추천 |
| F-S1-19 | `preferences` 키 | v5 포함(v5:274) | 명세내부 | D4:498-499 spiciness·saltiness·texture·doneness / OA:4164-4182, planning-input.schema spicy·salt. D1:34 식감·익힘 미제공 ↔ SCR김:51 제공 | 로컬코드 | D4 초기안 | 제출 후 | spicy·salt로 통일, texture·doneness 삭제 |
| F-S1-20 | 가전 종류·`source`·`connection` | 기술상 필요 | 명세내부 | D4:467,469-470 / API:98-99 / OA:2815-2820 (`hybrid`) | 미확인 | D3 "임시" 표기 | 제출 필수 | 실제 시드·카탈로그 값 확인(T-C3) 후 D3·D4 통일 |
| F-S1-21 | 명판·모델명 입력 | v5 포함(v5:137) ↔ D1 제외 | 명세내부 | v5:137 / D1:20, D6:158 제외. D4:469,478에는 nameplate 잔존 | 미확인 | D1 v4 결정이 v5에 미반영 | 제출 후 | 목록 선택 유지(D1·D2 일치), v5와의 차이는 결정 기록 |
| F-S1-22 | 원격 가열 | v5 제한(v5:411,632 "승인 없는" 가열) | 명세내부 | v5:411 승인 절차 / D1:76,121, D5:895 원격 시작 자체 금지 | 미확인 | - | 제출 후. **안전** | D1 금지 유지(3.3), v5 문구는 해석만 기록 |
| F-S1-23 | `utterances` / `questions`·`voice-intent`, `intent` | v5 포함(v5:358-372) | 명세없음 | API:105,141 intent 8종 / main.py:279,286, CT:181-196 intent 3종. cooking-speech도 D3에 없음 | 로컬코드 | D3 v1.1 이전 설계 | 제출 필수 | 동작 경로를 D3에 반영(T-C2·C4 확인 후) |
| F-S1-24 | 참고 영상 API | v5 포함(v5:430-434) | 명세내부 | API:140 `GET /v1/sessions/{id}/videos`(2차), D1:49 필수 / OA:2672 `GET /v1/reference-video`, 응답 title·url(CT:168-174) / HO:74 start_sec·end_sec·mode | 로컬코드 | - | 제출 필수 | 현 경로로 D3 갱신, 구간 필드는 제출 후 |
| F-S1-25 | 계약서 현행성 | 기술상 필요 | 명세내부 | HO:18, CS:52,206 "Agent 이벤트 미연결" / CS:224-234, HO:121 연결됨. PBI:3 "미구현"(6ad8321) / HO:122 | 미확인 | 부분 갱신 | 차단(혼동) | 옛 절에 "대체됨" 표시 |
| F-S1-26 | 오래된 판 참조 | - | 명세내부 | D2:3→SCR김(v4, 7행 김치찌개·27 명판·73 남은 시간·76 호출어·114 물 추가↔D1:85·143 보정 재적용↔D1:99). 개발_문서_목록.md:45,72,97 김치찌개. D6:86,180 "기획서 12-5/12-4"(v5에 없는 절). API:321 12/22 시연 ↔ D5:8 12/14 | 비적용 | v4 잔존 | 제출 후 | 대체 표시·링크 제거 |
| F-S1-27 | 추천 후보 수 | v5 포함(v5:243 최대 5+더 보기) | 명세내부 | D5:200 3~5 / ING:123, CT:121 최대 3 | 미확인 | - | 제출 후 | 추천 목록과 문장 검색의 한도를 나눠 명시 |
| F-S1-28 | `package_photo` | v5:279 일부 포함, 입력 방식은 미정 | 명세내부 | D5:706 신규 입력 제안 / API:136 kind에 없음 | 미확인 | D5 v2.3 추가 | 제출 후 | 제출 범위 제외 표시 |
| F-S1-29 | 재료 대체 안내, 자연어 조건 입력 | v5 포함(v5:177-186,297) | 명세없음(D1) | v5 / D1:23-38,46-47 대응 FR 없음 | 미확인 | D1 v4가 v5 이전 | 제출 후(자연어는 B4) | 제출 범위를 한부용이 결정 |
| F-S1-30 | 오류 코드 | 기술상 필요 | 명세없음 | API:279-300에 없음 / D6:63 `GUEST_DISABLED`, CS:230-231 `SAFETY_*`, HO:122-123 `FEATURE_DISABLED` | 로컬코드 일부 | D3 이후 추가 | 제출 필수 | D3 오류 표에 추가 |
| F-S1-31 | `check_confirmed.payload.measurement`, `TaskCheck.measurement` | 기술상 필요 | 명세내부 | CS:221 필드 있음 / cooking-event.schema.json:1214-1323, 1826-1936, cooking-response.schema.json:1055-1165에 없음(extra 금지). HO:3은 Schema 우선 | 미확인 | Schema 재생성 누락 | 제출 필수 | D-001 반영 때 필드 제거 후 Schema 재생성. **안전 반영분** |

(F-S1-16은 결번: 아래 D-002 보완으로 옮김.)

### D-001·D-002 영향 위치 보완 (재논의 아님)
- 결정표의 D2:103, API:261은 현재 sources 사본에서 D2:101, API:259다.
- 추가 위치: D1:87("별도 측정 방법 안내") · D2:46,72,100 · API:90,93,108,176(EVT-13),205,217,232-259,312,339 · VAL:27,28,45,51,73 · D5:539,892 · D6:47,48,53,64 · CS:219,221,231,239 · GEN:34-36,46-50 · EXT:46 · OA:4012.
- **공백:** D3의 `safety_check.method`(API:93)에는 사용자 확인 방식이 없고 닭고기는 `temperature_measure`만 인정한다(API:108,237). D-002의 `SAFETY_CONFIRMATION`/`safety_confirmed`는 CS:230에만 있다. 추천: D3의 EVT-13을 지우고 `task_completed + safety_confirmed: true`, 미확인 422로 정의.
- **추가 결정 필요(안전):** `next_action=MEASURE`는 온도 외에 재촬영 초과·연장 한도(API:205,217,312)에도 쓰인다. 값 자체를 지울지, "직접 확인" 의미로 남길지 정해야 한다. 추천: 값은 남기고 의미를 "직접 확인"으로 변경.

## B1~B5 관련 사실

### B1 단계 제목·상세·분량
| 문서 | 짧은 제목 | 상세 설명 | 재료·분량 |
|---|---|---|---|
| v5:348-354 | 현재 조리 단계 | 조리 방법 | 사용할 재료 및 분량 |
| D1:46,56,123 | 제목 필드 없음 | (짧은) 설명 | 재료·분량 제공 |
| D2:62,69 | 없음 | 짧은 설명 | S06에서 재료·분량 |
| API:112,157-159 | Task 필드 정의 없음(6장 코드 부재) | 없음 | 없음 |
| AGENT:43,48 | TaskDraft 필드 미정의 | 없음 | 없음 |
| D4:203,239-240 | `label`(단계명) | `instruction` | 세션 단위 `applied_ingredients`만 |
| D5:423-424,450,742-751 | `label` | `instruction` | 계획 단위 적용 재료량 |
| CS:226 | `label`=작업 지시문(D4와 의미 다름) | current_actions `instruction`(HO:81) | 없음 |
| GEN:18,69,103 | 휴지 작업 `label=WAIT` | 작업 문장 | `ingredient_keys`, 분량은 문장에 코드가 덧붙임 |
| OA:3578-3598,4445-4488 | `label`만 | 없음 | 없음 |

- 코드: agent_cooking.py:71 `label=t["instruction"]`, :123 `instruction`. CT:73-79 Task에 label만.
- 선택지: ① `title`·`instruction`·`ingredients[{name,amount_text}]` 추가, `label`은 당분간 유지 ② `label`을 제목으로 되돌리고 `instruction` 추가 ③ 현행 유지.
- 추천 ①. 기존 필드 의미 변경 금지(API:73)와 호환 순서를 지킨다. 생산자는 Backend(Agent의 `label`·`instruction`·`ingredient_keys`와 plan.ingredients 조합). Agent `label`이 사람이 읽을 제목인지는 미확인(WAIT 사례).

### B3 기준 인분
| 문서 | 정의 |
|---|---|
| v5:272,293 | 조리할 인분·분량 조정. 기준 인분 언급 없음 |
| D1:34,47, D2:60 | 지원 인원 선택, 검증 규칙 적용 |
| API:116,131,150 | `servings`만. `base_servings` 없음 |
| D4:149,161,165,503 | NULL 허용, verified는 필수, imported는 개인화 금지 |
| D5:350,657 | 데이터 항목. 결측 처리 없음 |
| GEN:12,17 | 원문 우선, 없으면 사용자 입력, 둘 다 없으면 LIMITED |
| EXT:38 | 본문에 "N인분"이 있을 때만 |
| planning-input.schema.json:117-130 | number 또는 string |
| HO:122, RIC:127, CT:62 | `base_servings{recipe_id:1..20}`, auto_generate일 때만 |
| OA:3505-3546 | 필드 없음 |

- 모순: D4:165,529(미검증 레시피 개인화 금지) ↔ GEN:12(사용자 입력으로 환산).
- 선택지: DB 보완 / 사용자 입력 / 둘 다. 추천 "둘 다": DB 우선, 없으면 입력, 출처(SOURCE/USER_CONFIRMED) 기록, 입력값으로 verified 승격 금지. D3 API-01과 D4에 반영. 1,676↔2,700 매핑은 이 트랙 범위 밖(T-C3).

### B4 Recognition 3건
| 항목 | ① 메뉴명 | ② 자연어 지정 | ③ 완성 음식 사진 |
|---|---|---|---|
| v5 | 221-229 정확·별칭·동일성, 없으면 외부 검색 | 177-186 | 167-173, 불확실 시 확인 |
| D1 | 30,36 지원 메뉴 매칭·미지원 제안 | 대응 FR 없음 | 28,31,32 |
| D2/API | D2:59, API:130,152 `GET /v1/recipes?q=` | API 없음 | D2:59, API:136,149 `menu-recognitions` |
| D5 | 277-290,325-326 정확·별칭→벡터 | 273-291 | 206-231, 773-782 |
| 계약서 | RIC:38 현재 `catalog/recipes?q=` 부분 일치 | HO:122 `recognitions/text`, RIC:39 | ING:152 앱이 이름으로 카탈로그 조회 / RIC:40,66-75 Agent 판정 |
| OA·CT | `/v1/recipes`, `/v1/catalog/recipes` | CT:115-124, OA에 없음 | OA:3940-3979에 dish_name·candidates 없음 / CT:126-138에 있음 |

- 명세 쪽 공백: `recognitions/text`는 D1·D2·D3·OA에 없다. RIC는 "협의" 상태이고 D3에 편입되지 않았다(기준 36e62ef, 00583c3와의 차이는 미확인).
- 선택지: RIC 안1(기존 API에 `decision`·`menu` 추가) / 안2(새 동기 API) / 현행 유지. 추천 안1: 메뉴명도 같은 API, ③은 작업 안에서 `run_menu_request(allow_external=False)`, 미등록은 `menu-plans` 미리보기. 세 건의 제출 포함 여부는 한부용 결정. `TEXT_RECOGNITION_ENABLED` 꺼짐 시 대체 경로 필요(RIC:105).

### B5 로그인 vs 게스트 토큰
| 문서 | 정의 |
|---|---|
| v5:133,533 | 동의·"인증". `로그인` 요구 없음 |
| D1:18,132, D2:40,57 | 사용자 식별·접근 제한. 로그인 없음 |
| API:58,316,325 | 시드 사용자 고정 Bearer, 로그인 API 안 만듦. 게스트 발급 API 없음 |
| D4:94 | `user_id` 인증 사용자 ID |
| D6:63,65 | 게스트 토큰, `GUEST_DISABLED`, `GUEST_DAILY_LIMIT` |
| ING:149 | 게스트 흐름 |
| 10_plan/원샷원쿡_기능명세.md:6 | LG 계정·카카오·둘러보기(판 표에 없는 문서) |

- 코드: main.py:423-425 `POST /v1/guest-tokens`. OA에는 없음.
- 모순: API:325(고정 토큰) ↔ D6:63(게스트 발급).
- 선택지: 게스트 유지 / 로그인 추가. 추천: 게스트 유지, D3에 발급 API와 `GUEST_*` 코드 추가, 기능명세 6행은 기준 아님으로 표시. #114 화면과 강건 역할은 T-C4·C5와 한부용 결정.

## Verification

### 조사 범위·기준 커밋
v5, D1~D6, API, AGENT, VAL, `code/docs/contracts/`, 비교용 OA. 기준 커밋 00583c3(작업 명세·README 기재값. git 명령으로 직접 확인하지는 못함).

### 읽은 파일
- 전체: 작업 명세, decisions.md, prep-notes.md, id-index-summary.md, sources/README.md, v5, D1(최종), D2, D4, D5, D6 v0.3, API, AGENT, VAL, 개발전_필독_v2, 1203 최신화, 개발_명세서, 개발_문서_목록, 개발_환경_정리, D3 링크 페이지, D1 링크 페이지, SCR김, RIC.
- code/docs/contracts: Markdown 8개와 JSON Schema 7개, external-recipe-source.example.json 전체. recommendation-evaluation-examples.jsonl은 앞부분만.
- 부분: openapi.json(검색 + 3164-4500행), contracts.py 1-200행·291-296행, agent_cooking.py 55-193행, main.py 415-444행·검색 결과, sources/10_plan·20_spec 키워드 검색.

### 확인하지 못한 것
- 실행·배포 동작, 플래그 상태: 모두 미확인.
- 모든 문서의 모든 필드 전수 대조는 아니다. "일치" 표시는 대조한 범위에 한한다.
- id-index.csv는 열지 않았다(요약만).

## Unfinished (미조사 목록)
- 10_plan의 폼보드 V1~v4, 최종 확정 기획, AI Agent 기획서, 기능명세(6행 외), v5 local 사본과의 줄 단위 비교.
- D1 원본, D6 v1·v2 본문 대조(대체본).
- 30_context의 SCR김 외 문서, 50_team_delivery의 성능·발표 자료와 인분 자료.
- docs/evidence, docs/agent, backend-integration.md, TC-API/E2E의 실제 테스트 파일.
- D3 OpenAPI의 4501행 이후 스키마와 경로별 상태 코드.

## Next
### 다른 트랙에 넘길 영역간 의심 (미확인)
- T-C2: openapi.json 누락 원인(F-07). `KEY_CONFLICT`·`UNSUPPORTED_TYPE`(D3)과 코드의 `IDEMPOTENCY_CONFLICT`·`UNSUPPORTED_MEDIA_TYPE`(색인 기준 추정). D3의 preferences·utterances·videos·appliance-candidates·가전 삭제 API 구현 여부.
- T-C3: F-01~04(D4 ↔ 실제 SQLite `records` 저장, prep-notes 15행).
- T-C4: `label`을 제목으로 쓰는지(B1), `safety_confirmed` 전송 여부(OA에 없음), 경과 시간 표시(F-12).
- T-C1: F-13 시작 게이트, F-31 Schema, 가라아게 단계의 안전 최소 시간 적용(D-002 확인 필요).

### 결정 순서 제안
F-09(정본) → F-01·02·03(DB) → F-07(OpenAPI) → B1 → F-13(안전) → F-11 → B4 → B3 → B5.
