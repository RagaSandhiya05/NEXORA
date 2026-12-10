import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.ingestion.pdf_loader import load_pdf_pages
from src.ingestion.text_cleaner import clean_text
from src.ingestion.chunker import chunk_pages
from src.embeddings.embedder import EmbeddingEngine
from src.vectorstore.chroma_store import ChromaVectorStore


PDF_DIR = PROJECT_ROOT / "data" / "sample_pdfs"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
BATCH_SIZE = 32


def load_all_chunks():
    """Extract, clean, and chunk every PDF."""

    pdf_files = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF documents found in {PDF_DIR}"
        )

    all_chunks = []

    print("\nLoading and preparing documents...")

    for pdf_file in pdf_files:
        pages = load_pdf_pages(pdf_file)

        for page in pages:
            page["text"] = clean_text(page["text"])

        pages = [
            page for page in pages
            if page["text"]
        ]

        chunks = chunk_pages(pages)
        all_chunks.extend(chunks)

        print(
            f"{pdf_file.name}: "
            f"{len(pages)} pages, {len(chunks)} chunks"
        )

    return all_chunks, len(pdf_files)


def index_documents():
    print("\nNEXORA - VECTOR INDEXING PIPELINE")
    print("=" * 55)

    chunks, document_count = load_all_chunks()

    print(f"\nTotal documents : {document_count}")
    print(f"Total chunks    : {len(chunks)}")

    print("\nInitializing embedding engine...")

    embedder = EmbeddingEngine(
        model_name=EMBEDDING_MODEL
    )

    vector_store = ChromaVectorStore(
        persist_directory=str(CHROMA_DIR),
        collection_name="nexora_documents",
    )

    total_indexed = 0

    print("\nGenerating embeddings and indexing chunks...")

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]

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

        print(
            f"Processed {min(start + len(batch), len(chunks))}"
            f"/{len(chunks)} chunks"
        )

    print("\n" + "=" * 55)
    print("VECTOR INDEXING COMPLETED")
    print("=" * 55)

    print(f"Documents processed : {document_count}")
    print(f"Chunks indexed      : {total_indexed}")
    print(f"ChromaDB count      : {vector_store.count()}")
    print(f"Database location   : {CHROMA_DIR.resolve()}")

    if vector_store.count() < total_indexed:
        raise RuntimeError(
            "ChromaDB verification failed."
        )

    print("\nIndex validation: PASSED")


if __name__ == "__main__":
    index_documents()
