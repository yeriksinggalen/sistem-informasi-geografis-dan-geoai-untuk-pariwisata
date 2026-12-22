from pathlib import Path
from itertools import combinations
import csv,os,sys
import numpy as np
from osgeo import gdal
from qgis.core import *
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QColor,QFont
r=Path(__file__).resolve().parent
app=QgsApplication([],False);app.initQgis()
project=QgsProject.instance();project.setFilePathStorage(Qgis.FilePathType.Relative)
wgs=QgsCoordinateReferenceSystem('EPSG:4326');utm=QgsCoordinateReferenceSystem('EPSG:32749');project.setCrs(utm)
def dms(d,m,s):return d+m/60+s/3600
rows=[
(1,'Gereja Blenduk',dms(110,25,38.98),-dms(6,58,5.28),'Cagar budaya/religi','https://www.wikidata.org/wiki/Q4350177','https://cagarbudaya.semarangkota.go.id/page/halaman/122','Koordinat Wikidata, tanpa rujukan survei; identitas Pemkot'),
(2,'Gedung Marba',dms(110,25,40.4),-dms(6,58,6.8),'Bangunan cagar budaya','https://www.wikidata.org/wiki/Q106281685','https://cagarbudaya.semarangkota.go.id/page/halaman/119','Koordinat Wikidata; identitas Pemkot'),
(3,'Stasiun Tawang',dms(110,25,40.620),-dms(6,57,51.912),'Transportasi/warisan','https://www.wikidata.org/wiki/Q2836773','https://pariwisata.semarangkota.go.id/frontend/web/download/kajian_mice_kota_semarang.pdf','Koordinat Wikidata dengan rujukan SINAR BIG; identitas Disbudpar'),
(4,'Museum Kota Lama',110.430825,-6.969375,'Museum','https://eprints2.undip.ac.id/id/eprint/40892/6/%28BAB%204%29Muhamad%20Alvis%20Akira_40030722066020_%20D3%20Perencanaan%20Tata%20Ruang%20Wilayah%20Dan%20Kota%20K.pdf#page=5','https://rri.co.id/semarang/berita-lain/2729966/museum-kota-lama-semarang-destinasi-wisata-edukasi','Koordinat tabel penelitian akses publik Undip; identitas RRI')]
with (r/'Titik-destinasi.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['id','nama','longitude','latitude','kategori','sumber_koordinat','sumber_identitas','catatan']);w.writerows(rows)
points=QgsVectorLayer('Point?crs=epsg:4326','Titik destinasi terpilih','memory');dp=points.dataProvider()
dp.addAttributes([QgsField('id',QVariant.Int),QgsField('nama',QVariant.String),QgsField('kategori',QVariant.String),QgsField('source',QVariant.String)]);points.updateFields()
for i,name,x,y,cat,s,_,_ in rows:
 f=QgsFeature(points.fields());f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x,y)));f.setAttributes([i,name,cat,s]);dp.addFeatures([f])
points.updateExtents()
gp=r/'Kota-Lama.gpkg'
if gp.exists():gp.unlink()
opt=QgsVectorFileWriter.SaveVectorOptions();opt.driverName='GPKG';opt.layerName='titik_destinasi';assert QgsVectorFileWriter.writeAsVectorFormatV3(points,str(gp),project.transformContext(),opt)[0]==QgsVectorFileWriter.NoError
points=QgsVectorLayer(str(gp)+'|layername=titik_destinasi','Titik destinasi terpilih','ogr');assert points.isValid()
points.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':'191,76,39,255','outline_color':'255,255,255,255','outline_width':'0.45','size':'3.5'}))
tf=QgsTextFormat();tf.setFont(QFont('Noto Sans',10,QFont.Bold));tf.setSize(10);tf.setColor(QColor('#153f36'));bf=QgsTextBufferSettings();bf.setEnabled(True);bf.setSize(.8);bf.setColor(QColor('#fff'));tf.setBuffer(bf)
ls=QgsPalLayerSettings();ls.fieldName='id';ls.setFormat(tf);ls.placement=Qgis.LabelPlacement.AroundPoint;ls.dist=1.6;points.setLabeling(QgsVectorLayerSimpleLabeling(ls));points.setLabelsEnabled(True)
ct=QgsCoordinateTransform(wgs,utm,project);coords=[ct.transform(QgsPointXY(q[2],q[3])) for q in rows]
cx=(min(v.x() for v in coords)+max(v.x() for v in coords))/2; cy=(min(v.y() for v in coords)+max(v.y() for v in coords))/2
dem=r/'Kota-Lama-DSM30m.tif'
source=r/'Copernicus_GLO30_S07_E110.tif'
gdal.UseExceptions()
if source.exists():
 o=gdal.Warp(str(dem),str(source),dstSRS='EPSG:32749',outputBounds=[cx-750,cy-620,cx+750,cy+620],xRes=30,yRes=30,resampleAlg='bilinear',dstNodata=-9999,creationOptions=['COMPRESS=DEFLATE']);o=None
layer=QgsRasterLayer(str(dem),'DSM 30 m (meter)','gdal');assert layer.isValid()
ds=gdal.Open(str(dem));b=ds.GetRasterBand(1);arr=b.ReadAsArray();valid=arr[(arr!=-9999)&np.isfinite(arr)]
assert len(valid)>0
lo=float(np.floor(valid.min()));hi=float(np.ceil(valid.max()));assert hi>lo
stops=[(lo,'#dcebe9'),(lo+(hi-lo)/3,'#9bc6be'),(lo+2*(hi-lo)/3,'#4d8b79'),(hi,'#184a45')]
shader=QgsColorRampShader(lo,hi);shader.setColorRampItemList([QgsColorRampShader.ColorRampItem(x,QColor(c),f'{x:.1f}') for x,c in stops]);rs=QgsRasterShader(lo,hi);rs.setRasterShaderFunction(shader);renderer=QgsSingleBandPseudoColorRenderer(layer.dataProvider(),1,rs);renderer.setClassificationMin(lo);renderer.setClassificationMax(hi);layer.setRenderer(renderer)
project.addMapLayers([layer,points])
layout=QgsPrintLayout(project);layout.initializeDefaults();layout.setName('Perbandingan data vektor dan raster');layout.pageCollection().pages()[0].setPageSize('A4',QgsLayoutItemPage.Landscape)
def label(t,x,y,w,h,sz=10,bold=False,c='#173831'):
 a=QgsLayoutItemLabel(layout);a.setText(t);a.setFont(QFont('Noto Sans',sz,QFont.Bold if bold else QFont.Normal));a.setFontColor(QColor(c));a.setMargin(0);layout.addLayoutItem(a);a.attemptMove(QgsLayoutPoint(x,y));a.attemptResize(QgsLayoutSize(w,h));return a
label('Model data vektor dan raster: Kota Lama Semarang',10,8,275,11,18,True)
label('Semarang, Jawa Tengah, Indonesia  |  Studi kasus 2.8  |  Empat lokasi terpilih, bukan inventaris lengkap',10,20,275,8,10,False,'#536a60')
label('A. Data vektor — titik lokasi',10,31,137,7,11,True);label('B. Raster DSM 30 m dan titik lokasi',151,31,137,7,11,True)
def mapitem(x,layers):
 m=QgsLayoutItemMap(layout);layout.addLayoutItem(m);m.attemptMove(QgsLayoutPoint(x,40));m.attemptResize(QgsLayoutSize(136,105));m.setCrs(utm);m.setKeepLayerSet(True);m.setLayers(layers);m.zoomToExtent(QgsRectangle(cx-650,cy-502,cx+650,cy+502));m.setFrameEnabled(True);m.setFrameStrokeColor(QColor('#67877b'));m.setBackgroundColor(QColor('#f5f9f5'));m.setBackgroundEnabled(True)
 g=m.grid();g.setEnabled(True);g.setIntervalX(250);g.setIntervalY(250);g.setLineSymbol(QgsLineSymbol.createSimple({'line_color':'170,193,181,110','line_width':'0.17'}));return m
ma=mapitem(10,[points]);mb=mapitem(151,[points,layer])
legend=QgsLayoutItemLegend(layout);layout.addLayoutItem(legend);legend.setTitle('Legenda');legend.setLinkedMap(mb);legend.setAutoUpdateModel(False);lr=legend.model().rootGroup();lr.clear();lr.addLayer(points);lr.addLayer(layer);legend.setStyleFont(QgsLegendStyle.Title,QFont('Noto Sans',10,QFont.Bold));legend.setStyleFont(QgsLegendStyle.SymbolLabel,QFont('Noto Sans',8));legend.attemptMove(QgsLayoutPoint(151,148))
scale=QgsLayoutItemScaleBar(layout);layout.addLayoutItem(scale);scale.setStyle('Single Box');scale.setLinkedMap(ma);scale.applyDefaultSize();scale.setUnits(Qgis.DistanceUnit.Meters);scale.setUnitsPerSegment(250);scale.setNumberOfSegments(2);scale.setNumberOfSegmentsLeft(0);scale.setUnitLabel('m');scale.setFont(QFont('Noto Sans',7));scale.attemptMove(QgsLayoutPoint(10,149))
ar=QgsLayoutItemPicture(layout);layout.addLayoutItem(ar);ar.attemptMove(QgsLayoutPoint(123,148));ar.attemptResize(QgsLayoutSize(10,15));ar.setPicturePath(str(r/'NorthArrow.svg'));ar.setLinkedMap(ma);label('U',126,146,5,5,8,True)
for i,name,*_ in rows:label(f'{i}. {name}',10+(0 if i%2 else 65),166+((i-1)//2)*7,64,6,9)
label('UTM zona 49S • WGS 84 • skala kedua panel sama',10,181,275,6,8)
label('Sumber titik: Wikidata (Gereja Blenduk, Marba, Tawang) dan tabel penelitian Undip (Museum). Identitas diverifikasi sumber publik.',10,187,275,6,7)
label('DSM: Copernicus WorldDEM-30; nilai lokal adalah tinggi permukaan (m), bukan tinggi bangunan atau survei lapangan.  QGIS 3.40.6.',10,193,275,6,7)
label('produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.',10,200,275,6,6)
project.layoutManager().addLayout(layout);project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(mb.extent(),utm));assert project.write(str(r/'Kota-Lama.qgz'));assert layout.saveAsTemplate(str(r/'Kota-Lama-Layout.qpt'),QgsReadWriteContext())
ex=QgsLayoutExporter(layout);im=QgsLayoutExporter.ImageExportSettings();im.dpi=300;assert ex.exportToImage(str(r/'Kota-Lama-Layout.png'),im)==QgsLayoutExporter.Success
pe=QgsLayoutExporter.PdfExportSettings();pe.dpi=300;assert ex.exportToPdf(str(r/'Kota-Lama-Layout.pdf'),pe)==QgsLayoutExporter.Success
with (r/'DSM-summary.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['n_valid_pixels','min_m','max_m','mean_m','resolution_m']);w.writerow([len(valid),float(valid.min()),float(valid.max()),float(valid.mean()),30])
print('4 selected points, DSM valid cells',len(valid),'minmax',float(valid.min()),float(valid.max()))
sys.stdout.flush();os._exit(0)
