from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..utils.decorators import role_required
from ..utils.validators import validate_required_str

expert_bp = Blueprint("expert", __name__, url_prefix="/api/expert")


@expert_bp.get("/cases")
@role_required("expert", "admin")
def list_cases():
    """List recent farmer disease scans and crop predictions for expert review."""
    diseases = db.query_all(
        """SELECT d.*, u.full_name AS farmer_name, u.location AS farmer_location
           FROM disease_reports d
           JOIN users u ON d.user_id = u.id
           ORDER BY d.id DESC LIMIT 20"""
    )
    crops = db.query_all(
        """SELECT c.*, u.full_name AS farmer_name, u.location AS farmer_location
           FROM crop_predictions c
           JOIN users u ON c.user_id = u.id
           ORDER BY c.id DESC LIMIT 20"""
    )
    reviews = db.query_all(
        """SELECT r.*, u.full_name AS expert_name
           FROM expert_reviews r
           JOIN users u ON r.expert_id = u.id
           ORDER BY r.id DESC LIMIT 30"""
    )
    return jsonify({"diseases": diseases, "crops": crops, "reviews": reviews}), 200


@expert_bp.post("/reviews")
@role_required("expert", "admin")
def post_review():
    expert_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        target_type = validate_required_str(data, "target_type", "Target type")
        advisory_note = validate_required_str(data, "advisory_note", "Advisory note")
        target_id = int(data.get("target_id") or 0)
    except (ValueError, TypeError) as err:
        return jsonify({"error": str(err)}), 400

    rid = db.execute(
        "INSERT INTO expert_reviews (expert_id, target_type, target_id, advisory_note) VALUES (?, ?, ?, ?)",
        (expert_id, target_type, target_id, advisory_note),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, 'EXPERT_ADVISORY_ADDED', 'expert', ?)",
        (expert_id, f"{target_type} #{target_id}"),
    )
    row = db.query_one(
        """SELECT r.*, u.full_name AS expert_name
           FROM expert_reviews r JOIN users u ON r.expert_id = u.id WHERE r.id = ?""",
        (rid,),
    )
    return jsonify({"review": row}), 201
