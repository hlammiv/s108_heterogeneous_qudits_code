import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import glob, numpy as np
from load import *; from circ import *
B=os.path.join(ROOT,"Calcolo_inversa")
Tc,_=target(B+"/Calcolo coniugata/10/target_su27.json")
Tic,_=target(B+"/calcolo inversa della coniugata/10/target_su27.json")
print("Tic == Tc^dagger:",np.allclose(Tic,Tc.conj().T))
# exactness of inversion trick, on a random-ish circuit
gs,_=circuit(B+"/Calcolo coniugata/30/circuit_su27.json")
U=build(gs); Ui=build(invert(gs))
print("inverted circuit == U^dagger exactly (full N_phys):",np.max(abs(Ui-U.conj().T)), " U unitary:",np.max(abs(U@U.conj().T-np.eye(len(U)))))
# wrong variants for the record
def inv_noneg_disp(g):
    o=invert(g); return [x if x["type"]=="snap" else {**x,"amplitude":{"re":-x["amplitude"]["re"],"im":-x["amplitude"]["im"]}} for x in o]
def inv_conj_disp(g):  # negate snap, conjugate (not negate) xi
    o=invert(g); return [x if x["type"]=="snap" else {**x,"amplitude":{"re":-x["amplitude"]["re"],"im":x["amplitude"]["im"]}} for x in o]
for name,f in [("snap neg, disp not negated",inv_noneg_disp),("disp conj instead of neg",inv_conj_disp)]:
    print(f"   variant {name}: max|.-U^dag| =",np.max(abs(build(f(gs))-U.conj().T)))
print("\nfolder, layers, stored F, my F vs own target, inverted-circuit F vs 'inversa della coniugata' target")
for sub in ["Calcolo coniugata","calcolo inversa della coniugata"]:
    rows=[]
    for f in glob.glob(B+"/"+sub+"/*/circuit_su27.json"):
        g,m=circuit(f); T,_=target(os.path.join(os.path.dirname(f),"target_su27.json"))
        U=build(g); rows.append((m["n_layers"],os.path.basename(os.path.dirname(f)),m["fidelity"],fid(T,U),fid(Tic,build(invert(g)))))
    for r in sorted(rows): print(f"  {sub[:22]:22s} {r[1]:8s} L={r[0]:3d} stored={r[2]:.6f} mine={r[3]:.6f} inv-vs-Tic={r[4]:.6f}")
