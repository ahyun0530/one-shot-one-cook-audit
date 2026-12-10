# 사전 작업 결과 메모 (2026-12-10 23시)

조사 트랙이 바로 쓸 수 있게 정리한 사실이다. 판정은 아직 하지 않았다.

## 만든 것
- 기준 코드: 이 저장소의 `code/` 서브모듈(00583c3 고정). 로컬 읽기 사본 `repos/one-shot-one-cook-snapshot-00583c3/`(`git archive`, `.audit-commit`에 커밋 기록). `.env.example` 2개가 들어 있으니 워커 묶음에서 뺀다.
- PR 자료: `prs/prs.json`(141건, 본문 있는 것 122건), `prs/NNN.md`(PR별 본문·파일 목록). 키·토큰 패턴 검색 결과 없음.
- 원자료 정리본: `../sources/`(90개, [README](../sources/README.md)).
- ID 색인 1차: `id-index.csv`(3,238행), [`id-index-summary.md`](id-index-summary.md). 정규식 추출이라 누락·오탐이 있다(특히 명세 쪽 테이블 목록에 컬럼·enum 이름이 섞임).

## 색인에서 먼저 보이는 것 (원문 확인 필요)
- **API 명세에만 10개(코드에서 문자열 검색으로도 없음을 확인)**: `POST /v1/sessions/{}/utterances`, `POST /v1/sessions/{}/final-photo`, `GET /v1/sessions/{}/videos`(코드는 `GET /v1/reference-video`), `GET·PUT /v1/me/preferences`, `PUT /v1/me/preferences/recipes/{}`, `GET /v1/preference-options`, `GET /v1/appliance-candidates`, `DELETE /v1/user-appliances/{}`, `GET /v1/user-appliances/{}/status`.
- **API 코드에만 6개**: `POST /v1/guest-tokens`, `POST /v1/sessions/{}/questions`, `POST /v1/sessions/{}/voice-intent`, `POST /v1/cooking-speech`, `GET /v1/reference-video`, `GET /v1/catalog/appliances/{}`. 명세의 `utterances`가 코드에서 `questions`·`voice-intent`로 나뉜 것으로 보인다.
- **API 양쪽 일치 25개**.
- **DB 저장 구조가 D4와 다르다**: D4의 세션 계열 테이블(`sessions`, `tasks`, `jobs`, `events`, `plan_revisions`, `checkpoint_results`, `setting_proposals`, `appliance_commands`, `cooking_records` 등)은 PostgreSQL 마이그레이션에 없다. 코드는 세션 데이터를 `backend/app/repositories/db.py`의 **SQLite 파일(`DATA_DIR/backend.sqlite3`)의 `records` 테이블에 JSON으로** 저장한다(`guest_tokens`, `outbox`, `receipts`도 SQLite). PostgreSQL(Alembic)에는 `users`, `appliance_specs`, `user_appliances`, `dishes`, `recipes`, `request_keys`, `menu_requests`, `recipe_ingredient_roles`, `menu_popularity`가 있다. → T-C3 최우선 확인, 김민 "DB 병합" 문제와 연결될 수 있다.
- 코드·enum 문자열: 명세에만 13개(예: `SAFETY_HOLD`, `UNSUPPORTED_RECIPE`, `EXTENSION_LIMIT`, `PREREQUISITE_UNMET`), 코드에만 633개(대부분 내부 상수라 정상일 수 있음).
