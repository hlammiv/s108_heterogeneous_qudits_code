"""
run_su32.py
===========
Compiles a random SU(32) matrix into SNAP + Displacement gates using the
guard-level compiler (physically faithful leakage suppression), prints all
gate parameters, and saves both the target matrix and circuit to JSON.

Usage:
    JAX_ENABLE_X64=1 python run_su32.py

Output files:
    target_su32.json   — target SU(32) matrix (real + imag parts)
    circuit_su32.json  — compiled gate sequence with all parameters

Then verify with:
    python verify_circuit.py target_su32.json circuit_su32.json
"""

import os
os.environ["JAX_ENABLE_X64"] = "1"
import sys
import json
import time
import numpy as np

from scipy.linalg import expm

from snap_displacement_compiler import (
    GuardLevelCompiler,
    LayerwiseCompiler,
    SnapGate,
    DisplacementGate,
    random_su,
    gate_fidelity,
    circuit_matrix,
)

# ── 1. Configuration ─────────────────────────────────────────────────────────

N      = 27
SEED   = 42
METHOD = "guard_level"   # "guard_level" or "layerwise"

print(f"{'='*62}")
print(f"  SU({N}) SNAP-Displacement Compiler  [{METHOD}]")
print(f"{'='*62}\n")

# ── 2. Generate or import target ───────────────────────────────────────────────────────
matrix_path = f"target_su{N}.json"

TARGET_PATH  = sys.argv[1] if len(sys.argv) > 1 else "target_su27.json"
#print(f"\n{bar}")
print(f"  Loading target matrix from: {TARGET_PATH}")
with open(TARGET_PATH) as f:
    mat_data = json.load(f)

N    = mat_data["metadata"]["N"]
seed = mat_data["metadata"].get("seed", "?")
U    = np.array(mat_data["real"]) + 1j * np.array(mat_data["imag"])

print(f"  N = {N},  seed = {seed}")
print(f"  Unitary check : {np.allclose(U @ U.conj().T, np.eye(N), atol=1e-10)}")
print(f"  SU check (det): {abs(np.linalg.det(U) - 1) < 1e-8}")
#print(f"  Unitary check : {np.allclose(U @ U.conj().T, np.eye(N), atol=1e-4)}")
#print(f"  SU check (det): {abs(np.linalg.det(U) - 1) < 1e-2}")
# ── 3. Compile ───────────────────────────────────────────────────────────────

if METHOD == "guard_level":
    compiler = GuardLevelCompiler(
        n_guard          = 8,     # guard levels (default max(N//2,4)=16 for N=32)
        lam_leak         = 2.0,   # leakage penalty weight
        lam_amp          = 0.02,  # amplitude regularisation weight
        #n_layers=20,
        n_layers         = 15,    # ~1.5×N
        iters_per_layer  = 150,
        final_adam_iters = 2000,
        lbfgs_iters      = 3000,
        verbose          = True,
    )
else:
    compiler = LayerwiseCompiler(
        n_layers         = 15,
        #n_layers=48
        iters_per_layer  = 150,
        final_adam_iters = 2000,
        lbfgs_iters      = 3000,
        verbose          = True,
    )

t0 = time.time()
gates, info = compiler.compile(U)
elapsed = time.time() - t0

# ── 4. Summary ───────────────────────────────────────────────────────────────

# Gate dimension: N for layerwise, N_phys for guard_level
gate_dim   = gates[0].dim if isinstance(gates[0], DisplacementGate) else len(gates[0].phases)
is_guard   = gate_dim > N
N_phys     = gate_dim
k          = N_phys - N

print(f"\n{'='*62}")
print(f"  Compilation summary")
print(f"{'='*62}")
print(f"  Method              : {info['method']}")
if is_guard:
    print(f"  Guard levels (k)    : {k}  (N_phys = {N_phys})")
print(f"  Layers              : {info['n_layers']}")
print(f"  Total gates         : {info['total_gates']}")
print(f"    SNAP gates        : {info['snap_gates']}  ({gate_dim} phases each)")
print(f"    Displacement gates: {info['displacement_gates']}")
print(f"  Free parameters     : {info['n_params']}")
print(f"  SU({N}) DOF          : {N**2 - 1}")
print(f"  Fidelity            : {info['fidelity']:.10f}")
if "leakage" in info:
    print(f"  Leakage             : {info['leakage']:.2e}   (‖V[N:,:N]‖²_F)")
    print(f"  Max |ξ|             : {info['max_xi']:.4f}   (displacement amplitude)")
    print(f"  Mean |ξ|            : {info['mean_xi']:.4f}")
print(f"  Det error           : {info['det_error']:.2e}")
print(f"  Converged           : {info['converged']}")
print(f"  Elapsed             : {elapsed:.1f}s")

# Independent verification
V_phys = circuit_matrix(gates)
V_comp = V_phys[:N, :N]
fid    = gate_fidelity(U, V_comp)
print(f"\n  Verified fidelity   : {fid:.10f}")
print(f"  Max element error   : {np.max(np.abs(U - V_comp)):.2e}")
if is_guard:
    leakage = np.linalg.norm(V_phys[N:, :N]) ** 2
    print(f"  Verified leakage    : {leakage:.2e}")

# ── 5. Print all gate parameters ─────────────────────────────────────────────

print(f"\n{'='*62}")
print(f"  Gate parameters")
print(f"{'='*62}")

snap_idx = disp_idx = 0
for i, gate in enumerate(gates):
    if isinstance(gate, SnapGate):
        phases = gate.phases
        print(f"\n  [{i:03d}] SNAP #{snap_idx}  ({len(phases)} phases)")
        for row in range(0, len(phases), 8):
            chunk = phases[row:row + 8]
            fmt   = "  ".join(f"{p:+.6f}" for p in chunk)
            # Mark guard-level phases with *
            marker = " *" if is_guard and row >= N else ""
            print(f"         [{row:02d}..{row+len(chunk)-1:02d}]{marker}  {fmt}")
        snap_idx += 1
    elif isinstance(gate, DisplacementGate):
        xi = gate.amplitude
        print(f"  [{i:03d}] DISP #{disp_idx}  dim={gate.dim}  "
              f"ξ = {xi.real:+.8f} + {xi.imag:+.8f}j   "
              f"|ξ| = {abs(xi):.6f}   arg(ξ) = {np.angle(xi):.6f} rad")
        disp_idx += 1

# ── 6. Export circuit to JSON ─────────────────────────────────────────────────

print(f"\n{'='*62}")
print(f"  Exporting ...")

circuit_params = {
    "metadata": {
        **{k: (float(v) if hasattr(v, 'item') else v) for k, v in info.items()},
        "N":      N,
        "N_phys": N_phys,
        "seed":   SEED,
    },
    "gates": []
}

for gate in gates:
    if isinstance(gate, SnapGate):
        circuit_params["gates"].append({
            "type":   "snap",
            "phases": gate.phases.tolist(),
            "dim":    len(gate.phases),
        })
    elif isinstance(gate, DisplacementGate):
        circuit_params["gates"].append({
            "type": "disp",
            "amplitude": {
                "re":  gate.amplitude.real,
                "im":  gate.amplitude.imag,
                "abs": abs(gate.amplitude),
                "arg": float(np.angle(gate.amplitude)),
            },
            "dim": gate.dim,
        })

circuit_path = f"circuit_su{N}.json"
with open(circuit_path, "w") as f:
    json.dump(circuit_params, f, indent=2)
print(f"  Circuit saved to  {circuit_path}  ({len(circuit_params['gates'])} gates)")

# ── 7. Export target matrix to JSON ──────────────────────────────────────────




# ── 8. JSON round-trip verification ──────────────────────────────────────────

print(f"\n{'='*62}")
print(f"  JSON round-trip verification")
print(f"{'='*62}")

with open(circuit_path) as f:
    loaded = json.load(f)

from scipy.linalg import expm as scipy_expm

def _a(dim):
    return np.diag(np.sqrt(np.arange(1, dim, dtype=float)), k=1).astype(complex)

reloaded_gates = []
for entry in loaded["gates"]:
    if entry["type"] == "snap":
        reloaded_gates.append(SnapGate(phases=np.array(entry["phases"])))
    elif entry["type"] == "disp":
        amp = entry["amplitude"]
        reloaded_gates.append(DisplacementGate(
            amplitude=complex(amp["re"], amp["im"]),
            dim=entry["dim"],
        ))

V2_phys = circuit_matrix(reloaded_gates)
V2_comp = V2_phys[:N, :N]
fid2    = gate_fidelity(U, V2_comp)
print(f"  Fidelity after round-trip: {fid2:.10f}")
print(f"  Max element error        : {np.max(np.abs(U - V2_comp)):.2e}")
if is_guard:
    leak2 = np.linalg.norm(V2_phys[N:, :N]) ** 2
    print(f"  Leakage after round-trip : {leak2:.2e}")

print(f"\n  Done. Run: python verify_circuit.py {matrix_path} {circuit_path}\n")
