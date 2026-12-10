# README_초안

# 원샷원쿡 (One Shot One Cook) — 배포 · 실행 가이드 (README 초안)

> 작성 · 한부용 / 팀 검토용 v0.1 / 2026.12.01
>
>
> 이 문서는 팀 저장소 최상단 `README.md`에 반영할 **배포 구조·환경 변수·실행 방법** 초안입니다.
>
> 미확정 항목(백엔드 언어·포트·저장소 구조·DB 최종 사용 여부)은 `[확인 필요]`로 표시했습니다.
>

---

## 1. 시스템 및 AWS 배포 구조

```mermaid
flowchart TD
    Dev["개발자 PR / main 병합"] --> GHA["GitHub Actions (CI)<br/>Lint · Test · Docker Build"]
    GHA -->|"OIDC (SHA/digest)"| ECR["Amazon ECR Private"]
    ECR --> Jenkins["Jenkins EC2 (CD)<br/>수동 승인 · SSM 포트포워딩 접속"]
    Jenkins -->|"SSM Run Command"| Backend["Backend EC2<br/>Docker 컨테이너 실행"]
    User["사용자 (Flutter / Web)"] -->|"HTTPS (443)"| ALB["AWS ALB<br/>(/health 검증)"]
    ALB -->|"ALB SG만 허용"| Backend
    Backend -->|"HTTPS 아웃바운드"| AI["외부 AI API"]
    TF["인프라 담당 (Terraform)"] -.->|"VPC · EC2 · ALB · ECR · IAM"| Backend
```

- **인프라 (Terraform)**: VPC (Public Subnet 2개 + Private Subnet 2개 예약, NAT Gateway 미사용), Internet Gateway, ALB, Amazon ECR Private, Jenkins EC2 / Backend EC2 분리, 최소 권한 IAM Role, AWS SSM
- **CI (GitHub Actions)**: PR 시 린트·테스트·빌드 검증(실패 시 `main` 병합 차단), `main` 병합 시 커밋 SHA 태그로 Docker 이미지 빌드 후 **ECR Private**에 업로드(digest 기록)
- **CD (Jenkins EC2)**: 외부 `22`/`8080` 포트 완전 차단(SSM 포트 포워딩으로만 관리 접속) → 인프라 담당자 수동 승인 → **SSM Run Command**로 Backend EC2에 지정 digest 배포 → `/health` 및 ALB Target Group 정상 확인 → 실패 시 직전 정상 digest로 롤백

---

## 2. 저장소 구조 (예시 · 모노/멀티레포 확정 후 갱신)

```
repo/
├─ backend/              # 백엔드 애플리케이션, 테스트, Dockerfile
├─ frontend/             # Flutter 앱 또는 웹 프론트엔드 [확인 필요]
├─ infra/terraform/      # AWS VPC, EC2, ALB, IAM, ECR, SSM 코드
├─ deploy/               # Docker Compose 및 배포·롤백 스크립트
├─ .github/workflows/    # GitHub Actions CI 워크플로우
├─ Jenkinsfile           # Jenkins 승인형 CD 파이프라인
├─ .env.example          # 필요한 환경 변수 키 목록 (비밀값 제외)
├─ .gitignore            # .env, Terraform state/tfvars, 빌드 캐시 제외
└─ docs/                 # 개발 명세서(D1~D6), CI/CD·비상 운영 명세서, Runbook
```

---

## 3. 사전 요구사항 (로컬 개발 · 실행)

| 도구 | 용도 | 비고 |
| --- | --- | --- |
| Docker Desktop + Docker Compose | 백엔드·연계 서비스 로컬 컨테이너 실행 | OS 무관, 컨테이너 내부는 Linux 기준 |
| Git | 버전 관리 및 PR 협업 | 줄바꿈 `LF`, 파일명 대소문자 준수 |
| (인프라 담당 전용) Terraform, AWS CLI | AWS 인프라 관리 및 SSM 접속 | 팀원은 AWS 콘솔/키 불필요 |

---

## 4. 환경 변수 설정 (`.env`)

> **보안 원칙**: 실제 API 키·비밀번호가 들어 있는 **`.env` 파일은 절대 Git에 커밋하지 않습니다.** (`.gitignore`로 차단)
>
>
> 팀 저장소에는 키 이름만 적은 **`.env.example`**만 공유합니다.
>
1. 저장소 루트에서 양식 파일을 복사합니다.

    ```bash
    cp .env.example .env
    ```

2. `.env` 파일의 값을 본인 로컬 환경에 맞게 채웁니다.

### 주요 환경 변수 목록 (초안 · 백엔드 확정 후 갱신)

| 변수명 | 설명 | 예시 / 비고 |
| --- | --- | --- |
| `APP_ENV` | 실행 환경 구분 | `local` / `dev` / `prod` |
| `PORT` | 백엔드 앱 수신 포트 | `8000` `[확인 필요]` |
| `AI_API_BASE_URL` | 외부 AI API 엔드포인트 | `[확인 필요]` |
| `AI_MODEL` | 사용할 Vision / LLM 모델명 | `[확인 필요]` |
| `AI_TIMEOUT_SECONDS` | 외부 AI API 요청 타임아웃(초) | `15` |
| `ALLOWED_ORIGINS` | 허용할 프론트엔드 CORS 출처 | `http://localhost:3000` 등 |
| `AI_API_KEY` | 외부 AI API 비밀키 (**절대 노출 금지**) | 로컬 `.env` / 운영 서버 런타임 비밀 저장소에서만 주입 |
| *(선택)* `REDIS_HOST` / `REDIS_PORT` | 비동기 작업 큐 사용 시 | `redis` / `6379` `[확인 필요]` |
| *(선택)* `DATABASE_URL` | DB 사용 확정 시 | DB 보류 여부 확정 후 반영 (`DEC-D6-02`) |

---

## 5. 로컬 실행 방법

### 5-1. Docker Compose로 실행 (권장)

```bash
# 1) 이미지 빌드 및 백그라운드 실행
docker compose up --build -d

# 2) 컨테이너 상태 확인
docker compose ps

# 3) 헬스체크 확인 (포트 확정 후 수정)
curl http://localhost:8000/health

# 4) 실시간 로그 확인
docker compose logs -f
```

### 5-2. 종료 방법

```bash
# 컨테이너·네트워크만 정리 (볼륨 데이터 유지)
docker compose down
```

> ⚠️ **주의**: `docker compose down -v`는 연결된 볼륨 데이터까지 영구 삭제하므로, 로컬 완전 초기화 목적이 아니라면 사용하지 마세요.
>

### 5-3. 테스트 실행 `[확인 필요]`

- 백엔드 단위/Mock 테스트 명령은 백엔드 담당자 확정 후 기입합니다. (외부 AI API는 테스트에서 Mock으로 대체하며, CI에서 실제 유료 API를 호출하지 않습니다.)
    - 예(Python): `pytest`
    - 예(Node.js): `npm test`

---

## 6. 배포 · 운영 및 보안 원칙

1. **브랜치 보호**: `main` 직접 push 금지. 모든 변경은 PR → GitHub Actions CI 통과 → 리뷰 승인 후 병합합니다.
2. **인프라·파이프라인 리뷰**: `infra/`, `deploy/`, `Jenkinsfile`, `.github/workflows/` 변경 시 인프라 담당자 리뷰가 필수입니다.
3. **이미지 버전 관리**: `latest` 태그 단독 배포 금지. 반드시 불변 커밋 SHA 태그와 **ECR digest** 기준으로 배포·롤백합니다.
4. **네트워크·권한 최소 원칙**:
    - Jenkins UI(`8080`)와 Backend SSH(`22`)는 인터넷에 공개하지 않으며, AWS SSM(Session Manager / Run Command)으로만 접근합니다.
    - GitHub Actions는 영구 Access Key 대신 **OIDC 임시 자격증명**으로 특정 ECR 리포지토리 푸시 권한만 사용합니다.
    - 프론트엔드 앱·Docker 이미지·Git 기록에는 어떤 비밀키도 포함하지 않습니다.
5. **비용 및 정리**: AWS Budgets 알림을 유지하고, 시연·개발 외 시간에는 EC2 실행 시간을 관리합니다. 인프라 삭제 전 `terraform plan -destroy`로 대상을 확인하고, 삭제 후 AWS 콘솔/CLI에서 잔여 리소스(EC2·ALB·EBS·공인 IPv4 등)를 검증합니다.

---

## 7. 관련 문서

- 개발 명세서: `D1 요구사항` · `D2 화면 설계` · `D3 API·이벤트` · `D4 데이터 모델` · `D5 처리 로직` · **`D6 테스트·검증`**
- 인프라·배포 명세서: `docs/LG_Cooking_AI_CICD_SPEC_v1.md`
- 비상 운영·인수인계 명세서: `docs/AWS_Team_Lead_Emergency_Access_SPEC_v1.md`