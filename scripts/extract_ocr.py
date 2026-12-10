#!/usr/bin/env python3
"""Filter images containing text and write <stem>.ocr.txt sidecar files."""

from __future__ import annotations

import argparse
import re
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pytesseract
from PIL import Image, ImageOps, UnidentifiedImageError

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
    ".tif",
    ".tiff",
    ".gif",
}


def count_alphanumeric(text: str) -> int:
    """Count letters and digits (including accented characters) to filter noise."""
    return len(re.findall(r"[^\W_]", text, flags=re.UNICODE))


def preprocess_for_ocr(img: Image.Image, max_side: int = 2400) -> Image.Image:
    """Normalize orientation, downscale huge images for speed, and convert to grayscale."""
    img = ImageOps.exif_transpose(img)
    if img.mode == "P" and "transparency" in img.info:
        img = img.convert("RGBA")
    if img.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", img.size, (255, 255, 255))
        alpha = img.getchannel("A")
        bg.paste(img.convert("RGB"), mask=alpha)
        img = bg

    w, h = img.size
    longest = max(w, h)
    if longest > max_side:
        scale = max_side / longest
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)

    return img.convert("L")


def process_image(
    image_path: Path,
    lang: str,
    min_chars: int,
    min_confidence: float,
    max_side: int,
    overwrite: bool,
) -> tuple[Path, str, int]:
    """Run OCR on one image. Returns (path, status, char_count)."""
    out_path = image_path.with_name(f"{image_path.stem}.ocr.txt")
    if out_path.exists() and not overwrite:
        return image_path, "skipped_existing", 0

    try:
        with Image.open(image_path) as raw_img:
            prepared = preprocess_for_ocr(raw_img, max_side=max_side)
    except (UnidentifiedImageError, OSError) as exc:
        return image_path, f"error_open ({exc})", 0

    try:
        data = pytesseract.image_to_data(
            prepared,
            lang=lang,
            output_type=pytesseract.Output.DICT,
        )
    except pytesseract.TesseractError as exc:
        return image_path, f"error_ocr ({exc})", 0

    confident_tokens: list[str] = []
    for raw_text, raw_conf in zip(data["text"], data["conf"]):
        token = raw_text.strip()
        if not token:
            continue
        try:
            conf = float(raw_conf)
        except ValueError:
            continue
        if conf >= min_confidence:
            confident_tokens.append(token)

    extracted = " ".join(confident_tokens).strip()
    meaningful_chars = count_alphanumeric(extracted)

    if meaningful_chars < min_chars:
        return image_path, "no_text", meaningful_chars

    out_path.write_text(extracted + "\n", encoding="utf-8")
    return image_path, "extracted", meaningful_chars


def collect_images(folder: Path, recursive: bool) -> list[Path]:
    iterator = folder.rglob("*") if recursive else folder.iterdir()
    files = [
        p
        for p in iterator
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTENSIONS
        and not p.name.startswith("._")  # skip macOS AppleDouble files
    ]
    return sorted(files)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract text from images that contain text into <name>.ocr.txt files."
    )
    parser.add_argument("folder", type=Path, help="Path to the folder containing pictures")
    parser.add_argument("-r", "--recursive", action="store_true", help="Scan subfolders too")
    parser.add_argument(
        "-l",
        "--lang",
        default="eng",
        help="Tesseract language(s), e.g. 'eng', 'ita', or 'eng+ita' (default: eng)",
    )
    parser.add_argument(
        "--min-chars",
        type=int,
        default=6,
        help="Minimum alphanumeric characters required to save a .ocr.txt file (default: 6)",
    )
    parser.add_argument(
        "--min-conf",
        type=float,
        default=45.0,
        help="Minimum Tesseract word confidence 0-100 to keep a token (default: 45.0)",
    )
    parser.add_argument(
        "--max-side",
        type=int,
        default=2400,
        help="Downscale images larger than this pixel dimension before OCR (default: 2400)",
    )
    parser.add_argument(
        "-w",
        "--workers",
        type=int,
        default=4,
        help="Number of parallel worker processes (default: 4)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing .ocr.txt files",
    )
    args = parser.parse_args()

    if not args.folder.is_dir():
        raise SystemExit(f"Folder not found: {args.folder}")

    images = collect_images(args.folder, recursive=args.recursive)
    if not images:
        print("No supported image files found.")
        return

    extracted_count = 0
    no_text_count = 0
    skipped_count = 0
    error_count = 0

    with ProcessPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {
            pool.submit(
                process_image,
                img_path,
                args.lang,
                args.min_chars,
                args.min_conf,
                args.max_side,
                args.overwrite,
            ): img_path
            for img_path in images
        }

        for fut in as_completed(futures):
            path, status, chars = fut.result()
            if status == "extracted":
                extracted_count += 1
                print(f"[TEXT] {path.name} -> {path.stem}.ocr.txt ({chars} chars)")
            elif status == "no_text":
                no_text_count += 1
            elif status == "skipped_existing":
                skipped_count += 1
            else:
                error_count += 1
                print(f"[WARN] {path.name}: {status}")

    print(
        f"\nDone. Total: {len(images)} | Extracted: {extracted_count} | "
        f"No text: {no_text_count} | Skipped: {skipped_count} | Errors: {error_count}"
    )


if __name__ == "__main__":
    main()
