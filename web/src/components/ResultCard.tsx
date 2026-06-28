import { type SearchResult } from "../api";
import { useI18n } from "../i18n";
import { formatPrice, formatDate } from "../utils";

interface Props {
  r: SearchResult;
  onOpenClinic: (id: string) => void;
  selected: boolean;
  onToggleCompare: (r: SearchResult) => void;
}

export default function ResultCard({
  r,
  onOpenClinic,
  selected,
  onToggleCompare,
}: Props) {
  const { t } = useI18n();

  return (
    <div
      className={`relative flex flex-col gap-3 rounded-xl border bg-white p-4 shadow-sm transition hover:shadow-md sm:flex-row sm:items-center sm:justify-between ${
        r.is_cheapest ? "border-emerald-400 ring-1 ring-emerald-300" : "border-slate-200"
      }`}
    >
      {r.is_cheapest && (
        <span className="absolute -top-2 left-4 rounded-full bg-emerald-500 px-2 py-0.5 text-xs font-semibold text-white shadow">
          ★ {t("results.cheapest")}
        </span>
      )}

      <div className="min-w-0 flex-1">
        <div className="flex items-start gap-2">
          <input
            type="checkbox"
            checked={selected}
            onChange={() => onToggleCompare(r)}
            className="mt-1 h-4 w-4 accent-brand-600"
            title={t("view.compare")}
          />
          <div className="min-w-0">
            <button
              onClick={() => onOpenClinic(r.clinic_id)}
              className="truncate text-left text-base font-semibold text-slate-800 hover:text-brand-600"
            >
              {r.clinic_name}
            </button>
            <p className="text-sm text-slate-500">
              {r.city}
              {r.address ? ` · ${r.address}` : ""}
            </p>
            <p className="mt-0.5 truncate text-xs text-slate-400">
              {r.service_name}
              {r.duration_days
                ? ` · ${t("results.duration")}: ${r.duration_days} ${t("results.days")}`
                : ""}
            </p>
          </div>
        </div>
      </div>

      <div className="flex items-center justify-between gap-4 sm:flex-col sm:items-end">
        <div className="text-right">
          <div
            className={`text-xl font-bold ${
              r.is_cheapest ? "text-emerald-600" : "text-slate-800"
            }`}
          >
            {formatPrice(r.price_kzt)} {t("common.currency")}
          </div>
          <div className="text-xs text-slate-400">
            {t("results.updated")}: {formatDate(r.parsed_at)}
            {!r.is_active && (
              <span className="ml-1 rounded bg-amber-100 px-1 text-amber-700">
                {t("results.stale")}
              </span>
            )}
          </div>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => onOpenClinic(r.clinic_id)}
            className="rounded-lg border border-brand-200 bg-brand-50 px-3 py-1.5 text-xs font-medium text-brand-700 hover:bg-brand-100"
          >
            {t("results.viewClinic")}
          </button>
          {r.source_url && (
            <a
              href={r.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-50"
            >
              {t("results.source")} ↗
            </a>
          )}
        </div>
      </div>
    </div>
  );
}
