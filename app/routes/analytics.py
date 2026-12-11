from flask import Blueprint, current_app, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from ..db import db
from ..services.ml_service import ml_service
from ..services.weather_service import get_weather

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.get("/summary")
@jwt_required()
def summary():
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    is_admin = claims.get("role") == "admin"

    where_clause = "" if is_admin else "WHERE user_id = ?"
    params = () if is_admin else (user_id,)

    crop_count = db.query_one(f"SELECT COUNT(*) AS cnt FROM crop_predictions {where_clause}", params)["cnt"]
    yield_count = db.query_one(f"SELECT COUNT(*) AS cnt FROM yield_predictions {where_clause}", params)["cnt"]
    disease_count = db.query_one(f"SELECT COUNT(*) AS cnt FROM disease_reports {where_clause}", params)["cnt"]
    fert_count = db.query_one(f"SELECT COUNT(*) AS cnt FROM fertilizer_recommendations {where_clause}", params)["cnt"]
    irrig_count = db.query_one(f"SELECT COUNT(*) AS cnt FROM irrigation_schedules {where_clause}", params)["cnt"]

    crop_dist = db.query_all(
        f"SELECT recommended_crop AS label, COUNT(*) AS count FROM crop_predictions {where_clause} GROUP BY recommended_crop ORDER BY count DESC",
        params,
    )
    yield_series = db.query_all(
        f"SELECT crop, AVG(predicted_yield_ton_per_ha) AS avg_yield, SUM(total_expected_production_tons) AS total_tons FROM yield_predictions {where_clause} GROUP BY crop ORDER BY total_tons DESC",
        params,
    )
    disease_dist = db.query_all(
        f"SELECT detected_disease AS label, COUNT(*) AS count FROM disease_reports {where_clause} GROUP BY detected_disease ORDER BY count DESC",
        params,
    )

    total_farmers = db.query_one("SELECT COUNT(*) AS cnt FROM users WHERE role = 'farmer'")["cnt"]
    total_farms = db.query_one(f"SELECT COUNT(*) AS cnt FROM farms {where_clause}", params)["cnt"]
    profit_row = db.query_one(f"SELECT COALESCE(SUM(net_profit), 0) AS total_profit FROM profit_reports {where_clause}", params)
    latest_iot = db.query_one(f"SELECT soil_moisture, temperature, pump_state FROM iot_sensor_readings {where_clause} ORDER BY id DESC LIMIT 1", params)
    market_snapshot = db.query_all("SELECT crop, market_name, modal_price FROM market_prices ORDER BY id DESC LIMIT 10")

    user = db.query_one("SELECT location FROM users WHERE id = ?", (user_id,))
    weather = get_weather((user or {}).get("location") or "Pune, India", current_app.config.get("OPENWEATHER_API_KEY", ""))

    return jsonify({
        "kpis": {
            "crop_predictions": crop_count,
            "yield_predictions": yield_count,
            "disease_reports": disease_count,
            "fertilizer_plans": fert_count,
            "irrigation_schedules": irrig_count,
            "total_farmers": total_farmers,
            "total_farms": total_farms,
            "total_net_profit": round(float(profit_row["total_profit"] or 0), 2),
            "latest_iot": latest_iot,
        },
        "market_snapshot": market_snapshot,
        "charts": {
            "crop_distribution": crop_dist,
            "yield_by_crop": [
                {
                    "crop": r["crop"],
                    "avg_yield": round(float(r["avg_yield"]), 2),
                    "total_tons": round(float(r["total_tons"]), 2),
                }
                for r in yield_series
            ],
            "disease_distribution": disease_dist,
        },
        "weather": weather,
        "model_metrics": ml_service.metrics,
    }), 200
