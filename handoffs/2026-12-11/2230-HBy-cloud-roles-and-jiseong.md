# 역할 기준으로 정리(D-005)하고 안지성 제출 반영(D-006)

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 22:30
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- D-005: 이 저장소는 승인 절차가 아니라 각자 자기 파트에 올린 내용대로 임시 명세를 고치는 곳이다. 파트끼리 다르면 팀장 안지성이 조율한다. 한부용은 저장소 관리와 반영 기록, 인프라·Cooking 파트를 맡는다.
- 파트 문서 "결정:"을 "담당: <파트 주인>"으로 바꿨다. README·AGENTS·decisions 머리말·assignments·findings·작업명세 머리말·D2·D4의 "한부용 결정·승인" 표현을 고쳤다.
- D-006: 안지성 #3의 G2·G5·G16·G3 기산, D-001 Planning 담당을 반영했다. 명세에 `〔반영·안지성〕` 표시를 넣었고, 다른 파트 몫(김민 투영·HTTP, 김아현 표시, 한부용 최소 시간 값·Cooking 검사)은 대기로 남겼다.
- 안전 규칙: G3 최소 시간 값·G12는 담당 제출 전 구현 금지. G16은 반영 내용대로 구현한다.
- 임시 명세 v0.3, README 안지성 ✅ 완료.
- 앞서 만든 "결정권자 안지성" 안은 push 전에 되돌렸다.

## 사용자가 정한 것 (의견·선택)
- 결정권자 틀이 아니라 각자 역할대로 올린 내용을 반영한다. 안지성 제출 반영(한부용).

## 바꾼 파일
- README.md, AGENTS.md, audit/decisions.md, audit/findings.md, audit/assignments.md, audit/정합성_전수조사_작업명세.md, standard/parts/*.md, standard/specs/*.md

## 따른 지침
- audit AGENTS.md

## 남은 일·막힌 것
- 안지성에게 확인: WIP 스택 인정, #149 측정 절차 정리, 대표 가라아게(D-006 "안지성에게 확인할 것").
- agent.md 안지성 의견 원문의 "한부용 개별 안전 승인 필요"는 고치지 않고 주석으로 설명했다.
- 이번 변경은 별도 리뷰를 돌리지 않았다.

## 다음에 할 일
1. main에 push하고 단톡으로 알린다.
