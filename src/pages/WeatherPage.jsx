import { useEffect, useState } from "react";
import { CloudRain, CloudSun, MapPin, Search, Wind, Droplets, Thermometer } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";

const INDIAN_STATES = {
  "Gujarat": ["Ahmedabad", "Surat", "Rajkot", "Anand", "Junagadh", "Vadodara", "Bhavnagar", "Mehsana"],
  "Maharashtra": ["Pune", "Nashik", "Nagpur", "Satara", "Kolhapur", "Solapur", "Aurangabad"],
  "Punjab": ["Ludhiana", "Amritsar", "Patiala", "Jalandhar", "Bathinda"],
  "Haryana": ["Karnal", "Hisar", "Rohtak", "Sirsa", "Ambala"],
  "Uttar Pradesh": ["Lucknow", "Varanasi", "Kanpur", "Agra", "Meerut", "Prayagraj"],
  "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Bikaner"],
  "Madhya Pradesh": ["Bhopal", "Indore", "Jabalpur", "Ujjain", "Gwalior"],
  "Karnataka": ["Bengaluru", "Mysuru", "Hubballi", "Belagavi", "Mandya"],
  "Tamil Nadu": ["Coimbatore", "Madurai", "Thanjavur", "Salem", "Tiruchirappalli"],
  "Andhra Pradesh": ["Amaravati", "Guntur", "Vijayawada", "Visakhapatnam", "Kurnool"],
  "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar"],
  "West Bengal": ["Kolkata", "Bardhaman", "Siliguri", "Murshidabad"],
  "Bihar": ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur"],
  "Odisha": ["Bhubaneswar", "Cuttack", "Sambalpur", "Puri"],
  "Kerala": ["Thiruvananthapuram", "Kochi", "Thrissur", "Kozhikode"],
  "Assam": ["Guwahati", "Jorhat", "Dibrugarh", "Silchar"],
  "Chhattisgarh": ["Raipur", "Bilaspur", "Durg"],
  "Jharkhand": ["Ranchi", "Jamshedpur", "Dhanbad"],
  "Uttarakhand": ["Dehradun", "Haridwar", "Nainital"],
  "Himachal Pradesh": ["Shimla", "Solan", "Kullu"],
  "Goa": ["Panaji", "Margao"],
  "Delhi": ["New Delhi"],
  "Jammu and Kashmir": ["Srinagar", "Jammu"],
  "Tripura": ["Agartala"],
  "Manipur": ["Imphal"],
  "Meghalaya": ["Shillong"],
  "Mizoram": ["Aizawl"],
  "Nagaland": ["Kohima"],
  "Arunachal Pradesh": ["Itanagar"],
  "Sikkim": ["Gangtok"],
};

export default function WeatherPage() {
  const { user } = useAuth();
  const { t, tOpt } = useLanguage();
  const [selectedState, setSelectedState] = useState("Gujarat");
  const [location, setLocation] = useState(user?.location || "Gujarat, India");
  const [suggestions, setSuggestions] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchWeather = async (loc) => {
    setError("");
    setLoading(true);
    setShowDropdown(false);
    try {
      const res = await api.get("/weather/current", { params: { location: loc } });
      setWeather(res.data.weather);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWeather(location);
  }, []);

  const handleQueryChange = async (val) => {
    setLocation(val);
    if (val.trim().length >= 2) {
      try {
        const res = await api.get("/weather/locations", { params: { q: val, state: selectedState } });
        setSuggestions(res.data.locations || []);
        setShowDropdown(true);
      } catch {
        setSuggestions([]);
      }
    } else {
      setSuggestions([]);
      setShowDropdown(false);
    }
  };

  const handleStateChange = (stateName) => {
    setSelectedState(stateName);
    const query = `${stateName}, India`;
    setLocation(query);
    fetchWeather(query);
  };

  const handleSearch = (e) => {
    e.preventDefault();
    fetchWeather(location);
  };

  return (
    <Layout title={t("weatherTitle")} subtitle={t("weatherSub")}>
      <div className="space-y-6">
        <div className="card-agri p-5 space-y-4">
          <form onSubmit={handleSearch} className="grid grid-cols-1 md:grid-cols-12 gap-3">
            <div className="md:col-span-4">
              <label className="block text-xs font-semibold text-slate-600 mb-1">{t("indianState")}</label>
              <select
                value={selectedState}
                onChange={(e) => handleStateChange(e.target.value)}
                className="input-agri"
              >
                {Object.keys(INDIAN_STATES).map((st) => (
                  <option key={st} value={st}>{tOpt(st)}</option>
                ))}
              </select>
            </div>

            <div className="md:col-span-6 relative">
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                {t("cityTownVillage")}
              </label>
              <div className="relative">
                <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3 pointer-events-none" />
                <input
                  type="text"
                  value={location}
                  onChange={(e) => handleQueryChange(e.target.value)}
                  onFocus={() => suggestions.length > 0 && setShowDropdown(true)}
                  placeholder="Type any Indian city, town, or village (e.g., Bardoli, Gondal, Punsari)"
                  className="input-agri !pl-10 !pr-9"
                />
                {location && (
                  <button
                    type="button"
                    onClick={() => {
                      setLocation("");
                      setSuggestions([]);
                      setShowDropdown(false);
                    }}
                    className="absolute right-3 top-2.5 text-xs text-slate-400 hover:text-slate-700"
                    title="Clear location"
                  >
                    ✕
                  </button>
                )}
              </div>

              {showDropdown && suggestions.length > 0 && (
                <div className="absolute z-30 mt-1 w-full bg-white border border-emerald-200 rounded-xl shadow-lg max-h-60 overflow-y-auto">
                  {suggestions.map((item) => (
                    <button
                      type="button"
                      key={item.label}
                      onClick={() => {
                        setLocation(item.label);
                        fetchWeather(item.label);
                      }}
                      className="w-full text-left px-4 py-2.5 text-sm hover:bg-emerald-50 flex items-center gap-2 border-b border-slate-100 last:border-none"
                    >
                      <MapPin className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                      <span className="text-slate-800">{item.label}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>

            <div className="md:col-span-2 flex items-end">
              <button type="submit" disabled={loading} className="btn-agri w-full">
                {loading ? "..." : t("checkWeather")}
              </button>
            </div>
          </form>

          {/* Quick-select cities/villages for chosen Indian state */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-xs font-semibold text-slate-500">{t("quickLocations")} ({selectedState}):</span>
            {(INDIAN_STATES[selectedState] || []).map((city) => {
              const full = `${city}, ${selectedState}, India`;
              return (
                <button
                  key={city}
                  type="button"
                  onClick={() => {
                    setLocation(full);
                    fetchWeather(full);
                  }}
                  className="px-3 py-1 rounded-full text-xs font-medium bg-emerald-50 border border-emerald-200 text-emerald-800 hover:bg-emerald-100 transition"
                >
                  {city}
                </button>
              );
            })}
          </div>
        </div>

        <AlertBanner type="error" message={error} />

        {weather && (
          <>
            <div className="card-agri p-6 bg-gradient-to-br from-emerald-700 to-green-600 text-white border-none">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                <div>
                  <p className="text-xs uppercase tracking-wider text-emerald-100 font-semibold">
                    {weather.provider}
                  </p>
                  <h2 className="text-3xl font-extrabold mt-1">{weather.location}</h2>
                  <p className="text-lg text-emerald-50 mt-1">{tOpt(weather.current.condition)}</p>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <div className="p-3.5 rounded-2xl bg-white/15">
                    <Thermometer className="w-4 h-4 mb-1 text-emerald-100" />
                    <p className="text-xs text-emerald-100">{t("temperature")}</p>
                    <p className="text-xl font-bold">{weather.current.temperature_c}°C</p>
                  </div>
                  <div className="p-3.5 rounded-2xl bg-white/15">
                    <Droplets className="w-4 h-4 mb-1 text-emerald-100" />
                    <p className="text-xs text-emerald-100">{t("humidity")}</p>
                    <p className="text-xl font-bold">{weather.current.humidity}%</p>
                  </div>
                  <div className="p-3.5 rounded-2xl bg-white/15">
                    <Wind className="w-4 h-4 mb-1 text-emerald-100" />
                    <p className="text-xs text-emerald-100">Wind</p>
                    <p className="text-xl font-bold">{weather.current.wind_speed_kmh} km/h</p>
                  </div>
                  <div className="p-3.5 rounded-2xl bg-white/15">
                    <CloudRain className="w-4 h-4 mb-1 text-emerald-100" />
                    <p className="text-xs text-emerald-100">Precip</p>
                    <p className="text-xl font-bold">{weather.current.precipitation_mm} mm</p>
                  </div>
                </div>
              </div>
              <div className="mt-5 p-4 rounded-xl bg-white/10 text-sm text-emerald-50">
                <strong>{t("farmingAdvisory")}:</strong> {weather.farming_advisory}
              </div>
            </div>

            <div className="card-agri p-6">
              <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
                <CloudSun className="w-5 h-5 text-emerald-600" /> {t("forecast5Day")}
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-4">
                {weather.forecast?.map((day) => (
                  <div key={day.date} className="p-4 rounded-2xl bg-emerald-50/50 border border-emerald-100 text-center space-y-2">
                    <p className="text-xs font-bold text-slate-600">{day.date}</p>
                    <p className="text-sm font-semibold text-emerald-800">{tOpt(day.condition)}</p>
                    <p className="text-lg font-extrabold text-slate-900">
                      {day.temp_max}° <span className="text-sm font-normal text-slate-500">/ {day.temp_min}°</span>
                    </p>
                    <p className="text-xs text-sky-700 font-medium">Rain: {day.precipitation_mm} mm</p>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}
