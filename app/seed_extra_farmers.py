"""
Adds additional realistic farmer profiles and farming activity records
to the active AgriSmart AI database (SQLite or MySQL).
"""
import json
import os
import sqlite3
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "agrismart_local.db")

EXTRA_FARMERS = [
    {
        "full_name": "Sunita Deshmukh",
        "email": "sunita.deshmukh@agrismart.ai",
        "phone": "+91-9823011223",
        "location": "Satara, India",
        "farm_size_hectares": 6.2,
        "crop_pred": (92, 42, 48, 26.0, 78.0, 6.6, 195.0, "rice", 94.6, "Balanced NPK and high rainfall suit paddy cultivation in Satara."),
        "yield_pred": ("Sugarcane", "Central Plateau", "Whole Year", 6.2, 1150, 27.0, 180, 4.5, 69.4, 430.28),
        "disease": ("Sugarcane", "Healthy", 98.1, "None", "No treatment needed. Continue drip fertigation."),
        "fertilizer": ("Sugarcane", "Black", 95, 30, 52, 6.7, 54, "DAP", 95.0),
        "irrigation": ("Sugarcane", "Black", 42.0, 29.5, 60.0, 0.0, "Vegetative", 1, 16.2, 3, "Early Morning (05:30 - 08:00)"),
    },
    {
        "full_name": "Vikram Singh Gill",
        "email": "vikram.gill@agrismart.ai",
        "phone": "+91-9814567890",
        "location": "Ludhiana, India",
        "farm_size_hectares": 11.5,
        "crop_pred": (82, 52, 22, 21.5, 64.0, 6.4, 88.0, "maize", 93.2, "Moderate rainfall and loamy NPK balance strongly favor maize."),
        "yield_pred": ("Wheat", "North Plains", "Rabi", 11.5, 520, 19.0, 145, 2.8, 4.35, 50.03),
        "disease": ("Corn", "Corn Common Rust", 96.4, "Moderate", "Apply Azoxystrobin foliar fungicide before silking stage."),
        "fertilizer": ("Wheat", "Alluvial", 25, 52, 48, 7.1, 44, "Urea", 110.0),
        "irrigation": ("Wheat", "Alluvial", 48.0, 21.0, 58.0, 4.0, "Grain Filling", 0, 0.0, 4, "Hold / Monitor"),
    },
    {
        "full_name": "Kavitha Reddy",
        "email": "kavitha.reddy@agrismart.ai",
        "phone": "+91-9949022334",
        "location": "Guntur, India",
        "farm_size_hectares": 5.0,
        "crop_pred": (118, 46, 20, 24.5, 79.0, 6.9, 80.0, "cotton", 97.1, "High nitrogen and warm climate with neutral pH are ideal for cotton."),
        "yield_pred": ("Cotton", "Southern Highland", "Kharif", 5.0, 780, 28.0, 130, 5.0, 2.65, 13.25),
        "disease": ("Tomato", "Tomato Late Blight", 94.0, "High", "Spray Metalaxyl + Mancozeb immediately and improve field drainage."),
        "fertilizer": ("Cotton", "Black", 80, 45, 22, 7.0, 38, "MOP", 75.0),
        "irrigation": ("Cotton", "Black", 35.0, 32.0, 52.0, 0.0, "Flowering", 1, 12.8, 3, "Early Morning (05:30 - 08:00)"),
    },
    {
        "full_name": "Mahesh Kumar Yadav",
        "email": "mahesh.yadav@agrismart.ai",
        "phone": "+91-9415099887",
        "location": "Varanasi, India",
        "farm_size_hectares": 3.8,
        "crop_pred": (38, 68, 78, 19.5, 18.0, 7.2, 75.0, "chickpea", 95.8, "Low humidity and high P/K with neutral pH match chickpea requirements."),
        "yield_pred": ("Potato", "North Plains", "Rabi", 3.8, 480, 18.5, 160, 3.5, 24.8, 94.24),
        "disease": ("Potato", "Potato Late Blight", 95.5, "High", "Spray Copper Oxychloride promptly and remove infected haulms."),
        "fertilizer": ("Potato", "Loamy", 28, 25, 26, 6.3, 52, "NPK 17-17-17", 125.0),
        "irrigation": ("Potato", "Loamy", 38.0, 22.0, 65.0, 1.0, "Vegetative", 1, 10.5, 3, "Morning (07:00 - 09:30)"),
    },
    {
        "full_name": "Ananya Chatterjee",
        "email": "ananya.chatterjee@agrismart.ai",
        "phone": "+91-9830155667",
        "location": "Bardhaman, India",
        "farm_size_hectares": 4.2,
        "crop_pred": (78, 47, 40, 25.0, 80.0, 6.7, 174.0, "jute", 92.4, "Warm humid delta climate and 174 mm rainfall support jute cultivation."),
        "yield_pred": ("Rice", "Coastal Delta", "Kharif", 4.2, 1650, 27.5, 115, 2.5, 4.92, 20.66),
        "disease": ("Rice", "Rice Leaf Blast", 93.8, "High", "Apply Tricyclazole (0.6 g/L) at early lesion appearance."),
        "fertilizer": ("Rice", "Alluvial", 55, 42, 45, 5.2, 68, "Organic Compost", 2500.0),
        "irrigation": ("Rice", "Alluvial", 72.0, 28.0, 84.0, 18.0, "Flowering", 0, 0.0, 5, "Hold / Monitor"),
    },
]


def add_extra_farmers():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    added = 0
    for f in EXTRA_FARMERS:
        existing = cur.execute("SELECT id FROM users WHERE email = ?", (f["email"],)).fetchone()
        if existing:
            continue

        cur.execute(
            """INSERT INTO users (full_name, email, password_hash, role, phone, location, farm_size_hectares)
               VALUES (?, ?, ?, 'farmer', ?, ?, ?)""",
            (f["full_name"], f["email"], generate_password_hash("farmer123"), f["phone"], f["location"], f["farm_size_hectares"]),
        )
        uid = cur.lastrowid
        added += 1

        n, p, k, t, h, ph, r, crop, conf, exp = f["crop_pred"]
        cur.execute(
            """INSERT INTO crop_predictions
               (user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall,
                recommended_crop, confidence, top_alternatives, explanation)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (uid, n, p, k, t, h, ph, r, crop, conf, json.dumps([]), exp),
        )

        yc, yr, ys, ya, yrain, ytemp, yfert, ypest, yy, ytot = f["yield_pred"]
        cur.execute(
            """INSERT INTO yield_predictions
               (user_id, crop, region, season, area_hectares, rainfall_mm, temperature_c,
                fertilizer_kg_per_ha, pesticide_kg_per_ha, predicted_yield_ton_per_ha,
                total_expected_production_tons, explanation)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (uid, yc, yr, ys, ya, yrain, ytemp, yfert, ypest, yy, ytot, f"Forecasted {yc} yield in {yr} ({ys}): {yy} t/ha."),
        )

        dc, dd, dconf, dsev, dtreat = f["disease"]
        cur.execute(
            """INSERT INTO disease_reports
               (user_id, image_filename, crop_type, detected_disease, confidence, severity, treatment_advice, prevention_tips)
               VALUES (?, 'sample_leaf.png', ?, ?, ?, ?, ?, ?)""",
            (uid, dc, dd, dconf, dsev, dtreat, "Scout fields weekly and maintain proper spacing."),
        )

        fc, fs, fn, fp, fk, fph, fm, ffert, fdose = f["fertilizer"]
        cur.execute(
            """INSERT INTO fertilizer_recommendations
               (user_id, crop, soil_type, nitrogen, phosphorus, potassium, ph, moisture,
                recommended_fertilizer, dosage_kg_per_ha, nutrient_status, application_guide)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                uid, fc, fs, fn, fp, fk, fph, fm, ffert, fdose,
                json.dumps({"nitrogen": "Checked", "phosphorus": "Checked", "potassium": "Checked", "ph": "Checked"}),
                f"Apply {ffert} at {fdose} kg/ha based on {fs} soil conditions.",
            ),
        )

        ic, ist, im, it, ih, ir, igs, ineed, iw, ifreq, ibest = f["irrigation"]
        cur.execute(
            """INSERT INTO irrigation_schedules
               (user_id, crop, soil_type, soil_moisture, temperature, humidity, rainfall_forecast_mm,
                growth_stage, irrigation_needed, recommended_water_mm, frequency_days, best_time_of_day, schedule_notes, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'scheduled')""",
            (uid, ic, ist, im, it, ih, ir, igs, ineed, iw, ifreq, ibest, f"Irrigation plan for {ic} ({igs} stage)."),
        )

        cur.execute(
            "INSERT INTO activity_logs (user_id, action, module, details) VALUES (?, 'FARMER_PROFILE_ADDED', 'admin', ?)",
            (uid, f"Added farmer {f['full_name']} ({f['location']})"),
        )

    conn.commit()
    conn.close()
    print(f"Added {added} new farmer profiles with full farming records.")


def populate_empty_users():
    """Ensure every user account has sample crop, yield, disease, fertilizer, and irrigation records."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    users = cur.execute("SELECT id, email, farm_size_hectares FROM users").fetchall()
    updated = 0
    for u in users:
        uid = u["id"]
        area = float(u["farm_size_hectares"] or 3.0)
        had_empty = False

        if cur.execute("SELECT COUNT(*) FROM crop_predictions WHERE user_id = ?", (uid,)).fetchone()[0] == 0:
            had_empty = True
            cur.executemany(
                """INSERT INTO crop_predictions
                   (user_id, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall,
                    recommended_crop, confidence, top_alternatives, explanation)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [
                    (uid, 118, 46, 20, 24.5, 79.0, 6.9, 82.0, "cotton", 96.8, json.dumps([{"crop": "maize", "confidence": 2.1}]), "Rich nitrogen, moderate rainfall, and neutral pH strongly favor cotton."),
                    (uid, 85, 48, 40, 24.0, 82.0, 6.4, 225.0, "rice", 95.4, json.dumps([{"crop": "jute", "confidence": 3.0}]), "High humidity and 225 mm rainfall match rice cultivation."),
                    (uid, 40, 68, 78, 19.5, 18.0, 7.2, 75.0, "chickpea", 94.1, json.dumps([{"crop": "lentil", "confidence": 3.8}]), "Balanced P/K and low humidity suit chickpea."),
                ],
            )

        if cur.execute("SELECT COUNT(*) FROM yield_predictions WHERE user_id = ?", (uid,)).fetchone()[0] == 0:
            had_empty = True
            cur.executemany(
                """INSERT INTO yield_predictions
                   (user_id, crop, region, season, area_hectares, rainfall_mm, temperature_c,
                    fertilizer_kg_per_ha, pesticide_kg_per_ha, predicted_yield_ton_per_ha,
                    total_expected_production_tons, explanation)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [
                    (uid, "Cotton", "Western Arid", "Kharif", area, 720, 28.0, 130, 4.2, 2.55, round(area * 2.55, 2), "Estimated Cotton yield across your field."),
                    (uid, "Wheat", "North Plains", "Rabi", area, 580, 21.0, 140, 3.0, 4.18, round(area * 4.18, 2), "Estimated Wheat yield across your field."),
                    (uid, "Groundnut", "Western Arid", "Kharif", area, 640, 26.5, 95, 2.5, 2.38, round(area * 2.38, 2), "Estimated Groundnut yield across your field."),
                ],
            )

        if cur.execute("SELECT COUNT(*) FROM disease_reports WHERE user_id = ?", (uid,)).fetchone()[0] == 0:
            had_empty = True
            cur.executemany(
                """INSERT INTO disease_reports
                   (user_id, image_filename, crop_type, detected_disease, confidence, severity, treatment_advice, prevention_tips)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                [
                    (uid, "sample_leaf_1.png", "Tomato", "Tomato Early Blight", 95.4, "Moderate", "Apply Mancozeb (2.5 g/L) every 7-10 days and remove infected lower leaves.", "Avoid overhead irrigation."),
                    (uid, "sample_leaf_2.png", "Cotton", "Healthy", 98.2, "None", "No chemical treatment required. Maintain balanced NPK and irrigation.", "Continue weekly scouting."),
                ],
            )

        if cur.execute("SELECT COUNT(*) FROM fertilizer_recommendations WHERE user_id = ?", (uid,)).fetchone()[0] == 0:
            had_empty = True
            cur.executemany(
                """INSERT INTO fertilizer_recommendations
                   (user_id, crop, soil_type, nitrogen, phosphorus, potassium, ph, moisture,
                    recommended_fertilizer, dosage_kg_per_ha, nutrient_status, application_guide)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [
                    (uid, "Cotton", "Black", 30, 50, 45, 6.9, 44, "Urea", 110.0, json.dumps({"nitrogen": "Low (Deficient)", "phosphorus": "Optimal", "potassium": "Optimal", "ph": "Optimal"}), "Apply Urea in 2-3 split doses during basal and flowering stages."),
                    (uid, "Wheat", "Loamy", 65, 25, 50, 6.7, 48, "DAP", 95.0, json.dumps({"nitrogen": "Optimal", "phosphorus": "Low (Deficient)", "potassium": "Optimal", "ph": "Optimal"}), "Incorporate DAP near the root zone at sowing."),
                ],
            )

        if cur.execute("SELECT COUNT(*) FROM irrigation_schedules WHERE user_id = ?", (uid,)).fetchone()[0] == 0:
            had_empty = True
            cur.executemany(
                """INSERT INTO irrigation_schedules
                   (user_id, crop, soil_type, soil_moisture, temperature, humidity, rainfall_forecast_mm,
                    growth_stage, irrigation_needed, recommended_water_mm, frequency_days, best_time_of_day, schedule_notes, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [
                    (uid, "Cotton", "Black", 34.0, 31.0, 52.0, 0.0, "Flowering", 1, 14.5, 3, "Early Morning (05:30 - 08:00)", "Apply 14.5 mm via drip irrigation every 3 days.", "scheduled"),
                    (uid, "Wheat", "Loamy", 46.0, 22.0, 60.0, 5.0, "Vegetative", 0, 0.0, 4, "Hold / Monitor", "Soil moisture is sufficient with forecasted rain.", "completed"),
                ],
            )

        if had_empty:
            updated += 1
            print(f"Populated full records for {u['email']} (id={uid})")

    conn.commit()
    conn.close()
    print(f"Done. Updated {updated} user account(s).")


if __name__ == "__main__":
    add_extra_farmers()
    populate_empty_users()
