# AgriSmart AI – REST API Documentation

All protected endpoints require `Authorization: Bearer <access_token>`.

| Module | Method & Endpoint | Description |
| :--- | :--- | :--- |
| Auth | `POST /api/auth/register` | Register Farmer account |
| Auth | `POST /api/auth/login` | Login (Farmer, Expert, Admin) |
| Auth | `GET /api/auth/me` | Current user profile |
| Auth | `PUT /api/auth/profile` | Update user profile & farm size |
| Auth | `POST /api/auth/forgot-password` | Generate password reset token |
| Auth | `POST /api/auth/reset-password` | Reset password with token |
| Crop AI | `POST /api/crop/recommend` | Top 5 crop recommendations + explanation |
| Yield AI | `POST /api/yield/predict` | Yield (t/ha) & total tonnage forecast |
| Disease AI | `POST /api/disease/detect` | Leaf image upload & pathology diagnosis |
| Fertilizer | `POST /api/fertilizer/recommend` | Fertilizer, dosage & NPK/pH status |
| Weather | `GET /api/weather/current` | Live weather & 5-day forecast |
| Weather | `GET /api/weather/locations` | Indian State/City/Village autocomplete |
| Irrigation | `POST /api/irrigation/recommend` | Smart irrigation schedule |
| IoT | `GET /api/iot/readings` | Latest & historical ESP32 sensor readings |
| IoT | `POST /api/iot/readings` | Ingest ESP32 HTTP telemetry |
| IoT | `POST /api/iot/simulate` | Generate simulated sensor reading |
| IoT | `POST /api/iot/pump` | Auto/Manual pump control with safety interlock |
| Pest Risk | `POST /api/pest-risk/predict` | Weather-based pest/disease risk (Low/Med/High) |
| Market | `GET /api/market/prices` | Mandi crop prices |
| Market | `GET /api/market/predict` | 6-week price trend projection |
| Profit | `POST /api/profit/calculate` | Cost, revenue & net profit calculator |
| Satellite | `POST /api/satellite/ndvi` | NDVI vegetation grid & 6-month trend |
| Farms | `GET / POST /api/farms` | Manage farm coordinates for Leaflet map |
| Schemes | `GET /api/schemes` | Browse Indian government agricultural schemes |
| Notifications | `GET /api/notifications` | Alerts & unread count |
| Reports | `GET /api/reports/summary` | Complete farm report data for PDF export |
| Expert | `GET /api/expert/cases` | Farmer cases for Expert review |
| Expert | `POST /api/expert/reviews` | Publish verified agronomy advisory |
| Admin | `GET /api/admin/overview` | Users, crop catalog, datasets, logs |
| Admin | `POST /api/admin/users` | Create Farmer, Expert, or Admin account |
| Admin | `GET /api/admin/database` | Inspect all 16 database tables |
