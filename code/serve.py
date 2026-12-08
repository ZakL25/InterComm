from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
root=Path(__file__).resolve().parents[1]/'site/dist'
print('InterComm : http://127.0.0.1:8765 - Ctrl+C pour arrêter.',flush=True)
try:ThreadingHTTPServer(('127.0.0.1',8765),partial(SimpleHTTPRequestHandler,directory=str(root))).serve_forever()
except KeyboardInterrupt:pass
