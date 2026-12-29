# OCR Engine Comparison

Tesseract, PaddleOCR and EasyOCR run on the same scanned quality document. I built this as an extern in the Pfizer externship through Extern.

All results below come from a **made-up sample document** (a fictional company with invented values), created by `make_sample.py`.

## Results

| Engine | Text items | Avg. confidence | Seconds (CPU) | Key values exact | Missed |
|---|---|---|---|---|---|
| Tesseract | 194 | 0.949 | 2.8 | 15/16 | QA APPROVED |
| PaddleOCR | 55 | 0.992 | 4.7 | 16/16 | none |
| EasyOCR | 64 | 0.889 | 54.5 | 14/16 | 0.25 EU/mL; QA APPROVED |

- Text items are words for Tesseract and text regions for the other two, so the counts aren't comparable. Confidence scales also differ between engines.
- The sample is a clean, computer-made scan of three pages. Real scans are harder, so check important values by hand.

## Original run

I first ran this comparison on a document I can't share. These scores came from that run:

| Engine | Text items | Avg. confidence | Seconds |
|---|---|---|---|
| Tesseract | 245 words | 0.873 | 3.7 |
| PaddleOCR | 35 regions | 0.969 | 60.3 |
| EasyOCR | 43 regions | 0.758 | 99.7 |

In that run PaddleOCR kept labels with their values, no engine read the rotated approval stamp, and I recommended human review.

## Run it

Install the Tesseract program, then:

```bash
pip install -r requirements.txt
python make_sample.py
python compare_ocr.py
```
