import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend } from "chart.js";
import { MapPin, Plus, Satellite, Trash2 } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";

ChartJS.register(CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend);

export default function SatelliteMapPage() {
  const mapRef = useRef(null);
  const mapInstance = useRef(null);
  const [farms, setFarms] = useState([]);
  const [ndvi, setNdvi] = useState(null);
  const [form, setForm] = useState({
    name: "",
    crop: "Cotton",
    area_hectares: "2.5",
    latitude: "22.5645",
    longitude: "72.9289",
    soil_type: "Black",
  });
  const [error, setError] = useState("");

  const loadFarms = () => {
    api.get("/farms").then((r) => setFarms(r.data.farms || [])).catch(() => {});
  };

  const analyzeNdvi = async (farm) => {
    try {
      const res = await api.post("/satellite/ndvi", {
        farm_name: farm.name,
        latitude: farm.latitude,
        longitude: farm.longitude,
      });
      setNdvi(res.data.ndvi);
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  useEffect(() => {
    loadFarms();
    analyzeNdvi({ name: "Anand Green Plot A", latitude: 22.5645, longitude: 72.9289 });
  }, []);

  useEffect(() => {
    if (!mapRef.current) return;
    if (!mapInstance.current) {
      mapInstance.current = L.map(mapRef.current).setView([22.5645, 72.9289], 6);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "© OpenStreetMap contributors",
      }).addTo(mapInstance.current);
    }
    const map = mapInstance.current;
    map.eachLayer((layer) => {
      if (layer instanceof L.CircleMarker || layer instanceof L.Polygon) {
        map.removeLayer(layer);
      }
    });
    farms.forEach((f) => {
      L.circleMarker([f.latitude, f.longitude], {
        radius: 9,
        color: "#15803d",
        fillColor: "#22c55e",
        fillOpacity: 0.75,
      })
        .bindPopup(`<b>${f.name}</b><br/>Crop: ${f.crop} (${f.area_hectares} ha)`)
        .addTo(map);
    });
  }, [farms]);

  const addFarm = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/farms", form);
      setForm({ ...form, name: "" });
      loadFarms();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  const deleteFarm = async (id) => {
    await api.delete(`/farms/${id}`).catch(() => {});
    loadFarms();
  };

  const ndviColor = (v) => {
    if (v >= 0.65) return "bg-emerald-600 text-white";
    if (v >= 0.45) return "bg-lime-400 text-slate-900";
    return "bg-amber-400 text-slate-900";
  };

  return (
    <Layout title="Satellite Crop Health (NDVI) & Farm Mapping" subtitle="OpenStreetMap interactive farm plots & Sentinel-2 NDVI vegetation health">
      <div className="space-y-6">
        <AlertBanner type="error" message={error} />

        {/* Map + Add Farm */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="card-agri p-6 space-y-4">
            <h3 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <MapPin className="w-5 h-5 text-emerald-600" /> Register Farm Plot
            </h3>
            <form onSubmit={addFarm} className="space-y-3">
              <input type="text" required placeholder="Plot Name (e.g., Plot C)" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="input-agri" />
              <div className="grid grid-cols-2 gap-2.5">
                <input type="text" required placeholder="Crop" value={form.crop} onChange={(e) => setForm({ ...form, crop: e.target.value })} className="input-agri" />
                <input type="number" step="0.1" required placeholder="Area (ha)" value={form.area_hectares} onChange={(e) => setForm({ ...form, area_hectares: e.target.value })} className="input-agri" />
                <input type="number" step="0.0001" required placeholder="Latitude" value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} className="input-agri" />
                <input type="number" step="0.0001" required placeholder="Longitude" value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} className="input-agri" />
              </div>
              <button type="submit" className="btn-agri w-full">
                <Plus className="w-4 h-4" /> Pin Farm on Map
              </button>
            </form>

            <div className="divide-y divide-slate-100 dark:divide-slate-800 max-h-52 overflow-y-auto">
              {farms.map((f) => (
                <div key={f.id} className="py-2.5 flex items-center justify-between gap-2">
                  <div className="cursor-pointer" onClick={() => analyzeNdvi(f)}>
                    <p className="text-sm font-semibold text-emerald-700 hover:underline">{f.name}</p>
                    <p className="text-xs text-slate-500">{f.crop} · {f.area_hectares} ha · ({f.latitude}, {f.longitude})</p>
                  </div>
                  <button onClick={() => deleteFarm(f.id)} className="p-1.5 text-rose-600 hover:bg-rose-50 rounded-lg">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-2 card-agri p-4">
            <div ref={mapRef} className="w-full h-96 rounded-xl z-10" />
          </div>
        </div>

        {/* Satellite NDVI */}
        {ndvi && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="card-agri p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <Satellite className="w-5 h-5 text-emerald-600" /> NDVI Field Grid: {ndvi.farm_name}
                </h3>
                <span className="px-2.5 py-1 rounded-full text-[11px] font-bold bg-amber-100 text-amber-800">
                  {ndvi.mode}
                </span>
              </div>

              <div className="grid grid-cols-3 gap-3 text-center">
                <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-900/20">
                  <p className="text-xs text-slate-500">Avg NDVI</p>
                  <p className="text-xl font-extrabold text-emerald-700">{ndvi.average_ndvi}</p>
                </div>
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800">
                  <p className="text-xs text-slate-500">Canopy Status</p>
                  <p className="text-xs font-bold mt-1">{ndvi.health_status}</p>
                </div>
                <div className="p-3 rounded-xl bg-amber-50 dark:bg-amber-900/20">
                  <p className="text-xs text-slate-500">Stress Zones</p>
                  <p className="text-xl font-extrabold text-amber-700">{ndvi.stressed_cells}/{ndvi.total_cells}</p>
                </div>
              </div>

              <div className="grid grid-cols-6 gap-1.5">
                {ndvi.grid.flat().map((val, idx) => (
                  <div key={idx} className={`py-2.5 rounded-lg text-center text-xs font-bold ${ndviColor(val)}`}>
                    {val}
                  </div>
                ))}
              </div>
            </div>

            <div className="card-agri p-6">
              <h3 className="font-bold text-slate-900 dark:text-white mb-4">6-Month Vegetation Health Trend (NDVI)</h3>
              <Line
                data={{
                  labels: ndvi.timeline.map((t) => t.month),
                  datasets: [
                    {
                      label: "NDVI Index (0.0 - 1.0)",
                      data: ndvi.timeline.map((t) => t.ndvi),
                      borderColor: "#16a34a",
                      tension: 0.35,
                    },
                  ],
                }}
                options={{ responsive: true, scales: { y: { min: 0, max: 1 } } }}
              />
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
