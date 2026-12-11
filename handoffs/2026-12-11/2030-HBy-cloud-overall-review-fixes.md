# 전체 점검(astra·opus) 지금 고칠 것 1~8 반영

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 20:30
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- 점검 근거는 루트 `handoffs/2026-12-11/1909-codex-audit-all-r1-astra.md`, `1909-claude-audit-all-r2-opus.md`이다(둘 다 원문 대조 후 수용).
1. assignments.md: 마감을 12/12 11:00으로 바꾸고, 미응답 시 추천안 자동 채택을 폐지했다. 12/12 표는 승인 뒤 다시 정한다고 적었다.
2. specs README: "임시값은 구현 근거가 아니다. D-번호만 구현, G3·G12·G16은 특히 금지"를 추가했다.
3. D1·D2·D3_Validation의 최소 시간 문구에 "(값 〔임시·G3〕, 현재 0초)"를 붙였다.
4. infra-cooking.md G6와 작업명세 287행의 모노레포 정본 추천을 철회로 표시했다.
5. specs README G3 행: `safety_confirmed`는 D-002의 기존 경로로 정리했다(astra는 반대 방향을 제안했다).
6. D3:122(OpenAPI 기준)와 D5:39(app.schemas.contracts)에 〔임시·G6〕을 붙였다.
7. PR 템플릿의 handoff 체크를 "AI로 작업했을 때만"으로 바꿨다.
8. decisions.md:12의 팀 채팅 직접 인용을 요지로 바꿨다.

## 사용자가 정한 것 (의견·선택)
- 1~8 반영(한부용).

## 바꾼 파일
- audit/assignments.md, audit/decisions.md, audit/정합성_전수조사_작업명세.md, standard/parts/infra-cooking.md, standard/specs/README.md, D1·D2·D3_API·D3_Validation·D5, .github/pull_request_template.md

## 따른 지침
- audit AGENTS.md

## 남은 일·막힌 것
- 나중 항목: 사본 안의 깨진 Notion 내부 링크(D2:9, D4·D5 그림), README 기준 순서의 sources 단계, 그 밖의 문구 14건(opus handoff)
- 전체 Git 이력·이미지의 비밀값은 검사하지 않았다

## 다음에 할 일
1. main에 push한다.
