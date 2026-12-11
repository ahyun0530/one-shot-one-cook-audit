**VERDICT: PARTIAL**

Most of the integrated report checks out. Before it goes to 안지성, it needs 6 corrections, a small wording tweak in §1, and 5 important facts added from the worker reports. I didn't change `LG-mapping.md`; I only wrote the handoff file.

## 1. Claims checked (sections 1–5)

**Confirmed:**
- §1 rows 9–13, 16 and 17. Evidence: `validator.py:74-82`, `engine.py:108-109,124-128`, `planning/graph.py:37-50`.
- §2 "구조" paragraph and the LG:10 statement.
- §4 for the Recognition and Cooking diagrams: I viewed the PNGs, and the paths the report says are missing really are missing.
- §5 G5, G7 and G16 (G16 apart from finding 4's wording).

**Corrections:**

1. **[중간] Wrong line in §3.** The "측정" mermaid line is **LG:33**, not LG:34 (confirmed by grep; sol and hydrogen also say 33).
   - Suggested fix: change "LG:34·195…" to "**LG:33**·195·208·212·236·257·271·283·293". With that, the D-001 line list is complete; LG:112 "측정값" means popularity and is correctly excluded.

2. **[중간] §1 row 14 says "(+버전)", which is wrong.** `CreateSession` and `SessionCreateRequest` have no `recipe_version` field (`contracts.py:36-62`). The version-pinned `SelectedMenuInput` is used only by playground and scripts (sonnet §3.3).
   - Suggested fix: "앱 세션 입력은 `recipe_ids`뿐이며 버전·외부 원문·출처 필드는 없다."

3. **[중간] §2 and §4 overstate preference-based recommendation as "미구현".**
   - Structured `RECOMMEND` with no ingredients still goes to search when `semantic_query` is set or popularity is on (`recommendation_nodes.py:39-46`).
   - Only natural-language TEXT recommendation ends with `RECOMMENDATION_DETAILS_REQUIRED` (`nodes.py:117-118`).
   - LG:113 itself already says "구현 범위는 확인 대상".
   - Suggested fix: "취향 단독 추천은 구조화 `RECOMMEND` API에서 `semantic_query`가 있거나 인기도가 켜진 경우에만 동작하고, 자연어 TEXT 추천 요청은 추가 정보 요청으로 끝난다."

4. **[중간] §2 calls `auto_generate` "설계와 반대로 동작", which is too strong.** `auto_generate` is an opt-in flag (`contracts.py:59`, default False, requires detailed mode). When it is on, curated data is not read (`nodes.py:43`, `enrichment.py:13-15`).
   - Suggested fix: "`auto_generate=true` 요청이면 검수 데이터를 읽지 않고 생성 경로를 우선한다(LG:138의 '검수 데이터 우선'과 우선순위가 다름)."

5. **[중간] §5 G3 implies the start event for appliance tasks has to be newly defined.** It already exists: `appliance_started` (user confirmation) sets `started_at` (`engine.py:138-145`). The real gap is that the Backend's agent session accepts only `task_completed` (`sessions.py:196-197`).
   - Suggested fix: "가전 작업의 기산은 `appliance_started`(사용자 확인)이나, 앱 경로는 이 이벤트를 받지 않는다."

6. **[중간] §2 calls "불명확 메뉴 → 사용자 확인" 미구현, which over-reads a node LG calls logical.** Per sol and sonnet (not checked by me), an unclear dish returns `next_action=search_by_name`, which redirects the user to type the menu name in a new API call.
   - Suggested fix: "확인 노드는 없고, 앱이 메뉴명 직접 입력으로 유도한다(API 재호출)."

A minor wording tweak in §1 ([낮음]): it summarizes Backend voice classification as "next_step 분류만". According to the worker reports, it actually classifies `next_step`, `cooking_question` and `no_action`. Suggested fix: "Backend 음성 분류(next_step·cooking_question·no_action)는 완료로 이어지지 않는다."

## 2. Important facts missing from the integrated report

- **A. [높음] Appliance tasks can't run in the app at all.**
  - The Backend agent session accepts only `task_completed` (`sessions.py:196-197`), so approval and appliance events never reach the Agent.
  - So an appliance task can't be started whether or not the user approves (`engine.py:108-109`, `:265`). Sonnet marked this as a static inference; whether such data actually exists is unverified.
  - The G10 framing ("미승인 시 수동 불가") is narrower than the real gap.

- **B. [높음] The photo branch isn't reachable in the app.** The agent cooking session rejects photos with `PHOTO_CHECK_UNAVAILABLE` (`sessions.py:140-141`).
  - This undercuts LG:56 and LG:190-200, and the photo-related D-001 wording.

- **C. [높음] The "server minimum time" check doesn't bite for auto-generated plans.**
  - D-002 keeps the server safety minimum-time check, but for auto-generated plans `min_elapsed_sec` is forced to 0 (`autogen.py:415`; `validator.py:85` rejects anything else).
  - If LG:208 is rewritten to say "사용자 안전 확인 + 서버 안전 최소 시간", it will describe a check that has no effect today.

- **D. [중간] The reference video isn't attached to Planning or Cooking.** It is a separate `GET /v1/reference-video`, which contradicts LG:50/163/169.

- **E. [중간] `replan` can't fix missing base servings.**
  - `replan` takes only servings and preferences (`sessions.py:106-123`).
  - `base_servings` can be given only when creating a new session with `auto_generate` (`contracts.py:62-69`).
  - So the redesign of LG:150-151 has no path to supply base servings afterwards.

- **(낮음) Smaller items:**
  - The Backend starts one task at a time, while LG:173 describes parallel steps.
  - Recommendation sort order puts role trust and core-match count before popularity (LG:112).
  - LG:236 says bad photos always go to retake, but after the retry limit the code asks the user instead (`ASK_USER`).

## 3. Risk of misunderstanding for 안지성

Findings 3, 4 and 6 judge as "미구현/반대" things LG explicitly calls logical nodes or marks as "확인 대상". Fixing them as suggested will reduce pushback.

## REVIEW
VERDICT: PARTIAL
CRITERIA:
- 1. First line gives the verdict: met (PARTIAL).
- 2. Wrong or exaggerated claims in sections 1–5 pointed out with code and LG evidence: met. LG:33 (grep), `contracts.py:36-62`, `recommendation_nodes.py:39-46`, `nodes.py:117-118`, `nodes.py:43`, `engine.py:138-145`, `sessions.py:196-197`. Finding 6 and the voice-classifier wording rely on the worker reports.
- 3. Important facts missing from the integrated report listed: met (A–E plus minor items).
- 4. Severity and a suggested sentence for each finding: met.

FINDINGS:
1. [중간] §1 row 14 "(+버전)" is wrong.
2. [중간] §3 cites LG:34 instead of LG:33.
3. [중간] Preference-based recommendation is overstated as unimplemented.
4. [중간] `auto_generate` "반대" is too strong.
5. [중간] G3 start-event wording is misleading.
6. [중간] Unclear-menu confirmation called unimplemented (unverified by me).
7. [낮음] §1 voice-intent summary is incomplete.
8. Omissions A, B, C [높음] and D, E [중간].

## RESULT
STATUS: success
CHANGED_FILES: handoffs/2026-12-11/0949-claude-audit-lg-r2-opus.md
VERIFICATION: Read LG v1.1 in full, LG-mapping.md and all three worker reports. Read code directly: `engine.py`, planning `validator`/`enrichment`/`nodes`/`graph`, recognition `nodes` and `recommendation_nodes`, `contracts.py`, `sessions.py`. Checked `decisions.md` D-001/D-002 and searched code for `min_elapsed_sec` and LG for 측정 wording. Viewed the Cooking and Recognition PNGs. Not checked: PlanningGraph.png, `workers/jobs.py`, `cooking_voice.py`, Flutter. No code was run.
RISKS: Finding 6 and the voice-classifier wording rely on two worker reports, not my own reading. Omission A rests on sonnet's static inference, and whether such data actually exists is unverified.
NEXT: Main fixes findings 1–7 in LG-mapping.md and adds omissions A–E, then sends it to 안지성. Raise C (min time is 0 for auto-generated plans) separately with the D-002 owner.