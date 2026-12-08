from pathlib import Path
import sys,json
import os
ROOT=Path(os.environ.get('INTERCOMM_PROJECT_ROOT',str(Path(__file__).resolve().parents[1]/'build/reproduction')));sys.path.insert(0,str(ROOT/'work/final-deps'))
import numpy as np
from scipy.sparse import csr_matrix,load_npz
from scipy.sparse.csgraph import dijkstra
W=ROOT/'work/final_data';graph=load_npz(W/'graph.npz');matrix=np.load(W/'travel_matrix.npz')['car_min'];demand=json.loads((W/'demand_routing.json').read_text(encoding='utf8'));hosp=json.loads((W/'hospitals_routing.json').read_text(encoding='utf8'))
checks=[]
def check(name,value):
    assert value,name;checks.append({'name':name,'status':'passed'})
check('Directed road graph has finite strictly positive edge times',bool(np.isfinite(graph.data).all() and (graph.data>0).all()))
toy=csr_matrix(([3.,4.],([0,1],[1,2])),shape=(3,3));forward=dijkstra(toy,indices=0,directed=True);back=dijkstra(toy.T.tocsr(),indices=2,directed=True)
check('One-way toy road reaches destination forward only and reverse search returns origin-to-destination',bool(forward[2]==7 and back[0]==7 and np.isinf(dijkstra(toy,indices=2,directed=True)[0])))
coords=np.load(W/'graph_coords.npy');check('Graph coordinates and source node indexes agree',bool(graph.shape==(len(coords),len(coords)) and all(0<=d['snap_node']<len(coords) for d in demand+hosp)))
chosen=[i for i,d in enumerate(demand) if d['snap_ok']][::200]
for i in chosen:
    # Independent forward search from a demand node cross-checks reverse searches from hospitals.
    forward=dijkstra(graph,indices=demand[i]['snap_node'],directed=True)
    np.testing.assert_allclose(forward[[h['snap_node'] for h in hosp]],matrix[i],rtol=1e-12,atol=1e-10)
check('Independent forward routing reproduces stored hospital travel times for sampled origins',True)
out={'checks':len(checks),'sampled_origins':len(chosen),'results':checks};(ROOT/'outputs/InterComm_Final/validation/verification_graphe.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out))
