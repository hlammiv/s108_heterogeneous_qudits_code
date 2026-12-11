"""Exact budget DP for Table I and the Trotter step, from fid_scan.csv (our own fidelities).

Run from s108_qudits (after fid_scan.py):  python3 -I review/adversarial/table1/budget_dp.py
  (original check of the 35-level numbers -> budget_dp.out; needs the old derive_costs.out)
  python3 -I review/adversarial/table1/budget_dp.py --f120   (check of the 120-level derive_costs.out -> budget_dp_120.out)
DP over integer total layers: best[n] = min sum_i (1-F_i) over all copies with sum_i n_i = n (no discretization
of the infidelity).  Answer = min n with best[n] <= eps (+ exact SNAP layers).
"""
import csv, pathlib, re
from collections import Counter, defaultdict
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROWS = list(csv.DictReader(open(HERE / "fid_scan.csv")))
EPS = (0.1, 0.01, 0.001)

# derive_costs.py source rule (first non-empty source; "best" = merged), restated as (piece -> allowed src tags)
CLAIMED_SRC = {"CUCONJ": {"rj"}, "INV27": {"rj"}, "INV4": {"archive"}, "MP": {"rj", "archive"}, "MQ": {"rj", "archive"},
               "MR": {"rj", "archive"}, "X4": {"local"}, "X4SQ": {"archive"}, "FFT_Z3": {"rj", "rf", "archive"},
               "T27": {"rj", "rf"}, "DFT27": {"rj", "rf"}, "T54": {"rj", "rf"}, "H54": {"archive"}, "HS": {"archive"},
               "LU": {"rj", "rf"}, "LV": {"rj"}, "LVB": {"rj"}}
# archive circuits whose stored target is not the needed unitary (derive_costs drops them; so do we)
BAD_ARCH = {"INV27", "LV", "LVB"}


def table(metric="F_stored", srcs="claimed", trunc="rc"):
    """-> piece -> sorted [(L, F)] (max F per depth).  trunc: 'rc' drop gap>1e-3 only for recompiled sources
    (derive_costs rule), 'all' drop for every source, 'none'."""
    out = defaultdict(dict)
    for r in ROWS:
        p, s = r["piece"], r["src"]
        if p not in CLAIMED_SRC: continue
        if srcs == "claimed" and s not in CLAIMED_SRC[p]: continue
        if s == "archive" and p in BAD_ARCH: continue
        gap = float(r["F_stored"]) - float(r["F120"])
        if gap > 1e-3 and (trunc == "all" or (trunc == "rc" and s in ("rj", "rf", "rfseed"))): continue
        L, F = int(r["L"]), float(r[metric])
        out[p][L] = max(out[p].get(L, 0.0), F)
    return {p: sorted(d.items()) for p, d in out.items()}


PRIM = {"U_-1": (Counter(INV27=1, CUCONJ=1, INV4=1), 0),
        "U_x": (Counter(CUCONJ=1, MP=2, MQ=2, MR=2, X4=1, X4SQ=1), 2),
        "U_F": (Counter(FFT_Z3=1, T27=1, DFT27=1, T54=1, H54=1, LU=1, LV=1, LVB=1, HS=1), 6),
        "U_phase": (Counter(), 4), "U_Tr": (Counter(), 4)}


def solve(copies, exact, eps, tab):
    items = []
    for p, k in copies.items():
        items += [p] * k
    if not items: return exact, Counter(), 0.0
    maxn = sum(max(L for L, _ in tab[p]) for p in items)
    best = np.full(maxn + 1, np.inf); best[0] = 0.0; back = []
    for p in items:
        new = np.full(maxn + 1, np.inf); arg = np.full(maxn + 1, -1)
        for j, (L, F) in enumerate(tab[p]):
            cand = np.full(maxn + 1, np.inf); cand[L:] = best[:maxn + 1 - L] + (1 - F)
            m = cand < new; new[m] = cand[m]; arg[m] = j
        back.append(arg); best = new
    ok = np.nonzero(best <= eps)[0]
    if not len(ok): return None, None, float(sum(min(1 - F for _, F in tab[p]) for p in items))
    n = int(ok[0]); inf = best[n]; choice = Counter()
    for p, arg in zip(reversed(items), reversed(back)):
        L = tab[p][arg[n]][0]; choice[(p, L)] += 1; n -= L
    assert n == 0
    return int(ok[0]) + exact, choice, float(inf)


def combine(spec):
    cp, ex = Counter(), 0
    for name, mult in spec:
        c, e = PRIM[name]
        for p, k in c.items(): cp[p] += k * mult
        ex += e * mult
    return cp, ex


PLAQ = [("U_-1", 6), ("U_x", 6), ("U_Tr", 1), ("U_F", 8), ("U_phase", 4)]
LINK = [("U_F", 2), ("U_phase", 1)]
CLAIM = {"U_-1": (32, 46, 62), "U_x": (129, 171, 253), "U_F": (77, 99, 127), "U_phase": (4, 4, 4), "U_Tr": (4, 4, 4),
         "plaquette step": (2254, 3362, None), "per link": (168, 220, 307)}


def report(label, tab, verbose=False):
    print(f"\n=== {label}")
    res = {}
    for nm in PRIM:
        row = []
        for e in EPS:
            tot, ch, inf = solve(*PRIM[nm], e, tab)
            row.append(tot)
            if verbose and ch:
                print(f"   {nm:6s} eps={e:<6g} {tot:4d}  sum(1-F)={inf:.5f}  " +
                      ", ".join(f"{k}x{p}@{L}" for (p, L), k in sorted(ch.items())))
        res[nm] = tuple(row)
    for nm, spec in (("plaquette step", PLAQ), ("per link", LINK)):
        cp, ex = combine(spec); row = []
        for e in EPS:
            tot, ch, inf = solve(cp, ex, e, tab)
            row.append(tot)
            if tot is None:
                print(f"   {nm}: eps={e:g} infeasible, floor sum min(1-F) = {inf:.3e}")
            elif verbose and nm == "plaquette step":
                print(f"   {nm} eps={e:<6g} {tot}  sum(1-F)={inf:.5f}  " + ", ".join(f"{k}x{p}@{L}" for (p, L), k in sorted(ch.items())))
        res[nm] = tuple(row)
    for nm, row in res.items():
        flag = "" if row == CLAIM[nm] else f"   <-- differs from claim {CLAIM[nm]}"
        print(f"   {nm:15s} {row}{flag}")
    return res


def parse_dc():
    """derive_costs.out sections 1, 9, 10 -> (per-depth F, {row: (n0.1, n0.01, n0.001)})."""
    out = (HERE.parents[2] / "analysis/resources/derive_costs.out").read_text()
    sec1 = out.split("2. Group formulas")[0]
    perdepth = {m.group(1): {int(a): float(b) for a, b in re.findall(r"(\d+):([\d.]+)", m.group(2))}
                for m in re.finditer(r"^\s+(\w+)\s+N=\s*\d+.*?depths/F: ([^\n]+)", sec1, re.S | re.M)}
    sec9 = out.split("9. Table I")[1].split("provisional pieces")[1].split("paper Table I")[0]
    num = lambda x: None if x in ("None", "infeasible") else int(x)
    claim = {}
    for nm in PRIM:
        m = re.search(rf"^\s+{re.escape(nm)}\s+(\S+)\s+(\S+)\s+(\S+)", sec9, re.M); claim[nm] = tuple(num(x) for x in m.groups())
    sec10 = out.split("10. One Trotter step")[1].split("11. Reproducing")[0]
    claim["plaquette step"] = tuple(num(re.search(rf"one plaquette, 4 links.*budget {e:<6g}: (\S+) layers", sec10).group(1)) for e in EPS)
    m = re.search(r"per link .*eps=0.1: (\S+)\s+eps=0.01: (\S+)\s+eps=0.001: (\S+)", sec10)
    claim["per link"] = tuple(num(x) for x in m.groups())
    return perdepth, claim


def main120():
    """Check of derive_costs.py at 120 levels (recompile_joint selected by F120, no truncation-gap rule)."""
    claimed, claim = parse_dc()
    CLAIM.clear(); CLAIM.update(claim)
    tab = table(metric="F120", trunc="none")
    print("per-depth F120 vs derive_costs.out section 1 (printed to 5 decimals; flag |diff| > 6e-6):")
    nflag = 0
    for p, d in claimed.items():
        if p not in tab: continue
        mine = dict(tab[p])
        for L, F in d.items():
            if L not in mine: print(f"   {p} L={L}: claimed {F} but no circuit in our scan"); nflag += 1
            elif abs(mine[L] - F) > 6e-6: print(f"   {p} L={L}: claimed {F:.5f} ours {mine[L]:.6f}"); nflag += 1
        for L in mine:
            if L not in d: print(f"   {p} L={L}: in our scan ({mine[L]:.5f}) but not in claimed list"); nflag += 1
    print(f"   {nflag} discrepancies")
    print("derive_costs.out (120 levels):", claim)
    report("G. F at 120 levels, derive_costs sources, no gap rule (= derive_costs.py now)", tab, verbose=True)
    report("H. F at 120 levels, all sources merged (incl. recompile_fft seeds), no gap rule", table(metric="F120", srcs="all", trunc="none"))
    for e in EPS:
        cp, ex = combine([("U_-1", 4), ("U_x", 6), ("U_Tr", 1), ("U_F", 8), ("U_phase", 4)])
        print(f"   plaquette with 4 U_-1 (uncompute with U_x^dag) eps={e:g}: {solve(cp, ex, e, tab)[0]}")
    for e in EPS:
        cp, ex = combine([("U_-1", 6), ("U_x", 6), ("U_Tr", 1), ("U_F", 4), ("U_phase", 2)])
        print(f"   2+1D periodic, per site (2 links + 1 plaquette) eps={e:g}: {solve(cp, ex, e, tab)[0]}")


if __name__ == "__main__" and "--f120" in __import__("sys").argv:
    main120()
elif __name__ == "__main__":
    # first: compare our per-depth F with derive_costs.out section 1
    out = (HERE.parents[2] / "analysis/resources/derive_costs.out").read_text()
    sec1 = out.split("2. Group formulas")[0]
    claimed = {}
    for m in re.finditer(r"^\s+(\w+)\s+N=\s*\d+.*?depths/F: ([^\n]+)", sec1, re.S | re.M):
        claimed[m.group(1)] = {int(a): float(b) for a, b in re.findall(r"(\d+):([\d.]+)", m.group(2))}
    tab = table()
    print("per-depth F vs derive_costs.out section 1 (printed to 5 decimals; flag |diff| > 6e-6):")
    nflag = 0
    for p, d in claimed.items():
        if p not in tab: continue
        mine = dict(tab[p])
        for L, F in d.items():
            if L not in mine: print(f"   {p} L={L}: claimed {F} but no circuit in our scan"); nflag += 1
            elif abs(mine[L] - F) > 6e-6: print(f"   {p} L={L}: claimed {F:.5f} ours {mine[L]:.6f}"); nflag += 1
        for L in mine:
            if L not in d: print(f"   {p} L={L}: in our scan ({mine[L]:.5f}) but not in claimed list"); nflag += 1
    print(f"   {nflag} discrepancies")
    report("A. claimed rule: F at stored dim, derive_costs sources, gap>1e-3 dropped for recompiled circuits", tab, verbose=True)
    report("B. same, but F at 120 levels (physical)", table(metric="F120"), verbose=True)
    report("C. F at stored dim, gap>1e-3 dropped for every source (archive/local too)", table(trunc="all"))
    report("D. all sources merged (incl. recompile_fft V/Vbar/seeds, archive LV/LVB excluded), rc gap rule", table(srcs="all"))
    report("E. all sources merged, F at 120, no gap rule", table(metric="F120", srcs="all", trunc="none"))
    # alternative plaquette accounting: U_x^dag (inverted U_x circuit, same cost) for the uncompute -> 4 U_-1
    tab = table()
    for e in EPS:
        cp, ex = combine([("U_-1", 4), ("U_x", 6), ("U_Tr", 1), ("U_F", 8), ("U_phase", 4)])
        print(f"   plaquette with 4 U_-1 (uncompute with U_x^dag) eps={e:g}: {solve(cp, ex, e, tab)[0]}")
    for e in EPS:
        cp, ex = combine([("U_-1", 6), ("U_x", 12), ("U_Tr", 1), ("U_F", 2)])
        print(f"   coauthor counts {{U_-1 6, U_x 12, U_F 2, U_Tr 1}} eps={e:g}: {solve(cp, ex, e, tab)[0]}")
    for e in EPS:
        cp, ex = combine([("U_-1", 6), ("U_x", 6), ("U_Tr", 1), ("U_F", 4), ("U_phase", 2)])
        print(f"   2+1D periodic, per site (2 links + 1 plaquette) eps={e:g}: {solve(cp, ex, e, tab)[0]}")
    # sensitivity: exact phase-fix SNAPs set to 0 (absorbed into the controlled pieces' own last SNAP)
    PRIM["U_x"] = (PRIM["U_x"][0], 0); PRIM["U_F"] = (PRIM["U_F"][0], 4)
    report("F. claimed rule, phase-fix SNAP layers absorbed (U_x exact 0, U_F exact 4)", tab)
