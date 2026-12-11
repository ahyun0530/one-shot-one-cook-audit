PARTIAL

## Purpose

기준 코드 00583c3을 대상으로 공통 기준 확정부터 12/14 제출까지 필요한 배분을 독립 검토했다. 아래 일정·담당은 제안이다. 경로는 audit 저장소 기준이다.

## Status

G1~G19 조사와 결정 순서, 파트 PR 및 handoff 양식이 있다. 결정표에는 D-001·002만 있다. 결정표가 요구하는 안전 최소 시간은 자동 생성 경로에서 0이다. 이를 구현 완료로 셀 수 없다(audit/decisions.md:43–46). 각 파트의 명세·코드 작업 목록·경계는 초안이다. AGENTS.md:29는 빈 작업 목록이면 코드 변경을 대기하도록 한다.

## Decisions and why

리뷰에서 확정한 팀 결정은 없다. 제안하는 배분은 다음과 같다.

| 공백 | 근거와 필요한 조치 | 제안 담당 | 기한 | 심각도 |
|---|---|---|---|---|
| 승인 지연과 재개 단위 | audit/assignments.md:5–20에 총괄의 9개 쟁점과 전체 순서가 있다. G16을 G3·G4의 선결로 두고 G2·G5 증거, G6 정본 후보, G7 대응표는 병행 준비한다. G7 이벤트는 G12·G3, G14는 G5·G10·G12 결과에 맞춘다. 미응답이면 보류 사유·재확인 담당을 남기고 승인·계약 패치가 있는 흐름만 재개한다. 안전 3건은 개별 승인한다. | main 취합, 파트별 초안, 총괄 승인 | 12/11 | 높음 |
| 정본과 문서 발행 | 작업명세 §7(241–250)은 모노레포를 추천하고 standard/parts/infra-cooking.md:44는 audit를 추천한다. G6에서 편집 위치·판·배포 링크를 확정하고 D1~D6 적용 대상 판을 지정한다. main은 결정된 문안을 작성하고 영역 담당이 원문 대조·반영을 확인한다. | main 편집, 총괄 승인, 아래 파트별 검수 | 12/11 정본, 12/12 반영 | 높음 |
| 경계 계약과 작업 목록 | audit/findings.md:55–62·75–81, standard/parts/backend.md:135–145. G2의 Agent→Backend→앱 task ID·분량, G4의 원본 출처→생성 요청→화면 범위, G5의 TEXT/사진 응답, G10·G12의 이벤트·거절 화면을 예시 요청/응답으로 대조한다. main이 D번호·명세 키·파일·구현 담당·합격 조건·되돌림 조건을 명시한 재개 패치를 작성한다. | Agent·Backend·앱, 데이터는 G4, Cooking은 안전 경계 | 12/11 패치, 12/12 검수 | 높음 |
| 코드 반영과 CI | 작업명세:255–266에 순서가 있으나 파트 목록이 비었다. D3·D4 계약 PR 후 생산자 호환 추가→소비자 전환→구필드 정리. 구현 PR에 결정·명세 판·상대 PR·테스트 연결. G1은 G2~G5 및 D-001 구현 후 재생성·차이 검사. CI는 code/.github/workflows/ci.yml:96·166–169에서 계약 테스트와 Flutter 검사를 수행한다. | 각자 구현 PR, Backend G1, 총괄 CI 검토 | 12/12 착수, 12/14 증거 | 높음 |
| 통합 검증·시연 | 작업명세:259–262에 시나리오와 기한이 있으나 실행 책임·증거 묶음이 없다. 가라아게 단독으로 차단을 재현하고 카레+가라아게 병행을 같은 서버·앱 판으로 리허설한다. 성공·안전 거절·미지원 화면, 실폰 결과 또는 보류 사유를 D6에 연결한다. | 앱 실폰 주관, Backend 서버 추적, Agent·데이터 입력 준비, 총괄 제출 판정 | 12/12 첫 리허설, 12/14 결과 | 높음 |
| 문서·범위 오인 | README.md:15에는 G17까지만 표기. audit/assignments.md:16에는 이번 계약 밖 로그인 담당이 남아 있다. .github/CODEOWNERS:2–6은 일부 경로에 복수 소유자를 표시한다. 총괄 승인 강제 여부는 unverified. PR 양식(.github/pull_request_template.md:5–15)에 근거 명세 판과 수락 테스트 칸이 없다. | main 문구, 총괄 승인 확인 | 12/11–12/12 | 중간 |

## Verification

- Agent 문서:37은 직접 호출에서 decision 부재를 기대하지만 code/backend/agent/recognition/menu_flow.py:60·69는 기본 옵션과 decision·decision_reason을 정의한다. Agent 반환과 HTTP 응답을 분리해 검사하고 완성 사진 입력을 포함한다.
- Backend 문서:36의 appliance_approved는 HTTP 이벤트 union에 없다(code/backend/app/schemas/contracts.py:291–311). code/backend/app/api/main.py:125–127·315에 따라 입력 검증에서 422 INVALID_INPUT이 예상된다. 서비스 분기(sessions.py:197)의 EVENT_NOT_SUPPORTED와 구분한다. 같은 문서:35의 compose 파일은 code/backend/ 아래에 있다. backend/test.cmd:2–3은 스스로 이동하지만 다음 줄의 독립 명령은 작업 위치를 지정해야 한다.
- 데이터 문서:66의 “데이터로 채우는 것이 유일”은 재계획 제한을 최초 생성까지 확대한다. code/backend/app/schemas/contracts.py:62–69는 선택한 레시피의 생성 요청에 사용자 값을 허용하고 agent/planning/autogen.py:322는 USER_CONFIRMED를 구분한다. 현재 세션을 다시 계획하는 경우와 새 세션을 만드는 경우를 분리한다.
- 총괄 문서:37의 PR 종료는 두 코드 판에서 되풀이하는 실행 검사가 아니다. audit/findings.md:92–93의 head 변경·잔여 파일 비교 후 PR 담당자가 판단해야 한다. 데이터 문서:34–36의 전달 CSV·공유 dev DB도 Git 판별 실행 증거와 분리한다. audit/reports/T-C3.md:64–67에는 집계와 키 매칭 한계가 있다.
- D-001 Planning·Recommendation 담당은 audit/decisions.md:32에 미확정이다. G2 배분에 Backend 투영이 누락되고 G10 앱은 assignments.md:14와 frontend.md:103–107에 있으나 필수 의견란에는 없다. Backend 문서:83·95·107, 앱 문서:59·83의 결정자 표시와 AGENTS.md:56–59의 승인권도 구분해야 한다.

## Unfinished

원격 main·WIP·PR head·승인 보호 설정, dev DB·플래그, 런타임 HTTP 응답, CI·실폰·기한 내 담당자 응답은 unverified. 로컬 문서와 지정 코드의 정적 대조만 했다.

## Next

| 역할 | 제안 산출물 |
|---|---|
| 총괄·Cooking | G16·G3·G12 개별 승인, G6·G7 및 제출 범위 승인, D1 검수·D5 Cooking 검수, Cooking 수정, dev·제출 판정 |
| main 문서 편집 | D번호 대조표, 재개 패치와 5개 파트 작업 목록, 승인된 D1~D6 문안·판 링크, 보류 목록 작성 |
| Agent | G2·G5·G16 안, G3 생성기 연동, Planning·Recommendation 담당 확인, D5·LangGraph 수정 검수, 생산자 테스트 |
| Backend·DB | G1·G8·G11·G13·G17, G2 투영·G4 생성·G5 HTTP·G7 버전·G10·G12 서비스 경계, D3·D4 검수, 코드 PR·CI·통합 로그 |
| Flutter·Android | G2·G10·G12·G15·G18 화면, D2와 D6 실폰 검수, 구·신 응답 전환 및 시연 결과 |
| 데이터 | G4 출처·키 매칭·결측 예외, Backend와 D4 인분 규칙 검수, D6용 시연 메뉴별 입력 근거 |

첫 작업은 main이 G16 개별 승인 요청과 G2·G4·G5 경계별 증거 요청을 준비하는 것이다. 승인된 흐름부터 재개 패치를 전달한다.
