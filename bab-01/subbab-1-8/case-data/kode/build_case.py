"""Reproducible actual source-based sample for 1.8. Run with QGIS Python 3.40+."""
import os,sys,csv,json,math
from pathlib import Path
from itertools import combinations
from osgeo import gdal
from qgis.core import *
from qgis.PyQt.QtCore import QVariant, Qt
from qgis.PyQt.QtGui import QColor,QFont
root=Path(__file__).resolve().parent
app=QgsApplication([],False); app.initQgis()
project=QgsProject.instance(); project.clear(); project.setFilePathStorage(Qgis.FilePathType.Relative)
wgs=QgsCoordinateReferenceSystem('EPSG:4326'); utm=QgsCoordinateReferenceSystem('EPSG:32749')
project.setCrs(utm); project.setEllipsoid('WGS84')
source='https://whc.unesco.org/en/list/592/maps/'
def dms(h,m,s,sign=1):return sign*(h+m/60+s/3600)
rows=[('592-001','Candi Borobudur',dms(110,12,13.9),dms(7,36,28.001,-1),25.38,62.57),
      ('592-002','Candi Mendut',dms(110,13,48.4),dms(7,36,17.5,-1),0.11,1.67),
      ('592-003','Candi Pawon',dms(110,13,10.6),dms(7,36,21.899,-1),0.02,0.07)]
with (root/'UNESCO-points.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['whc_id','nama','longitude_wgs84','latitude_wgs84','property_ha','buffer_ha','source'])
 for r in rows:w.writerow([*r,source])
points=QgsVectorLayer('Point?crs=epsg:4326','Komponen warisan dunia','memory');prov=points.dataProvider()
prov.addAttributes([QgsField('whc_id',QVariant.String),QgsField('nama',QVariant.String),QgsField('property_ha',QVariant.Double),QgsField('buffer_ha',QVariant.Double)]);points.updateFields()
for ident,name,x,y,area,buf in rows:
 ft=QgsFeature(points.fields());ft.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x,y)));ft.setAttributes([ident,name,area,buf]);prov.addFeatures([ft])
points.updateExtents()
dist=QgsDistanceArea();dist.setSourceCrs(wgs,project.transformContext());dist.setEllipsoid('WGS84')
lines=QgsVectorLayer('LineString?crs=epsg:4326','Jarak geodesik antarkomponen','memory');lp=lines.dataProvider()
lp.addAttributes([QgsField('from_name',QVariant.String),QgsField('to_name',QVariant.String),QgsField('distance_km',QVariant.Double)]);lines.updateFields()
result=[]
for a,b in combinations(rows,2):
 xy1=QgsPointXY(a[2],a[3]);xy2=QgsPointXY(b[2],b[3]);km=dist.measureLine(xy1,xy2)/1000
 ft=QgsFeature(lines.fields());ft.setGeometry(QgsGeometry.fromPolylineXY([xy1,xy2]));ft.setAttributes([a[1],b[1],km]);lp.addFeatures([ft]);result.append((a[1],b[1],km))
lines.updateExtents()
with (root/'Jarak-geodesik.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['dari','ke','jarak_geodesik_km','metode'])
 for a,b,k in result:w.writerow([a,b,f'{k:.6f}','QgsDistanceArea WGS84 ellipsoid; bukan rute jalan'])
ne=QgsVectorLayer(str(root/'natural-earth/ne_110m_admin_0_countries.shp'),'Natural Earth','ogr'); assert ne.isValid()
ne.setSubsetString('"ADMIN" = \'Indonesia\'')
assert ne.featureCount()>0
# Write all layers as a portable GeoPackage.
gpkg=root/'Borobudur.gpkg'
if gpkg.exists():gpkg.unlink()
def save(layer,name):
 opt=QgsVectorFileWriter.SaveVectorOptions();opt.driverName='GPKG';opt.layerName=name
 if gpkg.exists():opt.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteLayer
 status=QgsVectorFileWriter.writeAsVectorFormatV3(layer,str(gpkg),project.transformContext(),opt)
 assert status[0]==QgsVectorFileWriter.NoError,status
 result=QgsVectorLayer(str(gpkg)+'|layername='+name,layer.name(),'ogr');assert result.isValid()
 return result
points=save(points,'komponen_unesco'); lines=save(lines,'jarak_geodesik'); ne=save(ne,'indonesia_locator')
points.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':'196,89,45,255','outline_color':'255,255,255,255','outline_width':'0.55','size':'4.4'}))
lines.renderer().setSymbol(QgsLineSymbol.createSimple({'line_color':'42,111,99,255','line_style':'dash','line_width':'0.63'}))
ne.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'201,220,204,255','outline_color':'79,120,97,255','outline_width':'0.23'}))
fmt=QgsTextFormat();fmt.setFont(QFont('Noto Sans',11,QFont.Bold));fmt.setSize(11);fmt.setColor(QColor('#1e3530'))
buf=QgsTextBufferSettings();buf.setEnabled(True);buf.setSize(0.9);buf.setColor(QColor('#fffdf6'));fmt.setBuffer(buf)
label=QgsPalLayerSettings();label.fieldName='nama';label.setFormat(fmt);label.placement=Qgis.LabelPlacement.AroundPoint;label.dist=2.5
points.setLabeling(QgsVectorLayerSimpleLabeling(label));points.setLabelsEnabled(True)
locator=QgsVectorLayer('Point?crs=epsg:4326','Lokasi Borobudur','memory')
ft=QgsFeature();ft.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(rows[0][2],rows[0][3])));locator.dataProvider().addFeatures([ft]);locator.updateExtents()
locator=save(locator,'titik_locator')
locator.renderer().setSymbol(QgsMarkerSymbol.createSimple({'name':'circle','color':'196,89,45,255','outline_color':'255,255,255,255','outline_width':'0.3','size':'2.5'}))
project.addMapLayers([ne,locator,lines,points])
ct_dem=QgsCoordinateTransform(wgs,utm,project)
xyz=[ct_dem.transform(QgsPointXY(r[2],r[3])) for r in rows]
minx,maxx=min(v.x() for v in xyz),max(v.x() for v in xyz);miny,maxy=min(v.y() for v in xyz),max(v.y() for v in xyz)
cx_dem=(minx+maxx)/2;cy_dem=(miny+maxy)/2
dem_source=root/'Copernicus_GLO30_S08_E110.tif'
dem_clip=root/'Borobudur-DSM30m.tif'; shade=root/'Borobudur-Hillshade.tif'
if dem_source.exists():
    gdal.UseExceptions()
    dst=gdal.Warp(str(dem_clip),str(dem_source),dstSRS='EPSG:32749',outputBounds=[cx_dem-2900,cy_dem-2600,cx_dem+2900,cy_dem+2600],xRes=30,yRes=30,resampleAlg='bilinear',dstNodata=-9999,creationOptions=['COMPRESS=DEFLATE','TILED=YES']);dst=None
    dst=gdal.DEMProcessing(str(shade),str(dem_clip),'hillshade',azimuth=315,altitude=45,computeEdges=True,creationOptions=['COMPRESS=DEFLATE']);dst=None
hill=QgsRasterLayer(str(shade),'Relief permukaan (DSM 30 m)');assert hill.isValid()
hill.renderer().setOpacity(0.65);project.addMapLayer(hill);project.layerTreeRoot().findLayer(hill.id()).setItemVisibilityChecked(True)
layout=QgsPrintLayout(project);layout.initializeDefaults();layout.setName('Peta Komponen Situs Borobudur')
layout.pageCollection().pages()[0].setPageSize('A4',QgsLayoutItemPage.Landscape)
def labelbox(text,x,y,w,h,size=11,bold=False,color='#173831'):
 item=QgsLayoutItemLabel(layout);item.setText(text);item.setFont(QFont('Noto Sans',size,QFont.Bold if bold else QFont.Normal));item.setFontColor(QColor(color));item.setMargin(0);layout.addLayoutItem(item);item.attemptMove(QgsLayoutPoint(x,y));item.attemptResize(QgsLayoutSize(w,h));return item
labelbox('Peta komponen Situs Warisan Dunia Borobudur',10,8,275,11,19,True)
labelbox('Magelang, Jawa Tengah, Indonesia  |  Studi kasus 1.8',10,20,265,8,11,False,'#52685b')
main=QgsLayoutItemMap(layout);layout.addLayoutItem(main);main.attemptMove(QgsLayoutPoint(22,34));main.attemptResize(QgsLayoutSize(169,147));main.setCrs(utm);main.setLayers([points,lines,hill]);main.setKeepLayerSet(True)
ct=QgsCoordinateTransform(wgs,utm,project);coords=[ct.transform(QgsPointXY(r[2],r[3])) for r in rows]
cx=(min(x.x() for x in coords)+max(x.x() for x in coords))/2; cy=(min(x.y() for x in coords)+max(x.y() for x in coords))/2
main.zoomToExtent(QgsRectangle(cx-2100,cy-1705,cx+2100,cy+1705));main.setBackgroundColor(QColor('#f7faf4'));main.setBackgroundEnabled(True);main.setFrameEnabled(True);main.setFrameStrokeColor(QColor('#577467'))
grid=main.grid();grid.setEnabled(True);grid.setIntervalX(1000);grid.setIntervalY(1000);grid.setStyle(QgsLayoutItemMapGrid.Solid);grid.setLineSymbol(QgsLineSymbol.createSimple({'line_color':'195,210,198,150','line_width':'0.2'}))
grid.setAnnotationEnabled(True);grid.setAnnotationFont(QFont('Noto Sans',7));grid.setAnnotationPrecision(0)
# label around main margin; omit annotations on top and right
for side in [QgsLayoutItemMapGrid.Top,QgsLayoutItemMapGrid.Right]:grid.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll,side)
# legend linked to main map, only visible map layers
legend=QgsLayoutItemLegend(layout);layout.addLayoutItem(legend);legend.setTitle('Legenda');legend.setLinkedMap(main);legend.setAutoUpdateModel(False);lr=legend.model().rootGroup();lr.clear();lr.addLayer(points);lr.addLayer(lines);legend.setStyleFont(QgsLegendStyle.Title,QFont('Noto Sans',11,QFont.Bold));legend.setStyleFont(QgsLegendStyle.SymbolLabel,QFont('Noto Sans',9));legend.attemptMove(QgsLayoutPoint(201,34))
inset=QgsLayoutItemMap(layout);layout.addLayoutItem(inset);inset.attemptMove(QgsLayoutPoint(201,75));inset.attemptResize(QgsLayoutSize(86,34));inset.setCrs(wgs);inset.setLayers([locator,ne]);inset.setKeepLayerSet(True);inset.zoomToExtent(QgsRectangle(94,-13,143,9));inset.setBackgroundColor(QColor('#e5f1f4'));inset.setFrameEnabled(True)
labelbox('Latar: relief permukaan DSM 30 m',201,59,85,6,8,False,'#516a60')
labelbox('Lokasi di Indonesia',201,66,85,7,10,True)
scale=QgsLayoutItemScaleBar(layout);layout.addLayoutItem(scale);scale.setStyle('Single Box');scale.setLinkedMap(main);scale.applyDefaultSize();scale.setUnits(Qgis.DistanceUnit.Kilometers);scale.setUnitsPerSegment(0.5);scale.setNumberOfSegments(2);scale.setNumberOfSegmentsLeft(0);scale.setUnitLabel('km');scale.setFont(QFont('Noto Sans',8));scale.attemptMove(QgsLayoutPoint(201,117))
arrow=QgsLayoutItemPicture(layout);layout.addLayoutItem(arrow);arrow.attemptMove(QgsLayoutPoint(270,114));arrow.attemptResize(QgsLayoutSize(14,22));arrow.setPicturePath(str(root/'NorthArrow.svg'));arrow.setLinkedMap(main)
labelbox('U',275,110,8,6,9,True)
labelbox('Jarak geodesik (garis lurus)',201,140,85,7,11,True)
for idx,(a,b,k) in enumerate(result):
 labelbox(f'{a.replace("Candi ","")} — {b.replace("Candi ","")}: {k:.2f} km',201,150+idx*8,85,7,9)
labelbox('UTM zona 49S • WGS 84 (EPSG:32749)',10,185,180,6,8)
labelbox('Sumber: UNESCO WHC (komponen 592); Natural Earth (inset); relief Copernicus WorldDEM-30. QGIS 3.40.6.',10,191,277,6,8)
labelbox('produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.',10,197,277,6,6)
labelbox('Garis menunjukkan jarak geodesik, bukan rute perjalanan; tanpa batas properti dan jaringan jalan.',10,203,277,6,7,False,'#4c6760')
project.layoutManager().addLayout(layout);project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(main.extent(),utm));project.setTitle('Borobudur — tiga komponen UNESCO')
assert project.write(str(root/'Borobudur.qgz'))
context=QgsReadWriteContext();assert layout.saveAsTemplate(str(root/'Borobudur-Layout.qpt'),context)
export=QgsLayoutExporter(layout);img=QgsLayoutExporter.ImageExportSettings();img.dpi=300;assert export.exportToImage(str(root/'Borobudur-Layout.png'),img)==QgsLayoutExporter.Success
pdf=QgsLayoutExporter.PdfExportSettings();pdf.dpi=300;assert export.exportToPdf(str(root/'Borobudur-Layout.pdf'),pdf)==QgsLayoutExporter.Success
print('GEODESIC',result,'layers',[(l.name(),l.featureCount()) for l in [points,lines,ne]])
print('QGIS',Qgis.QGIS_VERSION,'project',project.fileName())
sys.stdout.flush();project.clear();os._exit(0)
