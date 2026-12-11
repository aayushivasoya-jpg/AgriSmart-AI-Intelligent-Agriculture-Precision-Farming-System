import os
import uuid
from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from werkzeug.utils import secure_filename
from ..db import db
from ..services.ml_service import DISEASE_KNOWLEDGE, ml_service

disease_bp = Blueprint("disease", __name__, url_prefix="/api/disease")
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp"}


@disease_bp.post("/detect")
@jwt_required()
def detect_disease():
    user_id = int(get_jwt_identity())
    if "image" not in request.files:
        return jsonify({"error": "Please upload a crop leaf image file ('image')."}), 400

    file = request.files["image"]
    if not file or not file.filename:
        return jsonify({"error": "No image file selected."}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXT:
        return jsonify({"error": "Unsupported image format. Please upload PNG, JPG, JPEG, or WEBP."}), 400

    os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], safe_name)
    file.save(save_path)

    try:
        res = ml_service.detect_disease(save_path)
    except Exception as err:
        return jsonify({"error": f"Failed to analyze image: {err}"}), 400

    crop_type = (request.form.get("crop_type") or "").strip() or None
    rep_id = db.execute(
        """INSERT INTO disease_reports
           (user_id, image_filename, crop_type, detected_disease, confidence, severity, treatment_advice, prevention_tips)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id, safe_name, crop_type, res["detected_disease"],
            res["confidence"], res["severity"], res["treatment_advice"], res["prevention_tips"],
        ),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "DISEASE_DETECTION", "disease", f"Detected {res['detected_disease']} ({res['confidence']}%)"),
    )
    row = db.query_one("SELECT * FROM disease_reports WHERE id = ?", (rep_id,))
    return jsonify({"report": row}), 200


@disease_bp.get("/history")
@jwt_required()
def disease_history():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM disease_reports WHERE user_id = ? ORDER BY created_at DESC LIMIT 30",
        (user_id,),
    )
    return jsonify({"history": rows}), 200


@disease_bp.get("/classes")
@jwt_required()
def disease_classes():
    return jsonify({"classes": [k.replace("_", " ") for k in DISEASE_KNOWLEDGE.keys()]}), 200
