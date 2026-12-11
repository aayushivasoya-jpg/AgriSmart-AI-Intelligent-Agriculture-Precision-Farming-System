"""
Seeds initial demonstration accounts, crop catalog, and sample farming records
if the database is empty.
"""
import json
from werkzeug.security import generate_password_hash
from .db import db


def seed_initial_data():
    if db.query_one("SELECT id FROM users WHERE email = 'admin@agrismart.ai'"):
        _seed_new_tables()
        return

    admin_id = db.execute(
        """INSERT INTO users (full_name, email, password_hash, role, phone, location, farm_size_hectares)
           VALUES (?, ?, ?, 'admin', ?, ?, ?)""",
        ("Dr. Aarav Sharma", "admin@agrismart.ai", generate_password_hash("admin123"), "+91-9876543210", "Pune, India", 12.0),
    )
    farmer_id = db.execute(
        """INSERT INTO users (full_name, email, password_hash, role, phone, location, farm_size_hectares)
           VALUES (?, ?, ?, 'farmer', ?, ?, ?)""",
        ("Ramesh Patel", "farmer@agrismart.ai", generate_password_hash("farmer123"), "+91-9123456780", "Nashik, India", 4.5),
    )

    catalog_items = [
        ("Rice", "Kharif", 60, 110, 35, 60, 35, 55, 5.5, 7.0, 1200, "High-water staple cereal suited to alluvial and clayey soils."),
        ("Wheat", "Rabi", 80, 120, 40, 60, 30, 50, 6.0, 7.5, 450, "Cool-season cereal crop thriving in well-drained loamy soils."),
        ("Maize", "Kharif", 65, 100, 35, 60, 15, 35, 5.8, 7.0, 600, "Versatile grain crop with high response to balanced NPK."),
        ("Cotton", "Kharif", 100, 140, 35, 60, 15, 35, 6.0, 7.8, 700, "Deep-rooted fiber crop suited to black cotton soil."),
        ("Tomato", "Rabi / Zaid", 70, 110, 40, 70, 40, 70, 6.0, 6.8, 550, "High-value horticultural crop requiring drip irrigation."),
        ("Chickpea", "Rabi", 20, 50, 50, 80, 60, 90, 6.2, 7.8, 320, "Nitrogen-fixing pulse crop ideal for low-rainfall regions."),
    ]
    for item in catalog_items:
        db.execute(
            """INSERT INTO crop_catalog
               (name, season, ideal_n_min, ideal_n_max, ideal_p_min, ideal_p_max,
                ideal_k_min, ideal_k_max, ideal_ph_min, ideal_ph_max, water_requirement_mm, description)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            item,
        )

    # Sample predictions for farmer dashboard demonstration
    db.execute(
        """INSERT INTO crop_predictions
           (user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall,
            recommended_crop, confidence, top_alternatives, explanation)
           VALUES (?, 85, 45, 40, 24.5, 81.0, 6.4, 225.0, 'rice', 96.4, ?, ?)""",
        (
            farmer_id,
            json.dumps([{"crop": "jute", "confidence": 2.4}, {"crop": "maize", "confidence": 0.9}]),
            "High nitrogen, warm humid climate, and 225 mm rainfall strongly favor rice cultivation.",
        ),
    )
    db.execute(
        """INSERT INTO crop_predictions
           (user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall,
            recommended_crop, confidence, top_alternatives, explanation)
           VALUES (?, 115, 45, 22, 24.0, 78.0, 6.9, 82.0, 'cotton', 94.8, ?, ?)""",
        (
            farmer_id,
            json.dumps([{"crop": "maize", "confidence": 3.5}, {"crop": "banana", "confidence": 1.1}]),
            "Rich nitrogen and moderate rainfall with neutral pH match cotton requirements.",
        ),
    )

    db.execute(
        """INSERT INTO yield_predictions
           (user_id, crop, region, season, area_hectares, rainfall_mm, temperature_c,
            fertilizer_kg_per_ha, pesticide_kg_per_ha, predicted_yield_ton_per_ha,
            total_expected_production_tons, explanation)
           VALUES (?, 'Wheat', 'North Plains', 'Rabi', 4.5, 650, 21.5, 130, 3.2, 4.12, 18.54, ?)""",
        (farmer_id, "Estimated Wheat productivity in North Plains (Rabi) is 4.12 tons/ha across 4.5 ha."),
    )
    db.execute(
        """INSERT INTO yield_predictions
           (user_id, crop, region, season, area_hectares, rainfall_mm, temperature_c,
            fertilizer_kg_per_ha, pesticide_kg_per_ha, predicted_yield_ton_per_ha,
            total_expected_production_tons, explanation)
           VALUES (?, 'Tomato', 'Central Plateau', 'Rabi', 1.5, 580, 24.0, 150, 4.0, 27.4, 41.1, ?)""",
        (farmer_id, "Estimated Tomato productivity in Central Plateau is 27.40 tons/ha across 1.5 ha."),
    )

    db.execute(
        """INSERT INTO disease_reports
           (user_id, image_filename, crop_type, detected_disease, confidence, severity, treatment_advice, prevention_tips)
           VALUES (?, 'sample_leaf.png', 'Tomato', 'Tomato Early Blight', 95.2, 'Moderate', ?, ?)""",
        (
            farmer_id,
            "Apply Mancozeb (2.5 g/L) every 7-10 days and remove infected lower leaves.",
            "Avoid overhead irrigation and maintain proper plant spacing.",
        ),
    )

    db.execute(
        """INSERT INTO fertilizer_recommendations
           (user_id, crop, soil_type, nitrogen, phosphorus, potassium, ph, moisture,
            recommended_fertilizer, dosage_kg_per_ha, nutrient_status, application_guide)
           VALUES (?, 'Wheat', 'Loamy', 28, 48, 45, 6.6, 46, 'Urea', 110.0, ?, ?)""",
        (
            farmer_id,
            json.dumps({"nitrogen": "Low (Deficient)", "phosphorus": "Optimal", "potassium": "Optimal", "ph": "Optimal"}),
            "Apply Urea in 2-3 split doses during basal and tillering stages.",
        ),
    )

    db.execute(
        """INSERT INTO irrigation_schedules
           (user_id, crop, soil_type, soil_moisture, temperature, humidity, rainfall_forecast_mm,
            growth_stage, irrigation_needed, recommended_water_mm, frequency_days, best_time_of_day, schedule_notes, status)
           VALUES (?, 'Tomato', 'Loamy', 36.0, 29.0, 58.0, 2.0, 'Flowering', 1, 18.5, 2,
                   'Early Morning (05:30 - 08:00)', 'Apply 18.5 mm via drip irrigation every 2 days.', 'scheduled')""",
        (farmer_id,),
    )

    db.execute(
        "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, 'SYSTEM_SEEDED', 'system', 'Initial demo data loaded')",
        (admin_id,),
    )
    _seed_new_tables()


def _seed_new_tables():
    """Idempotently seed Expert account, Government Schemes, Market Prices, Farms, IoT & Notifications."""
    if not db.query_one("SELECT id FROM users WHERE email = 'expert@agrismart.ai'"):
        db.execute(
            """INSERT INTO users (full_name, email, password_hash, role, phone, location, farm_size_hectares)
               VALUES (?, ?, ?, 'expert', ?, ?, ?)""",
            ("Dr. Priya Kulkarni", "expert@agrismart.ai", generate_password_hash("expert123"), "+91-9822011445", "Anand, Gujarat, India", 0.0),
        )

    if not db.query_one("SELECT id FROM government_schemes LIMIT 1"):
        schemes = [
            ("PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)", "Income Support", "All India", "Small and marginal landholding farmer families across India.", "Direct income support of INR 6,000 per year in three equal installments.", "https://pmkisan.gov.in/", "2026-01-15"),
            ("PMFBY (Pradhan Mantri Fasal Bima Yojana)", "Crop Insurance", "All India", "Farmers growing notified crops in notified areas with insurable interest.", "Subsidized crop insurance premium (2% Kharif, 1.5% Rabi, 5% Horticultural) against natural calamities.", "https://pmfby.gov.in/", "2026-01-15"),
            ("Soil Health Card (SHC) Scheme", "Soil Health", "All India", "All farmers eligible for periodic soil testing and nutrient recommendations.", "Free soil sampling, NPK/pH testing, and crop-wise fertilizer advisory.", "https://soilhealth.dac.gov.in/", "2026-01-15"),
            ("PMKSY - Per Drop More Crop", "Irrigation & Water", "All India", "Individual farmers, FPOs, and cooperatives installing drip or sprinkler systems.", "Up to 55% subsidy for small/marginal farmers on micro-irrigation equipment.", "https://pmksy.gov.in/", "2026-01-15"),
            ("e-NAM (National Agriculture Market)", "Market Access", "All India", "Farmers registered with local APMC mandis for transparent online bidding.", "Pan-India electronic trading portal connecting APMC mandis for better price discovery.", "https://enam.gov.in/", "2026-01-15"),
            ("Kisan Credit Card (KCC)", "Credit & Finance", "All India", "All farmers, tenant farmers, oral lessees, and sharecroppers.", "Short-term crop loans up to INR 3 lakh at subsidized 4% effective interest rate on timely repayment.", "https://www.myscheme.gov.in/schemes/kcc", "2026-01-15"),
        ]
        for s in schemes:
            db.execute(
                """INSERT INTO government_schemes
                   (name, category, state, eligibility, subsidy_details, official_url, last_updated)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                s,
            )

    if not db.query_one("SELECT id FROM market_prices LIMIT 1"):
        mandi_rows = [
            ("Wheat", "Rajkot APMC", "Gujarat", 2280, 2540, 2420, "INR/Quintal", "historical", "2026-12-01"),
            ("Wheat", "Ludhiana Mandi", "Punjab", 2320, 2580, 2460, "INR/Quintal", "historical", "2026-12-05"),
            ("Wheat", "Indore APMC", "Madhya Pradesh", 2250, 2510, 2390, "INR/Quintal", "historical", "2026-12-09"),
            ("Cotton", "Rajkot APMC", "Gujarat", 6850, 7420, 7150, "INR/Quintal", "historical", "2026-12-05"),
            ("Cotton", "Guntur Mandi", "Andhra Pradesh", 6700, 7280, 7020, "INR/Quintal", "historical", "2026-12-09"),
            ("Rice", "Bardhaman Mandi", "West Bengal", 2200, 2480, 2340, "INR/Quintal", "historical", "2026-12-09"),
            ("Tomato", "Nashik APMC", "Maharashtra", 1450, 2150, 1820, "INR/Quintal", "historical", "2026-12-09"),
            ("Potato", "Agra Mandi", "Uttar Pradesh", 1180, 1520, 1360, "INR/Quintal", "historical", "2026-12-09"),
            ("Onion", "Lasalgaon APMC", "Maharashtra", 1850, 2650, 2240, "INR/Quintal", "historical", "2026-12-09"),
            ("Groundnut", "Junagadh APMC", "Gujarat", 5600, 6280, 5940, "INR/Quintal", "historical", "2026-12-09"),
        ]
        for m in mandi_rows:
            db.execute(
                """INSERT INTO market_prices
                   (crop, market_name, state, min_price, max_price, modal_price, unit, price_type, recorded_date)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                m,
            )

    farmer = db.query_one("SELECT id FROM users WHERE role = 'farmer' LIMIT 1")
    if farmer:
        fid = farmer["id"]
        if not db.query_one("SELECT id FROM farms LIMIT 1"):
            db.execute(
                """INSERT INTO farms (user_id, name, crop, area_hectares, latitude, longitude, soil_type, notes)
                   VALUES (?, 'Anand Green Plot A', 'Cotton', 3.0, 22.5645, 72.9289, 'Black', 'Primary irrigated block')""",
                (fid,),
            )
            db.execute(
                """INSERT INTO farms (user_id, name, crop, area_hectares, latitude, longitude, soil_type, notes)
                   VALUES (?, 'Nashik Drip Plot B', 'Tomato', 1.5, 19.9975, 73.7898, 'Loamy', 'Horticulture drip block')""",
                (fid,),
            )
        if not db.query_one("SELECT id FROM iot_sensor_readings LIMIT 1"):
            for sm, temp, hum, ph, pump in [(38.5, 28.4, 58.0, 6.6, "OFF"), (34.2, 29.8, 54.0, 6.6, "ON"), (45.0, 27.1, 61.0, 6.7, "OFF")]:
                db.execute(
                    """INSERT INTO iot_sensor_readings
                       (user_id, device_id, soil_moisture, temperature, humidity, soil_ph, pump_state, operating_mode, is_simulated)
                       VALUES (?, 'ESP32-SIM-01', ?, ?, ?, ?, ?, 'auto', 1)""",
                    (fid, sm, temp, hum, ph, pump),
                )
        if not db.query_one("SELECT id FROM notifications LIMIT 1"):
            db.execute(
                """INSERT INTO notifications (user_id, title, message, severity, category)
                   VALUES (?, 'Low Soil Moisture Alert', 'ESP32-SIM-01 reported 34.2% moisture in Plot A. Auto irrigation triggered.', 'warning', 'iot')""",
                (fid,),
            )
            db.execute(
                """INSERT INTO notifications (user_id, title, message, severity, category)
                   VALUES (?, 'PM-KISAN Installment Update', 'Verify your land records on pmkisan.gov.in for upcoming installment.', 'info', 'scheme')""",
                (fid,),
            )
