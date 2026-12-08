"""Verify the publication snapshot, without third-party dependencies."""
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parents[1]
entries=json.loads((root/'validation/empreintes_depot.json').read_text(encoding='utf8'))
errors=[]
for entry in entries:
    p=(root/entry['path']).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        errors.append(entry['path']);continue
    with p.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    if digest!=entry['sha256'] or p.stat().st_size!=entry['bytes']:
        errors.append(entry['path'])
print(f'{len(entries)-len(errors)}/{len(entries)} fichiers conformes à la publication.')
if errors:
    print('\n'.join(errors));sys.exit(1)
