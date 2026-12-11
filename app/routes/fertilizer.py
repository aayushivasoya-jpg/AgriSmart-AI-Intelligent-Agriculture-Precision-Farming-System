import json
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db, parse_json_field
from ..services.ml_service import ml_service
from ..utils.validators import validate_float_range, validate_required_str

fertilizer_bp = Blueprint("fertilizer", __name__, url_prefix="/api/fertilizer")


@fertilizer_bp.post("/recommend")
@jwt_required()
def recommend_fertilizer():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        crop = validate_required_str(data, "crop", "Crop")
        soil_type = validate_required_str(data, "soil_type", "Soil type")
        n = validate_float_range(data, "nitrogen", 0, 200, "Nitrogen (N)")
        p = validate_float_range(data, "phosphorus", 0, 200, "Phosphorus (P)")
        k = validate_float_range(data, "potassium", 0, 250, "Potassium (K)")
        ph = validate_float_range(data, "ph", 3.0, 10.0, "Soil pH")
        moisture = validate_float_range(data, "moisture", 0, 100, "Soil Moisture (%)")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    res = ml_service.recommend_fertilizer(crop, soil_type, n, p, k, ph, moisture)
    rec_id = db.execute(
        """INSERT INTO fertilizer_recommendations
           (user_id, crop, soil_type, nitrogen, phosphorus, potassium, ph, moisture,
            recommended_fertilizer, dosage_kg_per_ha, nutrient_status, application_guide)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id, crop, soil_type, n, p, k, ph, moisture,
            res["recommended_fertilizer"], res["dosage_kg_per_ha"],
            json.dumps(res["nutrient_status"]), res["application_guide"],
        ),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "FERTILIZER_RECOMMENDATION", "fertilizer", f"{crop} ({soil_type}) -> {res['recommended_fertilizer']}"),
    )
    row = db.query_one("SELECT * FROM fertilizer_recommendations WHERE id = ?", (rec_id,))
    row["nutrient_status"] = parse_json_field(row.get("nutrient_status"), {})
    return jsonify({"recommendation": row}), 200


@fertilizer_bp.get("/history")
@jwt_required()
def fertilizer_history():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM fertilizer_recommendations WHERE user_id = ? ORDER BY created_at DESC LIMIT 30",
        (user_id,),
    )
    for r in rows:
        r["nutrient_status"] = parse_json_field(r.get("nutrient_status"), {})
    return jsonify({"history": rows}), 200
