# Qərar jurnalı (DECISIONS.md)

ID: 2026201177 · Şəhər: Gəncə · Sensorlar: S90-1 … S90-4

## Qərar 1. Retry sayı və gecikmə

- **Qərar:** `MAX_TRIES=6`, baza gecikmə 1 san, eksponensial artım (1, 2, 4, 8, 16 san), hər gözləməyə 0–1 san jitter əlavə olunur. 429 cavabında serverin `Retry-After` başlığına hörmət edilir. Hər sorğuda `timeout=10` san.
- **Rədd edilən alternativ:** 3 cəhd və sabit 2 san gecikmə.
- **Səbəb:** Bu API-də xəta ehtimalı 22%-dir. 3 cəhddə bir sorğunun tamamilə uğursuz olma ehtimalı 0.22³ ≈ 1.1%-dir. Bir gün 6 sorğudan ibarət olduğu üçün gündəlik run-ın düşmə şansı təxminən 6% olardı. 6 cəhddə bu ehtimal 0.22⁶ ≈ 0.011% olur. Sabit gecikmə isə server yüklü olanda təkrar sorğuları eyni anda göndərir. Eksponensial gecikmə və jitter bunun qarşısını alır. Gecikmə 16 saniyədən çox artmır, ona görə pipeline uzun müddət dayanıb qalmır.

## Qərar 2. İdempotentlik üsulu

- **Qərar:** SQLite-da gold cədvəlinə `(sensor, day)` əsas açarı ilə upsert: `INSERT ... ON CONFLICT (sensor, day) DO UPDATE`.
- **Rədd edilən alternativ:** `DELETE` + `INSERT` (partisiyanı sil, yenidən yaz). Həmçinin sadə `INSERT` (append) rədd edildi, çünki iki run iki qat sətir yaradır.
- **Səbəb:** Upsert hər sətri ayrıca və atomik yeniləyir, cədvəl heç vaxt boş qalmır. `DELETE` + `INSERT` bir tranzaksiyada edilməsə, aralıqda hesabat boş cədvəl görə bilər. Upsert-də açar özü dublikatın qarşısını alır. İki run-dan sonra `COUNT(*)` dəyişmir (ekran görüntüsü: `screenshots/idempotent_count.png`). SQLite ayrıca server tələb etmir və `ON CONFLICT`-i dəstəkləyir.

## Qərar 3. Partisiyalama

- **Qərar:** Gün üzrə partisiya. Bronze: `data/bronze/<tarix>/page_<n>.json`. Silver: `data/silver/date=<tarix>/readings.parquet`. Hər run yalnız öz gününü emal edir (`day` parametri, Airflow-da `ds`).
- **Rədd edilən alternativ:** Bütün tarixlər üçün tək fayl və ya tək qovluq.
- **Səbəb:** Gün üzrə bölmə bir günü yenidən emal etməyi asanlaşdırır. Silver faylı eyni yola yazılır və əvəz olunur, bronze isə yenidən oxunur, API-yə təkrar müraciət lazım olmur. Bu, Airflow backfill üçün də vacibdir: 2026-11-01 – 2026-11-07 dövrü üçün 7 müstəqil run işləyir və biri düşəndə yalnız onu təkrarlamaq kifayətdir.

## Qərar 4. API ünvanında `127.0.0.1`

- **Qərar:** `API_URL` mühit dəyişənindən oxunur, standart dəyəri `http://127.0.0.1:8000/v1/readings`-dir.
- **Rədd edilən alternativ:** `localhost`.
- **Səbəb:** Windows-da `localhost` əvvəl IPv6 (`::1`) ilə cəhd edir, server isə yalnız IPv4-də dinləyir. Hər sorğu 2 saniyə itirirdi. `127.0.0.1` ilə bu gecikmə aradan qalxdı. URL-in koddan ayrılması eyni kodu başqa mühitdə (məsələn, Docker-də) dəyişdirmədən işlətməyə imkan verir.