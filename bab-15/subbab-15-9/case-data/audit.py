"""Read-only audit of the Denpasar 14.8 dashboard. Usage: /usr/bin/python3 audit.py <dashboard-folder> <output-json>"""
import json,hashlib,csv,sys,zipfile,math,re,subprocess
from collections import Counter
from pathlib import Path
import numpy as np
from osgeo import gdal,ogr,osr
gdal.UseExceptions();ogr.UseExceptions()
base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]); data=base/'data'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files={str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file() and (p.suffix in ['.js','.json','.html','.css','.csv','.zip','.gpkg','.tif','.py','.md'])}
D=json.loads((data/'dashboard-data.js').read_text().split('=',1)[1].strip().rstrip(';'))
csvrows={int(r['No']):r for r in csv.DictReader((data/'DTW-53-titik.csv').open())}
def source_zip(name):
 z=zipfile.ZipFile(data/name);assert z.testzip() is None;shp=next(x for x in z.namelist() if x.endswith('.shp'));return ogr.Open('/vsizip/'+str(data/name)+'/'+shp)
sp=source_zip('DTW-Denpasar.zip');sl=sp.GetLayer();sb=source_zip('Batas-Denpasar.zip');bl=sb.GetLayer()
pc=sl.GetSpatialRef();bc=bl.GetSpatialRef();pc.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);bc.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);tr=osr.CoordinateTransformation(pc,bc)
district={}
for f in bl:
 k=f['Kecamatan'];g=f.GetGeometryRef().Clone();g.FlattenTo2D();g=g.MakeValid();district[k]=district[k].Union(g) if k in district else g
city=None
for g in district.values():city=g.Clone() if city is None else city.Union(g)
city=city.MakeValid().Buffer(0)
pcount=Counter();external=[];xy=[];errors=[];coords=[];fields=[f.GetName() for f in sl.schema]
js={p['id']:p for p in D['points']}
for f in sl:
 i=int(f['No']);g=f.GetGeometryRef().Clone();lng,lat=g.GetX(),g.GetY();g.Transform(tr);x,y=g.GetX(),g.GetY()
 p=js[i]; r=csvrows[i]; inside=bool(city.Intersects(g)); ds=[k for k,poly in district.items() if poly.Intersects(g)]
 if len(ds)==1:pcount[ds[0]]+=1
 if inside:xy.append((x,y))
 else:external.append({'id':i,'name':f['DTW'],'distance_to_boundary_m':city.Distance(g),'source_lonlat':[lng,lat]})
 if not (p['name']==f['DTW']==r['nama'] and p['address']==f['Alamat']==r['alamat'] and abs(p['lat']-lat)<1e-10 and abs(p['lng']-lng)<1e-10 and abs(float(r['latitude'])-lat)<1e-10 and abs(float(r['longitude'])-lng)<1e-10 and math.hypot(p['x']-x,p['y']-y)<.001 and p['inside']==inside==bool(int(r['inside_city'])) and (not inside or p['district']==ds[0]==r['kecamatan_overlay'])):errors.append(i)
 coords.append((round(x,3),round(y,3)))
assert len(errors)==0 and len(js)==len(csvrows)==sl.GetFeatureCount()==53
assert len(set(coords))==53 and pcount==D['summary']['district_counts']
raster=gdal.Open(str(data/'Denpasar-KDE.tif'));a=raster.ReadAsArray();gt=raster.GetGeoTransform();nd=raster.GetRasterBand(1).GetNoDataValue();valid=a!=nd
X,Y=np.meshgrid(gt[0]+(np.arange(a.shape[1])+.5)*gt[1],gt[3]+(np.arange(a.shape[0])+.5)*gt[5])
def density(h):
 z=np.zeros_like(X,dtype=float)
 for x,y in xy:z+=np.exp(-((X-x)**2+(Y-y)**2)/(2*h*h))*1e6/(2*np.pi*h*h)
 im=np.unravel_index(np.nanargmax(np.where(valid,z,np.nan)),z.shape)
 return z,{'bandwidth_m':h,'peak_dtw_km2':float(z[im]),'peak_easting':float(X[im]),'peak_northing':float(Y[im]),'integral_inside_mask':float(z[valid].sum()*abs(gt[1]*gt[5])/1e6)}
z,s1=density(1000);sensitivity=[density(h)[1] for h in (500,1000,2000)]
delta=float(np.max(np.abs(a[valid]-z[valid])))
# independently recalc mask rasterization from union of 46 source polygons
mem=ogr.GetDriverByName('Memory').CreateDataSource('');l=mem.CreateLayer('city',bc,ogr.wkbUnknown);f=ogr.Feature(l.GetLayerDefn());f.SetGeometry(city);l.CreateFeature(f)
mask=gdal.GetDriverByName('MEM').Create('',a.shape[1],a.shape[0],1,gdal.GDT_Byte);mask.SetGeoTransform(gt);mask.SetProjection(raster.GetProjection());gdal.RasterizeLayer(mask,[1],l,burn_values=[1]);m=mask.ReadAsArray()==1
mask_mismatch=int(np.sum(m!=valid)); key={(round(gt[0]+i*gt[1]),round(gt[3]+j*gt[5])):float(a[j,i]) for j,i in zip(*np.where(valid))}
js_delta=max(abs(float(v)-key[(round(x),round(y))]) for x,y,v in D['cells'])
assert len(key)==len(D['cells'])==2019 and delta<1e-6 and js_delta<1e-6 and mask_mismatch==0
# independent display extent check, data/metadata, and static checks
js_src=(base/'dashboard.js').read_text(); html=(base/'index.html').read_text(); css=(base/'style.css').read_text()
syntax=subprocess.run(['node','--check',str(base/'dashboard.js')],capture_output=True,text=True)
checks={'identical_source_csv_js':len(errors)==0,'record_mismatch_ids':errors,'source_count':len(coords),'unique_mm':len(set(coords)),'inside_count':len(xy),'outside':external,'district_counts':dict(pcount),'source_dtw_fields':fields,'source_boundary_count':bl.GetFeatureCount(),'city_area_km2':city.GetArea()/1e6,'kde_valid_cells':len(key),'kde_max_abs_error_recalc':delta,'js_max_abs_error_vs_raster':js_delta,'mask_mismatch_pixels':mask_mismatch,'bandwidth_sensitivity':sensitivity,'kde_grid_m':gt[1],'all_points_initial_extent':all(298000<=p['x']<=298000+550*24 and 9050500-800*24<=p['y']<=9050500 for p in D['points']),'js_syntax_exit':syntax.returncode,'local_script_refs':re.findall(r'<script[^>]+src="([^"]+)"',html),'network_api_tokens':re.findall(r'\b(?:fetch|XMLHttpRequest|WebSocket|sendBeacon)\b',js_src),'storage_tokens':re.findall(r'\b(?:localStorage|sessionStorage|cookie)\b',js_src),'unsafe_html_eval_tokens':re.findall(r'\b(?:innerHTML|eval)\b',js_src),'html_lang_id':bool(re.search(r'<html lang="id"',html)),'aria_live_present':bool(re.search(r'aria-live|role="status"',html+js_src)),'keyboard_svg_handler':"addEventListener('keydown'" in js_src,'visible_focus_css':':focus-visible' in css,'parent_browser_test':'Reported by parent separately, not independently rerun here; local QA.json still says pending browser.','dashboard_qa_file':json.loads((base/'QA.json').read_text())}
out.write_text(json.dumps({'checks':checks,'sha256':files},indent=2,ensure_ascii=False)); print(json.dumps(checks,indent=2,ensure_ascii=False))
