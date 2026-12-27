// FIRMS örneklerine (yangin_model_ornekleri.csv, notebook 2. bölüm) ERA5-Land saatlik hava durumu ekler.
// Her örnek için olay zamanından 6 saat önceki ERA5-Land saatlik görüntüsü kullanılır.
// Çıktı: Drive/GEE_era5_model/era5_firms_YYYY.csv (notebook 3. bölüm bu dosyaları okur).
// Not: Özgün çalıştırmada GEE görev sınırları nedeniyle döngü her seferinde tek yıl için
// (ör. 2025–2025) çalıştırılmıştır; aşağıdaki aralık bütün yılları kapsar, hesaplama aynıdır.

var hamOrnekler = ee.FeatureCollection(
  "projects/orman-yangini-ee/assets/yangin_model_ornekleri"
);

var ornekler = hamOrnekler.map(function(nokta) {
  var olayZamani = ee.Date.parse(
    "yyyy-MM-dd'T'HH:mm:ss",
    ee.String(nokta.get("datetime_utc"))
  );
  return nokta.set("olay_millis", olayZamani.millis())
              .set("olay_yili", olayZamani.get("year"));
});

var era5 = ee.ImageCollection("ECMWF/ERA5_LAND/HOURLY");

var bantlar = [
  "dewpoint_temperature_2m",
  "temperature_2m",
  "total_precipitation_hourly",
  "u_component_of_wind_10m",
  "v_component_of_wind_10m"
];

// Her yıl için ayrı dışa aktarma görevi oluştur
for (var yil = 2012; yil <= 2025; yil++) {
  var yilOrnekleri = ornekler.filter(
    ee.Filter.eq("olay_yili", yil)
  );

  var havaEklenmis = yilOrnekleri.map(function(nokta) {
    var olayZamani = ee.Date(ee.Number(nokta.get("olay_millis")));
    var havaZamani = olayZamani.advance(-6, "hour");
    var goruntu = ee.Image(
      era5.filterDate(havaZamani, havaZamani.advance(1, "hour")).first()
    );
    var hava = goruntu.select(bantlar).reduceRegion({
      reducer: ee.Reducer.first(),
      geometry: nokta.geometry(),
      scale: 11132,
      maxPixels: 100000
    });
    return nokta.set(hava).set(
      "weather_time_utc",
      havaZamani.format("yyyy-MM-dd'T'HH:mm:ss")
    );
  });

  Export.table.toDrive({
    collection: havaEklenmis,
    description: "ERA5_FIRMS_" + yil,
    folder: "GEE_era5_model",
    fileNamePrefix: "era5_firms_" + yil,
    fileFormat: "CSV"
  });

  print("Görev oluşturuldu:", yil, "örnek:", yilOrnekleri.size());
}
