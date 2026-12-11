import json
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db, parse_json_field
from ..services.ml_service import ml_service
from ..utils.validators import validate_float_range

crop_bp = Blueprint("crop", __name__, url_prefix="/api/crop")


@crop_bp.post("/recommend")
@jwt_required()
def recommend_crop():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        n = validate_float_range(data, "nitrogen", 0, 200, "Nitrogen (N)")
        p = validate_float_range(data, "phosphorus", 0, 200, "Phosphorus (P)")
        k = validate_float_range(data, "potassium", 0, 250, "Potassium (K)")
        temp = validate_float_range(data, "temperature", -5, 55, "Temperature (°C)")
        humidity = validate_float_range(data, "humidity", 0, 100, "Humidity (%)")
        ph = validate_float_range(data, "ph", 3.0, 10.0, "Soil pH")
        rainfall = validate_float_range(data, "rainfall", 0, 500, "Rainfall (mm)")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    res = ml_service.predict_crop(n, p, k, temp, humidity, ph, rainfall)
    rec_id = db.execute(
        """INSERT INTO crop_predictions
           (user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall,
            recommended_crop, confidence, top_alternatives, explanation)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id, n, p, k, temp, humidity, ph, rainfall,
            res["recommended_crop"], res["confidence"],
            json.dumps(res["top_alternatives"]), res["explanation"],
        ),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "CROP_RECOMMENDATION", "crop", f"Recommended {res['recommended_crop']} ({res['confidence']}%)"),
    )
    row = db.query_one("SELECT * FROM crop_predictions WHERE id = ?", (rec_id,))
    row["top_alternatives"] = parse_json_field(row.get("top_alternatives"), [])
    return jsonify({"prediction": row}), 200


@crop_bp.get("/history")
@jwt_required()
def crop_history():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM crop_predictions WHERE user_id = ? ORDER BY created_at DESC LIMIT 30",
        (user_id,),
    )
    for r in rows:
        r["top_alternatives"] = parse_json_field(r.get("top_alternatives"), [])
    return jsonify({"history": rows}), 200


@crop_bp.get("/catalog")
@jwt_required()
def crop_catalog():
    crops = db.query_all("SELECT * FROM crop_catalog ORDER BY name ASC")
    return jsonify({"crops": crops}), 200
