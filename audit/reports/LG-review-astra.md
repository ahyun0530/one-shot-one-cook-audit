verdict: PARTIAL

## Purpose

기준 체크아웃 00583c3에서 LG-mapping.md 1~5절을 독립 대조했다. 아래 M은 통합본 줄, LG는 설계서 줄이다. agent/와 app/는 code/backend/ 아래, lib/는 code/frontend/ 아래다.

## Status

### 정정할 주장과 교체 문장

|심각도 · 위치|근거|교체 문장 제안|
|---|---|---|
|높음 · M15·22 음성|LG:189. app/services/cooking_voice.py:18–31은 세 의도를 반환한다. lib/voice/cooking_voice_command.dart:20–31 → lib/menu/meal_preferences_page.dart:101–106,122–133,224–232 → lib/plan/cooking_plan_api.dart:331 → app/services/sessions.py:193–200. 프로토타입도 lib/prototype/prototype_flow.dart:1336–1338,1184–1227에서 검토 중·보류·필수 안전 확인을 구분한다.|“Agent 대화의 DONE은 완료 이벤트를 제안한다. Flutter의 ‘다음’ 또는 서버 next_step은 현재 단계에서 task_completed 요청으로 이어질 수 있고 서버가 완료 조건을 검증한다. 이전 단계 검토 중에는 현재 카드로 복귀한다.” 명시적 DONE 발화와 ‘다음’을 구분하고 M50·55도 함께 정정한다.|
|높음 · M41 G3|agent/cooking/engine.py:104–114,138–145,203–210. LG:183·208. app/services/sessions.py:196–198.|“비가전은 task_started, 가전은 승인·설정 적용 뒤 사용자가 실제 시작을 확인한 appliance_started에서 서버 시각을 기록한다. G3의 미결 항목은 안전 최소 시간을 적용할 작업과 값이며, 앱의 가전 이벤트 전달도 필요하다.”|
|높음 · M14 세션 계약|LG:49. app/schemas/contracts.py:36–70. 영상 후보 응답에는 버전이 있음(app/workers/jobs.py:97–100). 별도 버전 고정 입력은 agent/recognition/planning.py:9–21.|“Recognition 후보 중 앱 세션 생성에 넘기는 레시피 식별자는 recipe_ids다. 세션 요청은 별도로 인분·취향·가전 등을 받으며 recipe_version 필드는 없다. 외부 원문을 쓰는 menu-plans 응답은 executable=false다.”|
|높음 · M22·33 취향 추천|LG:85·113. agent/recognition/nodes.py:117–118, recommendation_nodes.py:19–46, recommendation_schemas.py:35–42. app/services/recommendations.py:109–119.|“일반 TEXT의 RECOMMEND 분류는 상세 입력을 요청한다. 구조화된 RECOMMEND는 재료가 없어도 semantic_query 또는 인기도 활성 조건으로 후보 검색에 진입할 수 있다. 도면에는 이 경로가 빠졌다.”|
|중간 · M17·22–23·44 가전 거절 및 G10 출처|LG:178–180·205–206, v5:411–415. agent/cooking/graph.py:37–39, engine.py:108–109,124–137,263–270. app/services/sessions.py:196–198.|“Agent는 가전 이벤트를 분기한다. 명시적 거절 시 수동 대안 또는 재계획·중단 안내를 반환하며 해당 작업의 시작을 막는다. 앱 상세 세션은 가전 이벤트를 받지 않는다. 거절 뒤 같은 작업을 수동으로 계속하는 설계의 근거는 LG:180·206이다. v5는 승인 절차와 실제 조회·Mock 전송을 규정한다.”|
|중간 · M13·42 그래프 밖의 범위|LG:69–72·93. app/workers/jobs.py:46–91, agent/recognition/video_link.py:31–45,85–88, graph.py:39–45, menu_flow.py:120–125, menu_plan.py:36–42, app/api/main.py:619.|“앱 워커는 음식·재료 사진 인식을 직접 호출한다. Recognition 그래프 자체에도 IMAGE 경로가 있다. 영상 분석 뒤 DB 조회는 TEXT 그래프를 재사용한다. 앱에서 외부 레시피를 찾는 API는 menu-plans이며 독립 Agent 함수 run_menu_request도 같은 탐색 함수를 호출할 수 있다.”|
|중간 · M22 기준 인분|LG:149–152. app/schemas/contracts.py:58–69,203–205, agent/planning/autogen.py:195–203, validator.py:74–82.|“기준 인분을 기다리는 그래프 대기는 없다. 자동 생성의 새 세션 요청에서 base_servings를 보완할 수 있다. 원본과 요청 양쪽에 값이 없으면 이슈를 남기며 최종 판정은 다른 오류와 작업 유무도 따른다. replan 요청에는 기준 인분 필드가 없다.”|
|중간 · M32 도면 일치|RecognitionGraph.png의 추천 요청 화살표는 재료 정규화로만 연결된다(LG:85·113). PlanningGraph.png의 ‘Backend 실행 계약 충족 → 예’ 화살표는 바로 ‘Cooking 전달’로 간다(LG:158).|“Recognition 도면은 취향 후보 경로를 생략하고 Planning 도면은 계획 확인·사용자 시작 요청·Backend 확인을 하나의 연결선으로 축약한다.”|
|낮음 · M12·23·43 근거와 조건|agent/planning/nodes.py:12,43,273, validator.py:74–82, enrichment.py:12–21.|“판정 함수 정의는 planning/validator.py:74–82, 호출은 planning/nodes.py:273이다. auto_generate이면 검수 조회를 생략한다. 원본이 있고 error/system 이슈가 없을 때 생성 분기로 간다.”|
|낮음 · M28 D-001 줄 번호|LG:33에 ‘재촬영·측정·보정·계속 조리 안내’, LG:34는 복귀 화살표. LG:271은 과거 검증 보고.|“첫 수정 위치를 LG:33으로 고치고, LG:271의 수치는 D-001 이전 시험 결과로 표기한다.”|

### 원 보고서의 중요한 누락과 추가 문장

- **높음 · G3의 현재 안전 동작** (w1:115, w3:209). “기준 코드의 자동 생성 정책은 최소 시간을 0으로 생성하고 Cooking 검증기가 0 이외 값을 거부한다. CORE_MEASUREMENT_REQUIRED 단계는 여전히 측정을 요구한다.” agent/planning/autogen.py:415–418, agent/cooking/validator.py:85–87, app/services/agent_cooking.py:172–181.
- **높음 · READY와 실제 시작** (w3:195–199). “READY 뒤에도 AGENT_COOKING_ENABLED와 Cooking 시작 dry-run 수락이 필요하다. 사용자 start 요청은 별도다.” LG:158·237, app/services/agent_cooking.py:48–63,158–164.
- **중간 · 사진과 완료** (w3:164·169·203). “상세 Agent 세션의 앱 사진 요청은 PHOTO_CHECK_UNAVAILABLE로 거부된다. Agent 단독 경로에서 정상 관찰과 완료 수락 사이에는 사용자 확인이 있다.” LG:190–199, app/services/sessions.py:138–141, agent/cooking/engine.py:217–225.
- **중간 · G7 버전과 병행 실행** (w3:204–206). “앱 세션 plan_version과 Agent plan_version은 별도이며 각 작업은 task_revision으로 비교한다. Agent가 허용하는 병행과 달리 Backend 자동 시작은 활성 작업이 있으면 다음 작업을 시작하지 않는다.” app/services/agent_cooking.py:1–6,100–107,146–155, agent/cooking/engine.py:63–78.
- **중간 · 참고 영상 및 이력** (w3:173·225·237). “참고 영상은 별도 GET /v1/reference-video에서 조회한다. 상세 조리 계획 전달과 세션 종료·이력 저장은 별도 호출로 문서화한다.” LG:50·163·202, app/api/main.py:374–381,559–561, app/services/sessions.py:245–257,275–281.

## Decisions and why

팀 결정 없음. 현행 코드, LG의 설계, D-001·D-002의 합의 방향을 각각 근거로 표시했다.

## Verification

확인 — M9–11·21의 독립 그래프 3개, 등록 노드 13/12/20, checkpointer 없는 compile과 요청별 실행은 세 graph.py의 등록·종료부와 LG:11·16에 부합한다. M12 판정값, M16 ThinQ 조회·Mock 전송 부재(agent/cooking/appliances.py:1–11, engine.py:132–153), M17 해당 작업 시작 거절, M24 code/docs 내 후보 경로 부재, M28 안전 확인 방향(audit/decisions.md:39–49), M34–35 Cooking 도면의 두 생략과 측정 라벨, M45 G7 상태 구분(app/schemas/contracts.py:85,415,478)은 확인했다. G5·G16은 위 범위와 조건에서 확인했다. 세 PNG 원본을 열었고 세 원 보고서·audit/findings.md·LG·v5와 로컬 소스를 대조했다. 로컬 서브모듈 HEAD는 00583c3이다.

## Unfinished

unverified — 실행 결과, 작업 트리와 HEAD의 바이트 단위 동일성, 배포 플래그, 실DB 가전 작업, 실제 장치 및 음성 세션. 정적 리뷰 계약에 따라 네트워크·셸·프로젝트 코드·테스트 실행은 하지 않았다.

## Next

main이 M15·22·41·14와 관련 6~7절부터 수정하고 각 교체 문장의 조건을 반영해 재검토한다.
