from enum import StrEnum


class RiskLevel(StrEnum):
    """위험 등급 (Risk Level)"""

    LOW = "LOW"  # 충족 조건 0개: 위험도 낮음
    MEDIUM = "MEDIUM"  # 충족 조건 1~2개: 위험도 보통
    HIGH = "HIGH"  # 충족 조건 3개 이상: 위험도 높음


class VitalType(StrEnum):
    """생체 신호 유형 (Vital Type)"""

    HR = "HR"  # 심박수 (Heart Rate), 단위: bpm
    RR = "RR"  # 호흡수 (Respiratory Rate), 단위: breaths/min
    SBP = "SBP"  # 수축기 혈압 (Systolic Blood Pressure), 단위: mmHg
    DBP = "DBP"  # 이완기 혈압 (Diastolic Blood Pressure), 단위: mmHg
    SpO2 = "SpO2"  # 산소포화도 (Oxygen Saturation), 단위: %
    BT = "BT"  # 체온 (Body Temperature), 단위: ℃


class Gender(StrEnum):
    """성별 (Gender)"""

    MALE = "M"  # 남성
    FEMALE = "F"  # 여성
