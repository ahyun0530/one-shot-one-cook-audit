# 브랜치 규칙 확정: main은 한부용, 팀원은 브랜치·PR

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 19:40
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- 1930 handoff의 "모두 main 직접 push"를 되돌렸다. 팀원은 `spec/<파트>-<주제>` 브랜치로 PR을 열고 한부용이 검토·머지한다. 한부용은 main에 바로 push한다. git이 어려운 팀원은 단톡으로 보내면 한부용이 기록한다.
- 바꾼 곳: AGENTS.md(1-4 예시, 3절), README, handoffs/README, 파트 문서 4개(agent·backend·data-servings·frontend). infra-cooking.md는 한부용 문서라 main 직접 push 그대로 둔다.

## 사용자가 정한 것 (의견·선택)
- main은 한부용만, 팀원은 브랜치, 한부용이 검토·머지(한부용).
- GitHub 보호 규칙은 바꾸지 않는다. 지금 설정(PR 필수·승인 1·CODEOWNERS @HBy-cloud·관리자 예외)이 이미 이 방식이다.

## 바꾼 파일
- AGENTS.md, README.md, handoffs/README.md, standard/parts/{agent,backend,data-servings,frontend}.md

## 따른 지침
- audit AGENTS.md

## 남은 일·막힌 것
- CODEOWNERS는 각 파트 문서에 담당 팀원도 승인자로 넣어 두었다. 그래서 해당 팀원의 승인으로도 머지 요건이 채워진다. 한부용만 승인하게 하려면 CODEOWNERS에서 팀원을 빼야 한다(미결정).

## 다음에 할 일
1. 이 변경을 main에 바로 push한다.
