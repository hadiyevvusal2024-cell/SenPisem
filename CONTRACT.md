# ShopScout - Komanda müqaviləsi

Bu fayl bütün üzvlər üçündür. Funksiya adlarını və məhsul formatını dəyişməyin. Dəyişmək lazımdırsa, əvvəlcə Vüsala deyin.

## 1. Əsas qaydalar

- requests.get və requests.post yalnız shopscout/http_client.py daxilində ola bilər. Başqa fayllar yalnız fetch() funksiyasını çağırır.
- URL, gecikmə, timeout, retry sayı, cache müddəti və məzənnələr config.json-dan oxunur. Kodun içində yazılmır.
- Qiymətlər float ilə yox, Decimal ilə hesablanır. JSON faylında qiymət mətn kimi saxlanır, məsələn "51.77".
- Parol və tokenlər heç vaxt fayla, loga, config-ə və GitHub-a yazılmır.
- Proqram traceback ilə çökməməlidir. Xüsusi xətaları tutun, ümumi except: yazmayın.
- Hər funksiya bir iş görür.

## 2. Ortaq məhsul formatı

Hər məhsul (kitab də, API məhsulu da) bu açarları saxlayır:

- key: mətn. Kitab üçün BK-1000, API üçün API-17.
- source: mətn. "books" və ya "api".
- title: mətn. Boş ola bilməz.
- category: mətn. Bilinmirsə boş.
- price: mətn kimi onluq ədəd, məsələn "51.77". 0-dan böyük olmalıdır.
- currency: mətn. GBP, USD və ya AZN.
- rating: ədəd, 0 ilə 5 arası.
- in_stock: true və ya false.
- stock: tam ədəd. Bilinmirsə null.
- url: tam https:// ünvanı.
- image_url: tam https:// ünvanı.
- first_seen: ilk görülmə vaxtı, format "2026-12-05 14:20:31".
- last_seen: son görülmə vaxtı, eyni format.
- last_changed: son dəyişmə vaxtı, eyni format.

Nümunə:

{
  "key": "BK-1000",
  "source": "books",
  "title": "A Light in the Attic",
  "category": "Poetry",
  "price": "51.77",
  "currency": "GBP",
  "rating": 3,
  "in_stock": true,
  "stock": 22,
  "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
  "image_url": "https://books.toscrape.com/media/cache/example.jpg",
  "first_seen": "2026-12-05 14:20:31",
  "last_seen": "2026-12-05 14:20:31",
  "last_changed": "2026-12-05 14:20:31"
}

Kitab detallarında əlavə olaraq upc, reviews və description saxlanır.

## 3. Modullar və funksiyalar

### Toğrul - shopscout/http_client.py, robots.py, cache.py

- fetch(url, method="GET", params=None, json=None, headers=None, use_cache=True)
  Qaytarır: uğurlu cavab. Alınmasa, aydın xüsusi xəta (FetchError) atır. Səssizcə None qaytarmır.
- is_allowed(url, user_agent)
  Qaytarır: True və ya False. False olsa, sorğu göndərilmir.
- cache.get(url): keşdə təzə nüsxə varsa qaytarır, yoxdursa None.
- cache.set(url, response): cavabı keşə yazır.
- cache.clear_cache(): keşi təmizləyir.
- cache.cache_info(): fayl sayı, ölçü, ən köhnə və ən yeni qeyd.

### Günel - shopscout/scraper_books.py

- scrape_catalog(start_url, page_limit=None, category=None)
  Qaytarır: təmizlənmiş kitab siyahısı (ortaq format).
- scrape_details(products)
  Qaytarır: detalları (upc, kateqoriya, stok sayı, rəy sayı, təsvir) əlavə olunmuş siyahı.

### Zeynəb - shopscout/api_client.py, auth.py

- fetch_products(limit=30): bütün məhsulları limit və skip ilə yükləyir.
- search_products(keyword): açar sözlə axtarış. Boş söz sorğusuz rədd olunur.
- get_categories(): kateqoriya adlarının siyahısı.
- get_category(name): bir kateqoriyanın məhsulları.
- login(): istifadəçi adı və parolu (getpass ilə) alıb giriş edir. Tokenlər yalnız yaddaşda qalır.
- get_profile(): daxil olmuş istifadəçinin profili.
- refresh_access_token(): tokeni yeniləyir.
- logout(): tokenləri yaddaşdan silir.

### Suad - shopscout/cleaning.py, tracking.py, reports.py, exporter.py

- normalize_book(raw): xam kitab məlumatını ortaq formata çevirir. Yararsızdırsa səbəbi ilə rədd edir.
- normalize_api(raw): xam API məhsulunu ortaq formata çevirir.
- validate_product(product): məhsulu yoxlayır.
- record_run(...): işləməni (R0001, R0002...) qeyd edir.
- compare_products(old_products, new_products): iki siyahını müqayisə edir (yeni, qiymət dəyişdi, stok dəyişdi, dəyişmədi, yoxa çıxdı). Şəbəkəyə çıxmır.
- filter_products(products, filters): filtrləyir.
- sort_products(...): çeşidləyir.
- build_statistics(products): statistika hazırlayır.
- export_csv(products), export_json(products), export_report_txt(report): ixrac edir. Mövcud faylın üzərinə yazmır.

### Vüsal - main.py, config.json, shopscout/storage.py, menu.py

- load_json(path, default): faylı oxuyur. Fayl yoxdursa default ilə yaradır. Zədəlidirsə ehtiyat adına dəyişib boş başlayır.
- save_json(path, data): əvvəl müvəqqəti fayla yazır, sonra əsas faylı əvəz edir (atomik yazma).
- menu.py: 0-11 menyu, input yoxlaması, Ctrl+C davranışı.

## 4. config.json açarları

- user_agent: hər sorğuda göndərilən proqram adı (Toğrul oxuyur).
- sources.books_base_url, sources.api_base_url: saytların ünvanları (Günel, Zeynəb).
- http.delay_seconds: sorğular arası gecikmə, 0.5 ilə 5.0 arası (Toğrul).
- http.connect_timeout, http.read_timeout: timeout saniyələri (Toğrul).
- http.max_retries, http.base_retry_delay, http.max_retry_after: təkrar cəhd qaydaları (Toğrul).
- cache.ttl_minutes: keşin yaşama müddəti dəqiqə ilə (Toğrul).
- api.page_size: API-dən hər dəfə neçə məhsul çəkilir, 10 ilə 100 arası (Zeynəb).
- currency_rates_to_azn: GBP, USD, AZN məzənnələri, mətn kimi (Suad).

## 5. Git qaydaları

- Hər kəs yalnız öz branch-ində işləyir: feature/togrul-http, feature/gunel-scraper, feature/zeynab-api, feature/suad-data, feature/vusal-core.
- İşə başlamazdan əvvəl: git switch develop, git pull origin develop, öz branch-inə keç, git merge develop.
- Birbaşa main və develop-a push etmək olmaz. Hər hazır hissə Pull Request ilə develop-a gedir (base: develop).
- Hər PR-i başqa üzv yoxlayır.
- Merge zamanı "Create a merge commit" seçin, Squash seçməyin.
- Hər üzvün ən azı 6 mənalı commit-i olmalıdır, ən azı 7 fərqli gündə.
- Commit mesajı nə etdiyinizi sadə dillə yazsın: "Add retry with backoff", "Parse book rating".
- cache/, logs/, exports/, .venv və tokenlər Git-ə göndərilmir.