# OCR development evaluation

Run `python scripts/evaluate_ocr_210.py` to evaluate 210 generated receipts (70 per language). The fixed seed produces dates and amounts across three rendering resolutions. All samples use one short, clean receipt template, so they do not represent diverse real-world scans, handwriting or document layouts.

The output in `data/processed/ocr_checks.json` includes the reference and recognized text, character edit counts, and exact date and amount matches. The report is replaced only when the complete run succeeds. Hindi samples use English + Hindi OCR, matching the suggested Hindi interface setting.

Run `python scripts/compare_ocr_modes.py` to compare Hindi-only and mixed OCR configurations on the same generated samples. The current saved comparison records both modes. It was used for selecting the default, so it is not an independent validation.

The app requires Tesseract and the English, Hindi and Kannada language packs. Results depend on their installed versions. Review all extracted values.
