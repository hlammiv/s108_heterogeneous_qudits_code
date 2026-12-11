"""M8: metadata index of archive circuits (no recomputation) + plotted-point matching."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import glob,json,csv,numpy as np
from load import ROOT
BASE="/home/hlamm/Desktop/QC/discrete_gates/s108_qudits"
circs=[]
for f in glob.glob(BASE+"/denis_data/**/circuit*.json",recursive=True):
    if ".ipynb_checkpoints" in f: continue
    try: m=json.load(open(f))["metadata"]
    except Exception as e: print("unreadable",f,e); continue
    d=os.path.dirname(f); tg=glob.glob(d+"/target*.json")
    tN=json.load(open(tg[0]))["metadata"].get("N") if tg else None
    circs.append(dict(path=os.path.relpath(f,ROOT),F=m.get("fidelity"),L=m.get("n_layers"),N=m.get("N"),tN=tN,ntg=len(tg)))
print("circuit files:",len(circs))
stale=[c for c in circs if c["tN"]!=c["N"]]
print("target N != circuit N:",len(stale)); 
for c in stale[:60]: print("   ",c["path"],"N",c["N"],"target N",c["tN"])
json.dump(circs,open(os.path.join(os.path.dirname(__file__),"circ_index.json"),"w"),indent=0)
# plotted points
pts=[]
for f in glob.glob(BASE+"/plots/data/*.csv"):
    for row in csv.reader(l for l in open(f) if not l.startswith("#")):
        if row and row[0]!="series": pts.append((os.path.basename(f),row[0].strip(),int(row[1]),float(row[2])))
print("plotted points:",len(pts))
Fs=np.array([c["F"] for c in circs if c["F"] is not None])
un=[]
for p in pts:
    hit=[c for c in circs if c["F"] is not None and abs(c["F"]-p[3])<1e-12]
    if not hit: un.append(p)
print("plotted points with no circuit whose stored F equals it (|dF|<1e-12):",len(un))
for p in un:
    near=sorted(circs,key=lambda c:abs((c["F"] or 9)-p[3]))[0]
    print("   ",p,"| nearest stored:",near["F"],near["path"])
