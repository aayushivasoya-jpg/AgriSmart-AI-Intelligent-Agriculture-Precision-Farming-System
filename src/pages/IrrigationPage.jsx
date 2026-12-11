import { useEffect, useState } from "react";
import { CheckCircle2, Droplets } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";
import { CROP_CATEGORIES } from "../data/crops";

const SOILS = ["Loamy", "Sandy", "Clayey", "Black", "Red", "Alluvial"];
const STAGES = ["Seedling", "Vegetative", "Flowering", "Fruiting", "Grain Filling", "Maturity"];

export default function IrrigationPage() {
  const { t, tOpt } = useLanguage();
  const [form, setForm] = useState({
    crop: "Tomato",
    soil_type: "Loamy",
    growth_stage: "Flowering",
    soil_moisture: "34",
    temperature: "30",
    humidity: "55",
    rainfall_forecast_mm: "1.5",
  });
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchHistory = () => {
    api.get("/irrigation/history").then((r) => setHistory(r.data.history)).catch(() => {});
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/irrigation/recommend", form);
      setResult(res.data.schedule);
      fetchHistory();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const markStatus = async (id, status) => {
    try {
      await api.patch(`/irrigation/${id}/status`, { status });
      fetchHistory();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  return (
    <Layout title={t("irrigTitle")} subtitle={t("irrigSub")}>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Droplets className="w-5 h-5 text-sky-600" /> {t("moistureFieldCond")}
          </h3>
          <AlertBanner type="error" message={error} />
          <form onSubmit={handleSubmit} className="space-y-3 mt-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("crop")}</label>
              <select value={form.crop} onChange={(e) => setForm({ ...form, crop: e.target.value })} className="input-agri">
                {CROP_CATEGORIES.map((cat) => (
                  <optgroup key={cat.group} label={tOpt(cat.group)}>
                    {cat.items.map((c) => <option key={c} value={c}>{tOpt(c)}</option>)}
                  </optgroup>
                ))}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("soilType")}</label>
                <select value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })} className="input-agri">
                  {SOILS.map((s) => <option key={s} value={s}>{tOpt(s)}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("growthStage")}</label>
                <select value={form.growth_stage} onChange={(e) => setForm({ ...form, growth_stage: e.target.value })} className="input-agri">
                  {STAGES.map((st) => <option key={st} value={st}>{tOpt(st)}</option>)}
                </select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("moisture")}</label>
                <input type="number" min="0" max="100" required value={form.soil_moisture} onChange={(e) => setForm({ ...form, soil_moisture: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("temperature")}</label>
                <input type="number" step="0.1" required value={form.temperature} onChange={(e) => setForm({ ...form, temperature: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("humidity")}</label>
                <input type="number" min="0" max="100" required value={form.humidity} onChange={(e) => setForm({ ...form, humidity: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("rainForecast")}</label>
                <input type="number" step="0.1" min="0" required value={form.rainfall_forecast_mm} onChange={(e) => setForm({ ...form, rainfall_forecast_mm: e.target.value })} className="input-agri" />
              </div>
            </div>
            <button type="submit" disabled={loading} className="btn-agri w-full">
              {loading ? "..." : t("generateIrrigPlan")}
            </button>
          </form>
        </div>

        <div className="lg:col-span-2 space-y-6">
          {result && (
            <div className="card-agri p-6 bg-gradient-to-br from-sky-50/70 to-white border-sky-200 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="text-xs font-semibold uppercase text-sky-700">Irrigation Decision</p>
                  <h2 className="text-2xl font-extrabold text-slate-900 mt-0.5">
                    {result.irrigation_needed ? `Irrigate ${result.recommended_water_mm} mm` : "No Irrigation Needed Today"}
                  </h2>
                </div>
                <span className="px-4 py-1.5 rounded-full bg-sky-600 text-white text-xs font-bold">
                  Every {result.frequency_days} Days · {result.best_time_of_day}
                </span>
              </div>
              <p className="text-sm text-slate-700">{result.schedule_notes}</p>
            </div>
          )}

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-4">{t("irrigSchedules")}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-slate-500 uppercase bg-slate-50">
                  <tr>
                    <th className="px-3 py-2.5">{t("crop")}</th>
                    <th className="px-3 py-2.5">{t("waterMm")}</th>
                    <th className="px-3 py-2.5">{t("windowCol")}</th>
                    <th className="px-3 py-2.5">{t("status")}</th>
                    <th className="px-3 py-2.5">{t("action")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {history.map((h) => (
                    <tr key={h.id}>
                      <td className="px-3 py-2.5 font-semibold text-slate-900">{tOpt(h.crop)} ({tOpt(h.growth_stage)})</td>
                      <td className="px-3 py-2.5 text-sky-700 font-bold">{h.recommended_water_mm} mm</td>
                      <td className="px-3 py-2.5 text-slate-600">{h.best_time_of_day}</td>
                      <td className="px-3 py-2.5">
                        <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize ${
                          h.status === "completed" ? "bg-emerald-100 text-emerald-800" : "bg-amber-100 text-amber-800"
                        }`}>
                          {h.status}
                        </span>
                      </td>
                      <td className="px-3 py-2.5">
                        {h.status !== "completed" && (
                          <button
                            onClick={() => markStatus(h.id, "completed")}
                            className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 hover:underline"
                          >
                            <CheckCircle2 className="w-3.5 h-3.5" /> {t("complete")}
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
