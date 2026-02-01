# Aitrics Assignment - Patient Vital Monitoring System

본 프로젝트는 환자의 생체 신호(Vital Signs)를 실시간으로 수집하고, 수집된 데이터를 바탕으로 환자의 위험도를 분석하는 API 서버입니다.

## 🚀 주요 기능

- **환자 관리**: 환자 등록, 정보 수정(낙관적 락 적용), 조회
- **생체 신호 수집 (UPSERT)**: 복합 식별자(환자ID, 측정시간, 타입) 기반의 저장 및 수정 (낙관적 락 적용)
- **위험도 분석 (Inference)**: 최근 24시간 Vital 데이터를 분석하여 위험 등급(LOW, MEDIUM, HIGH) 산출
- **인증**: Bearer Token 기반의 보안 강화

## 🛠 기술 스택

- **Backend**: Python 3.14, FastAPI
- **Database**: SQLAlchemy (Async), SQLite (Aiosqlite)
- **DI Framework**: Dishka
- **Validation**: Pydantic v2
- **Testing**: Pytest, httpx
- **Linting/Formatting**: Ruff, Black, Mypy
- **Package Manager**: uv

## 🏗 아키텍처 및 설계 특징

### Layered Architecture
- **Controller (API)**: 요청 접수 및 응답 스키마 변환
- **Service**: 비즈니스 로직 및 트랜잭션 관리
- **Repository**: 데이터 영속성 제어 (추상화 적용)
- **DTO**: 계층 간 데이터 전달을 위한 순수 데이터 객체

### 의존성 주입 (Dependency Injection)
- `dishka` 프레임워크를 도입하여 계층 간 결합도를 낮추고 테스트 용이성을 확보했습니다.

### 낙관적 락 (Optimistic Lock) 설계
- `version` 필드를 도입하여 동시 수정 충돌을 방지합니다.
- SQLAlchemy의 `version_id_col` 기능을 활용하여 원자적인 업데이트를 수행하며, 충돌 시 `409 Conflict`를 반환합니다.

## 🏃 실행 방법

### 환경 변수 설정
```bash
cp .env.example .env
# .env 파일 내 API_TOKEN 등을 필요에 따라 수정
```

### Docker를 이용한 실행
```bash
docker build -t aitrics-app .
docker run -p 8000:8000 aitrics-app
```

### 로컬 실행 (uv 사용 시)
```bash
uv sync
uv run uvicorn app.main:app --reload
```

## ✅ 테스트 실행
```bash
uv run pytest
```

## 📚 API 문서
서버 실행 후 아래 주소에서 Swagger 문서를 확인할 수 있습니다.
- Swagger UI: `http://localhost:8000/docs`
- Redoc: `http://localhost:8000/redoc`
