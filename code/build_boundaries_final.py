from pathlib import Path
import sys,json,csv,re,time
import os
ROOT=Path(os.environ.get('INTERCOMM_PROJECT_ROOT',str(Path(__file__).resolve().parents[1]/'build/reproduction')));sys.path.insert(0,str(ROOT/'work/final-deps'))
import osmium
from shapely.geometry import shape,mapping
from shapely import make_valid
SRC=ROOT/'outputs/audit_donnees_intercomm';OUT=ROOT/'work/final_data';OUT.mkdir(exist_ok=True)
def readcsv(n):
    with (SRC/'extraits'/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
pop=[r for r in readcsv('hcp_population_territoires.csv') if r['territoire'].startswith('Commune')]
bycode={r['code_geographique_source']:r for r in pop}
def canon(v):
    digits=re.sub(r'\D','',str(v));return str(int(digits)) if digits else ''
rels=json.loads((SRC/'extraits/osm_relations_administratives_maroc.json').read_text(encoding='utf-8'))
selected={r['osm_id']:r for r in rels if (r['tags'].get('admin_level')=='8' and canon(r['tags'].get('ref:MA:HCP')) in bycode) or r['osm_id']==1592819}
print('BOUNDARY_CANDIDATES',len(selected),flush=True)
target=OUT/'boundaries_raw.geojson'
if not target.exists():
    factory=osmium.geom.GeoJSONFactory();features=[];errors=[]
    fp=osmium.FileProcessor(str(SRC/'sources/morocco-latest.osm.pbf')).with_areas(osmium.filter.IdFilter(list(selected))).with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)).with_filter(osmium.filter.TagFilter(('boundary','administrative')))
    for a in fp:
        if a.from_way() or a.orig_id() not in selected:continue
        try:
            geom=json.loads(factory.create_multipolygon(a));tags=dict(a.tags)
            features.append({'type':'Feature','properties':{'osm_id':a.orig_id(),**tags},'geometry':geom})
            if len(features)%25==0:print('ASSEMBLED',len(features),flush=True)
        except Exception as e:errors.append({'osm_id':a.orig_id(),'error':str(e)})
    target.write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False),encoding='utf-8')
    (OUT/'boundary_assembly_errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=2),encoding='utf-8')
features=json.loads(target.read_text(encoding='utf-8'))['features'];result=[];region=None
for f in features:
    props=f['properties'];g=shape(f['geometry']);valid=g.is_valid
    if not valid:g=make_valid(g)
    if props['osm_id']==1592819:region=g;continue
    code=canon(props.get('ref:MA:HCP'));r=bycode[code]
    result.append({'type':'Feature','properties':{'code':code,'name':r['territoire'].replace('Commune de ','').replace("Commune d'",''),'name_ar':props.get('name:ar',''),'osm_relation':props['osm_id'],'population_legal':int(r['population_legale']),'population_municipal':int(r['population_municipale']),'osm_ref_hcp':props.get('ref:MA:HCP'),'geometry_valid_before':valid,'source':'HCP RGPH 2024 + OpenStreetMap 22 novembre 2026'},'geometry':mapping(g)})
summary={'communes_expected':len(pop),'communes_built':len(result),'missing_codes':sorted(set(bycode)-{f['properties']['code'] for f in result}),'duplicate_codes':len(result)-len({f['properties']['code'] for f in result}),'invalid_original':sum(not f['properties']['geometry_valid_before'] for f in result),'region_built':region is not None,'population_legal_built':sum(f['properties']['population_legal'] for f in result)}
(OUT/'communes.geojson').write_text(json.dumps({'type':'FeatureCollection','features':result},ensure_ascii=False),encoding='utf-8')
if region is not None:(OUT/'region.geojson').write_text(json.dumps(mapping(region)),encoding='utf-8')
(OUT/'boundaries_quality.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False),flush=True)
