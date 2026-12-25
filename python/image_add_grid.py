#!/usr/bin/env python3
"""Overlay composition guidelines (default: 3x3 grid + center point) onto copies of images.

Usage examples:
    python3 image_add_grid.py                         # Process all images in the current directory
    python3 image_add_grid.py /path/to/photos         # Process all images in a folder
    python3 image_add_grid.py photo1.jpg photo2.png   # Process specific files
    python3 image_add_grid.py ./photos -o ./checked   # Custom output directory
    python3 image_add_grid.py ./photos --grid 4x4 --diagonals --center-axes
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from PIL import Image

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}


def parse_grid(value: str) -> tuple[int, int]:
    """Parse a grid spec like '3' or '3x3' or '4x3' into (cols, rows)."""
    text = value.lower().strip()
    if "x" in text:
        parts = text.split("x", 1)
        cols, rows = int(parts[0]), int(parts[1])
    else:
        cols = rows = int(text)
    if cols < 1 or rows < 1:
        raise argparse.ArgumentTypeError("Grid dimensions must be positive integers.")
    return cols, rows


def collect_images(
    inputs: list[Path],
    output_dir: Path | None,
    default_folder_name: str,
    suffix: str,
    recursive: bool,
) -> list[tuple[Path, Path]]:
    """Return list of (source_path, destination_path) pairs."""
    pairs: list[tuple[Path, Path]] = []
    resolved_out = output_dir.resolve() if output_dir else None

    for item in inputs:
        if not item.exists():
            print(f"Warning: skipping missing path: {item}", file=sys.stderr)
            continue

        if item.is_file():
            if item.suffix.lower() not in IMAGE_EXTENSIONS:
                print(f"Warning: skipping non-image file: {item}", file=sys.stderr)
                continue
            dest_dir = output_dir if output_dir else item.parent / default_folder_name
            dest_path = dest_dir / f"{item.stem}{suffix}{item.suffix}"
            pairs.append((item, dest_path))
        elif item.is_dir():
            default_out = output_dir if output_dir else item / default_folder_name
            skip_dir = resolved_out or default_out.resolve()
            iterator: Iterable[Path] = item.rglob("*") if recursive else item.iterdir()
            for candidate in sorted(iterator):
                if not candidate.is_file():
                    continue
                if candidate.suffix.lower() not in IMAGE_EXTENSIONS:
                    continue
                # Avoid reprocessing files inside the output directory
                if skip_dir in candidate.resolve().parents:
                    continue
                if suffix and candidate.stem.endswith(suffix):
                    continue
                rel_parent = candidate.parent.relative_to(item)
                dest_dir = default_out / rel_parent
                dest_path = dest_dir / f"{candidate.stem}{suffix}{candidate.suffix}"
                pairs.append((candidate, dest_path))

    return pairs


def draw_guides(
    im: Image.Image,
    cols: int = 3,
    rows: int = 3,
    show_center: bool = True,
    show_center_axes: bool = False,
    show_diagonals: bool = False,
    line_scale: float = 1.0,
) -> Image.Image:
    """Return a copy of `im` with composition guidelines and center point drawn."""
    from PIL import Image, ImageDraw, ImageOps

    base = ImageOps.exif_transpose(im).convert("RGBA")
    w, h = base.size
    short = min(w, h)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    inner_w = max(1, round(short * 0.0016 * line_scale))
    halo_pad = max(1, round(short * 0.0014 * line_scale))
    outer_w = inner_w + halo_pad * 2

    shadow_color = (0, 0, 0, 145)
    line_color = (255, 255, 255, 220)
    aux_shadow = (0, 0, 0, 100)
    aux_line = (255, 255, 255, 140)

    aux_lines: list[tuple[tuple[float, float], tuple[float, float]]] = []
    if show_diagonals:
        aux_lines.extend([((0, 0), (w, h)), ((w, 0), (0, h))])
    if show_center_axes:
        aux_lines.extend([((w / 2.0, 0), (w / 2.0, h)), ((0, h / 2.0), (w, h / 2.0))])

    aux_inner_w = max(1, round(inner_w * 0.75))
    aux_outer_w = aux_inner_w + max(1, round(halo_pad * 0.75)) * 2
    for p1, p2 in aux_lines:
        draw.line([p1, p2], fill=aux_shadow, width=aux_outer_w)
    for p1, p2 in aux_lines:
        draw.line([p1, p2], fill=aux_line, width=aux_inner_w)

    # Main NxM gridlines
    grid_lines: list[tuple[tuple[int, int], tuple[int, int]]] = []
    for i in range(1, cols):
        x = round(w * i / cols)
        grid_lines.append(((x, 0), (x, h)))
    for j in range(1, rows):
        y = round(h * j / rows)
        grid_lines.append(((0, y), (w, y)))

    for p1, p2 in grid_lines:
        draw.line([p1, p2], fill=shadow_color, width=outer_w)
    for p1, p2 in grid_lines:
        draw.line([p1, p2], fill=line_color, width=inner_w)

    # Center point: high-contrast crosshair + concentric dot
    if show_center:
        cx, cy = w / 2.0, h / 2.0
        cross_arm = max(12, round(short * 0.022 * line_scale))
        cross_gap = max(6, round(short * 0.007 * line_scale))
        dot_r = max(4, round(short * 0.0045 * line_scale))
        ring_r = dot_r + max(2, round(short * 0.002 * line_scale))
        halo_r = ring_r + max(2, round(short * 0.0015 * line_scale))

        arms = [
            ((cx - cross_arm, cy), (cx - cross_gap, cy)),
            ((cx + cross_gap, cy), (cx + cross_arm, cy)),
            ((cx, cy - cross_arm), (cx, cy - cross_gap)),
            ((cx, cy + cross_gap), (cx, cy + cross_arm)),
        ]
        for p1, p2 in arms:
            draw.line([p1, p2], fill=(0, 0, 0, 180), width=outer_w)
        for p1, p2 in arms:
            draw.line([p1, p2], fill=(255, 255, 255, 240), width=inner_w)

        draw.ellipse([cx - halo_r, cy - halo_r, cx + halo_r, cy + halo_r], fill=(0, 0, 0, 200))
        draw.ellipse([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r], fill=(255, 255, 255, 250))
        draw.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=(255, 59, 48, 255))

    return Image.alpha_composite(base, overlay)


def save_image(im: Image.Image, dest: Path, icc_profile: bytes | None, quality: int) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    ext = dest.suffix.lower()
    kwargs: dict = {}
    if icc_profile:
        kwargs["icc_profile"] = icc_profile

    if ext in {".jpg", ".jpeg"}:
        im.convert("RGB").save(dest, "JPEG", quality=quality, subsampling=0, **kwargs)
    elif ext == ".webp":
        im.convert("RGB").save(dest, "WEBP", quality=quality, **kwargs)
    elif ext == ".png":
        im.save(dest, "PNG", **kwargs)
    else:
        im.convert("RGB").save(dest, **kwargs)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create copies of images with composition gridlines and a center point."
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        type=Path,
        default=[Path(".")],
        help="Image file(s) or folder(s) to process (default: current directory).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output folder (default: <input_dir>/grid_<COLSxROWS>).",
    )
    parser.add_argument(
        "--grid",
        type=parse_grid,
        default=(3, 3),
        help="Grid divisions as N or COLSxROWS (default: 3x3).",
    )
    parser.add_argument(
        "--suffix",
        default="_grid",
        help="Filename suffix for output copies (default: _grid).",
    )
    parser.add_argument(
        "--no-center",
        action="store_true",
        help="Omit the center point marker.",
    )
    parser.add_argument(
        "--center-axes",
        action="store_true",
        help="Also draw subtle horizontal and vertical center lines.",
    )
    parser.add_argument(
        "--diagonals",
        action="store_true",
        help="Also draw subtle corner-to-corner diagonal lines.",
    )
    parser.add_argument(
        "--line-scale",
        type=float,
        default=1.0,
        help="Scale factor for line thickness and center marker size (default: 1.0).",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=95,
        help="JPEG/WebP output quality 1-100 (default: 95).",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Include images in subdirectories.",
    )

    args = parser.parse_args()

    try:
        from PIL import Image
    except ImportError:
        sys.exit("Error: Pillow is required. Install it with: pip install pillow")

    cols, rows = args.grid
    default_folder_name = f"grid_{cols}x{rows}"
    pairs = collect_images(args.inputs, args.output, default_folder_name, args.suffix, args.recursive)

    if not pairs:
        print("No matching images found.", file=sys.stderr)
        return 1

    print(f"Processing {len(pairs)} image(s) with {cols}x{rows} grid...")
    for src, dest in pairs:
        with Image.open(src) as im:
            icc = im.info.get("icc_profile")
            out_im = draw_guides(
                im,
                cols=cols,
                rows=rows,
                show_center=not args.no_center,
                show_center_axes=args.center_axes,
                show_diagonals=args.diagonals,
                line_scale=args.line_scale,
            )
        save_image(out_im, dest, icc, args.quality)
        print(f"  {src.name} -> {dest}")

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
