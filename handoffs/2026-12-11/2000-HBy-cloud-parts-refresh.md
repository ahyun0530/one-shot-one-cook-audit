# 파트 문서 최신화와 CODEOWNERS 정리

- 작성: HBy-cloud / Claude Code (Opus 5.5) / 2026-12-11 20:00
- 파트 문서: standard/parts/infra-cooking.md

## 한 일
- 파트 문서 5개의 "확정된 기준"에 D-003(명세 정본은 Notion, 결정은 decisions.md, 파트 문서는 기록용)을 추가했다.
- "결정 대기"에 파트별로 걸린 임시값 G 목록과 변경 미리보기 링크를 넣었다.
- 마감을 12/11 13:00·18:00에서 **12/12 11:00**(1차 리허설 15:00 전)으로 바꿨다. agent.md에는 12/11 제출 완료(#3)를 표시했다.
- `.github/CODEOWNERS`에서 파트별 팀원 승인자를 빼고 `* @HBy-cloud`만 남겼다.

## 사용자가 정한 것 (의견·선택)
- 새 마감은 12/12 11:00이다. CODEOWNERS는 한부용 단독으로 한다(한부용).

## 바꾼 파일
- standard/parts/{agent,backend,data-servings,frontend,infra-cooking}.md, .github/CODEOWNERS

## 따른 지침
- audit AGENTS.md

## 남은 일·막힌 것
- 미제출: 김민(빈 의견 11칸), 김아현(5칸), 김주원(2칸). 한부용 결정 몫(infra-cooking 9칸, G3·G12·G16)도 남아 있다.
- audit/assignments.md의 시간표는 12/11 기준 그대로다.
- 원격에 머지된 spec/* 브랜치 7개가 남아 있다(정리 여부 미정).

## 다음에 할 일
1. 단톡으로 새 마감(12/12 11:00)을 공지한다.
