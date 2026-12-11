from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..services.ml_service import ml_service
from ..utils.validators import validate_float_range, validate_required_str

yield_bp = Blueprint("yield", __name__, url_prefix="/api/yield")


@yield_bp.post("/predict")
@jwt_required()
def predict_yield():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        crop = validate_required_str(data, "crop", "Crop")
        region = validate_required_str(data, "region", "Region")
        season = validate_required_str(data, "season", "Season")
        area = validate_float_range(data, "area_hectares", 0.1, 10000, "Area (hectares)")
        rainfall = validate_float_range(data, "rainfall_mm", 0, 5000, "Rainfall (mm)")
        temp = validate_float_range(data, "temperature_c", -5, 55, "Temperature (°C)")
        fert = validate_float_range(data, "fertilizer_kg_per_ha", 0, 1000, "Fertilizer (kg/ha)")
        pest = validate_float_range(data, "pesticide_kg_per_ha", 0, 100, "Pesticide (kg/ha)")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    res = ml_service.predict_yield(crop, region, season, area, rainfall, temp, fert, pest)
    rec_id = db.execute(
        """INSERT INTO yield_predictions
           (user_id, crop, region, season, area_hectares, rainfall_mm, temperature_c,
            fertilizer_kg_per_ha, pesticide_kg_per_ha, predicted_yield_ton_per_ha,
            total_expected_production_tons, explanation)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id, crop, region, season, area, rainfall, temp,
            fert, pest, res["predicted_yield_ton_per_ha"],
            res["total_expected_production_tons"], res["explanation"],
        ),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "YIELD_PREDICTION", "yield", f"{crop} ({area} ha) -> {res['total_expected_production_tons']} tons"),
    )
    row = db.query_one("SELECT * FROM yield_predictions WHERE id = ?", (rec_id,))
    return jsonify({"prediction": row}), 200


@yield_bp.get("/history")
@jwt_required()
def yield_history():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM yield_predictions WHERE user_id = ? ORDER BY created_at DESC LIMIT 30",
        (user_id,),
    )
    return jsonify({"history": rows}), 200
