// ERA5-Land grid merkezlerini ve tek günlük saatlik değerleri dışa aktarır (test dosyası).
// Notebook 2. bölümde FIRMS tespitleri bu dosyadaki grid merkezlerine atanır:
// GEE_era5_test/era5land_20240614_test.csv
var bolge = ee.Geometry.Rectangle([27, 36, 32.8, 37.8]);

var bantlar = [
  "temperature_2m",
  "dewpoint_temperature_2m",
  "u_component_of_wind_10m",
  "v_component_of_wind_10m",
  "total_precipitation_hourly"
];

var saatlikGoruntuler = ee.ImageCollection("ECMWF/ERA5_LAND/HOURLY")
  .filterDate("2024-06-14", "2024-06-15")
  .filterBounds(bolge)
  .select(bantlar);

var goruntuListesi = saatlikGoruntuler.toList(saatlikGoruntuler.size());

var satirlar = ee.FeatureCollection(
  goruntuListesi.map(function(goruntu) {
    var img = ee.Image(goruntu);
    var zaman = ee.Date(img.get("system:time_start"))
      .format("YYYY-MM-dd HH:mm");

    return img.sample({
      region: bolge,
      scale: 11132,
      geometries: true
    }).map(function(nokta) {
      var koordinat = nokta.geometry().coordinates();
      return nokta.set({
        "datetime_utc": zaman,
        "longitude": koordinat.get(0),
        "latitude": koordinat.get(1)
      });
    });
  })
).flatten();

print("Örnek satır sayısı:", satirlar.size());
print("İlk satır:", satirlar.first());

Export.table.toDrive({
  collection: satirlar,
  description: "era5land_20240614_test",
  folder: "GEE_era5_test",
  fileNamePrefix: "era5land_20240614_test",
  fileFormat: "CSV"
});
