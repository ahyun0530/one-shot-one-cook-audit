# one-shot-one-cook-audit

> **AI 도구를 쓴다면 먼저**: Claude Code·Codex·Cursor·Copilot·Gemini는 이 저장소 폴더를 열면 `AGENTS.md`를 읽습니다. **ChatGPT·Claude·Gemini 웹 채팅**은 대화(또는 프로젝트 지침) 첫머리에 아래 두 링크를 주고 "먼저 읽고 따르라"고 하세요: `https://raw.githubusercontent.com/lg-ax-practial-project/one-shot-one-cook-audit/main/AGENTS.md` 와 자기 파트 문서(예: `https://raw.githubusercontent.com/lg-ax-practial-project/one-shot-one-cook-audit/main/standard/parts/frontend.md`). 웹 채팅은 파일을 고치거나 커밋할 수 없으므로 결과는 GitHub 웹에서 직접 붙여 넣습니다. 링크를 못 여는 도구면 파일을 업로드하세요. 확인: "이 저장소 규칙 요약해 줘"에 파트 표와 "커밋은 사용자가 한다"가 나오면 읽고 있는 것입니다.

원샷원쿡 개발 정합성 전수조사 작업 공간입니다. 팀 개발 명세(Notion D1~D6)와 모노레포 코드가 서로 어긋나 개발이 멈춘 상황에서, **팀이 다시 함께 개발할 수 있는 공통 개발 기준**을 만드는 것이 목적입니다.

- 기준 코드: [`one-shot-one-cook`](https://github.com/lg-ax-practial-project/one-shot-one-cook) `main` `00583c3`(#144). `code/` 서브모듈로 고정합니다.
- 이 저장소에서는 코드를 고치지 않습니다. 코드는 결정된 기준에 따라 각 영역 담당자가 `one-shot-one-cook`에서 고칩니다.
- 결정권자: 한부용

## 구조

| 경로 | 내용 |
|---|---|
| [`audit/정합성_전수조사_작업명세.md`](audit/정합성_전수조사_작업명세.md) | 조사 방법, 판정 기준, 차단 건, 일정 |
| [`audit/decisions.md`](audit/decisions.md) | 결정표(결정된 것만 기준이 됩니다) |
| [`audit/findings.md`](audit/findings.md) | 통합 목록: 쟁점 G1~G19와 결정 순서 |
| [`audit/assignments.md`](audit/assignments.md) | 쟁점별 담당자와 답할 것 |
| `audit/reports/` | 트랙 보고서 6개와 교차 검증 2개 |
| [`audit/prep-notes.md`](audit/prep-notes.md) | 사전 작업 결과와 먼저 보이는 차이 |
| `audit/id-index.csv`, [`audit/id-index-summary.md`](audit/id-index-summary.md) | 명세↔코드 키 색인(API 경로, 코드 문자열, DB 테이블) |
| `audit/prs/`, `audit/prs.tsv` | PR 141건 본문·파일 목록 |
| [`sources/`](sources/README.md) | 기획서·명세(D1~D6)·팀 전달 자료 정리본과 판 표 |
| [`AGENTS.md`](AGENTS.md) | 팀원 AI 에이전트 지침: 계정별 파트 문서 안내 |
| [`standard/`](standard/README.md) | 공통 개발 기준과 파트별 명세(`parts/`) |
| [`handoffs/`](handoffs/README.md) | 팀원 에이전트 작업 기록(형식 고정) |
| Issues | 결정 요청·전달 사항(템플릿 2종, 사용자 승인 후 게시) |
| `code/` | 기준 코드(서브모듈, 00583c3) |
| `private/` | 로컬 전용(Git 제외) |

## 현재 결정

- D-001 중심온도 측정 제거
- D-002 대신 기존 사용자 안전 확인(`SAFETY_CONFIRMATION`) + 안전 최소 시간 유지

자세한 내용과 담당자별 작업은 [결정표](audit/decisions.md)를 보세요.

## 작업 방식

1. `git clone` 후 자기 파트 문서(`standard/parts/`)를 기준으로 코드를 맞춘다. 갱신은 `git pull`.
2. 명세를 바꿀 때는 `main`에 직접 push하지 않고 브랜치(`spec/<파트>-<주제>`)를 만들어 PR을 연다.
3. 한부용이 검토·승인 후 merge한다. 결정 사항은 `audit/decisions.md`에 기록된다.
