# V 교차 검증 (opus) — T-C1~C4 보고서와 findings.md v0.1

## Purpose
원샷원쿡 정합성 전수조사 V 단계. `audit/reports/T-C1~C4.md`와 `audit/findings.md` 초안(A절 G1~G7 중심)을 원문과 대조하고, 묶음·추천이 작업 명세 3.3을 지키는지, 경계(Flutter↔Backend↔Agent↔DB)가 맞물리는지, 담당자가 바로 고칠 수 있는 수준인지 판정 제안. 결정은 하지 않음. 파일 수정 없음(이 handoff만 작성).

## Status
- 판정: **PARTIAL**. A절 사실 요약은 G1~G7 모두 원문과 대체로 일치(기각 없음). 다만 결정 종류 오분류 2건(G1 일부, G7), A절 상향 필요 1건(G16), 누락 F 1건(F-C2-17), 결정을 그르칠 수 있는 문구 3건(G2 label, G4 CSV, G5 allow_external)이 있음.
- 표기: [직접] = 이번에 파일을 직접 열어 확인. [추정] = 보고서 진술 또는 추론, 미확인.

## Decisions and why — G별 판정 제안

| G | 판정 제안 | 직접 연 근거 | 고칠 문구·조건 |
|---|---|---|---|
| G1 | **확정**(결정 종류는 부분 수정) | [직접] main.py 라우트 31개(/v1) vs openapi.json paths 24개(+health/ready) → questions(279)·voice-intent(286)·guest-tokens(423)·recognitions/text(524)·recommendations POST(529)·GET(534)·menu-plans(619) 7개 누락. openapi `Complete`(3366–3402)에 `safety_confirmed`·`measurement` 없음, `additionalProperties:false`. openapi에 `base_servings`·`auto_generate`·`guide_mode` 0건, `"cooking"`은 state enum(4385)뿐. `/v1/sessions` POST는 구 `CreateSession` 참조(openapi:76) ↔ 코드 `SessionCreateRequest`(contracts.py:58) | 사실 요약에 `guide_mode` 누락 추가. 추천을 "**G2~G5 결정·D-001 반영 뒤** 라우터에서 재생성"으로 순서 명시. 현 라우터에서 바로 재생성하면 D-001이 없애는 `measurement`(contracts.py:296)가 계약에 들어감 → 안전 필드(`safety_confirmed`·`measurement`)는 일괄 승인 블록에서 제외(3.3·6장 "안전 항목은 넣지 않는다") |
| G2 | **확정**(문구 수정) | [직접] agent_cooking.py:71 `label←instruction`; autogen.py:249 `label=p.action`, 248 `instruction += ' 사용량: …'`; D1:46(FR-PLAN-03 재료·분량·스텝·설명), D1:56(FR-COOK-01 짧은 설명) | "어느 명세에도 세 필드 정의가 없다" → "요구는 D1:46·56에 있으나 **필드 정의**가 없다". 추천의 "기존 `label` 유지"가 **두 개의 다른 label**을 가리킴을 명시: Planning `CookingTask.label`은 작업 분류 enum이며 정책 로직이 사용(autogen.py:415 `task.label=='SAFETY'`) → 제목 용도로 재사용 금지; Session `tasks[].label`은 표시용(instruction 복사). 새 `title`은 Planning 쪽 신규 필드로 |
| G3 | **확정**(안전·개별 결정 유지) | [직접] autogen.py:415 `min_elapsed_sec:0`; engine.py:206 `now-current.started_at < min_elapsed_sec` → 기산점은 **해당 작업 자신의 started_at**; autogen.py:305–308 SAFETY 게이트는 가열 작업 이후 시작; safety_rules.json:7 75℃·60초; engine.py:190–192 `safety_requirements`가 있으면 측정 강제; agent_cooking.py:116 `CORE_MEASUREMENT_REQUIRED→MEASUREMENT`; API:93 method enum, 176 EVT-13, 205·217·312 MEASURE(재촬영 초과·연장 한도); D2:100–101; 통합:58·63 가라아게는 자동 생성 경로 | ① 결정 선택지를 구체화: "최소 시간을 (a) 가열(COOK) 작업 정책에 둘지 (b) SAFETY 게이트 작업에 둘지" — (b)는 게이트 시작 이후 시간이라 가열 시간을 보장하지 못함. ② Agent 쪽 수정 지점 명시: autogen.py:311–313(`safety_requirements` 비우기/코드 변경) + engine.py:190. ③ D-001 표 `autogen.py` 담당이 "확인 필요(안지성 추정)" → **재개 전 담당 확정 필요**(차단 요인). ④ 추가 반영 위치: API:237("닭고기는 temperature_measure만"), API:251·339, D2:100, cooking-session-contract.md:231·129 |
| G4 | **확정**(문구 수정 필요, 중간) | [직접] autogen.py:196–203·322(원본→요청→UNKNOWN, SOURCE/USER_CONFIRMED); contracts.py:62 정수 1–20; API:116·132 base_servings 없음; 통합:15 "1,676개 중 1개"; D4:165 imported 개인화·**일정 생성** 금지; **D4:169 "imported는 누락된 인분…을 임의로 채우지 않는다"**; CSV: 2,700행 중 servings_source 원본 600·기본값 1,864(나머지 236 추정) — 줄 단위 grep, R:1159 MF-8 카레라이스 4인분 원본 | "김주원 CSV 2,700행은 키 중복·결측 없음" → "**빈 값은 없으나 원본 600·추정 236·기본값 1,864**. 기본값·추정을 DB에 넣으면 autogen.py:322가 SOURCE로 표시" 추가. D4 근거에 **D4:169** 추가(사용자 입력 환산과 직접 충돌). 입력 도메인 3종 불일치 추가: Flutter 1·2·3·4·6(F-C4-03) / HTTP 정수 1–20 / Agent 양의 Decimal(F-C1-05) |
| G5 | **확정**(추가 사항) | [직접] entrypoints.py:47–51 `run_menu_request` 존재, Backend 호출 없음(T-C2와 일치); **menu_flow.py:60 `allow_external=True`가 기본값**; menu_flow.py:100–105 조건 탈락 분기, 90–92 조기 반환; text_recognition.py:23 플래그 off → 503; menu.py:82 menu-plans off → 503; compose.ec2.yaml:27–37에 `TEXT_RECOGNITION_ENABLED`·`AGENT_MENU_PLANNING`·`VIDEO_LINK_RECOGNITION_ENABLED` 없음, compose.yaml:4–12도 없음 | "503 추정" → "compose 기준 코드상 503(config.py:12·21 기본 off). 실제 dev 환경 주입은 미확인". 추천에 "호출부에서 `allow_external=False`를 **명시**(기본값 True)" 추가. F-C1-10(알레르기)은 웹 미호출은 유지되나 사유 매핑 문제 → 알레르기 안내 문구는 안전 성격이므로 개별 확인 표시. 근거에 v5:634("유사도만으로 다른 요리 연결" 제외) 추가 — 현행 부분 일치·사진 이름 분할 재검색과 관련. 관련 F에 **F-C2-17**(menu-plans) 추가(현재 findings 어디에도 없음) |
| G6 | **확정** | [직접] API:12(schemas.py·agent_contract.py → OpenAPI 생성), AGENT:5, D5:33(`app.schemas.contracts`), agent-backend-handoff.md:3(소스·JSON Schema 우선), 개발_문서_목록:99 | "Agent는 D5 v2.3을 본 진술 없음"은 부재 증명이므로 "진술 확인 안 됨"으로 |
| G7 | 사실 **확정**, 결정 종류 **오분류**(자동 추천 → 한부용 결정) | [직접] D4:207 `plan_version DEFAULT 1` "계획 버전", D4:214 별도 `state_version`, D4:348·355 revision PK; API:67 `plan_version`="세션 상태 버전, 생성 시 0"; agent_cooking.py:5–6 Agent plan_version은 세션 plan_version과 별개; AGENT:43–44 run_plan·run_photo_check ↔ entrypoints.py:8 fixture 재수출·73–74 C0 거절 | 사실 요약: "초기값 1/0" → "**의미가 다름**: D4는 계획 버전+state_version 분리, D3는 plan_version=상태 버전, 코드에는 세션·Agent 두 버전". 3.3 "명세끼리 다름 → 한부용 결정"이고 이벤트 대응표에 EVT-13·safety_reported 등 안전 이벤트가 포함되므로 자동 추천 불가 |

## 묶음 누락·오분류 (기준 2)
1. **G16 → A절 상향 제안(높음)**. [직접] v5:633 "검증되지 않은 자동 생성 계획의 무조건 실행" 제외, autogen.py:321 `verified:False, human_reviewed:False`, D4:165, API:326(`verified:false`는 demo 금지), 통합:58·63(가라아게 대표 시연이 자동 생성 경로). G3 최소 시간과 G4 사용자 입력 환산 모두 이 경로를 전제로 하므로 G16 결정 없이는 G3·G4를 확정할 수 없음. 안전·개별 결정 유지.
2. **F-C2-17 누락(중간)**: G5(또는 G17)에 추가.
3. G13의 F-C4-14(`SAFETY_MINIMUM_UNMET` 전용 안내 없음, 409 사유 손실)는 D-002 소비자 작업이므로 G3에 교차 참조(낮음).
4. G8: D4:11 "세션당 기준 레시피 1개"는 코드뿐 아니라 D3 API:116(recipe_ids 1~2)·대표 시나리오(카레+가라아게)와도 충돌 → 유형을 "명세내부(D4↔D3)"로 추가(낮음).
5. G11 "코드에만 있는 API 6개"는 T-C2의 12개와 수가 달라 혼동. 나머지 6개(text·recommendations×2·menu-plans·vector-search·reference-video/catalog)는 G5·G17·D에 있다고 명시(낮음).
6. 번호 표기: 보고서는 `F-T-C1-xx`·`F-T-C3-xx`, findings는 `F-C1-xx`·`F-C3-xx`. 대응 규칙 한 줄 추가(낮음).

## 트랙 간 모순 (직접 확인 기준)
- B1 생산자: T-C1·C2·C4 Agent(Planning) 생산 + Backend 투영, T-S1 Backend 조합(findings G2에 반영됨). T-C3 중립. 모순은 findings가 이미 드러냄.
- 가라아게 최소 시간: T-C2(B2)·T-C4(B2)는 "미검증", T-C1은 0 확인. 모순 아님 — T-C1이 해소, findings G3가 채택.
- 기준 인분 입력 범위: T-C4(1·2·3·4·6) / T-C2·T-C3(1–20) / T-C1(Decimal). findings G4에 미반영.
- 그 밖에 같은 대상을 반대로 보고한 곳은 찾지 못함.

## 작업 문서 정정 추가 (F절 후보)
- `decisions.md` D-002 근거 "최소 시간 검사는 `engine.py:22`" → 22행은 메시지 문구, 실제 검사는 **engine.py:206**.
- 작업 명세 5.1 B5 "D3 API Contract 327행 고정 Bearer" → **API:325**(327은 멱등 키 보존). T-C2·T-C4가 지적.
- D-001 반영 대상 `cooking-session-contract.md` 219·221·239에 **231**(MEASUREMENT 422 분기) 추가.

## Verification
- 직접 연 파일: findings.md, decisions.md, 작업명세(전체), T-C1~C4 전문; code: main.py(라우트 전수 grep·254–291·505–627), openapi.json(paths grep·50–79·3364–3402·4375–4389), contracts.py:30–99·280–314, agent_cooking.py 전체, autogen.py:190–264·298–322·405–424, engine.py:15–26·180–212, safety_rules.json, entrypoints.py 전체, menu_flow.py:30–139, config.py, compose.yaml, compose.ec2.yaml, sessions.py:136–147, text_recognition.py·menu.py(503 grep), cooking_plan_api.dart:296–345, prototype_flow.dart:388–404, cooking-session-contract.md(grep), docs/contracts JSON Schema(grep); sources: API_-_Contract(grep·323–327), AGENT_-_Contract(grep), D1(grep), D2:99–102, D4:145–172·grep, D5(grep), v5:418–427·620–635·grep, CSV(헤더·MF-8·servings_source 집계 grep), 통합 보고서(grep).
- 표본 F 확인: F-C2-01·28·29, F-C1-04·10(정적), F-C4-02·09·14(일부), F-T-C3 TBL-13·CSV 집계 — 근거 일치, 틀린 줄 없음.
- 확인 못 함: T-S1·T-C5 보고서(다른 검증자 담당), D5 진입점 목록, F-C1-05의 planning-input.schema.json guide_mode 제한, F-C1-10의 실제 실행 결과(LIMITED 상태 조합), CSV의 멀티라인 필드에 따른 집계 오차, 실제 dev 환경 변수·배포 SHA, PR #129·#130 head 변경 여부. 코드·네트워크·DB 실행 없음.

## Unfinished
- G7 진입점 목록 중 D5 쪽 대조, T-S1 보완절의 D-001 추가 위치와 G3 결합 확인.
- F-C1-10 알레르기 분기의 실제 출력 상태(정적 추론만).

## Next
- main: findings에 위 문구 수정 반영 → G16 A절 상향 여부와 G7·G1(안전 필드) 결정 종류 정정 → 12/11 오전 결정 순서: G16 → G3(기산 작업·값·Agent 담당 확정) → G4 → G2 → G5 → G1 재생성.
