"""Document ingestion: parse, chunk, embed locally, persist to Chroma."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from .config import settings

FRONT_MATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
    """Split a simple YAML front-matter block from the document body."""
    match = FRONT_MATTER.match(text)
    if not match:
        return {}, text
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, text[match.end() :]


def flatten_tables(text: str) -> str:
    """Convert markdown tables to sentences.

    A clause inside a table cell is not a quotable clause: the model compresses
    the row, the quote no longer matches, and a correct answer is discarded.
    Rewriting tables as labelled sentences at ingest time keeps the fact and makes
    it citable. Observed on Q06 (incident reporting severity table); see
    docs/experiments.md.
    """
    lines = text.splitlines()
    out: list[str] = []
    block: list[str] = []

    def flush(rows: list[str]) -> list[str]:
        parsed = [[cell.strip() for cell in row.strip().strip("|").split("|")] for row in rows]
        parsed = [row for row in parsed if not all(set(cell) <= set("-: ") for cell in row)]
        if len(parsed) < 2:
            return []
        header = parsed[0]
        sentences = []
        for row in parsed[1:]:
            parts = [
                f"{header[i] or 'Item'}: {cell}"
                for i, cell in enumerate(row)
                if i < len(header) and cell
            ]
            if parts:
                sentences.append("; ".join(parts) + ".")
        return sentences

    for line in lines:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        if block:
            out.extend(flush(block))
            block = []
        out.append(line)
    if block:
        out.extend(flush(block))
    return "\n".join(out)


def split_sections(body: str) -> list[tuple[str, str]]:
    """Split a markdown document on level-2 headings into (section, text) pairs."""
    parts = re.split(r"^##\s+(.+)$", body, flags=re.M)
    sections: list[tuple[str, str]] = []
    if parts[0].strip():
        sections.append(("Introduction", parts[0].strip()))
    for i in range(1, len(parts), 2):
        title = parts[i].strip()
        content = parts[i + 1].strip() if i + 1 < len(parts) else ""
        if content:
            sections.append((title, content))
    return sections


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    """Character-based chunking with overlap, preferring paragraph boundaries."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= size:
            current = f"{current}\n\n{para}".strip()
            continue
        if current:
            chunks.append(current)
        while len(para) > size:
            chunks.append(para[:size])
            para = para[max(0, size - overlap) :]
        current = para
    if current:
        chunks.append(current)
    # apply overlap between adjacent chunks for context continuity
    if overlap > 0 and len(chunks) > 1:
        merged = [chunks[0]]
        for prev, nxt in zip(chunks, chunks[1:]):
            merged.append((prev[-overlap:] + "\n\n" + nxt).strip())
        chunks = merged
    return chunks


def iter_documents(raw_dir: Path):
    """Yield (path, metadata, body) for every markdown document."""
    for path in sorted(raw_dir.rglob("*.md")):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
        if not meta.get("doc_id"):
            continue
        yield path, meta, body


def build_records(raw_dir: Path) -> list[dict]:
    """Convert every document into chunk records ready for embedding."""
    records: list[dict] = []
    for path, meta, body in iter_documents(raw_dir):
        for section, content in split_sections(flatten_tables(body)):
            for index, chunk in enumerate(chunk_text(content, settings.chunk_size, settings.chunk_overlap)):
                chunk_id = f"{meta['doc_id']}::{section}::{index}"
                records.append(
                    {
                        "id": chunk_id,
                        "text": chunk,
                        "metadata": {
                            "doc_id": meta["doc_id"],
                            "title": meta.get("title", path.stem),
                            "section": section,
                            "audience": meta.get("audience", "staff"),
                            "effective_date": meta.get("effective_date", ""),
                            "source_file": path.name,
                        },
                    }
                )
    return records


@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    """Load the local embedding model once per process.

    Imported lazily so the pure parsing and chunking functions, and the tests
    that cover them, do not need torch installed. CI runs without the heavy
    stack; see .github/workflows/ci.yml.
    """
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.embed_model)


def get_collection():
    """Open (or create) the persistent Chroma collection."""
    import chromadb

    client = chromadb.PersistentClient(path=settings.chroma_dir)
    return client.get_or_create_collection(
        name=settings.collection, metadata={"hnsw:space": "cosine"}
    )


def index() -> int:
    """Embed and upsert all chunks. Returns the number of chunks indexed."""
    records = build_records(Path(settings.raw_dir))
    if not records:
        raise SystemExit("No documents found. Check RAW_DIR and front matter.")

    Path(settings.processed_dir).mkdir(parents=True, exist_ok=True)
    out = Path(settings.processed_dir) / "chunks.jsonl"
    with out.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    embedder = get_embedder()
    collection = get_collection()
    batch = 32
    for start in range(0, len(records), batch):
        slice_ = records[start : start + batch]
        embeddings = embedder.encode([r["text"] for r in slice_], normalize_embeddings=True)
        collection.upsert(
            ids=[r["id"] for r in slice_],
            documents=[r["text"] for r in slice_],
            metadatas=[r["metadata"] for r in slice_],
            embeddings=[e.tolist() for e in embeddings],
        )
    return len(records)


if __name__ == "__main__":
    count = index()
    print(f"Indexed {count} chunks from {settings.raw_dir}")
