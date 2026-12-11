"""Compile the small pieces that have no data in the archive:
  X7^k (k = 1, 2, 3) on |c>_7   (trace gate; X7^{7-k} = (X7^k)^dagger is the inverted circuit, same depth and F)
  X4   (+1 mod 4) on |b>_4      (SUM on Z4 needs +1, +2, +3; the archive has only +2 (cd_ab) and the XOR-1 'ba_dc')
  X4^2 (+2 mod 4) on |b>_4      (round 13: recompiled; the archive cd_ab circuit at L = 5 has 1 - F = 0.9)
  INV4 (b -> -b mod 4), Hbhi (H on b_hi), Hblo (H on b_lo) on |b>_4: round 13, depths past the archive's last depth
Compiler: ~/Desktop/efficent_gates/sun_sd_compiler GuardLevelCompiler, n_guard=8, seed=42, F=(|Tr(U^dag V)|/N)^2.
Usage: recompile_fft/venv/bin/python analysis/resources/compile_powers.py NAME L [SEED [INIT_SCALE]]
       (writes compiled/NAME_L{L}_s{SEED}_i{INIT_SCALE}.json; derive_costs.py keeps the best run per (NAME, L)).
Default SEED=42, INIT_SCALE=0.02 (compiler default).  A pure shift has Tr = 0, so the near-identity start has zero
gradient of the infidelity; some (k, L) need other seeds or a larger INIT_SCALE to leave that saddle.
"""
import json, os, sys, pathlib
import numpy as np
sys.path.insert(0, os.path.expanduser("~/Desktop/efficent_gates/sun_sd_compiler"))
import jax
jax.config.update("jax_enable_x64", True)
from snap_displacement_compiler import GuardLevelCompiler, circuit_matrix  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "compiled"


def shift(d, k):
    return np.roll(np.eye(d), k, axis=0)          # |j> -> |j+k mod d>


_Hd = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
TARGETS = {"X7^1": shift(7, 1), "X7^2": shift(7, 2), "X7^3": shift(7, 3), "X4^1": shift(4, 1), "X4^2": shift(4, 2),
           "INV4": np.eye(4)[[0, 3, 2, 1]], "Hbhi": np.kron(_Hd, np.eye(2)), "Hblo": np.kron(np.eye(2), _Hd)}

if __name__ == "__main__":
    name, L = sys.argv[1], int(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 42
    init = float(sys.argv[4]) if len(sys.argv) > 4 else 0.02
    U = TARGETS[name]
    gates, info = GuardLevelCompiler(n_guard=8, n_layers=L, seed=seed, init_scale=init, verbose=False).compile(U)
    V = circuit_matrix(gates)
    N = U.shape[0]
    F = (abs(np.trace(U.conj().T @ V[:N, :N])) / N) ** 2
    rec = dict(piece=name, n_layers=L, fidelity=float(F), leakage=float(info["leakage"]),
               compiler=f"GuardLevelCompiler(n_guard=8, seed={seed}, init_scale={init})", seed=seed, init_scale=init,
               gates=[{"type": "snap", "phases": list(map(float, g.phases))} if hasattr(g, "phases")
                      else {"type": "disp", "amplitude": [g.amplitude.real, g.amplitude.imag]} for g in gates])
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name.replace('^', 'p')}_L{L}_s{seed}_i{init:g}.json").write_text(json.dumps(rec))
    print("DONE", name, L, seed, init, F, info["leakage"])
