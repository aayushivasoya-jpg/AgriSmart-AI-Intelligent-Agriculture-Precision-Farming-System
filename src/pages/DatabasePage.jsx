import { useEffect, useState } from "react";
import { Database, RefreshCw, Search, Table2 } from "lucide-react";
import Layout from "../components/Layout";
import AlertBanner from "../components/AlertBanner";
import api, { getErrorMessage } from "../api/client";
import { useLanguage } from "../context/LanguageContext";

export default function DatabasePage() {
  const { t } = useLanguage();
  const [dbMode, setDbMode] = useState("sqlite");
  const [tables, setTables] = useState([]);
  const [activeTable, setActiveTable] = useState("users");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchTables = () => {
    setLoading(true);
    setError("");
    api
      .get("/admin/database")
      .then((res) => {
        setDbMode(res.data.db_mode || "sqlite");
        setTables(res.data.tables || []);
      })
      .catch((err) => setError(getErrorMessage(err)))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchTables();
  }, []);

  const selected = tables.find((tb) => tb.name === activeTable) || tables[0];
  const filteredRows = (selected?.rows || []).filter((row) =>
    !search.trim()
      ? true
      : Object.values(row).some((v) => String(v ?? "").toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <Layout title={t("dbTitle")} subtitle={t("dbSub")}>
      <div className="space-y-6">
        <AlertBanner type="error" message={error} />

        <div className="card-agri p-5 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-emerald-100 text-emerald-700">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase text-slate-500">{t("dbModeLabel")}</p>
              <p className="text-sm font-bold text-slate-900 uppercase">{dbMode} ({tables.length} Tables)</p>
            </div>
          </div>

          <button onClick={fetchTables} disabled={loading} className="btn-agri">
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            {t("refreshDb")}
          </button>
        </div>

        {/* Table Tabs */}
        <div className="flex flex-wrap gap-2">
          {tables.map((tb) => (
            <button
              key={tb.name}
              onClick={() => {
                setActiveTable(tb.name);
                setSearch("");
              }}
              className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-semibold border transition ${
                selected?.name === tb.name
                  ? "bg-emerald-600 text-white border-emerald-600 shadow-sm"
                  : "bg-white text-slate-700 border-emerald-100 hover:bg-emerald-50"
              }`}
            >
              <Table2 className="w-3.5 h-3.5" />
              <span>{tb.name}</span>
              <span
                className={`px-1.5 py-0.5 rounded-full text-[10px] ${
                  selected?.name === tb.name ? "bg-white/20 text-white" : "bg-emerald-100 text-emerald-800"
                }`}
              >
                {tb.total_rows}
              </span>
            </button>
          ))}
        </div>

        {/* Selected Table Data */}
        {selected && (
          <div className="card-agri p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h3 className="font-bold text-slate-900 text-base">{selected.name}</h3>
                <p className="text-xs text-slate-500">
                  {t("totalRows")}: {selected.total_rows}
                </p>
              </div>
              <div className="relative w-full sm:w-72">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5 pointer-events-none" />
                <input
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder={t("searchRows")}
                  className="input-agri !pl-9 py-2 text-xs"
                />
              </div>
            </div>

            {filteredRows.length === 0 ? (
              <p className="text-sm text-slate-500 py-8 text-center">{t("noRowsFound")}</p>
            ) : (
              <div className="overflow-x-auto border border-slate-100 rounded-xl">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 text-slate-600 uppercase">
                    <tr>
                      {selected.columns.map((col) => (
                        <th key={col} className="px-3 py-2.5 font-bold whitespace-nowrap">
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {filteredRows.map((row, idx) => (
                      <tr key={row.id ?? idx} className="hover:bg-emerald-50/30">
                        {selected.columns.map((col) => (
                          <td key={col} className="px-3 py-2 text-slate-700 max-w-xs truncate">
                            {row[col] === null || row[col] === undefined ? "—" : String(row[col])}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
}
