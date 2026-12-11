from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from ..db import db

schemes_bp = Blueprint("schemes", __name__, url_prefix="/api/schemes")


@schemes_bp.get("")
@jwt_required()
def list_schemes():
    category = (request.args.get("category") or "").strip()
    if category and category.lower() != "all":
        rows = db.query_all(
            "SELECT * FROM government_schemes WHERE LOWER(category) = LOWER(?) ORDER BY id ASC",
            (category,),
        )
    else:
        rows = db.query_all("SELECT * FROM government_schemes ORDER BY id ASC")
    return jsonify({"schemes": rows}), 200
