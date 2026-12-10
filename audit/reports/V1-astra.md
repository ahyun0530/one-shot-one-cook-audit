# 정합성 전수조사 V 독립 검증

## Purpose

findings v0.1 A절 7행, B5, 6개 트랙 표본을 기준 스냅숏과 비교했다. 아래 판정은 쟁점의 사실성에 대한 제안이다.

## Status

review verdict: FAIL. 차단 쟁점 대부분은 실재한다. G3에는 기계 계약과 실행 모델의 차이가 반대로 적혔고 G7에는 안전 결정이 자동 추천으로 들어갔다. v0.1의 일괄 승인과 이를 근거로 한 재개에는 정정이 필요하다.

## Decisions and why

프로젝트 결정 없음. D-001·D-002는 결정된 기준이다(audit/decisions.md:10,43). 아래 경로는 감사 저장소 기준. API = sources/20_spec/API_-_Contract.md, D4 = sources/20_spec/D4_DB_모델링_설계서.md, D5 = sources/20_spec/D5_Agent_기능_명세.md, v5 = sources/10_plan/기획_V5_원샷원쿡_(최종본).md, B = code/backend, CS = code/docs/contracts/cooking-session-contract.md, RC = code/docs/evidence/recognition/final/recognition-integration-contract.md.

| 행·우선도 | 사실 판정 및 원문 | 고칠 문구·재개 조건 제안 |
|---|---|---|
| G1 / F-C2-28, 중간 | **확정.** B/app/api/main.py:279,286,423,524,529,534,619에 있는 7개 연산 모두 B/openapi.json:7–3161의 paths에 없다. OpenAPI:3366,3505,4368의 속성 목록과 B/app/schemas/contracts.py:58–69,95–96,291–296도 다르다. | “승인된 계약 반영 뒤 재생성·차이 검사.” API:12도 계약 먼저 수정하도록 한다. 재생성 절차만 자동 추천. B2 안전 필드의 의미 변경은 G3 승인 경로로 보낸다. |
| G2 / F-T-C1-01, F-C2-18, 중간 | **확정(표시 계약 부재).** D4:239–240은 단계명과 안내를, D5:423–424는 label과 instruction을 정의한다. B/agent/planning/autogen.py:245–249는 처음 등장하는 재료의 표시량만 지시에 붙이고 label은 action으로 만든다. B/app/services/agent_cooking.py:71은 instruction을 label로 복사한다. code/frontend/assets/prototype_v7/navigation.js:1577–1578, code/frontend/lib/prototype/prototype_flow.dart:1241은 각각 카드·음성에 label을 사용한다. | “세 값을 함께 제공하는 앱 단계 응답 계약이 없다.” T-S1:98–100은 Backend 조합, T-C2:66은 Planning 생산·Backend 투영을 추천한다. 같은 재료의 재사용이나 단계별 사용량 미상 시 총량을 중복 표시하지 않는 예를 합격 조건에 추가. |
| G3 / F-T-C1-02~04, F-S1-31, 높음 | **확정(이행 차이), ‘JSON Schema에도 측정 필수’는 기각.** B/agent/planning/autogen.py:306,312,415, B/agent/cooking/validator.py:194–202, B/app/services/agent_cooking.py:172–184는 측정 경로를 입증한다. B/agent/cooking/schemas.py:66–76의 measurement는 선택 필드로 조건부 검증된다. code/docs/contracts/cooking-event.schema.json:1214–1324,1826–1936 및 cooking-response.schema.json:1055–1165의 해당 객체에는 이 필드가 없고 추가 필드가 금지된다. | “실행 경로는 특정 안전 단계의 측정을 요구하고 저장 Schema는 해당 측정 필드를 표현하지 못한다.” B/agent/cooking/engine.py:203–208은 started_at부터 경과 시간을 비교한다. 자동 정책의 0초는 양의 하한이 없다는 뜻. 안전 단계 및 승인된 기산 이벤트·값을 명시해야 재개 가능. safety_rules.json:7의 측정 유지 시간을 옮기지 않는다. API:176,205,217,246,312에 따라 EVT-13의 비측정 용도와 MEASURE의 일반 수동 확인/안전 완료를 구분해 개별 결정한다. |
| G4 / F-T-C3-10~12, 높음 | **확정(인분 출처 문제), ‘이을 키 없음’은 기각.** B/agent/data/review_candidates/MF-8-v1.json:10–13,121–127과 sources/50_team_delivery/servings_김주원/recipes_with_servings.csv:1,1159는 원천 ID 8의 대응 후보를 직접 보인다. 2,700 레코드의 recipe_key가 모두 존재하고 서로 다르다. code/docs/evidence/integration/pr129-130-integration.md:15의 1/1,676은 보고서 수치. | “운영 전체에 대한 출처·버전별 매핑은 unverified.” B/agent/planning/autogen.py:195–203,322에서 SOURCE/USER_CONFIRMED/UNKNOWN 출처는 이미 생산한다. B/app/schemas/contracts.py:58–69의 상세 자동 생성 제약과 D4:165의 imported 개인화 금지를 함께 적는다. 사용자 입력으로 verified를 바꾸지 않는 것만으로 개인화 금지가 해소되지 않는다. 허용 상태·안내/실행 경계를 G16과 함께 결정할 때까지 해당 경로 보류. |
| G5 / F-T-C1-10, F-C2-12·16·17, 높음 | **확정(연결 공백).** RC:12,38–41은 메뉴명/문장/사진의 현행·제안을 구분한다. B/app/api/main.py:524–526 및 B/app/services/text_recognition.py:20–37은 기존 후보 응답을 사용한다. B/app 아래 Python 파일 29개에서 공통 함수 이름 참조 0건. B/agent/recognition/menu_flow.py:50–56,88–105는 LIMITED+issues일 때 조기 반환하고 다른 조건에서는 CONDITIONS_FILTERED_DB_MENU 분기에 실제로 도달할 수 있다. | “decision_reason까지 전달. 특정 미등록 메뉴의 EXTERNAL_SEARCH_DISABLED에만 미리보기 제안. 알레르기·제외 조건에는 웹 자동 제안 금지.” RC:93–96. F-C2-17을 G5에 추가. B/app/schemas/contracts.py:384–398의 별도 미리보기 요청은 기본 allow_external=true, 결과 executable=false다. 공통 판정 호출의 false와 구분. 일반 통합 합의와 알레르기 안전 분기 승인을 분리. B/app/services/text_recognition.py:23, services/menu.py:82는 비활성 시 503. 배포의 실제 값·응답은 unverified. |
| G6 / F-S1-09·25·26, F-C5-9, 중간 | **확정(정본 역할·우선순위 불명확).** API:12는 동봉 타입을 초안으로 쓰고 충돌 시 계약을 먼저 고치라고 한다. D5:33은 app.schemas.contracts를 정본으로 부른다. code/docs/contracts/agent-backend-handoff.md:3은 개별 계약 및 소스·Schema 우선의 범위를 그 인수인계 문서와의 충돌로 한정한다. 같은 파일 :18과 :121–122는 서로 다른 시점이다. | “D-0에서 편집 원본, 경계별 타입, 생성 산출물, 충돌 시 처리 순서를 지정.” 전 영역에 대한 세 개의 배타적 선언이라고 단정하지 않는다. F-S1-26·F-C5-9는 판·링크 정비로 분리. 어떤 판을 실제 읽었는지는 unverified. |
| G7 / F-S1-02·06·08, 높음 | **확정(차이), 일괄 자동 추천은 기각.** D4:207,214는 초기 1 및 1 이상 제약, API:67은 상태 버전 0. API:167–176과 CS:40–48은 일부 이름이 같고 나머지는 층과 의미가 다르다. B/app/services/agent_cooking.py:172–186은 외부 완료 하나를 내부 확인 및 완료로 전달한다. sources/20_spec/AGENT_-_Contract.md:43–46과 D5:694–697의 진입점 목록도 다르다. | “관찰된 대응표 작성 가능. 버전 의미·초기값은 명세 충돌로 결정 필요. EVT-10/11 보류·해제와 EVT-13은 G12/G3 개별 결정. 미구현 대응은 공란 또는 미연결 표기.” API:173–176,268과 작업명세:72,76–79. EVT-01~13은 연속 13종이 아니다. |

## Verification

- **높음 · G16/F-S1-13 → A절 G3/G4 의존성.** T-S1은 차단으로 분류했으나 findings:36은 차단 아님으로 내렸다. CS:32와 :216,219, D4:165가 상충한다. v5:319,633은 검증 없는 실행을 제외하지만 반드시 사람 검수라고 정하지 않는다. “자동 READY의 코드 검증을 어떤 조건에서 조리 시작 근거로 인정하는지 개별 결정. 그 경로만 재개 보류”로 정정.
- **중간 · B5/F-C2-10 ↔ F-C4-06.** T-C2:43의 “만료 게스트를 허용”은 기각. B/app/services/guests.py:29–37의 expires 조건과 B/app/api/main.py:139–147의 401이 반증한다. guests.py:14,21의 발급 코드는 403 GUEST_DISABLED, 429 RATE_LIMITED. GUEST_DAILY_LIMIT은 설정명. API:325는 시드 고정 Bearer, audit/prs/114.md:14–20은 소셜 연결이 후속임을 명시한다. “소셜 로그인 비차단, 게스트 발급·만료·동의 복구는 제출 인증 계약”으로 구분한다. D6 v0.3:63도 비활성 시 기존 게스트 401을 명시.
- **중간 · G9/G11/G12/G15.** v5:424,629는 전체 자동 재계산을 제외한다. API:172의 연장 기능 전체를 삭제할 근거는 없다. G9는 제외 범위와 제거 결정을 구분한 점이 맞다. G11의 음성 위험 신고는 API:153,186·F-C4-11에 따라 G12로 교차 참조. G15/F-S1-17의 재촬영 한도는 API:205,312에서 MEASURE 전환에 연결되므로 한도·폴백 변경은 G3와 개별 검토한다.
- **중간 · B1~B4 재개 표 누락.** 작업명세:160–165는 요청→검증→저장→응답→화면, 실패 분기·합격 테스트·재개 조건을 한 행으로 연결하도록 한다. findings:12–15의 요약만으로는 충족되지 않는다. 각 행에 트랙의 상세 근거와 합격 사례를 연결한다. B2에는 경계 시간 전/후 및 사용자 확인 누락, B3에는 원본·사용자·결측과 imported의 실행 허용, B4에는 세 입력 및 알레르기·미등록·장애 구분을 둔다.
- **낮음 · 원래 F 식별자.** T-C1:64–74, T-C3:58–60의 F-T-C1-*, F-T-C3-*를 findings:12–17은 F-C1-*, F-C3-*로 바꿨다. 작업명세:215–216에 맞춰 원 ID 또는 별칭 표를 보존. T-C2:50의 F-C2-17은 findings G5에 복원한다.
- **낮음 · G3/F-C5-1 및 결정 근거 판.** audit/decisions.md:12,43의 v5:399는 로컬 사본 기준이다. sources/README.md:24의 최종본은 :397이 해당 문장이고 :399는 다음 절 제목이다. “Notion 최종본 :397 / local :399”로 출처만 보정한다.

## Unfinished

배포 플래그·HTTP 응답, 운영 DB의 레시피 매핑률, 미공유 변경, 작성자가 실제 열람한 판, 런타임 재현은 unverified. 네트워크·DB·Git·프로젝트 코드를 실행하지 않았다. 기준 SHA는 제공된 스냅숏 표기다. 식별자와 근거 오류는 표본 검사다.

## Next

main이 G3의 Schema 설명과 G7 자동 추천 표기를 먼저 고치고 G16 및 알레르기·게스트 복구 분류를 분리한 뒤, B1~B4 각 행의 실패 분기·합격 기준을 붙여 결정권자에게 올린다.
