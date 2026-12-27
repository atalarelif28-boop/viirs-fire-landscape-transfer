// GEE Code Editor betiği: grid başına STATİK değişkenler
// (topoğrafya, arazi örtüsü oranları, yerleşime uzaklık)
// Çıktı: Drive > GEE_yeni_degiskenler > grid_statik_ozellikler.csv (700 satır)
//
// ÖN HAZIRLIK: Colab'dan çıkan yeni_degisken_gridleri.csv dosyasını
// Assets > New > Table upload > CSV ile yükle ve aşağıdaki yola yaz.

var GRID_ASSET = 'users/KULLANICI_ADIN/yeni_degisken_gridleri';  // <-- DEĞİŞTİR
var YARI_GENISLIK = 0.05;  // ERA5-Land hücresi: merkez ± 0,05° (0,1° kare)

var gridler = ee.FeatureCollection(GRID_ASSET).map(function (f) {
  // CSV yüklenirken latitude/longitude sütunları geometriye çevrilir; koordinatlar oradan alınır.
  var xy = f.geometry().centroid(1).coordinates();
  var lon = ee.Number(xy.get(0));
  var lat = ee.Number(xy.get(1));
  var kare = ee.Geometry.Rectangle(
    [lon.subtract(YARI_GENISLIK), lat.subtract(YARI_GENISLIK),
     lon.add(YARI_GENISLIK), lat.add(YARI_GENISLIK)], null, false);
  return ee.Feature(kare, {grid_id: f.get('grid_id'), latitude: lat, longitude: lon});
});
print('Grid sayısı (700 olmalı):', gridler.size());

// ---------- 1) Topoğrafya (SRTM 30 m) ----------
var terrain = ee.Terrain.products(ee.Image('USGS/SRTMGL1_003'));
var egim = terrain.select('slope');
var bakiRad = terrain.select('aspect').multiply(Math.PI / 180);
// Düz alanlarda (eğim < 2°) bakı anlamsızdır, bu piksellere bakı verilmez.
var egimli = egim.gte(2);
var topo = ee.Image.cat([
  terrain.select('elevation').rename('yukselti_m'),
  egim.rename('egim_derece'),
  bakiRad.sin().updateMask(egimli).rename('baki_dogu'),    // sin: +1 doğu, -1 batı
  bakiRad.cos().updateMask(egimli).rename('baki_kuzey')    // cos: +1 kuzey, -1 güney
]);

// ---------- 2) Arazi örtüsü (CORINE 2018, 100 m) ----------
var corine = ee.Image('COPERNICUS/CORINE/V20/100m/2018');
print('CORINE bantları (landcover olmalı):', corine.bandNames());
var lc = corine.select('landcover');
var yapay = lc.gte(111).and(lc.lte(142));

// Yapay yüzeylere en yakın mesafe (m). fastDistanceTransform kareli piksel mesafesi
// döndürür: sqrt alıp piksel boyutu (100 m) ile çarpıyoruz.
var yerlesimMesafe = yapay.unmask(0).fastDistanceTransform(512).sqrt()
  .multiply(100).rename('yerlesim_uzaklik_m');

var arazi = ee.Image.cat([
  lc.gte(311).and(lc.lte(313)).rename('orman_oran'),        // yaprak döken, iğne yapraklı, karışık orman
  lc.eq(312).rename('igne_yaprakli_oran'),                  // orman_oran'ın alt kümesi (kızılçam vb.)
  lc.gte(322).and(lc.lte(324)).rename('maki_calilik_oran'), // fundalık, sert yapraklı bitki (maki), geçiş çalılığı
  lc.eq(321).rename('dogal_otlak_oran'),
  lc.gte(211).and(lc.lte(244)).rename('tarim_oran'),
  yapay.rename('yapay_oran'),
  lc.gte(331).and(lc.lte(335)).rename('acik_az_bitki_oran'),
  lc.gte(411).and(lc.lte(523)).rename('su_sulak_oran'),
  yerlesimMesafe
]);

// ---------- Kontrol: iki bilinen nokta ----------
// Antalya kent merkezi: yerlesim_uzaklik_m ~0 olmalı. Dağlık nokta (Tahtalı çevresi): birkaç km.
var kontrol = ee.FeatureCollection([
  ee.Feature(ee.Geometry.Point([30.70, 36.89]), {ad: 'Antalya merkez'}),
  ee.Feature(ee.Geometry.Point([30.43, 36.53]), {ad: 'Tahtali cevresi'})
]);
print('KONTROL (bu iki satırı bana da gönder):',
  arazi.reduceRegions({collection: kontrol, reducer: ee.Reducer.first(), scale: 100}));

// ---------- Hücre ortalamaları ----------
var sonuc = topo.reduceRegions({
  collection: gridler, reducer: ee.Reducer.mean(), scale: 30, tileScale: 4
});
sonuc = arazi.reduceRegions({
  collection: sonuc, reducer: ee.Reducer.mean(), scale: 100, tileScale: 4
});

var sutunlar = ['grid_id', 'latitude', 'longitude',
  'yukselti_m', 'egim_derece', 'baki_dogu', 'baki_kuzey',
  'orman_oran', 'igne_yaprakli_oran', 'maki_calilik_oran', 'dogal_otlak_oran',
  'tarim_oran', 'yapay_oran', 'acik_az_bitki_oran', 'su_sulak_oran',
  'yerlesim_uzaklik_m'];

print('İlk 3 satır:', sonuc.limit(3));

Export.table.toDrive({
  collection: sonuc,
  description: 'grid_statik_ozellikler',
  folder: 'GEE_yeni_degiskenler',
  fileFormat: 'CSV',
  selectors: sutunlar
});
// Sağdaki Tasks sekmesinde "Run" tuşuna bas.
