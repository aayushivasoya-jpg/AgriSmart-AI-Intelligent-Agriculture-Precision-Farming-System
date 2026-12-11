import os
import pandas as pd
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity
from werkzeug.security import generate_password_hash
from ..db import db
from ..services.ml_service import ml_service
from ..utils.decorators import role_required
from ..utils.validators import validate_float_range, validate_required_str

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@admin_bp.get("/overview")
@role_required("admin")
def admin_overview():
    users = db.query_all(
        "SELECT id, full_name, email, role, phone, location, farm_size_hectares, is_active, created_at FROM users ORDER BY id DESC"
    )
    for u in users:
        u["is_active"] = bool(u["is_active"])

    crops = db.query_all("SELECT * FROM crop_catalog ORDER BY name ASC")
    logs = db.query_all(
        """SELECT a.*, u.email AS user_email
           FROM activity_logs a
           LEFT JOIN users u ON a.user_id = u.id
           ORDER BY a.id DESC LIMIT 40"""
    )

    datasets = []
    ds_dir = os.path.join(BASE_DIR, "datasets")
    for fname in ["crop_recommendation.csv", "crop_yield.csv", "fertilizer_recommendation.csv"]:
        fpath = os.path.join(ds_dir, fname)
        if os.path.exists(fpath):
            df = pd.read_csv(fpath)
            datasets.append({
                "name": fname,
                "rows": len(df),
                "columns": list(df.columns),
                "size_kb": round(os.path.getsize(fpath) / 1024, 1),
            })

    return jsonify({
        "users": users,
        "crops": crops,
        "logs": logs,
        "datasets": datasets,
        "model_metrics": ml_service.metrics,
    }), 200


@admin_bp.patch("/users/<int:target_id>/toggle")
@role_required("admin")
def toggle_user_status(target_id: int):
    admin_id = int(get_jwt_identity())
    if target_id == admin_id:
        return jsonify({"error": "You cannot deactivate your own admin account."}), 400
    user = db.query_one("SELECT id, is_active, email FROM users WHERE id = ?", (target_id,))
    if not user:
        return jsonify({"error": "User not found"}), 404
    new_state = 0 if user["is_active"] else 1
    db.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_state, target_id))
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (admin_id, "USER_STATUS_UPDATED", "admin", f"{user['email']} active={bool(new_state)}"),
    )
    return jsonify({"id": target_id, "is_active": bool(new_state)}), 200


@admin_bp.post("/crops")
@role_required("admin")
def add_crop():
    admin_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        name = validate_required_str(data, "name", "Crop name")
        season = validate_required_str(data, "season", "Season")
        n_min = validate_float_range(data, "ideal_n_min", 0, 200, "Ideal N min")
        n_max = validate_float_range(data, "ideal_n_max", 0, 250, "Ideal N max")
        p_min = validate_float_range(data, "ideal_p_min", 0, 200, "Ideal P min")
        p_max = validate_float_range(data, "ideal_p_max", 0, 250, "Ideal P max")
        k_min = validate_float_range(data, "ideal_k_min", 0, 250, "Ideal K min")
        k_max = validate_float_range(data, "ideal_k_max", 0, 300, "Ideal K max")
        ph_min = validate_float_range(data, "ideal_ph_min", 3.0, 10.0, "Ideal pH min")
        ph_max = validate_float_range(data, "ideal_ph_max", 3.0, 10.0, "Ideal pH max")
        water = validate_float_range(data, "water_requirement_mm", 50, 3000, "Water requirement (mm)")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    if db.query_one("SELECT id FROM crop_catalog WHERE LOWER(name) = LOWER(?)", (name,)):
        return jsonify({"error": "Crop already exists in catalog."}), 409

    cid = db.execute(
        """INSERT INTO crop_catalog
           (name, season, ideal_n_min, ideal_n_max, ideal_p_min, ideal_p_max,
            ideal_k_min, ideal_k_max, ideal_ph_min, ideal_ph_max, water_requirement_mm, description)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, season, n_min, n_max, p_min, p_max, k_min, k_max, ph_min, ph_max, water, data.get("description", "")),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (admin_id, "CROP_CATALOG_ADDED", "admin", f"Added crop {name}"),
    )
    crop = db.query_one("SELECT * FROM crop_catalog WHERE id = ?", (cid,))
    return jsonify({"crop": crop}), 201


@admin_bp.delete("/crops/<int:crop_id>")
@role_required("admin")
def delete_crop(crop_id: int):
    admin_id = int(get_jwt_identity())
    crop = db.query_one("SELECT name FROM crop_catalog WHERE id = ?", (crop_id,))
    if not crop:
        return jsonify({"error": "Crop not found"}), 404
    db.execute("DELETE FROM crop_catalog WHERE id = ?", (crop_id,))
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (admin_id, "CROP_CATALOG_DELETED", "admin", f"Deleted crop {crop['name']}"),
    )
    return jsonify({"message": "Crop removed"}), 200


@admin_bp.post("/users")
@role_required("admin")
def create_user():
    admin_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        full_name = validate_required_str(data, "full_name", "Full name")
        email = validate_required_str(data, "email", "Email").lower()
        password = validate_required_str(data, "password", "Password")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    role = str(data.get("role", "farmer")).strip().lower()
    if role not in ("farmer", "admin", "expert"):
        return jsonify({"error": "Role must be 'farmer', 'admin', or 'expert'."}), 400

    if db.query_one("SELECT id FROM users WHERE email = ?", (email,)):
        return jsonify({"error": "An account with this email already exists."}), 409

    phone = str(data.get("phone", "")).strip() or None
    location = str(data.get("location", "Gujarat, India")).strip() or "Gujarat, India"
    try:
        farm_size = float(data.get("farm_size_hectares") or 2.5)
    except (TypeError, ValueError):
        farm_size = 2.5

    new_id = db.execute(
        """INSERT INTO users (full_name, email, password_hash, role, phone, location, farm_size_hectares)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (full_name, email, generate_password_hash(password), role, phone, location, farm_size),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (admin_id, "ADMIN_CREATED_USER", "admin", f"Created {role} account: {email}"),
    )
    created = db.query_one(
        "SELECT id, full_name, email, role, phone, location, farm_size_hectares, is_active, created_at FROM users WHERE id = ?",
        (new_id,),
    )
    created["is_active"] = bool(created["is_active"])
    return jsonify({"user": created}), 201


@admin_bp.get("/database")
@role_required("admin")
def database_explorer():
    table_specs = [
        ("users", "SELECT id, full_name, email, role, phone, location, farm_size_hectares, is_active, created_at FROM users ORDER BY id DESC LIMIT 100"),
        ("crop_catalog", "SELECT * FROM crop_catalog ORDER BY id DESC LIMIT 100"),
        ("crop_predictions", "SELECT id, user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall, recommended_crop, confidence, created_at FROM crop_predictions ORDER BY id DESC LIMIT 100"),
        ("yield_predictions", "SELECT id, user_id, crop, region, season, area_hectares, rainfall_mm, temperature_c, fertilizer_kg_per_ha, predicted_yield_ton_per_ha, total_expected_production_tons, created_at FROM yield_predictions ORDER BY id DESC LIMIT 100"),
        ("disease_reports", "SELECT id, user_id, crop_type, detected_disease, confidence, severity, image_filename, created_at FROM disease_reports ORDER BY id DESC LIMIT 100"),
        ("fertilizer_recommendations", "SELECT id, user_id, crop, soil_type, nitrogen, phosphorus, potassium, ph, moisture, recommended_fertilizer, dosage_kg_per_ha, created_at FROM fertilizer_recommendations ORDER BY id DESC LIMIT 100"),
        ("irrigation_schedules", "SELECT id, user_id, crop, soil_type, soil_moisture, growth_stage, irrigation_needed, recommended_water_mm, frequency_days, status, created_at FROM irrigation_schedules ORDER BY id DESC LIMIT 100"),
        ("chat_messages", "SELECT id, user_id, role, message, provider, created_at FROM chat_messages ORDER BY id DESC LIMIT 100"),
        ("activity_logs", "SELECT id, user_id, action, module, details, created_at FROM activity_logs ORDER BY id DESC LIMIT 100"),
        ("iot_sensor_readings", "SELECT * FROM iot_sensor_readings ORDER BY id DESC LIMIT 100"),
        ("market_prices", "SELECT * FROM market_prices ORDER BY id DESC LIMIT 100"),
        ("profit_reports", "SELECT * FROM profit_reports ORDER BY id DESC LIMIT 100"),
        ("notifications", "SELECT * FROM notifications ORDER BY id DESC LIMIT 100"),
        ("government_schemes", "SELECT * FROM government_schemes ORDER BY id DESC LIMIT 100"),
        ("farms", "SELECT * FROM farms ORDER BY id DESC LIMIT 100"),
        ("expert_reviews", "SELECT * FROM expert_reviews ORDER BY id DESC LIMIT 100"),
    ]
    tables = []
    for tname, query in table_specs:
        rows = db.query_all(query)
        cnt_row = db.query_one(f"SELECT COUNT(*) AS cnt FROM {tname}")
        cols = list(rows[0].keys()) if rows else []
        tables.append({
            "name": tname,
            "total_rows": cnt_row["cnt"] if cnt_row else len(rows),
            "columns": cols,
            "rows": rows,
        })
    return jsonify({"db_mode": db.mode, "tables": tables}), 200
