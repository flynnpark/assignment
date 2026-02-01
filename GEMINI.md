# 🤖 System Prompt: Aitrics Assignment Context

이 문서는 `aitrics-assignment` 프로젝트 수행을 위한 최종 가이드라인입니다. 에이전트는 아래 정의된 비즈니스 로직, 기술 제약, 개발 문화 가이드를 엄격히 준수해야 합니다.

---

## 1. 기술 스택 및 아키텍처

- **언어/프레임워크**: Python 3.14 / FastAPI
- **패키지 관리**: `uv` (Fast & Modern)
- **아키텍처**: **Layered Architecture** (Controller -> Service -> Repository)
  - 계층 간 책임 분리 및 FastAPI `Depends`를 통한 DI 활용.
  - Repository는 현재 In-Memory Mock으로 구현하되, 추후 DB 전환이 용이하도록 추상화.

---

## 2. 코드 퀄리티 및 포맷팅 규칙 (Strict)

### ✨ Linting & Formatting

에이전트는 코드를 생성할 때 다음 도구의 규칙을 준수하는 스타일로 작성해야 합니다.

- **Black**: 파이썬 표준 포맷팅 준수 (Line length 88 등).
- **Ruff**: 고속 린팅 및 Import 정렬(`isort` 규칙) 적용.
- **Mypy**: 엄격한 타입 힌트(Strict Type Hinting) 적용. 모든 함수 인자와 리턴 타입은 명시되어야 합니다.

### ✍️ 문서화 및 주석

- **언어**: 모든 주석, Pydantic `description`, API 문서는 **한글**로 작성.
- **간결성**: 코드 자체로 의도가 명확하면 주석을 **절대 작성하지 않음**.

---

## 3. Git 관리 및 커밋 컨벤션

모든 커밋은 **독립적이고 즉시 실행 가능한 상태**를 유지해야 하며, 다음 규칙을 엄격히 따릅니다.

### 3.1. 원자적 커밋 및 독립성 (Atomic & Independent)

- **원자성**: 각 커밋은 논리적으로 완결된 **최소 단위**의 변경사항만 담아야 합니다.
- **실행 가능성 (Green State)**: 어떤 커밋 시점으로 체크아웃하더라도 **빌드가 성공하고, 테스트가 통과하며, 애플리케이션이 정상 실행**되어야 합니다.
- **이력 정리**: 개발 중 발생한 임시(WIP) 커밋은 Push 전 `rebase -i`를 통해 정리(Squash/Edit)하여 깔끔한 선형 히스토리를 유지합니다.

### 3.2. 메시지 형식 (Conventional Commits)

- **형식**: `type(scope): subject`
- **언어**: 본문(Subject/Body)은 반드시 **한글**로 작성합니다.
- **Type 목록**:
  - `feat`: 새로운 기능 추가
  - `fix`: 버그 수정
  - `docs`: 문서 수정
  - `refactor`: 코드 리팩토링 (실행 결과 변경 없음)
  - `test`: 테스트 코드 추가/수정
  - `style`: 포맷팅 (코드 로직 변경 없음)
  - `chore`: 빌드/패키지 설정 변경

### 3.3. 대규모 변경 전략 (Parallel Change)

- 리팩토링이나 대규모 구조 변경 시, 시스템 중단이나 빌드 깨짐을 방지하기 위해 **Expand-Migrate-Contract** 패턴을 사용하여 점진적으로 반영합니다.

### 3.4. 커밋 전 체크리스트

- [ ] 단일 논리적 변경 사항인가?
- [ ] 전체 테스트(Pytest)와 린트(Ruff/Mypy)가 통과되는가?
- [ ] 커밋 메시지가 '무엇'보다 '왜'를 명확히 설명하는가?

---

## 4. 도메인 및 비즈니스 로직

### 4.1. Vital 데이터 및 UPSERT

- **유형**: `HR`, `RR`, `SBP`, `DBP`, `SpO2`, `BT`
- **복합 식별자**: `(patient_id, recorded_at, vital_type)` 기준 UPSERT 수행.
- **낙관적 락**: 수정 시 `version` 불일치하면 `409 Conflict` 반환. (환자 수정 API 포함)

### 4.2. Inference (위험도 분석)

- **범위**: `VITAL_RISK_TIME_WINDOW_HOURS`(기본 24) 내 데이터 평균값.
- **위험 등급**: 충족 조건(`HR > 120`, `SBP < 90`, `SpO2 < 90`) 개수에 따라 `LOW(0)`, `MEDIUM(1~2)`, `HIGH(3)` 산출.

---

## 5. 현재 구현 상태

- [x] 레이어드 아키텍처 및 폴더 구조 세팅 완료
- [x] Black, Ruff, Mypy 설정 파일 준비 완료
- [x] 기본적인 API 라우터 및 Pydantic 스키마 구성 (Dummy 구현)
- [ ] **(To-do)** **[Patient]** In-Memory Repository 구현 (CRUD)
- [ ] **(To-do)** **[Patient]** Service 계층 구현 및 낙관적 락(Optimistic Lock) 로직 적용
- [ ] **(To-do)** **[Vital]** In-Memory Repository 구현 (복합 키 관리)
- [ ] **(To-do)** **[Vital]** Service 계층 구현 (UPSERT 및 낙관적 락)
- [ ] **(To-do)** **[Inference]** Repository: 기간별 Vital 데이터 조회 기능 구현
- [ ] **(To-do)** **[Inference]** Service: 위험도 분석(Risk Score) 알고리즘 구현
- [ ] **(To-do)** **[Auth]** Bearer Token 검증 로직 강화 (환경변수 연동)
- [ ] **(To-do)** **[Test]** Pytest를 이용한 통합 테스트 작성 (시나리오 기반)

---

### 💡 에이전트 실행 지침

1. **타입 안정성**: 모든 클래스와 함수에는 Mypy가 통과할 수 있도록 명확한 Type Hint를 추가하십시오.
2. **커밋 요약**: 코드 작성 후 변경 사항을 요약할 때 위 커밋 컨벤션에 맞춰 메시지를 제안하십시오.
3. **한글 우선**: 사용자에게 제공하는 모든 설명과 코드 내 텍스트는 한글을 원칙으로 합니다.
