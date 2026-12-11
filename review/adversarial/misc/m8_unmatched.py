"""M8/M6: can any archive N=27 circuit (forward or reversed-negated) produce the 14 unmatched plotted values?"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import glob,json,numpy as np
from load import *; from circ import *
B=ROOT+"/Calcolo_inversa"
Tc,_=target(B+"/Calcolo coniugata/10/target_su27.json"); Tic,_=target(B+"/calcolo inversa della coniugata/10/target_su27.json")
Ti,_=target(B+"/Calcolo inversa/10/target_su27.json")
pts={"inv_conj":[0.5779238486549857,0.6856606038468814,0.9855097485770591,0.9694701792752798,0.990627578280889,0.9960981120786304,0.995273833592611,0.9938526151374798,0.9980917393104601,0.9994704960317042],
     "conj_a":[0.8456638405294359,0.8566337399013041],"inv_a":[0.9925897137487204]}
tg={"inv_conj":Tic,"conj_a":Tc,"inv_a":Ti}
vals=[]
for f in glob.glob(ROOT+"/**/circuit*.json",recursive=True):
    if ".ipynb_checkpoints" in f: continue
    g,m=circuit(f)
    if m.get("N")!=27: continue
    U=build(g)
    for k,T in tg.items(): vals.append((k,fid(T,U),os.path.relpath(f,ROOT)))   # inverse circuit gives the same F vs T^dagger
print("N=27 circuits evaluated:",len(vals)//3)
for k,ps in pts.items():
    for p in ps:
        alt={"inv_conj":("inv_conj","conj_a"),"conj_a":("conj_a","inv_conj"),"inv_a":("inv_a",)}[k]  # reversed circuit: F(T^dag, U^dag)=F(T,U)
        best=min((abs(v-p),v,f) for kk,v,f in vals if kk in alt)
        print(f"{k:8s} [fwd or reversed] plotted {p:.10f} | closest recomputed F vs {k} target: {best[1]:.10f} ({best[2]}) |dF|={best[0]:.2e}")
