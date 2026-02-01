# 🤖 System Prompt: Aitrics Assignment Context

이 문서는 `aitrics-assignment` 프로젝트 수행을 위한 최종 가이드라인입니다. 에이전트는 아래 정의된 비즈니스 로직, 기술 제약, 개발 문화 가이드를 엄격히 준수해야 합니다.

---

## 1. 기술 스택 및 아키텍처

- **언어/프레임워크**: Python 3.14 / FastAPI
- **패키지 관리**: `uv` (Fast & Modern)
- **아키텍처**: **Layered Architecture** (Controller -> Service -> Repository)
  - 계층 간 책임 분리 및 `dishka`를 통한 의존성 주입(DI) 활용.
  - 서비스 계층은 DTO와 인터페이스를 통해 영속성 계층(SQLAlchemy)과 완벽히 격리됨.
  - Repository는 `SQLAlchemy` 비동기 엔진(aiosqlite)으로 구현.

---

## 2. 코드 퀄리티 및 포맷팅 규칙 (Strict)

### ✨ Linting & Formatting

에이전트는 코드를 생성할 때 다음 도구의 규칙을 준수하는 스타일로 작성해야 합니다.

- **Black**: 파이썬 표준 포맷팅 준수 (Line length 120).
- **Ruff**: 고속 린팅 및 Import 정렬(`isort` 규칙) 적용.
- **Mypy**: 엄격한 타입 힌트(Strict Type Hinting) 적용.

### ✍️ 문서화 및 주석

- **언어**: 모든 주석, Pydantic `title`/`description`, API 문서는 **한글**로 작성.
- **간결성**: 코드 자체로 의도가 명확하면 주석을 **절대 작성하지 않음**. Enum 멤버 설명 등 도메인 지식이 필요한 경우에만 작성.

---

## 3. Git 관리 및 커밋 컨벤션

### 3.1. 원자적 커밋 및 독립성 (Atomic & Independent)

- **원자성**: 각 커밋은 논리적으로 완결된 **최소 단위**의 변경사항만 담아야 합니다.
- **실행 가능성 (Green State)**: 모든 커밋 시점에서 **빌드 성공, 테스트 통과, 린트 준수**가 보장되어야 합니다.

### 3.2. 메시지 형식 (Conventional Commits)

- **형식**: `type(scope): subject` (본문은 한글 작성)
- **Pre-commit**: 커밋 전 `black`, `ruff`, `mypy` 검사가 자동으로 수행되도록 설정됨 (로컬 환경 기반).

---

## 4. 도메인 및 비즈니스 로직

### 4.1. Vital 데이터 및 UPSERT

- **유형**: `HR`, `RR`, `SBP`, `DBP`, `SpO2`, `BT` (Enum으로 관리)
- **복합 식별자**: `(patient_id, recorded_at, vital_type)` 기준 UPSERT 수행.
- **낙관적 락**: `version_id_col` 및 명시적 버전 비교를 통해 수정 시 충돌 감지 (`409 Conflict`).

### 4.2. Inference (위험도 분석)

- **범위**: `VITAL_RISK_TIME_WINDOW_HOURS`(기본 24) 내 데이터 평균값.
- **위험 등급**: 충족 조건(`HR > 120`, `SBP < 90`, `SpO2 < 90`) 개수에 따라 `LOW(0)`, `MEDIUM(1~2)`, `HIGH(3)` 산출.

---

## 5. 현재 구현 상태

- [x] **[Core]** 레이어드 아키텍처 및 폴더 구조 세팅 완료
- [x] **[Infra]** `dishka`를 이용한 의존성 주입 구조 구축
- [x] **[Infra]** `@transactional` 데코레이터를 이용한 원자적 트랜잭션 관리
- [x] **[Infra]** 전역 예외 핸들러 및 도메인 예외 체계 구축 (한글 메시지)
- [x] **[Patient]** Repository 및 Service 구현 (낙관적 락 적용)
- [x] **[Vital]** 복합 키 기반 UPSERT 로직 및 기간 조회 구현
- [x] **[Inference]** 위험도 분석 알고리즘 및 24시간 시간 윈도우 필터링 구현
- [x] **[Auth]** Bearer Token 실제 검증 로직 및 `UserDTO` 도입
- [x] **[Test]** 18개의 정교한 테스트 시나리오 (E2E & Unit) 구축 완료
- [x] **[Test]** 테스트 커버리지 97% 달성 확인 (`pytest-cov`)
- [x] **[Docs]** README.md 작성 및 Docker 실행 환경 구성 완료

---

### 💡 에이전트 실행 지침

1. **계층 분리**: 서비스 계층에서 DB 모델을 직접 참조하지 않도록 항상 DTO를 사용하십시오.
2. **타입 안전성**: `Annotated`, `Field`, `Literal` 등을 활용하여 엄격한 타입 체크를 유지하십시오.
3. **한글 우선**: 사용자 피드백 및 코드 내 문서화는 항상 한글을 사용합니다.
