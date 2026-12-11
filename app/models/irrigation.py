from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from ..extensions import Base


class IrrigationSchedule(Base):
    __tablename__ = "irrigation_schedules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    crop: Mapped[str] = mapped_column(String(80), nullable=False)
    soil_type: Mapped[str] = mapped_column(String(60), nullable=False)
    soil_moisture: Mapped[float] = mapped_column(Float, nullable=False)
    temperature: Mapped[float] = mapped_column(Float, nullable=False)
    humidity: Mapped[float] = mapped_column(Float, nullable=False)
    rainfall_forecast_mm: Mapped[float] = mapped_column(Float, nullable=False)
    growth_stage: Mapped[str] = mapped_column(String(60), nullable=False)
    irrigation_needed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    recommended_water_mm: Mapped[float] = mapped_column(Float, nullable=False)
    frequency_days: Mapped[int] = mapped_column(Integer, nullable=False)
    best_time_of_day: Mapped[str] = mapped_column(String(60), nullable=False)
    schedule_notes: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="scheduled")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "crop": self.crop,
            "soil_type": self.soil_type,
            "soil_moisture": self.soil_moisture,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "rainfall_forecast_mm": self.rainfall_forecast_mm,
            "growth_stage": self.growth_stage,
            "irrigation_needed": self.irrigation_needed,
            "recommended_water_mm": self.recommended_water_mm,
            "frequency_days": self.frequency_days,
            "best_time_of_day": self.best_time_of_day,
            "schedule_notes": self.schedule_notes,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
