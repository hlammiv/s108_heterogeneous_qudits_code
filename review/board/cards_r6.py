#!/usr/bin/env python3
"""Round-6 cards (VP-02..VP-05): voice pass on Secs. inverse, multiplication, Fourier transform and the
prose of Resource cost (Table I, its totals and every number untouched).
Writes out_r6/<id>.json (board docs) and hunks_r6.json. Hunk files are relative to the s108_qudits root.
Checks each old text occurs exactly once in main.tex, that VP hunks don't overlap each other, and that they
don't overlap the pending cards' spans (MT-01, EN-01r2 from hunks.json; NT-01 from hunks_r7.json). Also checks that no hunk touches a
line holding the digit gate D_{...} or the PT gate (renamed by another card), and that every equation,
\\cite, \\label, \\ref/\\cref and number in an old text survives in its new text (new math allowed only for $t$, $h$, $h'$).
Before/after numbers: python3 ~/voice/tools/voicecheck.py --long on each section extracted from main.tex
before and after applying the hunks."""
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M = "paper/main.tex"
CARDS = []

def card(**k):
    k.setdefault("rev", 1); k.setdefault("state", "needs"); k.setdefault("flags", []); k.setdefault("answer", "")
    k["order"] = len(CARDS) + 1; CARDS.append(k)

def h(old, new, file=M):
    return {"file": file, "old": old, "new": new}

def side(name):
    return (HERE / name).read_text()

# ---------------------------------------------------------------- VP-02 inverse gate
card(id="VP-02", kind="edit", chapter="Sec. V The inverse gate (voice pass)", file=M,
     note="Voice pass on the inverse gate: drop Let's/So/basically/correct, split the 55-word cycle sentence, one paragraph break. No equation, number, citation or label changes.",
     why="Before:\n"
         "- voicecheck 3 metrics out (some drift): sentences <=10 words 20% (range 4-14), paragraph median 27 words (40-120), 'rather than' 1.53/1000\n"
         "- A-flags: 'in other words' (summary tic), 'rather than'; one 55-word sentence; one 143-word paragraph\n"
         "After:\n"
         "- voicecheck 3 metrics out: sentences <=10 words 19%, paragraph median 39 words (just under 40), 'rather than' 1.54 (the one left-alone PT sentence below); no sentence over 35 words, no paragraph over 130. The short 'sentences' are lead-ins to display equations ('The inverse of the conjugate is given by'), so the rate counts are noisy in this math-heavy section\n"
         "- 'in other words' gone (i.e.), long sentence split in two, paragraph split at the permutation sentence\n"
         "- Let's -> Let us (twice), 'So even in this case we can basically' -> 'As in the previous subsection, we can', 'correct' dropped from 'correct mapping/cycles'\n"
         "Left alone:\n"
         "- every sentence holding D_{n_0,n_1,n_2}, D_{(0,2,0)} or PT (the digit-gate and PT definitions, 'So for our case in order to have…', 'It will be sufficient to do the operations…', 'and acting with the PT gate…'), since another card renames them\n"
         "- 'where PT acts before q is doubled, so that it adds qr rather than 2qr': the remaining 'rather than' flag, a real contrast, and it holds PT\n"
         "- 'A compiled U_conj^-1 is obtained from a compiled U_conj by reversing…': reads fine\n"
         "- 'Such transformation rules for b … yet the ones for a are' keeps its meaning: I did not add 'by qudit b', though that is what it means",
     hunks=[h(side("vp02_old.tex"), side("vp02_new.tex")),
            h("So, given an element of G we can decompose it as $ g=ht $ with $ h \\in N $ and $ t \\in G/N $, where $ N $ is a normal subgroup of G, matching the encoding",
              "Given an element of G, we can decompose it as $ g=ht $ with $ h \\in N $ and $ t \\in G/N $, where $ N $ is a normal subgroup of G. This matches the encoding"),
            h("We can start by defining the principal series of a group",
              "We start by defining the principal series of a group"),
            h("Now, focusing on $ \\ds $ group, we know that",
              "Now, focusing on the $ \\ds $ group, we know that"),
            h("Then we have only to find out what are the transformations $ h^{-1} , \\, t^{-1} , \\Uct{t}(h) $ for these groups.\nThe inverse of $ h $ is given by\n$ h^{-1}=\\omega^{2p+qr}C^{2q}E^{2r}$, the  $ t^{-1}=V^{-s}=V^{3s} $ and, finally, the conjugate with respect to t is given by",
              "Then we only have to find the transformations $ h^{-1} , \\, t^{-1} , \\Uct{t}(h) $ for these groups.\nThe inverse of $ h $ is given by\n$ h^{-1}=\\omega^{2p+qr}C^{2q}E^{2r}$, the inverse of $t$ is $ t^{-1}=V^{-s}=V^{3s} $ and, finally, the conjugate with respect to $t$ is given by"),
            h("So even in this case we can basically decompose all these three transformations in $ X^{(2)}_{(i,j)} $ acting on a subspace of dimension 2.",
              "As in the previous subsection, we can decompose all three transformations into gates $ X^{(2)}_{(i,j)} $ acting on a subspace of dimension 2."),
            h("After the cycles decomposition we can write down the X gates defined acting on a subspace of dimension 2 of $ d=27 $ qudits.\nThe correct cycles decomposition is given by",
              "After decomposing the map into cycles, we can write down the X gates acting on a subspace of dimension 2 of the $ d=27 $ qudit.\nThe cycle decomposition is given by"),
            h("In this case the correct cycles are given by", "In this case the cycles are given by"),
            h("and we can also rewrite it with the finite decompositions", "and we can also write it in terms of its cycles"),
            h("So we have defined the gates $ \\Uc $,", "We have thus defined the gates $ \\Uc $,"),
            h("Let's start with a qudit state", "Let us start with a qudit state"),
            h("we basically obtain the following map", "we obtain the map"),
            h("we have also to implement the $ \\Uc^{-1} $ and $ U^{-1}_{d=27} $.\nStarting from the first we can note that",
              "we also have to implement $ \\Uc^{-1} $ and $ U^{-1}_{d=27} $.\nStarting from the first, we note that")])

# ---------------------------------------------------------------- VP-03 multiplication gate
card(id="VP-03", kind="edit", chapter="Sec. VI The multiplication gate (voice pass)", file=M,
     note="Voice pass on the multiplication gate: drop Let's/So, add However/Thus, split the long sentences of the opening and the U_x description. The sentence 'The control register |g⟩ is not changed.' (EN-01 anchor) is untouched.",
     why="Before:\n"
         "- voicecheck 2 metrics out (reads like him): sentences <=10 words 50% (the tool sees only 2 sentences in this math-heavy section), paragraph median 36 words\n"
         "- prose issues the counter misses: 'Let's focus now', 'So let's find out what is the relation', three sentences opened by 'So', 'The multiplication circuit is given by the following gates' with no gates following\n"
         "After:\n"
         "- voicecheck 3 metrics out: sentence median 14, sentences <=10 words 33%, paragraph median 38. The tool sees only 3 sentences in 211 words because display equations break them, so these rates are noise here; no line flags before or after\n"
         "Left alone:\n"
         "- 'The control register |g⟩ is not changed.' (EN-01 hunk anchor; my hunk ends right before it)\n"
         "- '(not in the field F_4, whose addition is the bitwise XOR)': a real contrast for a reader who expects F_4 next to F_27\n"
         "- 'Now we turn to the d=27 multiplication gate. It realizes the map given in the caption…and the gates that realize it are shown there.': the commented-out equations sit inside the sentence\n"
         "- the captions",
     hunks=[h("Let's focus now on the multiplication gate $ \\mathfrak{U}_{\\times}$. As for the inverse one we can evaluate all the controlled X gates acting on a subspace of dimension 2 of a qudit. In this way we are going to obtain a very large number of controlled gates. However with the trick introduced before which consists in the use of the so called conjugate gates we can show that the structure of the multiplication generalized gate is the following",
              "We now focus on the multiplication gate $ \\mathfrak{U}_{\\times}$. As for the inverse gate, we can evaluate all the controlled X gates acting on a subspace of dimension 2 of a qudit. In this way we obtain a very large number of controlled gates. However, using the so called conjugate gates introduced before, we can show that the multiplication generalized gate has the structure"),
            h("So $\\mathfrak{U}_\\times\\ket{g}\\ket{g'}=\\ket{g}\\ket{gg'}$ applies $\\Uc^{b}$ to $\\ket{a'}_{27}$ controlled by the value of $\\ket{b}_4$, then multiplies $\\ket{a'}_{27}$ from the left by $h$ (controlled by $\\ket{a}_{27}$), and sets $\\ket{b'}_4\\to\\ket{b+b' \\bmod 4}$.",
              "Thus $\\mathfrak{U}_\\times\\ket{g}\\ket{g'}=\\ket{g}\\ket{gg'}$ first applies $\\Uc^{b}$ to $\\ket{a'}_{27}$ controlled by the value of $\\ket{b}_4$. It then multiplies $\\ket{a'}_{27}$ from the left by $h$ (controlled by $\\ket{a}_{27}$) and sets $\\ket{b'}_4\\to\\ket{b+b' \\bmod 4}$."),
            h("So let's find out what is the relation for the multiplication",
              "Next, we need the multiplication rule for $h$ and $h'$,"),
            h("The multiplication circuit is given by the following gates (if the qudit $ \\ket{b}  $ is in the first level). For $b\\neq0$ we first apply $ \\Uc^{b} $ to $\\ket{a'}_{27}$, as described above. So we have only to implement the multiplication for qudit of d=4 and d=27. Acting directly on the space of a qudit with d=4 we can implement the first one.",
              "We first build the multiplication circuit for the case where the qudit $ \\ket{b}  $ is in the first level. For $b\\neq0$ we apply $ \\Uc^{b} $ to $\\ket{a'}_{27}$ beforehand, as described above. Thus we only have to implement the multiplication for the qudits of d=4 and d=27. The first one can be implemented directly on the space of the qudit with d=4."),
            h("So defining $\\mathrm{SUM}\\ket{b}\\ket{b'}=\\ket{b}\\ket{b+b' \\bmod 4}$ we have constructed",
              "Defining $\\mathrm{SUM}\\ket{b}\\ket{b'}=\\ket{b}\\ket{b+b' \\bmod 4}$, we have constructed")])

# ---------------------------------------------------------------- VP-04 Fourier transform
card(id="VP-04", kind="edit", chapter="Sec. VIII The Fourier transform gate (voice pass)", file=M,
     note="Voice pass on the Fourier transform section: split the opening, replace 'engineer it… as usual', 'the best thing is', 'looks like the following', 'actually', the 'So'/'And' openers, and add the missing lead-in to the Σ(36×3) DFT equation.",
     why="Before:\n"
         "- voicecheck 1 metric out (reads like him): sentence median 14 words (range 15-24)\n"
         "- prose issues the counter misses: 'let us engineer it … as usual', 'the best thing is to see such a qudit', 'looks like the following', 'actually', sentences opened by 'So' and 'And', and the Hadamard equation of the Σ(36×3) FFT has no lead-in sentence\n"
         "After:\n"
         "- voicecheck 1 metric out (reads like him): sentences <=10 words 0% (range 4-14); sentence median now in range, no line flags\n"
         "Left alone:\n"
         "- 'where H_3 is the qutrit DFT with entries ω^{jk}/√3' sits after the phase gate, three equations after H_3 is first used; moving it moves a definition, so I left it for you\n"
         "- 'Restricting it to a=0 does not block-diagonalize the regular representation.': terse, but any rewrite would add an argument\n"
         "- 'The final gate is a Z gate controlled by b_0' while the equation writes C^{b_1}Z b_0. Controlled-Z is symmetric, so both are right, but you may want the text to say b_1 (not changed here)\n"
         "- the inline 'whole circuit/transformation' displays and the captions",
     hunks=[h("We already know how to realize the quantum Fourier transform on a qutrit + qubit register for $ \\ds $~\\cite{Murairi:2024xpc}, so let us engineer it on the register of qudits of $ d=27 $ and $ d=4 $ as usual.\nIn order to realize the whole Fourier transform we have to first start with its realization for the $ \\Delta(27) $ group which for the  qutrits $ \\ket{\\omega}\\ket{C}\\ket{E}$ looks like the following \\cite{Murairi:2024xpc}.",
              "We already know how to realize the quantum Fourier transform for $ \\ds $ on a qutrit + qubit register~\\cite{Murairi:2024xpc}. In this section we construct it on the register of qudits with $ d=27 $ and $ d=4 $.\nIn order to realize the whole Fourier transform, we first have to realize it for the $ \\Delta(27) $ group. On the qutrits $ \\ket{\\omega}\\ket{C}\\ket{E}$ its circuit is shown in the following figure \\cite{Murairi:2024xpc}."),
            h("If we want to see it acting on qudit $ \\ket{a} $ of d=27 the best thing is to see such a qudit in a finite field formalism, so $ \\ket{a} \\in \\mathbb{F} $, let us visualize it like",
              "In order to see it acting on the qudit $ \\ket{a} $ of d=27, it is convenient to view the qudit in a finite field formalism, $ \\ket{a} \\in \\mathbb{F} $, and to write it as"),
            h("This, under the action of two $ H_3 $, i.e. Hadamard gates defined on qutrits, is transformed in the following way",
              "Under the action of two $ H_3 $, i.e.\\ Hadamard gates defined on qutrits, this state is transformed as"),
            h("applying the twiddle operator we obtain", "then, applying the twiddle operator, we obtain"),
            h("Then for the DFT application there is a $ H_3 $ gate which acts as \\begin{equation}",
              "For the DFT we then apply an $ H_3 $ gate, which acts as\n\\begin{equation}"),
            h("So the whole transformation on $\\ket{a}_{27}$ is given by", "The whole transformation on $\\ket{a}_{27}$ is then given by"),
            h("Let us focus now on the FFT for $ \\Delta(54) $ finite group. The qutrit and qubit FFT is realized as in the figure.",
              "We now focus on the FFT for the finite group $ \\Delta(54) $. The FFT on the qutrit and qubit register is realized as shown in the figure below."),
            h("The first part of the circuit is actually the FFT acting on", "The first part of the circuit is the FFT acting on"),
            h("Then we have the twiddle subcircuit which can be realized in the following way",
              "Then we have the twiddle subcircuit, which can be realized as"),
            h("We start from the $ FFT_{\\Delta(54)} $ on the \nquheptacosadit and ququart register.\nThen let us define the twiddle operator which will be acting on our register as",
              "We start from the $ FFT_{\\Delta(54)} $ on the quheptacosadit and ququart register.\nThen we define the twiddle operator, which acts on our register as"),
            h("$i\\bar V=-\\bar H_3$ on $a_1$.\n\\begin{equation}", "$i\\bar V=-\\bar H_3$ on $a_1$. The DFT part is\n\\begin{equation}"),
            h("And the final gate is a Z gate controlled by $ b_0$", "The final gate is a Z gate controlled by $ b_0$"),
            h("So the whole transformation will be", "The whole transformation is then")])

# ---------------------------------------------------------------- VP-05 resource cost prose
card(id="VP-05", kind="edit", chapter="Sec. X Resource cost, prose (voice pass)", file=M,
     note="Voice pass on the opening paragraph of Resource cost: split it in two, remove 'you can see', split the 54-word sentences. Table I, the paragraph after it and every number are untouched.",
     why="Before:\n"
         "- voicecheck 3 metrics out (some drift): sentence 90th pct 54 words (range ..37), sentences <=10 words 0% (4-14), paragraph median 128 words (40-120)\n"
         "- one 54-word sentence, one 181-word paragraph, 'you can see the resources in'\n"
         "After:\n"
         "- voicecheck 1 metric out (reads like him): sentences <=10 words 0% (range 4-14); 90th pct and paragraph median back in range, no sentence over 35 words, no paragraph over 130\n"
         "- 'Let us start to evaluate' -> 'In this section we evaluate'; 'Displacement' lowercased as in the rest of the paper; 'few decompositions' -> 'a few decompositions' (the 'with few layers' phrase kept, since it may mean 'as few as possible')\n"
         "Left alone:\n"
         "- Table I and its caption\n"
         "- 'We have computed the number of layers … results in \\cref{tab:data}.' and 'Finally, we have estimated the total resource cost … 15063 layers of Snap and Displacement gates…': both are being recomputed with Table I ('Snap', 'a number of' left for that card)\n"
         "- 'up to fidelities equal to F=0.999' and the counts 'three', '2': unchanged",
     hunks=[h(side("vp05_old.tex"), side("vp05_new.tex"))])

# ---------------------------------------------------------------- write and check
out = HERE / "out_r6"; out.mkdir(exist_ok=True)
text = (ROOT / M).read_text()
NOTOUCH = re.compile(r"D_\{|\bPT\b")
PROTECT = "The control register $\\ket{g}$ is not changed."
MATH = re.compile(r"\\begin\{(equation|align)\*?\}.*?\\end\{\1\*?\}|\$[^$]*\$|\\c?ref\{[^}]*\}|\\cite\{[^}]*\}|\\label\{[^}]*\}", re.S)
NUM = re.compile(r"(?<![A-Za-z_\\{])\d+(?:\.\d+)?")
hunks = {}
spans = []
for c in CARDS:
    hs = c.pop("hunks", [])
    if hs:
        hunks[c["id"]] = hs
        c["current"] = "\n…\n".join(x["old"] for x in hs); c["proposed"] = "\n…\n".join(x["new"] for x in hs)
    for x in hs:
        assert x["file"] == M
        n = text.count(x["old"]); assert n == 1, (c["id"], n, x["old"][:70])
        i = text.index(x["old"]); spans.append((i, i + len(x["old"]), c["id"]))
        # whole lines touched by the hunk must not hold the D_{…} / PT notation, nor the EN-01 sentence
        a = text.rfind("\n", 0, i) + 1; b = text.find("\n", i + len(x["old"]))
        assert not NOTOUCH.search(text[a:b]), (c["id"], "touches D_/PT line", x["old"][:60])
        assert PROTECT not in x["old"], (c["id"], "touches EN-01 sentence")
        # math, refs, cites, labels and numbers kept (math compared with whitespace removed)
        sq = lambda s: re.sub(r"\s+", "", s)
        om = sorted(sq(m.group(0)) for m in MATH.finditer(x["old"])); nm = sorted(sq(m.group(0)) for m in MATH.finditer(x["new"]))
        extra = [m for m in nm if m not in om]
        assert all(m in nm for m in om), (c["id"], "math/ref changed", [m for m in om if m not in nm])
        assert set(extra) <= {"$t$", "$h$", "$h'$"}, (c["id"], "math added", extra)
        on = sorted(NUM.findall(MATH.sub(" ", x["old"]))); nn = sorted(NUM.findall(MATH.sub(" ", x["new"])))
        assert on == nn, (c["id"], "numbers changed", on, nn)
    (out / f"{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False))
# pending cards (not yet applied)
pend = json.loads((HERE / "hunks.json").read_text())
pend.update(json.loads((HERE / "hunks_r7.json").read_text()))  # NT-01 (digit-gate / PT notation)
for pid in ("MT-01", "EN-01r2", "NT-01"):
    for x in pend.get(pid, []):
        if x["file"] != M: continue
        n = text.count(x["old"]); assert n == 1, (pid, n)
        i = text.index(x["old"]); spans.append((i, i + len(x["old"]), pid))
spans.sort()
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ("overlap", a[2], b[2], text[b[0]:b[0] + 60])
(HERE / "hunks_r6.json").write_text(json.dumps(hunks, indent=1, ensure_ascii=False))
print(len(CARDS), "cards;", sum(len(v) for v in hunks.values()), "hunks; all anchors unique, no overlaps (incl. MT-01, EN-01r2, NT-01), no D_/PT lines, math/refs/numbers kept")
