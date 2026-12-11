"""M9: recompute minimizzazione.ipynb cell-28 objective for the printed index choice (cell 30)."""
import sys,os,json,ast,re
import numpy as np
NB="/home/hlamm/Desktop/QC/discrete_gates/s108_qudits/denis_data/Data and codes/minimizzazione.ipynb"
cells=[''.join(c['source']) for c in json.load(open(NB))['cells']]
data={}
for s in cells[1:22]:
    for k,v in re.findall(r"^(a\d+|b\d+f)=np\.array\((\[[^\]]*\])",s,re.M): data[k]=np.array(ast.literal_eval(v),float)
xs,ys=[],[]
for n in range(1,20):
    a=data[f"a{n}"]; b=1-data[f"b{n}f"]; m=b<0.1; xs.append(a[m]); ys.append(b[m])
w=[24,6,6,12,12,12,2,2,2,2,2,2,2,2,2,1,24,24,72]
# confirm weights by parsing cell 28
expr=re.search(r"parametro=(.*)",cells[28]).group(1)
parsed=[int(t[0] or 1) for t in re.findall(r"(?:(\d+)\*)?v\[(\d+)\]\[\w+\]",expr)]
print("cell-28 weights parsed:",parsed, "constant term '+24' present:", expr.strip().endswith("+24") ,"| expr tail:",expr[-40:])
assert parsed==w
idx=[1,2,2,2,1,2,2,1,2,1,2,2,1,0,2,1,2,2,2]
inf=sum(wi*ys[i][j] for i,(wi,j) in enumerate(zip(w,idx)))
gates=sum(wi*xs[i][j] for i,(wi,j) in enumerate(zip(w,idx)))
print("weighted infidelity for printed indices:",inf,"(printed 0.09998785171241298)")
print("sum w*n:",gates, "  sum n (unweighted):",sum(xs[i][j] for i,j in enumerate(idx)))
print("chosen layers per piece:",[int(xs[i][j]) for i,j in enumerate(idx)])
# is the printed choice the maximiser below 0.1 (as cell 28 searches)? brute force via DP-ish enumeration is 1e9; use meet-in-middle
import itertools
best=(0,None)
half=9
def combos(rng):
    out=[]
    for c in itertools.product(*[range(len(ys[i])) for i in rng]):
        out.append((sum(w[i]*ys[i][k] for i,k in zip(rng,c)),c))
    return out
L=combos(range(0,half)); R=combos(range(half,19))
R.sort(); rv=np.array([r[0] for r in R])
for lv,lc in L:
    k=np.searchsorted(rv,0.1-lv,side='left')-1
    if k>=0 and lv+rv[k]>best[0]: best=(lv+rv[k],lc+R[k][1])
print("max weighted infidelity < 0.1:",best[0],"indices",list(best[1]))
# alternative weights: trace X7 weight 1 -> 72, Uconj^-1 72 -> 6 (cell 33)
for name,ww in [("trace weight 72",w[:15]+[72]+w[16:]),("Uconj^-1 weight 6",w[:18]+[6])]:
    print(name,": weighted infid of printed choice",sum(wi*ys[i][j] for i,(wi,j) in enumerate(zip(ww,idx))))
