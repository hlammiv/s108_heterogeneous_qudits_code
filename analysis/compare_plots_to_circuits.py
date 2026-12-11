"""Check each plotted point (plots/data/*.csv) against the recomputed circuits (analysis/denis_circuits.csv).
For every (series, n_gates) the closest recomputed F among circuits of that gate with n_layers = n_gates is reported.
Run after verify_denis_circuits.py: python3 analysis/compare_plots_to_circuits.py"""
import csv, collections, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "plots"))
from paper_style import load_series  # noqa: E402

MAP = {  # (csv, series) -> folder prefix in the archive
    ("inverse_generalized", "conj_a"): "Calcolo_inversa/Calcolo coniugata",
    ("inverse_generalized", "inv_a"): "Calcolo_inversa/Calcolo inversa/",
    ("inverse_generalized", "inv_b"): "Calcolo_inversa/Calcolo inversa h ququart",
    ("multiplication", "inv_conj"): "Calcolo_inversa/calcolo inversa della coniugata",
    ("multiplication", "ctrl_p"): "Calcolo Multiplication gate/controlled by p",
    ("multiplication", "ctrl_q"): "Calcolo Multiplication gate/controlle by q",
    ("multiplication", "ctrl_r"): "Calcolo Multiplication gate/controlled by r",
    ("multiplication", "shift_cd_ab"): "Calcolo Multiplication gate/multiplication_ququart_shift_cd_ab",
    ("multiplication", "shift_ba_dc"): "Calcolo Multiplication gate/multiplication_ququart_shift_ba_dc",
    ("fft_delta27", "fft_z3"): "Calcolo_FFT_27/FFT_Z3",
    ("fft_delta27", "twiddle"): "Calcolo_FFT_27/Twiddle Delta27",
    ("fft_delta27", "dft"): "Calcolo_FFT_27/dft delta 27",
    ("fft_delta54", "dft"): "Calcolo_FFT_54/dft (on ququart: Hadamard)",
    ("fft_delta54", "twiddle"): "Calcolo_FFT_54/twiddle_54_ft",
    ("fft_sigma108", "dft"): "Calcolo_FFT_108/dft ququart gate hadamard",
    ("fft_sigma108", "twiddle_U"): "Calcolo_FFT_108/twiddle_108_u_gate",
    ("fft_sigma108", "twiddle_V"): "Calcolo_FFT_108/twiddle_108_v_gate",
    ("fft_sigma108", "twiddle_Vinv"): "Calcolo_FFT_108/twiddle_108_v_inverse_gate",
    ("trace", "trace"): "trace_gate/",
}
R = [r for r in csv.DictReader(open(HERE / "denis_circuits.csv")) if r["status"] == "ok"]
tally = collections.Counter(); bad = []
for (name, s), pre in MAP.items():
    x, y = load_series(name)[s]
    for n, F in zip(x, y):
        cand = [float(r["F_recomputed"]) for r in R if r["folder"].startswith(pre.rstrip("/") + "/") or r["folder"] == pre.rstrip("/")]
        cand = [float(r["F_recomputed"]) for r in R if (r["folder"] + "/").startswith(pre if pre.endswith("/") else pre + "/") and r["n_layers"] and int(r["n_layers"]) == n]
        if not cand:
            tally["no circuit"] += 1; bad.append((name, s, n, F, None)); continue
        best = min(cand, key=lambda c: abs(c - F))
        k = "match (<1e-4)" if abs(best - F) < 1e-4 else "differs"
        tally[k] += 1
        if k != "match (<1e-4)": bad.append((name, s, n, F, best))
print(dict(tally))
for b in bad: print("  %-20s %-13s n=%-4d plotted F=%.5f   circuit F=%s" % (b[0], b[1], b[2], b[3], "none" if b[4] is None else "%.5f" % b[4]))
used = {pre for pre in MAP.values()}
extra = sorted({r["folder"].split("/")[0] + "/" + r["folder"].split("/")[1] for r in R} - {p.rstrip("/") for p in used})
print("archive gates not plotted:", extra)
