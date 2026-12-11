# Visio-Style CircuiTikZ Stencil Library (`adc_stencils`)

A reusable, monochrome-by-default LaTeX/TikZ stencil library (`adc_stencils.sty`) for drawing publication-grade analog, mixed-signal, and ADC schematics with named port anchors and orthogonal routing.

## Features
- **TikZ `pic` Stencils:** Drop blocks onto any coordinate and wire directly between named pins (`-inp`, `-inn`, `-outp`, `-outn`, `-clk`, `-dout`, etc.).
- **Standardized `0.50 cm` (`±0.25 cm`) Differential Pitch:** Differential blocks (`apf_block`, `diff_opamp`, `adc_diff`, `dac_diff`, `subadc`, `sw_open` pairs) align cleanly for straight, parallel differential routing.
- **Included Stencil Categories:**
  - **Interconnect & Rails:** `terminal`, `ioport`, `iopin`, `noconn`, `jumper`, `bus_tick`, `vdd`, `gnd`
  - **Passives & Switches:** `res`, `vres`, `cap`, `vcap`, `ind`, `sw_open`, `sw_close`, `sw_2port`
  - **Atomic Transistors:** `nmos`, `pmos`
  - **Amplifiers & Converters:** `opamp`, `diff_opamp`, `comparator`, `adc_se`, `adc_diff`, `dac_se`, `dac_diff`, `subadc`, `mux4to1`, `demux1to4`
  - **Filter & DSP Blocks:** `apf_block`, `sum`, `mult`, `delay_block`, `fir_block`, `lms_block`
  - **Sources, Logic, & Edges:** `dc_source`, `sin_source`, `current_source`, `and2`, `nand2`, `or2`, `xor2`, `dff`, `rise_edge`, `fall_edge`

## Visual Catalog
See [stencil_gallery.pdf](stencil_gallery.pdf) (or [stencil_gallery-1.png](stencil_gallery-1.png) and [stencil_gallery-2.png](stencil_gallery-2.png)) for every stencil with labeled pin anchors, an end-to-end differential CT-DT ADC frontend example, and a transistor-level differential pair example.

## Example Figures (`examples/`)
Ready-to-compile reference schematics are in [`examples/`](examples/):
- [`opamp_two_stage_cmfb.tex`](examples/opamp_two_stage_cmfb.tex) ([preview](examples/opamp_two_stage_cmfb.png)) — Two-stage differential opamp with resistive CMFB and reset switches
- [`sc_integrator_diff.tex`](examples/sc_integrator_diff.tex) ([preview](examples/sc_integrator_diff.png)) — Fully-differential switched-capacitor integrator
- [`pipelined_adc_stage.tex`](examples/pipelined_adc_stage.tex) ([preview](examples/pipelined_adc_stage.png)) — Pipelined ADC stage (MDAC + sub-ADC + digital recombination)
- [`ti_adc_4ch.tex`](examples/ti_adc_4ch.tex) ([preview](examples/ti_adc_4ch.png)) — 4-channel time-interleaved ADC with input sampling switches and staggered `mux4to1` routing

## Lab Workflow & AI Agent Rules (`GEMINI.md`)
- **`GEMINI.md`:** Contains the schematic layout, routing, and typography guardrails for `adc_stencils.sty`. Antigravity automatically loads `GEMINI.md` when this repo is in your workspace (or copy `GEMINI.md` into your own paper/presentation workspace).
- **`scripts/compile_figures.py`:** Compiles `.tex` figures with `TEXINPUTS` pointing to the repo root, verifies 1-page PDF output (`pdfinfo`), renders 300-DPI PNGs (`pdftoppm`), and tightly crops whitespace with PIL:
  ```bash
  python3 scripts/compile_figures.py examples/
  ```

## Installation
Clone the repository and symlink `adc_stencils.sty` into your local `~/texmf` tree:

```bash
git clone https://github.com/AmartyaB97/CircuiTikz_ADC_stencil.git
mkdir -p ~/texmf/tex/latex/adc_stencils
ln -sf "$(pwd)/CircuiTikz_ADC_stencil/adc_stencils.sty" ~/texmf/tex/latex/adc_stencils/adc_stencils.sty
```

## Usage
```latex
\documentclass{article}
\usepackage[american]{circuitikz}
\usepackage{adc_stencils}

\begin{document}
\begin{tikzpicture}[>=Latex]
    \pic (pin_p) at (-2.0, 0.25) {ioport={$V_{\mathrm{in}+}$}};
    \pic (pin_n) at (-2.0, -0.25) {ioport={$V_{\mathrm{in}-}$}};
    \pic (apf)   at (0, 0) {apf_block};

    \draw[adc wire] (pin_p-out) -- (apf-inp);
    \draw[adc wire] (pin_n-out) -- (apf-inn);
\end{tikzpicture}
\end{document}
```
