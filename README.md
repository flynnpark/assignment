# Aitrics Assignment

AITRICS 과제 전형을 위한 FastAPI 기반의 Vital Sign 분석 서비스입니다.

## 🛠 Tech Stack

- **Language**: Python 3.14
- **Framework**: FastAPI
- **Package Manager**: uv
- **Architecture**: Layered Architecture (Controller -> Service -> Repository)
- **Tools**: Ruff, Black, Mypy, Pytest

## 🚀 Getting Started

### 1. Prerequisites

이 프로젝트는 `uv`를 사용하여 패키지를 관리합니다.

```bash
# uv 설치 (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Installation

프로젝트 의존성을 설치합니다.

```bash
uv sync --dev
```

### 3. Running the App

개발 서버를 실행합니다.

```bash
uv run fastapi dev app/main.py
```

- API 문서 (Swagger UI): http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## ✅ Development

### Testing

비동기 테스트가 포함되어 있습니다.

```bash
uv run pytest
```

### Linting & Formatting

코드 스타일과 타입 안전성을 검사합니다.

```bash
# 린트 검사 및 자동 수정
uv run ruff check . --fix

# 코드 포맷팅
uv run ruff format .

# 타입 검사
uv run mypy .
```

## 📂 Project Structure

```
.
├── app/
│   ├── api/            # API Endpoints & Dependencies
│   ├── core/           # Config & Settings
│   ├── models/         # Database Models (Mock)
│   ├── repositories/   # Data Access Layer
│   ├── schemas/        # Pydantic Schemas (DTO)
│   ├── services/       # Business Logic
│   └── main.py         # App Entrypoint
├── tests/              # Test Code
└── pyproject.toml      # Project Configuration
```
