"""Pure-Python text chunker — no langchain/torch dependency."""


class RecursiveTextSplitter:
    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        separators: list[str] | None = None,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = separators or ["\n\n", "\n", ". ", " ", ""]

    def split_text(self, text: str) -> list[str]:
        return self._split(text, self.separators)

    def _split(self, text: str, separators: list[str]) -> list[str]:
        if len(text) <= self.chunk_size:
            stripped = text.strip()
            return [stripped] if stripped else []

        sep = separators[0] if separators else ""
        remaining_seps = separators[1:] if len(separators) > 1 else [""]

        if sep:
            parts = text.split(sep)
        else:
            # Character-level split as last resort
            parts = list(text)

        chunks = []
        current = ""

        for part in parts:
            candidate = current + sep + part if current else part
            if len(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    # If current chunk is still too big, split recursively
                    if len(current) > self.chunk_size and remaining_seps:
                        chunks.extend(self._split(current, remaining_seps))
                    else:
                        stripped = current.strip()
                        if stripped:
                            chunks.append(stripped)

                    # Start new chunk with overlap from end of previous
                    if self.chunk_overlap > 0 and current:
                        overlap_text = current[-self.chunk_overlap :]
                        current = overlap_text + sep + part if overlap_text else part
                    else:
                        current = part
                else:
                    # Single part exceeds chunk_size, split recursively
                    if remaining_seps:
                        chunks.extend(self._split(part, remaining_seps))
                    else:
                        # Hard split at chunk_size
                        for i in range(0, len(part), self.chunk_size - self.chunk_overlap):
                            chunk = part[i : i + self.chunk_size].strip()
                            if chunk:
                                chunks.append(chunk)

        if current.strip():
            if len(current) > self.chunk_size and remaining_seps:
                chunks.extend(self._split(current, remaining_seps))
            else:
                chunks.append(current.strip())

        return chunks


_splitter = RecursiveTextSplitter(chunk_size=512, chunk_overlap=50)


def chunk_text(text: str) -> list[str]:
    return _splitter.split_text(text)
