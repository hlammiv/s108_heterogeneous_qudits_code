"""Independent SNAP/displacement circuit evaluator (own implementation)."""
import numpy as np
from scipy.linalg import expm
def snap(ph): return np.diag(np.exp(1j*np.asarray(ph)))
def disp(xi,n):
    a=np.diag(np.sqrt(np.arange(1,n)),1).astype(complex)
    return expm(xi*a.conj().T-np.conj(xi)*a)
def gate_mat(g):
    if g["type"]=="snap": return snap(g["phases"])
    xi=g["amplitude"]["re"]+1j*g["amplitude"]["im"]; return disp(xi,g["dim"])
def build(gates):
    """gates[0] acts first: U = G_k ... G_1"""
    U=None
    for g in gates:
        M=gate_mat(g); U=M if U is None else M@U
    return U
def fid(T,U):
    N=T.shape[0]; return (abs(np.trace(T.conj().T@U[:N,:N]))/N)**2
def invert(gates):
    """reverse order, negate SNAP phases and displacement amplitudes"""
    out=[]
    for g in reversed(gates):
        if g["type"]=="snap": out.append({"type":"snap","phases":[-x for x in g["phases"]],"dim":len(g["phases"])})
        else: out.append({"type":"disp","amplitude":{"re":-g["amplitude"]["re"],"im":-g["amplitude"]["im"]},"dim":g["dim"]})
    return out
