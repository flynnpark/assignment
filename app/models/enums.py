from enum import StrEnum


class RiskLevel(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class VitalType(StrEnum):
    HR = "HR"
    RR = "RR"
    SBP = "SBP"
    DBP = "DBP"
    SpO2 = "SpO2"
    BT = "BT"


class Gender(StrEnum):
    MALE = "M"
    FEMALE = "F"
