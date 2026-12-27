// MODIS çapraz doğrulama: mekânsal test noktalarında MODIS aynı hücrede yangın görmüş mü?
//
// Hazırlık:
// 1) GEE Code Editor > Assets > NEW > CSV file (.csv) ile
//    modis_capraz_dogrulama_noktalari.csv dosyasını yükle.
//    "Advanced options" içinde X column = longitude, Y column = latitude olmalı.
//    (Asset zaten yüklüyse bu adımı atla.)
// 2) Yükleme bitince asset yolunu kopyalayıp aşağıdaki ASSET satırına yapıştır.
// 3) Run'a bas, sonra Tasks sekmesinde RUN diyerek dışa aktarımı başlat.

var ASSET = 'projects/orman-yangini-ee/assets/modis_capraz_dogrulama_noktalari';
var noktalar = ee.FeatureCollection(ASSET);

// Terra (MOD14A1) ve Aqua (MYD14A1) günlük yangın maskeleri, 1 km.
// FireMask: 3 su, 4 bulut, 5 yangınsız kara, 6 bilinmiyor, 7-9 yangın (düşük, orta, yüksek güven).
var modis = ee.ImageCollection('MODIS/061/MOD14A1').select('FireMask')
  .merge(ee.ImageCollection('MODIS/061/MYD14A1').select('FireMask'));

// ERA5-Land hücresi 0,1 derece; nokta hücre merkezi olduğu için ±0,05 derecelik kare alınır.
var YARIM = 0.05;

function enYuksekKod(hucre, baslangic, bitis) {
  var secilen = modis.filterDate(baslangic, bitis);
  var deger = ee.Image(secilen.max()).reduceRegion({
    reducer: ee.Reducer.max(),
    geometry: hucre,
    scale: 1000,
    maxPixels: 1e8
  }).get('FireMask');
  // Görüntü yoksa -1 yazılır.
  return ee.Algorithms.If(secilen.size().gt(0), deger, -1);
}

var sonuc = noktalar.map(function (f) {
  // CSV yüklenirken enlem/boylam sütunları geometriye dönüştürülür; koordinatları geometriden al.
  var xy = f.geometry().coordinates();
  var lon = ee.Number(xy.get(0));
  var lat = ee.Number(xy.get(1));
  var hucre = ee.Geometry.Rectangle(
    [lon.subtract(YARIM), lat.subtract(YARIM), lon.add(YARIM), lat.add(YARIM)], null, false
  );
  var gun = ee.Date(f.get('gun_utc'));
  return f.set({
    longitude: lon,
    latitude: lat,
    modis_kod_ayni_gun: enYuksekKod(hucre, gun, gun.advance(1, 'day')),
    modis_kod_pm1_gun: enYuksekKod(hucre, gun.advance(-1, 'day'), gun.advance(2, 'day'))
  });
});

print('Nokta sayısı:', noktalar.size());
print('İlk 5 sonuç:', sonuc.limit(5));

Export.table.toDrive({
  collection: sonuc,
  description: 'modis_capraz_dogrulama_sonuclari',
  folder: 'GEE_era5_test',
  fileFormat: 'CSV',
  selectors: ['grid_id', 'datetime_utc', 'gun_utc', 'latitude', 'longitude', 'label',
              'rf_skoru', 'rf_tahmini', 'modis_kod_ayni_gun', 'modis_kod_pm1_gun']
});
