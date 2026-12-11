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

## 1-1. 코드와 맞출 때

- 이 저장소의 `code/`는 기준 커밋(00583c3)을 가리키는 서브모듈이다. 사용자의 실제 작업 코드는 사용자가 따로 clone한 `one-shot-one-cook` 저장소다. 두 저장소의 경로를 사용자에게 확인하고, 코드는 그쪽에서 읽고 고친다.
- 파트 문서의 "코드 작업 목록"이 비어 있으면(결정 대기) 코드를 바꾸지 말고 무엇이 결정 대기인지 사용자에게 알린다.
- 커밋·push·PR은 사용자가 요청할 때만 한다.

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
