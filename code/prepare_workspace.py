"""Prepare an isolated historical pipeline layout; never overwrite the application."""
from pathlib import Path
import argparse, os, shutil, subprocess, sys

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',type=Path)
    parser.add_argument('--full',action='store_true')
    args=parser.parse_args()
    if args.full and (not args.pbf or not args.pbf.is_file()):
        parser.error('--full nécessite --pbf et un fichier existant.')
    repo=Path(__file__).resolve().parents[1]
    workspace=repo/'build/reproduction'
    if workspace.exists():
        parser.error('build/reproduction existe déjà. Renommez ce dossier pour conserver ses résultats avant une nouvelle exécution.')
    source=workspace/'outputs/audit_donnees_intercomm'
    source.mkdir(parents=True)
    shutil.copytree(repo/'inputs/extraits',source/'extraits')
    shutil.copytree(repo/'inputs/sources_officielles',source/'sources')
    shutil.copy2(repo/'inputs/manifest_collecte.json',source/'manifest.json')
    shutil.copytree(repo/'inputs/intermediaires',workspace/'work/final_data')
    shutil.copytree(repo/'site',workspace/'outputs/InterComm_Final/site')
    (workspace/'outputs/InterComm_Final/data').mkdir()
    (workspace/'outputs/InterComm_Final/validation').mkdir()
    if args.pbf:
        shutil.copy2(args.pbf,source/'sources/morocco-latest.osm.pbf')
    env=os.environ.copy()
    env['INTERCOMM_PROJECT_ROOT']=str(workspace)
    if args.full:
        command=[sys.executable,str(repo/'code/rebuild.py'),'--project-root',str(workspace)]
    else:
        command=[sys.executable,str(repo/'code/assemble_final.py')]
    subprocess.run(command,env=env,cwd=workspace,check=True)
    print('Résultats :',workspace/'outputs/InterComm_Final')

if __name__=='__main__':main()
