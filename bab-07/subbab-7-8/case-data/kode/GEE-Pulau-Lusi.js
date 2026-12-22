// Studi kasus 7.8: pemeriksaan silang NDVI dan MNDWI Pulau Lusi di Google Earth Engine.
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
      print('  ' + k + ': ' + JSON.stringify(n, function (_, v) {
        return typeof v === 'number' ? Math.round(v * 1e6) / 1e6 : v;
      }));
    });
  });
}
var crs = 'EPSG:32749';
var tr = [20,0,703020,0,-20,9167240];
var roi = ee.Geometry.Rectangle([703020,9157240,714000,9167240], ee.Projection(crs), false);
var catalog = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED');
function selectProduct(start, end, tile, spacecraft, product) {
  var candidates = catalog.filterBounds(roi).filterDate(start, end)
    .filter(ee.Filter.eq('MGRS_TILE',tile)).filter(ee.Filter.eq('SPACECRAFT_NAME',spacecraft));
  tampil('7.8 Kandidat '+start,{produk:candidates.aggregate_array('PRODUCT_ID')});
  return candidates.filter(ee.Filter.inList('PRODUCT_ID',[product,product+'.SAFE']));
}
var c0 = selectProduct('2020-09-17','2020-09-18','49MGM','Sentinel-2A','S2A_MSIL2A_20200917T022551_N0500_R046_T49MGM_20230417T184823');
var c1 = selectProduct('2025-09-23','2025-09-24','49MGM','Sentinel-2A','S2A_MSIL2A_20250923T023141_N0511_R046_T49MGM_20250923T073014');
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

// Grid Python: 549 x 500. Setiap 4 piksel 10 m harus valid; rata-rata 2 x 2.
function mean10(i,b) {
  var d=i.select(b), present=d.mask().gt(0).and(d.neq(0)).unmask(0,false);
  var valid=grid(present.reduceResolution({reducer:ee.Reducer.min(),maxPixels:16})).eq(1);
  return grid(d.unmask(0,false).reduceResolution({reducer:ee.Reducer.mean(),maxPixels:16}))
    .multiply(.0001).updateMask(valid);
}
function native20(i,b) {
  var d=grid(i.select(b)); return d.multiply(.0001).updateMask(d.neq(0));
}
function calc(i) {
  var red=mean10(i,'B4'), green=mean10(i,'B3'), blue=mean10(i,'B2'), nir=mean10(i,'B8');
  var swir=native20(i,'B11'), scl=grid(i.select('SCL'));
  var good=scl.eq(4).or(scl.eq(5)).or(scl.eq(6))
    .and(red.mask()).and(green.mask()).and(blue.mask()).and(nir.mask()).and(swir.mask())
    .and(nir.add(red).gt(0)).and(green.add(swir).gt(0));
  var ndvi=nir.subtract(red).divide(nir.add(red)).rename('NDVI');
  var mndwi=green.subtract(swir).divide(green.add(swir)).rename('MNDWI');
  return ee.Image.cat([ndvi,mndwi]).updateMask(good).clip(roi);
}
function run(i0,i1) {
  var a=calc(i0), b=calc(i1);
  var paired=a.mask().reduce(ee.Reducer.min()).and(b.mask().reduce(ee.Reducer.min()));
  a=a.updateMask(paired); b=b.updateMask(paired);
  var diff=b.subtract(a).rename(['Delta_NDVI','Delta_MNDWI']);
  // Radius 1500 m dari pin SISParnas; bukan batas Pulau Lusi.
  var pin=ee.Geometry.Point([112.8699226,-7.5661922]);
  var circle=pin.transform(ee.Projection(crs),1).buffer(1500,ee.ErrorMargin(1,'projected'),ee.Projection(crs));
  function med(i,b,g) { return report(i.select(b),g,median).get(b); }
  function qa(g,name) {
    tampil('7.8 '+name,{
      piksel_seluruhnya: report(grid(ee.Image.constant(1)).rename('n'),g,ee.Reducer.count()).get('n'),
      piksel_valid: report(a.select('NDVI'),g,ee.Reducer.count()).get('NDVI'),
      // Urutan angka: median 2020, median 2025, median selisih per piksel.
      NDVI_2020_2025_selisih: [med(a,'NDVI',g), med(b,'NDVI',g), med(diff,'Delta_NDVI',g)],
      MNDWI_2020_2025_selisih: [med(a,'MNDWI',g), med(b,'MNDWI',g), med(diff,'Delta_MNDWI',g)]
    });
  }
  qa(roi,'Seluruh cakupan'); qa(circle,'Radius 1,5 km');
  Map.centerObject(roi,13); Map.addLayer(a.select('NDVI'),{min:-1,max:1,palette:['003366','f6edd0','006633']},'NDVI 2020',false);
  Map.addLayer(b.select('NDVI'),{min:-1,max:1,palette:['003366','f6edd0','006633']},'NDVI 2025',false);
  Map.addLayer(diff.select('Delta_NDVI'),{min:-1,max:1,palette:['b33c22','ffffff','006633']},'Delta NDVI');
  Map.addLayer(diff.select('Delta_MNDWI'),{min:-1,max:1,palette:['b33c22','ffffff','2255aa']},'Delta MNDWI',false);
}
