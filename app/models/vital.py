from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin
from app.models.enums import VitalType


class VitalModel(Base, TimestampMixin):
    __tablename__ = "vitals"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("patients.id"), nullable=False, index=True)
    vital_type: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    patient = relationship("PatientModel", back_populates="vitals")

    __mapper_args__ = {"version_id_col": version}
    __table_args__ = (
        UniqueConstraint("patient_id", "recorded_at", "vital_type", name="uq_vital_patient_record_type"),
        CheckConstraint(
            f"vital_type IN ({', '.join([f"'{t}'" for t in VitalType])})",
            name="check_vital_type_valid",
        ),
    )
