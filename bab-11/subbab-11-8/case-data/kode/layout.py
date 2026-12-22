from qgis.core import *
from qgis.PyQt.QtGui import QColor,QFont
from pathlib import Path
import os,sys,csv
P=Path(__file__).parent;Q=P/'native'; q=QgsApplication([],False);q.initQgis();p=QgsProject.instance();p.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'))
l=QgsPrintLayout(p);l.initializeDefaults();l.setName('GeoAI 11.8 - Public educational route');l.pageCollection().pages()[0].setPageSize('A4',QgsLayoutItemPage.Landscape)
def label(txt,x,y,w,h,sz=10,b=False):
 z=QgsLayoutItemLabel(l);z.setText(txt);f=QFont('Arial',sz);f.setBold(b);z.setFont(f);z.setFontColor(QColor('#172d3b'));l.addLayoutItem(z);z.attemptMove(QgsLayoutPoint(x,y));z.attemptResize(QgsLayoutSize(w,h));return z
label('Konektivitas pejalan kaki dari stasiun menuju museum heritage',8,5,281,12,18,True)
label('Dua rute edukatif independen | Jakarta dan Semarang, Indonesia',8,18,281,8,11)
summary={r['city'].lower():r for r in csv.DictReader(open(P/'Ringkasan.csv'))}
for i,(city,epsg,title) in enumerate([('jakarta',32748,'Jakarta Kota – Museum Wayang'),('semarang',32749,'Semarang Tawang – Museum Kota Lama')]):
 dist=(f"{float(summary[city]['modeled_network_km']):.3f} km | {float(summary[city]['modeled_time_s'])/60:.1f} menit model").replace('.',',')
 x=8+i*143; label(title,x,28,137,8,11,True);layers=[]
 for typ,color,width in [('network','#b6c1c8','0.18'),('route','#bf4435','1.0'),('markers','#155e63','3.2')]:
  v=QgsVectorLayer(str(Q/f'{city}-{typ}.geojson'),f'{city} {typ}','ogr');assert v.isValid();
  if typ=='markers':
   v.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':color,'outline_color':'white','outline_width':'0.4','size':width}));s=QgsPalLayerSettings();s.fieldName='label';t=QgsTextFormat();t.setFont(QFont('Arial',10));t.setSize(10);buf=QgsTextBufferSettings();buf.setEnabled(True);buf.setSize(1);buf.setColor(QColor('white'));t.setBuffer(buf);s.setFormat(t);v.setLabeling(QgsVectorLayerSimpleLabeling(s));v.setLabelsEnabled(True);points=v
  else:v.renderer().setSymbol(QgsLineSymbol.createSimple({'line_color':color,'line_width':width}));
  p.addMapLayer(v);layers.insert(0,v)
 crs=QgsCoordinateReferenceSystem(f'EPSG:{epsg}');m=QgsLayoutItemMap(l);l.addLayoutItem(m);m.attemptMove(QgsLayoutPoint(x,38));m.attemptResize(QgsLayoutSize(137,108));m.setCrs(crs);m.setLayers(layers);m.setKeepLayerSet(True);ex=QgsCoordinateTransform(points.crs(),crs,p).transformBoundingBox(points.extent());ex.scale(1.55);m.zoomToExtent(ex);m.setFrameEnabled(True)
 label('↑ U',x+124,40,10,7,10,True);sb=QgsLayoutItemScaleBar(l);sb.setStyle('Single Box');sb.setLinkedMap(m);sb.applyDefaultSize();sb.setUnits(QgsUnitTypes.DistanceMeters);sb.setUnitsPerSegment(100);sb.setNumberOfSegments(2);sb.setNumberOfSegmentsLeft(0);sb.setUnitLabel('m');l.addLayoutItem(sb);sb.attemptMove(QgsLayoutPoint(x+3,130))
 label(dist,x,149,137,8,12,True);label('A = stasiun; B = museum. Titik penanda bukan pintu masuk terverifikasi.',x,160,137,10,9)
label('Legenda: garis abu-abu = jaringan jalan OSM (konteks, bukan seluruhnya trotoar); merah = hasil rute Valhalla; titik hijau = penanda OSM.',8,173,281,8,9)
label('© OpenStreetMap contributors, ODbL 1.0 — https://www.openstreetmap.org/copyright | Valhalla / FOSSGIS, '+summary['jakarta']['retrieved_wib']+' WIB.',8,182,281,8,9)
label('Pengolahan penulis. Rute dan waktu merupakan model, bukan observasi lapangan, jaminan keamanan atau aksesibilitas fisik.',8,190,281,10,9)
p.layoutManager().addLayout(l);p.setFilePathStorage(Qgis.FilePathType.Relative);p.setFileName(str(Q/'GeoAI-Public-11.8.qgz'));assert p.write(); ex=QgsLayoutExporter(l);im=QgsLayoutExporter.ImageExportSettings();im.dpi=250;assert ex.exportToImage(str(P/'Peta.png'),im)==QgsLayoutExporter.Success; l.saveAsTemplate(str(Q/'Layout.qpt'),QgsReadWriteContext());print('QGIS',len(p.mapLayers()),flush=True);os._exit(0)
