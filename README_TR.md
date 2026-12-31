# VIIRS aktif yangın tespitlerinin makine öğrenmesi ile tahmini

**"Machine-learning prediction of VIIRS active fire detections: spatial block cross-validation and the role of land-cover and topographic features"** (Türkçe: *VIIRS aktif yangın tespitlerinin makine öğrenmesi ile tahmini: mekânsal blok çapraz doğrulama ve arazi örtüsü ile topoğrafik özniteliklerin rolü*) başlıklı makalenin kodu ve sonuçları. Yazarlar: Elif Atalar, İdris Sancaktar (Ondokuz Mayıs Üniversitesi).

> English version: [`README.md`](README.md)

Bu depo, FIRMS (Suomi-NPP VIIRS 375 m) aktif yangın tespitlerini ERA5-Land hava durumu, NDVI, topoğrafya, arazi örtüsü ve insan etkisi değişkenleriyle sınıflandıran analizin kodunu içerir. Analiz, zamansal testin yanında grid düzeyinde ve 0,5°/1° blok düzeyinde gruplu çapraz doğrulama ve negatif örnekleme tasarımına dayalı zamansal sinyal ayrıştırması yapar.

> Makale künyesi ve DOI: _yayın sonrası eklenecek_

## İçerik

| Dosya | Açıklama |
|---|---|
| `Yangin_Makine_Ogrenmesi_Final_v3.ipynb` | Ana analiz notebook'u (Google Colab), 17 bölüm |
| `gee/1_gee_statik_degiskenler.js` | Grid başına topoğrafya, CORINE arazi örtüsü ve yerleşime uzaklık (Google Earth Engine) |
| `gee/2_gee_ndvi_zaman_serisi.js` | Grid başına MODIS MOD13Q1 NDVI zaman serisi, 2012–2024 |
| `gee/0_era5land_grid_test.js` | ERA5-Land grid merkezlerinin (0,1°) dışa aktarımı; FIRMS tespitleri bu gridlere atanır (`era5land_20240614_test.csv`) |
| `gee/era5_ornekleri.js` | FIRMS örneklerine olaydan 6 saat önceki ERA5-Land değerlerini ekler; yıllık `era5_firms_YYYY.csv` dosyalarını üretir |
| `gee/modis_capraz_dogrulama.js` | Mekânsal test noktalarında MODIS Terra+Aqua (MOD14A1/MYD14A1) FireMask çapraz kontrolü: 0,1° hücre karesindeki en yüksek kod, aynı gün (`modis_kod_ayni_gun`) ve ±1 gün (`modis_kod_pm1_gun`). Girdi: `modis_capraz_dogrulama_noktalari.csv` (GEE asset olarak yüklenir); çıktısı notebook 10. bölümde kullanılır |
| `figures/make_figures.py` | Makaledeki beş şekli (Fig. 1–5, İngilizce) üretir. Şekil genişliği seçilir: `python make_figures.py --genislik 17` (tam sayfa, yazılar ≥ 9 pt; varsayılan) ya da `--genislik 11.5` (dar sütun). Girdiler: `sonuclar/` klasöründeki kat bazında sonuç tabloları, FIRMS arşivi ve `TUR_ADM1.geojson` |
| `figures/make_supp.py` | Ek materyal şekilleri S1–S2; girdi FIRMS arşivi |
| `sonuclar/` | Notebook'un ürettiği sonuç tabloları (CSV): `yeni_degisken_kat_sonuclari.csv` (özellik kümeleri, kat bazında BA; 13. bölüm), `yeni_degisken_ablasyon.csv` (değişken grubu ekleme/çıkarma; 13. bölüm), `blok_mekansal_dogrulama.csv` (gruplama ölçeğine göre BA; 12. bölüm), `ayni_grid_kat_sonuclari.csv` ve `ayni_grid_30gun_sonuclari.csv` (negatif tasarımları, kat bazında BA; 14. bölüm) |

## Veri kaynakları

Bütün girdi verileri açıktır; depo ham veriyi içermez.

| Veri | Kaynak | Not |
|---|---|---|
| Aktif yangın tespitleri | NASA FIRMS, VIIRS S-NPP 375 m arşivi (standart kalite) | 20.10.2012–31.12.2024; `type` alanı kullanılır. Collection 2 standart ürün, Ekim 2026'da indirildi; yani FIRMS'in Mayıs 2025'te `type` alanındaki hatayı düzeltip dosyaları yeniden işlemesinden sonra |
| Hava durumu | ERA5-Land saatlik (`ECMWF/ERA5_LAND/HOURLY`, GEE) | Olaydan 6 saat önceki saatlik görüntü |
| NDVI | MODIS MOD13Q1 v061 (GEE) | Olaydan en az 16 gün önce biten son kompozit |
| Arazi örtüsü | CORINE Land Cover 2018 (GEE) | Tüm yıllar için sabit |
| Topoğrafya | SRTM (GEE) | Yükselti, eğim, bakı |
| İl sınırları | geoBoundaries ADM1 | Yalnızca haritalar ve alt küme analizi |

## Çalıştırma

1. **GEE (hava durumu):** `yangin_model_ornekleri.csv` dosyasını (notebook 2. bölüm) GEE'ye tablo asset'i olarak yükle ve `gee/era5_ornekleri.js` betiğini çalıştır; Tasks sekmesindeki yıllık görevleri başlat. Çok sayıda görev sınıra takılırsa döngü aralığını daraltıp yıl yıl çalıştırabilirsin.
2. **GEE (yeni değişkenler):** FIRMS'ten üretilen grid listesini (`yeni_degisken_gridleri.csv`, notebook 13. bölüm öncesi) GEE'ye tablo asset'i olarak yükle. İki betikte `GRID_ASSET` satırını kendi asset yolunla değiştir, çalıştır ve Tasks sekmesindeki dışa aktarımları başlat. Çıktılar Drive'da `GEE_yeni_degiskenler/` klasörüne yazılır.
3. **Colab:** Notebook'u aç, Drive'ı bağla ve **Çalışma zamanı > Tümünü çalıştır** de. Notebook Drive'da `GEE_era5_model/`, `GEE_era5_test/` ve `GEE_yeni_degiskenler/` klasörlerini bekler.
4. **Süre:** Ücretsiz Colab'da tamamı yaklaşık 2–2,5 saat sürer. En uzun hücreler 13. bölümdeki özellik kümesi karşılaştırması (30–60 dk) ve 15. bölümdeki iç içe doğrulamadır. 13. bölümün ağır hücresi, 14 ve 15. bölümler için atlanabilir (hücre başındaki nota bak).
5. **Tekrarlanabilirlik:** Rastgelelik `SEED` sabitiyle sabitlenmiştir. Raporlanan sayılar notebook çıktılarında kayıtlıdır.

## Notebook bölümleri

| Bölüm | İçerik |
|---|---|
| 1–4 | Ortam, FIRMS örnekleri, GEE çıktılarının birleştirilmesi, özellikler |
| 5–8 | Zamansal test, mekânsal dağılım, görülmemiş gridler, geriye dönük önceliklendirme |
| 9–10 | Duyarlılık analizleri, MODIS çapraz kontrolü |
| 11–12 | Yalnızca bitki örtüsü yangınları, blok bazlı mekânsal doğrulama |
| 13 | NDVI, topoğrafya, arazi örtüsü ve insan etkisi değişkenlerinin katkısı; bootstrap güven aralıkları |
| 14 | Aynı gridde zamansal karşıtlık (negatif tasarımı, ±30 gün) |
| 15 | Model ayarı duyarlılığı, iç içe blok doğrulama, variogram, permütasyon önemi |
| 16–17 | Yorum, sınırlılıklar, kaynaklar |

## Sınırlılıklar (özet)

Etiket bir uydu tespitidir, yangın başlangıcı değildir; saha (OGM) doğrulaması yoktur. Sınıflar dengelenmiştir, model skorları kalibre olasılık değildir. Model operasyonel karar desteği için hazır değildir. Ayrıntılar notebook'un 16. bölümündedir.

## Lisans

MIT (bkz. `LICENSE`).
