"""Extract text from PDF and image documents, with OCR fallback."""

from io import BytesIO
from pathlib import Path
from typing import Any

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}


class DocumentProcessingError(ValueError):
    """Raised when an uploaded document cannot be processed."""


def _run_ocr(image: Any) -> str:
    try:
        import pytesseract
        return pytesseract.image_to_string(image)
    except ImportError as exc:
        raise DocumentProcessingError(
            "OCR dependencies are missing. Install Pillow and pytesseract."
        ) from exc
    except Exception as exc:
        # Tesseract is a separate Windows application, not just a pip package.
        raise DocumentProcessingError(
            "OCR could not run. Install the Tesseract OCR application and ensure "
            "its executable is available on PATH."
        ) from exc


def extract_document(filename: str, content: bytes) -> dict[str, Any]:
    """Return extracted text, per-page text, and non-fatal processing warnings."""
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise DocumentProcessingError(
            "Unsupported file type. Upload a PDF, PNG, JPG, or JPEG document."
        )
    if not content:
        raise DocumentProcessingError("The uploaded file is empty.")

    warnings: list[str] = []
    pages: list[dict[str, Any]] = []

    if suffix == ".pdf":
        try:
            import fitz
        except ImportError as exc:
            raise DocumentProcessingError(
                "PyMuPDF is not installed. Run: pip install PyMuPDF"
            ) from exc

        try:
            pdf = fitz.open(stream=content, filetype="pdf")
        except Exception as exc:
            raise DocumentProcessingError("The PDF is damaged or unreadable.") from exc

        if pdf.is_encrypted:
            pdf.close()
            raise DocumentProcessingError(
                "This PDF is password-protected. Upload an unlocked copy."
            )

        try:
            for page_index, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()
                if len(text) < 25:
                    try:
                        from PIL import Image
                        pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                        image = Image.open(BytesIO(pixmap.tobytes("png")))
                        text = _run_ocr(image).strip()
                    except DocumentProcessingError as exc:
                        warnings.append(
                            f"Page {page_index}: selectable text was not found and OCR "
                            f"was unavailable. {exc}"
                        )
                    except ImportError:
                        warnings.append(
                            f"Page {page_index}: install Pillow to OCR scanned PDF pages."
                        )
                pages.append({"page_number": page_index, "text": text})
        finally:
            pdf.close()

    else:
        try:
            from PIL import Image, UnidentifiedImageError
            image = Image.open(BytesIO(content)).convert("RGB")
        except ImportError as exc:
            raise DocumentProcessingError(
                "Pillow is not installed. Run: pip install Pillow"
            ) from exc
        except Exception as exc:
            raise DocumentProcessingError("The uploaded image is unreadable.") from exc

        try:
            text = _run_ocr(image).strip()
        except DocumentProcessingError as exc:
            warnings.append(str(exc))
            text = ""
        pages.append({"page_number": 1, "text": text})

    combined_text = "\n\n".join(
        f"[Page {page['page_number']}]\n{page['text']}"
        for page in pages if page["text"]
    )
    if not combined_text.strip():
        warnings.append(
            "No readable text was extracted. Try a clearer scan or check the OCR setup."
        )

    return {
        "text": combined_text,
        "pages": pages,
        "page_count": len(pages),
        "warnings": list(dict.fromkeys(warnings)),
    }
