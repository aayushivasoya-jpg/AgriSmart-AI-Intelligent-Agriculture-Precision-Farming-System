# AgriSmart AI – Intelligent Agriculture & Precision Farming Platform

**AgriSmart AI** is a full-stack precision agriculture platform combining **Machine Learning**, **Neural Network Image Pathology**, **Live Weather Monitoring**, **Smart Irrigation Scheduling**, **Generative AI Agronomy Assistance**, and **Interactive Analytics**.

---

## 1. Key Modules
1. **User Authentication & RBAC:** JWT-based registration, login, and role-based access (`farmer` and `admin`).
2. **AI Crop Recommendation:** Recommends the best crop (22 classes) from soil N, P, K, temperature, humidity, pH, and rainfall with confidence scores and alternatives.
3. **Crop Yield Prediction:** Predicts productivity (`tons/ha`) and total expected harvest tonnage using crop, region, season, area, rainfall, temperature, fertilizer, and pesticide inputs.
4. **Plant Disease Detection:** Analyzes uploaded crop leaf images (PNG/JPG/WEBP) using an 82-dimensional visual feature extractor + trained Neural Network classifier (`Healthy`, `Tomato Early Blight`, `Tomato Late Blight`, `Corn Common Rust`, `Potato Late Blight`, `Rice Leaf Blast`).
5. **Fertilizer Recommendation:** Suggests optimal fertilizer (`Urea`, `DAP`, `MOP`, `NPK 17-17-17`, `NPK 10-26-26`, `NPK 20-20`, `NPK 14-35-14`, `Organic Compost`), dosage, and NPK/pH status.
6. **Weather Monitoring:** Live weather + 5-day forecast + agronomy alerts via OpenWeatherMap API (with automatic fallback to Open-Meteo live free API).
7. **Smart Irrigation:** Computes irrigation necessity, water depth (`mm`), frequency, and optimal watering window based on soil moisture, crop stage, soil type, and forecasted rainfall.
8. **Generative AI Agriculture Assistant:** Interactive agronomy chatbot powered by Google Gemini API (`GEMINI_API_KEY`) with a built-in Agronomy Knowledge Engine fallback.
9. **Analytics Dashboard:** Interactive Chart.js visualizations, KPI cards, live weather banner, and trained model benchmarks.
10. **Admin Console:** Manage users (activate/deactivate), crop catalog, ML datasets, and system activity audit logs.

---

## 2. Project Structure
```text
Agriculture/
├── backend/
│   ├── app/
│   │   ├── __init__.py          # Flask app factory, CORS, JWT, error handlers
│   │   ├── config.py            # Environment & DB configuration
│   │   ├── db.py                # Dual MySQL (PyMySQL) + SQLite database layer
│   │   ├── seed.py              # Initial demo users, crop catalog & sample records
│   │   ├── routes/              # Modular REST API Blueprints
│   │   ├── services/            # ML inference, Weather, Generative AI services
│   │   └── utils/               # RBAC decorators & input validators
│   ├── database/
│   │   └── schema.sql           # Full MySQL 8.0+ DDL schema
│   ├── datasets/
│   │   ├── generate_datasets.py # Dataset & leaf image generator
│   │   └── *.csv, leaf_images/  # Generated agricultural datasets
│   ├── ml/
│   │   ├── numpy_models.py      # Pure-NumPy ML & Neural Network models
│   │   ├── train_*.py           # Training & evaluation scripts
│   │   └── models/              # Saved .joblib models & metrics JSON
│   ├── tests/                   # Pytest API & RBAC test suite
│   ├── .env.example
│   ├── requirements.txt
│   └── run.py
└── frontend/
    ├── src/
    │   ├── api/client.js        # Axios client with JWT interceptors
    │   ├── context/AuthContext.jsx
    │   ├── components/          # Layout, ProtectedRoute, StatCard, AlertBanner
    │   └── pages/               # 11 full-featured React pages
    ├── package.json
    ├── tailwind.config.js
    └── vite.config.js
```

---

## 3. Setup & Execution Instructions

### A. Backend Setup
1. Open a terminal in `backend/`:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Configure environment variables (optional for zero-config SQLite, required for MySQL/Gemini/OpenWeather):
   ```bash
   copy .env.example .env
   ```
   - **MySQL Setup (Recommended for Production):**
     1. Run `backend/database/schema.sql` in MySQL 8.0+.
     2. Set `DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/agrismart_ai` in `backend/.env`.
     *(If `DATABASE_URL` is left blank, the backend automatically uses local `agrismart_local.db` SQLite with full schema and demo data.)*
   - **Optional API Keys:**
     - `GEMINI_API_KEY`: Google Gemini API key for Generative AI Assistant.
     - `OPENWEATHER_API_KEY`: OpenWeatherMap API key (defaults to live Open-Meteo API if unset).

3. Generate datasets & train ML models (already pre-trained in `backend/ml/models/`):
   ```bash
   python datasets/generate_datasets.py
   python ml/train_crop_model.py
   python ml/train_yield_model.py
   python ml/train_fertilizer_model.py
   python ml/train_disease_model.py
   ```

4. Start the Flask API server:
   ```bash
   python run.py
   ```
   The backend runs on `http://127.0.0.1:5000`.

### B. Frontend Setup
1. Open a terminal in `frontend/`:
   ```bash
   npm install
   npm run dev
   ```
   The React UI runs on `http://localhost:5173` and proxies `/api/*` requests to `http://127.0.0.1:5000`.

---

## 4. Demo Credentials
- **Farmer Account:** `farmer@agrismart.ai` / `farmer123`
- **Admin Account:** `admin@agrismart.ai` / `admin123`

---

## 5. Running Automated Tests
From the project root:
```bash
.\backend\.venv\Scripts\python.exe -m pytest backend\tests -v
```
