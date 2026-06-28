import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { translations, type Lang, LANGS } from "./translations";

interface I18nCtx {
  lang: Lang;
  setLang: (l: Lang) => void;
  t: (key: string, vars?: Record<string, string | number>) => string;
}

const Ctx = createContext<I18nCtx | null>(null);

const STORAGE_KEY = "msp-lang";

function detectInitial(): Lang {
  const saved = localStorage.getItem(STORAGE_KEY) as Lang | null;
  if (saved && translations[saved]) return saved;
  const nav = navigator.language.slice(0, 2).toLowerCase();
  if (nav === "kk" || nav === "kz") return "kz";
  if (nav === "en") return "en";
  return "ru";
}

export function I18nProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(detectInitial);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, lang);
    document.documentElement.lang = lang === "kz" ? "kk" : lang;
  }, [lang]);

  const value = useMemo<I18nCtx>(() => {
    const t = (key: string, vars?: Record<string, string | number>) => {
      let str = translations[lang][key] ?? translations.ru[key] ?? key;
      if (vars) {
        for (const [k, v] of Object.entries(vars)) {
          str = str.replace(`{${k}}`, String(v));
        }
      }
      return str;
    };
    return { lang, setLang: setLangState, t };
  }, [lang]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useI18n() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useI18n must be used within I18nProvider");
  return ctx;
}

/** Pick the localized name of a service depending on current language. */
export function serviceName(
  lang: Lang,
  svc: { name: string; name_kz?: string; name_en?: string }
): string {
  if (lang === "kz" && svc.name_kz) return svc.name_kz;
  if (lang === "en" && svc.name_en) return svc.name_en;
  return svc.name;
}

export { LANGS };
export type { Lang };
