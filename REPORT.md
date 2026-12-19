# 4-cü həftə — Məlumat mühəndisliyi layihəsi üzrə hesabat

## 1. Layihə haqqında məlumat

- Tələbə ID-si: 2026201177
- Şəhər: Gəncə
- DAG ID: `week4_2026201177`
- Sensorlar: S90-1, S90-2, S90-3, S90-4
- Əsas emal dövrü: 2026-11-01 – 2026-11-07

## 2. Məlumat emalı arxitekturası

Layihədə məlumatların emalı üç əsas qatdan ibarət arxitektura əsasında qurulmuşdur:

- **Bronze qatı:** API-dən əldə edilən xam cavablar JSON səhifələri şəklində saxlanılır.
- **Silver qatı:** Xam məlumatlar emal edilir, uyğun formata çevrilir və bölmələrə ayrılmış Parquet fayllarında saxlanılır.
- **Gold qatı:** Sensorlar üzrə gündəlik ümumiləşdirilmiş göstəricilər SQLite verilənlər bazasında saxlanılır.

Apache Airflow məlumatların əldə edilməsi (Extract), çevrilməsi (Transform) və yüklənməsi (Load) mərhələlərinin avtomatlaşdırılması və idarə olunması üçün istifadə edilmişdir.

## 3. API və təkrar sorğu statistikası

Aşağıdakı göstəricilər `logs/pipeline.log` faylından əldə edilmiş statistik məlumatlara əsaslanır.

| Göstərici | Nəticə |
|---|---:|
| Qeydə alınmış HTTP cavabları | 210 |
| HTTP 200 cavabları | 158 |
| HTTP 429 cavabları | 13 |
| HTTP 503 cavabları | 39 |
| Ümumi təkrar cəhd hadisələri | 125 |
| HTTP 429-dan sonra təkrar cəhdlər | 14 |
| HTTP 503-dən sonra təkrar cəhdlər | 39 |
| Digər xətalardan (ERR) sonra təkrar cəhdlər | 72 |
| Ən uzun gözləmə müddəti | 32.70 saniyə |
| Orta təkrar gözləmə müddəti | 7.23 saniyə |
| Maksimum cəhd nömrəsi | 6 |

Təkrar sorğu mexanizmi HTTP 429 və HTTP 503 cavabları, eləcə də texniki xətalar (ERR) zamanı yenidən sorğu göndərmək üçün hazırlanmışdır. Mexanizmdə eksponensial gecikmə (exponential backoff), təsadüfi gecikmə (jitter) və `Retry-After` başlığının nəzərə alınması tətbiq edilmişdir.

**Qeyd:** Bu statistik göstəricilər yalnız 2026-11-01 – 2026-11-07 tarixləri üzrə geri tarixli icranı deyil, `pipeline.log` faylında toplanmış bütün icra qeydlərini əhatə edir. Bu səbəbdən göstəricilər ümumi log məlumatlarını əks etdirir.

## 4. Gold qatının nəticələri

Gold qatında `gold_daily` adlı SQLite cədvəli yaradılmışdır.

Verilənlər bazasının yoxlanılması nəticəsində aşağıdakı göstəricilər əldə edilmişdir:

| Göstərici | Nəticə |
|---|---:|
| Ümumi qeyd sayı | 36 |
| Sensor sayı | 4 |
| 2026-11-01 – 2026-11-07 tarixləri üzrə qeydlər | 28 |
| 2026-12-18 tarixi üzrə qeydlər | 4 |
| 2026-12-19 tarixi üzrə qeydlər | 4 |

Cədvəlin əsas açarı `(sensor, day)` kombinasiyasıdır. Məlumatların yüklənməsi zamanı SQLite UPSERT mexanizmindən istifadə edilmişdir.

Ən yüksək gündəlik maksimum PM2.5 göstəricisi:

- Sensor: S90-2
- Tarix: 2026-11-07
- Göstərici: 64.3

Bu nəticə SQLite verilənlər bazasında birbaşa SQL sorğusu vasitəsilə yoxlanılmışdır.

## 5. Geri tarixli icranın yoxlanılması (Backfill Verification)

Tələb olunan geri tarixli emal dövrü:

- Başlanğıc tarixi: 2026-11-01
- Bitmə tarixi: 2026-11-07

Bu yeddi tarix üzrə ümumilikdə 7 uğurlu DAG icrası qeydə alınmışdır. İcraların 5-i backfill əməliyyatı, 2-si isə əl ilə başladılmış icra olmuşdur.

Bütün yeddi tarix üzrə DAG icraları uğurla tamamlanmışdır.

## 6. İdempotentlik (Idempotency)

Məlumatların təkrar yüklənməsi zamanı eyni sensor və tarix üçün dublikat qeydlərin yaranmasının qarşısını almaq məqsədilə `(sensor, day)` kombinasiyasından əsas açar kimi istifadə edilmişdir.

SQLite UPSERT əməliyyatı `ON CONFLICT (sensor, day) DO UPDATE` mexanizmi əsasında qurulmuşdur. Bu yanaşma eyni məlumatların təkrar emalı zamanı mövcud qeydlərin yenilənməsini təmin edir.

Yoxlama zamanı cədvəldəki 36 qeydin hamısının (sensor, day) kombinasiyası üzrə unikal olduğu təsdiqlənmişdir. UPSERT mexanizmi eyni açar üzrə təkrar yükləmə zamanı yeni sətir əvəzinə mövcud sətri yeniləyir.

## 7. Nəticə

Layihə çərçivəsində Apache Airflow əsasında avtomatlaşdırılmış məlumat emalı pipeline-ı hazırlanmışdır. Məlumatlar Bronze, Silver və Gold qatları üzrə emal edilmiş, API sorğularında yaranan müvəqqəti xətalar üçün təkrar cəhd mexanizmi tətbiq olunmuşdur.

SQLite verilənlər bazasının yoxlanılması nəticəsində 4 sensor üzrə ümumilikdə 36 qeyd təsdiqlənmişdir. Backfill icraları, məlumatların yüklənməsi və idempotentlik mexanizmi layihənin əsas funksional hissələrini təşkil edir.
