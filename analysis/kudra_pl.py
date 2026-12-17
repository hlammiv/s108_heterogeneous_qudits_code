"""Error per SNAP-D layer p_L inferred from the measured state fidelities of Kudra et al. (RF-11, round 45).

Source: M. Kudra et al., PRX Quantum 3, 030301 (2022), arXiv:2111.07965, Table I (measured column).
Each state is prepared with N_D displacements and N_S SNAP gates; F is the measured state fidelity.
We take (1 - F)/N_S as the error per SNAP gate (with its displacement) for every state with N_S >= 1.
This puts all of the error (displacements, state preparation and measurement included) on the SNAP
layers, so it is an upper estimate of the error per layer at these photon numbers (<n> ~ 2).
The paper quotes the median, 3.5e-2.  The mean and the pooled ratio sum(1-F)/sum(N_S) are printed
for comparison.  Note: the |Psi_i> rows are intermediate states of the binomial-state sequence,
so they are not independent of the binomial row.
Run from s108_qudits:  python3 analysis/kudra_pl.py"""
import statistics

# state, N_D, N_S, F (experiment), F (theory)    -- Kudra et al., Table I
TABLE1 = [
    ("Fock |2>",        3, 2, 0.99, 0.97),
    ("binomial",        3, 2, 0.94, 0.97),
    ("cat",             3, 2, 0.96, 0.97),
    ("GKP",             4, 3, 0.94, 0.93),
    ("cubic phase",     3, 3, 0.87, 0.92),
    ("Psi_1 = D|0>",    1, 0, 0.99, 0.99),
    ("Psi_2 = S D|0>",  1, 1, 0.96, 0.98),
    ("Psi_3",           2, 1, 0.95, 0.98),
    ("Psi_4",           2, 2, 0.92, 0.97),
]

rows = [(s, nd, ns, f) for s, nd, ns, f, _ in TABLE1 if ns >= 1]
per = [(1 - f) / ns for _, _, ns, f in rows]
print(f"{'state':16s} N_D N_S    F   (1-F)/N_S")
for (s, nd, ns, f), p in zip(rows, per):
    print(f"{s:16s} {nd:3d} {ns:3d} {f:5.2f}   {p:.4f}")
print(f"states with N_S >= 1: {len(per)}")
print(f"median (1-F)/N_S    : {statistics.median(per):.4f}   <- p_L quoted in Sec. XI")
print(f"mean   (1-F)/N_S    : {statistics.mean(per):.4f}")
print(f"range               : {min(per):.4f} - {max(per):.4f}")
print(f"pooled sum(1-F)/sum(N_S): {sum(1 - f for *_, f in rows) / sum(ns for _, _, ns, _ in rows):.4f}")
assert abs(statistics.median(per) - 0.035) < 1e-12
