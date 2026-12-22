from pathlib import Path
from osgeo import ogr,gdal,osr
import numpy as np,csv,json,math
r=Path(__file__).parent;gdal.UseExceptions();ogr.UseExceptions()
pd=ogr.Open(str(next((r/'dtw').glob('*.shp'))));pl=pd.GetLayer();bd=ogr.Open(str(next((r/'batas').glob('*.shp'))));bl=bd.GetLayer();crs=bl.GetSpatialRef()
pcrs=pl.GetSpatialRef();pcrs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
ct=osr.CoordinateTransformation(pcrs,crs)
# merge polygons by kecamatan; original data has desa/kelurahan features.
districts={}
for f in bl:
 g=f.GetGeometryRef().Clone();g.FlattenTo2D();g=g.MakeValid();k=f['Kecamatan'];districts[k]=districts[k].Union(g) if k in districts else g
city=None
for g in districts.values():city=g.Clone() if city is None else city.Union(g)
city=city.MakeValid().Buffer(0)
gp=r/'Denpasar.gpkg';gp.unlink(missing_ok=True);driver=ogr.GetDriverByName('GPKG');out=driver.CreateDataSource(str(gp))
def field(l,n,t):l.CreateField(ogr.FieldDefn(n,t))
dl=out.CreateLayer('kecamatan',crs,ogr.wkbUnknown);field(dl,'nama',ogr.OFTString);field(dl,'luas_km2',ogr.OFTReal)
for k,g in districts.items():f=ogr.Feature(dl.GetLayerDefn());f.SetField('nama',k);f.SetField('luas_km2',g.GetArea()/1e6);f.SetGeometry(g);dl.CreateFeature(f)
cl=out.CreateLayer('kota',crs,ogr.wkbUnknown);field(cl,'nama',ogr.OFTString);f=ogr.Feature(cl.GetLayerDefn());f.SetField('nama','Kota Denpasar');f.SetGeometry(city);cl.CreateFeature(f)
pt=out.CreateLayer('dtw',crs,ogr.wkbPoint)
for n,t in [('no',ogr.OFTString),('nama',ogr.OFTString),('kecamatan',ogr.OFTString),('inside',ogr.OFTInteger)]:field(pt,n,t)
rows=[];coords=[];count={k:0 for k in districts};outside=[];unique=set()
for q in pl:
 geom=q.GetGeometryRef().Clone();geom.Transform(ct);x,y=geom.GetX(),geom.GetY();match=[k for k,g in districts.items() if g.Intersects(geom)]
 # boundary-touch ties flagged, no arbitrary assignment
 region=match[0] if len(match)==1 else 'Di luar/ambang batas' if len(match)!=1 else ''
 ok=city.Intersects(geom);unique.add((round(x,3),round(y,3)))
 if ok:coords.append((x,y))
 else:outside.append(q['DTW'])
 if len(match)==1:count[region]+=1
 f=ogr.Feature(pt.GetLayerDefn());f.SetField('no',q['No']);f.SetField('nama',q['DTW']);f.SetField('kecamatan',region);f.SetField('inside',int(ok));f.SetGeometry(geom);pt.CreateFeature(f)
 rows.append([q['No'],q['DTW'],q['Alamat'],q.GetGeometryRef().GetX(),q.GetGeometryRef().GetY(),region,int(ok)])
assert len(rows)==53
with (r/'DTW-53-titik.csv').open('w',newline='',encoding='utf-8') as f:w=csv.writer(f);w.writerow(['No','nama','alamat','longitude','latitude','kecamatan_overlay','inside_city']);w.writerows(rows)
with (r/'Ringkasan-kecamatan.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['kecamatan','luas_planar_km2','jumlah_dtw','dtw_per_km2'])
 for k,g in districts.items():a=g.GetArea()/1e6;w.writerow([k,round(a,4),count[k],round(count[k]/a,5)])
# Gaussian planar KDE, 250-m grid and h=1000m, source points inside union.
minx,maxx,miny,maxy=city.GetEnvelope();cell=250;h=1000
x0=math.floor(minx/cell)*cell;x1=math.ceil(maxx/cell)*cell;y0=math.floor(miny/cell)*cell;y1=math.ceil(maxy/cell)*cell
w=round((x1-x0)/cell);hgt=round((y1-y0)/cell)
x,y=np.meshgrid(x0+(np.arange(w)+.5)*cell,y1-(np.arange(hgt)+.5)*cell)
density=np.zeros((hgt,w),dtype=float)
for xx,yy in coords:density+=np.exp(-((x-xx)**2+(y-yy)**2)/(2*h*h))*1e6/(2*np.pi*h*h)
mask=gdal.GetDriverByName('MEM').Create('',w,hgt,1,gdal.GDT_Byte);mask.SetGeoTransform((x0,cell,0,y1,0,-cell));mask.SetProjection(crs.ExportToWkt());gdal.RasterizeLayer(mask,[1],cl,burn_values=[1]);v=mask.ReadAsArray()==1
density[~v]=-9999
rds=gdal.GetDriverByName('GTiff').Create(str(r/'Denpasar-KDE.tif'),w,hgt,1,gdal.GDT_Float32,['COMPRESS=DEFLATE']);rds.SetGeoTransform(mask.GetGeoTransform());rds.SetProjection(crs.ExportToWkt());rds.GetRasterBand(1).WriteArray(density.astype('float32'));rds.GetRasterBand(1).SetNoDataValue(-9999);rds=None
out=None
stats={'n_source':len(rows),'n_unique_coordinate_rounded_mm':len(unique),'n_inside':len(coords),'outside':outside,'district_counts':count,'bandwidth_m':h,'cell_m':cell,'max_density_points_per_km2':float(density[v].max()),'city_area_planar_km2':city.GetArea()/1e6,'notes':'No boundary correction. Boundary mask used for display; Gaussian bandwidth explanatory, not statistically optimized. Site concentration not attendance, spending, capacity or visitor flow.'}
(r/'Ringkasan.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False));print(stats)
