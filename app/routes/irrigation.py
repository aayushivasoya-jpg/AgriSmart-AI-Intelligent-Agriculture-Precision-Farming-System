from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..utils.validators import validate_float_range, validate_required_str

irrigation_bp = Blueprint("irrigation", __name__, url_prefix="/api/irrigation")

CROP_MOISTURE_THRESHOLD = {
    "Rice": 70.0, "Sugarcane": 60.0, "Banana": 62.0, "Papaya": 58.0,
    "Tomato": 55.0, "Potato": 55.0, "Onion": 52.0, "Brinjal": 54.0, "Okra": 50.0,
    "Cabbage": 58.0, "Cauliflower": 58.0, "Chilli": 52.0, "Spinach": 56.0,
    "Cucumber": 58.0, "Bitter Gourd": 52.0, "Bottle Gourd": 54.0, "Carrot": 52.0, "Peas": 48.0,
    "Mango": 45.0, "Apple": 50.0, "Grapes": 48.0, "Orange": 48.0, "Pomegranate": 44.0,
    "Watermelon": 52.0, "Muskmelon": 50.0, "Guava": 46.0, "Coconut": 55.0, "Lemon": 46.0,
    "Maize": 48.0, "Wheat": 45.0, "Cotton": 42.0, "Soybean": 45.0, "Chickpea": 38.0,
    "Groundnut": 42.0, "Mustard": 40.0, "Turmeric": 56.0, "Ginger": 58.0, "Garlic": 50.0,
}


def _compute_irrigation_plan(
    crop: str,
    soil_type: str,
    moisture: float,
    temp: float,
    humidity: float,
    rain_forecast: float,
    growth_stage: str,
) -> dict:
    threshold = CROP_MOISTURE_THRESHOLD.get(crop, 50.0)
    if growth_stage.lower() in ("flowering", "fruiting", "grain filling"):
        threshold += 5.0

    soil_factor = {"Sandy": 1.2, "Loamy": 1.0, "Clayey": 0.85, "Black": 0.9, "Red": 1.1, "Alluvial": 1.0}.get(soil_type, 1.0)
    et_factor = 1.0 + max(0.0, (temp - 25.0) * 0.03) - max(0.0, (humidity - 60.0) * 0.005)

    deficit = max(0.0, threshold - moisture)
    effective_rain = rain_forecast * 0.75
    raw_water_mm = max(0.0, (deficit * 0.8 * soil_factor * et_factor) - effective_rain)

    irrigation_needed = raw_water_mm >= 4.0 and rain_forecast < 15.0
    water_mm = round(raw_water_mm, 1) if irrigation_needed else 0.0

    if not irrigation_needed:
        freq_days = 5 if rain_forecast >= 10.0 else 4
        best_time = "Hold / Monitor"
        notes = (
            f"Soil moisture ({moisture}%) is sufficient for {crop} ({growth_stage} stage) "
            f"with {rain_forecast} mm forecasted rain. Skip irrigation to avoid waterlogging."
        )
    else:
        freq_days = 2 if (soil_type == "Sandy" or temp > 33) else 3
        best_time = "Early Morning (05:30 - 08:00)" if temp >= 26 else "Morning (07:00 - 09:30)"
        notes = (
            f"Apply {water_mm} mm via drip/furrow irrigation every {freq_days} days. "
            f"{soil_type} soil with {moisture}% moisture is below {threshold:.0f}% target for {crop}."
        )

    return {
        "irrigation_needed": irrigation_needed,
        "recommended_water_mm": water_mm,
        "frequency_days": freq_days,
        "best_time_of_day": best_time,
        "schedule_notes": notes,
    }


@irrigation_bp.post("/recommend")
@jwt_required()
def recommend_irrigation():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        crop = validate_required_str(data, "crop", "Crop")
        soil_type = validate_required_str(data, "soil_type", "Soil type")
        growth_stage = validate_required_str(data, "growth_stage", "Growth stage")
        moisture = validate_float_range(data, "soil_moisture", 0, 100, "Soil Moisture (%)")
        temp = validate_float_range(data, "temperature", -5, 55, "Temperature (°C)")
        humidity = validate_float_range(data, "humidity", 0, 100, "Humidity (%)")
        rain = validate_float_range(data, "rainfall_forecast_mm", 0, 500, "Rainfall Forecast (mm)")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    plan = _compute_irrigation_plan(crop, soil_type, moisture, temp, humidity, rain, growth_stage)
    rec_id = db.execute(
        """INSERT INTO irrigation_schedules
           (user_id, crop, soil_type, soil_moisture, temperature, humidity, rainfall_forecast_mm,
            growth_stage, irrigation_needed, recommended_water_mm, frequency_days, best_time_of_day, schedule_notes, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'scheduled')""",
        (
            user_id, crop, soil_type, moisture, temp, humidity, rain, growth_stage,
            1 if plan["irrigation_needed"] else 0, plan["recommended_water_mm"],
            plan["frequency_days"], plan["best_time_of_day"], plan["schedule_notes"],
        ),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "IRRIGATION_SCHEDULE", "irrigation", f"{crop}: {plan['recommended_water_mm']} mm"),
    )
    row = db.query_one("SELECT * FROM irrigation_schedules WHERE id = ?", (rec_id,))
    row["irrigation_needed"] = bool(row["irrigation_needed"])
    return jsonify({"schedule": row}), 200


@irrigation_bp.get("/history")
@jwt_required()
def irrigation_history():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM irrigation_schedules WHERE user_id = ? ORDER BY created_at DESC LIMIT 30",
        (user_id,),
    )
    for r in rows:
        r["irrigation_needed"] = bool(r["irrigation_needed"])
    return jsonify({"history": rows}), 200


@irrigation_bp.patch("/<int:schedule_id>/status")
@jwt_required()
def update_schedule_status(schedule_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    status = str(data.get("status", "")).strip().lower()
    if status not in ("scheduled", "completed", "skipped"):
        return jsonify({"error": "Status must be 'scheduled', 'completed', or 'skipped'."}), 400

    row = db.query_one("SELECT id FROM irrigation_schedules WHERE id = ? AND user_id = ?", (schedule_id, user_id))
    if not row:
        return jsonify({"error": "Schedule not found"}), 404

    db.execute("UPDATE irrigation_schedules SET status = ? WHERE id = ?", (status, schedule_id))
    updated = db.query_one("SELECT * FROM irrigation_schedules WHERE id = ?", (schedule_id,))
    updated["irrigation_needed"] = bool(updated["irrigation_needed"])
    return jsonify({"schedule": updated}), 200
