# Sigma(36x3) paper markup board: how to resume

Board (private): https://claude.ai/artifact/7FRD2KqnAkFVZhpbs3Wzn9 (slug 329a29bb-330e-448b-9b3e-4fade95d9b26).
Page source: `s108_board.html`, a copy of `~/Desktop/QC/fermion_primitives/review/board/fermion_board.html` with titles changed
and three extra flags (denis, figure, script). Capabilities: db (issues and status are admin-write), room, user.

Protocol (same as the fermion and fnalqc boards):
- `issues/{id}` (Claude writes), `decisions/{id}` (the page writes), `status/board`. A decision is new when its rev equals the
  issue's rev and its `at` differs from the issue's `handled_at`. Update cards with db_write (ifVersion), never by republishing.
- Henry annotates `paper/main_draft.pdf`. `paper/main.pdf` is the fresh build. After a rebuild, copy main.pdf to main_draft.pdf (Henry, 2026-12-10), unless main_draft.pdf has annotations not yet made into cards: check its annotations first.
- `cards_r1.py` writes `out/*.json` and `hunks.json`; hunk paths are relative to `s108_qudits/`. It checks each old text occurs once
  and that no hunks overlap. `apply_cards.py ID ...` applies hunks. Question cards carry no hunks: the comment or chosen option is the
  ruling, then draft the edit as rev 2.
- Accept = apply_cards, rebuild changed circuits (`circuits/build.sh`, `./sync_figs.sh`), build the paper, check the pages,
  commit in paper/, `make push`, ask Henry to pull into Overleaf, mark the card applied with the commit.

## Round 1 (2026-12-09)
NM-01 (qudit names, options), TR-01 (trace table vs H′, options, Denis), TR-02 (trace figure 35 -> 72), TB-01 (trace row 36L+1, Denis),
TB-02 (inverse swaps 60 + 1), TB-03 (Table I / 15063 not reproducible, Denis), RP-01 (data availability), EN-01 (drafting: joint SNAP
entangling gates; compiles running on lenore, results to ../../compile_joint/). Analysis scripts in ../../analysis/.

## Round log
- 2026-12-09 round 1: accepted NM-01 (A), RP-01, TB-02, TR-02, IN-02, IN-03 → applied in commit 3b29591, marked `applied`. Later: CJ-01, IN-01, TB-01, TB-03, TR-03 (handled_at recorded).
- 2026-12-09 round 2: TR-01 rev 2 answers "which one limits the changes" with option A as three hunks (hunks under card TR-01r2 in cards_r1.py). New card CJ-02 (𝔘_conj⁻¹ by inverting 𝔘_conj circuits; total 14583 → 11653).
- 2026-12-09 round 3: CP-01 (recompile of trapped pieces → ../../recompile_joint/) running. New drafts MT-01 (methods paragraph) and EN-01 rev 2 (joint SNAP; its hunks are under key EN-01r2 in hunks.json), numbers in ⟨⟩ pending CP-01. VP-01 voice pass on the trace section (vp01_old/new.tex). Phase section passed voicecheck, no card.
- 2026-12-09 round 4: VP-01 applied (f53388f); Overleaf pulled, Denis's ack edit merged (e2bc588). CJ-01 (comment: make consistent) and IN-01 (accept) wait on CP-01. Proofread sweep: PR-01..PR-12 from cards_r4.py (hunks_r4.json, out_r4/, sidecars pr06/pr08_dup_old.tex), posted with order 31-42. Apply with apply_cards using hunks_r4.json.
- 2026-12-09 round 5: PR-01..PR-12 all accepted and applied (04e3531). Per Henry: applied/superseded cards are deleted from the board (issues + decisions); the record is git history, out/, out_r4/ and this log. Card text style from now on: one-line note; why/answer as short headed blocks with "- " bullets (the page renders both as lists).
- 2026-12-09 round 6: NT-01 (notation, cards_r7.py), VP-02..05 (voice pass, cards_r6.py), FP-02 (drop 'T_D27 most costly', cards_r5.py) posted as needs; FP-01 (FFT plots rebuilt by plots/data/build_fft_csvs.py; figures in figures/, not synced) posted as drafting until the CP-01b lenore export, then rerun build_fft_csvs.py + fig_fft_*.py. All pending hunks (48) checked: anchors unique, no overlaps.
- 2026-12-09 round 8: CP-01b exported. FFT CSVs/figures rebuilt (build_fft_csvs.py); new plots/data/build_inv_mult_csvs.py rebuilds inverse_generalized.csv and multiplication.csv (𝔘_conj = VhV⁻¹, true h⁻¹, new joint C𝔘_conj series; 120-level rule; best per depth with source). cards_r8.py → out_r8/{PL-01,FP-01}.json, hunks_r8.json: PL-01 (CJ-01 rev 4 + IN-01 rev 3 combined, one caption hunk on fig:infid_inverse) and FP-01 rev 2 (no hunks). Checked against 43 pending hunks (MT-01, EN-01r2, FP-02, VP-02..05, NT-01). Figures not synced: on accept `FORCE=1 ./sync_figs.sh` (only the five infid_inverse/multiplication/fft_* PDFs differ). Not yet posted to the board.
- 2026-12-09 applied NT-01, VP-02..05, FP-02 (paper 0b843b6; circ_uconj/uconj_inv/uinv_d27 rebuilt). Removed from board with CJ-01, IN-01 (superseded by PL-01). Posted PL-01 rev 1 and FP-01 rev 2 for decision.
- 2026-12-10 round 9 (120-level scoring): N=48 re-polish/sweep/depth growth on lenore (recompile_joint/polish48.py, grow48.py; results_p48, p48b, s48, g48, g48b), re-export by F120, derive_costs at 120 levels with exact DP (independent check review/adversarial/table1/VERDICT_120.md: identical). cards_r9.py → out_r9, hunks_r9.json: TB-03 rev 3 (key TB-03r3), MT-01 rev 2 (MT-01r2), EN-01 rev 3 (EN-01r3), PL-01 rev 2 (PL-01r2), FP-01 rev 3 (no hunks). Apply with the r-keys. Scratch build with all r9 hunks: clean, 14 pages.
- 2026-12-10 rounds 10–12: Σ FFT growth (r10), 56-level growth (r11), Levenberg–Marquardt refinement of all 388 stored circuits (r12; recompile_joint/lm_polish.py, results_lm; local share run on the desktop). Independent check recompile_joint/verify_params.py → verify_r12.out (58 table circuits, 120 = 200 levels). Benchmark switched to one Trotter step of a single plaquette with 4 links (Henry). Referee reports review/referee/R1–R3. Cards: cards_r12.py → hunks_r12.json (LY-01, TB-04, MT-02, FG-01) + out_r12/; drafters: hunks_r12_A.json (HW-01, OL-01, QP-01), hunks_r12_B.json (RF-01..08). QU-01 is a question (no hunks). All 14 edit cards apply in any order (random-order test) and build clean (15 pages). FG-01/RF-03 need figure copies on accept: figures/{cost_vs_eps,error_budget,infid_*}.pdf → paper/, circuits/build.sh for circ_snap_displacement.
- 2026-12-10 round 13: QU-01 answered (Henry): U_Tr and U_phase = 1 joint-SNAP layer each (derive_costs.py; plaq4 1955/2233/2505), with a paragraph on the assumption; U_x digit control: option 3 (state the assumption: controlled piece = uncontrolled depth, 945-line 27×35 joint SNAP) → HW-01 rev 3, OL-01 rev 3 (same hunk keys). cards_r13.py → hunks_r13.json: TB-04r2, HW-01r2, OL-01r2 (randomized compiling + Gauss-law refs, Δ(27) normal in Σ(72×3), Σ(216×3) checked numerically), QP-01r2 (value controls drawn: \bitctrl in circuits/common_preamble.tex). Apply with the r2 keys from hunks_r13.json.
- 2026-12-10 round 13 closed: 16 cards + NU-01 applied (commit 4da2029), Overleaf merge 3176959; issues/decisions deleted from the board.
- 2026-12-10 round 15: NU-02 (numbers after d=4 recompiles with SNAP_D=4 and padded-LM passes lm9/lm10; rev 2 after lm11 → results_lm9p): cards_r15.py → hunks_r15.json.
- 2026-12-10 round 15 closed: NU-02 rev 2 applied (commit f88e5aa, pushed, pulled into Overleaf cleanly); issue deleted from the board. Remaining non-monotone points: MP L16 4.35e-2 > L15 4.22e-2, T27 L11 1.0e-3 > L10 1.6e-4 (no pass run).
- 2026-12-11 round 16: FG-02 (why the infidelity series end: 1e-9 cut, cuconj N=32, FFT_Z3 N=48): cards_r16.py → hunks_r16.json.
- 2026-12-11 round 17: NU-03 (numbers after lm12 → results_lm10p; wall-clock cell 3.5 → 3.4): cards_r17.py → hunks_r17.json. Remaining bump: T27 L12 5.4e-5 > L11 2.4e-5 (no pass run).
