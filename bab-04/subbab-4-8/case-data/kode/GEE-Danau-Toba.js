// DRAF verifikasi silang GEE; BELUM DIJALANKAN (GEE account required).
// Dataset harmonized sudah mengoreksi pergeseran baseline. Jangan kurangi 1000 lagi.
var roi = ee.Geometry.Rectangle([98.87, 2.59, 99.00, 2.70], 'EPSG:4326', false);
var col = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(roi).filterDate('2025-08-18', '2025-08-19')
  .filter(ee.Filter.eq('MGRS_TILE', '47NMC'))
  .filter(ee.Filter.eq('SPACECRAFT_NAME', 'Sentinel-2B'));
print('Periksa tanggal, tile, dan ID produk; jangan lanjut jika tidak cocok', col.aggregate_array('system:index'));
print('Jumlah citra hasil filter (harus diperiksa)', col.size());
var img = ee.Image(col.sort('system:time_start').first()).clip(roi);
var scl = img.select('SCL');
var valid = scl.eq(4).or(scl.eq(5)).or(scl.eq(6));
var red=img.select('B4').multiply(0.0001), nir=img.select('B8').multiply(0.0001);
var ndvi=nir.subtract(red).divide(nir.add(red)).updateMask(valid.and(red.gte(0)).and(nir.gte(0)).and(red.add(nir).gt(0))).rename('NDVI');
Map.centerObject(roi,11);
Map.addLayer(img,{bands:['B4','B3','B2'],min:200,max:3000,gamma:1.5},'Warna alami');
Map.addLayer(ndvi,{min:-1,max:1,palette:['244c77','e7e6d0','176748']},'NDVI');
print('Median NDVI darat (bandingkan Python, beda grid/sumber versi mungkin memengaruhi)',ndvi.updateMask(scl.eq(4).or(scl.eq(5))).reduceRegion({reducer:ee.Reducer.median(),geometry:roi,scale:10,crs:'EPSG:32647',maxPixels:1e8}));
