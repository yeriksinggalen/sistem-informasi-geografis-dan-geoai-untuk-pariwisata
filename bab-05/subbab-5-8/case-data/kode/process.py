from pathlib import Path
from osgeo import gdal,osr
import numpy as np,csv,json
r=Path(__file__).parent;gdal.UseExceptions();src=osr.SpatialReference();src.ImportFromEPSG(4326);src.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);dst=osr.SpatialReference();dst.ImportFromEPSG(32750);dst.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);t=osr.CoordinateTransformation(src,dst)
pts=[t.TransformPoint(x,y) for x in [116.27,116.37] for y in [-8.90,-8.82]]
bounds=[int(np.floor(min(p[0] for p in pts)/30)*30),int(np.floor(min(p[1] for p in pts)/30)*30),int(np.ceil(max(p[0] for p in pts)/30)*30),int(np.ceil(max(p[1] for p in pts)/30)*30)]
dem=r/'Mandalika-DSM30m.tif';lc=r/'Mandalika-LandCover30m.tif';slope=r/'Mandalika-Slope.tif'
def warp(src,out,alg,nodata):
 x=gdal.Warp(str(out),str(src),dstSRS='EPSG:32750',outputBounds=bounds,xRes=30,yRes=30,resampleAlg=alg,dstNodata=nodata,creationOptions=['COMPRESS=DEFLATE','TILED=YES']);x=None
if (r/'Copernicus_GLO30_S09_E116.tif').exists():
 warp(r/'Copernicus_GLO30_S09_E116.tif',dem,'bilinear',-9999)
warp(r/'WorldCover2021-clip.tif',lc,'near',0)
x=gdal.DEMProcessing(str(slope),str(dem),'slope',slopeFormat='degree',computeEdges=True,creationOptions=['COMPRESS=DEFLATE']);x=None
ds=gdal.Open(str(lc));classes=ds.ReadAsArray();sd=gdal.Open(str(slope));sl=sd.ReadAsArray()
assert classes.shape==sl.shape
valid=(classes!=0)&(classes!=80)&np.isfinite(sl)&(sl>=0)&(sl<=90)
bins=np.zeros(sl.shape,dtype=np.uint8);bins[valid&(sl<=5)]=1;bins[valid&(sl>5)&(sl<=15)]=2;bins[valid&(sl>15)]=3
out=gdal.GetDriverByName('GTiff').Create(str(r/'Mandalika-SlopeClasses.tif'),ds.RasterXSize,ds.RasterYSize,1,gdal.GDT_Byte,['COMPRESS=DEFLATE']);out.SetGeoTransform(ds.GetGeoTransform());out.SetProjection(ds.GetProjection());b=out.GetRasterBand(1);b.WriteArray(bins);b.SetNoDataValue(0);out=None
names={10:'Tutupan pohon',20:'Semak',30:'Padang rumput',40:'Lahan pertanian',50:'Terbangun',60:'Gundul/jarang vegetasi',70:'Salju/es',80:'Perairan',90:'Lahan basah herba',95:'Mangrove',100:'Lumut/lichen'}
with (r/'Tabulasi-silang.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['class_code','kelas_tutupan_2021','slope_0_5_ha','slope_5_15_ha','slope_gt15_ha','total_valid_land_ha'])
 for n in sorted(np.unique(classes[valid])):
  counts=[int(np.count_nonzero((classes==n)&(bins==k)))*.09 for k in [1,2,3]]
  w.writerow([int(n),names.get(int(n),'Lainnya'),*map(lambda a:round(a,2),counts),round(sum(counts),2)])
summ={'roi_wgs84':[116.27,-8.90,116.37,-8.82],'utm_bounds':bounds,'landcover_year':2021,'grid_m':30,'valid_land_pixels':int(valid.sum()),'valid_land_ha':float(valid.sum()*.09),'classes':{str(k):{'pixels':int(np.count_nonzero(bins==k)),'pct':float(100*np.count_nonzero(bins==k)/valid.sum())} for k in [1,2,3]},'landcover_codes':list(map(int,np.unique(classes))),'criteria':'Exploratory slope groups only; not official suitability thresholds. No legal zoning, hazard, accessibility or tenure assessment.'}
(r/'Ringkasan.json').write_text(json.dumps(summ,indent=2));print(summ)
