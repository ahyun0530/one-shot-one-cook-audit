> 워커: codex gpt-6.2-sol high (crew `audit-tc3-sol`, DONE). main 표본 검증: recipes_with_servings.csv 2,700행, SQLite records kind(session·job·consent·recommendation_context 등), compose.yaml DATA_DIR=/data·볼륨 records — 모두 일치. 그 밖의 근거는 V 단계에서 교차 검증.

# T-C3 DB·인분 및 저장·재조회 대조

## Purpose

**조사 범위**는 D4·D1과 PostgreSQL 마이그레이션, 런타임 저장소, 저장·재조회 호출자, CSV 및 인분 환산이다. **기준 커밋은 `origin/main` `00583c3`**이며 작업 명세 146–147행의 스냅샷을 읽었다.

**실제 읽은 자료와 근거 표기**. 경로는 감사 저장소 기준이다. `BE/`는 `code/backend/`, `APP/`은 `code/backend/app/`, `S/`는 `APP/services/`, `P/`는 `BE/agent/planning/`, `M/`은 `BE/migrations/versions/`, `FL/`은 `code/frontend/lib/`, `CSV/`는 `sources/50_team_delivery/servings_김주원/`이다.

- 감사 자료 `audit/정합성_전수조사_작업명세.md`, `audit/decisions.md`, `audit/prep-notes.md`, `audit/id-index-summary.md`, `audit/id-index.csv`(표본), `audit/prs.tsv`, `audit/prs/{013,129,134}.md`, `sources/README.md`.
- 명세 `sources/10_plan/기획_V5_원샷원쿡_(최종본).md`(v5), `sources/20_spec/D1_요구사항_명세서(최종_확정_개발본).md`(D1), `sources/20_spec/D4_DB_모델링_설계서.md`(D4), `sources/20_spec/API_-_Contract.md`(D3), `sources/20_spec/D6_테스트_검증_명세서_v0_3.md`(D6).
- 저장 경로 `M/0001_d4_foundation.py`, `M/0002_d4_catalog.py`, `M/0003_recommendation_data.py`, `BE/migrations/{env.py,catalog_embedding_pilot.sql}`, `APP/repositories/{db,catalog,user_appliances}.py`, `APP/api/main.py`, `APP/core/config.py`, `APP/schemas/contracts.py`, `APP/workers/jobs.py`, `S/{sessions,jobs,maintenance,consents,guests,recommendations,photos,menu,detailed_planning,agent_cooking,text_recognition,reference_photo}.py` 관련 줄.
- 인분·실행 경로 `P/{repository,autogen,quantity,nodes}.py`, `BE/agent/data/review_candidates/{README.md,MF-8-v1.json}`, `BE/scripts/{load_recommendation_data,prepare_recommendation_review,backfill_catalog_embeddings}.py`, `FL/plan/cooking_plan_api.dart`, `FL/prototype/prototype_flow.dart`, `BE/openapi.json`, `BE/tests/test_contract.py`.
- 배포·통합 `BE/{compose.yaml,compose.ec2.yaml}`, `code/.github/workflows/ci.yml`, `code/README.md`, `code/docs/evidence/integration/{pr129-130-integration,final-integration-report}.md`, `code/docs/contracts/{agent-backend-handoff,cooking-session-contract,external-recipe-source,generated-planning-cooking-draft}.md`.
- 전달 자료 `CSV/{recipes_with_servings.csv,recipe_ingredients_parsed.csv,scale_rules.py,인분조절_규칙_팀장전달.md}`. 아래에서는 두 CSV를 각각 **R**, **I**, 전달 문서를 **전달**이라 부른다. **통합**은 `pr129-130-integration.md`다.

## Status

D4는 P0 업무 테이블 16개, P1 1개와 PostgreSQL 업무 정본을 요구한다(D4:9–16,452,552–558). 스냅샷의 Alembic은 D4 업무 테이블 7개와 추천 확장 2개를 생성한다. 별도 SQL은 벡터 파일럿 테이블을 생성한다(`M/0001_d4_foundation.py:25–77`, `M/0002_d4_catalog.py:25–89`, `M/0003_recommendation_data.py:12–62`, `BE/migrations/catalog_embedding_pilot.sql:12`). **TBL 상태는 D4 물리 계약 기준**이다.

| 대상 | 상태 | 저장·조회 실체 |
|---|---|---|
| TBL-01 `users` | 불일치 | 가전 등록이 PostgreSQL 사용자 행을 확보하고, 동의 쓰기·읽기는 SQLite `consent`(`S/consents.py:4–26`, `APP/repositories/user_appliances.py:24–26`). |
| TBL-02 `appliance_specs`, TBL-17 `dishes` | 일치(기본 저장 구조) | PostgreSQL 가전 조회와 레시피 JOIN. 벡터 파일럿은 별도 경로(`APP/repositories/catalog.py:33–68,97–107`, D4:452). 실DB 데이터 미조사. |
| TBL-03 `user_appliances` | 불일치 | PostgreSQL 등록·조회 있음. 등록은 같은 모델의 기존 활성 행을 반환한다(`APP/repositories/user_appliances.py:5–40`). |
| TBL-04 `recipes` | 일치(기본 컬럼), 불일치(조회·사용 규칙) | PostgreSQL `base_servings` nullable, verified에는 값과 출처 필수. Planning 조회에는 있고 일반 카탈로그 조회에는 없다(`M/0002_d4_catalog.py:40–68`, `P/repository.py:104–118`, `APP/repositories/catalog.py:53–90`). |
| TBL-05 `menu_requests` | 불일치 | PostgreSQL DDL은 존재. 실제 사진·링크 인식과 계획 미리보기는 SQLite `job`, 문장 인식은 동기 호출(`S/menu.py:79–100`, `S/text_recognition.py:20–65`, `APP/workers/jobs.py:211–222`). |
| TBL-06 `sessions`, TBL-07 `session_appliances`, TBL-08 `tasks` | 불일치 | SQLite `session` JSON에 `tasks`, `_plan_input`의 가전·인분·취향, 상세 `planning_result`·`_cooking`을 저장. 생성·시작·이벤트·작업 반영이 쓰고 API와 worker가 소유자별로 읽는다(`S/sessions.py:35–52,91–129,193–241`, `S/agent_cooking.py:66–75,100–107`, `APP/api/main.py:273–307,429–436`, `APP/workers/jobs.py:26–32`). |
| TBL-09 `jobs`, TBL-10 `checkpoint_results` | 불일치 | SQLite `job` JSON에 `plan`, `photo_check`, `menu_recognition`, `menu_plan` 작업·입력·결과. API가 enqueue·조회, worker가 갱신. 사진 결과는 `job.result`; 원본 파일은 `DATA_DIR/photos`에 두고 유지보수가 활성 작업 참조 기준으로 지운다(`S/jobs.py:14–34,101–118`, `APP/api/main.py:267–270`, `APP/workers/jobs.py:211–248`, `S/photos.py:36–41`, `S/maintenance.py:23–55`). |
| TBL-11 `setting_proposals`, TBL-12 `appliance_commands` | 불일치 / 비적용(미확인 원격 제어) | 설정 안내는 plan JSON에 포함될 수 있다. 확인한 생성 계획은 수동 안내를 만들며 장치를 시작하지 않는다. 독립 승인·전송 행은 마이그레이션에 없다(`P/autogen.py:419–436`, D4:307–339, v5:399–411,627–635). |
| TBL-13 `plan_revisions` | 불일치 | 현재 세션 JSON을 덮어쓰고 재계획에서 기존 계획·조리 상태 키를 지운다. D4는 세션당 레시피 1개와 초기 버전 1을 정의하며, 코드의 세션은 일반·상세 요청에서 최대 2개와 초기 버전 0을 사용한다(D4:11,199,207,214, `APP/schemas/contracts.py:36–54`, `S/sessions.py:41–57`). 버전별 불변 revision을 별도 저장하지 않는다(`APP/repositories/db.py:69–84`, `S/sessions.py:106–129`). |
| TBL-14 `events`, TBL-15 `request_keys` | 불일치 | SQLite `outbox`는 job 발행·재발행용. API `receipts`는 메서드·경로와 이벤트 ID 범위로 응답과 digest를 저장하며, 요청 범위는 24시간, 이벤트 범위는 일반 청소 대상에서 제외. PostgreSQL `request_keys`는 DDL에 존재한다(`S/jobs.py:7–11`, `S/maintenance.py:10–20,52–55`, `APP/api/main.py:186–232`, `M/0001_d4_foundation.py:65–77`). |
| TBL-16 `cooking_records` | 불일치(P1) | `save`는 같은 세션의 상태·저장 시각을 바꾼다. 개인화용 작업별 시간 기록 테이블은 확인한 마이그레이션에 없다(`S/sessions.py:245–281`, D4:392–413). |
| 추가 SQLite 종류·테이블 | 불일치(명세없음) | `records.kind` 확인값은 **session, job, consent, recommendation_context, recommendation_request, recommendation_set**. 추천 서비스가 뒤의 세 종류를 쓰고 활성 집합 검증·페이지 조회에서 읽는다. `guest_tokens`는 별도 테이블이며 게스트 발급·인증이 사용한다(`S/recommendations.py:35–104`, `S/guests.py:13–37`, `APP/repositories/db.py:31–42`). |
| 시드·적재 및 전달 CSV | 불일치 / 미조사 | 확인한 추천 적재기는 역할·인기도, 임베딩 적재기는 파일럿 벡터를 기록한다. 추천 리뷰용 스냅샷은 읽기 추출. 1,676건을 만든 원본 적재·CSV 병합 경로, 적용 Alembic 판과 실DB 집계는 미조사(`BE/scripts/load_recommendation_data.py:67,197,218–231`, `BE/scripts/backfill_catalog_embeddings.py:63–67`, `BE/scripts/prepare_recommendation_review.py:64–69,88–94`). |
| 저장·재조회 | 일치(한 세션·동의·목록·상세 조회), 불일치(결과 요약), 미조사(dev 내구성) | 아래 흐름 및 F-T-C3-08·09. |

**저장 흐름**. `POST /v1/sessions/{session_id}/finish`는 최신 버전, cooking 상태, 보류 없음, 작업 완료 및 해당 시 Agent 완료를 확인하고 `finished`로 쓴다. 미완료 시 `409 CONDITION_UNMET`. `POST /v1/sessions/{session_id}/save` 최초 호출은 이력 동의(미동의 403), finished 상태 및 버전을 확인하고 같은 행을 저장해 201을 반환한다. 같은 키·본문은 영수증을 재생하므로 최초 201이 재현될 수 있다. 다른 키로 이미 저장된 세션에 다시 요청하면 200이며 항목이 늘지 않는다. 목록은 owner와 saved로 필터링하고 저장일 내림차순으로 반환한다. 상세는 owner+ID, 타 사용자에게는 404다. Flutter는 목록 뒤 각 ID의 상세를 병렬 호출하고 메뉴명과 저장일을 이력 화면 데이터로 공급한다(`APP/api/main.py:186–232,273–307,359–405`, `S/sessions.py:67–72,245–281`, `APP/repositories/db.py:56–65`, `FL/prototype/prototype_flow.dart:1485–1514`). 로컬 통합에서는 카레·가라아게 저장과 이력 표시가 기록됐다(통합:57–60,67–84). 테스트 소스는 타 사용자 상세 404·빈 목록 및 이력 동의 403을 검사한다(`BE/tests/test_contract.py:227–232,504–518`).

**데이터 위치**. 기본 Compose의 API·worker가 `DATA_DIR=/data`, 볼륨 **`records`**를 공유하고 SQLite 파일은 `/data/backend.sqlite3`다. Redis 볼륨은 **`broker`**다. EC2 오버레이는 `DATA_DIR`·볼륨을 재정의하지 않으며 CI는 두 Compose 파일을 합친다(`BE/compose.yaml:2–14,19–23,29–59`, `BE/compose.ec2.yaml:21–52`, `code/.github/workflows/ci.yml:103–104`, `APP/repositories/db.py:19–26`). 현재 dev 컨테이너의 실제 장착·재배포 유지·복구는 미확인(`code/docs/evidence/integration/final-integration-report.md:24`).

## Decisions and why

판 기준은 `sources/README.md:24–36`. **진술**은 PR #13의 D1 v4·D3 v1.1·D4 v1.2 검토본 및 PostgreSQL 런타임 전환 후속 작업(`audit/prs/013.md:14,27`), PR #134의 #129 인분 입력 채택(`audit/prs/134.md:17–27`)이다. 아래 **추정**은 명세 참조판을 확정하지 않는다. 추천은 작업 명세 3.3을 적용했다.

| ID | 대상 | 범위 분류 | 유형 | 근거 A · B | 현재 동작 | 참조 판 | 영향 | 추천안 |
|---|---|---|---|---|---|---|---|---|
| F-T-C3-01 | `sessions`, `session_appliances`, `tasks`, `jobs`, `plan_revisions` | v5 포함(417–422,440–452); 물리 구조는 기술상 필요 | 명세-코드 | D4:27–34,191–214,341–355,537–542,554 · `APP/repositories/db.py:19–42,69–84`, `S/sessions.py:35–52,124–129`, `S/jobs.py:14–34` | 로컬 통합, dev 미확인 | #13 진술; SQLite 기원 미확인 | 제출 필수 | §3.3 동작 증거 규칙으로 로컬 SQLite 경로를 제출 후보로 명시하고 운영 정본·보존 기준은 승인받는다. PostgreSQL 이관 시 다섯 표의 소비자와 검증 기준을 묶는다. |
| F-T-C3-02 | `events`, `request_keys`, `receipts`, `outbox` | 기술상 필요(v5:417–422,449) | 명세-코드 | D4:357–390,540–547 · `APP/api/main.py:186–232`, `S/jobs.py:7–11`, `S/maintenance.py:10–20,52–55` | 코드 확인, dev 미확인 | #13 진술; 별도 이벤트 원장 채택 미확인 | 제출 필수 | §3.3 필드·미구현 결정을 적용. 이벤트 영수증, 발행 큐, 업무 이벤트 보관의 보장을 계약에서 지정한다. |
| F-T-C3-03 | `menu_requests`, `checkpoint_results`, `job.result`, `image_ref` | v5 포함(114,372,440–449); 저장 정책은 기술상 필요 | 명세-코드 | D4:172–189,286–305,538–541,557 · `S/menu.py:79–100`, `S/jobs.py:101–118`, `S/maintenance.py:23–55` | 작업 결과 조회 코드 확인, dev 미확인 | #13 진술, 실제 분리 배경 미확인 | 제출 필수 | §3.3 필드 결정을 적용. API 소비자와 현재 결과 위치를 합의하고 사진 참조 정리 및 거절 결과 보관 조건을 명시한다. 파일 삭제 후 DB 참조 null 보장은 확인되지 않았다. |
| F-T-C3-04 | `setting_proposals`, `appliance_commands` | v5 포함(399–411) 설정 제안, v5 명시 제외(627–635) 미확인 원격 제어 | 미구현 | D4:307–339,543 · `P/autogen.py:419–436`, 마이그레이션 생성 목록 위 참조 | 수동 안내 경로 코드 확인 | 운용판 미확인 | 제출 후(독립 전송 저장) | §3.3 명시 제외·미구현 규칙 적용. 수동 제안과 향후 승인·전송 보관 범위를 결정받는다. |
| F-T-C3-05 | `users.consent_version`, `users.default_preferences`, `user_appliances.model_code` | v5 포함(138–141) | 명세-코드 | D1:17–21,35–38, D4:88–100,121–136 · `S/consents.py:4–26`, `APP/api/main.py:429–457`, `APP/repositories/user_appliances.py:24–40` | 가전 등록·동의 경로 코드 확인 | #13 진술 | 제출 필수(동의·등록), 제출 후(동일 모델 다중·취향 저장 범위 결정) | §3.3 필드·미구현 규칙 적용. 동의 정본, 기본 취향 저장 요구, 동일 모델 다중 등록 여부를 명시한다. 가전 등록은 PostgreSQL, 요청 영수증은 SQLite이므로 장애 후 재시도는 보유 모델 재조회까지 검증한다. |
| F-T-C3-06 | `recommendation_context`, `recommendation_request`, `recommendation_set`, `recipe_ingredient_roles`, `menu_popularity` | 기술상 필요(v5:184 메뉴 추천) | 명세없음 | D4:18–38 · `S/recommendations.py:35–104`, `M/0003_recommendation_data.py:12–62`, `BE/scripts/load_recommendation_data.py:67,197` | 코드 확인, 실제 적재 미확인 | 추정: 추천 기능 확장 | 제출 후(저장 구조 확정) | §3.3 명세에 없는 동작 규칙 적용. 현재 소비자와 TTL·검수 상태를 근거로 명세 반영 범위를 정한다. |
| F-T-C3-07 | `cooking_records` | 기술상 필요(v5:448–452) | 미구현 | D4:392–413,544 · `S/sessions.py:245–281`, `APP/api/main.py:384–405` | 세션 저장 로컬 통합 | #13 진술; P1 구현 여부 미확인 | 제출 후 | §3.3 제출 범위 결정. P1 개인화 집계를 이력 표시의 제출 요구와 구분해 적용 시점을 정한다. |
| F-T-C3-08 | `POST /v1/sessions/{session_id}/finish`, `POST /v1/sessions/{session_id}/save`, `GET /v1/sessions`, `GET /v1/sessions/{session_id}` | v5 포함(440–452) | 영역간 | D1:94–98, D3:133–134, D6:62 · `APP/api/main.py:359–405`, `APP/schemas/contracts.py:82–96,324–334`, `S/sessions.py:245–281`, `FL/prototype/prototype_flow.dart:1485–1514` | 로컬 표시 확인; 목록은 ID·상태·버전·저장일, UI는 메뉴·저장일 중심 | 추정: API 이름·상태는 D3 정렬 | 제출 필수 | §3.3 영역 간 결정. 요약 공급 경로·실제 시간/보정 필드, 미완료 오류 코드, 같은 키 201 재생과 새 키 200을 TC-17에 명시한다. |
| F-T-C3-09 | `DATA_DIR`, `records`, `POST /v1/guest-tokens` | 기술상 필요(v5:440–452) | 영역간 | D1:96–98,108, D3:325 · `BE/compose.yaml:7–14,29–59`, `BE/compose.ec2.yaml:21–52`, `S/guests.py:13–37` | 스택 설정 확인; dev 재접속·재배포 미확인 | 추정: 체험 토큰은 시연용 확장 | 제출 필수(이력 재조회) | §3.3 보존·식별 계약을 결정. 게스트는 새 발급마다 새 owner를 받으므로 저장 이후 토큰 만료·재발급 시 같은 이력에 접근해야 하는지 확정한다. |
| F-T-C3-10 | `recipes.base_servings`, `POST /v1/sessions.base_servings`, `GET /v1/catalog/recipes` | v5 포함(272,293); 필드는 기술상 필요 | 영역간 | D4:149–169, D3:116, `BE/openapi.json:50–76,3505` · `APP/schemas/contracts.py:36–69`, `APP/repositories/catalog.py:53–90`, `P/repository.py:104–118`, `P/autogen.py:195–219,322`, 통합:15,57 | 로컬 카레 입력 전 LIMITED, 입력 후 READY | #134 진술(#129 채택) | 개발 재개 차단(B3) | §3.3 필드 결정. 목표 인분과 기준 인분, source/사용자 확인 우선순위, 누락 시 LIMITED, 카탈로그 반환 여부와 OpenAPI 동기화를 합의한다. |
| F-T-C3-11 | `recipes.recipe_id`, `recipes.source.source_recipe_id`, `recipe_key`, `(recipe_key,seq)` | 기술상 필요(v5:272,277,285–293) | 영역간 | D4:144–161, 전달:6–9,45–48 · R:1,493,1159,2633; I:1,12296–12298,17780; `BE/agent/data/review_candidates/MF-8-v1.json:10–13,121–127` | 로컬 CSV 확인, 운영 카탈로그 조인 미확인 | 추정: 카레 한 건 소스 키 대응 | 개발 재개 차단(B3) | §3.3 필드 결정. 이름·접미사 제거만으로 병합하지 않고, 출처별 원본 ID·버전 매핑과 기준 인분 근거를 대조한다. 병합 판단 보류. |
| F-T-C3-12 | `ingredients[].amount_text`, `amount_verified`, `scaling_mode`, `servings_source` | v5 포함(279,285–293); 반올림·표시 필드는 기술상 필요 | 영역간 | 전달:22–42, `CSV/scale_rules.py:25–72` · `P/autogen.py:207–223,322`, `P/quantity.py:34–42,61–106` | 정적 대조, 동작 실행 미확인 | 추정: Planning 수량 정책은 전달 규칙과 별개 | 개발 재개 차단(B3) | §3.3 영역 간 결정. 정확 계산값과 UI 표시, 단위별 최소 반올림, 고정·추정·원문 유지, 근거값 승격 정책을 명세화한다. |

## Verification

- 두 CSV를 인용부호·줄바꿈까지 처리해 전체 집계했다. R 2,700행·키 2,700, 빈 키·중복 키·빈 `base_servings` 0. `(source,source_recipe_id)` 중복도 0. 기존 `servings` 빈 값 2,163, 이름 빈 값 223. `servings_source`는 원본 600, 추정 236, 기본값 1,864. 인분 고정 17. 헤더와 표본은 R:1–4,1159,1213,2633.
- I 28,511행·키 2,719, 빈 키와 중복 `(recipe_key,seq)` 0. 내부 일치 2,681키(재료 28,340행). R에만 19키(예 `FS-691` R:493, `HS-1170` R:2633), I에만 38키·171행(예 `MF-501` I:17780). `ok` 25,869, `non_scalable` 1,926, `empty` 334, `fail` 382이며 실패 382행 모두 원문 수량을 갖는다(예 I:43,159). CSV 내부 집계이며 실DB 매칭 건수는 미확인.
- 전달:6–9에 적힌 `base_servings.csv`, `자동분류_결과.csv`, `parse_fail_list.csv`는 전달 디렉터리에 없다. R이 첫 파일과 유사한 열을 가지나 동일 파일 또는 개명 여부는 미확인. `maff-chicken-karaage` 키와 가라아게 이름을 R에서 찾지 못했다(전달:47). 다른 이름·키로 들어갔는지는 미확인.
- 인분 환산은 양쪽 모두 비례와 원문 표시 경로를 갖는다. 전달은 무게·숟가락·개수·소수 개수·포장 단위별 표시, 고정 레시피 UI, 추정 경고를 정의한다(전달:22–42). 코드의 생성 경로는 `Decimal` 정확량과 별도 표시 문자열, 분수 글리프 및 비수치 원문을 사용한다. 직접 확인한 호출 경로에 전달 CSV·함수 연결, 동일 반올림·포장 단위·고정 동작은 없었다(`P/quantity.py:34–42,61–106`, `P/autogen.py:207–223`). `base_servings`가 채워진 카탈로그 값은 이 생성 경로에서 `SOURCE`로 표시되므로 CSV 추정·기본값을 그대로 채우면 출처 의미가 달라진다(`P/autogen.py:195–203,322`).
- 코드·설정은 정적 대조, 실행 증거는 로컬 통합 문서 및 테스트 소스에 한정했다. 실제 DB, dev, 네트워크 및 프로젝트 코드를 실행하지 않았다.

### B1~B5 관련 사실

| 건 | 명세 근거 및 코드 근거 | 선택지와 추천 |
|---|---|---|
| B1 조리 단계 표시 | D1:46 스텝 설명·재료·분량, v5:285–293. Backend `Task.label`은 생성된 instruction을 복사하며 상세 계획을 함께 저장한다. Cooking 표시용 현재 작업은 별도 instruction이 있다(`APP/schemas/contracts.py:73–96`, `S/agent_cooking.py:66–75,119–129`). | 기존 계획 JSON을 재조회해 표시 / 안정된 제목·설명·단계 재료 필드를 추가. T-C1·C2·C4에서 생산·소비를 함께 정의하고 기존 저장 세션의 누락 필드 처리까지 검증할 것을 추천한다. |
| B2 중심온도 | D-001·D-002 확정(`audit/decisions.md:10,43–55`). D3:176,246 및 D6:64에 기존 기록 요구. 코드가 측정값을 Agent로 보내고 결과 snapshot을 `_cooking.state`로 저장한다(`S/agent_cooking.py:100–107,167–187`, `S/sessions.py:193–200`, `code/docs/contracts/cooking-session-contract.md:219–231`). | 기록된 결정을 반영한다. 새 사용자 안전 확인·최소 시간 실패 시 미갱신, 기존 측정 상태가 포함된 저장 세션의 재조회·복원은 담당 트랙 검증 항목으로 전달한다. 기존 SQLite 행 처리 정책은 미확인. |
| B3 기준 인분 | v5:272,293, D4:149–169. 통합:15의 1/1,676은 보고서 집계다. `MF-8-v1` 검수 후보는 농정원 원본 ID `8`·인분 null, R:1159의 `MF-8`은 원본 ID `8`·4인분·원본 표기. 통합:57의 4인분은 테스트 입력이다(`audit/prs/129.md:54`). 런타임: 목표 1–4, 상세 자동 생성의 선택 레시피별 기준 1–20, 원천값 우선, 둘 다 없으면 LIMITED; `_plan_input`·job에 입력을 보관하고 카탈로그에 쓰지 않는다(`APP/schemas/contracts.py:36–69`, `S/sessions.py:41–52`, `S/jobs.py:24–30`, `P/autogen.py:195–203,322`). Flutter가 선택한 기준값을 전송한다(`FL/prototype/prototype_flow.dart:926–933,1004`, `FL/plan/cooking_plan_api.dart:49–66`). | DB 보완 / 사용자 확인 / 병행. **사용자 확인 우회 유지 + 출처 검증 후 DB 보완**을 추천한다. 사용자 입력과 원본값을 분리하고, 목표 2·기준 미입력 LIMITED / 기준 입력 이후 READY 가능 / 원본 우선 / 고정·추정·비수치 분량 / 저장 후 재조회를 합격 사례로 둔다. 실제 카탈로그 병합은 보류한다. |
| B4 Recognition 메뉴 판정 | D4:172–189,538의 메뉴 요청·작업 저장과 달리 현 코드는 사진/링크를 job에, 자연어는 동기 경로에 둔다. 카탈로그 검색은 제목·메뉴명 부분 일치와 alias 후보를 사용하며 기준 인분을 반환하지 않는다(`S/menu.py:87–100`, `S/text_recognition.py:20–65`, `APP/repositories/catalog.py:53–68`). | 결과를 job으로 유지 / 업무 요청을 별도 저장. 제품의 감사·재조회 필요와 D3 소비자 합의 뒤 결정한다. Recognition API 선정은 T-C2에 전달한다. |
| B5 로그인 | 로그인 UI 판정은 해당 없음. 저장 영향은 D3:325 고정 Bearer 규칙과 코드의 게스트 발급·만료 및 소유자분리(`APP/api/main.py:423–449`, `S/guests.py:13–37`). | 고정 데모 / 체험 토큰의 이력 유지 기대를 명시한다. 로그인 도입 여부의 추천은 해당 없음. |

## Unfinished

**미조사 목록**. 현재 DB의 비식별 스키마·Alembic 적용 revision·실제 row 집계, 원본 적재본과 인분 매핑 전체, dev의 실행 SHA·Compose 구성·볼륨 유지와 복구, 게스트 만료 후 이력 재접근, 작업별 실제 소요·보정이 전체 UI까지 전달되는지, D-001/D-002 적용 후 기존 상태 복원.

병합 판단에 필요한 자료는 PostgreSQL의 비식별 `recipes`/`dishes`/관련 재료 스키마와 제약, 적용 Alembic 판, 출처별 recipe ID·family key·버전·원본 ID/외부 키 유일성, 기준 인분 null·검수·출처별 집계, 비식별 키 대응표와 두 방향 미매칭 건수, 재료 순번·수량 단위 매핑, 카레·가라아게 두 건의 출처와 동일 레시피 증거, 원본 적재 및 중복 제거 이력이다. 전달 쪽 세 누락 파일의 개명·대체 여부도 확인이 필요하다.

## Next

**다른 트랙에 넘길 영역간 의심**.

- **T-C1 ↔ T-C2**: D4:165–169,529는 imported의 실행 제한을 둔다. 로컬 통합은 `MF-8-v1`을 기준 인분 입력 뒤 READY로 실행했다(통합:57). 저장된 12/5 후보의 imported 값(`MF-8-v1.json:121–127`)이 실행 시점에도 동일했는지는 미확인이다. 일반 검수 경로의 verified 게이트(`P/nodes.py:86–90`)와 자동 생성 정책, 원본 인분 provenance를 함께 확인한다. B2는 기존 스냅샷 호환성 및 사용자 확인·시간 실패 시 상태 불변을 검증한다.
- **T-C2 ↔ T-C4**: 런타임 `SessionCreateRequest`와 정적 OpenAPI `CreateSession`의 기준 인분 필드, 카탈로그 응답의 누락, B1 단계 설명·재료 표시, B4 job과 동기 경로, 이력 요약 및 중복 저장 처리 계약을 대조한다.
- **T-C5 / V**: PR #13 이후 PostgreSQL 전환 및 실제 적재 판, #134 통합 보고서의 로컬 환경과 dev 실행 SHA·볼륨을 구분해 확인한다. 결정권자에게 B3 임시 계약과 비식별 매핑 요청을 먼저 전달한다.
