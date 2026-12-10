> 워커: claude sonnet-5-5 medium (crew `audit-tc5-sonnet`, DONE, $1.59). main 표본 검증: prs/134.md:13 "Requested by 주원", prs/013.md:14 판 진술, compose.ec2.yaml 27–37에 TEXT_RECOGNITION_ENABLED·AGENT_MENU_PLANNING·AGENT_MODULE 없음 — 모두 일치.

# T-C5 참조 추적·PR 이력 보고서 (2026-12-11, claude sonnet 워커)

## Purpose
141개 PR의 순서·본문·파일로 "누가 어느 명세 판을 보고 무엇을 만들었는지"와 핵심 결정 4건(중심온도, SQLite, 인분 입력, Recognition 경로)의 도입 PR을 정리한다. 판정은 하지 않고 추천안만 낸다.

## Status
완료. 단, 배포 환경·GitHub 현재 상태는 확인하지 못했다(네트워크·gh 금지).

## Decisions and why
워커가 내린 결정은 없다. D-001·D-002는 재논의하지 않았다.

## 0. 조사 범위 / 기준 / 읽은 파일
- 기준 커밋: `00583c3`(#144). 아래 `code/` 경로는 이 커밋의 사본이다. PR 시각은 UTC(KST는 +9시간).
- 경로 접두 `repos/one-shot-one-cook-audit/`는 생략한다.
- 직접 읽음(전문 또는 일부): `audit/` 작업명세·`decisions.md`·`prep-notes.md`·`id-index-summary.md`·`prs.tsv`; `sources/README.md`; `audit/prs/` 004,013,033(1~25줄),043,049,067,068(1~30줄),074,079,081,090,107,114,119,122,125,128,129,130,134~139,142,143,144; `sources/20_spec/API_-_Contract.md`(1~15, 110~144줄); `code/backend/agent/entrypoints.py`, `app/core/config.py`, `compose.yaml`, `compose.ec2.yaml`, `app/repositories/db.py`(1~60), `app/workers/jobs.py`(70~204), `app/schemas/contracts.py`(22~74), `docs/agent/implementation-status.md`(1~20), `recognition-integration-contract.md`(1~45), `pr129-130-integration.md`(1~40).
- 검색으로만 확인: 나머지 `audit/prs/*.md`, `20_spec`(D2·D4·D5·D6·Validation·개발전필독), `code/` 일부(`openapi.json`, `main.py`, cooking `engine/validator/schemas.py`, `autogen.py`, Flutter 소스, `docs/**`).
- 읽지 않음: `private/`, `.env*`, tfvars/tfstate, 금지 저장소, 채팅 자료.

## 1. 상태 요약
| 대상 | 상태 | 비고 |
|---|---|---|
| 명세 판 참조 진술 | 불일치 | 판을 적은 PR 본문은 #13 하나(F-C5-9) |
| 중심온도 | 불일치(결정됨, 미반영) | F-C5-1 |
| 세션 저장소 | 불일치 | F-C5-2 |
| 인분 입력 | 불일치(명세 없음) | F-C5-3 |
| Recognition 경로 | 불일치 | F-C5-4, 6, 7 |
| OpenAPI | 불일치 | F-C5-5 |
| #129·#130 | 비적용(명세 대상 아님) | 4절 |
| 배포 SHA·실제 플래그 | 미조사 | 저장소 기록만 확인 |

## 2. 머지된 PR 시간표 (135건: 141 - OPEN 4 - CLOSED 2)
근거: `audit/prs.tsv`. 계정과 담당: HBy-cloud=한부용, Ahnjiseong=안지성, alsdldhkdwk3-commits=김민, ahyun0530=김아현(작업명세 1장 기준의 대응, 추정).

| 날짜(UTC) | Agent(Ahnjiseong) | Backend(alsdl…) | Flutter(ahyun0530) | Infra·CI·Cooking·문서(HBy-cloud) |
|---|---|---|---|---|
| 12/02 | #1 | #4 #7 | - | #3 #5 #6 #8 #9 |
| 12/03 | #14 #15(CI) | #11 #13 | #10 #17 | #12 #16 |
| 12/04 | #30 #31 #32(Planning) | #27 | #18 #25 #26 #28 | #19~#24 #29 |
| 12/05 | #33 #41 #43(Recognition) #49 #55 #56 #57(Cooking) | #35 #51 | #34 #37 #42 #44 #48 #52 #53 #54 #59 | #36 #38~#40 #45~#47 #58 |
| 12/07 | #61 #63 #64 #66 #67 #70 #77 | #76 | #62 #68 #72 #75 | #60 #65 #69 #71 |
| 12/08 | #81 #82 #83 #88 #89 | #79 #92 #96 #98 #104 #107 | #80 #95 #99 #100 #102 #105 #108 #109 | #78 #84~#87 #91 #93 #94 #97 #103 |
| 12/09 | #117 | #122 | #110 #112~#115 #118 #125 | #111 #116 #120 #121 #123 #124 #126 |
| 12/10 | #119 #134 #138 #142 #143 | #127 #137 #139 | #128 #131 #132 #133 #135 | #136 #140 #141 #144 |

12/10 순서: #127 00:41 → #119 01:02 → #128 01:25 → #131~#133 02:22~02:46 → #134 04:17 → #135 05:16 → #136 05:31 → #137 06:08 → #139 07:12 → #140 07:25 → #138 08:07 → #141 08:22 → #142 08:49 → #143 09:16 → #144 10:35.

- #129·#134·#138·#142·#143은 본문 13줄에 "Requested by 주원"이 있고 계정은 Ahnjiseong이다. 김주원 요청분으로 보인다(추정). 작업명세의 "김주원은 PR이 없고"와 대조가 필요하다. #134:73은 채택안을 "주원님이 승인"했다고 적었다.
- 명세 문서·ID를 본문에 적은 예: #3(개발전 필독, 8080), #5(`D6 E2E-03`), #13(D1·D3·D4 판), #17(`FR-VIS-01`, S07·S09), #27(`NFR-18`), #35·#51·#76·#79·#92·#104(제목의 FR ID).
- 주의: #119 본문의 `D1~D7`, `D2~D4`는 평가 정책(evaluation-policy-v1) 항목이지 명세 문서가 아니다(`audit/prs/119.md:17,31-32`). ID 색인 오탐 가능.

## 3. 영역별 참조 판
| 영역 | 진술(근거) | 추정 |
|---|---|---|
| Backend(김민) | "D1 v4, D3 v1.1, D4 v1.2 검토본을 기준"(`audit/prs/013.md:14`, 12/03). 원 요청 진술: 위 + D5 v2.3, D6 v0.3, 필독 v2(작업명세:128) | #13 시점의 D5·D6 참조는 근거 없음. 이후 PR 본문에는 판 표기가 없다 |
| Agent(안지성) | D5-IMPL-DETAIL-v1.3 원본을 찾지 못함(`code/docs/agent/implementation-status.md:7`), 비교 기준이 된 검토본은 D5 v1.2·D6 원본 미제공(`:9`). 12/05 "로컬 D5-IMPL-DETAIL-v1.3.md"(`cooking-report.md:5`), "로컬 D5 부록은 최신 v2.2 우선 메모"(`ready-data-gap.md:50`) | D5 v2.3(12/03)을 본 진술은 확인되지 않음 |
| Flutter(김아현) | `FR-VIS-01`, 화면 S07·S09·S10(`prs/017.md:14,42`), "v7 시안"(`prs/068.md:14`) | D2 계열을 본 것으로 보이나 판은 알 수 없음 |
| Infra·Cooking(한부용) | 개발전 필독 12/1 합의(`prs/003.md:27`), D6 E2E-03(`prs/005.md:30`) | #5(12/02) 시점의 D6은 12/01 판(v0.1/v0.2)으로 추정 |
| 인분(김주원) | PR 본문에 판 진술 없음 | 알 수 없음 |
| 로그인(강건) | PR 없음 | 비적용 |

코드 `backend/**/*.py`, `frontend/lib` 검색에서 `D1~D6`·`FR-`·`EVT-`·`API-`·`TC-` 표기는 나오지 않았다.

## 4. 열린·닫힌 미머지 PR
| PR | 상태 | main과 겹침 | 추천 |
|---|---|---|---|
| #130 | OPEN | 파일 27개가 모두 #134 파일 목록에 있음(이름 기준) | 종료 |
| #129 | OPEN | 25개 중 19개가 #134 목록에 있음. 4개(`generated_cooking.py`, `link_recognition.py`, 그 테스트 2개)는 의도적 제거(`pr129-130-integration.md:21-22`). 나머지 2개는 `backend/tests/test_contract.py`(+2/-1), `docs/contracts/generated-planning-cooking-draft.md`(+20) | 종료. 2개 차이는 필요 여부만 확인 |
| #90 | OPEN(12/08 문서) | `docs/README.md` 겹침 가능. 신규 `final-performance-report.md`는 main에 없음. 수치가 옛 시점(702 passed) | 종료 또는 보관(담당자 판단) |
| #74 | OPEN(Draft, 12/07) | `docs/README.md` 겹침 가능. 신규 파일은 main에 없음. 기준 `0f6eafc` | 같음 |
| #2, #50 | CLOSED | CI 차단 시험 PR | 조치 없음 |

**#129·#130 종료 판단 근거**
- #134가 `825fb0f`로 병합됨(`prs/134.md:6-7`). 본문: "이 PR이 병합되면 #129·#130은 닫으면 됩니다"(`:17`).
- 통합에 쓴 head: #130 `4d53d1c`, #129 `6c84613`(`pr129-130-integration.md:3`). 두 PR head가 그 뒤 바뀌었는지는 미확인이므로 닫기 전에 확인한다.
- #134 이후 겹치는 파일 변경: #135(`navigation.js`, `prototype_flow.dart`), #136(`compose.ec2.yaml`), #137·#139(`autogen.py`), #138(`entrypoints.py`). 옛 브랜치를 다시 병합하면 충돌·되돌림 위험이 있다(추정).

## 5. 핵심 결정의 도입 PR
| 결정 | 도입 순서 | 근거 |
|---|---|---|
| 중심온도 추가 | 명세: D3 v1.1(12/02)에 `EVT-13` → D6 v0.3(12/07) TC-19. 코드: **#81**(12/08, 계획의 측정 조건) → **#134**(12/10, Agent Cooking·Backend·Flutter 실행. #130 방식 채택, #129 방식 폐기) | `API_-_Contract.md:176,246`, `D6_…v0_3.md:64`, `prs/081.md:13`, `prs/134.md:21-22` |
| 중심온도 제거 | `00583c3`까지 머지된 제거 PR 없음. 김아현 로컬 제거분은 미확인 | `cooking_plan_api.dart:336-340` |
| SQLite | **#4**(12/02)에서 세션·이력을 SQLite에 저장. #27이 토큰 테이블 추가. #13은 PostgreSQL 전환을 후속으로 남김 | `prs/004.md:28`, `prs/027.md:27`, `prs/013.md:27` |
| 인분 입력 | #44(인원 설정 UI) → #81(내부 `base_servings`) → #122(`auto_generate`) → **#129→#134**(API `base_servings`와 선택 UI) → #135(UI), #139(검수 수량 우선) | `prs/081.md:21`, `prs/122.md:14,21`, `prs/134.md:25`, `prs/135.md:16` |
| Recognition 경로 | #41(Mock 계약) → #43(Graph, 운영 미연결) → #51(재료 사진 연결) → #79(음식 사진·재추천) → #107(OpenAI 전환) → #119(Graph 단일화·추천 API) → #129→#134(문장 `/v1/recognitions/text`, 영상 링크) → #138(`run_menu_request`, Backend 미연결) → #142·#143(연동 문서) | `prs/043.md:17`, `119.md:17`, `134.md:23-24`, `138.md:31,39`, `143.md:30-34` |

`/v1/menu-plans`의 도입 PR은 #119로 추정한다(`app_planning.py` 신규가 그 파일 목록에 있음).

## 6. 불일치 표
| F | 대상 | 범위 | 유형 | 근거 A · B | 현재 동작 | 참조 판(진술/추정) | 영향 | 추천안 |
|---|---|---|---|---|---|---|---|---|
| F-C5-1 | `FOOD_THERMOMETER`, `measurement`, `EVT-13` | v5 미요구, D-001 제거 결정 | 명세-코드 | `API_-_Contract.md:176,246,259`, `D2:101`, `D6 v0.3:64` · `agent/planning/autogen.py:306-312`, `agent/cooking/validator.py:77-81`, `app/schemas/contracts.py:288`, `assets/prototype_v7/navigation.js:226` | 로컬 코드에 측정 필수 남음. dev는 `AGENT_COOKING_ENABLED=1`(`compose.ec2.yaml:34`), 실동작 미확인 | 추정: D3 v1.1 | 개발 재개 차단 | D-001·D-002 적용. `navigation.js:226`을 Flutter 작업 목록에 추가(`decisions.md` 표에 없음) |
| F-C5-2 | `records`(SQLite) ↔ `sessions`(TBL-06) 등 | 기술상 필요 | 명세-코드 | `D4:27-35`, `D4:554` · `app/repositories/db.py:19-42` | 로컬 SQLite. 배포 미확인 | 진술: #13 "PostgreSQL 전환은 후속"; `개발전_필독_v2.md:22` "현재는 SQLite" | 제출 후 | 알려진 차이 목록에 올리고 D4에 현재 저장 구조를 명시. 제출 전 이전은 비추천(T-C3 확인) |
| F-C5-3 | `POST /v1/sessions`.`base_servings` | 기술상 필요 | 명세없음 | `API_-_Contract.md:116`(`servings`만) · `contracts.py:60-69` (`D4:149`에는 DB 컬럼 있음) | 로컬. Flutter가 전송(`cooking_plan_api.dart:66`) | 추정: 명세 갱신 없이 #129에서 추가 | 개발 재개 차단(B3) | D3에 선택 필드로 추가하고 "원본 인분, 사용자 확인값"으로 정의 |
| F-C5-4 | `POST /v1/recognitions/text`, `POST /v1/menu-plans` | 미정 | 명세없음 | `API_-_Contract.md:114-144`(목록에 없음) · `app/api/main.py:524,619` | `compose.ec2.yaml:27-37`에 `TEXT_RECOGNITION_ENABLED`·`AGENT_MENU_PLANNING` 없음 → dev에서 503으로 추정(`text_recognition.py:23`, `menu.py:82`; #142:52도 같은 지적) | 진술: #143 계약 기준 main `36e62ef` | 제출 필수(결정 필요) | D3에 추가할지와 dev 플래그를 함께 결정. #119:60 "dev 서버 웹 미리보기 통과"와의 차이 확인 |
| F-C5-5 | `backend/openapi.json` | 기술상 필요 | 명세-코드 | `API_-_Contract.md:12`(OpenAPI는 라우트에서 생성) · `openapi.json`에 `recognitions/text`, `menu-plans`, `questions`, `voice-intent`, `base_servings`, `auto_generate` 없음(라우트 `main.py:279,286,524,619`) | 파일이 코드보다 뒤처짐 | 진술: "main 기준으로 이미 실행 서버와 달라"(`prs/129.md:37`) | 개발 재개 차단(Flutter↔API 기준으로 쓸 수 없음) | 담당자가 재생성하고 CI 비교 추가 |
| F-C5-6 | `AGENT_MODULE` | 기술상 필요 | 영역간 | `config.py:8` 기본 `app.services.fixture_agent`, `compose.yaml:8` · `compose.ec2.yaml:27-37`에 지정 없음, `workers/jobs.py:187` | 호스트 환경이 덮지 않으면 dev의 일부 경로가 fixture(추정, 미확인) | - | 제출 필수 | 배포 담당이 실제 값을 확인(T-C2) |
| F-C5-7 | `run_menu_request` | v5 근거 미확인(미정) | 미구현 | `recognition-integration-contract.md:38-40`(협의·필수) · `agent/entrypoints.py:47-51`, `backend/app/`에 호출 없음 | 로컬: 메뉴명은 카탈로그 부분 일치 | 진술: 계약 기준 `36e62ef` | 제출 필수(B4) | 5.1 B4 참조 |
| F-C5-9 | D5 판 참조 | 기술상 필요 | 명세내부(판) | `sources/README.md:35`(D5 v2.3) · `implementation-status.md:7-9`, `ready-data-gap.md:50` | 비적용(문서) | 진술: 로컬 v1.3 상세·v2.2 부록 | 제출 후 | 공통 기준에 "현재 판은 D5 v2.3"을 명시하고 T-C1이 v2.3으로 대조 |

(F-C5-8은 4절의 PR 정리 항목으로 옮겨 비워 둔다.)

참고: `decisions.md` D-001의 "D2 103행, D3 261행"은 `sources/` 정리본에서는 `D2:101`, `API_-_Contract.md:259`다. 인용 파일을 확인해야 한다.

## 7. B1~B5 관련 사실
- **B1 조리 단계 표시**(대부분 범위 밖): `Task`에는 `label`만 있고(`contracts.py:73-79`), 기준 레시피 경로는 원문 지시문을 `label`에 그대로 넣는다(`workers/jobs.py:128-137`). 도입은 #79로 추정. 선택지·추천은 T-C1·C2·C4.
- **B2 중심온도**: 결정됨. 도입은 #81·#134. 5·6절 참조.
- **B3 기준 인분**: 명세 `D4:149`(NULL 허용)·`D4:161`(verified는 필수). 코드 `contracts.py:60-62`. PR 기록: 카탈로그 1,676개 중 기준 인분 있는 것은 1개(`prs/130.md:65`, 12/10 PR 작성자 진술, DB 미확인). 선택지: DB 보완 / 사용자 입력 / 둘 다. 추천: **둘 다**. 사용자 입력은 이미 있고(#134), 시연 메뉴만 DB 보완.
- **B4 Recognition 연동**: 명세 쪽 D3 목록에 문장 인식·메뉴 계획 API가 없음(F-C5-4). 코드 쪽 `run_menu_request`는 #138로 들어왔고 Backend 호출 없음. 계약서는 협의 전 구현 금지(`recognition-integration-contract.md:12`). 선택지: (a) 계약 2.1의 3건을 `allow_external=False`로 연결, (b) 현행 유지 후 알려진 차이로 기록. 추천: **(a)를 결정 안건으로**(계약서가 "필수"로 표시). 단 dev 플래그(F-C5-4) 확인이 선행.
- **B5 로그인**: #114가 로그인 버튼 3개 화면을 추가했고 누르면 "준비 중" 안내, 실제 인증은 후속(`prs/114.md:14-20`). 추천: 게스트 인증 유지, 화면은 알려진 차이(제출 노출 여부는 결정 필요).

## Verification
- 확인함: 위에 적은 파일과 줄 번호, 병합 135건의 날짜별 합계, #129·#130 파일 목록과 #134의 이름 비교.
- 확인 못 함: PR diff(파일 목록·줄 수만 있음. "어느 PR에서 코드 줄이 들어왔는지"는 본문과 파일 목록에 근거한 것), 배포 SHA·실제 환경변수·EC2 상태, #129·#130의 현재 head, 코드 실행·테스트(PR 본문 수치는 작성자 진술).
- 6절 일부 줄(`D4`, `D6`, `D2`, `autogen.py`, `main.py`)은 검색 결과의 해당 줄만 확인했다.

## Unfinished (미조사 목록)
- 본문을 열지 않은 PR의 상세 내용(CI·UI PR 다수, #82~#89, #117, #127 등).
- `/v1/menu-plans`·`/v1/recommendations` 도입 PR의 diff 확인.
- 폼보드, D2 부속 화면 설계서(김주원)와의 판 대조.
- 배포 SHA·플래그 실측.

## Next (다른 트랙에 넘길 영역간 의심)
- T-C2: F-C5-5, F-C5-6, dev의 `TEXT_RECOGNITION_ENABLED`/`AGENT_MENU_PLANNING`/`VIDEO_LINK_RECOGNITION_ENABLED` 부재(링크 제출은 503 예상, `menu.py:92-93`).
- T-C4: 앱의 `recognitions/text`·`menu-plans` 호출(`menu_recognition_api.dart:289,306`)과 503 대체 처리, `navigation.js:226` 측정 전송.
- T-C3: F-C5-2, `base_servings` 데이터.
- T-C1: D5 v2.3 기준 재대조, 안전 최소 시간 검사(D-002 확인 필요 항목).
- 메인 에이전트: #129·#130 head 확인 후 종료 안건, 작업명세의 "김주원 PR 없음" 문구 정정 검토.
