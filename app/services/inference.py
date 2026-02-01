from datetime import datetime, timedelta

from fastapi import HTTPException, status

from app.core.config import Settings
from app.dto.inference import VitalRiskDTO
from app.models.enums import RiskLevel, VitalType
from app.repositories.patient import PatientRepository
from app.repositories.vital import VitalRepository


class InferenceService:
    def __init__(
        self,
        vital_repository: VitalRepository,
        patient_repository: PatientRepository,
        settings: Settings,
    ) -> None:
        self.vital_repository = vital_repository
        self.patient_repository = patient_repository
        self.settings = settings

    async def calculate_vital_risk(self, patient_id: str) -> VitalRiskDTO:
        patient = await self.patient_repository.get_by_patient_id(patient_id)
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Patient not found.",
            )

        now = datetime.now()
        start_at = now - timedelta(hours=self.settings.vital_risk_time_window_hours)

        vitals = await self.vital_repository.get_vitals_by_patient(patient_id=patient_id, from_at=start_at, to_at=now)

        averages: dict[str, float] = {}
        target_types = {VitalType.HR, VitalType.SBP, VitalType.SpO2}
        counts: dict[str, int] = dict.fromkeys(target_types, 0)
        sums: dict[str, float] = dict.fromkeys(target_types, 0.0)

        for v in vitals:
            if v.vital_type in target_types:
                sums[v.vital_type] += v.value
                counts[v.vital_type] += 1

        for t in target_types:
            if counts[t] > 0:
                averages[t] = round(sums[t] / counts[t], 1)

        triggered_rules: list[str] = []
        if averages.get(VitalType.HR, 0) > 120:
            triggered_rules.append("HR > 120")
        if averages.get(VitalType.SBP, 200) < 90:
            triggered_rules.append("SBP < 90")
        if averages.get(VitalType.SpO2, 100) < 90:
            triggered_rules.append("SpO2 < 90")

        rule_count = len(triggered_rules)
        if rule_count == 0:
            risk_level = RiskLevel.LOW
        elif rule_count <= 2:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.HIGH

        return VitalRiskDTO(
            patient_id=patient_id,
            risk_level=risk_level,
            triggered_rules=triggered_rules,
            vital_averages=averages,
            data_points_analyzed=len(vitals),
            time_range={"from": start_at, "to": now},
            evaluated_at=now,
        )
