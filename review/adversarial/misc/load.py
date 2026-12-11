import json, numpy as np, os, glob
ROOT="/home/hlamm/Desktop/QC/discrete_gates/s108_qudits/denis_data/Data and codes"
def target(path):
    d=json.load(open(path)); return np.array(d["real"])+1j*np.array(d["imag"]), d["metadata"]
def circuit(path):
    d=json.load(open(path)); return d["gates"], d["metadata"]
def perm(T, tol=1e-6):
    """return pi with T|a> = phase |pi(a)>, or None"""
    n=T.shape[0]; pi=[]
    for a in range(n):
        col=np.abs(T[:,a]); j=int(np.argmax(col))
        if abs(col[j]-1)>tol: return None
        pi.append(j)
    return pi
