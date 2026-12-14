from pathlib import Path

from src.ingestion.pdf_loader import load_pdf_pages
from src.ingestion.text_cleaner import clean_text
from src.ingestion.chunker import chunk_pages


def index_pdf_file(
    pdf_path: str | Path,
    embedder,
    vector_store,
    batch_size: int = 32,
) -> dict:
    """
    Extract, clean, chunk, embed, and index a single PDF.

    The embedding engine and vector store are injected so the
    application can reuse its existing cached resources.
    """

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files can be indexed.")

    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero.")

    # 1. Extract PDF pages
    pages = load_pdf_pages(pdf_path)

    if not pages:
        raise ValueError(
            f"No extractable text found in {pdf_path.name}. "
            "The PDF may be scanned or empty."
        )

    # 2. Clean extracted text
    for page in pages:
        page["text"] = clean_text(page["text"])

    pages = [
        page for page in pages
        if page["text"]
    ]

    if not pages:
        raise ValueError(
            f"No usable text found in {pdf_path.name} after cleaning."
        )

    # 3. Generate chunks
    chunks = chunk_pages(pages)

    if not chunks:
        raise ValueError(
            f"No text chunks could be generated for {pdf_path.name}."
        )

    # 4. Generate embeddings and store in batches
    total_indexed = 0

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]

        texts = [
            chunk["text"]
            for chunk in batch
        ]

        embeddings = embedder.embed_documents(texts)

        indexed = vector_store.add_chunks(
            chunks=batch,
            embeddings=embeddings,
        )

        total_indexed += indexed

    if total_indexed != len(chunks):
        raise RuntimeError(
            f"Indexing verification failed for {pdf_path.name}. "
            f"Expected {len(chunks)} chunks, indexed {total_indexed}."
        )

    return {
        "filename": pdf_path.name,
        "pages_processed": len(pages),
        "chunks_created": len(chunks),
        "chunks_indexed": total_indexed,
        "total_indexed_chunks": vector_store.count(),
        "status": "success",
    }
