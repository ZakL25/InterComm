"""Assemble a small, offline-first dataset. All missing values stay missing."""
from pathlib import Path
import sys,json,csv,collections,math,shutil,hashlib
import os
ROOT=Path(os.environ.get('INTERCOMM_PROJECT_ROOT',str(Path(__file__).resolve().parents[1]/'build/reproduction')));sys.path.insert(0,str(ROOT/'work/final-deps'))
import numpy as np
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
W=ROOT/'work/final_data';F=ROOT/'outputs/InterComm_Final';SRC=ROOT/'outputs/audit_donnees_intercomm/extraits'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
def read(n):return list(csv.DictReader((SRC/n).open(encoding='utf-8-sig')))
features=load(W/'communes.geojson')['features'];com={f['properties']['code']:dict(f['properties']) for f in features}
one={r['code_douar_source']:r for r in read('hcp_douars_feuille_1.csv')};two=read('hcp_douars_feuille_2.csv')
fields=[k for k in two[0] if k.startswith('distance_')]
douars=[]
for r in two:
    p=one[r['code_douar_source']];code='1'+r['code_douar_source'].zfill(13)[:7]
    assert code in com
    douars.append({'id':r['code_douar_source'],'name_ar':p['douar_ar'],'commune_ar':p['commune_ar'],'province_ar':p['province_ar'],'commune_code':code,'population':int(p['population']),'households':int(p['menages']),**{k:None if r[k]=='X' else float(r[k]) for k in fields}})
for code,c in com.items():
    rows=[d for d in douars if d['commune_code']==code];c['douars']=len(rows);c['rural_population']=sum(d['population'] for d in rows);c['rural_households']=sum(d['households'] for d in rows)
    c['distance_stats']={}
    for field in fields:
        ok=[d for d in rows if d[field] is not None];den=sum(d['households'] for d in ok)
        c['distance_stats'][field]={'valid':len(ok),'missing':len(rows)-len(ok),'covered_population':sum(d['population'] for d in ok),'mean_km':sum(d[field]*d['households'] for d in ok)/den if den else None}
regional={}
for field in fields:
    ok=[d for d in douars if d[field] is not None];hh=sum(d['households'] for d in ok)
    regional[field]={'valid':len(ok),'missing':len(douars)-len(ok),'covered_population':sum(d['population'] for d in ok),'covered_households':hh,'mean_km':sum(d[field]*d['households'] for d in ok)/hh,'min':min(d[field] for d in ok),'max':max(d[field] for d in ok)}
places=load(W/'demand_routing.json');hosp=load(W/'hospitals_routing.json');mat=np.load(W/'travel_matrix.npz');car=mat['car_min'];walk=mat['walk_min']
def nullable(a):return [[float(v) if math.isfinite(float(v)) else None for v in row] for row in a]
routing=load(W/'routing_quality.json');quality=load(W/'matching_quality.json')
for f in features:
    f['properties']=com[f['properties']['code']]
    f['geometry']=mapping(shape(f['geometry']).simplify(0.00065,preserve_topology=True))
# Validate geometry coverage independently of the code/name correspondence.
orig=load(W/'communes.geojson')['features'];polys=[shape(f['geometry']) for f in orig];u=unary_union(polys);region=shape(load(W/'region.geojson'))
geom_quality={'valid':sum(g.is_valid for g in polys),'count':len(polys),'overlap_fraction':max(0,(sum(g.area for g in polys)-u.area)/u.area),'region_symmetric_difference_fraction':u.symmetric_difference(region).area/region.area,'units':'dimensionless degree-area ratios; not surface in km2'}
sources=load(ROOT/'outputs/audit_donnees_intercomm/manifest.json')
public_sources=[{k:r[k] for k in ['url','file','bytes','sha256','retrieved_utc'] if k in r} for r in sources if 'error' not in r]
dataset={'meta':{'project':'InterComm','team':'MZH','leader':'Zakaria Abderrahmane LAABID','built':'2026-12-08','hcp_period':2024,'health_period':2025,'osm_snapshot':'2026-11-22','population_legal':4030222,'rural_population':sum(d['population'] for d in douars),'rural_households':sum(d['households'] for d in douars),'douars':len(douars),'communes':146,'rural_communes':len({d['commune_code'] for d in douars}),'code_method':'Empirical: prepend 1 to first 7 characters of source douar ID zero-padded to 13. 3017/3017 resolve to HCP communes; 963/964 independent name/spatial candidates agree. The discordant candidate was not retained. Administrative confirmation is still required.','geometry_quality':geom_quality},'fields':fields,'regional':regional,'communes':list(com.values()),'geojson':{'type':'FeatureCollection','features':features},'douars':douars,'places':places,'hospitals':hosp,'car':nullable(car),'walk':nullable(walk),'routing_quality':routing,'matching_quality':{k:v for k,v in quality.items() if k not in ['facility_names','demand_by_commune']},'sources':public_sources}
dump(F/'data/intercomm.json',dataset)
(F/'site/dist/data.js').write_text('window.INTERCOMM='+json.dumps(dataset,ensure_ascii=False,allow_nan=False,separators=(',',':'))+';',encoding='utf8')
def writecsv(n,rows):
    with (F/'data'/n).open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
writecsv('douars_diagnostic.csv',douars)
writecsv('communes_diagnostic.csv',[{k:v for k,v in c.items() if not isinstance(v,(dict,list))} | {field:c['distance_stats'][field]['mean_km'] for field in fields} for c in com.values()])
writecsv('hopitaux_reperes.csv',hosp)
dump(F/'data/sources.json',public_sources);dump(F/'data/qualite_geometrique.json',geom_quality)
total=car+walk;finite=np.isfinite(total).any(axis=1);best=np.argmin(total,axis=1);pops=np.array([p['population'] for p in places]);basepop=int(pops[finite].sum());mins=total[np.arange(len(places)),best]
cross=np.array([p['commune_code']!=hosp[j]['commune_code'] for p,j in zip(places,best)])
model_summary={'routable_population':basepop,'matched_douars':len(places),'routable_douars':int(finite.sum()),'hospitals':len(hosp),'cross_commune_population':int(pops[finite & cross].sum()),'weighted_mean_minutes':float(np.average(mins[finite],weights=pops[finite])),'over_60_population':int(pops[finite & (mins>60)].sum()),'note':'Only among matched and routable douars to the limited reference-linked hospital subset. Not real patient flows or regional service coverage.'}
dump(F/'data/resultats_modele.json',model_summary)
print(json.dumps({'regional':regional,'model':model_summary,'geometry':geom_quality},ensure_ascii=True),flush=True)
