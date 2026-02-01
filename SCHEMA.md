# Database Schema 명세

본 프로젝트는 SQLite (Aiosqlite)를 사용하며, SQLAlchemy 2.0을 통해 정의된 스키마 구조는 다음과 같습니다.

## 1. Patients 테이블
환자의 기본 정보를 저장하며, `patient_id`를 비즈니스 식별자로 사용합니다.

```sql
CREATE TABLE patients (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    patient_id VARCHAR NOT NULL UNIQUE,
    name VARCHAR NOT NULL,
    gender VARCHAR(1) NOT NULL,
    birth_date DATE NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT check_gender_m_f CHECK (gender IN ('M', 'F'))
);

CREATE INDEX ix_patients_patient_id ON patients (patient_id);
```

## 2. Vitals 테이블
환자의 시계열 생체 신호 데이터를 저장합니다. `(patient_id, recorded_at, vital_type)` 복합 유니크 제약조건을 통해 UPSERT 기준을 정의합니다.

```sql
CREATE TABLE vitals (
    id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    vital_type VARCHAR NOT NULL,
    value FLOAT NOT NULL,
    recorded_at DATETIME NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY(patient_id) REFERENCES patients (id),
    CONSTRAINT uq_vital_patient_record_type UNIQUE (patient_id, recorded_at, vital_type),
    CONSTRAINT check_vital_type_valid CHECK (vital_type IN ('HR', 'RR', 'SBP', 'DBP', 'SpO2', 'BT'))
);

CREATE INDEX ix_vitals_patient_id ON vitals (patient_id);
```
