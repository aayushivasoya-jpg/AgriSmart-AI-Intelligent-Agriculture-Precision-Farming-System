from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..utils.validators import validate_float_range, validate_required_str

profit_bp = Blueprint("profit", __name__, url_prefix="/api/profit")


@profit_bp.post("/calculate")
@jwt_required()
def calculate_profit():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        crop = validate_required_str(data, "crop", "Crop")
        area = validate_float_range(data, "area_hectares", 0.1, 10000, "Area (hectares)")
        seed = validate_float_range(data, "seed_cost", 0, 10000000, "Seed Cost")
        fert = validate_float_range(data, "fertilizer_cost", 0, 10000000, "Fertilizer Cost")
        labor = validate_float_range(data, "labor_cost", 0, 10000000, "Labor Cost")
        irrig = validate_float_range(data, "irrigation_cost", 0, 10000000, "Irrigation Cost")
        trans = validate_float_range(data, "transport_cost", 0, 10000000, "Transport Cost")
        yield_tons = validate_float_range(data, "expected_yield_tons", 0.1, 100000, "Expected Yield (tons)")
        price_per_ton = validate_float_range(data, "selling_price_per_ton", 100, 1000000, "Selling Price per ton")
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    total_cost = round(seed + fert + labor + irrig + trans, 2)
    revenue = round(yield_tons * price_per_ton, 2)
    net_profit = round(revenue - total_cost, 2)

    rec_id = db.execute(
        """INSERT INTO profit_reports
           (user_id, crop, area_hectares, seed_cost, fertilizer_cost, labor_cost, irrigation_cost,
            transport_cost, total_cost, expected_yield_tons, selling_price_per_ton, expected_revenue, net_profit)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, crop, area, seed, fert, labor, irrig, trans, total_cost, yield_tons, price_per_ton, revenue, net_profit),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, 'PROFIT_CALCULATION', 'profit', ?)",
        (user_id, f"{crop}: Net={net_profit}"),
    )
    row = db.query_one("SELECT * FROM profit_reports WHERE id = ?", (rec_id,))
    return jsonify({"report": row}), 201


@profit_bp.get("/history")
@jwt_required()
def profit_history():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM profit_reports WHERE user_id = ? ORDER BY id DESC LIMIT 30",
        (user_id,),
    )
    return jsonify({"history": rows}), 200
