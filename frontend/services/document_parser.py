
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from docx import Document


def extract_text(uploaded_file):
    file_name = uploaded_file.name
    extension = Path(file_name).suffix.lower()
    file_bytes = uploaded_file.getvalue()

    if extension == ".pdf":
        return extract_pdf(file_bytes)

    elif extension == ".docx":
        return extract_docx(file_bytes)

    elif extension == ".txt":
        return extract_txt(file_bytes)

    else:
        raise ValueError("Unsupported document format.")


def extract_pdf(file_bytes):
    reader = PdfReader(BytesIO(file_bytes))
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        if page_text.strip():
            pages.append(
                f"\n--- Page {page_number} ---\n{page_text}"
            )

    extracted_text = "\n".join(pages)

    if not extracted_text.strip():
        raise ValueError(
            "No readable text found. This may be a scanned PDF."
        )

    return extracted_text


def extract_docx(file_bytes):
    document = Document(BytesIO(file_bytes))

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    extracted_text = "\n".join(paragraphs)

    if not extracted_text.strip():
        raise ValueError("No readable text found in this DOCX file.")

    return extracted_text


def extract_txt(file_bytes):
    try:
        extracted_text = file_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        extracted_text = file_bytes.decode("utf-8", errors="replace")

    if not extracted_text.strip():
        raise ValueError("The uploaded text file is empty.")

    return extracted_text

