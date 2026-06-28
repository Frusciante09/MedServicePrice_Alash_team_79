import { useEffect, useState } from "react";
import { api, type ClinicCard } from "../api";
import { useI18n } from "../i18n";
import { formatPrice, formatDate } from "../utils";

interface Props {
  clinicId: string;
  onClose: () => void;
}

export default function ClinicModal({ clinicId, onClose }: Props) {
  const { t } = useI18n();
  const [data, setData] = useState<ClinicCard | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .clinic(clinicId)
      .then(setData)
      .finally(() => setLoading(false));
  }, [clinicId]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div
      className="fixed inset-0 z-40 flex items-start justify-center overflow-y-auto bg-black/50 p-4 sm:p-8"
      onClick={onClose}
    >
      <div
        className="w-full max-w-2xl rounded-2xl bg-white shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {loading || !data ? (
          <div className="p-10 text-center text-slate-400">
            {t("common.loading")}
          </div>
        ) : (
          <>
            <div className="flex items-start justify-between gap-4 border-b border-slate-100 p-5">
              <div>
                <h2 className="text-xl font-bold text-slate-800">
                  {data.clinic_name}
                </h2>
                <p className="text-sm text-slate-500">
                  {data.city}
                  {data.address ? ` · ${data.address}` : ""}
                </p>
              </div>
              <button
                onClick={onClose}
                className="rounded-lg p-2 text-slate-400 hover:bg-slate-100 hover:text-slate-600"
                aria-label={t("clinic.close")}
              >
                ✕
              </button>
            </div>

            <div className="grid grid-cols-1 gap-3 border-b border-slate-100 p-5 text-sm sm:grid-cols-2">
              {data.phone && (
                <div>
                  <span className="text-slate-400">{t("clinic.phone")}: </span>
                  <span className="font-medium text-slate-700">{data.phone}</span>
                </div>
              )}
              {data.working_hours && (
                <div>
                  <span className="text-slate-400">{t("clinic.hours")}: </span>
                  <span className="font-medium text-slate-700">
                    {data.working_hours}
                  </span>
                </div>
              )}
              {data.source_url && (
                <div>
                  <span className="text-slate-400">{t("clinic.website")}: </span>
                  <a
                    href={data.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="font-medium text-brand-600 hover:underline"
                  >
                    {data.source_url.replace(/^https?:\/\//, "")} ↗
                  </a>
                </div>
              )}
            </div>

            <div className="max-h-[50vh] overflow-y-auto p-5">
              <h3 className="mb-3 font-semibold text-slate-700">
                {t("clinic.services")} ({data.services.length})
              </h3>
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-100 text-left text-slate-400">
                    <th className="pb-2 font-medium">{t("clinic.service")}</th>
                    <th className="pb-2 text-right font-medium">
                      {t("clinic.price")}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {data.services.map((s) => (
                    <tr
                      key={s.price_id}
                      className="border-b border-slate-50 last:border-0"
                    >
                      <td className="py-2 pr-4 text-slate-700">
                        {s.service_name}
                        <span className="ml-2 text-xs text-slate-400">
                          {formatDate(s.parsed_at)}
                        </span>
                      </td>
                      <td className="py-2 text-right font-semibold text-slate-800">
                        {formatPrice(s.price_kzt)} {t("common.currency")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
