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


def compile_tex(tex_path: Path, repo_root: Path, dpi: int = 300, pad_px: int = 16) -> Path:
    tex_path = tex_path.resolve()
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
        compile_tex(tex_file, repo_root, dpi=args.dpi, pad_px=args.pad)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
