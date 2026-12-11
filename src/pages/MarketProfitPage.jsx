import { useEffect, useState } from "react";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend } from "chart.js";
import { Calculator, Download, TrendingUp, Wallet } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { CROP_CATEGORIES } from "../data/crops";
import { useLanguage } from "../context/LanguageContext";

ChartJS.register(CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend);

export default function MarketProfitPage() {
  const { tOpt } = useLanguage();
  const [selectedCrop, setSelectedCrop] = useState("Wheat");
  const [prices, setPrices] = useState([]);
  const [trend, setTrend] = useState(null);

  const [profitForm, setProfitForm] = useState({
    crop: "Wheat",
    area_hectares: "3.0",
    seed_cost: "6000",
    fertilizer_cost: "9500",
    labor_cost: "15000",
    irrigation_cost: "4500",
    transport_cost: "3500",
    expected_yield_tons: "12.5",
    selling_price_per_ton: "24200",
  });
  const [profitResult, setProfitResult] = useState(null);
  const [profitHistory, setProfitHistory] = useState([]);
  const [error, setError] = useState("");

  const loadMarket = (cropName) => {
    api.get("/market/prices", { params: { crop: cropName } }).then((r) => setPrices(r.data.prices || [])).catch(() => {});
    api.get("/market/predict", { params: { crop: cropName } }).then((r) => setTrend(r.data)).catch(() => {});
  };

  const loadProfitHistory = () => {
    api.get("/profit/history").then((r) => setProfitHistory(r.data.history || [])).catch(() => {});
  };

  useEffect(() => {
    loadMarket(selectedCrop);
    loadProfitHistory();
  }, []);

  const calcProfit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const res = await api.post("/profit/calculate", profitForm);
      setProfitResult(res.data.report);
      loadProfitHistory();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const exportCsv = () => {
    const rows = [
      ["Crop", "Area (ha)", "Total Cost (INR)", "Revenue (INR)", "Net Profit (INR)"],
      ...profitHistory.map((h) => [h.crop, h.area_hectares, h.total_cost, h.expected_revenue, h.net_profit]),
    ];
    const csv = rows.map((r) => r.join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "agrismart_profit_report.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <Layout title="Market Price & Profit Calculator" subtitle="Mandi price trends, future price estimates, and farm profitability analysis">
      <div className="space-y-6">
        <AlertBanner type="error" message={error} />

        {/* Market Prices & Trend */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card-agri p-6 space-y-4">
            <div className="flex items-center justify-between gap-3">
              <h3 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-emerald-600" /> Mandi Market Prices
              </h3>
              <select
                value={selectedCrop}
                onChange={(e) => {
                  setSelectedCrop(e.target.value);
                  loadMarket(e.target.value);
                }}
                className="input-agri w-44"
              >
                {["Wheat", "Cotton", "Rice", "Tomato", "Potato", "Onion", "Groundnut"].map((c) => (
                  <option key={c} value={c}>{tOpt(c)}</option>
                ))}
              </select>
            </div>

            {trend && (
              <div className="grid grid-cols-2 gap-3">
                <div className="p-3.5 rounded-xl bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-100 dark:border-emerald-800">
                  <p className="text-xs text-slate-500">Current Avg Modal</p>
                  <p className="text-xl font-bold text-emerald-800 dark:text-emerald-300">₹{trend.current_avg_modal}/qtl</p>
                </div>
                <div className="p-3.5 rounded-xl bg-lime-50 dark:bg-lime-900/20 border border-lime-200 dark:border-lime-800">
                  <p className="text-xs text-slate-500">Next Month Estimate</p>
                  <p className="text-xl font-bold text-lime-800 dark:text-lime-300">₹{trend.predicted_next_month}/qtl</p>
                </div>
              </div>
            )}

            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 dark:bg-slate-800 text-slate-500 uppercase">
                  <tr>
                    <th className="px-3 py-2">Market (State)</th>
                    <th className="px-3 py-2">Min / Max</th>
                    <th className="px-3 py-2">Modal</th>
                    <th className="px-3 py-2">Type</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {prices.map((p) => (
                    <tr key={p.id}>
                      <td className="px-3 py-2 font-semibold">{p.market_name} ({p.state})</td>
                      <td className="px-3 py-2">₹{p.min_price} - ₹{p.max_price}</td>
                      <td className="px-3 py-2 font-bold text-emerald-700">₹{p.modal_price}</td>
                      <td className="px-3 py-2 uppercase text-[10px] font-semibold text-slate-500">{p.price_type}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-2">6-Week Price Trend ({tOpt(selectedCrop)})</h3>
            <p className="text-xs text-slate-500 mb-4">{trend?.note}</p>
            {trend?.trend && (
              <Line
                data={{
                  labels: trend.trend.map((x) => x.period),
                  datasets: [
                    {
                      label: "Modal Price (INR/Quintal)",
                      data: trend.trend.map((x) => x.price),
                      borderColor: "#16a34a",
                      backgroundColor: "rgba(22,163,74,0.15)",
                      tension: 0.35,
                    },
                  ],
                }}
                options={{ responsive: true, plugins: { legend: { position: "bottom" } } }}
              />
            )}
          </div>
        </div>

        {/* Profit Calculator */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="card-agri p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
              <Calculator className="w-5 h-5 text-emerald-600" /> Cost & Profit Calculator
            </h3>
            <form onSubmit={calcProfit} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold mb-1">Crop</label>
                <select value={profitForm.crop} onChange={(e) => setProfitForm({ ...profitForm, crop: e.target.value })} className="input-agri">
                  {CROP_CATEGORIES.map((cat) => (
                    <optgroup key={cat.group} label={tOpt(cat.group)}>
                      {cat.items.map((c) => <option key={c} value={c}>{tOpt(c)}</option>)}
                    </optgroup>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-2.5">
                {[
                  { key: "area_hectares", label: "Area (ha)" },
                  { key: "seed_cost", label: "Seeds (₹)" },
                  { key: "fertilizer_cost", label: "Fertilizer (₹)" },
                  { key: "labor_cost", label: "Labor (₹)" },
                  { key: "irrigation_cost", label: "Irrigation (₹)" },
                  { key: "transport_cost", label: "Transport (₹)" },
                  { key: "expected_yield_tons", label: "Yield (tons)" },
                  { key: "selling_price_per_ton", label: "Price/ton (₹)" },
                ].map((f) => (
                  <div key={f.key}>
                    <label className="block text-[11px] font-semibold mb-1">{f.label}</label>
                    <input
                      type="number"
                      step="0.1"
                      required
                      value={profitForm[f.key]}
                      onChange={(e) => setProfitForm({ ...profitForm, [f.key]: e.target.value })}
                      className="input-agri py-2 text-xs"
                    />
                  </div>
                ))}
              </div>
              <button type="submit" className="btn-agri w-full">
                <Wallet className="w-4 h-4" /> Calculate Net Profit
              </button>
            </form>
          </div>

          <div className="lg:col-span-2 space-y-6">
            {profitResult && (
              <div className="card-agri p-6 grid grid-cols-1 sm:grid-cols-3 gap-4 bg-gradient-to-br from-emerald-50/60 to-white dark:from-slate-800 dark:to-slate-900">
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">Total Cost</p>
                  <p className="text-2xl font-bold text-slate-900 dark:text-white">₹{profitResult.total_cost.toLocaleString()}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">Expected Revenue</p>
                  <p className="text-2xl font-bold text-emerald-700">₹{profitResult.expected_revenue.toLocaleString()}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold uppercase text-slate-500">Net Profit / Loss</p>
                  <p className={`text-2xl font-extrabold ${profitResult.net_profit >= 0 ? "text-emerald-600" : "text-rose-600"}`}>
                    ₹{profitResult.net_profit.toLocaleString()}
                  </p>
                </div>
              </div>
            )}

            <div className="card-agri p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-bold text-slate-900 dark:text-white">Saved Profitability Reports</h3>
                <button onClick={exportCsv} className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700 hover:underline">
                  <Download className="w-4 h-4" /> Download CSV
                </button>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 dark:bg-slate-800 text-slate-500 uppercase">
                    <tr>
                      <th className="px-3 py-2">Crop</th>
                      <th className="px-3 py-2">Area</th>
                      <th className="px-3 py-2">Total Cost</th>
                      <th className="px-3 py-2">Revenue</th>
                      <th className="px-3 py-2">Net Profit</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {profitHistory.map((h) => (
                      <tr key={h.id}>
                        <td className="px-3 py-2 font-semibold">{tOpt(h.crop)}</td>
                        <td className="px-3 py-2">{h.area_hectares} ha</td>
                        <td className="px-3 py-2">₹{h.total_cost.toLocaleString()}</td>
                        <td className="px-3 py-2">₹{h.expected_revenue.toLocaleString()}</td>
                        <td className={`px-3 py-2 font-bold ${h.net_profit >= 0 ? "text-emerald-600" : "text-rose-600"}`}>
                          ₹{h.net_profit.toLocaleString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
