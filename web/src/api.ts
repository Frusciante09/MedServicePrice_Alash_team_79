const BASE = import.meta.env.VITE_API_URL ?? "";

export interface Service {
  id: string;
  name: string;
  name_kz: string;
  name_en: string;
  category: string;
}

export interface SearchResult {
  price_id: string;
  clinic_id: string;
  clinic_name: string;
  city: string;
  address: string;
  phone: string;
  working_hours: string;
  latitude: number | null;
  longitude: number | null;
  source_url: string;
  service_id: string | null;
  service_name: string;
  service_name_raw: string;
  price_kzt: number;
  duration_days: number | null;
  parsed_at: string;
  is_active: boolean;
  is_cheapest: boolean;
}

export interface ClinicService {
  price_id: string;
  service_id: string | null;
  service_name: string;
  service_name_raw: string;
  category: string | null;
  price_kzt: number;
  duration_days: number | null;
  parsed_at: string;
  is_active: boolean;
}

export interface ClinicCard {
  clinic_id: string;
  clinic_name: string;
  city: string;
  address: string;
  phone: string;
  working_hours: string;
  latitude: number | null;
  longitude: number | null;
  source_url: string;
  services: ClinicService[];
}

export interface Meta {
  clinics: number;
  prices: number;
  dictionary: number;
  active_days: number;
  last_updated: string | null;
}

async function getJSON<T>(url: string): Promise<T> {
  const res = await fetch(BASE + url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export const api = {
  services: (q: string) =>
    getJSON<Service[]>(`/api/services?q=${encodeURIComponent(q)}`),

  search: (params: {
    service_id?: string;
    q?: string;
    city?: string;
    category?: string;
    price_min?: number;
    price_max?: number;
    sort?: string;
  }) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "" && v !== null) qs.set(k, String(v));
    });
    return getJSON<SearchResult[]>(`/api/search?${qs.toString()}`);
  },

  clinic: (id: string) => getJSON<ClinicCard>(`/api/clinics/${id}`),
  cities: () => getJSON<string[]>(`/api/cities`),
  meta: () => getJSON<Meta>(`/api/meta`),
};
