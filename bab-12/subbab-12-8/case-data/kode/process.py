from pathlib import Path
import json,csv,zipfile,hashlib
import numpy as np
from osgeo import gdal,ogr,osr
from scipy import ndimage
root=Path(__file__).resolve().parents[1]; data=root/'Data';out=root/'Output'; gdal.UseExceptions()
# Deliberately rectangular study window, not legal KNP boundary.
bbox=[119.30,-8.88,119.87,-8.38]
src=gdal.Open(str(data/'WorldCover-source.tif'))
clip=gdal.Translate('/vsimem/clip.tif',src,projWin=[bbox[0],bbox[3],bbox[2],bbox[1]])
ds=gdal.Warp(str(data/'WorldCover-Komodo-10m.tif'),clip,dstSRS='EPSG:32750',xRes=10,yRes=10,targetAlignedPixels=True,resampleAlg='near',dstNodata=0,creationOptions=['COMPRESS=LZW','TILED=YES'])
a=ds.ReadAsArray(); geot=ds.GetGeoTransform();proj=ds.GetProjection(); ds=None
valid=(a!=0)&(a!=80)
labs,n=ndimage.label(valid,structure=np.ones((3,3),dtype=np.uint8)); sizes=np.bincount(labs.ravel());sizes[0]=0
srcs=osr.SpatialReference();srcs.ImportFromEPSG(4326);srcs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
dst=osr.SpatialReference();dst.ImportFromEPSG(32750);dst.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER); trans=osr.CoordinateTransformation(srcs,dst)
# Interior approximations derived from island locations, confirmed in WorldCover and checked by component size.
seeds={'Komodo':(119.45,-8.55),'Padar':(119.575,-8.654),'Rinca':(119.69,-8.70)}
classes={10:'Tutupan pohon',20:'Semak belukar',30:'Padang rumput',40:'Tanaman budidaya',50:'Terbangun',60:'Lahan terbuka/vegetasi jarang',70:'Salju/es',80:'Perairan permanen',90:'Lahan basah herba',95:'Mangrove',100:'Lumut/lichen'}
rows=[];summary={};islands=np.zeros_like(a,dtype=np.uint8);used=set()
for i,(name,(lon,lat)) in enumerate(seeds.items(),1):
 x,y,_=trans.TransformPoint(lon,lat); c=int((x-geot[0])/geot[1]);r=int((y-geot[3])/geot[5]);lab=int(labs[r,c])
 if lab==0:
  window=labs[r-70:r+71,c-70:c+71]; uniq=np.unique(window);lab=int(max(uniq,key=lambda j:sizes[j]))
 assert lab>0 and lab not in used;used.add(lab)
 m=labs==lab;islands[m]=i;vals,cnt=np.unique(a[m],return_counts=True);total=int(m.sum()); assert total>30000
 stats={int(v):int(k) for v,k in zip(vals,cnt)}
 for v,k in stats.items(): rows.append([name,v,classes[v],k,k/10000,100*k/total])
 summary[name]={'seed_lonlat':[lon,lat],'component_id':lab,'pixels':total,'area_km2':total/10000,'percent':{str(v):100*k/total for v,k in stats.items()}}
 print(name,total/10000,summary[name]['percent'])
# Derived ID raster; cell values not legal boundaries.
mask=gdal.GetDriverByName('GTiff').Create(str(data/'Komodo-3-Pulau-ID.tif'),a.shape[1],a.shape[0],1,gdal.GDT_Byte,options=['COMPRESS=LZW','TILED=YES']);mask.SetGeoTransform(geot);mask.SetProjection(proj);mask.GetRasterBand(1).WriteArray(islands);mask.GetRasterBand(1).SetNoDataValue(0);mask=None
with (out/'Tutupan-Lahan-Per-Pulau.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['Pulau','Kode WorldCover','Kelas','Piksel 10m','Luas km2','Persen daratan terklasifikasi']);w.writerows(rows)
# Extract solely Indonesia geometry from public-domain Natural Earth.
with zipfile.ZipFile(data/'NaturalEarth.zip') as zz:zz.extractall(data/'NaturalEarth')
shp=next((data/'NaturalEarth').glob('*.shp')); s=ogr.Open(str(shp));sl=s.GetLayer();sl.SetAttributeFilter("ADMIN = 'Indonesia'")
f=sl.GetNextFeature();assert f
gp=ogr.GetDriverByName('GPKG');gpp=data/'Komodo.gpkg'
if gpp.exists():gp.DeleteDataSource(str(gpp))
g=gp.CreateDataSource(str(gpp));ly=g.CreateLayer('Indonesia',srcs,ogr.wkbMultiPolygon);fo=ogr.Feature(ly.GetLayerDefn());fo.SetGeometry(f.GetGeometryRef().Clone());ly.CreateFeature(fo)
# Locator box for the map area, expanded in national inset for legibility.
ly=g.CreateLayer('Lokasi',srcs,ogr.wkbPoint);fo=ogr.Feature(ly.GetLayerDefn());pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint(119.585,-8.63);fo.SetGeometry(pt);ly.CreateFeature(fo)
g=None
metadata={'bbox_wgs84':bbox,'crs':'EPSG:32750','resolution_m':10,'source':'ESA WorldCover 10 m 2021 v200, tile S09E117','doi':'10.5281/zenodo.7254221','source_sha256':hashlib.sha256((data/'WorldCover-source.tif').read_bytes()).hexdigest(),'source_url':'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S09E117_Map.tif','method':'Nearest-neighbor resampling to UTM 50S 10 m, 8-neighbor land connected components (classes 0/80 excluded) seeded inside three named islands. This is map-derived approximation, not official area or administrative boundary.','islands':summary}
(out/'Ringkasan.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False));print('valid',np.unique(a,return_counts=True),'shape',a.shape)
