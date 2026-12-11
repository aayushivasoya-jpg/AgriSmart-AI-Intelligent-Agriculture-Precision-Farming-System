"""
Weather Monitoring Service.
Uses OpenWeatherMap if OPENWEATHER_API_KEY is set, otherwise uses Open-Meteo
(free, live, no API key required) with India-aware geocoding for States, Cities, and Villages.
"""
import requests
from datetime import datetime, timedelta


WMO_CODES = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing Rime Fog",
    51: "Light Drizzle",
    53: "Moderate Drizzle",
    55: "Dense Drizzle",
    61: "Slight Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    71: "Slight Snow",
    80: "Rain Showers",
    81: "Moderate Rain Showers",
    82: "Violent Rain Showers",
    95: "Thunderstorm",
}

INDIAN_STATE_CENTERS = {
    "andhra pradesh": ("Amaravati, Andhra Pradesh, India", 16.5062, 80.6480),
    "arunachal pradesh": ("Itanagar, Arunachal Pradesh, India", 27.0844, 93.6053),
    "assam": ("Guwahati, Assam, India", 26.1445, 91.7362),
    "bihar": ("Patna, Bihar, India", 25.5941, 85.1376),
    "chhattisgarh": ("Raipur, Chhattisgarh, India", 21.2514, 81.6296),
    "goa": ("Panaji, Goa, India", 15.4909, 73.8278),
    "gujarat": ("Gandhinagar, Gujarat, India", 23.2156, 72.6369),
    "haryana": ("Karnal, Haryana, India", 29.6857, 76.9905),
    "himachal pradesh": ("Shimla, Himachal Pradesh, India", 31.1048, 77.1734),
    "jharkhand": ("Ranchi, Jharkhand, India", 23.3441, 85.3096),
    "karnataka": ("Bengaluru, Karnataka, India", 12.9716, 77.5946),
    "kerala": ("Thiruvananthapuram, Kerala, India", 8.5241, 76.9366),
    "madhya pradesh": ("Bhopal, Madhya Pradesh, India", 23.2599, 77.4126),
    "maharashtra": ("Pune, Maharashtra, India", 18.5204, 73.8567),
    "manipur": ("Imphal, Manipur, India", 24.8170, 93.9368),
    "meghalaya": ("Shillong, Meghalaya, India", 25.5788, 91.8933),
    "mizoram": ("Aizawl, Mizoram, India", 23.7271, 92.7176),
    "nagaland": ("Kohima, Nagaland, India", 25.6751, 94.1086),
    "odisha": ("Bhubaneswar, Odisha, India", 20.2961, 85.8245),
    "punjab": ("Ludhiana, Punjab, India", 30.9010, 75.8573),
    "rajasthan": ("Jaipur, Rajasthan, India", 26.9124, 75.7873),
    "sikkim": ("Gangtok, Sikkim, India", 27.3314, 88.6138),
    "tamil nadu": ("Coimbatore, Tamil Nadu, India", 11.0168, 76.9558),
    "telangana": ("Hyderabad, Telangana, India", 17.3850, 78.4867),
    "tripura": ("Agartala, Tripura, India", 23.8315, 91.2868),
    "uttar pradesh": ("Lucknow, Uttar Pradesh, India", 26.8467, 80.9462),
    "uttarakhand": ("Dehradun, Uttarakhand, India", 30.3165, 78.0322),
    "west bengal": ("Kolkata, West Bengal, India", 22.5726, 88.3639),
    "delhi": ("New Delhi, Delhi, India", 28.6139, 77.2090),
    "jammu and kashmir": ("Srinagar, Jammu & Kashmir, India", 34.0837, 74.7973),
}


def _farming_advisory(temp: float, humidity: float, rain_mm: float, wind_kmh: float) -> str:
    notes = []
    if rain_mm >= 10:
        notes.append("Heavy rainfall expected: pause irrigation and ensure field drainage.")
    elif rain_mm >= 2:
        notes.append("Light rainfall expected: reduce scheduled irrigation volume.")
    else:
        notes.append("Dry conditions: monitor soil moisture for timely irrigation.")

    if humidity > 80 and temp >= 20:
        notes.append("High humidity increases fungal blight risk; inspect leaves closely.")
    if wind_kmh > 25:
        notes.append("Strong winds: avoid foliar pesticide or fertilizer spraying today.")
    if temp > 35:
        notes.append("Heat stress alert: schedule irrigation in early morning or late evening.")
    return " ".join(notes)


def search_indian_locations(query: str, state: str = "") -> list[dict]:
    """Search Indian states, cities, towns, and villages via Open-Meteo + Nominatim."""
    q = (query or "").strip()
    state_clean = (state or "").strip()
    if len(q) < 2:
        return []

    results = []
    q_lower = q.lower()
    for st, (label, lat, lon) in INDIAN_STATE_CENTERS.items():
        if q_lower in st:
            results.append({
                "label": label,
                "name": st.title(),
                "admin1": st.title(),
                "country": "India",
                "latitude": lat,
                "longitude": lon,
            })

    try:
        res = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": q, "count": 15, "language": "en", "format": "json"},
            timeout=6,
        )
        items = res.json().get("results", [])
        india_items = [i for i in items if i.get("country_code") == "IN"]
        if state_clean:
            st_lower = state_clean.lower()
            india_items.sort(key=lambda i: 0 if st_lower in (i.get("admin1") or "").lower() else 1)
        for item in india_items[:8]:
            parts = [item.get("name"), item.get("admin1"), item.get("country")]
            label = ", ".join([p for p in parts if p])
            results.append({
                "label": label,
                "name": item.get("name"),
                "admin1": item.get("admin1") or "",
                "country": item.get("country") or "",
                "latitude": item["latitude"],
                "longitude": item["longitude"],
            })
    except Exception:
        pass

    # Fallback to OpenStreetMap Nominatim for smaller Indian towns & villages
    if len(results) < 3:
        try:
            nom_q = f"{q}, {state_clean}, India" if state_clean else f"{q}, India"
            nom_res = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": nom_q, "countrycodes": "in", "format": "json", "addressdetails": 1, "limit": 6},
                headers={"User-Agent": "AgriSmartAI/1.0"},
                timeout=6,
            )
            for item in nom_res.json():
                addr = item.get("address", {})
                place = addr.get("village") or addr.get("town") or addr.get("city") or addr.get("county") or item.get("name")
                st_name = addr.get("state") or state_clean
                label = ", ".join([p for p in [place, st_name, "India"] if p])
                results.append({
                    "label": label,
                    "name": place,
                    "admin1": st_name or "",
                    "country": "India",
                    "latitude": float(item["lat"]),
                    "longitude": float(item["lon"]),
                })
        except Exception:
            pass

    seen = set()
    unique = []
    for r in results:
        if r["label"] not in seen:
            seen.add(r["label"])
            unique.append(r)
    return unique[:10]


def _resolve_coordinates(location: str) -> tuple[str, float, float] | None:
    loc_clean = (location or "Pune, India").strip()
    parts = [p.strip() for p in loc_clean.split(",") if p.strip()]
    primary = parts[0] if parts else loc_clean
    primary_lower = primary.lower()
    prefers_india = any("india" in p.lower() for p in parts) or primary_lower in INDIAN_STATE_CENTERS or len(parts) >= 2

    if primary_lower in INDIAN_STATE_CENTERS:
        return INDIAN_STATE_CENTERS[primary_lower]

    try:
        geo_res = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": primary, "count": 15, "language": "en", "format": "json"},
            timeout=6,
        )
        items = geo_res.json().get("results", [])
        in_matches = [i for i in items if i.get("country_code") == "IN"]
        if in_matches:
            if len(parts) >= 2:
                sec = parts[1].lower()
                admin_matches = [i for i in in_matches if sec in (i.get("admin1") or "").lower()]
                chosen = admin_matches[0] if admin_matches else in_matches[0]
            else:
                chosen = in_matches[0]
            label_parts = [chosen.get("name"), chosen.get("admin1"), chosen.get("country")]
            return ", ".join([p for p in label_parts if p]), float(chosen["latitude"]), float(chosen["longitude"])
        if items and not prefers_india:
            chosen = items[0]
            label_parts = [chosen.get("name"), chosen.get("admin1"), chosen.get("country")]
            return ", ".join([p for p in label_parts if p]), float(chosen["latitude"]), float(chosen["longitude"])
    except Exception:
        pass

    # Fallback to Nominatim for Indian villages/towns
    try:
        nom_res = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": loc_clean, "countrycodes": "in", "format": "json", "addressdetails": 1, "limit": 1},
            headers={"User-Agent": "AgriSmartAI/1.0"},
            timeout=6,
        )
        nom_items = nom_res.json()
        if nom_items:
            item = nom_items[0]
            addr = item.get("address", {})
            place = addr.get("village") or addr.get("town") or addr.get("city") or primary
            st_name = addr.get("state") or (parts[1] if len(parts) >= 2 else "")
            label = ", ".join([p for p in [place, st_name, "India"] if p])
            return label, float(item["lat"]), float(item["lon"])
    except Exception:
        pass

    return None


def get_weather(location: str, openweather_api_key: str = "") -> dict:
    location = (location or "Pune, India").strip()

    # 1. Try OpenWeatherMap if API key is provided
    if openweather_api_key:
        try:
            cur_res = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": location, "appid": openweather_api_key, "units": "metric"},
                timeout=8,
            )
            if cur_res.status_code == 200:
                d = cur_res.json()
                fc_res = requests.get(
                    "https://api.openweathermap.org/data/2.5/forecast",
                    params={"q": location, "appid": openweather_api_key, "units": "metric"},
                    timeout=8,
                )
                forecast = []
                if fc_res.status_code == 200:
                    seen_dates = set()
                    for item in fc_res.json().get("list", []):
                        dt_txt = item.get("dt_txt", "")[:10]
                        if dt_txt and dt_txt not in seen_dates:
                            seen_dates.add(dt_txt)
                            forecast.append({
                                "date": dt_txt,
                                "temp_max": round(item["main"]["temp_max"], 1),
                                "temp_min": round(item["main"]["temp_min"], 1),
                                "precipitation_mm": round(item.get("rain", {}).get("3h", 0.0), 1),
                                "condition": item["weather"][0]["description"].title(),
                            })
                        if len(forecast) >= 5:
                            break
                temp = round(d["main"]["temp"], 1)
                hum = round(d["main"]["humidity"], 1)
                wind = round(d["wind"]["speed"] * 3.6, 1)
                rain = round(d.get("rain", {}).get("1h", 0.0), 1)
                return {
                    "location": f"{d.get('name', location)}, {d.get('sys', {}).get('country', '')}".strip(", "),
                    "provider": "OpenWeatherMap",
                    "current": {
                        "temperature_c": temp,
                        "humidity": hum,
                        "wind_speed_kmh": wind,
                        "precipitation_mm": rain,
                        "condition": d["weather"][0]["description"].title(),
                    },
                    "forecast": forecast,
                    "farming_advisory": _farming_advisory(temp, hum, rain, wind),
                }
        except Exception:
            pass

    # 2. Try Open-Meteo live free API with India-aware geocoding
    try:
        resolved = _resolve_coordinates(location)
        if resolved:
            resolved_name, lat, lon = resolved
            w_res = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
                    "timezone": "auto",
                    "forecast_days": 5,
                },
                timeout=8,
            )
            w_data = w_res.json()
            cur = w_data["current"]
            daily = w_data["daily"]
            temp = round(float(cur["temperature_2m"]), 1)
            hum = round(float(cur["relative_humidity_2m"]), 1)
            wind = round(float(cur["wind_speed_10m"]), 1)
            rain = round(float(cur.get("precipitation", 0.0)), 1)
            code = int(cur.get("weather_code", 0))

            forecast = []
            for i in range(len(daily["time"])):
                d_code = int(daily["weather_code"][i])
                forecast.append({
                    "date": daily["time"][i],
                    "temp_max": round(float(daily["temperature_2m_max"][i]), 1),
                    "temp_min": round(float(daily["temperature_2m_min"][i]), 1),
                    "precipitation_mm": round(float(daily["precipitation_sum"][i]), 1),
                    "condition": WMO_CODES.get(d_code, "Fair"),
                })

            return {
                "location": resolved_name,
                "provider": "Open-Meteo Live API",
                "current": {
                    "temperature_c": temp,
                    "humidity": hum,
                    "wind_speed_kmh": wind,
                    "precipitation_mm": rain,
                    "condition": WMO_CODES.get(code, "Clear"),
                },
                "forecast": forecast,
                "farming_advisory": _farming_advisory(temp, hum, rain, wind),
            }
    except Exception:
        pass

    # 3. Deterministic offline fallback if external network is unavailable
    today = datetime.now().date()
    return {
        "location": location,
        "provider": "Offline Climate Baseline",
        "current": {
            "temperature_c": 27.5,
            "humidity": 64.0,
            "wind_speed_kmh": 11.2,
            "precipitation_mm": 1.2,
            "condition": "Partly Cloudy",
        },
        "forecast": [
            {
                "date": (today + timedelta(days=i)).isoformat(),
                "temp_max": round(28.0 + (i % 3), 1),
                "temp_min": round(20.0 + (i % 2), 1),
                "precipitation_mm": round(1.5 * ((i + 1) % 3), 1),
                "condition": "Partly Cloudy" if i % 2 == 0 else "Light Showers",
            }
            for i in range(5)
        ],
        "farming_advisory": _farming_advisory(27.5, 64.0, 1.2, 11.2),
    }
