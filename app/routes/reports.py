from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


@reports_bp.get("/summary")
@jwt_required()
def full_report():
    user_id = int(get_jwt_identity())
    user = db.query_one(
        "SELECT id, full_name, email, role, phone, location, farm_size_hectares, created_at FROM users WHERE id = ?",
        (user_id,),
    )
    return jsonify({
        "farmer": user,
        "crop_predictions": db.query_all("SELECT * FROM crop_predictions WHERE user_id = ? ORDER BY id DESC LIMIT 15", (user_id,)),
        "yield_predictions": db.query_all("SELECT * FROM yield_predictions WHERE user_id = ? ORDER BY id DESC LIMIT 15", (user_id,)),
        "disease_reports": db.query_all("SELECT * FROM disease_reports WHERE user_id = ? ORDER BY id DESC LIMIT 15", (user_id,)),
        "fertilizer_recommendations": db.query_all("SELECT * FROM fertilizer_recommendations WHERE user_id = ? ORDER BY id DESC LIMIT 15", (user_id,)),
        "irrigation_schedules": db.query_all("SELECT * FROM irrigation_schedules WHERE user_id = ? ORDER BY id DESC LIMIT 15", (user_id,)),
        "profit_reports": db.query_all("SELECT * FROM profit_reports WHERE user_id = ? ORDER BY id DESC LIMIT 15", (user_id,)),
        "farms": db.query_all("SELECT * FROM farms WHERE user_id = ? ORDER BY id DESC", (user_id,)),
    }), 200
