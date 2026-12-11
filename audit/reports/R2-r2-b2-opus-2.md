> 2차 조사 결과(main 표본 검증 완료).

# B2 블라인드 재조사 — 화면·계약 (claude opus, r2)

- 기준 커밋: main 00583c3 (`repos/one-shot-one-cook-audit/code/` 사본; git 명령으로 커밋을 확인하지 않음 — 계약서에 적힌 대로임)
- 경로 접두: 명세 = `repos/one-shot-one-cook-audit/sources/`, 코드 = `repos/one-shot-one-cook-audit/code/`

## 실제로 열어 본 파일
명세: `sources/README.md`; `10_plan/기획_V5_원샷원쿡_(최종본).md` (150–364); `20_spec/D1_요구사항_명세서(최종_확정_개발본).md` (24–58, grep); `20_spec/D2_화면_설계서(D1_v4·D3_v1_1_반영_완료).md` (grep 59–87); `20_spec/API_-_Contract.md` (60–219); `20_spec/AGENT_-_Contract.md` (grep); `20_spec/D4_DB_모델링_설계서.md` (140–169, 495–509); `20_spec/D5_Agent_기능_명세.md` (205–303, 395–454, 725–774, grep); `30_context/화면_설계서(김주원).md` (grep).
코드: `docs/evidence/recognition/final/recognition-integration-contract.md` (전체); `backend/app/api/main.py` (455–628, grep 라우트); `backend/app/schemas/contracts.py` (60–159, 270–329, 330–485); `backend/app/workers/jobs.py` (전체); `backend/app/services/menu.py`, `text_recognition.py` (전체); `backend/app/services/agent_cooking.py` (55–139); `backend/app/repositories/catalog.py` (30–74); `backend/app/core/config.py` (grep); `backend/compose.yaml`, `backend/compose.ec2.yaml` (전체); `backend/agent/planning/schemas.py` (1–204); `backend/agent/planning/autogen_models.py` (전체); `backend/agent/planning/autogen.py` (195–274, grep); `backend/agent/planning/nodes.py` (125–184); `backend/agent/planning/enrichment.py` (1–40); `backend/agent/recognition/menu_flow.py` (55–144); `backend/agent/recognition/menu_plan.py` (1–60); `backend/agent/recognition/app_planning.py` (전체); `backend/agent/data/review_candidates/MF-8-v1.json` (1–100); `backend/agent/tests/fixtures/recipes/fixture-prep-a.json`; `backend/openapi.json` (8–79, 3162–3561, 3690–4089, 4367–4503, grep); `backend/tests/test_contract.py` (600–629); `frontend/lib/plan/cooking_plan_api.dart` (380–499); `frontend/lib/prototype/prototype_flow.dart` (24–39, 340–389, 725–849); `frontend/lib/share/menu_recognition_api.dart` (250–314); `frontend/assets/prototype_v7/navigation.js` (1090–1119, 1236–1285, grep).
안 연 것: PR 본문 `audit/prs/` (시간 부족), 금지 목록 전부.

---

## Purpose
결정권자가 12/11 공통 기준을 정하기 전에 (1) 조리 단계 표시 필드, (2) 메뉴 인식 3건 흐름, (3) OpenAPI 정합성을 원문만으로 사실 확인. 판정은 하지 않음.

## Status
세 질문 모두 답함. 일부 항목(실배포 환경변수, 실 DB의 curated label 값, PR 이력)은 unverified.

---

## Q1. 조리 단계 표시 — 짧은 제목 / 상세 설명 / 단계별 재료·분량

**결론.** 기획 v5는 현재 단계마다 "사용할 재료 및 분량"을 보여 달라고 하고(§7.2), D1·D2는 계획 화면에 "설명", 조리 화면에 "짧은 설명"을 요구한다. D4·D5는 단계 필드로 `label`과 `instruction`만 정의하고, **단계별 재료 참조 필드는 어느 명세에도 없다**(근거 없음). 코드에서는 같은 이름 `label`이 위치마다 뜻이 다르다. DB 원본에서는 "단계 N"이라는 자리표시값이고, curated fixture에서는 짧은 제목, 자동 생성(autogen)에서는 `PREP/COOK/WAIT/SAFETY` 같은 코드 enum이다. Backend 세션의 `Task.label`에는 **Agent `instruction` 전체 문장**이 들어간다. Flutter와 prototype은 이 `label`(=instruction) 하나만 표시하고 TTS로 읽는다. 단계별 재료·분량은 별도 필드가 없다. autogen은 `instruction` 끝에 " 사용량: …" 문자열을 붙이고, curated는 `{key}` 템플릿을 치환해 본문에 넣는다. 구조화된 `ingredient_keys`는 autogen 내부 `details`에만 있다. 이 정보를 가장 자연스럽게 만들 수 있는 쪽은 Agent Planning이다(추정 — 분량 환산과 재료 키 매핑을 이미 여기서 한다).

| 구분 | 근거 | 인용 |
|---|---|---|
| v5 | `10_plan/기획_V5…md:346-352` | "현재 조리 단계 / 사용할 재료 및 분량 / 조리 방법 / … / 단계별 시간" |
| D1 | `20_spec/D1…(최종_확정_개발본).md:46` | FR-PLAN-03 "재료·분량·조리 스텝·설명·안내 이미지를 제공한다" |
| D1 | `20_spec/D1…(최종_확정_개발본).md:56` | FR-COOK-01 "현재 수행할 작업의 이미지·짧은 설명·TTS를 제공한다" |
| D2 | `20_spec/D2…md:62` | S06 "재료·분량, 스텝별 이미지·설명" |
| D2 | `20_spec/D2…md:69` | S07 "현재 작업의 이미지·짧은 설명·음성" |
| D4 | `20_spec/D4…md:502` | `recipes.steps`: "step_key, seq, label, instruction, …" (재료 참조 없음) |
| D4 | `20_spec/D4…md:501` | `recipes.ingredients`: "key, name, amount?, … amount_text?" (단계 참조 없음) |
| D5 | `20_spec/D5…md:418-430`, `:740-751` | TaskDraft: "draft_key, recipe_id, step_key, label, instruction, depends_on, …" |
| D3 API | `20_spec/API_-_Contract.md:112` | 상세 타입은 "생성된 OpenAPI가 기준" (task 필드 정의 없음) |
| Agent 스키마 | `code/backend/agent/planning/schemas.py:115-120` | `CookingTask`: `label: str`, `instruction: str` (재료 필드 없음) |
| Agent 재료 | `code/backend/agent/planning/schemas.py:47-53` | `Ingredient`: key, name, amount_text, quantity, unit, scale (`used_by` 없음; Tool에는 `used_by` 있음 `:61`) |
| autogen label | `code/backend/agent/planning/autogen.py:249` | `label=p.action` (PREP/COOK/…) |
| autogen 분량 | `code/backend/agent/planning/autogen.py:245-248` | `instruction=p.instruction+(' 사용량: '+quantity_text …)` |
| autogen 키 | `code/backend/agent/planning/autogen.py:255-256` | `details[...]={… 'ingredient_keys':p.ingredient_keys …}` (CookingTask 밖) |
| autogen label 의미 사용 | `code/backend/agent/planning/autogen.py:415-417` | `'SAFETY_REQUIRED' if task.label=='SAFETY'` |
| LLM 제안 | `code/backend/agent/planning/autogen_models.py:18-19, 44-45` | `ingredient_keys: list[str]`; "Python computes amounts and appends them using ingredient_keys" |
| curated | `code/backend/agent/tests/fixtures/recipes/fixture-prep-a.json:16` | `"label": "테스트 재료 준비", "instruction": "테스트 재료 {item}, …"` |
| curated 치환 | `code/backend/agent/planning/nodes.py:141-151` | `task.instruction = render_instruction(task.instruction, local)` |
| DB 원본 | `code/backend/agent/data/review_candidates/MF-8-v1.json:79-82` | `"label": "단계 1"`, `"instruction": "쇠고기와 채소는 …"` |
| Backend 세션 | `code/backend/app/services/agent_cooking.py:71` | `"label": t["instruction"]` |
| Backend reference | `code/backend/app/workers/jobs.py:136` | `Task(task_id=…, recipe_id=recipe_id, label=instruction)` |
| Backend 공개 Task | `code/backend/app/schemas/contracts.py:73-79` | `Task`: task_id, recipe_id, label, state, extra_s, task_revision |
| Backend 조리 뷰 | `code/backend/app/services/agent_cooking.py:123` | current_actions: `"instruction": row["instruction"]` (label·재료 없음) |
| 미리보기 | `code/backend/agent/recognition/app_planning.py:19-21` | `_task`: task_id, recipe_id, label, instruction, … |
| Flutter | `code/frontend/lib/plan/cooking_plan_api.dart:407, 479` | `typedef CookingTask = ({String id, String label, String state})`; `label: task['label']` |
| Flutter TTS | `code/frontend/lib/prototype/prototype_flow.dart` (grep 1241) | `_speech.speak(politeRecipeInstruction(task.label))` |
| prototype | `code/frontend/assets/prototype_v7/navigation.js:1241-1243` | `label: task.instruction` |
| prototype 재료 | `code/frontend/assets/prototype_v7/navigation.js:1095-1100` | 레시피 전체 `plan.ingredients` 목록만 표시 |

**선택지**
- A. Agent `CookingTask`에 `title`(짧은 제목)과 `ingredients:[{key,name,amount_display}]`를 추가하고 Backend가 그대로 전달한다. 장점: 분량 환산을 하는 곳에서 만든다. 단점: Agent·Backend·Flutter·OpenAPI를 모두 고쳐야 한다.
- B. 기존 `label`을 "짧은 제목"으로 다시 정의하고 `instruction`을 상세 설명으로 쓴다. 장점: 필드가 늘지 않는다. 단점: autogen `label`을 enum으로 쓰는 로직(`autogen.py:415`)과 세션 `Task.label`=instruction 관행이 깨진다. API 계약 호환성 규칙(`API_-_Contract.md:73` "기존 필드의 의미·타입 변경은 금지")에도 걸린다.
- C. 현행 유지: 분량은 instruction 본문에 문자열로 둔다. 장점: 변경이 없다. 단점: v5 §7.2의 "사용할 재료 및 분량" 분리 표시와 D1 "짧은 설명"을 구조적으로 충족하지 못한다. curated와 autogen의 표시 결과도 달라진다.
- D. Flutter가 instruction을 잘라 제목을 만든다. 장점: 서버를 바꾸지 않는다. 단점: 휴리스틱이고, 단계별 재료는 여전히 없다.

**확인 못 한 것:** 실제 운영 DB의 curated 레시피 `label` 값(짧은 제목인지 "단계 N"인지), Flutter 네이티브 화면 전체(meal_preferences_page 일부만 grep), 단계 이미지 필드.

---

## Q2. 메뉴 인식 3건 (메뉴명 / 자연어 메뉴 지정 / 완성 음식 사진)

**결론.** `run_menu_request`는 **앱(Backend `app/`) 경로 어디에서도 호출되지 않는다.** 호출하는 곳은 Streamlit playground, 평가 스크립트, 테스트뿐이다. 세 흐름은 현재 다음과 같다.
- ① 메뉴명: Flutter `searchMenu`가 문장이 아니라고 판단하면 `GET /v1/catalog/recipes?q=`를 부른다. 이 API는 SQL `strpos` **부분 일치**라 "같은 메뉴" 정책을 우회한다.
- ② 자연어: `POST /v1/recognitions/text` → `run_menu_recognition_detailed(TEXT)`. 응답에 `decision`·`menu`가 없다. `TEXT_RECOGNITION_ENABLED`가 꺼져 있으면 503이 나고, 앱은 null을 받아 카탈로그 부분 일치 검색으로 돌아간다.
- ③ 음식 사진: Celery `recognize_dish`가 Vision으로 `dish_name`만 돌려준다. 앱은 이 이름을 `_dishSeparator`로 나눠 카탈로그 부분 일치로 조회한다.

외부 웹 검색(Tavily)이 앱에서 일어나는 경로는 **`POST /v1/menu-plans`(Celery `menu_plan`)뿐**이다. 조건은 `AGENT_MENU_PLANNING=1`, DB 제목·별칭 일치 없음, `allow_external=True`(요청 필드 기본값 True, Flutter는 보내지 않음), `TAVILY_API_KEY` 존재다. 앱 상세 Planning의 `live_runtime`은 `collect_evidence=False`라 web=None이다. 이와 별개로 YouTube 참고 영상 검색(`/v1/reference-video`)과 링크 분석(Gemini)도 외부 호출이다. 다만 레시피 웹 검색은 아니다.

명세 쪽 요구는 이렇다. v5는 DB에 없으면 외부 레시피를 검색하고 동일성을 확인하라고 한다. D5는 정확명·별칭을 먼저 보고, 확정이 안 되면 벡터 검색을 쓰라고 한다(웹 언급 없음). D1 FR-IN-10은 검증 레시피가 없으면 계획을 만들지 말고 지원 메뉴를 제안하라고 한다. 연동 계약서는 세 입력에 `run_menu_request(..., allow_external=False)`를 쓰고 웹 검색은 `/v1/menu-plans`에서만 하라고 하며, 세 건 모두 "협의·필수"로 표시한다.

**기능 플래그(dev compose = `compose.ec2.yaml`):** `TEXT_RECOGNITION_ENABLED`, `AGENT_MENU_PLANNING`, `VIDEO_LINK_RECOGNITION_ENABLED`, `TAVILY_API_KEY`는 **없다**(= 꺼짐). `RECOGNITION_VISION_PROVIDER: openai`는 있어 `INGREDIENT_RECOGNITION_ENABLED`가 참이 되고 dish_photo 경로가 켜진다. `DETAILED_PLANNING_ENABLED`와 `AGENT_COOKING_ENABLED`는 "1"이다. 실제 배포 호스트의 `.env`·환경 주입은 unverified다(열람 금지).

| 구분 | 근거 | 인용 |
|---|---|---|
| v5 | `10_plan/기획_V5…md:221-229` | "2. DB 정확 일치 및 등록 별칭 검색 … 4. DB에 없는 요리라면 외부 레시피 검색 5. 출처와 메뉴 동일성 확인 … 벡터 유사도가 높다는 이유만으로 다른 요리를 동일 메뉴로 처리하지 않는다" |
| v5 | `10_plan/기획_V5…md:171-173` | 완성 음식 사진: "요리명을 식별하고 해당 요리의 레시피를 검색 … 불확실하면 확인" |
| D1 | `20_spec/D1…(최종_확정_개발본).md:28, 30, 36` | FR-IN-02 사진 후보·확인 / FR-IN-04 "텍스트로 입력한 메뉴를 지원 메뉴와 매칭" / FR-IN-10 "검증 레시피가 없는 메뉴는 자동 조리 계획을 생성하지 않고 지원 메뉴를 제안" |
| D5 | `20_spec/D5…md:17, 218, 285, 324-329` | "정확명·별칭 우선 → 미확정 시 벡터 후보 비교"; "벡터 유사도는 … 순위를 정하는 데 사용" |
| D2 | `20_spec/D2…md:59` | S03: `API-10` 메뉴 검색, `API-20 → API-04` 사진 인식 |
| 계약서 원칙 | `code/docs/evidence/recognition/final/recognition-integration-contract.md:17-26` | "같은 메뉴는 제목 일치나 등록 별칭인 경우만"; "웹 검색은 … `/v1/menu-plans`에서만 … `allow_external=False`" |
| 계약서 표 | 같은 파일 `:38-40` | 메뉴명·자연어·음식 사진 모두 "협의 / 필수" |
| 계약서 플래그 | 같은 파일 `:57, 85, 110` | "`TEXT_RECOGNITION_ENABLED`. dev compose에 없음"; "`AGENT_MENU_PLANNING=1`, `TAVILY_API_KEY`가 필요 (저장소 compose에 없음)" |
| 호출 위치 | `code/backend/playground/recognition_panel.py:121`, `scripts/evaluate_menu_fallback.py:96`, `agent/tests/test_menu_flow.py` | `run_menu_request(...)` — `app/`에는 호출 없음(grep) |
| 기본값 | `code/backend/agent/recognition/menu_flow.py:60` | `def run_menu_request(data, *, allow_external=True, …)` |
| 판정 | `code/backend/agent/recognition/menu_flow.py:93-99, 132-137` | DB_MATCH / NO_FALLBACK(EXTERNAL_SEARCH_DISABLED) / WEB_FALLBACK |
| 동일 메뉴 | `code/backend/agent/recognition/menu_plan.py:14-17` | `title_order(row, menu)[0] <= 1` |
| 웹 실행 | `code/backend/agent/recognition/menu_plan.py:37-40` | `if not allow_external: … NOT_FOUND` / `find_external_recipe(menu, …)` |
| 메뉴명 API | `code/backend/app/repositories/catalog.py:63-65` | `strpos(regexp_replace(lower(r.title), …), %(key)s) > 0` (부분 일치) |
| Flutter 분기 | `code/frontend/lib/prototype/prototype_flow.dart:35-36, 350-367` | `isMenuSentence` → `recognizeText`, 아니면 `getCatalogRecipes(query)` |
| Flutter 503 | `code/frontend/lib/share/menu_recognition_api.dart:294` | `if (response.statusCode == 503) return null;` |
| 자연어 API | `code/backend/app/services/text_recognition.py:23, 57` | `demand(config.TEXT_RECOGNITION_ENABLED, …503)`; `run_menu_recognition_detailed({"kind":"TEXT",…})` |
| 자연어 응답 | `code/backend/app/schemas/contracts.py:119-124` | `TextRecognitionResult`: status, items, issues, message, safety_notice (decision·menu 없음) |
| 음식 사진 | `code/backend/app/workers/jobs.py:62-83, 182` | `observe_dish(...)` → `MenuResult(recipe_ids=[], dish_name=…)`; `dish_photo and config.INGREDIENT_RECOGNITION_ENABLED` |
| 앱 분리 조회 | `code/frontend/lib/prototype/prototype_flow.dart:26, 815-849` | `_dishSeparator`; `api.getCatalogRecipes(label)` |
| MenuResult 주석 | `code/backend/app/schemas/contracts.py:135-137` | "Shared video link only …: candidates, lookup_basis" |
| menu-plans | `code/backend/app/api/main.py:619-624`; `app/services/menu.py:82`; `app/workers/jobs.py:112` | `AGENT_MENU_PLANNING` 검사 |
| allow_external 노출 | `code/backend/app/schemas/contracts.py:384-387`; `agent/recognition/app_planning.py:16, 55` | `allow_external: bool = True` (클라이언트가 지정 가능) |
| Flutter 요청 | `code/frontend/lib/share/menu_recognition_api.dart:312` | `jsonEncode({'menu': menu, 'servings': servings})` |
| Planning 웹 없음 | `code/backend/agent/planning/enrichment.py:6-9`; `app/services/detailed_planning.py:42` | `web=TavilyProvider() if collect_evidence else None`; `live_runtime(limits)` |
| 플래그 정의 | `code/backend/app/core/config.py:9, 12, 19, 21` | 각 플래그 env 판정 |
| dev compose | `code/backend/compose.ec2.yaml:27-37` | `RECOGNITION_VISION_PROVIDER: openai`, `DETAILED_PLANNING_ENABLED: "1"`, `AGENT_COOKING_ENABLED: "1"` (위 4개 없음) |

**선택지**
- A. 계약서 안 1: `/v1/recognitions/text` 내부를 `run_menu_request(TEXT, allow_external=False)`로 바꾸고 `decision`·`menu`를 추가한다. 메뉴명도 이 API를 쓴다. 장점: 같은 메뉴 정책이 하나로 모인다. 단점: 응답 계약이 바뀌고, 플래그가 꺼진 환경을 위한 대체 경로를 정해야 한다.
- B. 계약서 안 2: 새 동기 API를 만든다. 장점: 기존 응답을 그대로 둔다. 단점: API가 하나 더 늘고 OpenAPI·명세도 갱신해야 한다.
- C. 음식 사진 `recognize_dish` 안에서 `run_menu_request(DISH_PHOTO, allow_external=False)`를 부르고 `MenuResult.candidates/lookup_basis`의 의미를 넓힌다. 장점: 앱의 이름 분리 휴리스틱을 없앤다. 단점: "링크 전용" 필드의 의미가 바뀐다.
- D. 현행 유지와 카탈로그 부분 일치 개선만. 장점: 변경이 작다. 단점: v5 "동일 메뉴" 원칙(:229)과 계속 어긋난다.
- E(웹). `MenuPlanRequest.allow_external`을 서버 고정으로 둘지, 요청 필드로 남길지 정한다. 장점: 외부 호출 비용과 범위를 서버가 통제한다. 단점: 테스트 편의가 줄어든다.

**확인 못 한 것:** 실 배포 환경변수(.env 금지), `find_external_recipe`의 runtime 기본 생성 세부, `navigation.js` `askName()` 실제 동작, PR 이력.

---

## Q3. `code/backend/openapi.json` vs 실제 라우터·스키마

**결론.** 커밋된 `openapi.json`은 현재 `main.py`·`contracts.py`보다 **오래된 생성본이다**. 경로 7개가 없고, 공개 스키마 여러 개에 필드가 빠져 있다. 커밋 파일과 실제 생성본을 비교하는 테스트는 없다. `test_contract.py`는 실행 중 `/openapi.json`의 일부만 검사한다. 지금 다시 생성하면 다음 문제가 생긴다(추정 포함).
- D-001로 제거하기로 한 `measurement`(FOOD_THERMOMETER) 필드가 공개 계약에 새로 실린다.
- `cooking`·`planning_result`·`tasks: list[dict]` 같은 느슨한 타입이 그대로 노출된다. 그래서 Q1의 단계 필드는 문서화되지 않는다.
- "협의" 상태인 API(`/v1/recognitions/text`, `/v1/recommendations`)와 `allow_external`이 확정 계약처럼 보이게 된다.
- `response_model`이 없는 라우트는 응답 스키마가 비어 나온다.
- `Job.result`가 8개 모델의 anyOf가 되고, 그중 일부는 `extra=allow`라 클라이언트가 결과를 판별하기 어려워진다.

| 차이 | openapi.json 근거 | 코드 근거 |
|---|---|---|
| 경로 누락 `/v1/sessions/{id}/questions` | grep 결과 없음 | `app/api/main.py:279` |
| 경로 누락 `/v1/sessions/{id}/voice-intent` | 없음 | `main.py:286` |
| 경로 누락 `/v1/guest-tokens` | 없음 | `main.py:423` |
| 경로 누락 `/v1/recognitions/text` | 없음 | `main.py:524` |
| 경로 누락 `POST /v1/recommendations` | 없음 | `main.py:529` |
| 경로 누락 `GET /v1/recommendations/{set_id}` | 없음 | `main.py:534` |
| 경로 누락 `/v1/menu-plans` | 없음 | `main.py:619` |
| `POST /v1/sessions` 요청 모델 | `openapi.json:76` `$ref CreateSession` | `main.py:255` `SessionCreateRequest` (auto_generate, base_servings) |
| CreateSession `guide_mode` 없음 | `openapi.json:3505-3545` | `contracts.py:41` |
| Session 필드 5개 없음 | `openapi.json:4368-4443` | `contracts.py:92-96` guide_mode, recipe_title, planning_result, cooking_engine, cooking |
| Complete 이벤트 필드 없음 | `openapi.json:3366-3401` (confirm_unmet까지) | `contracts.py:295-296` `safety_confirmed`, `measurement` |
| MenuResult 필드 5개 없음 | `openapi.json:3940-3979` | `contracts.py:133-138` dish_name, retake, candidates, lookup_basis, notice |
| Job.type enum `menu_plan` 없음 | `openapi.json:3739-3746` | `contracts.py:477` |
| Job.result 모델 4개 없음 | `openapi.json:3770-3788` (PlanOutput, PlanningPreview, PhotoOutput, MenuResult) | `contracts.py:480-483` ReferencePlanOutput, DetailedPlanResult, IngredientRecognitionOutput, MenuPlanPreview 추가 |
| 커밋 파일 비교 테스트 없음 | — | `backend/tests/test_contract.py:609-613` (실행 생성본 일부만 확인); 생성 스크립트 grep 결과 없음 |
| 명세는 OpenAPI를 기준으로 지정 | `20_spec/API_-_Contract.md:112, 159` | "나머지는 생성된 OpenAPI가 기준"; "라우트에 request/response model … 연결한 뒤 `/openapi.json`을 생성" |
| 재생성 시 D-001 충돌 | — | `contracts.py:285-288, 296` `SafetyMeasurement … FOOD_THERMOMETER` |
| 재생성 시 느슨한 타입 | — | `contracts.py:89, 94, 96, 399, 407` `list[dict]`/`dict`; `:362, 392` `extra="allow"` |
| response_model 없는 라우트 | — | `main.py:461, 497, 505, 423` |

**선택지**
- A. 지금 그대로 다시 생성해 커밋한다. 장점: 실제 코드와 즉시 맞는다. 단점: D-001에 반하는 `measurement`와 협의 중인 필드가 계약처럼 공개된다.
- B. 먼저 결정(D-001 반영으로 `measurement` 제거, Q1 단계 필드, Q2 응답 필드)을 코드에 반영한 뒤 생성한다. 그리고 커밋 파일과 생성본이 같은지 검사하는 테스트를 추가한다. 장점: 계약과 코드가 일치한다. 단점: 생성이 늦어진다.
- C. 생성은 하되 협의 중인 경로를 `include_in_schema=False`나 태그로 구분한다. 장점: 확정과 협의가 구분된다. 단점: 관리할 표시가 늘어난다.

**확인 못 한 것:** 실제 재생성 실행 결과(코드 실행 금지). 생성에 필요한 import·환경 조건. `openapi.json` 전 구간 줄 단위 비교(주요 스키마만 봄). 명세 API ID(예: API-25 `/utterances`)와 코드 경로의 전체 대응표.

---

## Decisions and why
- 판정은 하지 않음(계약). `.env`·private·handoffs 등 금지 경로는 열지 않음.
- dev compose는 `compose.ec2.yaml`로 봄(`APP_ENV: dev`, `compose.ec2.yaml:28`).

## Verification
- 위 표의 줄 번호는 모두 직접 열거나 grep으로 확인함.
- "추정" 표시: Q1의 "Agent가 생산하는 게 자연스럽다", Q3의 재생성 결과 형태.

## Unfinished
- PR 본문(`audit/prs/`) 미확인
- 실 DB의 curated label 값
- 실배포 환경변수
- openapi 전체 줄 단위 diff

## Next
- 결정권자: Q1의 선택지 A/B/C, Q2의 선택지 A/B와 C, E(allow_external), Q3 생성 시점(B 권장 여부는 결정 사항).
- 결정 후 OpenAPI를 재생성하고, 커밋 파일과 생성본을 비교하는 테스트를 추가한다.
