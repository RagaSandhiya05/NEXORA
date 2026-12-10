def chunk_pages(
    pages: list[dict],
    chunk_size: int = 180,
    overlap: int = 30,
) -> list[dict]:
    """
    Split page text into word-based chunks.

    Each chunk retains its source filename and original page number.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    chunks = []

    for page in pages:
        words = page["text"].split()
        start = 0
        page_chunk_index = 0

        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_words = words[start:end]

            if chunk_words:
                chunks.append({
                    "text": " ".join(chunk_words),
                    "source": page["source"],
                    "page": page["page"],
                    "chunk_index": page_chunk_index,
                    "word_count": len(chunk_words),
                })
                page_chunk_index += 1

            if end == len(words):
                break

            start = end - overlap

    return chunks
