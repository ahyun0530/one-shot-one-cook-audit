# D1~D6을 임시 개발 명세서로 지정 (D-004)

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 21:00
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- `standard/specs/` D1~D6 8개 머리말을 "⚠️ 임시 개발 명세서 — 최종 아님 (v0.1)"으로 바꿨다. specs README에 판·갱신일과 변경 이력 표를 두었다.
- 결정표에 D-004를 추가했다: 진행 중 개발은 임시 개발 명세서로 하고, 최종 확정 시 공식본 Notion(D-003)에 반영한다.
- 임시값 규칙을 바꿨다: `〔임시·G〕` 값은 임시로 구현할 수 있다. 안전 G3·G12·G16은 결정 전에 구현하지 않는다.
- 기준 순서: 기획서 v5 → 결정표 → 임시 개발 명세서 → Notion 공식본 → `sources/` 사본. README·AGENTS·standard README·파트 문서 5개·로컬 루트 안내 3곳(git 밖)에 반영했다.

## 사용자가 정한 것 (의견·선택)
- 형태: D1~D6을 그대로 임시본으로 전환. Notion과의 관계: 진행 중 개발은 이 문서로(한부용).

## 바꾼 파일
- README.md, AGENTS.md, audit/decisions.md, standard/README.md, standard/parts/*.md, standard/specs/*.md

## 따른 지침
- audit AGENTS.md

## 남은 일·막힌 것
- 최신화할 때마다 specs README의 판·갱신일·변경 이력을 고친다.
- Notion 반영 담당과 시점은 미정이다.

## 다음에 할 일
1. main에 push하고 단톡으로 알린다.
