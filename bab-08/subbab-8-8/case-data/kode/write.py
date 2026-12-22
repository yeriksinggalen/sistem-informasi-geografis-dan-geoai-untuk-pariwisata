from pathlib import Path
import numpy as np
from osgeo import gdal
r=Path(__file__).resolve().parent;out=r/'hasil';src=gdal.Open(str(out/'Referensi-kelompok.tif'));gt=src.GetGeoTransform();prj=src.GetProjection();z=np.load(out/'predictions.npz')
for n,k in [('Prediksi-RF','pred'),('Pembagian-spasial','split'),('Agreement-holdout','testerror')]:
 a=z[k];h,w=a.shape;d=gdal.GetDriverByName('GTiff').Create(str(out/(n+'.tif')),w,h,1,gdal.GDT_Byte,options=['COMPRESS=DEFLATE','TILED=YES']);d.SetGeoTransform(gt);d.SetProjection(prj);b=d.GetRasterBand(1);b.SetNoDataValue(0);b.WriteArray(a);d=None
