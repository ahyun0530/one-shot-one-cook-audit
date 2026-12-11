# AGENTS.md — 원샷원쿡 공통 개발 기준 저장소

이 저장소는 원샷원쿡 팀의 **공통 개발 기준(최종 개발 명세)**을 둔다. 코드는 [`one-shot-one-cook`](https://github.com/lg-ax-practial-project/one-shot-one-cook)에 있고, 여기서는 고치지 않는다. 이 파일은 팀원이 쓰는 AI 에이전트가 먼저 읽는 지침이다.

- **Codex(GPT)**: 저장소 루트의 이 `AGENTS.md`를 자동으로 읽는다.
- **Claude Code**: `CLAUDE.md`가 이 파일을 불러온다(`@AGENTS.md`).
- 그 밖의 도구(ChatGPT·Claude 웹 등)를 쓰면 작업 전에 이 파일과 자기 파트 문서를 대화에 붙여 넣는다.

## 1. 먼저 할 일: 내 사용자의 파트 찾기

1. 사용자의 GitHub 계정을 확인한다. `gh api user --jq .login`이 되면 그 값을 쓰고, 네트워크가 막힌 환경(예: Codex 샌드박스)이거나 `gh`가 없으면 **사용자에게 직접 묻는다**. 이메일·`git config`의 이름으로 추측하지 않는다.
2. 아래 표에서 파트 문서를 찾아 **그 문서를 기준으로** 일한다. 다른 파트 문서는 영역 간 경계를 확인할 때만 읽는다.

| GitHub 계정 | 이름 | 파트 문서 |
|---|---|---|
| `HBy-cloud` | 한부용 | [standard/parts/infra-cooking.md](standard/parts/infra-cooking.md) (총괄·결정권자) |
| `Ahnjiseong` | 안지성 | [standard/parts/agent.md](standard/parts/agent.md) |
| `alsdldhkdwk3-commits` | 김민 | [standard/parts/backend.md](standard/parts/backend.md) |
| `ahyun0530` | 김아현 | [standard/parts/frontend.md](standard/parts/frontend.md) |
| `j-wonee` | 김주원 | [standard/parts/data-servings.md](standard/parts/data-servings.md) |

표에 없는 계정이면 작업하지 말고 사용자에게 한부용에게 확인하라고 안내한다.

파트 문서의 "12/11 내가 할 일" 절(WIP 브랜치 → 코드 실행 확인 → 결정 의견 → 제출)을 사용자와 순서대로 진행한다. 실행 결과는 표에 적고, 의견 칸(`> **내 의견**`)은 **사용자의 판단을 받아 적는다**. 에이전트가 의견을 대신 정하지 않는다.

## 1-1. 코드와 맞출 때

- 이 저장소의 `code/`는 기준 커밋(00583c3)을 가리키는 서브모듈이다. 사용자의 실제 작업 코드는 사용자가 따로 clone한 `one-shot-one-cook` 저장소다. 두 저장소의 경로를 사용자에게 확인하고, 코드는 그쪽에서 읽고 고친다.
- 파트 문서의 "코드 작업 목록"이 비어 있으면(결정 대기) 코드를 바꾸지 말고 무엇이 결정 대기인지 사용자에게 알린다.
- 커밋·push·PR은 사용자가 요청할 때만 한다.

## 1-2. 다른 저장소로 옮겨 갔을 때 지침 우선순위

코드를 보러 `one-shot-one-cook` 저장소(또는 다른 경로)로 옮겨 가면 그곳에도 지침(`AGENTS.md`, `CLAUDE.md`, `.cursorrules` 등)이나 사용자 개인 지침이 있을 수 있다.

1. **그 저장소의 지침을 읽고 따른다.** 코드 스타일, 테스트 방법, 브랜치·커밋 규칙은 그쪽이 정한다.
2. **이 파일의 다음 규칙은 어디서나 계속 지킨다**: 결정 대기 쟁점을 임의로 코드에 반영하지 않기(2절), 안전 기준을 결정표 없이 바꾸지 않기·비밀값 금지(4절), handoff 작성(1-3절).
3. 두 지침이 충돌하면 **멈추고 사용자에게 묻는다.** 무엇을 따랐는지 handoff "따른 지침"에 적는다.
4. 작업 경로가 바뀌어도 결과 기록(파트 문서 표·의견, handoff)은 **이 audit 저장소에** 남긴다.

## 1-3. handoff 작성

작업 단위가 끝날 때, 중단할 때, 한도·오류로 멈출 때 [`handoffs/README.md`](handoffs/README.md) 형식으로 `handoffs/YYYY-MM-DD/HHMM-<GitHub 계정>-<주제>.md`를 쓴다. 다음 사람이 이 파일만 읽고 이어갈 수 있게 쓴다. 사용자가 정한 것과 에이전트가 한 것을 구분한다. 같은 PR에 함께 올린다.

## 2. 기준의 위계

1. 기획서 v5 (`sources/10_plan/기획_V5_원샷원쿡_(최종본).md`)
2. **결정표** [`audit/decisions.md`](audit/decisions.md) — 여기에 기록된 결정만 기준이다
3. 공통 명세 `standard/` (파트 문서 포함)
4. 이전 명세 D1~D6 (`sources/20_spec/`) — 참고용. 위와 충돌하면 위를 따른다

Notion 명세, 폼보드, 개인 메모는 기준이 아니다. 결정되지 않은 쟁점은 [`audit/findings.md`](audit/findings.md)에서 "결정 대기"로 본다. 결정 대기 쟁점을 에이전트가 임의로 정해 코드에 반영하지 않는다.

## 3. 명세를 바꿀 때

- `main`에 직접 push하지 않는다. 브랜치(`spec/<파트>-<주제>`)를 만들고 PR을 연다. 한부용이 승인해야 merge한다.
- 내 파트 문서만 고친다. 다른 파트나 공통 문서에 영향이 있으면 PR 본문 "영향받는 파트"에 적고 고치지 않는다.
- 결정이 필요한 변경은 관련 `G` 번호를 적는다. 승인되면 한부용이 `audit/decisions.md`에 기록한다.
- 코드 수정은 `one-shot-one-cook` 저장소에서 자기 파트 작업 목록에 따라 한다.

## 4. 금지

- `private/`(Git 제외 폴더), `.env*`, API 키, 계정 번호, 서버 IP, `*.tfvars`, `*.tfstate`를 읽거나 문서·PR에 넣지 않는다.
- 안전 관련 기준(중심온도, 안전 최소 시간, 안전 확인, 보류)은 결정표 없이 바꾸지 않는다.
