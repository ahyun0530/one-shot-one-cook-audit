# PR 절차 완화: main 직접 push

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 19:30
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- AGENTS.md(1-4 예시, 1-5, 3절), README, handoffs/README, 파트 문서 5개의 제출 절차를 "main에 바로 커밋·push, PR 불필요(선택), git이 어려우면 단톡으로 한부용에게"로 바꿨다.
- 결정은 여전히 한부용 승인 + decisions.md 기록으로만 확정된다고 적었다.

## 사용자가 정한 것 (의견·선택)
- PR 절차를 완화하고 main 보호 규칙(승인 1·CODEOWNERS)도 해제한다(한부용). 강제 push·삭제 금지는 유지를 추천했다.

## 바꾼 파일
- AGENTS.md, README.md, handoffs/README.md, standard/parts/{agent,backend,data-servings,frontend,infra-cooking}.md

## 따른 지침
- audit AGENTS.md, 루트 AGENTS.md(GitHub 설정 변경은 한부용이 직접 실행)

## 남은 일·막힌 것
- 보호 규칙 해제는 한부용이 `gh api`로 직접 실행한다. `.github/CODEOWNERS`와 PR 템플릿은 PR을 쓸 때를 위해 남겨 둔다.

## 다음에 할 일
1. 보호 규칙의 PR 요구를 해제한 뒤 이 변경을 main에 push한다.
