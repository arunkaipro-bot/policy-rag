"""Retrieval with role-based filtering and a similarity gate for abstention."""

from __future__ import annotations

from .config import settings
from .ingest import get_collection, get_embedder


def role_filter(role: str) -> dict | None:
    """Staff may only see staff documents; admin sees everything."""
    if role == "admin":
        return None
    return {"audience": "staff"}


def search(query: str, role: str = "staff", k: int | None = None) -> list[dict]:
    """Return the top-k chunks with cosine similarity scores.

    A per-document cap is applied after the vector query. Without it, one long
    policy dominates the context and cross-document questions lose the second
    document they need — observed on Day 4 (see docs/experiments.md E-06).
    """
    collection = get_collection()
    want = k or settings.top_k
    embedding = get_embedder().encode([query], normalize_embeddings=True)[0].tolist()
    result = collection.query(
        query_embeddings=[embedding],
        n_results=max(want * 4, 20),
        where=role_filter(role),
        include=["documents", "metadatas", "distances"],
    )

    hits: list[dict] = []
    documents = result.get("documents") or [[]]
    metadatas = result.get("metadatas") or [[]]
    distances = result.get("distances") or [[]]
    ids = result.get("ids") or [[]]
    per_doc: dict[str, int] = {}
    for chunk_id, text, meta, distance in zip(ids[0], documents[0], metadatas[0], distances[0]):
        doc_id = meta.get("doc_id", "?")
        if per_doc.get(doc_id, 0) >= settings.max_per_doc:
            continue
        per_doc[doc_id] = per_doc.get(doc_id, 0) + 1
        hits.append(
            {
                "id": chunk_id,
                "text": text,
                "metadata": meta,
                "score": round(1.0 - float(distance), 4),
            }
        )
        if len(hits) >= want:
            break
    return hits


def has_sufficient_evidence(hits: list[dict]) -> bool:
    """Gate used for abstention: the best hit must clear the similarity floor."""
    return bool(hits) and hits[0]["score"] >= settings.min_score


if __name__ == "__main__":
    import sys

    question = sys.argv[1] if len(sys.argv) > 1 else "Within what time must medications be documented?"
    results = search(question)
    print(f"Query: {question}\nSufficient evidence: {has_sufficient_evidence(results)}\n")
    for hit in results:
        meta = hit["metadata"]
        print(f"[{hit['score']:.3f}] {meta['doc_id']} > {meta['section']}")
        print(hit["text"][:180].replace("\n", " "), "\n")
