// GEE Code Editor betiği: grid başına MODIS NDVI zaman serisi (MOD13Q1, 16 günlük, 250 m)
// Her grid ve her 16 günlük kompozit için hücre ortalaması NDVI yazılır.
// "Yangından önceki son kompozit" seçimi ve NDVI anomalisi Colab'da yapılır, çünkü
// bu şekilde tarih kuralı (sızıntı önleme) tek yerde ve görünür biçimde uygulanır.
//
// Çıktı: Drive > GEE_yeni_degiskenler > grid_ndvi_2012.csv ... grid_ndvi_2024.csv
// (yıl başına bir görev; Tasks sekmesinde 13 görevin hepsine "Run" bas.)

var GRID_ASSET = 'users/KULLANICI_ADIN/yeni_degisken_gridleri';  // <-- DEĞİŞTİR
var YARI_GENISLIK = 0.05;
var ILK_YIL = 2012, SON_YIL = 2024;

var gridler = ee.FeatureCollection(GRID_ASSET).map(function (f) {
  // CSV yüklenirken latitude/longitude sütunları geometriye çevrilir; koordinatlar oradan alınır.
  var xy = f.geometry().centroid(1).coordinates();
  var lon = ee.Number(xy.get(0));
  var lat = ee.Number(xy.get(1));
  var kare = ee.Geometry.Rectangle(
    [lon.subtract(YARI_GENISLIK), lat.subtract(YARI_GENISLIK),
     lon.add(YARI_GENISLIK), lat.add(YARI_GENISLIK)], null, false);
  return ee.Feature(kare, {grid_id: f.get('grid_id')});
});
print('Grid sayısı (700 olmalı):', gridler.size());

var mod13 = ee.ImageCollection('MODIS/061/MOD13Q1').select(['NDVI', 'SummaryQA']);

function yilIcinHazirla(yil) {
  var kol = mod13.filterDate(yil + '-01-01', (yil + 1) + '-01-01');
  return kol.map(function (img) {
    var tarih = ee.Date(img.get('system:time_start')).format('YYYY-MM-dd');
    // SummaryQA: 0 iyi, 1 sınırlı kalite, 2 kar/buz, 3 bulutlu. Yalnızca 0 ve 1 alınır.
    var ndvi = img.select('NDVI').multiply(0.0001)
      .updateMask(img.select('SummaryQA').lte(1)).rename('ndvi');
    return ndvi.reduceRegions({
      collection: gridler,
      reducer: ee.Reducer.mean().combine({reducer2: ee.Reducer.count(), outputPrefix: '', sharedInputs: true}),
      scale: 250,
      tileScale: 4
    }).map(function (f) {
      return ee.Feature(null, {
        grid_id: f.get('grid_id'),
        ndvi_tarihi: tarih,        // kompozitin BAŞLANGIÇ günü; kompozit 16 gün sürer
        ndvi: f.get('mean'),       // hücredeki geçerli piksellerin ortalaması
        ndvi_piksel: f.get('count')// geçerli piksel sayısı (kalite göstergesi)
      });
    });
  }).flatten();
}

// Kontrol: 2021 için ilk 5 satır ve toplam satır (700 x ~23 = ~16.100 olmalı)
var kontrol2021 = yilIcinHazirla(2021);
print('2021 satır sayısı:', kontrol2021.size());
print('2021 örnek (bu çıktıyı bana da gönder):', kontrol2021.limit(5));

for (var yil = ILK_YIL; yil <= SON_YIL; yil++) {
  Export.table.toDrive({
    collection: yilIcinHazirla(yil),
    description: 'grid_ndvi_' + yil,
    folder: 'GEE_yeni_degiskenler',
    fileFormat: 'CSV',
    selectors: ['grid_id', 'ndvi_tarihi', 'ndvi', 'ndvi_piksel']
  });
}
