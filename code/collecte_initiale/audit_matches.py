from pathlib import Path
import csv,json,re,unicodedata,collections
P=Path(__import__('os').environ.get('INTERCOMM_PROJECT_ROOT', str(Path(__file__).resolve().parents[2])))/'outputs/audit_donnees_intercomm';E=P/'extraits'
def norm(v):
    v=re.sub(r'\([^)]*\)','',v).strip()
    v=re.sub(r"^(Commune|Arrondissement|Préfecture|Province)\s+(de\s+|d['’])?",'',v,flags=re.I)
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',v).encode('ascii','ignore').decode().lower())
with (E/'hcp_population_territoires.csv').open(encoding='utf-8-sig') as f: pop=list(csv.reader(f));header=pop.pop(0)
refs=[];province=None
for r in pop:
    label=r[1]
    if label.startswith(('Province','Préfecture')):province=norm(label)
    if label.startswith(('Commune','Arrondissement')):refs.append({'code':r[0],'territoire':label,'province_key':province,'name_key':norm(label),'level':'arrondissement' if label.startswith('Arrondissement') else 'commune'})
index=collections.defaultdict(list)
for r in refs:index[(r['province_key'],r['name_key'])].append(r)
with (E/'essp_2025_tta.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
mapped=[]
for r in rows:
    candidates=index[(norm(r['province']),norm(r['commune']))]
    r['code_hcp_candidat']=candidates[0]['code'] if len(candidates)==1 else ''
    r['niveau_hcp']=candidates[0]['level'] if len(candidates)==1 else ''
    r['statut_rapprochement']='egalite_nom_normalise_dans_province_a_valider' if len(candidates)==1 else 'a_resoudre'
    mapped.append(r)
with (E/'essp_2025_rapprochement_hcp_provisoire.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(mapped[0]));w.writeheader();w.writerows(mapped)
stats={'rule':'Same normalized name within same normalized province. Accent/spacing/prefix/parenthesis normalization only. No fuzzy match, no manual correction, candidates require validation.','rows':len(mapped),'matched_candidates':sum(bool(r['code_hcp_candidat']) for r in mapped),'unresolved':sum(not r['code_hcp_candidat'] for r in mapped),'unresolved_units':[list(k) for k in sorted(set((r['province'],r['commune']) for r in mapped if not r['code_hcp_candidat']))],'arrondissement_rows':sum(r['niveau_hcp']=='arrondissement' for r in mapped)}
(P/'bilan_rapprochement.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(stats,ensure_ascii=False))
