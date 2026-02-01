# 낙관적 락 (Optimistic Lock) 설계 및 동작 설명

## 1. 설계 목적
동시성 환경에서 다수의 요청이 동일한 데이터를 수정하려 할 때 발생할 수 있는 **Dirty Write(분실된 업데이트)** 문제를 방지하고, 데이터의 정합성을 보장하기 위해 도입되었습니다.

## 2. 동작 원리
1.  **버전 관리**: 모든 데이터 레코드에 `version` 필드를 포함합니다.
2.  **버전 비교**: 업데이트 요청 시, 클라이언트가 알고 있는 `version`과 DB의 현재 `version`이 일치하는지 확인합니다.
3.  **버전 증가**: 업데이트 성공 시 `version`을 자동으로 1 증가시킵니다.
4.  **충돌 처리**: 버전이 불일치할 경우 `409 Conflict` 예외를 발생시켜 사용자에게 데이터가 변경되었음을 알립니다.

## 3. 구현 세부 사항
- **SQLAlchemy `version_id_col`**: ORM 레벨에서 자동 버전 관리를 지원하도록 각 모델에 `__mapper_args__ = {"version_id_col": version}`을 설정했습니다.
- **명시적 검증**: 서비스 레이어에서 비즈니스 로직 수행 전 현재 버전과 요청 버전을 1차 비교하여 불필요한 DB 접근을 최소화합니다.
- **예외 변환**: `StaleDataError`(SQLAlchemy) 발생 시 `ConflictError`(Domain Exception)로 변환하여 전역 에러 핸들러를 통해 일관된 응답을 제공합니다.

## 4. 적용 지점
- **환자 정보 수정 API**: `PUT /api/v1/patients/{patient_id}`
- **Vital 데이터 저장/수정 API**: `POST /api/v1/vitals` (UPDATE 시나리오 발생 시)
