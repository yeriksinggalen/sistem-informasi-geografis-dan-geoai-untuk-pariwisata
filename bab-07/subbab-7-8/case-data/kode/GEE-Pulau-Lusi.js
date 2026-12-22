// DRAF verifikasi silang GEE, belum dijalankan di server. Tidak menghasilkan angka final.
// Sumber: Sentinel-2 L2A di Earth Search (arsip lokal) dan GEE COPERNICUS/S2_SR_HARMONIZED.
// Referensi katalog: https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED
// Pencocokan harus tepat PRODUCT_ID; jika versi pemrosesan berbeda, berhenti.
// Harmonized: skala 0.0001, jangan menerapkan pengurangan 1000 lagi.
var crs = 'EPSG:32749';
var tr = [20,0,703020,0,-20,9167240];
var roi = ee.Geometry.Rectangle([703020,9157240,714000,9167240], ee.Projection(crs), false);
var catalog = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED');
function selectProduct(start, end, tile, spacecraft, product) {
  var candidates = catalog.filterBounds(roi).filterDate(start, end)
    .filter(ee.Filter.eq('MGRS_TILE',tile)).filter(ee.Filter.eq('SPACECRAFT_NAME',spacecraft));
  print('Kandidat / PRODUCT_ID',candidates.aggregate_array('PRODUCT_ID'));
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
  print('Produk terpilih',i0.get('PRODUCT_ID'),i1.get('PRODUCT_ID'));
  var a=calc(i0), b=calc(i1);
  var paired=a.mask().reduce(ee.Reducer.min()).and(b.mask().reduce(ee.Reducer.min()));
  a=a.updateMask(paired); b=b.updateMask(paired);
  var diff=b.subtract(a).rename(['Delta_NDVI','Delta_MNDWI']);
  // Radius 1500 m dari pin SISParnas; bukan batas Pulau Lusi.
  var pin=ee.Geometry.Point([112.8699226,-7.5661922]);
  var circle=pin.transform(ee.Projection(crs),1).buffer(1500,1,ee.Projection(crs));
  function classify(i) {
    var n=i.select('NDVI'),m=i.select('MNDWI');
    return n.gte(0).add(n.gte(.2)).add(n.gte(.4)).add(n.gte(.6)).add(1).rename('NDVI_kelas')
      .addBands(m.gte(-.5).add(m.gte(0)).add(m.gte(.5)).add(1).rename('MNDWI_kelas'));
  }
  var reducer=ee.Reducer.mean().unweighted().combine({reducer2:ee.Reducer.median().unweighted(),sharedInputs:true})
    .combine({reducer2:ee.Reducer.percentile([10,90]).unweighted(),sharedInputs:true})
    .combine({reducer2:ee.Reducer.count(),sharedInputs:true});
  function qa(g,name) {
    print(name,'jumlah piksel ROI',report(grid(ee.Image.constant(1)),g,ee.Reducer.count()));
    print(name,'2020',report(a,g,reducer),'2025',report(b,g,reducer),'delta',report(diff,g,reducer));
    print(name,'frekuensi kelas 2020',report(classify(a),g,ee.Reducer.frequencyHistogram().unweighted()));
    print(name,'frekuensi kelas 2025',report(classify(b),g,ee.Reducer.frequencyHistogram().unweighted()));
    print(name,'persentase di atas ambang 2020',report(a.select('NDVI').gt(.4).addBands(a.select('MNDWI').gt(0)).multiply(100),g,ee.Reducer.mean().unweighted()));
    print(name,'persentase di atas ambang 2025',report(b.select('NDVI').gt(.4).addBands(b.select('MNDWI').gt(0)).multiply(100),g,ee.Reducer.mean().unweighted()));
  }
  qa(roi,'Seluruh cakupan'); qa(circle,'Radius 1.5 km');
  Map.centerObject(roi,12); Map.addLayer(a.select('NDVI'),{min:-1,max:1,palette:['003366','f6edd0','006633']},'NDVI 2020');
  Map.addLayer(b.select('NDVI'),{min:-1,max:1,palette:['003366','f6edd0','006633']},'NDVI 2025');
  Map.addLayer(diff.select('Delta_MNDWI'),{min:-1,max:1,palette:['b33c22','ffffff','2255aa']},'Delta MNDWI');
}
