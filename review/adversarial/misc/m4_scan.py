import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys, glob, os, numpy as np, hashlib
from load import *
base=os.path.join(ROOT,"Calcolo_inversa")
for f in sorted(glob.glob(base+"/**/target*.json",recursive=True)):
    if ".ipynb_checkpoints" in f: continue
    T,m=target(f); pi=perm(T)
    h=hashlib.md5(np.round(T,8).tobytes()).hexdigest()[:8]
    print(os.path.relpath(f,base), T.shape[0], h, "perm" if pi else "nonperm", pi if pi and T.shape[0]<=27 else "")
