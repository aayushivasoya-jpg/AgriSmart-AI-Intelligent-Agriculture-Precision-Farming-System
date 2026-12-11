# AgriSmart AI – System Architecture

## 1. Overview
AgriSmart AI is a modular full-stack precision agriculture platform with three role-based portals (**Farmer**, **Agriculture Expert**, and **Administrator**), 20 REST API blueprints, 16 normalized database tables, 4 trained ML/Neural Network models, ESP32 IoT telemetry, Sentinel-2 NDVI satellite analytics, and a 13-language React UI.

## 2. Architecture Layers
- **Presentation Layer (`frontend/`):** React 18, Vite, Tailwind CSS (Light & Dark Mode), Framer Motion, Chart.js, Leaflet OpenStreetMap, 13-language i18n (`LanguageContext.jsx`).
- **API & Business Layer (`backend/app/`):** Flask App Factory, JWT authentication (`flask-jwt-extended`), RBAC (`role_required`), input validation, and service modules (`ml_service.py`, `weather_service.py`, `ai_assistant_service.py`).
- **ML & Pathology Layer (`backend/ml/`):**
  - Crop Recommendation: `GaussianNaiveBayes` (97.95% accuracy, 22 crops, Top 5 ranked results)
  - Yield Prediction: `Log-Polynomial Ridge` (R² = 0.9906, 47 crops)
  - Fertilizer Recommendation: `NeuralNetMLP` (90.60% accuracy)
  - Leaf Disease Detection: `NeuralNet Pathology Classifier` on 82-dim RGB/HSV/ExG/texture features (100% test accuracy)
- **Data Layer (`backend/app/db.py`, `backend/database/schema.sql`):** Dual MySQL (`PyMySQL`) and SQLite3 backend with 16 normalized tables.
- **IoT Hardware Layer (`iot/esp32_agrismart.ino`):** ESP32 + DHT22 + Soil Moisture sensor + Relay Pump posting HTTP JSON to `/api/iot/readings`.
