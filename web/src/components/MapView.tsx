import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import { type SearchResult } from "../api";
import { useI18n } from "../i18n";
import { formatPrice } from "../utils";

const icon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const cheapIcon = new L.Icon({
  iconUrl:
    "data:image/svg+xml;base64," +
    btoa(
      `<svg xmlns="http://www.w3.org/2000/svg" width="28" height="40" viewBox="0 0 28 40"><path fill="#10b981" stroke="#fff" stroke-width="2" d="M14 1C7 1 2 6 2 13c0 8 12 25 12 25s12-17 12-25C26 6 21 1 14 1z"/><circle cx="14" cy="13" r="5" fill="#fff"/></svg>`
    ),
  iconSize: [28, 40],
  iconAnchor: [14, 40],
});

interface Props {
  results: SearchResult[];
  onOpenClinic: (id: string) => void;
}

export default function MapView({ results, onOpenClinic }: Props) {
  const { t } = useI18n();
  const withCoords = results.filter(
    (r) => r.latitude != null && r.longitude != null
  );

  const center: [number, number] = withCoords.length
    ? [withCoords[0].latitude!, withCoords[0].longitude!]
    : [48.0196, 66.9237]; // Kazakhstan

  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 shadow-sm">
      <MapContainer
        center={center}
        zoom={withCoords.length ? 5 : 4}
        style={{ height: "70vh", width: "100%" }}
      >
        <TileLayer
          attribution='&copy; OpenStreetMap'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {withCoords.map((r) => (
          <Marker
            key={r.price_id}
            position={[r.latitude!, r.longitude!]}
            icon={r.is_cheapest ? cheapIcon : icon}
          >
            <Popup>
              <div className="space-y-1">
                <div className="font-semibold">{r.clinic_name}</div>
                <div className="text-sm">{r.service_name}</div>
                <div className="text-lg font-bold text-emerald-600">
                  {formatPrice(r.price_kzt)} {t("common.currency")}
                </div>
                <button
                  onClick={() => onOpenClinic(r.clinic_id)}
                  className="text-sm text-brand-600 underline"
                >
                  {t("results.viewClinic")}
                </button>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
