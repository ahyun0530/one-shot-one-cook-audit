# one-shot-one-cook-audit

원샷원쿡 팀의 **결정표와 임시 개발 명세서**를 두는 저장소입니다. 진행 중 개발은 임시 개발 명세서를 따르고, 최종 확정 시 공식본인 **Notion 개발 명세서**에 반영합니다. 코드는 [`one-shot-one-cook`](https://github.com/lg-ax-practial-project/one-shot-one-cook)에서 고치고, 여기서는 고치지 않습니다. 결정권자는 한부용입니다.

## 왜 만들었나

개발 명세(Notion D1~D6)와 실제 코드가 서로 어긋나서 개발이 멈췄습니다.

- **명세끼리 다릅니다.** 같은 내용이 D1·D2·D3·D4·D5에 서로 다르게 적혀 있습니다. 예: `plan_version`의 뜻, 재촬영 횟수(2회 ↔ 3회), 경과 시간 표시 여부.
- **명세와 코드가 다릅니다.** 명세에만 있는 API가 10개, 코드에만 있는 API도 여러 개입니다. 실제 저장 방식도 D4(PostgreSQL)와 다릅니다(SQLite).
- **기획서 v5에서 뺀 기능이 명세에 남아 있습니다.** 예: 전체 일정 재계산.
- **명세가 서로 다른 것을 기준으로 가리킵니다.** 공식 명세는 원래 **Notion**입니다(D-003). 그런데 D3는 OpenAPI를, D5는 `app.schemas.contracts`를, 모노레포 계약서는 소스·Schema를 기준이라고 적어서 타입의 기준이 엇갈립니다(G6·G1).

## 개발 명세서 현황 (2026-12-11)

📄 **[임시 개발 명세서 D1~D6 보기](standard/specs/README.md)** — ⚠️ **최종 아님**, 진행에 따라 계속 최신화합니다. 지금 개발은 이 문서와 [결정표](audit/decisions.md)를 따릅니다. 공식본은 팀 Notion `개발 명세서`(학원 워크스페이스)이고, 최종 확정 때 반영합니다.

| 구분 | 상태 |
|---|---|
| 확정 | **D-001** 중심온도 측정 제거 · **D-002** 대신 사용자 안전 확인 + 안전 최소 시간 유지 · **D-003** 공식본은 Notion · **D-004** 진행 중에는 임시 개발 명세서로 개발 |
| 임시값 | 결정 대기 쟁점에 audit 추천안을 `〔임시·G번호〕`로 넣었습니다. 결정되면 값만 바뀝니다 |
| 최종 전 꼭 정할 것 | **안전 최소 시간 값(G3)**, 조리 중 사진(G12), 미검수 레시피로 조리 시작(G16) — 한부용 · 화면 규칙(G15), Android 기능(G18) — 김아현 |
| 알려진 한계 | 코드와 재대조하지 않음. 코드에만 있는 API(G11)는 D3 본문에 아직 없음. Notion 반영 담당은 머지 후 정함 |

쟁점 전체는 [쟁점 목록](audit/findings.md), 확정된 것은 [결정표](audit/decisions.md)에 있습니다.

## 기준의 순서

**기획서 v5 → 결정표 → 임시 개발 명세서(최종 아님) → Notion 개발 명세서(공식본) → `sources/` 사본**

위가 아래보다 우선입니다. 진행 중에는 임시 개발 명세서가 Notion보다 최신이고, 최종 확정 때 Notion에 반영합니다. 폼보드와 개인 메모는 기준이 아닙니다.

## 팀원이 할 일

1. **내 파트 문서의 빈칸을 채웁니다**(실행 결과·의견). 마감 **12/12 11:00**.
   [안지성](standard/parts/agent.md) · [김민](standard/parts/backend.md) · [김아현](standard/parts/frontend.md) · [김주원](standard/parts/data-servings.md)
2. **브랜치에서 PR로 올립니다.** main에는 직접 올릴 수 없습니다. GitHub 웹, 로컬, AI 중 편한 방법을 쓰면 됩니다.
3. 한부용이 검토하고 머지합니다. 결정은 한부용이 결정표에 적어야 확정되고, Notion 개발 명세서에 반영됩니다.

어려우면 단톡으로 한부용에게 보내 주세요.

## 웹 AI에게 이 저장소를 보여 줄 때

> 아래는 링크를 받은 AI가 따를 절차입니다.

1. [AGENTS.md 원문](https://raw.githubusercontent.com/lg-ax-practial-project/one-shot-one-cook-audit/main/AGENTS.md)을 먼저 읽어라. 열리지 않으면 [GitHub 파일 보기](AGENTS.md)로 시도하라.
2. 사용자의 GitHub 계정을 확인하고(모르면 물어라) 계정표의 파트 문서를 열어라. 문서를 열 수 없으면 사용자에게 본문을 요청하고 멈춰라.
3. 검토할 때는 근거 문서와 절 제목을 붙이고, 수정안과 handoff는 붙여 넣을 수 있는 코드 블록으로 줘라.

## 폴더

| 경로 | 내용 |
|---|---|
| [`standard/specs/`](standard/specs/README.md) | **임시 개발 명세서 D1~D6**(최종 아님) |
| [`standard/parts/`](standard/README.md) | 파트별 할 일·결정 의견 |
| [`audit/`](audit/decisions.md) | 결정표, 쟁점 목록, 담당 배분, 조사 보고서 |
| [`sources/`](sources/README.md) | 기획서·Notion 명세 내보내기 사본(12/10, 참고용) |
| [`handoffs/`](handoffs/README.md) | 작업 기록 |
| `code/` | 기준 코드(서브모듈, 커밋 00583c3) |
