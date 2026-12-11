from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from ..extensions import Base


class DiseaseReport(Base):
    __tablename__ = "disease_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    image_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    crop_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    detected_disease: Mapped[str] = mapped_column(String(120), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(40), nullable=False)
    treatment_advice: Mapped[str] = mapped_column(Text, nullable=False)
    prevention_tips: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "image_filename": self.image_filename,
            "crop_type": self.crop_type,
            "detected_disease": self.detected_disease,
            "confidence": self.confidence,
            "severity": self.severity,
            "treatment_advice": self.treatment_advice,
            "prevention_tips": self.prevention_tips,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
