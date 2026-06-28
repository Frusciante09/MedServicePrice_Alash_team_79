import { useEffect, useRef, useState } from "react";
import { api, type Service } from "../api";
import { useI18n, serviceName } from "../i18n";

interface Props {
  onSelect: (svc: Service) => void;
  onFreeText: (q: string) => void;
}

export default function SearchBar({ onSelect, onFreeText }: Props) {
  const { t, lang } = useI18n();
  const [query, setQuery] = useState("");
  const [items, setItems] = useState<Service[]>([]);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const [cooldown, setCooldown] = useState(0); // seconds left until next search
  const ref = useRef<HTMLDivElement>(null);

  // Rate-limit searches: tick the cooldown down to 0 once per second.
  const COOLDOWN_SECONDS = 15;
  useEffect(() => {
    if (cooldown <= 0) return;
    const id = setTimeout(() => setCooldown((c) => c - 1), 1000);
    return () => clearTimeout(id);
  }, [cooldown]);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  useEffect(() => {
    if (!query.trim()) {
      setItems([]);
      return;
    }
    const handle = setTimeout(() => {
      api
        .services(query)
        .then((r) => {
          setItems(r);
          setOpen(true);
        })
        .catch(() => setItems([]));
    }, 200);
    return () => clearTimeout(handle);
  }, [query]);

  const choose = (svc: Service) => {
    if (cooldown > 0) return; // respect the rate limit
    setQuery(serviceName(lang, svc));
    setOpen(false);
    onSelect(svc);
    setCooldown(COOLDOWN_SECONDS);
  };

  const submitFree = () => {
    if (cooldown > 0) return; // respect the rate limit
    if (query.trim()) {
      setOpen(false);
      onFreeText(query.trim());
      setCooldown(COOLDOWN_SECONDS);
    }
  };

  return (
    <div className="relative w-full" ref={ref}>
      <div className="flex overflow-hidden rounded-xl bg-white shadow-lg ring-1 ring-black/5">
        <input
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setActive(-1);
          }}
          onFocus={() => items.length && setOpen(true)}
          onKeyDown={(e) => {
            if (e.key === "ArrowDown")
              setActive((a) => Math.min(a + 1, items.length - 1));
            else if (e.key === "ArrowUp") setActive((a) => Math.max(a - 1, 0));
            else if (e.key === "Enter") {
              if (active >= 0 && items[active]) choose(items[active]);
              else submitFree();
            }
          }}
          placeholder={t("search.placeholder")}
          className="flex-1 px-5 py-4 text-base text-slate-800 outline-none"
        />
        <button
          onClick={submitFree}
          disabled={cooldown > 0}
          aria-live="polite"
          className="min-w-[7rem] bg-brand-600 px-6 py-4 text-center font-semibold text-white transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:opacity-70 disabled:hover:bg-brand-600"
        >
          {cooldown > 0 ? t("search.cooldown", { n: cooldown }) : t("search.button")}
        </button>
      </div>

      {open && items.length > 0 && (
        <ul className="absolute z-20 mt-1 max-h-80 w-full overflow-auto rounded-xl bg-white py-1 shadow-xl ring-1 ring-black/5">
          {items.map((svc, i) => (
            <li key={svc.id}>
              <button
                onMouseEnter={() => setActive(i)}
                onClick={() => choose(svc)}
                className={`flex w-full items-center justify-between gap-3 px-4 py-2.5 text-left ${
                  i === active ? "bg-brand-50" : "hover:bg-slate-50"
                }`}
              >
                <span className="text-slate-800">{serviceName(lang, svc)}</span>
                <span className="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-500">
                  {t(`cat.${svc.category}`)}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
