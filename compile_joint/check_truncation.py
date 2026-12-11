"""Re-evaluate polished solutions with +30 and +60 extra Fock levels (above N_a) to
confirm F_check is converged in the truncation.  Also reports the largest Fock level
with population > 1e-6 at any layer (worst input)."""
import glob, json, sys
import numpy as np
from scipy.linalg import expm
from targets import uconj, controlled_uconj, random_controlled
from joint_snap_compiler import JointSnapVariationalCompiler, _annihilation_np

TG = {"uconj": lambda: [uconj()], "cuconj": controlled_uconj, "crand": random_controlled,
      "uconj_rand": lambda: [random_controlled()[0]]}
Ls = [int(x) for x in sys.argv[1:]] or [30, 40, 60, 90]
print("file                     F(+30)      F(+60)      max level with pop>1e-6/1e-4/1e-3"
      "   max pop above N_a (any layer, worst input)")
for f in sorted(glob.glob("results_polish/*.json")):
    r = json.load(open(f))
    if r["L"] not in Ls: continue
    T = TG[r["target"]](); nc = len(T)
    c = JointSnapVariationalCompiler(n_guard=r["g2"], n_ctrl=nc, n_layers=r["L"], verbose=False)
    p = np.load(f.replace(".json", "_params.npy"))
    F = {}
    for ex in (30, 60):
        F[ex] = c.diagnostics(p, T, extra_levels=ex)["F_check"]
    # max populated level along the circuit, big space
    Ne = c.N + 60; a = _annihilation_np(Ne)
    disp, th = c.unpack(p); maxlev = {1e-6: 0, 1e-4: 0, 1e-3: 0}; popabove = 0.0
    for b in range(nc):
        ph = np.zeros(Ne); ph[:c.N] = th[0, b]
        V = np.exp(1j * ph)[:, None] * np.eye(Ne)[:, :27]
        for l in range(r["L"]):
            V = expm(disp[l, 0] * (a.conj().T - a)) @ V
            ph = np.zeros(Ne); ph[:c.N] = th[l + 1, b]; V = np.exp(1j * ph)[:, None] * V
            pop = np.max(abs(V) ** 2, axis=1)
            for thr in maxlev:
                maxlev[thr] = max(maxlev[thr], int(np.max(np.where(pop > thr)[0])))
            popabove = max(popabove, float(np.max(np.sum(abs(V[c.N:]) ** 2, axis=0))))
    print(f"{f.split('/')[-1]:24s} {F[30]:.8f}  {F[60]:.8f}  "
          f"{maxlev[1e-6]:4d} {maxlev[1e-4]:4d} {maxlev[1e-3]:4d}   {popabove:.1e}")
