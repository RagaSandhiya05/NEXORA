import sys
from pathlib import Path

# Make the project root importable
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.ingestion.pdf_loader import load_pdf_pages
from src.ingestion.text_cleaner import clean_text
from src.ingestion.chunker import chunk_pages


PDF_DIR = PROJECT_ROOT / "data" / "sample_pdfs"


def ingest_documents():
    pdf_files = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF documents found in {PDF_DIR}"
        )

    all_pages = []
    all_chunks = []

    print("\nNEXORA - PDF INGESTION PIPELINE")
    print("=" * 55)

    for pdf_file in pdf_files:
        pages = load_pdf_pages(pdf_file)

        for page in pages:
            page["text"] = clean_text(page["text"])

        pages = [page for page in pages if page["text"]]

        chunks = chunk_pages(pages)

        all_pages.extend(pages)
        all_chunks.extend(chunks)

        print(
            f"{pdf_file.name}: "
            f"{len(pages)} pages | {len(chunks)} chunks"
        )

    print("\n" + "=" * 55)
    print(f"Documents processed : {len(pdf_files)}")
    print(f"Pages extracted     : {len(all_pages)}")
    print(f"Chunks generated    : {len(all_chunks)}")

    print("\nSample chunk:")
    if all_chunks:
        sample = all_chunks[0]
        print(f"Source : {sample['source']}")
        print(f"Page   : {sample['page']}")
        print(f"Text   : {sample['text'][:300]}...")

    print("\nIngestion completed successfully.")

    return all_pages, all_chunks


if __name__ == "__main__":
    ingest_documents()
