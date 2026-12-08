from pathlib import Path
import sys,json,urllib.request,hashlib,time,csv,collections
ROOT=Path(__import__('os').environ.get('INTERCOMM_PROJECT_ROOT', str(Path(__file__).resolve().parents[2])));sys.path.insert(0,str(ROOT/'work/audit-deps'))
import osmium
OUT=ROOT/'outputs/audit_donnees_intercomm';RAW=OUT/'sources';CLEAN=OUT/'extraits'
url='https://download.geofabrik.de/africa/morocco-latest.osm.pbf';p=RAW/'morocco-latest.osm.pbf'
if not p.exists():
    with urllib.request.urlopen(url,timeout=90) as r,p.open('wb') as f:
        while True:
            b=r.read(1024*1024)
            if not b:break
            f.write(b)
    print('DOWNLOADED',p.stat().st_size,flush=True)
manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'));manifest.append(dict(url=url,file=p.name,bytes=p.stat().st_size,sha256=hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),retrieved_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())));(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
bbox=(-6.4,34.4,-3.4,36.0)
class Handler(osmium.SimpleHandler):
    def __init__(self):
        super().__init__();self.coords={};self.points=[];self.roads=[];self.rels=[];self.road_types=collections.Counter();self.partial=0
    def node(self,n):
        x=n.location.lon;y=n.location.lat
        if bbox[0]<=x<=bbox[2] and bbox[1]<=y<=bbox[3]:
            self.coords[n.id]=(x,y)
            t=dict(n.tags)
            if t.get('amenity') in ['hospital','clinic','doctors','school','college'] or 'healthcare' in t or t.get('place') in ['village','hamlet','town','city']:
                self.points.append(dict(osm_type='node',osm_id=n.id,longitude=x,latitude=y,tags=t))
    def way(self,w):
        t=dict(w.tags)
        if not ('highway' in t or t.get('amenity') in ['hospital','clinic','doctors','school','college'] or 'healthcare' in t):return
        coords=[self.coords[n.ref] for n in w.nodes if n.ref in self.coords]
        if not coords:return
        if 'highway' in t and len(coords)>1:
            partial=len(coords)!=len(w.nodes);self.partial+=partial;self.road_types[t['highway']]+=1
            self.roads.append({'type':'Feature','properties':{'osm_id':w.id,**t,'bbox_partial':partial},'geometry':{'type':'LineString','coordinates':coords}})
        if t.get('amenity') in ['hospital','clinic','doctors','school','college'] or 'healthcare' in t:
            self.points.append(dict(osm_type='way',osm_id=w.id,longitude=sum(c[0] for c in coords)/len(coords),latitude=sum(c[1] for c in coords)/len(coords),position_method='mean_of_vertices_not_entrance',tags=t))
    def relation(self,r):
        t=dict(r.tags)
        if t.get('boundary')=='administrative':self.rels.append(dict(osm_id=r.id,tags=t,members=len(r.members)))
h=Handler()
fp=osmium.FileProcessor(str(p)).with_locations().with_filter(osmium.filter.KeyFilter('amenity','healthcare','place','highway','boundary'))
for obj in fp:
    if obj.is_node():
        h.node(obj)
    elif obj.is_way():
        t=dict(obj.tags)
        if not ('highway' in t or t.get('amenity') in ['hospital','clinic','doctors','school','college'] or 'healthcare' in t):continue
        coords=[(n.lon,n.lat) for n in obj.nodes if n.location.valid()]
        inside=[bbox[0]<=x<=bbox[2] and bbox[1]<=y<=bbox[3] for x,y in coords]
        if not any(inside):continue
        if 'highway' in t and len(coords)>1:
            partial=not all(inside);h.partial+=partial;h.road_types[t['highway']]+=1
            h.roads.append({'type':'Feature','properties':{'osm_id':obj.id,**t,'bbox_partial':partial},'geometry':{'type':'LineString','coordinates':coords}})
        if t.get('amenity') in ['hospital','clinic','doctors','school','college'] or 'healthcare' in t:
            h.points.append(dict(osm_type='way',osm_id=obj.id,longitude=sum(c[0] for c in coords)/len(coords),latitude=sum(c[1] for c in coords)/len(coords),position_method='mean_of_vertices_not_entrance',tags=t))
    elif obj.is_relation():h.relation(obj)
print('PARSED',len(h.coords),len(h.points),len(h.roads),flush=True)
(CLEAN/'osm_routes_bbox.geojson').write_text(json.dumps({'type':'FeatureCollection','features':h.roads},ensure_ascii=False),encoding='utf-8')
(CLEAN/'osm_services_lieux_bbox.json').write_text(json.dumps(h.points,ensure_ascii=False,indent=2),encoding='utf-8')
(CLEAN/'osm_relations_administratives_maroc.json').write_text(json.dumps(h.rels,ensure_ascii=False,indent=2),encoding='utf-8')
with (CLEAN/'osm_services_lieux_bbox.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f);out.writerow(['osm_type','osm_id','name','name_ar','name_fr','amenity','healthcare','place','latitude','longitude','position_method'])
    for e in h.points:
        t=e['tags'];out.writerow([e['osm_type'],e['osm_id'],t.get('name'),t.get('name:ar'),t.get('name:fr'),t.get('amenity'),t.get('healthcare'),t.get('place'),e['latitude'],e['longitude'],e.get('position_method','osm_node')])
stats={'bbox_lon_lat':bbox,'not_region_filtered':True,'points':len(h.points),'road_ways':len(h.roads),'partial_road_ways':h.partial,'road_types':dict(h.road_types),'amenities':dict(collections.Counter(e['tags'].get('amenity') for e in h.points)),'places':dict(collections.Counter(e['tags'].get('place') for e in h.points)),'healthcare':dict(collections.Counter(e['tags'].get('healthcare') for e in h.points)),'administrative_relations_country':len(h.rels),'note':'OSM objects, not deduplicated facilities. Relation geometries not reconstructed. Road times not computed. Boundary-crossing ways flagged partial.'}
(OUT/'bilan_osm.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(stats,ensure_ascii=False),flush=True)
