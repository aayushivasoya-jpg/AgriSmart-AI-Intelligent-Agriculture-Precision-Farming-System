"""
ML & Image Pathology Inference Service for AgriSmart AI.
Loads trained scikit-learn pipelines and feature extractors from backend/ml/models.
"""
import json
import os
import joblib
import numpy as np
import pandas as pd
from PIL import Image
from ml.train_disease_model import extract_leaf_features

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")


DISEASE_KNOWLEDGE = {
    "Healthy": {
        "severity": "None",
        "treatment": "No chemical treatment required. Maintain balanced irrigation and periodic NPK monitoring.",
        "prevention": "Continue crop rotation, mulching, and weekly visual scouting.",
    },
    "Tomato_Early_Blight": {
        "severity": "Moderate",
        "treatment": "Apply Mancozeb (2.5 g/L) or Chlorothalonil fungicide every 7-10 days. Remove heavily infected lower leaves.",
        "prevention": "Avoid overhead irrigation, ensure 45-60 cm plant spacing, and rotate with non-solanaceous crops.",
    },
    "Tomato_Late_Blight": {
        "severity": "High",
        "treatment": "Immediately spray Metalaxyl + Mancozeb or Cymoxanil-based systemic fungicide. Isolate severely affected plants.",
        "prevention": "Use certified disease-free seedlings, improve drainage, and avoid wet foliage overnight.",
    },
    "Corn_Common_Rust": {
        "severity": "Moderate",
        "treatment": "Apply Azoxystrobin or Propiconazole foliar fungicide if pustules appear before silking stage.",
        "prevention": "Plant rust-resistant maize hybrids and clear previous season crop residue.",
    },
    "Potato_Late_Blight": {
        "severity": "High",
        "treatment": "Spray Copper Oxychloride or Cymoxanil + Mancozeb promptly. Destroy infected haulms before harvest.",
        "prevention": "Hill soil properly around tubers, use resistant seed tubers, and monitor cool humid weather alerts.",
    },
    "Rice_Leaf_Blast": {
        "severity": "High",
        "treatment": "Apply Tricyclazole (0.6 g/L) or Isoprothiolane at early lesion appearance; avoid excess nitrogen top-dressing.",
        "prevention": "Maintain optimal water depth, use balanced split N application, and choose blast-tolerant varieties.",
    },
}

FERTILIZER_GUIDES = {
    "Urea": (110.0, "High nitrogen source (46% N). Apply in 2-3 split doses: basal, tillering/vegetative, and pre-flowering."),
    "DAP": (95.0, "Di-Ammonium Phosphate (18-46-0). Incorporate near root zone at sowing/transplanting for strong root establishment."),
    "MOP": (75.0, "Muriate of Potash (0-0-60). Apply at basal or panicle/fruit initiation to improve drought tolerance and grain quality."),
    "NPK 17-17-17": (125.0, "Balanced complete fertilizer. Broadcast and incorporate before sowing or split across early vegetative stage."),
    "NPK 10-26-26": (115.0, "Phosphorus and potassium rich complex. Ideal for flowering, pod filling, and tuber development."),
    "NPK 20-20": (105.0, "Balanced nitrogen-phosphorus boost. Apply as basal dressing or early top-dressing with light irrigation."),
    "NPK 14-35-14": (100.0, "Starter complex high in phosphorus. Apply at planting to accelerate early root and shoot vigor."),
    "Organic Compost": (2500.0, "Well-decomposed farmyard manure / vermicompost to buffer soil pH, boost microbial activity, and improve water retention."),
}


class MLService:
    def __init__(self):
        self.crop_model = None
        self.yield_model = None
        self.fertilizer_model = None
        self.disease_model = None
        self.metrics = {}
        self._load_models()

    def _load_models(self):
        crop_p = os.path.join(MODELS_DIR, "crop_recommendation_model.joblib")
        yield_p = os.path.join(MODELS_DIR, "yield_prediction_model.joblib")
        fert_p = os.path.join(MODELS_DIR, "fertilizer_model.joblib")
        dis_p = os.path.join(MODELS_DIR, "disease_detection_model.joblib")

        if os.path.exists(crop_p):
            self.crop_model = joblib.load(crop_p)
        if os.path.exists(yield_p):
            self.yield_model = joblib.load(yield_p)
        if os.path.exists(fert_p):
            self.fertilizer_model = joblib.load(fert_p)
        if os.path.exists(dis_p):
            self.disease_model = joblib.load(dis_p)

        for key, fname in [
            ("crop", "crop_model_metrics.json"),
            ("yield", "yield_model_metrics.json"),
            ("fertilizer", "fertilizer_model_metrics.json"),
            ("disease", "disease_model_metrics.json"),
        ]:
            mp = os.path.join(MODELS_DIR, fname)
            if os.path.exists(mp):
                with open(mp, "r", encoding="utf-8") as f:
                    self.metrics[key] = json.load(f)

    def predict_crop(self, n: float, p: float, k: float, temp: float, humidity: float, ph: float, rainfall: float) -> dict:
        if self.crop_model is None:
            raise RuntimeError("Crop recommendation model is not trained yet.")
        model_obj = self.crop_model["model"] if isinstance(self.crop_model, dict) else self.crop_model
        X = np.array([[n, p, k, temp, humidity, ph, rainfall]], dtype=np.float64)
        probs = model_obj.predict_proba(X)[0]
        classes = model_obj.classes_
        ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
        best_crop, best_prob = ranked[0]
        alternatives = [{"crop": c, "confidence": round(float(pr) * 100, 2)} for c, pr in ranked[1:5]]

        explanation = (
            f"Based on soil NPK ({n}/{p}/{k} kg/ha), pH {ph}, temperature {temp}°C, "
            f"humidity {humidity}%, and rainfall {rainfall} mm, '{best_crop}' achieved the highest "
            f"suitability score ({best_prob * 100:.1f}%)."
        )
        return {
            "recommended_crop": str(best_crop),
            "confidence": round(float(best_prob) * 100, 2),
            "top_alternatives": alternatives,
            "explanation": explanation,
        }

    def predict_yield(
        self,
        crop: str,
        region: str,
        season: str,
        area_hectares: float,
        rainfall_mm: float,
        temperature_c: float,
        fertilizer_kg_per_ha: float,
        pesticide_kg_per_ha: float,
    ) -> dict:
        if self.yield_model is None:
            raise RuntimeError("Yield prediction model is not trained yet.")
        X = pd.DataFrame([{
            "crop": crop,
            "region": region,
            "season": season,
            "area_hectares": area_hectares,
            "rainfall_mm": rainfall_mm,
            "temperature_c": temperature_c,
            "fertilizer_kg_per_ha": fertilizer_kg_per_ha,
            "pesticide_kg_per_ha": pesticide_kg_per_ha,
        }])
        pred_t_ha = max(0.2, float(self.yield_model.predict(X)[0]))
        total_tons = round(pred_t_ha * area_hectares, 2)
        explanation = (
            f"Estimated {crop} productivity in {region} ({season} season) is {pred_t_ha:.2f} tons/ha, "
            f"yielding ~{total_tons:.2f} metric tons across {area_hectares} ha under {rainfall_mm} mm rainfall "
            f"and {fertilizer_kg_per_ha} kg/ha fertilizer input."
        )
        return {
            "predicted_yield_ton_per_ha": round(pred_t_ha, 3),
            "total_expected_production_tons": total_tons,
            "explanation": explanation,
        }

    def recommend_fertilizer(
        self,
        crop: str,
        soil_type: str,
        n: float,
        p: float,
        k: float,
        ph: float,
        moisture: float,
    ) -> dict:
        if self.fertilizer_model is None:
            raise RuntimeError("Fertilizer model is not trained yet.")
        X = pd.DataFrame([{
            "crop": crop, "soil_type": soil_type,
            "N": n, "P": p, "K": k, "ph": ph, "moisture": moisture,
        }])
        fert = str(self.fertilizer_model.predict(X)[0])
        dosage, guide = FERTILIZER_GUIDES.get(
            fert, (100.0, "Apply recommended dose evenly near the root zone with adequate soil moisture.")
        )

        def _status(val: float, low: float = 40.0, high: float = 80.0) -> str:
            if val < low:
                return "Low (Deficient)"
            if val > high:
                return "High (Surplus)"
            return "Optimal"

        ph_status = "Acidic (Needs Lime/Compost)" if ph < 5.8 else ("Alkaline (Needs Gypsum/Compost)" if ph > 7.6 else "Optimal")
        nutrient_status = {
            "nitrogen": _status(n),
            "phosphorus": _status(p, 35.0, 75.0),
            "potassium": _status(k, 35.0, 80.0),
            "ph": ph_status,
        }
        return {
            "recommended_fertilizer": fert,
            "dosage_kg_per_ha": dosage,
            "nutrient_status": nutrient_status,
            "application_guide": guide,
        }

    def detect_disease(self, image_path: str) -> dict:
        if self.disease_model is None:
            raise RuntimeError("Disease detection model is not trained yet.")
        with Image.open(image_path) as img:
            feats = extract_leaf_features(img).reshape(1, -1)
        probs = self.disease_model.predict_proba(feats)[0]
        classes = self.disease_model.classes_
        idx = int(np.argmax(probs))
        label = str(classes[idx])
        conf = round(float(probs[idx]) * 100, 2)
        kb = DISEASE_KNOWLEDGE.get(label, {
            "severity": "Moderate",
            "treatment": "Consult local agronomist and apply targeted broad-spectrum treatment.",
            "prevention": "Monitor crop health and maintain field sanitation.",
        })
        return {
            "detected_disease": label.replace("_", " "),
            "raw_class": label,
            "confidence": conf,
            "severity": kb["severity"],
            "treatment_advice": kb["treatment"],
            "prevention_tips": kb["prevention"],
        }


ml_service = MLService()
