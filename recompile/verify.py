"""Rebuild each circuit from circuit_su27.json in N_phys, take the N x N block, recompute F and leakage."""
import json, sys, os, re, numpy as np
from scipy.linalg import expm
root = sys.argv[1]
def a_op(d): return np.diag(np.sqrt(np.arange(1, d, dtype=float)), k=1).astype(complex)
rows = []
for s in ["inv_a", "conj_a", "conj_inv_a"]:
    sd = os.path.join(root, s)
    if not os.path.isdir(sd): continue
    for L in sorted(os.listdir(sd), key=int):
        wd = os.path.join(sd, L); cp = os.path.join(wd, "circuit_su27.json")
        if not os.path.exists(cp): continue
        c = json.load(open(cp)); t = json.load(open(os.path.join(wd, "target_su27.json")))
        U = np.array(t["real"]) + 1j*np.array(t["imag"]); N = c["metadata"]["N"]; Np = c["metadata"]["N_phys"]
        Vp = np.eye(Np, dtype=complex); nd = 0
        for g in c["gates"]:
            if g["type"] == "snap":
                G = np.diag(np.exp(1j*np.array(g["phases"])))
            else:
                xi = complex(g["amplitude"]["re"], g["amplitude"]["im"]); a = a_op(g["dim"]); nd += 1
                G = expm(xi*a.conj().T - np.conj(xi)*a)
            Vp = G @ Vp
        Vc = Vp[:N, :N]
        F = (abs(np.trace(U.conj().T @ Vc))/N)**2; leak = np.linalg.norm(Vp[N:, :N])**2
        Fm = c["metadata"]["fidelity"]; lm = c["metadata"].get("leakage")
        m = re.findall(r"Elapsed\s+:\s+([\d.]+)s", open(os.path.join(wd, "run.log")).read())
        wall = m[-1] if m else ""
        if s == "conj_a":  # inverted circuit (reverse, negate) vs CONJINV target = P^T
            Wp = np.eye(Np, dtype=complex)
            for g in reversed(c["gates"]):
                if g["type"] == "snap": G = np.diag(np.exp(-1j*np.array(g["phases"])))
                else:
                    xi = -complex(g["amplitude"]["re"], g["amplitude"]["im"]); a = a_op(g["dim"])
                    G = expm(xi*a.conj().T - np.conj(xi)*a)
                Wp = G @ Wp
            Fi = (abs(np.trace(U @ Wp[:N, :N]))/N)**2
            print(f"   inverted conj_a/{L} vs CONJINV target: F={Fi:.10f}, ||W - V^dag||={np.abs(Wp-Vp.conj().T).max():.1e}")
        rows.append((s, int(L), F, leak, Fm, lm, nd, c["metadata"]["n_layers"], wall))
        print(f"{s:11s} L={L:>3} F={F:.10f} meta={Fm:.10f} dF={abs(F-Fm):.1e} leak={leak:.2e} meta_leak={lm:.2e} ndisp={nd} wall={wall}s")
with open(os.path.join(root, "results.csv"), "w") as f:
    f.write("series,n_gates,fidelity,leakage\n")
    for r in rows: f.write(f"{r[0]},{r[1]},{r[2]:.12f},{r[3]:.6e}\n")
