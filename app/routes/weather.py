from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..services.weather_service import get_weather, search_indian_locations

weather_bp = Blueprint("weather", __name__, url_prefix="/api/weather")


@weather_bp.get("/current")
@jwt_required()
def current_weather():
    user_id = int(get_jwt_identity())
    user = db.query_one("SELECT location FROM users WHERE id = ?", (user_id,))
    default_loc = (user or {}).get("location") or "Pune, India"
    location = (request.args.get("location") or default_loc).strip()
    data = get_weather(location, current_app.config.get("OPENWEATHER_API_KEY", ""))
    return jsonify({"weather": data}), 200


@weather_bp.get("/locations")
@jwt_required()
def location_suggestions():
    query = (request.args.get("q") or "").strip()
    state = (request.args.get("state") or "").strip()
    return jsonify({"locations": search_indian_locations(query, state)}), 200
