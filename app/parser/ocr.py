"""
ocr.py
------
Reads text out of scanned (image-only) PDF pages with Tesseract.

How it works: the page is rendered to a PNG image with PyMuPDF, then the
`tesseract` command-line program turns the image into text. We call the
program directly (instead of a Python wrapper) so the project needs NO
extra pip packages — just `sudo apt install tesseract-ocr`.

Honest limits: Tesseract reads printed text well. Handwriting, very
low-resolution photos and heavily skewed pages give poor or empty results.
"""

import os
import shutil
import subprocess
import tempfile

from app.config import OCR_DPI, OCR_LANGUAGE

INSTALL_HINT = "sudo apt install tesseract-ocr"


def tesseract_available() -> bool:
    """True if the `tesseract` program is installed and on PATH."""
    return shutil.which("tesseract") is not None


def ocr_page(page) -> str:
    """
    OCRs one PyMuPDF page object and returns its text.
    Raises RuntimeError with a readable message if Tesseract fails
    (for example a missing language pack).
    """
    pixmap = page.get_pixmap(dpi=OCR_DPI)
    with tempfile.TemporaryDirectory() as folder:
        image_path = os.path.join(folder, "page.png")
        pixmap.save(image_path)
        try:
            result = subprocess.run(
                ["tesseract", image_path, "stdout", "-l", OCR_LANGUAGE, "--psm", "3"],
                capture_output=True, text=True, timeout=180,
            )
        except FileNotFoundError:
            raise RuntimeError(f"Tesseract isn't installed. Run: {INSTALL_HINT}")
        except subprocess.TimeoutExpired:
            raise RuntimeError("OCR took too long on one page (over 3 minutes).")

    if result.returncode != 0:
        message = (result.stderr or "").strip().splitlines()
        detail = message[-1] if message else "unknown error"
        if "Failed loading language" in (result.stderr or "") or "Error opening data file" in (result.stderr or ""):
            detail = (f"Language '{OCR_LANGUAGE}' isn't installed. "
                      f"Run: sudo apt install tesseract-ocr-{OCR_LANGUAGE.split('+')[0]}")
        raise RuntimeError(f"OCR failed: {detail[:200]}")
    return result.stdout
