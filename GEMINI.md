# Schematic & Presentation Figure Generation Rules (`adc_stencils`)

Use these layout and typography rules whenever generating or editing CircuiTikZ schematics with `adc_stencils.sty` (or companion Matplotlib plots for slides and papers).

## CircuiTikZ / `adc_stencils` Schematic Layout Rules

1. **Visible, Un-Squeezed Arrows (`>= 0.45 cm` Straight Approach) & No Backward S-Jogs:**
   - Every arrowed wire (`\draw[adc arrow]`) entering or leaving a block/pin MUST have a **minimum `0.45 cm` straight horizontal or vertical segment** immediately before the arrowhead (`>= 3x` the arrowhead length).
   - Never route an orthogonal elbow (`|-` or `-|`) with a final stub shorter than `0.45 cm` (this crams/clips the arrowhead into the corner), and ensure downstream target pins sit strictly ahead (`x_target >= x_source + 0.45 cm`) of source pins so `-|` or `|-` elbows never form backward S-jogs into `sum` or block inputs. Shift downstream blocks right or tap points left whenever needed.

2. **Zero Text-Symbol Collisions:**
   - Every text label placed inside a fixed-dimension stencil (`adc_se`, `dac_se`, `adc_diff`, `dac_diff`, `fir_block`, `lms_block`, `mux4to1`) MUST fit strictly inside the shape's flat interior with `>= 0.12 cm` padding on all sides—never touching or crossing a shape outline.
   - Inside `adc_se` and `dac_se` pentagons, format multi-word labels (e.g., `10b\\ADC_1`, `4b\\Flash`, `4b\\DAC`) on **two lines** so the font remains large (`\footnotesize` or `\small`) without colliding with the sloped shoulder or vertical edge.
   - Never route signal wires through text headers, equations, or component symbols (maintain `>= 0.65 cm` horizontal clearance between vertical wires and nearby ground symbols, switches, or box titles, and route drop wires either to the left/right of box header text or cleanly below header baselines).

3. **Panel Containment & Visual Verification:**
   - Every `ioport`, terminal label, axis title, and annotation must sit strictly inside its enclosing panel rectangle (`>= 0.25 cm` margin from any panel edge).
   - Account for left-facing `ioport` labels extending left of their center (`x_c - 0.95 cm` plus text width) so enclosing panel left borders sit `>= 0.25 cm` past the label's left edge, and keep axis tip labels strictly inside container borders.
   - Verify every standalone figure PDF is strictly **1 page** (`pdfinfo <fig>.pdf` shows `Pages: 1`) before rendering PNGs—if `Overfull \vbox` spills onto page 2, increase `paperheight` immediately.
   - Compile `.tex` files with `TEXINPUTS="<repo_root>:" pdflatex` and `\documentclass{article}` (or use `python3 scripts/compile_figures.py`), then tightly crop whitespace with PIL `ImageChops.difference` + `~16 px` padding so empty page margins never shrink diagrams when placed in slides.
   - Visually inspect every rendered PNG after compiling to confirm zero overlaps or clipped labels.

4. **Circuit Wires vs. Block-Level Arrows:**
   - Use plain wires (`\draw[adc wire]`) for all analog/circuit connections (passives, switches, opamps, current-summing nodes, clock lines, and transistor-level schematics).
   - Reserve arrowheads (`\draw[adc arrow]` / `\draw[adc bus arrow]`) strictly for digital buses, block-level flowcharts, and DSP/calibration dataflows.

5. **Uniform Junction Terminals & Differential Routing:**
   - Use a single, uniform terminal size (`terminal`, `1.6 pt`) at every multi-way branch, T-junction, and current-summing node—never mix `terminal_small` and `terminal_large` in the same schematic.
   - Maintain a standardized `0.50 cm` (`±0.25 cm`) differential pin pitch across all differential blocks (`apf_block`, `diff_opamp`, `adc_diff`, `dac_diff`, `subadc`, `sw_open` pairs) and end-to-end switched-capacitor/analog chains feeding `diff_opamp` (`-inn`/`-inp` at `±0.25 cm`) so differential signals run as straight, parallel lines and virtual-ground T-junctions sit on straight horizontal wires.
   - Stagger horizontal tap points (`>= 0.35 cm` apart) whenever two differential wires drop vertically to a downstream block so vertical drops never merge or overlap.
   - Stagger multi-channel orthogonal routes into/out of `mux4to1` and `demux1to4` using their built-in staggered elbow coordinates (`-jog1`..`-jog4`, where inner channels `2,3` turn at `1.45 cm` from center and outer channels `1,4` turn at `1.05 cm` from center, maintaining `0.40 cm` vertical-track separation and `>= 0.60 cm` straight arrow approach with zero overlapping lines).

6. **Border-Anchored Pins & Monochrome Default:**
   - All `pic` stencil pins (`-inp`, `-inn`, `-outp`, `-outn`, `-in1`..`-in4`, `-out`) must sit strictly on the outer shape border (anchored to `(box.west)`/`(box.east)` or exact polygon coordinates), never floating inside or outside the shape.
   - Keep `adc_stencils` figures strictly monochrome (black lines, white fills) by default unless color emphasis is explicitly requested.

7. **Routing Clearance From Blocks & Panels:**
   - Maintain `>= 0.40 cm` clearance between parallel/orthogonal routing tracks and any adjacent block edge or dashed panel border.
   - Maintain `>= 0.70 cm` inter-panel horizontal gutter whenever placing a signal label between two adjacent dashed panel borders.

8. **Mandatory Wire Jumpers on Unconnected Crossings:**
   - Whenever two orthogonal signal wires cross without an electrical junction (no `terminal` dot), ALWAYS insert a semicircle jumper (`\pic at (x, y) {jumper={0.11}};` for horizontal hops over vertical wires, or `jumper_v` for vertical hops over horizontal wires) with `>= 0.12 cm` straight wire stubs on both sides of the crossing—never draw bare plain crossings in analog or transistor-level schematics.

9. **Vector Polarity Signs Matching Outline Stroke Width (`opamp`, `diff_opamp`, `comparator`):**
   - Draw `+` and `−` inside opamp or comparator triangles as explicit vector line segments using `[adc line, line cap=round]` (matching the triangle outline stroke width) rather than thin math-font text nodes.

10. **Slide-Scale-Aware Minimum Font Sizing:**
    - Size schematic text by its **effective rendered size on a 16:9 slide** (`effective_pt = source_pt * slide_scale`, where `slide_scale = placed_width_in / (png_px_width / 300)`):
      - **Primary ports, clocks, currents, and critical net labels:** `>= 11 pt` effective (`\footnotesize`–`\normalsize` with `\bfseries\boldmath`; avoid `\scriptsize` or `\tiny`).
      - **Block names, component values, and panel headers:** `>= 10 pt` effective.
      - **Dense sub-annotations / transistor net names:** `>= 8.5–9 pt` effective floor; never use `\tiny` (`5 pt`) on slide figures with `slide_scale < 1.6x`.
    - **Bold Math & Projector-Safe Accents:** Pair `\boldmath` with `\bfseries` (`\bfseries\boldmath`) on primary math labels, and use high-contrast dark accents (`#2B62B0` Blue, `#CC0000` Red, `#0A5C2A` Dark Forest Green) when color is used.

11. **Transformed Stencils, Unambiguous Switch Labels & `ioport` Pin Attachment:**
    - Whenever applying `xscale=-1`, `yscale=-1`, or `rotate=...` to any `pic` stencil (`nmos`, `pmos`, `ioport`, `sw_open`, `res`), ALWAYS pass an empty label `{}` and place the label as a separate un-transformed `\node` using the exact same font/bold style (`\bfseries\boldmath`) as its un-mirrored pair.
    - On differential switches and bottom-branch reset switches, flip the lower switch vertically (`yscale=-1`) and place the clock label **below/outside the switch** so it never appears to label an adjacent capacitor or gate node.
    - Attach wires to `ioport` strictly at its circuit-facing border without crossing the hollow polygon body: for left-side inputs, wire from `-out` (pointed right tip); for right-side outputs, **never apply `xscale=-1`**—keep `ioport={}` unflipped, wire into `-in` (flat left edge), and place the label at `right=3pt` of `-out` (pointed right tip).

12. **Background-First Draw Order (Z-Order):**
    - Always draw enclosing rectangles, dashed group panels, and filled boxes (`fill=white` or shaded regions) **before** drawing signal wires, terminals, and stencils so a filled panel never masks wires crossing its border.

13. **Uniform Stroke Weights, Sans-Serif Styling & Flush Multi-Slice Fan-Outs:**
    - Use consistent stroke widths across all wires, stencils, and waveform traces (`font=\sffamily` with `\usepackage{lmodern}` and `1.0–1.05 pt` `adc line`/`adc wire` for slide figures).
    - For stacked multi-slice cards and parallel bus fan-out combs, use `line cap=butt` on branch stubs terminating at card edges and place external bus ticks outside the slice cards with `>= 1.0 cm` open gutter.

14. **Uniform Peer Font Sizing & Standard Rail/Bias Symbols:**
    - Keep peer net labels and sibling equations at consistent font sizes within the same figure.
    - Use `iopin` circles for bias/reference pins (`V_bn`, `V_REFP`, `V_REFN`) and the `vdd` bar stencil for supply rails.

15. **Canvas Aspect Ratio & Matplotlib Companion Plots:**
    - Match each TikZ canvas aspect ratio to its target slide box (`~3.0–3.2:1` for full-width bottom figures). Expand horizontal coordinates individually rather than applying a global `xscale` on `tikzpicture` or `scope` (which distorts circular stencils into ellipses).
    - For Matplotlib slide plots, size canvases to `~2.7–3.1:1` with `>= 13 pt` bold axis labels, `>= 11 pt` ticks, `>= 10.5 pt` legends, `<= 3–4` curves per subplot, and legends anchored outside the axes or in an empty quadrant.

16. **Label Placement Clear of Adjacent Passives, Brackets & Axes:**
    - Never place a `fill=white` label node directly on top of a span bracket, axis line, or wire stroke—offset it `above` or `below` (`>= 2 pt`).
    - Place tap-node net labels on the opposite side of the wire from adjacent passives, and place passive values immediately adjacent to the component symbol they label (`<= 0.15 cm` gap).
    - Place multiplier/branch labels on the **open outside** of vertical wires, and keep in-figure text concise (short net names, block titles, and 1-line key equations).
