import { useEffect, useState } from "react";
import {
  Chart as ChartJS,
  ArcElement,
  BarElement,
  CategoryScale,
  Legend,
  LinearScale,
  Tooltip,
} from "chart.js";
import { Bar, Doughnut } from "react-chartjs-2";
import { Bug, CloudSun, Cpu, Droplets, FlaskConical, MapPin, Sprout, TrendingUp, Users, Wallet } from "lucide-react";
import Layout from "../components/Layout";
import StatCard from "../components/StatCard";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";

ChartJS.register(CategoryScale, LinearScale, BarElement, ArcElement, Tooltip, Legend);

export default function DashboardPage() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/analytics/summary")
      .then((res) => setData(res.data))
      .catch((err) => setError(getErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <Layout title="Analytics Dashboard" subtitle="Real-time farm intelligence & model insights">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 animate-pulse">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-28 bg-emerald-100/50 rounded-2xl" />
          ))}
        </div>
      </Layout>
    );
  }

  const kpis = data?.kpis || {};
  const cropDist = data?.charts?.crop_distribution || [];
  const yieldSeries = data?.charts?.yield_by_crop || [];
  const diseaseDist = data?.charts?.disease_distribution || [];
  const weather = data?.weather;
  const metrics = data?.model_metrics || {};

  return (
    <Layout title={t("navDashboard")} subtitle="Real-time farm intelligence, weather, and ML insights">
      <div className="space-y-6">
        <AlertBanner type="error" message={error} />

        {/* KPI Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <StatCard title={t("kpiCrop")} value={kpis.crop_predictions ?? 0} subtitle="ML recommendations" icon={Sprout} accent="emerald" />
          <StatCard title={t("kpiYield")} value={kpis.yield_predictions ?? 0} subtitle="Production estimates" icon={TrendingUp} accent="lime" />
          <StatCard title={t("kpiDisease")} value={kpis.disease_reports ?? 0} subtitle="Leaf pathology checks" icon={Bug} accent="rose" />
          <StatCard title={t("kpiFert")} value={kpis.fertilizer_plans ?? 0} subtitle="NPK prescriptions" icon={FlaskConical} accent="amber" />
          <StatCard title={t("kpiIrrig")} value={kpis.irrigation_schedules ?? 0} subtitle="Water schedules" icon={Droplets} accent="sky" />
        </div>

        {/* Platform & IoT Overview Row */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard title="Registered Farmers" value={kpis.total_farmers ?? 0} subtitle="Active platform accounts" icon={Users} accent="emerald" />
          <StatCard title="Monitored Farms" value={kpis.total_farms ?? 0} subtitle="Mapped Geo-plots" icon={MapPin} accent="lime" />
          <StatCard
            title="IoT Soil Moisture"
            value={kpis.latest_iot ? `${kpis.latest_iot.soil_moisture}%` : "N/A"}
            subtitle={kpis.latest_iot ? `Pump: ${kpis.latest_iot.pump_state} · ${kpis.latest_iot.temperature}°C` : "No sensor packets"}
            icon={Cpu}
            accent="sky"
          />
          <StatCard
            title="Estimated Net Profit"
            value={`₹${(kpis.total_net_profit ?? 0).toLocaleString()}`}
            subtitle="Calculated farm profitability"
            icon={Wallet}
            accent="amber"
          />
        </div>

        {/* Weather Banner */}
        {weather && (
          <div className="card-agri p-5 bg-gradient-to-r from-emerald-700 to-green-600 text-white border-none flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="flex items-center gap-4">
              <div className="p-3 rounded-2xl bg-white/15">
                <CloudSun className="w-8 h-8" />
              </div>
              <div>
                <p className="text-xs uppercase tracking-wider text-emerald-100 font-semibold">
                  {t("liveWeather")} · {weather.location} ({weather.provider})
                </p>
                <p className="text-2xl font-bold mt-0.5">
                  {weather.current.temperature_c}°C · {weather.current.condition}
                </p>
                <p className="text-xs text-emerald-100 mt-1">{weather.farming_advisory}</p>
              </div>
            </div>
            <div className="flex gap-6 text-sm shrink-0">
              <div>
                <p className="text-emerald-200 text-xs">Humidity</p>
                <p className="font-bold">{weather.current.humidity}%</p>
              </div>
              <div>
                <p className="text-emerald-200 text-xs">Wind</p>
                <p className="font-bold">{weather.current.wind_speed_kmh} km/h</p>
              </div>
              <div>
                <p className="text-emerald-200 text-xs">Rain</p>
                <p className="font-bold">{weather.current.precipitation_mm} mm</p>
              </div>
            </div>
          </div>
        )}

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-1">{t("yieldChartTitle")}</h3>
            <p className="text-xs text-slate-500 mb-4">Total metric tons predicted across your farm records</p>
            {yieldSeries.length > 0 ? (
              <Bar
                data={{
                  labels: yieldSeries.map((r) => r.crop),
                  datasets: [
                    {
                      label: "Total Production (tons)",
                      data: yieldSeries.map((r) => r.total_tons),
                      backgroundColor: "#16a34a",
                      borderRadius: 8,
                    },
                    {
                      label: "Avg Yield (t/ha)",
                      data: yieldSeries.map((r) => r.avg_yield),
                      backgroundColor: "#84cc16",
                      borderRadius: 8,
                    },
                  ],
                }}
                options={{ responsive: true, plugins: { legend: { position: "bottom" } } }}
              />
            ) : (
              <p className="text-sm text-slate-500 py-12 text-center">No yield predictions recorded yet.</p>
            )}
          </div>

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-1">{t("cropChartTitle")}</h3>
            <p className="text-xs text-slate-500 mb-4">Frequency of AI crop recommendations</p>
            {cropDist.length > 0 ? (
              <div className="max-w-xs mx-auto">
                <Doughnut
                  data={{
                    labels: cropDist.map((c) => c.label.toUpperCase()),
                    datasets: [
                      {
                        data: cropDist.map((c) => c.count),
                        backgroundColor: ["#16a34a", "#22c55e", "#84cc16", "#0ea5e9", "#f59e0b", "#10b981", "#6366f1", "#ec4899"],
                      },
                    ],
                  }}
                  options={{ responsive: true, plugins: { legend: { position: "bottom" } } }}
                />
              </div>
            ) : (
              <p className="text-sm text-slate-500 py-12 text-center">No crop recommendations recorded yet.</p>
            )}
          </div>
        </div>

        {/* Disease Breakdown & Model Accuracy */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-4">{t("diseaseSummary")}</h3>
            {diseaseDist.length > 0 ? (
              <div className="space-y-3">
                {diseaseDist.map((d) => (
                  <div key={d.label} className="flex items-center justify-between px-4 py-2.5 rounded-xl bg-slate-50">
                    <span className="text-sm font-medium text-slate-800">{d.label}</span>
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
                      {d.count} report{d.count > 1 ? "s" : ""}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No disease scans yet.</p>
            )}
          </div>

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 mb-4">{t("modelBenchmarks")}</h3>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div className="p-3.5 rounded-xl bg-emerald-50/70 border border-emerald-100">
                <p className="text-xs text-slate-500">Crop Recommendation</p>
                <p className="font-bold text-emerald-800 text-lg">
                  {metrics.crop?.accuracy ? `${(metrics.crop.accuracy * 100).toFixed(1)}% Acc` : "Active"}
                </p>
                <p className="text-[11px] text-slate-500 truncate">{metrics.crop?.best_model}</p>
              </div>
              <div className="p-3.5 rounded-xl bg-lime-50/70 border border-lime-200">
                <p className="text-xs text-slate-500">Yield Prediction</p>
                <p className="font-bold text-lime-800 text-lg">
                  {metrics.yield?.r2_score ? `R² ${metrics.yield.r2_score}` : "Active"}
                </p>
                <p className="text-[11px] text-slate-500 truncate">{metrics.yield?.best_model}</p>
              </div>
              <div className="p-3.5 rounded-xl bg-amber-50/70 border border-amber-100">
                <p className="text-xs text-slate-500">Fertilizer Model</p>
                <p className="font-bold text-amber-800 text-lg">
                  {metrics.fertilizer?.accuracy ? `${(metrics.fertilizer.accuracy * 100).toFixed(1)}% Acc` : "Active"}
                </p>
                <p className="text-[11px] text-slate-500 truncate">{metrics.fertilizer?.best_model}</p>
              </div>
              <div className="p-3.5 rounded-xl bg-sky-50/70 border border-sky-100">
                <p className="text-xs text-slate-500">Disease Detection</p>
                <p className="font-bold text-sky-800 text-lg">
                  {metrics.disease?.accuracy ? `${(metrics.disease.accuracy * 100).toFixed(1)}% Acc` : "Active"}
                </p>
                <p className="text-[11px] text-slate-500 truncate">{metrics.disease?.best_model}</p>
              </div>
            </div>
          </div>
          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-4">Mandi Market Price Snapshot</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
              {(data?.market_snapshot || []).map((m, i) => (
                <div key={i} className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-100 dark:border-slate-700">
                  <p className="text-xs font-bold text-emerald-700 dark:text-emerald-400">{m.crop}</p>
                  <p className="text-lg font-extrabold text-slate-900 dark:text-white">₹{m.modal_price}</p>
                  <p className="text-[11px] text-slate-500 truncate">{m.market_name}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
