import io
from PIL import Image


def _login(client, email, password):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.get_json()
    return res.get_json()["access_token"]


def test_health_and_auth_flow(client):
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.get_json()["status"] == "ok"

    reg = client.post("/api/auth/register", json={
        "full_name": "Test Farmer",
        "email": "testfarmer@example.com",
        "password": "password123",
        "location": "Pune, India",
        "farm_size_hectares": 3.5,
    })
    assert reg.status_code == 201
    token = reg.get_json()["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.get_json()["user"]["role"] == "farmer"


def test_ml_crop_yield_fertilizer_and_disease(client):
    token = _login(client, "farmer@agrismart.ai", "farmer123")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Crop recommendation
    c_res = client.post("/api/crop/recommend", headers=headers, json={
        "nitrogen": 85, "phosphorus": 48, "potassium": 40,
        "temperature": 24, "humidity": 82, "ph": 6.4, "rainfall": 230,
    })
    assert c_res.status_code == 200
    assert c_res.get_json()["prediction"]["recommended_crop"] == "rice"

    # 2. Yield prediction
    y_res = client.post("/api/yield/predict", headers=headers, json={
        "crop": "Wheat", "region": "North Plains", "season": "Rabi",
        "area_hectares": 4.0, "rainfall_mm": 650, "temperature_c": 22,
        "fertilizer_kg_per_ha": 120, "pesticide_kg_per_ha": 3.0,
    })
    assert y_res.status_code == 200
    assert y_res.get_json()["prediction"]["predicted_yield_ton_per_ha"] > 1.0

    # 3. Fertilizer recommendation
    f_res = client.post("/api/fertilizer/recommend", headers=headers, json={
        "crop": "Rice", "soil_type": "Loamy",
        "nitrogen": 20, "phosphorus": 55, "potassium": 55,
        "ph": 6.5, "moisture": 50,
    })
    assert f_res.status_code == 200
    assert f_res.get_json()["recommendation"]["recommended_fertilizer"] == "Urea"

    # 4. Disease detection with uploaded image
    img = Image.new("RGB", (128, 128), (40, 150, 45))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    d_res = client.post(
        "/api/disease/detect",
        headers=headers,
        data={"image": (buf, "leaf.png"), "crop_type": "Tomato"},
        content_type="multipart/form-data",
    )
    assert d_res.status_code == 200
    assert "detected_disease" in d_res.get_json()["report"]


def test_irrigation_assistant_analytics_and_admin_rbac(client):
    farmer_token = _login(client, "farmer@agrismart.ai", "farmer123")
    farmer_headers = {"Authorization": f"Bearer {farmer_token}"}

    # Irrigation
    ir_res = client.post("/api/irrigation/recommend", headers=farmer_headers, json={
        "crop": "Tomato", "soil_type": "Sandy", "growth_stage": "Flowering",
        "soil_moisture": 25, "temperature": 34, "humidity": 45, "rainfall_forecast_mm": 0,
    })
    assert ir_res.status_code == 200
    assert ir_res.get_json()["schedule"]["irrigation_needed"] is True

    # Assistant
    as_res = client.post("/api/assistant/chat", headers=farmer_headers, json={
        "message": "How do I prevent early blight on tomato leaves?"
    })
    assert as_res.status_code == 200
    assert "blight" in as_res.get_json()["reply"]["message"].lower()

    # Analytics
    an_res = client.get("/api/analytics/summary", headers=farmer_headers)
    assert an_res.status_code == 200
    assert an_res.get_json()["kpis"]["crop_predictions"] >= 2

    # RBAC: Farmer cannot access admin overview
    forbidden = client.get("/api/admin/overview", headers=farmer_headers)
    assert forbidden.status_code == 403

    # Admin can access admin overview, create new login accounts, and inspect database tables
    admin_token = _login(client, "admin@agrismart.ai", "admin123")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    ov = client.get("/api/admin/overview", headers=admin_headers)
    assert ov.status_code == 200
    assert len(ov.get_json()["users"]) >= 2

    created = client.post("/api/admin/users", headers=admin_headers, json={
        "full_name": "New Server Admin",
        "email": "serveradmin@agrismart.ai",
        "password": "password123",
        "role": "admin",
        "location": "Ahmedabad, Gujarat, India",
    })
    assert created.status_code == 201
    assert created.get_json()["user"]["role"] == "admin"

    db_res = client.get("/api/admin/database", headers=admin_headers)
    assert db_res.status_code == 200
    table_names = [t["name"] for t in db_res.get_json()["tables"]]
    assert "users" in table_names and "crop_predictions" in table_names
    assert "iot_sensor_readings" in table_names and "government_schemes" in table_names


def test_iot_market_profit_satellite_schemes_and_expert(client):
    farmer_token = _login(client, "farmer@agrismart.ai", "farmer123")
    fh = {"Authorization": f"Bearer {farmer_token}"}

    # IoT simulate & pump safety interlock
    sim = client.post("/api/iot/simulate", headers=fh)
    assert sim.status_code == 201
    assert sim.get_json()["reading"]["is_simulated"] is True

    pump = client.post("/api/iot/pump", headers=fh, json={"operating_mode": "manual", "pump_state": "ON"})
    assert pump.status_code == 200

    # Pest Risk
    pr = client.post("/api/pest-risk/predict", headers=fh, json={
        "crop": "Tomato", "temperature": 26, "humidity": 85, "rainfall_mm": 20,
    })
    assert pr.status_code == 200
    assert pr.get_json()["assessment"]["risk_level"] == "High"

    # Market & Profit
    mk = client.get("/api/market/predict?crop=Wheat", headers=fh)
    assert mk.status_code == 200
    assert len(mk.get_json()["trend"]) == 6

    pf = client.post("/api/profit/calculate", headers=fh, json={
        "crop": "Wheat", "area_hectares": 3, "seed_cost": 5000, "fertilizer_cost": 8000,
        "labor_cost": 12000, "irrigation_cost": 3000, "transport_cost": 2000,
        "expected_yield_tons": 12, "selling_price_per_ton": 24000,
    })
    assert pf.status_code == 201
    assert pf.get_json()["report"]["net_profit"] > 0

    # Satellite NDVI & Farms
    ndvi = client.post("/api/satellite/ndvi", headers=fh, json={"latitude": 22.56, "longitude": 72.92})
    assert ndvi.status_code == 200
    assert ndvi.get_json()["ndvi"]["is_demo"] is True

    # Schemes, Notifications, Reports
    assert client.get("/api/schemes", headers=fh).status_code == 200
    assert client.get("/api/notifications", headers=fh).status_code == 200
    assert client.get("/api/reports/summary", headers=fh).status_code == 200

    # Expert role workflow
    expert_token = _login(client, "expert@agrismart.ai", "expert123")
    eh = {"Authorization": f"Bearer {expert_token}"}
    assert client.get("/api/expert/cases", headers=eh).status_code == 200
    rev = client.post("/api/expert/reviews", headers=eh, json={
        "target_type": "disease_report", "target_id": 1,
        "advisory_note": "Verified early blight; apply copper fungicide in morning.",
    })
    assert rev.status_code == 201
