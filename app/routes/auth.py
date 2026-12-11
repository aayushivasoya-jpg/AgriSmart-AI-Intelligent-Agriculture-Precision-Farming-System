from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash
from ..db import db
from ..utils.validators import validate_required_str

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _safe_user(row: dict) -> dict:
    return {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": row["email"],
        "role": row["role"],
        "phone": row.get("phone"),
        "location": row.get("location"),
        "farm_size_hectares": row.get("farm_size_hectares", 2.5),
        "is_active": bool(row.get("is_active", 1)),
        "created_at": row.get("created_at"),
    }


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    try:
        full_name = validate_required_str(data, "full_name", "Full name")
        email = validate_required_str(data, "email", "Email").lower()
        password = validate_required_str(data, "password", "Password")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    if db.query_one("SELECT id FROM users WHERE email = ?", (email,)):
        return jsonify({"error": "An account with this email already exists."}), 409

    pw_hash = generate_password_hash(password)
    phone = str(data.get("phone", "")).strip() or None
    location = str(data.get("location", "Pune, India")).strip() or "Pune, India"
    try:
        farm_size = float(data.get("farm_size_hectares") or 2.5)
    except (TypeError, ValueError):
        farm_size = 2.5

    user_id = db.execute(
        """INSERT INTO users (full_name, email, password_hash, role, phone, location, farm_size_hectares)
           VALUES (?, ?, ?, 'farmer', ?, ?, ?)""",
        (full_name, email, pw_hash, phone, location, farm_size),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "USER_REGISTERED", "auth", f"Registered {email}"),
    )
    user = db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))
    token = create_access_token(identity=str(user_id), additional_claims={"role": "farmer", "email": email})
    return jsonify({"message": "Registration successful", "access_token": token, "user": _safe_user(user)}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    try:
        email = validate_required_str(data, "email", "Email").lower()
        password = validate_required_str(data, "password", "Password")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    user = db.query_one("SELECT * FROM users WHERE email = ?", (email,))
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401
    if not user["is_active"]:
        return jsonify({"error": "Account is deactivated. Please contact an administrator."}), 403

    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user["id"], "USER_LOGIN", "auth", f"Login {email}"),
    )
    token = create_access_token(
        identity=str(user["id"]),
        additional_claims={"role": user["role"], "email": user["email"]},
    )
    return jsonify({"message": "Login successful", "access_token": token, "user": _safe_user(user)}), 200


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user": _safe_user(user)}), 200


@auth_bp.put("/profile")
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    user = db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))
    if not user:
        return jsonify({"error": "User not found"}), 404

    full_name = str(data.get("full_name", user["full_name"])).strip() or user["full_name"]
    phone = str(data.get("phone", user.get("phone") or "")).strip() or None
    location = str(data.get("location", user.get("location") or "Gujarat, India")).strip() or "Gujarat, India"
    try:
        farm_size = float(data.get("farm_size_hectares") or user.get("farm_size_hectares") or 2.5)
    except (TypeError, ValueError):
        farm_size = float(user.get("farm_size_hectares") or 2.5)

    db.execute(
        "UPDATE users SET full_name = ?, phone = ?, location = ?, farm_size_hectares = ? WHERE id = ?",
        (full_name, phone, location, farm_size, user_id),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "PROFILE_UPDATED", "auth", f"Updated profile for {user['email']}"),
    )
    updated = db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))
    return jsonify({"message": "Profile updated", "user": _safe_user(updated)}), 200


@auth_bp.post("/forgot-password")
def forgot_password():
    data = request.get_json(silent=True) or {}
    try:
        email = validate_required_str(data, "email", "Email").lower()
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    user = db.query_one("SELECT id, email FROM users WHERE email = ?", (email,))
    if not user:
        return jsonify({"error": "No account found with this email address."}), 404

    reset_token = create_access_token(identity=str(user["id"]), additional_claims={"purpose": "password_reset"})
    return jsonify({
        "message": "Password reset token generated. Enter your new password below.",
        "reset_token": reset_token,
    }), 200


@auth_bp.post("/reset-password")
@jwt_required()
def reset_password():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        new_password = validate_required_str(data, "new_password", "New password")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    if len(new_password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new_password), user_id))
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, ?, ?, ?)",
        (user_id, "PASSWORD_RESET", "auth", "User reset password"),
    )
    return jsonify({"message": "Password updated successfully. You can now sign in."}), 200
