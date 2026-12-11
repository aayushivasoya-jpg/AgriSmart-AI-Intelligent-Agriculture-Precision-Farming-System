from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from ..extensions import Base


class FertilizerRecommendation(Base):
    __tablename__ = "fertilizer_recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    crop: Mapped[str] = mapped_column(String(80), nullable=False)
    soil_type: Mapped[str] = mapped_column(String(60), nullable=False)
    nitrogen: Mapped[float] = mapped_column(Float, nullable=False)
    phosphorus: Mapped[float] = mapped_column(Float, nullable=False)
    potassium: Mapped[float] = mapped_column(Float, nullable=False)
    ph: Mapped[float] = mapped_column(Float, nullable=False)
    moisture: Mapped[float] = mapped_column(Float, nullable=False)
    recommended_fertilizer: Mapped[str] = mapped_column(String(100), nullable=False)
    dosage_kg_per_ha: Mapped[float] = mapped_column(Float, nullable=False)
    nutrient_status: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    application_guide: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "crop": self.crop,
            "soil_type": self.soil_type,
            "nitrogen": self.nitrogen,
            "phosphorus": self.phosphorus,
            "potassium": self.potassium,
            "ph": self.ph,
            "moisture": self.moisture,
            "recommended_fertilizer": self.recommended_fertilizer,
            "dosage_kg_per_ha": self.dosage_kg_per_ha,
            "nutrient_status": self.nutrient_status or {},
            "application_guide": self.application_guide,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
