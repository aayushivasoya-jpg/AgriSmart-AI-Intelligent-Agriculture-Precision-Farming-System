from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from ..extensions import Base


class YieldPrediction(Base):
    __tablename__ = "yield_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    crop: Mapped[str] = mapped_column(String(80), nullable=False)
    region: Mapped[str] = mapped_column(String(100), nullable=False)
    season: Mapped[str] = mapped_column(String(60), nullable=False)
    area_hectares: Mapped[float] = mapped_column(Float, nullable=False)
    rainfall_mm: Mapped[float] = mapped_column(Float, nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    fertilizer_kg_per_ha: Mapped[float] = mapped_column(Float, nullable=False)
    pesticide_kg_per_ha: Mapped[float] = mapped_column(Float, nullable=False)
    predicted_yield_ton_per_ha: Mapped[float] = mapped_column(Float, nullable=False)
    total_expected_production_tons: Mapped[float] = mapped_column(Float, nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "crop": self.crop,
            "region": self.region,
            "season": self.season,
            "area_hectares": self.area_hectares,
            "rainfall_mm": self.rainfall_mm,
            "temperature_c": self.temperature_c,
            "fertilizer_kg_per_ha": self.fertilizer_kg_per_ha,
            "pesticide_kg_per_ha": self.pesticide_kg_per_ha,
            "predicted_yield_ton_per_ha": self.predicted_yield_ton_per_ha,
            "total_expected_production_tons": self.total_expected_production_tons,
            "explanation": self.explanation,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
