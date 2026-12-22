from pathlib import Path
import gzip,json,collections,csv,re
from shapely.geometry import shape,box,mapping
from shapely.ops import transform
from pyproj import Transformer
p=Path(__file__).parent
bbox=(110.355,-7.805,110.375,-7.780);roi=box(*bbox)
proj=Transformer.from_crs(4326,32749,always_xy=True).transform
roim=transform(proj,roi)
rows=[];n=0;invalid=0
with gzip.open(p/'building-tile.csv.gz','rt') as f:
 for line in f:
  a=json.loads(line);n+=1;c=a.get('geometry',{}).get('coordinates',[])
  if not c:continue
  try:
   if a['geometry']['type']=='Polygon':x,y=c[0][0]
   elif a['geometry']['type']=='MultiPolygon':x,y=c[0][0][0]
   else:continue
   if not (bbox[0]-.002<=x<=bbox[2]+.002 and bbox[1]-.002<=y<=bbox[3]+.002):continue
   g=shape(a['geometry'])
   if not g.is_valid:invalid+=1;g=g.buffer(0)
   if g.is_empty or not roi.contains(g.centroid):continue
   pr=a['properties'];area=transform(proj,g).area
   if not (area>0):continue
   conf=pr.get('confidence');height=pr.get('height')
   cat='Luasan < 50 m²' if area<50 else '50–200 m²' if area<=200 else '> 200 m²'
   row={'id':len(rows)+1,'area_m2':round(area,2),'confidence':conf if isinstance(conf,(int,float)) and conf>=0 else None,'height_m':height if isinstance(height,(int,float)) and height>=0 else None,'kelas':cat}
   rows.append({'type':'Feature','properties':row,'geometry':mapping(g)})
  except Exception as e: raise
assert len(rows)>100
(p/'Building-Footprints.geojson').write_text(json.dumps({'type':'FeatureCollection','features':rows}))
(p/'ROI.geojson').write_text(json.dumps({'type':'FeatureCollection','features':[{'type':'Feature','properties':{'name':'Jendela analisis Malioboro (bukan batas administratif)'},'geometry':mapping(roi)}]}))
count=collections.Counter(x['properties']['kelas'] for x in rows);total=sum(x['properties']['area_m2'] for x in rows)
j={'source':'Microsoft Global ML Building Footprints','source_tile':json.loads((p/'tile-metadata.json').read_text()),'bbox':bbox,'tile_records':n,'selection':'centroid within rectangular ROI','projected_crs':'EPSG:32749','n_selected':len(rows),'n_conf_available':sum(x['properties']['confidence'] is not None for x in rows),'n_height_available':sum(x['properties']['height_m'] is not None for x in rows),'total_footprint_m2_unclipped':total,'roi_area_km2':roim.area/1e6,'counts_by_area_class':dict(count),'invalid_geometry_fixed_in_bbox':invalid,'limitations':'Existing Microsoft model output, not a newly trained model, not verified inventory, date of individual imagery unknown; footprint totals include whole polygons whose centroids fall inside ROI, not fraction of land area. Missing confidence/height values are not zero. No functional tourism facility classification.'}
(p/'Summary.json').write_text(json.dumps(j,indent=2))
with (p/'Summary.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Kelas luas tapak bangunan','Jumlah']);w.writerows(sorted(count.items()))
print(j)
