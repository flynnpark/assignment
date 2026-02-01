# Aitrics Assignment - Patient Vital Monitoring System

본 프로젝트는 환자의 생체 신호(Vital Signs)를 실시간으로 수집하고, 수집된 데이터를 바탕으로 환자의 위험도를 분석하는 고성능 API 서버입니다.

## 🚀 주요 기능

- **환자 관리**: 환자 등록, 정보 수정(낙관적 락 적용), 조회 API
- **생체 신호 수집 (UPSERT)**: `(patient_id, recorded_at, vital_type)` 복합 식별자 기반의 효율적인 저장 및 수정 (낙관적 락 적용)
- **위험도 분석 (Inference)**: 최근 24시간 Vital 데이터를 분석하여 Rule-based 위험 등급(LOW, MEDIUM, HIGH) 산출
- **인증 시스템**: 설정 파일 기반의 Bearer Token 검증 및 `UserDTO`를 통한 안전한 세션 관리

## 🛠 기술 스택

- **Core**: Python 3.14, FastAPI
- **Database**: SQLAlchemy 2.0 (Async), SQLite (Aiosqlite)
- **Dependency Injection**: `dishka` (Scope 기반 고성능 DI 프레임워크)
- **Data Handling**: Pydantic v2 (Validation & DTO)
- **Testing**: Pytest, httpx, pytest-cov (커버리지 98% 달성)
- **Quality Control**: Ruff, Black, Mypy (Strict Type Hinting)
- **Package Manager**: `uv` (Fast & Modern Python Packaging)

## 🏗 아키텍처 및 설계 특징

### 1. 고도화된 레이어드 아키텍처 (Layered Architecture)

- **Presentation Layer (Controller)**: `DishkaRoute`를 통한 자동 의존성 주입 및 응답 스키마 변환.
- **Business Layer (Service)**: **SLA(Single Level of Abstraction)** 원칙을 적용하여 가독성을 높였으며, DB 프레임워크(SQLAlchemy 모델)로부터 완벽히 격리되어 순수 DTO만 다룹니다.
- **Persistence Layer (Repository)**: 도메인 모델과 DTO 간의 매핑 및 데이터 영속성을 캡슐화하여 관리합니다.

### 2. 안정적인 트랜잭션 및 동시성 제어

- **선언적 트랜잭션**: `@transactional` 데코레이터를 통해 서비스 계층에서 원자적 처리를 보장합니다.
- **낙관적 락 (Optimistic Lock)**: SQLAlchemy의 `version_id_col` 기능과 서비스 계층의 명시적 검증을 결합하여 데이터 정합성을 완벽히 보호합니다.

### 3. 중앙 집중식 예외 처리

- 비즈니스 의미를 담은 **도메인 예외(Domain Exceptions)** 체계를 구축했습니다.
- 전역 예외 핸들러(`configure_exceptions`)를 통해 일관된 한글 에러 응답 및 HTTP 상태 코드를 보장합니다.

## 🏃 실행 방법

### 환경 변수 설정

```bash
cp .env.example .env
# .env 파일 내 API_TOKEN 등을 필요에 따라 수정
```

### Docker를 이용한 실행 (권장)

이미지에 DB 초기화 로직이 포함되어 있어 즉시 실행 가능합니다.

```bash
docker build -t aitrics-app .
docker run -p 8000:8000 aitrics-app
```

### 로컬 실행 (uv 사용 시)

```bash
uv sync
uv run uvicorn app.main:app --reload
```

## ✅ 테스트 및 품질 검증

27개의 독립적인 테스트 시나리오를 통해 비즈니스 로직의 무결성을 검증했습니다.

```bash
# 전체 테스트 실행
uv run pytest

# 커버리지 리포트 확인 (현재 98%)
uv run pytest --cov=app --cov-report=term-missing
```

## 📚 API 문서

서버 실행 후 아래 주소에서 인터랙티브한 Swagger 문서를 확인할 수 있습니다.

- Swagger UI: `http://localhost:8000/docs`
- Redoc: `http://localhost:8000/redoc`

## 📝 추가 제출 서류

- [Database Schema 명세](SCHEMA.md)
- [낙관적 락 설계 설명서](OPTIMISTIC_LOCK.md)
- [에이전트 활용 기록](AGENT_RECORD.md)
