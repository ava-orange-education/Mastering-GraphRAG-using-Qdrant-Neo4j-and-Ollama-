"""Tests for the Chapter 1 pipeline logic.

These use a stub embedder (hashed bag of words), so they check the Qdrant
plumbing, not the behaviour of a real embedding model. Real retrieval
quality is measured by ch01/run_demo.py with sentence-transformers.
"""

import hashlib
import math
import re
import sys
from pathlib import Path

import pytest
from qdrant_client import QdrantClient

sys.path.insert(0, str(Path(__file__).parent.parent / "ch01"))

from pipeline import build_index, build_prompt, point_id, recall_of, retrieve
from toy_corpus import PASSAGES, SINGLE_HOP_ID, SINGLE_HOP_QUESTION

DIM = 256


def stub_embed(texts):
    out = []
    for t in texts:
        v = [0.0] * DIM
        for tok in re.findall(r"[a-z]+", t.lower()):
            h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
            v[h % DIM] += 1.0
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        out.append([x / n for x in v])
    return out


@pytest.fixture()
def client():
    c = QdrantClient(":memory:")
    build_index(c, PASSAGES, stub_embed)
    return c


def test_all_passages_indexed(client):
    assert client.count("ch01_passages").count == len(PASSAGES)


def test_reingestion_is_idempotent(client):
    build_index(client, PASSAGES, stub_embed)
    assert client.count("ch01_passages").count == len(PASSAGES)


def test_point_ids_are_stable():
    assert point_id("p01") == point_id("p01")
    assert point_id("p01") != point_id("p02")


def test_single_hop_question_finds_its_passage(client):
    hits = retrieve(client, SINGLE_HOP_QUESTION, stub_embed, k=3)
    assert SINGLE_HOP_ID in {h["passage_id"] for h in hits}


def test_scores_are_descending(client):
    hits = retrieve(client, "Harrowgate Biotech", stub_embed, k=5)
    scores = [h["score"] for h in hits]
    assert scores == sorted(scores, reverse=True)


def test_recall_of():
    hits = [{"passage_id": "a"}, {"passage_id": "b"}]
    assert recall_of(hits, {"a", "c"}) == 0.5


def test_prompt_contains_ids_and_abstain_instruction():
    p = build_prompt("Q?", [{"passage_id": "p01", "text": "Some text."}])
    assert "[p01] Some text." in p
    assert "do not contain the answer" in p
