"""Chapter 1 demo. Run on a machine with internet access for the model download.

    python ch01/run_demo.py                 # retrieval only
    python ch01/run_demo.py --generate      # also ask a local model via Ollama

The numbers this prints are the ones to quote in the chapter. Record them
along with the model name, the library versions and the date.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from qdrant_client import QdrantClient

from pipeline import build_index, build_prompt, recall_of, retrieve
from toy_corpus import (
    BRIDGE,
    BRIDGE_IDS,
    MULTI_HOP_QUESTION,
    PASSAGES,
    SINGLE_HOP_ID,
    SINGLE_HOP_QUESTION,
)

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def make_embedder(name: str):
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(name)

    def embed(texts):
        # normalised vectors, so cosine and dot product agree (see Chapter 2)
        return model.encode(list(texts), normalize_embeddings=True).tolist()

    return embed


def show(label: str, hits: list[dict], relevant: set[str]) -> None:
    print(f"\n{label}")
    for h in hits:
        mark = "*" if h["passage_id"] in relevant else " "
        print(f"  {mark} {h['passage_id']}  {h['score']:.3f}  {h['text'][:70]}")
    print(f"  recall@{len(hits)} = {recall_of(hits, relevant):.2f}  (* = needed)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--llm", default="llama3.2")
    args = ap.parse_args()

    embed = make_embedder(EMBED_MODEL)
    client = QdrantClient(":memory:")
    build_index(client, PASSAGES, embed)

    single = retrieve(client, SINGLE_HOP_QUESTION, embed, k=args.k)
    show(f"Single-hop: {SINGLE_HOP_QUESTION}", single, {SINGLE_HOP_ID})

    multi = retrieve(client, MULTI_HOP_QUESTION, embed, k=args.k)
    show(f"Multi-hop: {MULTI_HOP_QUESTION}", multi, BRIDGE_IDS)

    # How large would k have to be to catch every bridge passage?
    for k in range(args.k, len(PASSAGES) + 1):
        if recall_of(retrieve(client, MULTI_HOP_QUESTION, embed, k=k), BRIDGE_IDS) == 1.0:
            print(f"\nAll three bridge passages first appear at k = {k} "
                  f"of {len(PASSAGES)} passages.")
            break

    if args.generate:
        import ollama

        for label, hits, q in [("single-hop", single, SINGLE_HOP_QUESTION),
                               ("multi-hop", multi, MULTI_HOP_QUESTION)]:
            reply = ollama.chat(
                model=args.llm,
                messages=[{"role": "user", "content": build_prompt(q, hits)}],
                options={"temperature": 0},
            )
            print(f"\n--- {label} answer ({args.llm}) ---")
            print(reply["message"]["content"])

        # Control: give the model exactly the three bridge passages. If it now
        # answers, the earlier failure was retrieval, not generation.
        oracle = [{"passage_id": pid, "score": 1.0, "text": text} for pid, text in BRIDGE]
        reply = ollama.chat(
            model=args.llm,
            messages=[{"role": "user",
                       "content": build_prompt(MULTI_HOP_QUESTION, oracle)}],
            options={"temperature": 0},
        )
        print(f"\n--- multi-hop answer with the bridge passages supplied ({args.llm}) ---")
        print(reply["message"]["content"])


if __name__ == "__main__":
    main()
