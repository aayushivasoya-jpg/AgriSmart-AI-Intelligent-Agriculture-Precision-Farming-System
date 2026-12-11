import { useEffect, useState } from "react";
import { Sprout } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";

export default function CropRecommendationPage() {
  const { t, tOpt } = useLanguage();
  const [form, setForm] = useState({
    nitrogen: "85",
    phosphorus: "48",
    potassium: "40",
    temperature: "24",
    humidity: "82",
    ph: "6.4",
    rainfall: "225",
  });
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchHistory = () => {
    api.get("/crop/history").then((r) => setHistory(r.data.history)).catch(() => {});
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/crop/recommend", form);
      setResult(res.data.prediction);
      fetchHistory();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout title={t("cropTitle")} subtitle={t("cropSub")}>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1 card-agri p-6">
          <h3 className="font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Sprout className="w-5 h-5 text-emerald-600" /> {t("soilClimateInputs")}
          </h3>
          <AlertBanner type="error" message={error} />
          <form onSubmit={handleSubmit} className="space-y-3 mt-3">
            {[
              { key: "nitrogen", label: t("nitrogen"), min: 0, max: 200 },
              { key: "phosphorus", label: t("phosphorus"), min: 0, max: 200 },
              { key: "potassium", label: t("potassium"), min: 0, max: 250 },
              { key: "temperature", label: t("temperature"), min: -5, max: 55, step: "0.1" },
              { key: "humidity", label: t("humidity"), min: 0, max: 100, step: "0.1" },
              { key: "ph", label: t("soilPh"), min: 3, max: 10, step: "0.1" },
              { key: "rainfall", label: t("rainfall"), min: 0, max: 500, step: "0.1" },
            ].map((f) => (
              <div key={f.key}>
                <label className="block text-xs font-semibold text-slate-700 mb-1">{f.label}</label>
                <input
                  type="number"
                  required
                  min={f.min}
                  max={f.max}
                  step={f.step || "1"}
                  value={form[f.key]}
                  onChange={(e) => setForm({ ...form, [f.key]: e.target.value })}
                  className="input-agri"
                />
              </div>
            ))}
            <button type="submit" disabled={loading} className="btn-agri w-full mt-2">
              {loading ? "..." : t("predictBestCrop")}
            </button>
          </form>
        </div>

        <div className="lg:col-span-2 space-y-6">
          {result && (
            <div className="card-agri p-6 border-emerald-200 bg-gradient-to-br from-emerald-50/70 to-white">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <span className="text-xs font-semibold uppercase tracking-wider text-emerald-700">
                    Recommended Crop
                  </span>
                  <h2 className="text-3xl font-extrabold text-slate-900 capitalize mt-1">
                    {result.recommended_crop}
                  </h2>
                </div>
                <div className="px-4 py-2 rounded-2xl bg-emerald-600 text-white text-center">
                  <p className="text-[11px] uppercase">Confidence</p>
                  <p className="text-xl font-bold">{result.confidence}%</p>
                </div>
              </div>
              <p className="text-sm text-slate-700 mt-4 leading-relaxed">{result.explanation}</p>
              {result.top_alternatives?.length > 0 && (
                <div className="mt-4 pt-4 border-t border-emerald-100">
                  <p className="text-xs font-semibold text-slate-500 mb-2">Alternative Suitable Crops</p>
                  <div className="flex flex-wrap gap-2">
                    {result.top_alternatives.map((alt) => (
                      <span
                        key={alt.crop}
                        className="px-3 py-1 rounded-full bg-white border border-emerald-200 text-xs font-semibold text-emerald-800 capitalize"
                      >
                        {alt.crop} ({alt.confidence}%)
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-4">{t("recentCropRecs")}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs text-slate-500 uppercase bg-slate-50">
                  <tr>
                    <th className="px-3 py-2.5">{t("crop")}</th>
                    <th className="px-3 py-2.5">N / P / K</th>
                    <th className="px-3 py-2.5">{t("soilPh")}</th>
                    <th className="px-3 py-2.5">{t("rainfall")}</th>
                    <th className="px-3 py-2.5">{t("confidence")}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {history.map((h) => (
                    <tr key={h.id}>
                      <td className="px-3 py-2.5 font-semibold text-emerald-800 capitalize">{tOpt(h.recommended_crop)}</td>
                      <td className="px-3 py-2.5 text-slate-600">{h.nitrogen}/{h.phosphorus}/{h.potassium}</td>
                      <td className="px-3 py-2.5 text-slate-600">{h.ph}</td>
                      <td className="px-3 py-2.5 text-slate-600">{h.rainfall} mm</td>
                      <td className="px-3 py-2.5 font-medium">{h.confidence}%</td>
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
