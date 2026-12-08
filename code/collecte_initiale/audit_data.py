from pathlib import Path
import json, hashlib, re, time, urllib.request, urllib.parse, html
import openpyxl

ROOT=Path(__import__('os').environ.get('INTERCOMM_PROJECT_ROOT', str(Path(__file__).resolve().parents[2])))
OUT=ROOT/'outputs'/'audit_donnees_intercomm'
RAW=OUT/'sources'
RAW.mkdir(parents=True,exist_ok=True)
manifest=[]

def fetch(url, name, binary=False):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=45) as response:
            content=response.read(); final_url=response.url; headers=response.headers
        p=RAW/name; p.write_bytes(content)
        entry=dict(url=url,final_url=final_url,file=name,bytes=len(content),sha256=hashlib.sha256(content).hexdigest(),content_type=headers.get('Content-Type'),retrieved_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
        manifest.append(entry)
        print(json.dumps(entry,ensure_ascii=False),flush=True)
        return content,p
    except Exception as e:
        entry=dict(url=url,file=name,error=str(e));manifest.append(entry);print(json.dumps(entry),flush=True)
        return None,None

pages=[('hcp_douars','https://www.hcp.ma/region-tanger/Population-et-menages-par-douars-selon-les-resultats-du-RGPH-de-2024_a744.html'),('hcp_indicateurs','https://www.hcp.ma/region-tanger/Indicateurs-demographiques-et-socioeconomiques-de-la-region-TTA-a-partir-du-RGPH-2024_a680.html')]
for name,url in pages:
    r,p=fetch(url,name+'.html')
    if r is not None:
        links=[(html.unescape(re.sub('<[^>]+>','',label)),urllib.parse.urljoin(url,html.unescape(link))) for link,label in re.findall(r'<a\b[^>]*href=[\"\x27]([^\"\x27]+)[\"\x27][^>]*>(.*?)</a>',r.decode('utf-8','replace'),re.S|re.I) if '.xlsx' in re.sub('<[^>]+>','',label).lower()]
        for i,(label,link) in enumerate(links): fetch(link,name+('.xlsx' if i==0 else f'_{i}.xlsx'),True)

for host in ['https://data.gov.ma','https://www.data.gov.ma']:
    url=host+'/data/api/3/action/package_search?q=organization:ministere-de-la-sante&rows=50'
    r,p=fetch(url,'catalogue_sante_'+('www' if 'www.' in host else 'main')+'.json')
    if r is not None:
        try:
            data=json.loads(r)
            for package in data.get('result',{}).get('results',[]):
                print('DATASET',package.get('name'),package.get('title'),flush=True)
                for j,res in enumerate(package.get('resources',[])):
                    print('RESOURCE',res.get('format'),res.get('name'),res.get('url'),flush=True)
                    fmt=res.get('format','').lower()
                    if fmt in ['xls','xlsx','csv','geojson']:
                        fetch(res['url'],re.sub('[^a-zA-Z0-9_-]','_',package['name'])+f'_{j}.'+fmt,True)
            if data.get('success'): break
        except Exception as e: print('CATALOGUE_ERROR',str(e),flush=True)

profiles=[]
for p in RAW.glob('*.xlsx'):
    try:
        w=openpyxl.load_workbook(p,read_only=True,data_only=True)
        info={'file':p.name,'sheets':[]}
        for sh in w:
            rows=[]; nonempty=0
            for idx,row in enumerate(sh.iter_rows(values_only=True),1):
                if any(v is not None for v in row):
                    nonempty+=1
                    if len(rows)<12: rows.append({'excel_row':idx,'values':[str(v) if v is not None else None for v in row]})
            info['sheets'].append(dict(name=sh.title,max_row=sh.max_row,max_column=sh.max_column,nonempty_rows=nonempty,sample=rows))
        profiles.append(info);print('PROFILE',json.dumps(info,ensure_ascii=False),flush=True)
    except Exception as e: print('PROFILE_ERROR',p.name,str(e),flush=True)
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'profiles.json').write_text(json.dumps(profiles,ensure_ascii=False,indent=2),encoding='utf-8')
