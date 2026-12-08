"""Directed, reproducible exploratory car-access model. No observed patient flows."""
from pathlib import Path
import sys,json,math,re,time
import os
ROOT=Path(os.environ.get('INTERCOMM_PROJECT_ROOT',str(Path(__file__).resolve().parents[1]/'build/reproduction')));sys.path.insert(0,str(ROOT/'work/final-deps'))
import osmium,numpy as np
from scipy.sparse import coo_matrix,save_npz,load_npz
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
OUT=ROOT/'work/final_data';PBF=ROOT/'outputs/audit_donnees_intercomm/sources/morocco-latest.osm.pbf'
SPEEDS={'motorway':90,'trunk':70,'primary':60,'secondary':50,'tertiary':40,'unclassified':30,'residential':25,'service':15,'living_street':10}
SPEEDS.update({k+'_link':min(v,40) for k,v in list(SPEEDS.items()) if k in ['motorway','trunk','primary','secondary','tertiary']})
def dump(n,v): (OUT/n).write_text(json.dumps(v,ensure_ascii=False,allow_nan=False),encoding='utf8')
def metres(a,b):return 6371000*math.pi/180*math.hypot((a[0]-b[0])*math.cos(math.radians((a[1]+b[1])/2)),a[1]-b[1])
if not (OUT/'graph.npz').exists():
    nodes={};coords=[];edges={};stats={'ways':0,'segments':0,'explicit_speed_ways':0,'excluded_access_ways':0}
    def node(n):
        if n.ref not in nodes:nodes[n.ref]=len(coords);coords.append((n.lon,n.lat))
        return nodes[n.ref]
    fp=osmium.FileProcessor(str(PBF)).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)).with_filter(osmium.filter.KeyFilter('highway'))
    for w in fp:
        t=dict(w.tags);h=t.get('highway')
        if h not in SPEEDS:continue
        # Restrict to source bbox plus a buffer, allowing routes just outside the region.
        try:loc=[(n.lon,n.lat) for n in w.nodes]
        except osmium.InvalidLocationError:continue
        if not loc or not any(-6.6<=x<=-3.2 and 34.2<=y<=36.1 for x,y in loc):continue
        permission=t.get('motorcar',t.get('motor_vehicle',t.get('vehicle',t.get('access','yes'))))
        if permission in ['no','private','agricultural','forestry','delivery']:stats['excluded_access_ways']+=1;continue
        # Conditional restrictions are not evaluated. Exclude affected ways conservatively.
        if any(k in t for k in ['access:conditional','motor_vehicle:conditional','motorcar:conditional']):continue
        speed=SPEEDS[h];m=re.fullmatch(r'(\d+(?:\.\d+)?)\s*(km/h|mph)?',t.get('maxspeed',''))
        if m:
            v=float(m[1])*(1.609344 if m[2]=='mph' else 1)
            if v>0:speed=min(speed,v);stats['explicit_speed_ways']+=1
        one=t.get('oneway','yes' if h=='motorway' or t.get('junction')=='roundabout' else 'no')
        ns=list(w.nodes)
        for a,b in zip(ns,ns[1:]):
            ia,ib=node(a),node(b);length=metres((a.lon,a.lat),(b.lon,b.lat))
            if ia==ib or length<=0:continue
            cost=length/(speed*1000/60)
            pairs=[(ib,ia)] if one=='-1' else [(ia,ib)] if one in ['yes','1','true'] else [(ia,ib),(ib,ia)]
            for pair in pairs:edges[pair]=min(edges.get(pair,math.inf),cost)
            stats['segments']+=1
        stats['ways']+=1
    row,col=zip(*edges);graph=coo_matrix((list(edges.values()),(row,col)),shape=(len(coords),len(coords))).tocsr()
    save_npz(OUT/'graph.npz',graph);np.save(OUT/'graph_coords.npy',np.array(coords))
    stats.update(nodes=len(coords),directed_edges=len(edges),speeds_kmh=SPEEDS,bbox=[-6.6,34.2,-3.2,36.1]);dump('graph_quality.json',stats)
    print('GRAPH',stats,flush=True)
else:graph=load_npz(OUT/'graph.npz');coords=np.load(OUT/'graph_coords.npy')
coords=np.asarray(coords);xy=coords*np.array([math.cos(math.radians(35.2)),1])*math.pi/180*6371000;tree=cKDTree(xy)
demand=json.loads((OUT/'demand_matched.json').read_text(encoding='utf8'))
# Public-reference linked hospitals only, and exclude specialised oncology reference.
fac=[x for x in json.loads((OUT/'facilities_matched.json').read_text(encoding='utf8')) if x['kind']=='hospital' and x['category'] in ['HP','HPr','HR'] and x['id']!='hospital-01']
def snap(o):
    p=np.array([o['lon'],o['lat']])*[math.cos(math.radians(35.2)),1]*math.pi/180*6371000
    _,idx=tree.query(p);idx=int(idx);distance=metres((o['lon'],o['lat']),coords[idx]);return idx,distance
for o in demand+fac:
    idx,dist=snap(o);o['snap_node']=idx;o['snap_m']=round(dist,1);o['snap_ok']=bool(dist<=1000)
    # Route tails are first/last-mile straight-line walking approximations.
    o['walk_min']=dist/4000*60
matrix=np.full((len(demand),len(fac)),np.inf);walk=np.full_like(matrix,np.inf)
for j,f in enumerate(fac):
    if not f['snap_ok']:continue
    # Reverse graph: directed demand -> destination (never destination -> demand).
    times=dijkstra(graph.T.tocsr(),indices=f['snap_node'],directed=True)
    for i,d in enumerate(demand):
        if d['snap_ok']:
            car=times[d['snap_node']]
            if np.isfinite(car):matrix[i,j]=car;walk[i,j]=d['walk_min']+f['walk_min']
np.savez_compressed(OUT/'travel_matrix.npz',car_min=matrix,walk_min=walk)
dump('demand_routing.json',demand);dump('hospitals_routing.json',fac)
quality={'matched_douars':len(demand),'matched_population':sum(x['population'] for x in demand),'hospitals_modelled':len(fac),'hospitals_source':24,'snap_max_metres':1000,'walking_speed_kmh':4,'routable_douars':int(np.isfinite(matrix).any(axis=1).sum()),'routable_population':sum(d['population'] for i,d in enumerate(demand) if np.isfinite(matrix[i]).any()),'facility_snaps':[{k:f[k] for k in ['id','name','commune','snap_m','snap_ok']} for f in fac],'unmodelled_restrictions':['turn restrictions','traffic','closures','seasonality','vehicle availability','facility capacity','entrance access']}
dump('routing_quality.json',quality);print('ROUTING',json.dumps(quality,ensure_ascii=False),flush=True)
