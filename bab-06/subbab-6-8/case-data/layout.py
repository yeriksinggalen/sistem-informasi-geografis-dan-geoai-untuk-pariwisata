from pathlib import Path
import json,sys,os
from qgis.core import *
from qgis.PyQt.QtGui import QColor,QFont
r=Path(__file__).parent;s=json.loads((r/'Ringkasan.json').read_text());app=QgsApplication([],False);app.initQgis();p=QgsProject.instance();p.setFilePathStorage(Qgis.FilePathType.Relative)
gp=str(r/'Denpasar.gpkg');d=QgsVectorLayer(gp+'|layername=kecamatan','Kecamatan','ogr');city=QgsVectorLayer(gp+'|layername=kota','Batas Kota Denpasar','ogr');pt=QgsVectorLayer(gp+'|layername=dtw','DTW resmi 2020','ogr');kde=QgsRasterLayer(str(r/'Denpasar-KDE.tif'),'KDE (titik/km²)','gdal')
assert all(x.isValid() for x in [d,city,pt,kde]);p.setCrs(city.crs())
d.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'240,246,239,255','outline_color':'125,157,143,255','outline_width':'0.35'}))
city.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'255,255,255,0','outline_color':'42,85,69,255','outline_width':'0.45'}))
cat=[]
for val,col,name in [(1,'#173f35','Di dalam batas (52)'),(0,'#d27736','Di luar batas (1)')]:
 sym=QgsMarkerSymbol.createSimple({'name':'circle','color':col,'outline_color':'#ffffff','outline_width':'0.4','size':'2.35'});cat.append(QgsRendererCategory(val,sym,name))
pt.setRenderer(QgsCategorizedSymbolRenderer('inside',cat))
tf=QgsTextFormat();tf.setFont(QFont('Noto Sans',8,QFont.Bold));tf.setSize(8);tf.setColor(QColor('#375e4b'));bf=QgsTextBufferSettings();bf.setEnabled(True);bf.setSize(.7);bf.setColor(QColor('#fff'));tf.setBuffer(bf)
ls=QgsPalLayerSettings();ls.fieldName='nama';ls.setFormat(tf);d.setLabeling(QgsVectorLayerSimpleLabeling(ls));d.setLabelsEnabled(True)
maxv=s['max_density_points_per_km2'];cs=QgsColorRampShader(0,maxv);cs.setColorRampItemList([QgsColorRampShader.ColorRampItem(x,QColor(c),f'{x:.2f}') for x,c in [(0,'#f5f7e8'),(maxv/3,'#d5e8b2'),(2*maxv/3,'#5ca383'),(maxv,'#154c43')]]);sh=QgsRasterShader(0,maxv);sh.setRasterShaderFunction(cs);rr=QgsSingleBandPseudoColorRenderer(kde.dataProvider(),1,sh);rr.setClassificationMin(0);rr.setClassificationMax(maxv);kde.setRenderer(rr)
p.addMapLayers([d,kde,city,pt]);l=QgsPrintLayout(p);l.initializeDefaults();l.setName('Konsentrasi DTW Denpasar');l.pageCollection().pages()[0].setPageSize('A4',QgsLayoutItemPage.Landscape)
def text(t,x,y,w,h,sz=10,b=False,c='#173831'):
 a=QgsLayoutItemLabel(l);a.setText(t);a.setFont(QFont('Noto Sans',sz,QFont.Bold if b else QFont.Normal));a.setFontColor(QColor(c));a.setMargin(0);l.addLayoutItem(a);a.attemptMove(QgsLayoutPoint(x,y));a.attemptResize(QgsLayoutSize(w,h));return a
text('Konsentrasi spasial daya tarik wisata di Denpasar, Bali',10,8,277,11,18,True)
text('Kota Denpasar, Bali, Indonesia | Studi kasus 6.8 | Data penetapan DTW 2020, batas RTRW 2022',10,20,277,8,10,False,'#526b5c')
text('A. Sebaran titik DTW resmi',10,31,86,8,10,True);text('B. Estimasi kepadatan kernel',101,31,86,8,10,True)
e=city.extent();e.scale(1.10)
def mp(x,ls):
 m=QgsLayoutItemMap(l);l.addLayoutItem(m);m.attemptMove(QgsLayoutPoint(x,40));m.attemptResize(QgsLayoutSize(86,136));m.setCrs(city.crs());m.setLayers(ls);m.setKeepLayerSet(True);m.zoomToExtent(e);m.setFrameEnabled(True);m.setBackgroundEnabled(True);m.setBackgroundColor(QColor('#eaf2f2'));return m
a=mp(10,[pt,city,d]);b=mp(101,[pt,city,kde])
legend=QgsLayoutItemLegend(l);l.addLayoutItem(legend);legend.setTitle('Legenda');legend.setLinkedMap(b);legend.setAutoUpdateModel(False);lr=legend.model().rootGroup();lr.clear();lr.addLayer(pt);lr.addLayer(kde);lr.addLayer(city);legend.setStyleFont(QgsLegendStyle.Title,QFont('Noto Sans',10,QFont.Bold));legend.setStyleFont(QgsLegendStyle.SymbolLabel,QFont('Noto Sans',8));legend.attemptMove(QgsLayoutPoint(197,43))
text('Jumlah DTW di dalam batas',197,117,88,7,11,True)
for i,(k,n) in enumerate(s['district_counts'].items()):text(f'{k}: {n} titik',197,126+i*7,88,7,9)
text('53 tercatat; 52 dalam batas\n1 di luar batas tidak masuk KDE.',197,157,88,12,9,True)
scale=QgsLayoutItemScaleBar(l);l.addLayoutItem(scale);scale.setStyle('Single Box');scale.setLinkedMap(a);scale.applyDefaultSize();scale.setUnits(Qgis.DistanceUnit.Kilometers);scale.setUnitsPerSegment(2);scale.setNumberOfSegments(2);scale.setNumberOfSegmentsLeft(0);scale.setUnitLabel('km');scale.setFont(QFont('Noto Sans',7));scale.attemptMove(QgsLayoutPoint(10,179))
arr=QgsLayoutItemPicture(l);l.addLayoutItem(arr);arr.attemptMove(QgsLayoutPoint(175,177));arr.attemptResize(QgsLayoutSize(8,10));arr.setPicturePath(str(r/'NorthArrow.svg'));arr.setLinkedMap(a)
text('KDE Gaussian: bandwidth 1 km, grid 250 m; tanpa koreksi tepi.',101,181,73,8,7)
text('Sumber: Dinas Pariwisata Kota Denpasar (DTW sesuai SK 2020); DPUPR Kota Denpasar (batas RTRW, 2022), Satu Data Denpasar.',10,193,277,6,8)
text('QGIS 3.40.6, Python/GDAL; WGS 84 UTM 50S. Kepadatan titik bukan jumlah kunjungan, kapasitas fasilitas, atau permintaan wisata.',10,200,277,6,7)
p.layoutManager().addLayout(l);p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(e,city.crs()));assert p.write(str(r/'Denpasar.qgz'));assert l.saveAsTemplate(str(r/'Denpasar-Layout.qpt'),QgsReadWriteContext())
x=QgsLayoutExporter(l);im=QgsLayoutExporter.ImageExportSettings();im.dpi=300;assert x.exportToImage(str(r/'Denpasar-Layout.png'),im)==QgsLayoutExporter.Success
pe=QgsLayoutExporter.PdfExportSettings();pe.dpi=300;assert x.exportToPdf(str(r/'Denpasar-Layout.pdf'),pe)==QgsLayoutExporter.Success
print('Denpasar project validated',pt.featureCount(),s['n_inside'],p.crs().authid());sys.stdout.flush();os._exit(0)
