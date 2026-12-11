#!/usr/bin/env python3
"""Compile adc_stencils .tex figures to 1-page PDFs and tightly cropped 300-DPI PNGs."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops


def find_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def lint_tex(tex_path: Path) -> list[str]:
    """Check adc_stencils .tex source for common GEMINI.md layout/typography mistakes."""
    errors: list[str] = []
    raw_lines = tex_path.read_text(encoding="utf-8").splitlines()
    code_lines = [re.sub(r"(?<!\\)%.*$", "", ln) for ln in raw_lines]
    code = "\n".join(code_lines)

    for idx, line in enumerate(code_lines, start=1):
        if re.search(r"\\tiny\b", line):
            errors.append(f"{tex_path.name}:{idx}: Rule 10: avoid \\tiny in schematic figures.")

        # Transformed pic stencils must pass empty {} labels (excluding iopin={radius/len})
        m_pic = re.search(
            r"\\pic\s*\[([^\]]*(?:xscale\s*=\s*-1|yscale\s*=\s*-1|rotate\s*=)[^\]]*)\]\s*"
            r"(?:\(([^)]+)\))?[^\{]*\{\s*(nmos|pmos|ioport|sw_open|sw_close|res|cap)\s*=\s*\{([^}]*)\}",
            line,
        )
        if m_pic:
            pic_name = m_pic.group(2) or m_pic.group(3)
            stencil = m_pic.group(3)
            arg = m_pic.group(4).strip()
            if arg:
                errors.append(
                    f"{tex_path.name}:{idx}: Rule 11: transformed {stencil} ({pic_name}) "
                    f"must pass empty {{}} label instead of {{{arg}}}."
                )
            if stencil == "ioport" and "xscale" in m_pic.group(1) and m_pic.group(2):
                if re.search(rf"\({re.escape(m_pic.group(2))}-in\)", code):
                    # Left-facing output ports legitimately use xscale=-1 with (name-in) and a left= label;
                    # right-side output ports with right= labels must stay unflipped.
                    has_right_label = any(
                        "right" in ln and (m_pic.group(2) in ln or abs(j - idx) <= 3)
                        for j, ln in enumerate(code_lines, start=1)
                        if "\\node" in ln
                    )
                    if has_right_label:
                        errors.append(
                            f"{tex_path.name}:{idx}: Rule 11: xscale=-1 on right-side ioport ({pic_name}) "
                            f"with ({pic_name}-in) crosses the polygon; keep right-side output ioport unflipped."
                        )

    return errors


def compile_tex(
    tex_path: Path, repo_root: Path, dpi: int = 300, pad_px: int = 16, lint: bool = True
) -> Path:
    tex_path = tex_path.resolve()
    if lint:
        lint_errors = lint_tex(tex_path)
        if lint_errors:
            raise RuntimeError("Static lint failed:\n  " + "\n  ".join(lint_errors))
    out_dir = tex_path.parent
    stem = tex_path.stem

    env = os.environ.copy()
    existing_texinputs = env.get("TEXINPUTS", "")
    env["TEXINPUTS"] = f"{repo_root}:{existing_texinputs}"

    cmd = [
        "pdflatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-output-directory={out_dir}",
        str(tex_path),
    ]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr, file=sys.stderr)
        raise RuntimeError(f"pdflatex failed for {tex_path}")

    log_path = out_dir / f"{stem}.log"
    if log_path.exists():
        log_text = log_path.read_text(encoding="utf-8", errors="ignore")
        if "Overfull \\vbox" in log_text:
            raise RuntimeError(f"{tex_path.name}: Overfull \\vbox detected in log; increase paperheight.")
        if "Overfull \\hbox" in log_text:
            print(f"Warning: {tex_path.name}: Overfull \\hbox detected in log.", file=sys.stderr)

    pdf_path = out_dir / f"{stem}.pdf"
    info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=True)
    match = re.search(r"Pages:\s+(\d+)", info.stdout)
    pages = int(match.group(1)) if match else 0
    if pages != 1:
        raise RuntimeError(
            f"{pdf_path.name} rendered {pages} pages (expected 1). Increase paperheight in geometry."
        )

    prefix = out_dir / f"{stem}_raw"
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(prefix)],
        check=True,
    )
    raw_png = out_dir / f"{stem}_raw.png"
    final_png = out_dir / f"{stem}.png"

    with Image.open(raw_png) as img:
        rgb = img.convert("RGB")
        bg = Image.new("RGB", rgb.size, (255, 255, 255))
        diff = ImageChops.difference(rgb, bg)
        bbox = diff.getbbox()
        if bbox:
            left = max(0, bbox[0] - pad_px)
            upper = max(0, bbox[1] - pad_px)
            right = min(rgb.width, bbox[2] + pad_px)
            lower = min(rgb.height, bbox[3] + pad_px)
            cropped = rgb.crop((left, upper, right, lower))
        else:
            cropped = rgb
        cropped.save(final_png, dpi=(dpi, dpi))

    raw_png.unlink(missing_ok=True)
    for ext in (".aux", ".log", ".out"):
        (out_dir / f"{stem}{ext}").unlink(missing_ok=True)

    print(f"Compiled {tex_path.name} -> {final_png.name} ({cropped.width}x{cropped.height} px)")
    return final_png


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="+", help=".tex files or directories containing .tex files")
    parser.add_argument("--dpi", type=int, default=300, help="Output PNG DPI (default: 300)")
    parser.add_argument("--pad", type=int, default=16, help="Crop padding in pixels (default: 16)")
    parser.add_argument("--no-lint", action="store_true", help="Skip static .tex lint checks")
    args = parser.parse_args()

    repo_root = find_repo_root()
    tex_files: list[Path] = []
    for target in args.targets:
        p = Path(target)
        if p.is_dir():
            tex_files.extend(sorted(p.glob("*.tex")))
        elif p.is_file():
            tex_files.append(p)
        else:
            print(f"Warning: skipping missing path {target}", file=sys.stderr)

    if not tex_files:
        print("No .tex files found.", file=sys.stderr)
        return 1

    for tex_file in tex_files:
        compile_tex(tex_file, repo_root, dpi=args.dpi, pad_px=args.pad, lint=not args.no_lint)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
