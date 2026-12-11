import { useEffect, useState } from "react";
import { TrendingUp } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";
import { CROP_CATEGORIES } from "../data/crops";

const REGIONS = ["North Plains", "Central Plateau", "Coastal Delta", "Western Arid", "Southern Highland"];
const SEASONS = ["Kharif", "Rabi", "Zaid", "Whole Year"];

export default function YieldPredictionPage() {
  const { t, tOpt } = useLanguage();
  const [form, setForm] = useState({
    crop: "Wheat",
    region: "North Plains",
    season: "Rabi",
    area_hectares: "4.5",
    rainfall_mm: "650",
    temperature_c: "22",
    fertilizer_kg_per_ha: "130",
    pesticide_kg_per_ha: "3.2",
  });
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchHistory = () => {
    api.get("/yield/history").then((r) => setHistory(r.data.history)).catch(() => {});
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/yield/predict", form);
      setResult(res.data.prediction);
      fetchHistory();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout title={t("yieldTitle")} subtitle={t("yieldSub")}>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-emerald-600" /> {t("fieldInputParams")}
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
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("region")}</label>
              <select value={form.region} onChange={(e) => setForm({ ...form, region: e.target.value })} className="input-agri">
                {REGIONS.map((r) => <option key={r} value={r}>{tOpt(r)}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("season")}</label>
              <select value={form.season} onChange={(e) => setForm({ ...form, season: e.target.value })} className="input-agri">
                {SEASONS.map((s) => <option key={s} value={s}>{tOpt(s)}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("areaHa")}</label>
                <input type="number" step="0.1" min="0.1" required value={form.area_hectares} onChange={(e) => setForm({ ...form, area_hectares: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("rainfall")}</label>
                <input type="number" step="1" min="0" required value={form.rainfall_mm} onChange={(e) => setForm({ ...form, rainfall_mm: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("temperature")}</label>
                <input type="number" step="0.1" required value={form.temperature_c} onChange={(e) => setForm({ ...form, temperature_c: e.target.value })} className="input-agri" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{t("fertKgHa")}</label>
                <input type="number" step="1" min="0" required value={form.fertilizer_kg_per_ha} onChange={(e) => setForm({ ...form, fertilizer_kg_per_ha: e.target.value })} className="input-agri" />
              </div>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">{t("pestKgHa")}</label>
              <input type="number" step="0.1" min="0" required value={form.pesticide_kg_per_ha} onChange={(e) => setForm({ ...form, pesticide_kg_per_ha: e.target.value })} className="input-agri" />
            </div>
            <button type="submit" disabled={loading} className="btn-agri w-full">
              {loading ? "..." : t("predictHarvestYield")}
            </button>
          </form>
        </div>

        <div className="lg:col-span-2 space-y-6">
          {result && (
            <div className="card-agri p-6 bg-gradient-to-br from-lime-50/70 to-white border-lime-200">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="p-4 rounded-2xl bg-white border border-lime-200">
                  <p className="text-xs font-semibold text-slate-500 uppercase">Predicted Yield</p>
                  <p className="text-3xl font-extrabold text-emerald-700 mt-1">{result.predicted_yield_ton_per_ha} t/ha</p>
                </div>
                <div className="p-4 rounded-2xl bg-emerald-600 text-white">
                  <p className="text-xs font-semibold text-emerald-100 uppercase">Total Expected Production</p>
                  <p className="text-3xl font-extrabold mt-1">{result.total_expected_production_tons} tons</p>
                </div>
              </div>
              <p className="text-sm text-slate-700 mt-4">{result.explanation}</p>
            </div>
          )}

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-4">{t("yieldHistory")}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-slate-500 uppercase bg-slate-50">
                  <tr>
                    <th className="px-3 py-2.5">{t("crop")}</th>
                    <th className="px-3 py-2.5">{t("region")}</th>
                    <th className="px-3 py-2.5">{t("areaHa")}</th>
                    <th className="px-3 py-2.5">{t("yieldTHa")}</th>
                    <th className="px-3 py-2.5">{t("totalTons")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {history.map((h) => (
                    <tr key={h.id}>
                      <td className="px-3 py-2.5 font-semibold text-slate-900">{tOpt(h.crop)}</td>
                      <td className="px-3 py-2.5 text-slate-600">{tOpt(h.region)} ({tOpt(h.season)})</td>
                      <td className="px-3 py-2.5 text-slate-600">{h.area_hectares} ha</td>
                      <td className="px-3 py-2.5 font-medium text-emerald-700">{h.predicted_yield_ton_per_ha}</td>
                      <td className="px-3 py-2.5 font-bold text-slate-900">{h.total_expected_production_tons}</td>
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
