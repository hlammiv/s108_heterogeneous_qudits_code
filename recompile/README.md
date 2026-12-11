# Sigma(36x3) single-qudit (d=27) permutation recompiles

Recompiled on lenore (Dec 2026) with exactly the coauthor's compiler settings. The template is
`denis_data/.../Calcolo_inversa/Calcolo coniugata/70/run_su27.py`, and `snap_displacement_compiler.py` is
byte-identical to it (md5 59fb5a0a...). Only `n_layers` (both occurrences) was changed between runs.

Settings: GuardLevelCompiler, n_guard=8 (N_phys=35), lam_leak=2.0, lam_amp=0.02, iters_per_layer=150,
final_adam_iters=2000, lbfgs_iters=3000, compiler seed = default 0 (the script's SEED=42 is only written
to metadata, as in the original). JAX 0.12.1, numpy 2.5.5, scipy 1.18.1, CPU, JAX_ENABLE_X64=1, one thread
per run (XLA/OMP/BLAS single-threaded), pinned to one CPU, nice 10.

Targets: 27x27 permutation P with P[f(a),a]=1, a = 9p+3q+r labels h = w^p C^q E^r (see make_targets.py).
- inv_a      : h -> h^-1, (p,q,r) -> (2p+qr, 2q, 2r). det P = -1, so the run log's "SU check" prints False (harmless).
- conj_a     : h -> V h V^-1 = w^{p+2qr} C^{2r} E^q (paper's U_conj).
- conj_inv_a : h -> V^-1 h V (= P_conj^T).
Archive check: "Calcolo coniugata" target == conj_inv_a exactly; "calcolo inversa della coniugata" target
== conj_a exactly; "Calcolo inversa" target is not h -> h^-1 (overlap |Tr(P^T U)|/27 = 0.111).

conj_inv_a: only depths 7, 10, 20 were compiled. The rest were cancelled because CONJINV comes exactly
from inverting a CONJ circuit (reverse the gates, negate the SNAP phases and displacement amplitudes).
verify.py checks this on every conj_a circuit. The result equals V_phys^dagger to 5e-15 and gives the same F
against P_conj^T.

results.csv: F = (|Tr(U^dag V_comp)|/27)^2 with V_comp = the 27x27 block of the 35-level circuit.
leakage = ||V_phys[27:, :27]||_F^2. Both were recomputed by verify.py from circuit_su27.json (by rebuilding
SNAP/displacement in N_phys) and agree with the stored metadata to within 1e-15.
n_gates = n_layers (displacements).

Wall times (single thread, s): inv 10:298 15:469 20:655 25:790 30:1008 40:1381 50:1785 60:2355 70:2261;
conj 30:957 40:1386 50:1776 60:2411 70:2552 80:1969 90:2458; conj_inv 7:239 10:298 20:661.
Each folder holds target_su27.json, run_su27.py, snap_displacement_compiler.py, circuit_su27.json, run.log.
launcher*.py / jobs*.txt are the queue scripts used on lenore.
