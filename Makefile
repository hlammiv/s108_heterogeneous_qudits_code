# Regenerate every paper figure and the paper.   make all | plots | circuits | paper
PY ?= python3
PLOTS := $(wildcard plots/fig_*.py)
CIRCS := $(wildcard circuits/circ_*.tex)

# make pull  -> edit paper/*.tex -> make paper -> make push MSG="..."
.PHONY: all plots circuits paper
all: plots circuits paper

plots: $(PLOTS:plots/fig_%.py=.stamp_fig_%)
.stamp_fig_%: plots/fig_%.py plots/paper_style.py $(wildcard plots/data/*.csv)
	$(PY) $< && touch $@

circuits: $(CIRCS:circuits/%.tex=figures/%.pdf)
figures/%.pdf: circuits/%.tex circuits/common_preamble.tex
	circuits/build.sh $*.tex

paper: figs
	cd paper && latexmk -pdf -interaction=nonstopmode main.tex

# paper/ is a git clone of github.com/hlammiv/s108_heterogeneous_qudits,
# which is synced with the Overleaf project via Overleaf's GitHub integration.
.PHONY: figs pull push
figs: plots circuits
	./sync_figs.sh

pull:
	cd paper && git pull --rebase

push:
	cd paper && git add -A && (git diff --cached --quiet || git commit -m "$${MSG:-Local edits}") && git pull --rebase && git push

