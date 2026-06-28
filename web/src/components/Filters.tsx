import { useI18n } from "../i18n";

export interface FilterState {
  city: string;
  category: string;
  price_min: string;
  price_max: string;
  sort: string;
}

interface Props {
  cities: string[];
  value: FilterState;
  onChange: (v: FilterState) => void;
  onReset: () => void;
}

const CATEGORIES = ["lab", "doctor", "diagnostics", "procedure", "dental"];
const SORTS = ["price_asc", "price_desc", "date_desc"];

export default function Filters({ cities, value, onChange, onReset }: Props) {
  const { t } = useI18n();
  const set = (patch: Partial<FilterState>) => onChange({ ...value, ...patch });

  const label = "block text-xs font-medium text-slate-500 mb-1";
  const field =
    "w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500";

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-semibold text-slate-700">{t("filters.title")}</h3>
        <button
          onClick={onReset}
          className="text-xs text-brand-600 hover:underline"
        >
          {t("filters.reset")}
        </button>
      </div>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-1">
        <div>
          <label className={label}>{t("filters.city")}</label>
          <select
            className={field}
            value={value.city}
            onChange={(e) => set({ city: e.target.value })}
          >
            <option value="">{t("filters.allCities")}</option>
            {cities.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={label}>{t("filters.category")}</label>
          <select
            className={field}
            value={value.category}
            onChange={(e) => set({ category: e.target.value })}
          >
            <option value="">{t("filters.allCategories")}</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {t(`cat.${c}`)}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={label}>{t("filters.priceFrom")}</label>
          <input
            type="number"
            className={field}
            value={value.price_min}
            onChange={(e) => set({ price_min: e.target.value })}
            placeholder="0"
          />
        </div>

        <div>
          <label className={label}>{t("filters.priceTo")}</label>
          <input
            type="number"
            className={field}
            value={value.price_max}
            onChange={(e) => set({ price_max: e.target.value })}
            placeholder="∞"
          />
        </div>

        <div className="col-span-2 lg:col-span-1">
          <label className={label}>{t("filters.sort")}</label>
          <select
            className={field}
            value={value.sort}
            onChange={(e) => set({ sort: e.target.value })}
          >
            {SORTS.map((s) => (
              <option key={s} value={s}>
                {t(`sort.${s}`)}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
}
