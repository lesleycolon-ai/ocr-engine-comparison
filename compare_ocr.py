"""Run Tesseract, PaddleOCR and EasyOCR on the same scanned pages and compare them."""
import csv
import re
import time
from pathlib import Path

import cv2
import easyocr
import fitz
import numpy as np
import pytesseract
from paddleocr import PaddleOCR

PDF = "sample_document_scanned.pdf"
OUT = Path("results")

# Values from the made-up document that a reviewer would need to get right.
KEY_VALUES = ["15 to 25", "4 to 37", "24 months", "Section 4.2", "FV-MP-200", "L26-0417",
              "ISO 9001", "123 C", "27.0 to 45.0 kGy", "0.25 EU/mL", "FV-MD-050", "L26-0522",
              "FV-SOP-031", "0.8 bar", "Seal intact", "QA APPROVED"]


def load_pages(path):
    pages = []
    for page in fitz.open(path):
        pix = page.get_pixmap(dpi=200)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
        pages.append(cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    return pages


def tesseract(img):
    d = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    return [(t, float(c) / 100) for t, c in zip(d["text"], d["conf"]) if t.strip() and float(c) >= 0]


def main():
    OUT.mkdir(exist_ok=True)
    pages = load_pages(PDF)
    paddle = PaddleOCR(lang="en", ocr_version="PP-OCRv4", show_log=False)
    reader = easyocr.Reader(["en"], gpu=False, verbose=False)
    engines = {
        "Tesseract": tesseract,
        "PaddleOCR": lambda im: [line[1] for line in (paddle.ocr(im, cls=False)[0] or [])],
        "EasyOCR": lambda im: [(t, float(c)) for _, t, c in reader.readtext(im)],
    }
    rows = []
    for name, run in engines.items():
        start = time.time()
        found = [run(p) for p in pages]
        seconds = time.time() - start
        items = [item for page in found for item in page]
        text = "\n\n".join("\n".join(t for t, _ in page) if name != "Tesseract"
                           else " ".join(t for t, _ in page) for page in found)
        (OUT / f"{name.lower()}.txt").write_text(text, encoding="utf-8")
        flat = re.sub(r"\s+", " ", text)
        missed = [v for v in KEY_VALUES if v not in flat]
        rows.append({"engine": name, "text_items": len(items),
                     "avg_confidence": round(float(np.mean([c for _, c in items])), 3),
                     "seconds": round(seconds, 1),
                     "key_values_exact": f"{len(KEY_VALUES) - len(missed)}/{len(KEY_VALUES)}",
                     "missed": "; ".join(missed)})
        print(rows[-1], flush=True)
    with open(OUT / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
