import { type SearchResult } from "../api";
import { useI18n } from "../i18n";
import { formatPrice, formatDate } from "../utils";

interface Props {
  items: SearchResult[];
  onRemove: (r: SearchResult) => void;
  onOpenClinic: (id: string) => void;
}

export default function CompareTable({ items, onRemove, onOpenClinic }: Props) {
  const { t } = useI18n();

  if (items.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-slate-400">
        {t("compare.pick")}
      </div>
    );
  }

  const cheapest = Math.min(...items.map((i) => i.price_kzt));

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 text-left text-slate-500">
          <tr>
            <th className="p-3 font-medium">{t("clinic.service")}</th>
            <th className="p-3 font-medium">{t("filters.city")}</th>
            <th className="p-3 text-right font-medium">{t("clinic.price")}</th>
            <th className="p-3 font-medium">{t("results.updated")}</th>
            <th className="p-3"></th>
          </tr>
        </thead>
        <tbody>
          {items.map((r) => (
            <tr key={r.price_id} className="border-t border-slate-100">
              <td className="p-3">
                <button
                  onClick={() => onOpenClinic(r.clinic_id)}
                  className="font-medium text-slate-800 hover:text-brand-600"
                >
                  {r.clinic_name}
                </button>
                <div className="text-xs text-slate-400">{r.service_name}</div>
              </td>
              <td className="p-3 text-slate-600">{r.city}</td>
              <td
                className={`p-3 text-right font-bold ${
                  r.price_kzt === cheapest ? "text-emerald-600" : "text-slate-800"
                }`}
              >
                {formatPrice(r.price_kzt)} {t("common.currency")}
                {r.price_kzt === cheapest && " ★"}
              </td>
              <td className="p-3 text-slate-500">{formatDate(r.parsed_at)}</td>
              <td className="p-3 text-right">
                <button
                  onClick={() => onRemove(r)}
                  className="text-slate-400 hover:text-red-500"
                >
                  ✕
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
