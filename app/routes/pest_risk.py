from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..utils.validators import validate_float_range, validate_required_str

pest_risk_bp = Blueprint("pest_risk", __name__, url_prefix="/api/pest-risk")


@pest_risk_bp.post("/predict")
@jwt_required()
def predict_pest_risk():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        crop = validate_required_str(data, "crop", "Crop")
        temp = validate_float_range(data, "temperature", -5, 55, "Temperature (°C)")
        humidity = validate_float_range(data, "humidity", 0, 100, "Humidity (%)")
        rainfall = validate_float_range(data, "rainfall_mm", 0, 500, "Rainfall (mm)")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    # Weather-driven epidemiological risk index (informational estimate, not confirmed diagnosis)
    fungal_score = 0
    if humidity >= 80:
        fungal_score += 45
    elif humidity >= 65:
        fungal_score += 25
    if 18 <= temp <= 30:
        fungal_score += 30
    if rainfall >= 15:
        fungal_score += 25
    elif rainfall >= 3:
        fungal_score += 12

    insect_score = 0
    if temp >= 28 and humidity < 65:
        insect_score += 50
    elif temp >= 24:
        insect_score += 25
    if rainfall < 5:
        insect_score += 25

    overall = max(fungal_score, insect_score)
    if overall >= 70:
        risk_level = "High"
    elif overall >= 40:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    likely_threats = []
    if fungal_score >= 50:
        likely_threats.append("Fungal Blight / Leaf Spot / Blast risk elevated by humid conditions")
    if insect_score >= 50:
        likely_threats.append("Sucking Pests (Aphids, Whitefly, Thrips) favored by warm dry weather")
    if not likely_threats:
        likely_threats.append("No major weather-triggered pest outbreak indicated")

    prevention = (
        "Perform field scouting every 3 days, use yellow/pheromone sticky traps, ensure good air circulation, "
        "and consult an agriculture expert before chemical spraying."
    )

    if risk_level == "High":
        db.execute(
            """INSERT INTO notifications (user_id, title, message, severity, category)
               VALUES (?, ?, ?, 'warning', 'pest_risk')""",
            (user_id, f"High Pest/Disease Risk for {crop}", likely_threats[0]),
        )

    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, 'PEST_RISK_ASSESSMENT', 'pest_risk', ?)",
        (user_id, f"{crop}: {risk_level} ({overall}/100)"),
    )

    return jsonify({
        "assessment": {
            "crop": crop,
            "risk_level": risk_level,
            "risk_score": min(100, overall),
            "fungal_risk_score": min(100, fungal_score),
            "insect_risk_score": min(100, insect_score),
            "likely_threats": likely_threats,
            "prevention_recommendations": prevention,
            "disclaimer": "Weather-based risk estimate only; not a substitute for physical crop inspection or laboratory diagnosis.",
        }
    }), 200
