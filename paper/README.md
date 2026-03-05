# Paper build instructions

The PRISM manuscript lives under `paper/prism/`.

## Build PDF (main)

From repo root:

```bash
cd paper/prism
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Output:

- `paper/prism/main.pdf`

## Build PDF (supplement)

```bash
cd paper/prism
latexmk -pdf -interaction=nonstopmode -halt-on-error supplement.tex
```

## Figure 1 (LIVE_KALSHI_PRISM_TEST architecture)

Source:

- `paper/prism/figures/workflow/figure1_live_kalshi_arch.svg`

Rendered (included in LaTeX):

- `paper/prism/figures/workflow/figure1_live_kalshi_arch.png`

If you need to re-render the PNG:

```bash
cd /repo/prism/PRISM
convert -density 200 -font DejaVu-Sans \
  paper/prism/figures/workflow/figure1_live_kalshi_arch.svg \
  -background white -flatten \
  paper/prism/figures/workflow/figure1_live_kalshi_arch.png
```
