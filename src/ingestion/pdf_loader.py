from pathlib import Path
import pymupdf


def load_pdf_pages(pdf_path: str | Path) -> list[dict]:
    """
    Extract text page by page from a PDF.

    Returns one record per non-empty page, preserving source metadata.
    """
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a PDF file: {pdf_path}")

    pages = []

    with pymupdf.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text")

            if text and text.strip():
                pages.append({
                    "text": text,
                    "source": pdf_path.name,
                    "page": page_number,
                    "total_pages": len(document),
                })

    return pages
