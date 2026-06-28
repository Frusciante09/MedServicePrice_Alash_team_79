import { useEffect, useMemo, useState } from "react";
import { api, type SearchResult, type Service, type Meta } from "./api";
import { useI18n } from "./i18n";
import { formatDate } from "./utils";
import LanguageSwitcher from "./components/LanguageSwitcher";
import SearchBar from "./components/SearchBar";
import Filters, { type FilterState } from "./components/Filters";
import ResultCard from "./components/ResultCard";
import ClinicModal from "./components/ClinicModal";
import MapView from "./components/MapView";
import CompareTable from "./components/CompareTable";

const EMPTY_FILTERS: FilterState = {
  city: "",
  category: "",
  price_min: "",
  price_max: "",
  sort: "price_asc",
};

const POPULAR = ["ОАК", "Глюкоза", "ТТГ", "УЗИ", "Витамин D"];

type ViewMode = "list" | "map" | "compare";

export default function App() {
  const { t, lang } = useI18n();
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [searched, setSearched] = useState(false);
  const [cities, setCities] = useState<string[]>([]);
  const [meta, setMeta] = useState<Meta | null>(null);
  const [filters, setFilters] = useState<FilterState>(EMPTY_FILTERS);
  const [selectedService, setSelectedService] = useState<Service | null>(null);
  const [freeText, setFreeText] = useState<string>("");
  const [openClinic, setOpenClinic] = useState<string | null>(null);
  const [view, setView] = useState<ViewMode>("list");
  const [compare, setCompare] = useState<SearchResult[]>([]);

  useEffect(() => {
    api.cities().then(setCities).catch(() => setCities([]));
    api.meta().then(setMeta).catch(() => setMeta(null));
  }, []);

  const runSearch = async (
    svc: Service | null,
    q: string,
    f: FilterState
  ) => {
    if (!svc && !q) return;
    setLoading(true);
    setError(false);
    setSearched(true);
    try {
      const data = await api.search({
        service_id: svc?.id,
        q: svc ? undefined : q,
        city: f.city || undefined,
        category: f.category || undefined,
        price_min: f.price_min ? Number(f.price_min) : undefined,
        price_max: f.price_max ? Number(f.price_max) : undefined,
        sort: f.sort,
      });
      setResults(data);
    } catch {
      setError(true);
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const onSelectService = (svc: Service) => {
    setSelectedService(svc);
    setFreeText("");
    runSearch(svc, "", filters);
  };

  const onFreeText = (q: string) => {
    setSelectedService(null);
    setFreeText(q);
    runSearch(null, q, filters);
  };

  const onFiltersChange = (f: FilterState) => {
    setFilters(f);
    if (selectedService || freeText) runSearch(selectedService, freeText, f);
  };

  const onReset = () => {
    setFilters(EMPTY_FILTERS);
    if (selectedService || freeText)
      runSearch(selectedService, freeText, EMPTY_FILTERS);
  };

  const toggleCompare = (r: SearchResult) => {
    setCompare((prev) =>
      prev.find((x) => x.price_id === r.price_id)
        ? prev.filter((x) => x.price_id !== r.price_id)
        : [...prev, r]
    );
  };

  const popularSearch = (term: string) => onFreeText(term);

  const compareIds = useMemo(
    () => new Set(compare.map((c) => c.price_id)),
    [compare]
  );

  return (
    <div className="min-h-screen">
      {/* Header / Hero */}
      <header className="bg-gradient-to-br from-brand-700 via-brand-600 to-brand-500 text-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <div className="flex items-center gap-2">
            <div>
              <div className="text-lg font-bold leading-tight">
                {t("app.title")}
              </div>
            </div>
          </div>
          <LanguageSwitcher />
        </div>

        <div className="mx-auto max-w-3xl px-4 pb-12 pt-6 text-center">
          <h1 className="text-2xl font-bold sm:text-4xl">{t("hero.title")}</h1>
          <p className="mx-auto mt-3 max-w-xl text-sm text-white/80 sm:text-base">
            {t("hero.subtitle")}
          </p>
          <div className="mx-auto mt-6 max-w-2xl">
            <SearchBar onSelect={onSelectService} onFreeText={onFreeText} />
          </div>
          <div className="mt-3 flex flex-wrap items-center justify-center gap-2 text-sm text-white/80">
            <span>{t("search.hint")}</span>
            {POPULAR.map((p) => (
              <button
                key={p}
                onClick={() => popularSearch(p)}
                className="rounded-full bg-white/15 px-3 py-1 text-xs hover:bg-white/25"
              >
                {p}
              </button>
            ))}
          </div>
          {meta && (
            <div className="mt-6 flex flex-wrap justify-center gap-x-6 gap-y-1 text-xs text-white/70">
              <span>
                <b className="text-white">{meta.clinics}</b> {t("meta.clinics")}
              </span>
              <span>
                <b className="text-white">{meta.prices}</b> {t("meta.prices")}
              </span>
              <span>
                <b className="text-white">{meta.dictionary}</b>{" "}
                {t("meta.services")}
              </span>
              {meta.last_updated && (
                <span>
                  {t("meta.updated")}: {formatDate(meta.last_updated)}
                </span>
              )}
            </div>
          )}
        </div>
      </header>

      {/* Main */}
      <main className="mx-auto max-w-6xl px-4 py-8">
        {!searched ? (
          <div className="py-16 text-center text-slate-400">
            <p className="text-lg">{t("hero.subtitle")}</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-[260px_1fr]">
            <aside className="lg:sticky lg:top-4 lg:self-start">
              <Filters
                cities={cities}
                value={filters}
                onChange={onFiltersChange}
                onReset={onReset}
              />
            </aside>

            <section>
              {/* View tabs + count */}
              <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-lg font-semibold text-slate-700">
                  {selectedService
                    ? selectedService[
                        lang === "kz"
                          ? "name_kz"
                          : lang === "en"
                          ? "name_en"
                          : "name"
                      ] || selectedService.name
                    : `“${freeText}”`}
                  {!loading && (
                    <span className="ml-2 text-sm font-normal text-slate-400">
                      {t("results.count", { n: results.length })}
                    </span>
                  )}
                </h2>
                <div className="flex overflow-hidden rounded-lg border border-slate-200 bg-white text-sm">
                  {(["list", "map", "compare"] as ViewMode[]).map((v) => (
                    <button
                      key={v}
                      onClick={() => setView(v)}
                      className={`px-3 py-1.5 ${
                        view === v
                          ? "bg-brand-600 text-white"
                          : "text-slate-600 hover:bg-slate-50"
                      }`}
                    >
                      {t(`view.${v}`)}
                      {v === "compare" && compare.length > 0
                        ? ` (${compare.length})`
                        : ""}
                    </button>
                  ))}
                </div>
              </div>

              {loading ? (
                <div className="py-16 text-center text-slate-400">
                  {t("common.loading")}
                </div>
              ) : error ? (
                <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-center text-red-600">
                  {t("common.error")}
                </div>
              ) : view === "compare" ? (
                <CompareTable
                  items={compare}
                  onRemove={toggleCompare}
                  onOpenClinic={setOpenClinic}
                />
              ) : results.length === 0 ? (
                <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-slate-400">
                  {t("results.empty")}
                </div>
              ) : view === "map" ? (
                <MapView results={results} onOpenClinic={setOpenClinic} />
              ) : (
                <div className="space-y-3">
                  {results.map((r) => (
                    <ResultCard
                      key={r.price_id}
                      r={r}
                      onOpenClinic={setOpenClinic}
                      selected={compareIds.has(r.price_id)}
                      onToggleCompare={toggleCompare}
                    />
                  ))}
                </div>
              )}
            </section>
          </div>
        )}
      </main>

      <footer className="border-t border-slate-200 bg-white py-6 text-center text-xs text-slate-400">
        {t("footer.note")} · © 2025 MedServicePrice.kz
      </footer>

      {openClinic && (
        <ClinicModal clinicId={openClinic} onClose={() => setOpenClinic(null)} />
      )}
    </div>
  );
}
