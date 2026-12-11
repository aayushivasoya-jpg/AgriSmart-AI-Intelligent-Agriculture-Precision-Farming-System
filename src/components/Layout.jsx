import { useEffect, useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  BarChart3,
  Bell,
  Bot,
  Bug,
  CloudSun,
  Cpu,
  Database,
  Droplets,
  ExternalLink,
  FileText,
  FlaskConical,
  Globe,
  Landmark,
  Leaf,
  LogOut,
  MapPin,
  Menu,
  Moon,
  ShieldAlert,
  ShieldCheck,
  Sprout,
  Stethoscope,
  Sun,
  TrendingUp,
  UserCircle,
  Wallet,
  X,
} from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";

export default function Layout({ children, title, subtitle }) {
  const { user, logout, isAdmin, isExpert } = useAuth();
  const { lang, setLang, t, languages } = useLanguage();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [dark, setDark] = useState(() => localStorage.getItem("agrismart_dark") === "1");
  const [notifs, setNotifs] = useState([]);
  const [unread, setUnread] = useState(0);
  const [notifOpen, setNotifOpen] = useState(false);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("agrismart_dark", dark ? "1" : "0");
  }, [dark]);

  const loadNotifs = () => {
    api
      .get("/notifications")
      .then((res) => {
        setNotifs(res.data.notifications || []);
        setUnread(res.data.unread_count || 0);
      })
      .catch(() => {});
  };

  useEffect(() => {
    loadNotifs();
  }, []);

  const markAllRead = async () => {
    await api.post("/notifications/read-all").catch(() => {});
    loadNotifs();
  };

  const navGroups = [
    {
      label: "Overview",
      items: [
        { to: "/dashboard", label: t("navDashboard"), icon: BarChart3 },
        { to: "/reports", label: "PDF Reports", icon: FileText },
      ],
    },
    {
      label: "AI & Crop Science",
      items: [
        { to: "/crop-recommendation", label: t("navCrop"), icon: Sprout },
        { to: "/yield-prediction", label: t("navYield"), icon: TrendingUp },
        { to: "/disease-detection", label: t("navDisease"), icon: Bug },
        { to: "/fertilizer", label: t("navFertilizer"), icon: FlaskConical },
        { to: "/pest-risk", label: "Pest Risk AI", icon: ShieldAlert },
      ],
    },
    {
      label: "IoT, Weather & Satellite",
      items: [
        { to: "/iot", label: "IoT Soil Monitor", icon: Cpu },
        { to: "/irrigation", label: t("navIrrigation"), icon: Droplets },
        { to: "/weather", label: t("navWeather"), icon: CloudSun },
        { to: "/satellite-map", label: "Satellite & Map", icon: MapPin },
      ],
    },
    {
      label: "Market & Advisory",
      items: [
        { to: "/market-profit", label: "Market & Profit", icon: Wallet },
        { to: "/schemes", label: "Govt Schemes", icon: Landmark },
        { to: "/assistant", label: t("navAssistant"), icon: Bot },
        { to: "/profile", label: "My Profile", icon: UserCircle },
      ],
    },
  ];

  const adminItems = [];
  if (isExpert) {
    adminItems.push({ to: "/expert", label: "Expert Console", icon: Stethoscope });
  }
  if (isAdmin) {
    adminItems.push({ to: "/admin", label: t("navAdmin"), icon: ShieldCheck });
  }
  if (adminItems.length > 0) {
    navGroups.push({ label: "Administration", items: adminItems });
  }

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex bg-[#f6faf7] dark:bg-slate-950 dark:text-slate-100">
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-slate-900/40 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Forest-Emerald Modern Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-72 bg-gradient-to-b from-emerald-950 via-emerald-900 to-green-950 text-emerald-50 flex flex-col transition-transform duration-200 shadow-xl ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        }`}
      >
        <div className="flex items-center justify-between px-5 py-5 border-b border-emerald-800/70">
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => navigate("/")}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-400 to-lime-400 flex items-center justify-center text-emerald-950 shadow-md">
              <Leaf className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-extrabold text-white tracking-tight leading-tight">AgriSmart AI</h1>
              <p className="text-[11px] font-medium text-emerald-300">{t("appTagline")}</p>
            </div>
          </div>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden p-1.5 rounded-lg text-emerald-200 hover:bg-emerald-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 px-3 py-4 space-y-5 overflow-y-auto">
          {navGroups.map((grp) => (
            <div key={grp.label}>
              <p className="px-3 mb-1.5 text-[10px] font-bold uppercase tracking-widest text-emerald-400/80">
                {grp.label}
              </p>
              <div className="space-y-0.5">
                {grp.items.map(({ to, label, icon: Icon }) => (
                  <NavLink
                    key={to}
                    to={to}
                    onClick={() => setSidebarOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3.5 py-2 rounded-xl text-xs sm:text-sm font-medium transition ${
                        isActive
                          ? "bg-white text-emerald-950 shadow-md font-semibold"
                          : "text-emerald-100/85 hover:bg-emerald-800/60 hover:text-white"
                      }`
                    }
                  >
                    <Icon className="w-4 h-4 shrink-0" />
                    <span className="truncate">{label}</span>
                  </NavLink>
                ))}
              </div>
            </div>
          ))}

          {isAdmin && (
            <div className="px-1">
              <a
                href="http://localhost:5175/"
                target="_blank"
                rel="noreferrer"
                className="flex items-center justify-between gap-2 px-3.5 py-2.5 rounded-xl bg-emerald-800/60 border border-emerald-700/60 text-xs font-semibold text-lime-200 hover:bg-emerald-700/70 transition"
              >
                <span className="flex items-center gap-2">
                  <Database className="w-4 h-4" />
                  Standalone DB Studio
                </span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
          )}
        </nav>

        <div className="p-4 border-t border-emerald-800/70 bg-emerald-950/50">
          <div className="flex items-center justify-between gap-2 mb-3">
            <div className="min-w-0">
              <p className="text-sm font-semibold text-white truncate">{user?.full_name}</p>
              <p className="text-xs text-emerald-300/80 truncate">{user?.location || "Farm Portal"}</p>
            </div>
            <span className="px-2 py-0.5 text-[10px] font-bold uppercase rounded-full bg-emerald-400/20 text-emerald-200 border border-emerald-400/30">
              {user?.role}
            </span>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-xs font-semibold text-rose-200 bg-rose-500/20 hover:bg-rose-500/30 border border-rose-400/20 transition"
          >
            <LogOut className="w-3.5 h-3.5" />
            {t("signOut")}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 bg-white/85 dark:bg-slate-900/90 backdrop-blur-md border-b border-emerald-100 dark:border-slate-800 px-4 sm:px-8 py-3.5 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-xl border border-emerald-100 dark:border-slate-700 text-slate-700 dark:text-slate-200 hover:bg-emerald-50"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div>
              <h2 className="text-lg sm:text-xl font-extrabold text-slate-900 dark:text-white tracking-tight">{title}</h2>
              {subtitle && <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400">{subtitle}</p>}
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <div className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl bg-slate-50 dark:bg-slate-800 border border-emerald-200/80 dark:border-slate-700 text-xs font-medium">
              <Globe className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
              <select
                aria-label="Select Language"
                value={lang}
                onChange={(e) => setLang(e.target.value)}
                className="bg-transparent focus:outline-none text-xs font-semibold text-slate-800 dark:text-slate-100 cursor-pointer"
              >
                {languages.map((l) => (
                  <option key={l.code} value={l.code} className="text-slate-900">
                    {l.native} ({l.name})
                  </option>
                ))}
              </select>
            </div>

            <div className="relative">
              <button
                onClick={() => setNotifOpen((o) => !o)}
                className="relative p-2 rounded-xl border border-emerald-100 dark:border-slate-700 bg-white dark:bg-slate-800 hover:bg-emerald-50 dark:hover:bg-slate-700 transition"
                title="Notifications"
              >
                <Bell className="w-4 h-4 text-slate-700 dark:text-slate-200" />
                {unread > 0 && (
                  <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-rose-600 text-white text-[10px] font-bold flex items-center justify-center">
                    {unread > 9 ? "9+" : unread}
                  </span>
                )}
              </button>
              {notifOpen && (
                <div className="absolute right-0 mt-2 w-80 bg-white dark:bg-slate-900 border border-emerald-100 dark:border-slate-700 rounded-2xl shadow-xl p-4 z-50 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold uppercase text-slate-600 dark:text-slate-300">Alerts & Notifications</span>
                    <button onClick={markAllRead} className="text-xs font-semibold text-emerald-600 hover:underline">
                      Mark all read
                    </button>
                  </div>
                  <div className="max-h-64 overflow-y-auto space-y-2">
                    {notifs.length === 0 ? (
                      <p className="text-xs text-slate-500 py-4 text-center">No notifications yet.</p>
                    ) : (
                      notifs.slice(0, 8).map((n) => (
                        <div
                          key={n.id}
                          className={`p-2.5 rounded-xl text-xs border ${
                            n.is_read
                              ? "bg-slate-50 dark:bg-slate-800 border-slate-100 dark:border-slate-700"
                              : "bg-amber-50/70 dark:bg-amber-900/20 border-amber-200 dark:border-amber-800"
                          }`}
                        >
                          <p className="font-bold text-slate-900 dark:text-white">{n.title}</p>
                          <p className="text-slate-600 dark:text-slate-300 mt-0.5">{n.message}</p>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            <button
              onClick={() => setDark((d) => !d)}
              className="p-2 rounded-xl border border-emerald-100 dark:border-slate-700 bg-white dark:bg-slate-800 hover:bg-emerald-50 dark:hover:bg-slate-700 transition"
              title="Toggle Light/Dark Mode"
            >
              {dark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-700" />}
            </button>

            <div className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-50 dark:bg-emerald-900/30 border border-emerald-200 dark:border-emerald-800 text-xs font-medium text-emerald-800 dark:text-emerald-300">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              {t("farmSize")}: {user?.farm_size_hectares ?? 2.5} ha
            </div>
          </div>
        </header>

        <motion.main
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.25 }}
          className="flex-1 p-4 sm:p-8 max-w-7xl w-full mx-auto"
        >
          {children}
        </motion.main>
      </div>
    </div>
  );
}
