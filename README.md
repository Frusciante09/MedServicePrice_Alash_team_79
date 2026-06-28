# MedServicePrice.kz

**Aviasales для медицины** — агрегатор цен на медицинские услуги в Казахстане.
Платформа парсит открытые прайсы клиник, нормализует названия услуг к единому
справочнику и даёт удобный поиск и сравнение цен.

> Пациент вводит «ОАК» → видит список клиник из ≥3 источников с ценами в тенге,
> отсортированными по возрастанию, с датой обновления и ссылкой на источник.

Интерфейс **трёхъязычный**: 🇰🇿 қазақша · 🇷🇺 русский · 🇬🇧 english.

---

## 🚀 Быстрый старт

### Вариант A — Docker (один command)

```bash
docker-compose up --build
```

- Web (UI): http://localhost:5173
- API (Swagger): http://localhost:8000/docs

При первом запуске API **автоматически наполняет БД** демо-данными
(12 источников, **505 клиник во всех городах Казахстана**, **~192 000 цен**,
справочник из **1012 позиций**), так что демо работает сразу.

### Вариант B — без Docker (локально, SQLite)

**Backend:**

```bash
cd backend
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# наполнить БД данными (12 источников, 505 клиник):
python -m app.scrapers.run            # live с fallback на seed
python -m app.scrapers.run --seed     # только offline-данные (гарантированно)

# запустить API (порт 8010 — чтобы не конфликтовать с занятым 8000):
uvicorn app.main:app --reload --port 8010
```

API поднимется на http://localhost:8010 (Swagger: `/docs`).
БД по умолчанию — файл `backend/medservice.db` (SQLite, ничего настраивать не нужно).

**Frontend:**

```bash
cd web
npm install
npm run dev
```

UI на http://localhost:5173 (Vite проксирует `/api` на бэкенд `:8010`).

---

## 🧰 Стек

| Слой       | Технология                                            |
| ---------- | ----------------------------------------------------- |
| Парсинг    | Python · `httpx` · `BeautifulSoup4` · `rapidfuzz`     |
| Бэкенд     | **FastAPI** + **SQLModel** (авто-Swagger)             |
| БД         | **PostgreSQL** (Docker) или **SQLite** (локально)     |
| Расписание | **APScheduler** (каждые 2 часа, worker-процесс)      |
| Фронтенд   | **React + Vite + TypeScript** + **TailwindCSS**       |
| Карта      | **Leaflet** + OpenStreetMap (без API-ключа)           |
| Деплой     | `docker-compose` (api + db + worker + web)            |

---

## 🗄️ Архитектура данных

Два слоя (как в ТЗ):

- **raw-слой** — `prices_raw`: всё, что спарсили, для аудита. Дедупликация по
  уникальному ключу `(clinic_id, service_name_raw, price_kzt)` (UPSERT).
- **normalized-слой** — `prices`: сопоставлено со справочником `service_dictionary`,
  отдаётся пользователю. Цены старше 30 дней помечаются `is_active = false`.

Таблицы: `clinics`, `service_dictionary` (1012 позиций с RU/KZ/EN названиями и
синонимами), `prices_raw`, `prices`.

### Нормализация

`service_name_raw` → справочник: нижний регистр → удаление пунктуации →
проверка по синонимам → fuzzy-match (`rapidfuzz`, порог 85). Совпало → запись в
`prices` с `service_id`; не совпало → «unmatched queue» (`service_id = null`).

---

## 🔌 API

| Endpoint                              | Назначение                               |
| ------------------------------------- | ---------------------------------------- |
| `GET  /api/services?q=ОАК`            | автодополнение по справочнику (RU/KZ/EN) |
| `GET  /api/search?service_id=&city=…` | поиск + фильтры + сортировка             |
| `GET  /api/clinics/{id}`              | карточка клиники: все услуги + контакты  |
| `GET  /api/prices/{service_id}/history` | история цен                            |
| `GET  /api/cities`                    | список городов для фильтра               |
| `GET  /api/meta`                      | статистика (клиники / цены / справочник) |
| `POST /admin/parse?mode=auto`         | ручной запуск парсинга (`auto/seed/live`)|

Параметры `/search`: `service_id`, `q`, `city`, `category`,
`price_min`, `price_max`, `sort` (`price_asc` / `price_desc` / `date_desc`).

---

## 🕷️ Парсеры

Паттерн «стратегия»: `BaseScraper` + парсеры по источникам. 6 сетей с
собственными селекторами (`kdl.kz`, `invitro.kz`, `olymp.kz`, `helix.kz`,
`synevo.kz`, `sunkarmed.kz`) + ещё 6 сетей через конфиг (`scrapers/networks.py`:
Inviva, CMD, BioMed, Diagnostika+, Rahat Clinic, Interteach). Филиалы (505 шт.)
генерируются по 23 городам Казахстана.

- Задержка 1–2 сек между запросами, реалистичный User-Agent.
- **Отказоустойчивость:** падение одного источника не останавливает остальные.
- Ошибки логируются в `scraper_errors.log` (источник + URL + причина).
- **Offline-fallback:** если живой сайт недоступен/сменил вёрстку, парсер
  использует реалистичный seed-набор — демо никогда не остаётся пустым.

Запуск:

```bash
python -m app.scrapers.run          # live → fallback seed → нормализация
python -m app.scrapers.run --seed   # форсировать offline-данные
python -m app.scrapers.run --live   # только живой парсинг
```

---

## ✨ Возможности UI

- Поиск с **автодополнением** по справочнику (на текущем языке).
- Выдача: клиника, цена, адрес, режим работы, **дата обновления**, ссылка на источник.
- Фильтры: город, категория, ценовой диапазон. Сортировка: цена ↑↓ / дата.
- **Подсветка самой выгодной цены** (зелёным).
- Карточка клиники со всеми услугами и контактами.
- 🗺️ Карта клиник (Leaflet), 📊 таблица сравнения клиник.
- Полная адаптивность (mobile-first, Tailwind).
- Переключение языка 🇰🇿 / 🇷🇺 / 🇬🇧 (сохраняется в localStorage).

---

## 📁 Структура

```
MedTech/
├─ backend/
│  └─ app/
│     ├─ main.py            # FastAPI + автосид при первом запуске
│     ├─ models.py          # SQLModel: clinics / dictionary / prices_raw / prices
│     ├─ api/routes.py      # все endpoints
│     ├─ scrapers/          # BaseScraper + 6 сетей + networks.py (ещё 6) + run + seed
│     ├─ data/              # cities.py + service_dictionary.py (core) + generated_services.py (1000+)
│     ├─ normalize/         # fuzzy-нормализация
│     └─ worker.py          # APScheduler (каждые 2 часа) + очередь scrape_job
├─ web/                     # React + Vite + TS + Tailwind (i18n KZ/RU/EN)
├─ docker-compose.yml
└─ README.md
```

---

## ⚠️ Дисклеймер

Данные собираются из **открытых** прайс-листов клиник в справочных целях.
Персональные данные пациентов не собираются. Это хакатон-MVP.
