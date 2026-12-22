// Studi kasus 10.8: pemeriksaan silang perubahan NDVI Labuan Bajo di Google Earth Engine.
// Citra dicocokkan menurut PRODUCT_ID; skrip berhenti jika produknya tidak sama persis.
// Koleksi HARMONIZED sudah mengoreksi pergeseran nilai, sehingga tidak perlu dikurangi 1000 lagi.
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
var crs = 'EPSG:32750';
var tr = [10,0,812740,0,-10,9065930];
var roi = ee.Geometry.Rectangle([812740,9055900,821480,9065930], ee.Projection(crs), false);
var catalog = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED');
function selectProduct(start, end, tile, spacecraft, product) {
  var candidates = catalog.filterBounds(roi).filterDate(start, end)
    .filter(ee.Filter.eq('MGRS_TILE',tile)).filter(ee.Filter.eq('SPACECRAFT_NAME',spacecraft));
  tampil('10.8 Kandidat '+start,{produk:candidates.aggregate_array('PRODUCT_ID')});
  return candidates.filter(ee.Filter.inList('PRODUCT_ID',[product,product+'.SAFE']));
}
var c0 = selectProduct('2020-08-27','2020-08-28','50LRR','Sentinel-2B','S2B_MSIL2A_20200827T022329_N0500_R103_T50LRR_20230317T180832');
var c1 = selectProduct('2025-09-05','2025-09-06','50LRR','Sentinel-2C','S2C_MSIL2A_20250905T020711_N0511_R103_T50LRR_20250905T062816');
function report(img, geom, reducer) {
  return img.reduceRegion({reducer:reducer,geometry:geom,crs:crs,crsTransform:tr,maxPixels:1e8});
}
function grid(i) { return i.reproject({crs:crs,crsTransform:tr}); }
ee.Dictionary({n0:c0.size(),n1:c1.size()}).evaluate(function(n,err) {
  if(err || !n || n.n0!==1 || n.n1!==1) {
    print('STOP: produk yang persis sama belum terkonfirmasi. Jangan gunakan citra lain sebagai pengganti.',err,n);
    return;
  }
  run(ee.Image(c0.first()),ee.Image(c1.first()));
});

// Grid raster Python: 874 x 1003 piksel. ROI awal WGS84 [119.84,-8.53,119.92,-8.44].
// SCL 20 m ke 10 m memakai nearest-neighbor (default EE).
function calc(i) {
  var r0=grid(i.select('B4')), n0=grid(i.select('B8')), scl=grid(i.select('SCL'));
  var red=r0.multiply(.0001), nir=n0.multiply(.0001);
  var valid=scl.eq(4).or(scl.eq(5)).or(scl.eq(6)).and(r0.neq(0)).and(n0.neq(0))
    .and(red.gte(0)).and(nir.gte(0)).and(red.add(nir).gt(1e-6));
  var land=valid.and(scl.eq(4).or(scl.eq(5))).rename('land');
  var ndvi=nir.subtract(red).divide(nir.add(red)).rename('NDVI').updateMask(land);
  return {ndvi:ndvi.clip(roi),land:land.unmask(0,false).clip(roi),valid:valid.unmask(0,false).clip(roi)};
}
function run(i0,i1) {
  var a=calc(i0),b=calc(i1),paired=a.land.and(b.land), union=a.land.or(b.land);
  var n0=a.ndvi.updateMask(paired),n1=b.ndvi.updateMask(paired);
  var delta=n1.subtract(n0).rename('delta');
  var cls=delta.multiply(0).add(2).where(delta.lt(-.10),1).where(delta.gt(.10),3).rename('kelas');
  function satu(i,r) { return report(i.rename('n'),roi,r).get('n'); }
  var jumlah = ee.Reducer.sum().unweighted();
  tampil('10.8 Hasil',{
    piksel_seluruhnya: satu(grid(ee.Image.constant(1)),ee.Reducer.count()),
    piksel_valid_2020: satu(a.valid,jumlah), piksel_valid_2025: satu(b.valid,jumlah),
    piksel_daratan_bersama: satu(paired,jumlah),
    median_NDVI_2020: satu(n0,median), median_NDVI_2025: satu(n1,median),
    median_selisih_NDVI: satu(delta,median),
    kelas_menurun: satu(cls.eq(1),jumlah), kelas_di_dalam_ambang: satu(cls.eq(2),jumlah),
    kelas_meningkat: satu(cls.eq(3),jumlah)
  });
  Map.centerObject(roi,13);
  Map.addLayer(n0,{min:-1,max:1,palette:['003366','fff2cc','006633']},'NDVI 2020',false);
  Map.addLayer(n1,{min:-1,max:1,palette:['003366','fff2cc','006633']},'NDVI 2025',false);
  Map.addLayer(cls,{min:1,max:3,palette:['c7482e','e9e0d4','267c4a']},'Kelas perubahan NDVI');
}
