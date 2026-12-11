import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Bot, Bug, CloudSun, Cpu, Leaf, MapPin, ShieldCheck, Sprout, TrendingUp } from "lucide-react";

const FEATURES = [
  { icon: Sprout, title: "AI Crop & Yield Advisor", desc: "Trained ML models predict top 5 suitable crops and expected harvest tonnage." },
  { icon: Bug, title: "Leaf Disease Detection", desc: "Upload or capture leaf photos for neural-network pathology diagnosis." },
  { icon: Cpu, title: "ESP32 IoT & Pump Control", desc: "Real-time soil moisture, temperature, humidity, and automated pump safety." },
  { icon: MapPin, title: "Satellite NDVI & Farm Map", desc: "Interactive Leaflet farm boundaries and Sentinel-2 vegetation health maps." },
  { icon: CloudSun, title: "Live Weather & Pest Risk", desc: "India-aware village/city weather forecasts with early pest outbreak warnings." },
  { icon: Bot, title: "13-Language AgriAI Chat", desc: "Multilingual Gemini-powered agronomy guidance across English & 12 Indian languages." },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-white to-lime-50 text-slate-900">
      <header className="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-600 to-green-700 flex items-center justify-center text-white shadow-sm">
            <Leaf className="w-5 h-5" />
          </div>
          <span className="font-extrabold text-xl text-slate-900">AgriSmart AI</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="px-4 py-2 rounded-xl text-sm font-semibold text-emerald-800 hover:bg-emerald-100 transition">
            Sign In
          </Link>
          <Link to="/register" className="btn-agri">
            Get Started
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12 space-y-16">
        <motion.section
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45 }}
          className="text-center max-w-3xl mx-auto space-y-6"
        >
          <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-emerald-100 text-emerald-800 text-xs font-bold uppercase tracking-wider">
            <TrendingUp className="w-3.5 h-3.5" /> Intelligent Agriculture & Precision Farming
          </span>
          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-slate-900 leading-tight">
            Data-Driven Farming with <span className="text-emerald-600">AI, IoT & Satellite</span> Intelligence
          </h1>
          <p className="text-base sm:text-lg text-slate-600">
            Empowering Farmers, Agriculture Experts, and Administrators with real-time soil telemetry, crop & yield
            predictions, leaf disease detection, market forecasts, and 13 Indian languages.
          </p>
          <div className="flex flex-wrap justify-center gap-4 pt-2">
            <Link to="/login" className="btn-agri px-7 py-3 text-base">
              Launch Platform
            </Link>
            <Link
              to="/register"
              className="px-7 py-3 rounded-xl border border-emerald-300 bg-white text-emerald-800 font-semibold hover:bg-emerald-50 transition"
            >
              Create Farmer Account
            </Link>
          </div>
        </motion.section>

        <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map(({ icon: Icon, title, desc }, idx) => (
            <motion.div
              key={title}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className="card-agri p-6 space-y-3 hover:shadow-md transition"
            >
              <div className="w-11 h-11 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center">
                <Icon className="w-5 h-5" />
              </div>
              <h3 className="font-bold text-slate-900 text-lg">{title}</h3>
              <p className="text-sm text-slate-600">{desc}</p>
            </motion.div>
          ))}
        </section>

        <section className="card-agri p-8 bg-gradient-to-r from-emerald-700 to-green-700 text-white border-none flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="flex items-center gap-2 text-emerald-200 text-xs font-bold uppercase">
              <ShieldCheck className="w-4 h-4" /> Three Dedicated Portals
            </div>
            <h2 className="text-2xl font-extrabold">Farmer · Agriculture Expert · Administrator</h2>
            <p className="text-sm text-emerald-100">
              Sign in with one-click demo credentials for any role to explore live dashboards, IoT telemetry, and reports.
            </p>
          </div>
          <Link to="/login" className="px-6 py-3 rounded-xl bg-white text-emerald-800 font-bold hover:bg-emerald-50 transition shrink-0">
            Open Login Portal
          </Link>
        </section>
      </main>
    </div>
  );
}
