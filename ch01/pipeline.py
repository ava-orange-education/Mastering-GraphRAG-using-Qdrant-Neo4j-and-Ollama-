"""A minimal vector-only RAG pipeline: ingest, embed, retrieve, generate.

The embedding function is passed in, so the same code runs with a real
sentence-transformers model on your machine and with a stub in the tests.
"""

from __future__ import annotations

import uuid
from typing import Callable, Sequence

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

EmbedFn = Callable[[Sequence[str]], list[list[float]]]

COLLECTION = "ch01_passages"
_NAMESPACE = uuid.UUID("6f1d3c1e-0b0a-4d6e-9d57-5b2d3a7f1c11")


def point_id(passage_id: str) -> str:
    """Deterministic UUID, so re-running ingestion overwrites rather than duplicates."""
    return str(uuid.uuid5(_NAMESPACE, passage_id))


def build_index(
    client: QdrantClient,
    passages: Sequence[tuple[str, str]],
    embed: EmbedFn,
    collection: str = COLLECTION,
) -> None:
    vectors = embed([text for _, text in passages])
    size = len(vectors[0])

    if not client.collection_exists(collection):
        client.create_collection(
            collection_name=collection,
            vectors_config=VectorParams(size=size, distance=Distance.COSINE),
        )

    client.upsert(
        collection_name=collection,
        points=[
            PointStruct(
                id=point_id(pid),
                vector=vec,
                payload={"passage_id": pid, "text": text},
            )
            for (pid, text), vec in zip(passages, vectors)
        ],
    )


def retrieve(
    client: QdrantClient,
    question: str,
    embed: EmbedFn,
    k: int = 3,
    collection: str = COLLECTION,
) -> list[dict]:
    qvec = embed([question])[0]
    hits = client.query_points(
        collection_name=collection, query=qvec, limit=k, with_payload=True
    ).points
    return [
        {"passage_id": h.payload["passage_id"], "score": h.score, "text": h.payload["text"]}
        for h in hits
    ]


def recall_of(hits: list[dict], relevant_ids: set[str]) -> float:
    """Fraction of the passages we needed that were actually retrieved."""
    got = {h["passage_id"] for h in hits}
    return len(got & relevant_ids) / len(relevant_ids)


def build_prompt(question: str, hits: list[dict]) -> str:
    context = "\n".join(f"[{h['passage_id']}] {h['text']}" for h in hits)
    return (
        "Answer the question using only the passages below. Cite passage ids "
        "in square brackets. If the passages do not contain the answer, say "
        "that they do not.\n\n"
        f"Passages:\n{context}\n\nQuestion: {question}\nAnswer:"
    )
