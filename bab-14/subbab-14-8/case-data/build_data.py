"""Build dashboard data from the verified 6.8 native QGIS exports (no new modeling)."""
from osgeo import ogr, gdal
import pathlib,sys,csv,json,shutil
src=pathlib.Path(sys.argv[1]);out=pathlib.Path(__file__).parent/'data'
out.mkdir(exist_ok=True)
d=ogr.Open(str(src/'Denpasar.gpkg'))
bounds=[]
for l in d:
 if l.GetName()!='kecamatan':continue
 for f in l:
  g=f.GetGeometryRef();bounds.append({'name':f['nama'],'area':f['luas_km2'],'geometry':json.loads(g.ExportToJson())})
rows=list(csv.DictReader(open(src/'DTW-53-titik.csv')))
points=[]
l=d.GetLayerByName('dtw')
for f in l:
 geo=f.GetGeometryRef();r=next(x for x in rows if int(x['No'])==int(f['no']))
 points.append({'id':int(f['no']),'name':r['nama'],'address':r['alamat'],'district':r['kecamatan_overlay'],'inside':r['inside_city']=='1','lng':float(r['longitude']),'lat':float(r['latitude']),'x':geo.GetX(),'y':geo.GetY()})
ras=gdal.Open(str(src/'Denpasar-KDE.tif'));a=ras.ReadAsArray();gt=ras.GetGeoTransform();nd=ras.GetRasterBand(1).GetNoDataValue();cells=[]
for y,row in enumerate(a):
 for x,v in enumerate(row):
  if float(v)!=nd:cells.append([gt[0]+x*gt[1],gt[3]+y*gt[5], round(float(v),6)])
summary=json.loads((src/'Ringkasan.json').read_text())
assert len(points)==53 and sum(p['inside'] for p in points)==52
assert {x:sum(p['inside'] and p['district']==x for p in points) for x in summary['district_counts']}==summary['district_counts']
content={'bounds':bounds,'points':points,'cells':cells,'summary':summary,'grid':250,'crs':'EPSG:32750'}
(out/'dashboard-data.js').write_text('window.DASHBOARD_DATA='+json.dumps(content,ensure_ascii=False,separators=(',',':'))+';\n')
for name in ['DTW-53-titik.csv','Ringkasan-kecamatan.csv','Ringkasan.json','DTW-Denpasar.zip','Batas-Denpasar.zip','Denpasar-KDE.tif','Denpasar.gpkg']:
 shutil.copy2(src/name,out/name)
shutil.copy2(src/'README.md',out/'Sumber-dan-metode-6.8.md')
