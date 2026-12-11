"""M8: recompute only the claimed failures: twiddle_108_v_inverse_gate/48, 5 stale circuits."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import glob,json,hashlib,numpy as np
from load import *; from circ import *
# unique targets by dimension
uniq={}
for f in glob.glob(ROOT+"/**/target*.json",recursive=True):
    if ".ipynb_checkpoints" in f: continue
    T,m=target(f); k=hashlib.md5(np.round(T,7).tobytes()).hexdigest()
    uniq.setdefault(k,(T,[]))[1].append(os.path.relpath(f,ROOT))
def best_targets(U,N,top=3):
    r=[]
    for k,(T,fs) in uniq.items():
        if T.shape[0]==N: r.append((fid(T,U),fs[0],len(fs)))
    return sorted(r,reverse=True)[:top]
d=ROOT+"/Calcolo_FFT_108/twiddle_108_v_inverse_gate/48"
g,m=circuit(d+"/circuit_su27.json"); T,tm=target(d+"/target_su27.json"); U=build(g)
print("v_inverse/48: stored",m["fidelity"],"| mine vs folder target",fid(T,U),"| folder target is identity?",np.allclose(T,np.eye(27)), "target desc:",tm.get("desc"))
print("   best-matching archive targets:",best_targets(U,27))
Tv,_=target(ROOT+"/Calcolo_FFT_108/twiddle_108_v_inverse_gate/10/target_su27.json")
print("   v_inverse/10 target == identity?",np.allclose(Tv,np.eye(27)), " 48-target == 10-target?",np.allclose(T,Tv))
for sub in ["1","2","4","5","6","8","8 (Copy)","10","15","20"]:
    p=ROOT+"/Calcolo_FFT_108/twiddle_108_v_inverse_gate/"+sub
    Ts,_=target(p+"/target_su27.json"); gs,ms=circuit(glob.glob(p+"/circuit*.json")[0])
    print(f"   v_inverse/{sub}: target==48-target {np.allclose(Ts,T)}  stored F {ms['fidelity']:.6f} mine {fid(Ts,build(gs)):.6f}")
print()
for rel in ["trace_gate/7","Calcolo_FFT_108/dft ququart gate hadamard/5","Calcolo Multiplication gate/multiplication_ququart_shift_ba_dc/4",
            "Calcolo_inversa/Calcolo inversa h ququart/5","Calcolo_FFT_54/dft (on ququart: Hadamard)/4"]:
    p=ROOT+"/"+rel; T,_=target(p+"/target_su27.json")
    g27,m27=circuit(p+"/circuit_su27.json"); U27=build(g27)
    print(rel,"| folder target N",T.shape[0],"| su27 circuit N",m27["N"],"stored",round(m27["fidelity"],6),
          "| best 27-dim archive target:",best_targets(U27,27,1))
    for f in sorted(glob.glob(p+"/circuit_su*.json")):
        gg,mm=circuit(f)
        if mm["N"]==T.shape[0]: print("     current",os.path.basename(f),"stored",mm["fidelity"],"mine",fid(T,build(gg)))
