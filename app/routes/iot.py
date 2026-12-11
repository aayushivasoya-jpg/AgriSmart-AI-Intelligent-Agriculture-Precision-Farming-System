import random
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from ..db import db
from ..utils.validators import validate_float_range

iot_bp = Blueprint("iot", __name__, url_prefix="/api/iot")


@iot_bp.get("/readings")
@jwt_required()
def list_readings():
    user_id = int(get_jwt_identity())
    rows = db.query_all(
        "SELECT * FROM iot_sensor_readings WHERE user_id = ? ORDER BY id DESC LIMIT 30",
        (user_id,),
    )
    for r in rows:
        r["is_simulated"] = bool(r["is_simulated"])
    latest = rows[0] if rows else None
    return jsonify({"latest": latest, "history": rows}), 200


@iot_bp.post("/readings")
@jwt_required()
def ingest_reading():
    """Accept live ESP32/ESP8266 HTTP sensor telemetry or manual/simulated readings."""
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    try:
        moisture = validate_float_range(data, "soil_moisture", 0, 100, "Soil Moisture (%)")
        temp = validate_float_range(data, "temperature", -10, 60, "Temperature (°C)")
        humidity = validate_float_range(data, "humidity", 0, 100, "Humidity (%)")
        soil_ph = float(data.get("soil_ph", 6.5))
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    device_id = str(data.get("device_id", "ESP32-NODE-01")).strip() or "ESP32-NODE-01"
    mode = str(data.get("operating_mode", "auto")).strip().lower()
    if mode not in ("auto", "manual"):
        mode = "auto"
    is_sim = 1 if data.get("is_simulated", False) else 0

    # Safe auto-pump protection: turn ON below 35% moisture, OFF above 65%
    pump_state = str(data.get("pump_state", "")).upper()
    if mode == "auto" or pump_state not in ("ON", "OFF"):
        pump_state = "ON" if moisture < 35.0 else "OFF"
    if moisture >= 75.0:
        pump_state = "OFF"  # Over-irrigation protection

    rec_id = db.execute(
        """INSERT INTO iot_sensor_readings
           (user_id, device_id, soil_moisture, temperature, humidity, soil_ph, pump_state, operating_mode, is_simulated)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, device_id, moisture, temp, humidity, soil_ph, pump_state, mode, is_sim),
    )

    if moisture < 35.0:
        db.execute(
            """INSERT INTO notifications (user_id, title, message, severity, category)
               VALUES (?, 'Low Soil Moisture Alert', ?, 'warning', 'iot')""",
            (user_id, f"Device {device_id} measured {moisture}% moisture. Pump status: {pump_state}."),
        )

    row = db.query_one("SELECT * FROM iot_sensor_readings WHERE id = ?", (rec_id,))
    row["is_simulated"] = bool(row["is_simulated"])
    return jsonify({"reading": row}), 201


@iot_bp.post("/simulate")
@jwt_required()
def simulate_reading():
    """Generate a clearly labeled simulated ESP32+DHT22 sensor packet."""
    user_id = int(get_jwt_identity())
    moisture = round(random.uniform(24.0, 62.0), 1)
    temp = round(random.uniform(22.0, 35.5), 1)
    humidity = round(random.uniform(42.0, 82.0), 1)
    soil_ph = round(random.uniform(5.9, 7.3), 2)
    pump_state = "ON" if moisture < 35.0 else "OFF"

    rec_id = db.execute(
        """INSERT INTO iot_sensor_readings
           (user_id, device_id, soil_moisture, temperature, humidity, soil_ph, pump_state, operating_mode, is_simulated)
           VALUES (?, 'ESP32-SIM-01', ?, ?, ?, ?, ?, 'auto', 1)""",
        (user_id, moisture, temp, humidity, soil_ph, pump_state),
    )
    if moisture < 35.0:
        db.execute(
            """INSERT INTO notifications (user_id, title, message, severity, category)
               VALUES (?, 'Simulated Low Moisture Alert', ?, 'warning', 'iot')""",
            (user_id, f"[Simulated] Soil moisture dropped to {moisture}%. Auto-pump set to ON."),
        )
    row = db.query_one("SELECT * FROM iot_sensor_readings WHERE id = ?", (rec_id,))
    row["is_simulated"] = bool(row["is_simulated"])
    return jsonify({"reading": row}), 201


@iot_bp.post("/pump")
@jwt_required()
def control_pump():
    """Safe manual override or auto mode switch for water pump."""
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    mode = str(data.get("operating_mode", "manual")).strip().lower()
    requested_state = str(data.get("pump_state", "OFF")).strip().upper()
    if mode not in ("auto", "manual") or requested_state not in ("ON", "OFF"):
        return jsonify({"error": "Invalid operating_mode or pump_state."}), 400

    latest = db.query_one(
        "SELECT * FROM iot_sensor_readings WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,),
    )
    moisture = float(latest["soil_moisture"]) if latest else 45.0
    temp = float(latest["temperature"]) if latest else 28.0
    humidity = float(latest["humidity"]) if latest else 60.0
    soil_ph = float(latest["soil_ph"]) if latest else 6.5

    # Safety interlock: prevent turning pump ON if soil is already saturated (>=75%)
    warning = None
    if requested_state == "ON" and moisture >= 75.0:
        requested_state = "OFF"
        warning = "Pump safety interlock prevented ON state because soil moisture is already >= 75%."

    rec_id = db.execute(
        """INSERT INTO iot_sensor_readings
           (user_id, device_id, soil_moisture, temperature, humidity, soil_ph, pump_state, operating_mode, is_simulated)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            latest["device_id"] if latest else "ESP32-SIM-01",
            moisture, temp, humidity, soil_ph,
            requested_state, mode,
            latest["is_simulated"] if latest else 1,
        ),
    )
    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, 'IOT_PUMP_CONTROL', 'iot', ?)",
        (user_id, f"Mode={mode}, Pump={requested_state}"),
    )
    row = db.query_one("SELECT * FROM iot_sensor_readings WHERE id = ?", (rec_id,))
    row["is_simulated"] = bool(row["is_simulated"])
    return jsonify({"reading": row, "warning": warning}), 200
