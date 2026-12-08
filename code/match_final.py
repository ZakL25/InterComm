from pathlib import Path
import sys,json,csv,re,unicodedata,collections,math
import os
ROOT=Path(os.environ.get('INTERCOMM_PROJECT_ROOT',str(Path(__file__).resolve().parents[1]/'build/reproduction')));sys.path.insert(0,str(ROOT/'work/final-deps'))
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
SRC=ROOT/'outputs/audit_donnees_intercomm/extraits';OUT=ROOT/'work/final_data'
def read(n):
    with (SRC/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def dump(name,rows):
    (OUT/name).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
def ar(s):
    s=unicodedata.normalize('NFKC',str(s));s=re.sub('[\u064b-\u065f\u0670\u0640]','',s)
    s=s.translate(str.maketrans({'أ':'ا','إ':'ا','آ':'ا','ٱ':'ا','ى':'ي','ة':'ه'}))
    return ''.join(re.findall('[\u0621-\u063a\u0641-\u064a]',s))
def latin(s):
    s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\([^)]*\)','',s);s=re.sub(r'^(commune|arrondissement|province|prefecture)\s+(de |d\x27)?','',s)
    return re.sub('[^a-z0-9]','',s)
def health(s):
    s=str(s)
    for a,b in [('محمد الخامس','mohamed v'),('محمد السادس','mohamed vi'),('الحسن الثاني','hassan ii'),('مولاي يوسف','moulay youssef')]:s=s.replace(a,b)
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=s.replace('mohammed','mohamed').replace('mohamed','mohamed')
    s=re.sub(r'\b(centre|de|du|des|la|le|sante|communal|commune|rural|rurale|urbain|urbaine|niveau|hopital|hospitalier|hospital|provincial|prefectoral|regional|prefecture|province|c\.?|oncologie)\b',' ',s)
    return re.sub('[^a-z0-9]','',s)
def dist(a,b):
    lat1,lon1=a;lat2,lon2=b;p=math.pi/180
    x=(lon2-lon1)*p*math.cos((lat1+lat2)*p/2);y=(lat2-lat1)*p
    return 6371000*math.hypot(x,y)
comm=json.loads((OUT/'communes.geojson').read_text(encoding='utf-8'))['features'];polys=[shape(f['geometry']) for f in comm];tree=STRtree(polys);bycode={f['properties']['code']:f['properties'] for f in comm}
def locate(lon,lat):
    point=Point(lon,lat);ids=tree.query(point,predicate='intersects')
    return [comm[int(i)]['properties']['code'] for i in ids]
arindex=collections.defaultdict(set);frindex=collections.defaultdict(set)
for f in comm:
    p=f['properties'];arindex[ar(p['name_ar'])].add(p['code']);frindex[latin(p['name'])].add(p['code'])
# Province hierarchy and arrondissement parents are explicit in the HCP table.
pop=read('hcp_population_territoires.csv');province=None;parent=None;arr_to_parent={};province_bycode={}
for r in pop:
    if r['territoire'].startswith(('Province','Préfecture')):province=r['territoire']
    elif r['territoire'].startswith('Commune'):parent=r['code_geographique_source'];province_bycode[parent]=province
    elif r['territoire'].startswith('Arrondissement'):arr_to_parent[r['code_geographique_source']]=parent
for code,p in bycode.items():p['province']=province_bycode.get(code)
for f in comm:f['properties']=bycode[f['properties']['code']]
dump('communes.geojson',{'type':'FeatureCollection','features':comm})
objs=json.loads((SRC/'osm_services_lieux_bbox.json').read_text(encoding='utf-8'))
places=[];healthobjs=[]
for o in objs:
    codes=locate(o['longitude'],o['latitude'])
    if len(codes)!=1:continue
    tags=o['tags'];keys=[tags.get(k,'') for k in ['name','name:ar','name:fr','alt_name','alt_name:ar','alt_name:fr','official_name']]
    o={**o,'commune_code':codes[0],'names':keys}
    if tags.get('place') in ['village','hamlet','town','city']:places.append(o)
    if tags.get('amenity') in ['hospital','clinic','doctors'] or tags.get('healthcare') in ['hospital','clinic','centre_de_santé','centre']:healthobjs.append(o)
idx=collections.defaultdict(list)
for o in places:
    for key in {ar(k) for k in o['names']} - {''}:idx[(o['commune_code'],key)].append(o)
demand=[];unmatched=[];unknown_com=collections.Counter();dp=read('hcp_douars_feuille_1.csv');dh={r['code_douar_source']:r for r in read('hcp_douars_feuille_2.csv')}
for r in dp:
    derived='1'+r['code_douar_source'].zfill(13)[:7]
    codes={derived} if derived in bycode else set()
    if len(codes)!=1:
        unknown_com[r['commune_ar']]+=1;unmatched.append({**r,'reason':'commune_name_unresolved'});continue
    code=next(iter(codes));cands=idx.get((code,ar(r['douar_ar'])),[])
    cands=list({(o['osm_type'],o['osm_id']):o for o in cands}.values())
    if len(cands)>1 and max(dist((a['latitude'],a['longitude']),(b['latitude'],b['longitude'])) for a in cands for b in cands)<=150:
        cands=[sorted(cands,key=lambda o:o['osm_id'])[0]]
    if len(cands)==1:
        o=cands[0];demand.append({'id':r['code_douar_source'],'name_ar':r['douar_ar'],'name':o['tags'].get('name:fr') or o['tags'].get('name') or r['douar_ar'],'commune_code':code,'commune':bycode[code]['name'],'province':bycode[code].get('province'),'population':int(r['population']),'households':int(r['menages']),'lat':o['latitude'],'lon':o['longitude'],'osm_id':o['osm_id'],'osm_type':o['osm_type'],'match_method':'Exact normalized Arabic place name inside HCP-code commune; commune code empirically reconstructed and checked','quality':'cross_source_consistent_not_field_verified','hcp_distances':{k:(float(v) if v!='X' else None) for k,v in dh[r['code_douar_source']].items() if k.startswith('distance_')}})
    else:unmatched.append({**r,'commune_code':code,'reason':'place_ambiguous' if cands else 'no_exact_place_name'})
used=collections.Counter((x['osm_type'],x['osm_id']) for x in demand)
duplicated=[x for x in demand if used[(x['osm_type'],x['osm_id'])]>1]
unmatched.extend({**x,'reason':'same_osm_place_assigned_to_multiple_douars'} for x in duplicated)
demand=[x for x in demand if used[(x['osm_type'],x['osm_id'])]==1]
dump('demand_duplicates_excluded.json',duplicated)
dump('demand_matched.json',demand);dump('demand_unmatched.json',unmatched)
# Health reference commune reconciliation, manually documented spelling aliases only.
aliases={'bniabdallah':'bniabdellah','moqrisset':'moqrissat','ounnana':'ounnana','almadina':'tanger'}
hcpmatches=read('essp_2025_rapprochement_hcp_provisoire.csv');healthrefs=[]
for i,r in enumerate(hcpmatches):
    code=r.get('code_hcp_candidat','');code=arr_to_parent.get(code,code)
    if not code:
        name=latin(r['commune']);name=aliases.get(name,name);c=frindex.get(name,set());code=next(iter(c)) if len(c)==1 else ''
    healthrefs.append({**r,'id':f'essp-{i+1:03}','kind':'primary','commune_code':code})
for i,r in enumerate(read('hopitaux_2025_tta.csv')):
    name=latin(r['commune']);name=aliases.get(name,name);c=frindex.get(name,set())
    code=next(iter(c)) if len(c)==1 else ''
    healthrefs.append({**r,'id':f'hospital-{i+1:02}','kind':'hospital','commune_code':code})
matches=[];facility_unmatched=[];audit=[]
for r in healthrefs:
    if r['kind']=='primary' and r['categorie'] not in ['CSU-1','CSU-2','CSR-1','CSR-2']:continue
    code=r['commune_code'];key=health(r['etablissement']);cands=[]
    for o in healthobjs:
        if o['commune_code']!=code:continue
        vals={health(k) for k in o['names']} - {''}
        exact=key in vals
        inclusion=any(len(key)>=6 and len(v)>=6 and (key in v or v in key) for v in vals)
        if r['kind']=='hospital' and o['tags'].get('amenity')!='hospital' and o['tags'].get('healthcare')!='hospital':continue
        if exact or inclusion:cands.append((o,'normalized_exact' if exact else 'unique_containment'))
    if any(method=='normalized_exact' for _,method in cands):cands=[x for x in cands if x[1]=='normalized_exact']
    # Duplicate node/building representation may be joined only when close.
    if len(cands)>1 and max(dist((a[0]['latitude'],a[0]['longitude']),(b[0]['latitude'],b[0]['longitude'])) for a in cands for b in cands)<200:
        cands=[sorted(cands,key=lambda x:(x[0]['osm_type']!='node',x[0]['osm_id']))[0]]
    if len(cands)==1:
        o,method=cands[0];matches.append({'id':r['id'],'name':r['etablissement'],'kind':r['kind'],'category':r['categorie'],'commune_code':code,'commune':bycode[code]['name'],'province':r['province'],'lat':o['latitude'],'lon':o['longitude'],'osm_id':o['osm_id'],'osm_type':o['osm_type'],'osm_name':o['tags'].get('name'),'method':method,'quality':'cross_source_consistent_not_field_verified'})
    else:facility_unmatched.append(r)
    audit.append({'reference':r,'candidates':[{'id':o['osm_id'],'name':o['tags'].get('name'),'method':method} for o,method in cands],'nearby_osm':[{'id':o['osm_id'],'name':o['tags'].get('name'),'names':o['names']} for o in healthobjs if o['commune_code']==code]})
dump('facilities_matched.json',matches);dump('facilities_unmatched.json',facility_unmatched);dump('facility_match_audit.json',audit)
dump('osm_health_regional.json',healthobjs)
quality={'demand_rows':len(demand),'demand_population':sum(d['population'] for d in demand),'source_population':1382463,'source_douars':3017,'unmatched_communes':dict(unknown_com),'facilities_matched':len(matches),'facility_kinds':dict(collections.Counter(m['kind'] for m in matches)),'facility_names':[(m['name'],m['commune'],m['category']) for m in matches],'demand_by_commune':dict(collections.Counter(d['commune'] for d in demand))}
dump('matching_quality.json',quality);print(json.dumps({k:v for k,v in quality.items() if k not in ['facility_names','demand_by_commune','unmatched_communes']},ensure_ascii=False),flush=True)
