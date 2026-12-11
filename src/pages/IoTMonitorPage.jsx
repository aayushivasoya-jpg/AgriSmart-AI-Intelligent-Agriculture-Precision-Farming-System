import { useEffect, useState } from "react";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend } from "chart.js";
import { Activity, Cpu, Droplets, Power, Thermometer, Wind } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";

ChartJS.register(CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend);

export default function IoTMonitorPage() {
  const [latest, setLatest] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [warning, setWarning] = useState("");

  const loadReadings = () => {
    api
      .get("/iot/readings")
      .then((res) => {
        setLatest(res.data.latest);
        setHistory(res.data.history || []);
      })
      .catch((err) => setError(getErrorMessage(err)));
  };

  useEffect(() => {
    loadReadings();
  }, []);

  const simulatePacket = async () => {
    setError("");
    setWarning("");
    setLoading(true);
    try {
      await api.post("/iot/simulate");
      loadReadings();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const togglePump = async (mode, state) => {
    setError("");
    setWarning("");
    try {
      const res = await api.post("/iot/pump", { operating_mode: mode, pump_state: state });
      if (res.data.warning) setWarning(res.data.warning);
      loadReadings();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const chartData = [...history].reverse();

  return (
    <Layout title="IoT Smart Soil Monitoring & Pump Automation" subtitle="ESP32 / ESP8266 HTTP telemetry, moisture alerts, and pump interlock">
      <div className="space-y-6">
        <AlertBanner type="error" message={error} />
        {warning && <AlertBanner type="error" message={warning} />}

        {/* Hardware / Simulation Banner */}
        <div className="card-agri p-5 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-emerald-100 text-emerald-700">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <p className="text-sm font-bold text-slate-900 dark:text-white">
                Node: {latest?.device_id || "ESP32-SIM-01"}
                {latest?.is_simulated && (
                  <span className="ml-2 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800">
                    SIMULATED SENSOR DATA
                  </span>
                )}
              </p>
              <p className="text-xs text-slate-500">HTTP endpoint: POST /api/iot/readings (supports ESP32 + DHT22 + Soil Moisture)</p>
            </div>
          </div>

          <button onClick={simulatePacket} disabled={loading} className="btn-agri">
            <Activity className="w-4 h-4" />
            {loading ? "Simulating..." : "Simulate Sensor Reading"}
          </button>
        </div>

        {/* Live Telemetry Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="card-agri p-5">
            <p className="text-xs font-semibold uppercase text-slate-500 flex items-center gap-1.5">
              <Droplets className="w-4 h-4 text-sky-600" /> Soil Moisture
            </p>
            <p className="text-3xl font-extrabold text-slate-900 dark:text-white mt-2">
              {latest?.soil_moisture ?? "—"}%
            </p>
            <p className="text-xs mt-1 text-slate-500">
              {(latest?.soil_moisture ?? 50) < 35 ? "⚠ Low moisture alert (<35%)" : "Optimal moisture range"}
            </p>
          </div>
          <div className="card-agri p-5">
            <p className="text-xs font-semibold uppercase text-slate-500 flex items-center gap-1.5">
              <Thermometer className="w-4 h-4 text-rose-500" /> DHT22 Temperature
            </p>
            <p className="text-3xl font-extrabold text-slate-900 dark:text-white mt-2">
              {latest?.temperature ?? "—"}°C
            </p>
            <p className="text-xs mt-1 text-slate-500">Soil pH: {latest?.soil_ph ?? "6.5"}</p>
          </div>
          <div className="card-agri p-5">
            <p className="text-xs font-semibold uppercase text-slate-500 flex items-center gap-1.5">
              <Wind className="w-4 h-4 text-emerald-600" /> Air Humidity
            </p>
            <p className="text-3xl font-extrabold text-slate-900 dark:text-white mt-2">
              {latest?.humidity ?? "—"}%
            </p>
            <p className="text-xs mt-1 text-slate-500">Mode: {latest?.operating_mode?.toUpperCase() || "AUTO"}</p>
          </div>
          <div className="card-agri p-5 flex flex-col justify-between">
            <div>
              <p className="text-xs font-semibold uppercase text-slate-500 flex items-center gap-1.5">
                <Power className="w-4 h-4 text-emerald-600" /> Water Pump Relay
              </p>
              <p className={`text-2xl font-extrabold mt-2 ${latest?.pump_state === "ON" ? "text-emerald-600" : "text-slate-700 dark:text-slate-300"}`}>
                {latest?.pump_state || "OFF"}
              </p>
            </div>
            <div className="flex gap-2 mt-3">
              <button
                onClick={() => togglePump("manual", "ON")}
                className="flex-1 py-1.5 rounded-lg bg-emerald-600 text-white text-xs font-bold hover:bg-emerald-700"
              >
                Manual ON
              </button>
              <button
                onClick={() => togglePump("manual", "OFF")}
                className="flex-1 py-1.5 rounded-lg bg-slate-200 text-slate-800 text-xs font-bold hover:bg-slate-300"
              >
                Manual OFF
              </button>
            </div>
          </div>
        </div>

        {/* Historical Sensor Chart */}
        <div className="card-agri p-6">
          <h3 className="font-bold text-slate-900 dark:text-white mb-4">Historical IoT Sensor Telemetry</h3>
          {chartData.length > 0 ? (
            <Line
              data={{
                labels: chartData.map((r) => `#${r.id}`),
                datasets: [
                  { label: "Soil Moisture (%)", data: chartData.map((r) => r.soil_moisture), borderColor: "#0284c7", tension: 0.3 },
                  { label: "Temperature (°C)", data: chartData.map((r) => r.temperature), borderColor: "#f97316", tension: 0.3 },
                  { label: "Humidity (%)", data: chartData.map((r) => r.humidity), borderColor: "#16a34a", tension: 0.3 },
                ],
              }}
              options={{ responsive: true, plugins: { legend: { position: "bottom" } } }}
            />
          ) : (
            <p className="text-sm text-slate-500">Click "Simulate Sensor Reading" to generate telemetry.</p>
          )}
        </div>
      </div>
    </Layout>
  );
}
