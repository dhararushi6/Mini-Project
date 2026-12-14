"""Extract text from PDF and image documents, with OCR fallback."""

from io import BytesIO
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}


class DocumentProcessingError(ValueError):
    """Raised when an uploaded document cannot be processed."""


def _run_ocr(image: Any, language: str = "eng") -> str:
    try:
        if language not in {"eng", "hin", "kan", "eng+hin", "eng+kan"}:
            raise DocumentProcessingError("Unsupported OCR language selection.")
        executable = os.getenv("TESSERACT_CMD") or shutil.which("tesseract")
        if not executable and os.name == "nt":
            default_path = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Tesseract-OCR/tesseract.exe"
            if default_path.is_file():
                executable = str(default_path)
        executable = executable or "tesseract"
        project_data = Path(__file__).resolve().parents[4] / "data/ocr/tessdata"
        args = [executable, "stdin", "stdout", "-l", language]
        if project_data.is_dir():
            missing = [item for item in language.split("+") if not (project_data / f"{item}.traineddata").is_file()]
            if missing:
                raise DocumentProcessingError("Missing Tesseract language data: " + ", ".join(missing))
            args.extend(["--tessdata-dir", str(project_data)])
        image_data = BytesIO()
        image.save(image_data, format="PNG")
        result = subprocess.run(args, input=image_data.getvalue(), capture_output=True, timeout=120,
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                                check=False)
        if result.returncode:
            raise DocumentProcessingError("OCR failed. Check that Tesseract and the selected language data are installed.")
        return result.stdout.decode("utf-8", errors="replace")
    except DocumentProcessingError:
        raise
    except Exception as exc:
        # Tesseract is a separate Windows application, not just a pip package.
        raise DocumentProcessingError(
            "OCR could not run. Install the Tesseract OCR application and ensure "
            "its executable is available on PATH."
        ) from exc


def extract_document(filename: str, content: bytes, ocr_language: str = "eng") -> dict[str, Any]:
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
            import pymupdf as fitz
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
                        text = _run_ocr(image, ocr_language).strip()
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
            text = _run_ocr(image, ocr_language).strip()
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
