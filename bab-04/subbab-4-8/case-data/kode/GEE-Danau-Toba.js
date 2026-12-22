// Studi kasus 4.8: pemeriksaan silang NDVI Danau Toba di Google Earth Engine.
// Grid, kelas SCL, dan rumus sama dengan process.py. Koleksi HARMONIZED sudah
// mengoreksi pergeseran nilai, sehingga tidak perlu dikurangi 1000 lagi.
var crs = 'EPSG:32647';
var tr = [10, 0, 485550, 0, -10, 298440];
var roi = ee.Geometry.Rectangle([485550, 286280, 500000, 298440], ee.Projection(crs), false);
// Median dihitung dengan histogram halus. Bawaan GEE memakai kelas yang terlalu lebar untuk NDVI.
var median = ee.Reducer.median({maxBuckets: 16384, minBucketWidth: 0.0002}).unweighted();
// Menulis hasil sebagai baris teks di Console agar mudah dibaca dan disalin.
function tampil(judul, kamus) {
  ee.Dictionary(kamus).evaluate(function (h, galat) {
    if (galat) { print(judul + ' | GALAT: ' + galat); return; }
    print(judul);
    Object.keys(h).forEach(function (k) {
      var n = h[k];
      print('  ' + k + ': ' + (typeof n === 'number' ? Math.round(n * 1e6) / 1e6 : JSON.stringify(n)));
    });
  });
}

var citra = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(roi).filterDate('2025-08-18', '2025-08-19')
  .filter(ee.Filter.eq('MGRS_TILE', '47NMC'))
  .filter(ee.Filter.eq('SPACECRAFT_NAME', 'Sentinel-2B'));
var img = ee.Image(citra.first());
tampil('4.8 Citra', {jumlah: citra.size(), produk: img.get('PRODUCT_ID')});

function grid(i) { return i.reproject({crs: crs, crsTransform: tr}); }
var scl = grid(img.select('SCL'));
var dnMerah = grid(img.select('B4')), dnNir = grid(img.select('B8'));
var merah = dnMerah.multiply(0.0001), nir = dnNir.multiply(0.0001);
var valid = scl.eq(4).or(scl.eq(5)).or(scl.eq(6)).and(dnMerah.neq(0)).and(dnNir.neq(0))
  .and(merah.gte(0)).and(nir.gte(0)).and(merah.add(nir).gt(1e-6));
var ndvi = nir.subtract(merah).divide(nir.add(merah)).updateMask(valid).rename('n');

function hitung(gambar, reducer) {
  return gambar.rename('n').reduceRegion({
    reducer: reducer, geometry: roi, crs: crs, crsTransform: tr, maxPixels: 1e8
  }).get('n');
}
tampil('4.8 Hasil', {
  piksel_seluruhnya: hitung(grid(ee.Image.constant(1)), ee.Reducer.count()),
  piksel_valid: hitung(ndvi, ee.Reducer.count()),
  median_NDVI_daratan: hitung(ndvi.updateMask(scl.eq(4).or(scl.eq(5))), median),
  median_NDVI_perairan: hitung(ndvi.updateMask(scl.eq(6)), median)
});

Map.centerObject(roi, 12);
Map.addLayer(img.clip(roi), {bands: ['B4', 'B3', 'B2'], min: 200, max: 3000, gamma: 1.5}, 'Warna alami', false);
Map.addLayer(ndvi.clip(roi), {min: -1, max: 1, palette: ['244c77', 'e7e6d0', '176748']}, 'NDVI');
