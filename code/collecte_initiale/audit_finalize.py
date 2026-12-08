from pathlib import Path
import sys,json,csv,re,collections,unicodedata,hashlib,zipfile
ROOT=Path(__import__('os').environ.get('INTERCOMM_PROJECT_ROOT', str(Path(__file__).resolve().parents[2])));sys.path.insert(0,str(ROOT/'work/audit-deps'))
import openpyxl,xlrd
OUT=ROOT/'outputs/audit_donnees_intercomm';RAW=OUT/'sources';CLEAN=OUT/'extraits'
def outcsv(name,headers,rows):
    with (CLEAN/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
def norm(v):
    return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',str(v)).encode('ascii','ignore').decode().lower())
def code(v):
    return str(int(v)) if isinstance(v,(int,float)) and v==int(v) else str(v or '').strip()
base=['code_douar_source','region_ar','province_ar','cercle_ar','commune_ar','fraction_ar','douar_ar','type_douar_ar','menages','population']
w=openpyxl.load_workbook(RAW/'hcp_douars.xlsx',read_only=True,data_only=True)
summary={};names=[]
for i,sh in enumerate(w.worksheets[:2]):
    rows=list(sh.values);rs=[r for r in rows if re.fullmatch(r'\d{12,13}',code(r[0]))]
    extra=['pct_nationalite_marocaine','pct_nationalite_etrangere','pct_masculin','pct_feminin','pct_moins15','pct_15_59','pct_60plus','pct_etat_civil','population_15plus','pct_celibataire','pct_marie','pct_divorce','pct_veuf'] if i==0 else ['pct_villa','pct_appartement','pct_maison_traditionnelle','pct_maison_moderne','pct_sommaire','pct_rural_dur','pct_rural_pise','pct_autre','distance_route_goudronnee_km','distance_route_carrossable_km','distance_ecole_primaire_km','distance_college_km','distance_lycee_km','distance_centre_sante_hopital_km']
    headers=base+extra
    prepared=[(code(r[0]),)+tuple(r[1:]) for r in rs]
    name=f'hcp_douars_feuille_{i+1}.csv';outcsv(name,headers,prepared)
    counts=collections.Counter(code(r[0]) for r in rs)
    info={'rows':len(rs),'unique_codes':len(counts),'duplicates':sum(v-1 for v in counts.values()),'population':sum(r[9] for r in rs),'households':sum(r[8] for r in rs),'communes_distinct_ar':len(set((r[2],r[4]) for r in rs)),'code_lengths':dict(collections.Counter(len(code(r[0])) for r in rs)),'suppressed_X_cells':sum(v=='X' for r in rs for v in r),'null_population':sum(r[9] is None for r in rs),'coordinates':False,'provinces_ar':dict(collections.Counter(r[2] for r in rs)),'fields':headers}
    if i==1:
        info['distances']={headers[j]:{'numeric':sum(isinstance(r[j],(int,float)) for r in rs),'X':sum(r[j]=='X' for r in rs),'missing':sum(r[j] is None for r in rs),'zero':sum(r[j]==0 for r in rs),'min':min(r[j] for r in rs if isinstance(r[j],(int,float))),'max':max(r[j] for r in rs if isinstance(r[j],(int,float)))} for j in range(18,24)}
    summary['douars_'+str(i+1)]=info
    names.append(set(code(r[0]) for r in rs))
summary['douars_sheet_join']={'same_codes':names[0]==names[1],'population_only':len(names[0]-names[1]),'household_only':len(names[1]-names[0])}
w=openpyxl.load_workbook(RAW/'hcp_indicateurs.xlsx',read_only=True,data_only=True)
sh=w['Population'];rows=list(sh.values);headers=[]
for j in range(sh.max_column):
    a=rows[1][j];b=rows[2][j]
    headers.append(' / '.join(str(v).strip() for v in [a,b] if v is not None))
headers[:4]=['code_geographique_source','territoire','population_legale','population_municipale']
rs=[r for r in rows[3:] if r[0] is not None and isinstance(r[2],(int,float))]
outcsv('hcp_population_territoires.csv',headers,[(code(r[0]),)+tuple(r[1:]) for r in rs])
communes=[r for r in rs if str(r[1]).startswith('Commune')];arr=[r for r in rs if str(r[1]).startswith('Arrondissement')]
summary['population_communale']={'territory_rows':len(rs),'communes':len(communes),'arrondissements':len(arr),'sum_commune_population_legale':sum(r[2] for r in communes),'sum_commune_population_municipale':sum(r[3] for r in communes),'region':[(r[2],r[3]) for r in rs if str(r[1]).startswith('Région')],'coordinates':False,'warning':'Do not sum regional/provincial/communal/arrondissement rows together.'}

sh=xlrd.open_workbook(RAW/'education_liste-des-etablissements-scolaires-publics_0.csv').sheet_by_index(0)
allrows=[sh.row_values(i) for i in range(1,sh.nrows)]
prov=['al hoceima','al houceima','chefchaouen','fahs anjra','larache','ouezzane','tanger assilah','tetouan','mdiq fnideq',"m'diq fnidaq"]
selected=[r for r in allrows if any(norm(r[7])==norm(p) for p in prov)]
outcsv('ecoles_inventaire_ancien_tta_candidates.csv',['nom','adresse','ville','fax','nature','cycle','region_source','province_source','commune_source'],selected)
summary['education_ancien']={'actual_format':'XLS/OLE2 despite .csv name and catalogue CSV format','national_records':len(allrows),'tta_candidates_by_province':len(selected),'province_values':dict(collections.Counter(r[7] for r in selected)),'cycles':dict(collections.Counter(r[5] for r in selected)),'regions_in_file':dict(collections.Counter(r[6] for r in selected)),'coordinates':False,'date':'not established from internal data; legacy region names','records_all_columns_exact_duplicates':len(allrows)-len(set(tuple(r) for r in allrows))}
summary['essp_2025']=json.loads((OUT/'bilan_technique.json').read_text(encoding='utf-8'))['essp_2025']
summary['hopitaux_2025']=json.loads((OUT/'bilan_technique.json').read_text(encoding='utf-8'))['hopitaux_2025']
summary['sanitary_categories_note']='299 entries include DR, LSP, CRSR and CDTMR. Restrict first-recourse centre analysis to CSU-1, CSU-2, CSR-1, CSR-2 unless scope explicitly expanded.'
summary['primary_centres_count']=sum(summary['essp_2025']['categories'][x] for x in ['CSU-1','CSU-2','CSR-1','CSR-2'])
(OUT/'bilan_verifie.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if not k.startswith('douars_')},ensure_ascii=False),flush=True)
print('DOUARS',json.dumps({k:{a:b for a,b in v.items() if a!='fields'} for k,v in summary.items() if k in ['douars_1','douars_2']},ensure_ascii=False),flush=True)
