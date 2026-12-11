from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..utils.validators import validate_float_range, validate_required_str

farms_bp = Blueprint("farms", __name__, url_prefix="/api/farms")


@farms_bp.get("")
@jwt_required()
def list_farms():
    user_id = int(get_jwt_identity())
    rows = db.query_all("SELECT * FROM farms WHERE user_id = ? ORDER BY id DESC", (user_id,))
    return jsonify({"farms": rows}), 200


@farms_bp.post("")
@jwt_required()
def add_farm():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        name = validate_required_str(data, "name", "Farm name")
        crop = validate_required_str(data, "crop", "Crop")
        area = validate_float_range(data, "area_hectares", 0.1, 10000, "Area (hectares)")
        lat = validate_float_range(data, "latitude", -90, 90, "Latitude")
        lon = validate_float_range(data, "longitude", -180, 180, "Longitude")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    soil_type = str(data.get("soil_type", "Loamy")).strip() or "Loamy"
    notes = str(data.get("notes", "")).strip() or None
    fid = db.execute(
        """INSERT INTO farms (user_id, name, crop, area_hectares, latitude, longitude, soil_type, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, name, crop, area, lat, lon, soil_type, notes),
    )
    row = db.query_one("SELECT * FROM farms WHERE id = ?", (fid,))
    return jsonify({"farm": row}), 201


@farms_bp.delete("/<int:farm_id>")
@jwt_required()
def delete_farm(farm_id: int):
    user_id = int(get_jwt_identity())
    row = db.query_one("SELECT id FROM farms WHERE id = ? AND user_id = ?", (farm_id, user_id))
    if not row:
        return jsonify({"error": "Farm not found"}), 404
    db.execute("DELETE FROM farms WHERE id = ?", (farm_id,))
    return jsonify({"message": "Farm deleted"}), 200
