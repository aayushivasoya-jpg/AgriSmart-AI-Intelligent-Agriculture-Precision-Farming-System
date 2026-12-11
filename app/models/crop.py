from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from ..extensions import Base


class CropCatalog(Base):
    __tablename__ = "crop_catalog"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    season: Mapped[str] = mapped_column(String(60), nullable=False)
    ideal_n_min: Mapped[float] = mapped_column(Float, nullable=False)
    ideal_n_max: Mapped[float] = mapped_column(Float, nullable=False)
    ideal_p_min: Mapped[float] = mapped_column(Float, nullable=False)
    ideal_p_max: Mapped[float] = mapped_column(Float, nullable=False)
    ideal_k_min: Mapped[float] = mapped_column(Float, nullable=False)
    ideal_k_max: Mapped[float] = mapped_column(Float, nullable=False)
    ideal_ph_min: Mapped[float] = mapped_column(Float, nullable=False)
    ideal_ph_max: Mapped[float] = mapped_column(Float, nullable=False)
    water_requirement_mm: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "season": self.season,
            "ideal_n_min": self.ideal_n_min,
            "ideal_n_max": self.ideal_n_max,
            "ideal_p_min": self.ideal_p_min,
            "ideal_p_max": self.ideal_p_max,
            "ideal_k_min": self.ideal_k_min,
            "ideal_k_max": self.ideal_k_max,
            "ideal_ph_min": self.ideal_ph_min,
            "ideal_ph_max": self.ideal_ph_max,
            "water_requirement_mm": self.water_requirement_mm,
            "description": self.description,
        }


class CropPrediction(Base):
    __tablename__ = "crop_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    nitrogen: Mapped[float] = mapped_column(Float, nullable=False)
    phosphorus: Mapped[float] = mapped_column(Float, nullable=False)
    potassium: Mapped[float] = mapped_column(Float, nullable=False)
    temperature: Mapped[float] = mapped_column(Float, nullable=False)
    humidity: Mapped[float] = mapped_column(Float, nullable=False)
    ph: Mapped[float] = mapped_column(Float, nullable=False)
    rainfall: Mapped[float] = mapped_column(Float, nullable=False)
    recommended_crop: Mapped[str] = mapped_column(String(80), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    top_alternatives: Mapped[list | None] = mapped_column(JSON, nullable=True)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "nitrogen": self.nitrogen,
            "phosphorus": self.phosphorus,
            "potassium": self.potassium,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "ph": self.ph,
            "rainfall": self.rainfall,
            "recommended_crop": self.recommended_crop,
            "confidence": self.confidence,
            "top_alternatives": self.top_alternatives or [],
            "explanation": self.explanation,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
