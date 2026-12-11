# Σ(36×3) on qudits — figures

Every figure in `paper/main.tex` is produced by a script or source file in this folder.
`main.tex` finds the outputs through `\graphicspath{{../figures/}}`.

```
make all        # plots + circuits + paper/main.pdf
make plots      # python3 plots/fig_*.py      -> figures/infid_*.pdf (+ .png previews)
make circuits   # circuits/build.sh           -> figures/circ_*.pdf
make figs       # copy new figure builds into paper/ (never overwrites a differing repo copy unless FORCE=1)
make paper      # figs, then latexmk in paper/
make pull       # git pull in paper/
make push MSG="..."  # commit + push paper/ to GitHub
```
You need python3 with matplotlib (no LaTeX needed for the plots), plus pdflatex with quantikz for the circuits.

## Data plots (`plots/`)
| Script | Data | Output | LaTeX label |
|---|---|---|---|
| `fig_inverse_generalized.py` | `data/inverse_generalized.csv` | `infid_inverse.pdf` | `fig:infid_inverse` |
| `fig_fft_delta27.py` | `data/fft_delta27.csv` | `infid_fft_delta27.pdf` | `fig:infid_fft_delta27` |
| `fig_fft_delta54.py` | `data/fft_delta54.csv` | `infid_fft_delta54.pdf` | `fig:infid_fft_delta54` |
| `fig_fft_sigma108.py` | `data/fft_sigma108.csv` | `infid_fft_sigma108.pdf` | `fig:infid_fft_sigma108` |
| `fig_multiplication.py` | `data/multiplication.csv` | `infid_multiplication.pdf` | `fig:infid_multiplication` |
| `fig_trace.py` | `data/trace.csv` | `infid_trace.pdf` | `fig:infid_trace` |

**FFT CSVs are generated.** `fft_delta27/54/sigma108.csv` are written by `python3 -I plots/data/build_fft_csvs.py` (best verified circuit per depth for the corrected stage targets, from recompile_fft/, recompile_joint/ and the archive where its target is right; 120-level check). Rerun it instead of editing those three by hand.

**Adding new data.** Append rows `series,n_gates,fidelity` to the CSV. Store the fidelity F; the scripts plot 1−F. To add a new series, use a new `series` key, then add `(key, label)` or `(key, label, color_index)` to `SERIES` at the top of the script.

**Style.** `plots/paper_style.py` holds the style, copied from `~/Desktop/QC/ite_epoqs`:
- Computer Modern through mathtext (no usetex), 9 pt text.
- Okabe-Ito palette `OI` and marker cycle `MARKERS`, with open markers.
- Figures are drawn at 3.4 in, the width of one revtex column, and included at `\linewidth`, so nothing is rescaled.

The original notebooks (`*.ipynb`) are kept for reference. The CSVs were copied from their arrays.

## Circuits (`circuits/`)
Each circuit is a standalone quantikz file that inputs `common_preamble.tex`, following the S648 conventions:
- Wire subscripts give the qudit dimension.
- `\vctrl{v}` (black disc) is a control on level v.
- `\ctrl{}` is a register-level control.
- Each stage is a colored dashed `\gategroup`.

Stage colors match the corresponding series in the plots:
- blue: conjugation / FFT_Z3
- vermilion: twiddle / U⁻¹₂₇
- green: DFT / U⁻¹₄
- orange: V
- pink: V̄
- yellow: phase Φ

| File | What it shows |
|---|---|
| `circ_uconj`, `circ_uconj_inv`, `circ_uinv_d27` | Pieces of the inverse gate on \|a⟩₂₇ (were inline quantikz) |
| `circ_mult_decomp`, `circ_sum_d4`, `circ_mult_d27`, `circ_mult_full` | Multiplication gate (were inline quantikz) |
| `circ_fft_*_qutrit*` | Redraws of the raster `pastedimage.eps`, `delta.eps`, `sigma108.eps` |
| `circ_fft_*_qudit` | **New:** the same FFTs on the \|a⟩₂₇\|b⟩₄ qudit register |
| `circ_inverse_full`, `circ_trace`, `circ_snap_displacement` | **New:** full 𝒰₋₁, trace gate, SNAP+D compilation ansatz |

The new captions in `main.tex` are tagged `\Denis{check caption}`. Items still open are tagged `\Denis{...}`.

## Overleaf and GitHub
`paper/` is a git clone of the private repo `github.com/hlammiv/s108_heterogeneous_qudits`. That repo is linked to the Overleaf project "Draft: large gauge group via large dimensional qudits" through Overleaf's GitHub integration. The sync is not automatic in either direction:

- **Overleaf to local:** in Overleaf, open Integrations (left rail) > GitHub > **Push Overleaf changes to GitHub**. Then run `make pull` here.
- **Local to Overleaf:** run `make push MSG="what changed"` here. Then in Overleaf, Integrations > GitHub > **Pull GitHub changes into Overleaf**.

Push or pull before switching sides to avoid merge conflicts. The old pre-GitHub copy of the paper (EPS files, `complementary.tex`, `old_stuff.tex`) is in `archive_paper_pre_github/`.
