"""Full rebuild from the preserved source snapshot. Never silently reuse a graph."""
from pathlib import Path
import argparse,os,subprocess,sys
p=argparse.ArgumentParser();p.add_argument('--project-root',required=True,type=Path);args=p.parse_args();root=args.project_root.resolve()
source=root/'outputs/audit_donnees_intercomm';pbf=source/'sources/morocco-latest.osm.pbf'
if not pbf.is_file() or not (source/'extraits/hcp_douars_feuille_1.csv').is_file():p.error('Le dossier doit contenir les sources et extraits de la collecte initiale.')
# Pin the national snapshot to the original successful source manifest entry.
import json,hashlib
manifest=json.loads((source/'manifest.json').read_text(encoding='utf8'))
expected=[r['sha256'] for r in manifest if r.get('file')=='morocco-latest.osm.pbf' and r.get('sha256')]
if not expected:p.error('Empreinte SHA-256 du PBF absente du manifeste de collecte.')
with pbf.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
if actual!=expected[-1]:p.error('Le PBF ne correspond pas à la collecte initiale. Aucun calcul n’a été relancé.')
# Existing products remain available. Force the expensive stages by moving only their known cache files.
from datetime import datetime
out=root/'work/final_data';out.mkdir(parents=True,exist_ok=True)
backup=out/('cache_precedent_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
for name in ['boundaries_raw.geojson','graph.npz','graph_coords.npy']:
    f=out/name
    if f.exists():
        backup.mkdir(exist_ok=True);f.rename(backup/name)
env=os.environ.copy();env['INTERCOMM_PROJECT_ROOT']=str(root)
here=Path(__file__).resolve().parent
for script in ['build_boundaries_final.py','match_final.py','build_routes_final.py','assemble_final.py']:
    print('ÉTAPE',script,flush=True);subprocess.run([sys.executable,str(here/script)],cwd=root,env=env,check=True)
print('Modèle et tableau de bord recalculés. Rejouer code/replay.cjs puis code/test_model.cjs dans le kit final.')
