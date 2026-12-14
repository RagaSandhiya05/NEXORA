import re


class CitationManager:
    """Validates answer citations against retrieved document sources."""

    CITATION_PATTERN = re.compile(r"\[(S\d+)\]")

    def process(self, answer: str, sources: list[dict]) -> dict:
        """Extract valid citations and map them to PDF pages."""

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Answer cannot be empty.")

        if not isinstance(sources, list):
            raise ValueError("Sources must be provided as a list.")

        # Build a lookup using only valid source metadata.
        source_lookup = {}

        for source in sources:
            if not isinstance(source, dict):
                continue

            source_id = source.get("source_id")
            filename = source.get("source")

            if not isinstance(source_id, str):
                continue

            if not re.fullmatch(r"S\d+", source_id):
                continue

            if not isinstance(filename, str) or not filename.strip():
                continue

            # Keep the first occurrence of each source ID.
            source_lookup.setdefault(source_id, {
                "source_id": source_id,
                "source": filename.strip(),
                "page": source.get("page", "Unknown")
            })

        # Extract citation IDs in the order they appear.
        mentioned_ids = list(dict.fromkeys(
            self.CITATION_PATTERN.findall(answer)
        ))

        valid_ids = [
            source_id
            for source_id in mentioned_ids
            if source_id in source_lookup
        ]

        invalid_ids = [
            source_id
            for source_id in mentioned_ids
            if source_id not in source_lookup
        ]

        # Build citation entries only from verified source metadata.
        citations = []

        for source_id in valid_ids:
            source = source_lookup[source_id]
            page = source["page"]

            citations.append({
                "source_id": source_id,
                "source": source["source"],
                "page": page,
                "label": f"{source['source']} - Page {page}"
            })

        return {
            "answer": answer.strip(),
            "citations": citations,
            "cited_source_ids": valid_ids,
            "invalid_citations": invalid_ids,
            "has_citations": bool(valid_ids),
            "missing_citations": not bool(valid_ids)
        }
