from pathlib import Path
import urllib.request,urllib.parse,json,time,hashlib,csv,re,collections,concurrent.futures
import openpyxl
ROOT=Path(__import__('os').environ.get('INTERCOMM_PROJECT_ROOT', str(Path(__file__).resolve().parents[2]))); OUT=ROOT/'outputs/audit_donnees_intercomm'; RAW=OUT/'sources'; CLEAN=OUT/'extraits'; CLEAN.mkdir(exist_ok=True)
manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
def get(url,name,body=None,timeout=100):
    p=RAW/name
    if p.exists(): return p.read_bytes()
    try:
        req=urllib.request.Request(url,data=body,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=timeout) as r: content=r.read(); final=r.url; ct=r.headers.get('Content-Type')
        p.write_bytes(content);manifest.append(dict(url=url,final_url=final,file=name,bytes=len(content),sha256=hashlib.sha256(content).hexdigest(),content_type=ct,query=body.decode() if body else None)); print('OK',name,len(content),flush=True);return content
    except Exception as e: manifest.append(dict(url=url,file=name,error=str(e)));print('ERROR',name,str(e),flush=True)
def savecsv(name,header,rows):
    with (CLEAN/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
def osm():
    bbox='34.4,-6.4,36.0,-3.4'
    for name,query in [('osm_services_lieux.json',f'[out:json][timeout:90];(nwr[amenity~"^(hospital|clinic|doctors|school|college)$"]({bbox});nwr[healthcare]({bbox});node[place~"^(village|hamlet|town|city)$"]({bbox}););out center tags;'),('osm_limites.json',f'[out:json][timeout:90];rel[boundary=administrative][admin_level~"^(6|7|8|9)$"]({bbox});out tags geom;')]:
        get('https://overpass-api.de/api/interpreter',name,urllib.parse.urlencode({'data':query}).encode(),110)
def education():
    url='https://data.gov.ma/data/api/3/action/package_search?'+urllib.parse.urlencode({'q':'"établissements scolaires publics"','rows':20})
    b=get(url,'catalogue_education.json')
    if not b:return
    for pkg in json.loads(b).get('result',{}).get('results',[]):
        if 'scolair' not in pkg.get('title','').lower():continue
        for i,r in enumerate(pkg.get('resources',[])):
            fmt=r.get('format','').lower()
            if fmt in ['xlsx','xls','csv']:
                ext='.xlsx' if '.xlsx' in r['url'].lower() else '.'+fmt
                get(r['url'],'education_'+pkg['name']+'_'+str(i)+ext)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    futures=[ex.submit(osm),ex.submit(education)]
    for f in futures:
        try:f.result()
        except Exception as e:print('TASK_ERROR',str(e))

summary={}
w=openpyxl.load_workbook(RAW/'hcp_douars.xlsx',read_only=True,data_only=True)
for i,sh in enumerate(w):
    rows=list(sh.values);headers=[]
    for col in range(sh.max_column):
        labels=[str(rows[j][col]).split('\n')[-1].strip() for j in [1,2] if rows[j][col] is not None]
        headers.append(' / '.join(labels))
    records=[r for r in rows if r[0] is not None and re.fullmatch(r'\d{12}',str(r[0]))]
    codes=[str(r[0]) for r in records]
    savecsv(f'hcp_douars_feuille_{i+1}.csv',headers,records)
    summary['douars_'+str(i+1)]={'sheet':sh.title,'records':len(records),'unique_codes':len(set(codes)),'duplicate_codes':len(codes)-len(set(codes)),'population':sum(r[9] for r in records if isinstance(r[9],(int,float))),'headers':headers,'suppressed_X_cells':sum(v=='X' for r in records for v in r),'blank_population':sum(not isinstance(r[9],(int,float)) for r in records)}

w=openpyxl.load_workbook(RAW/'hcp_indicateurs.xlsx',read_only=True,data_only=True)
summary['hcp_indicateurs']=[]
for sh in w:
    rows=list(sh.values)
    summary['hcp_indicateurs'].append({'sheet':sh.title,'rows':sh.max_row,'cols':sh.max_column,'header':[str(v) for v in rows[0]][:15]})
    if sh.title=='Population_Ensemble':
        savecsv('hcp_population_ensemble_brut.csv',[f'col_{i+1}' for i in range(sh.max_column)],rows)

for filename,label,start in [('repartition-des-etablissements-de-soins-de-sante-primaire-par-categorie-2020_0.xlsx','essp_2025',6),('la-liste-des-hopitaux_0.xlsx','hopitaux_2025',2)]:
    sh=openpyxl.load_workbook(RAW/filename,read_only=True,data_only=True).worksheets[0]
    rows=[tuple(r[:5]) for r in sh.iter_rows(min_row=start,values_only=True) if r[0] and 'tanger' in str(r[0]).lower()]
    savecsv(label+'_tta.csv',['region','province','commune','etablissement','categorie'],rows)
    summary[label]={'records_tta':len(rows),'provinces':dict(collections.Counter(r[1] for r in rows)),'categories':dict(collections.Counter(r[4] for r in rows)),'communes_distinctes':len(set((r[1],r[2]) for r in rows)),'duplicate_full_rows':len(rows)-len(set(rows)),'coordinates':False}

for p in RAW.glob('education*.xlsx'):
    try:
        w=openpyxl.load_workbook(p,read_only=True,data_only=True)
        summary[p.name]=[]
        for sh in w:
            rows=list(sh.values)
            sample=[list(r) for r in rows[:6]]
            summary[p.name].append({'sheet':sh.title,'rows':sh.max_row,'cols':sh.max_column,'sample':sample})
    except Exception as e:summary[p.name]={'error':str(e)}

p=RAW/'osm_services_lieux.json'
if p.exists():
    data=json.loads(p.read_text());els=data.get('elements',[])
    summary['osm']={'bbox':[34.4,-6.4,36.0,-3.4],'bbox_not_region':True,'objects':len(els),'amenities':dict(collections.Counter(e.get('tags',{}).get('amenity') for e in els)),'places':dict(collections.Counter(e.get('tags',{}).get('place') for e in els)),'healthcare':dict(collections.Counter(e.get('tags',{}).get('healthcare') for e in els)),'remark':data.get('remark')}
    pts=[]
    for e in els:
        tags=e.get('tags',{});center=e.get('center',{});lat=e.get('lat',center.get('lat'));lon=e.get('lon',center.get('lon'))
        pts.append([e['type'],e['id'],tags.get('name'),tags.get('name:ar'),tags.get('name:fr'),tags.get('amenity'),tags.get('healthcare'),tags.get('place'),lat,lon])
    savecsv('osm_services_lieux_bbox.csv',['osm_type','osm_id','name','name_ar','name_fr','amenity','healthcare','place','latitude','longitude'],pts)
p=RAW/'osm_limites.json'
if p.exists():
    d=json.loads(p.read_text());summary['osm_limites']={'objects':len(d.get('elements',[])),'levels':dict(collections.Counter(e.get('tags',{}).get('admin_level') for e in d.get('elements',[]))),'sample':[e.get('tags') for e in d.get('elements',[])[:4]],'remark':d.get('remark')}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'bilan_technique.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,default=str),flush=True)
