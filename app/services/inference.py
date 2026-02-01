from datetime import datetime, timedelta

from app.core.config import Settings
from app.core.exceptions import EntityNotFoundError
from app.dto.inference import VitalRiskDTO
from app.dto.vital import VitalDTO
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
        await self._ensure_patient_exists(patient_id)

        vitals, start_at, now = await self._prepare_data(patient_id)
        averages, rules, level = self._analyze(vitals)

        return VitalRiskDTO(
            patient_id=patient_id,
            risk_level=level,
            triggered_rules=rules,
            vital_averages=averages,
            data_points_analyzed=len(vitals),
            time_range={"from": start_at, "to": now},
            evaluated_at=now,
        )

    async def _ensure_patient_exists(self, patient_id: str) -> None:
        if not await self.patient_repository.get_by_patient_id(patient_id):
            raise EntityNotFoundError("환자 정보를 찾을 수 없습니다.")

    async def _prepare_data(self, patient_id: str) -> tuple[list[VitalDTO], datetime, datetime]:
        now = datetime.now()
        start_at = now - timedelta(hours=self.settings.vital_risk_time_window_hours)
        vitals = await self.vital_repository.get_vitals_by_patient(patient_id=patient_id, from_at=start_at, to_at=now)
        return vitals, start_at, now

    def _analyze(self, vitals: list[VitalDTO]) -> tuple[dict[str, float], list[str], RiskLevel]:
        averages = self._calculate_averages(vitals)
        rules = self._evaluate_rules(averages)
        level = self._determine_level(len(rules))
        return averages, rules, level

    def _calculate_averages(self, vitals: list[VitalDTO]) -> dict[str, float]:
        targets = {VitalType.HR, VitalType.SBP, VitalType.SpO2}
        sums: dict[str, float] = {t.value: 0.0 for t in targets}
        counts: dict[str, int] = {t.value: 0 for t in targets}

        for v in vitals:
            if v.vital_type in targets:
                sums[v.vital_type] += v.value
                counts[v.vital_type] += 1

        return {t: round(sums[t] / counts[t], 1) for t in sums if counts[t] > 0}

    def _evaluate_rules(self, averages: dict[str, float]) -> list[str]:
        rule_configs = [
            (VitalType.HR.value, 120, ">", "HR > 120"),
            (VitalType.SBP.value, 90, "<", "SBP < 90"),
            (VitalType.SpO2.value, 90, "<", "SpO2 < 90"),
        ]

        triggered = []
        for v_type, threshold, op, label in rule_configs:
            val = averages.get(v_type)
            if val is not None and ((op == ">" and val > threshold) or (op == "<" and val < threshold)):
                triggered.append(label)
        return triggered

    def _determine_level(self, count: int) -> RiskLevel:
        if count >= 3:
            return RiskLevel.HIGH
        return RiskLevel.MEDIUM if count >= 1 else RiskLevel.LOW
