# Mastering GraphRAG using Qdrant, Neo4j, and Ollama: companion code

Work in progress. Chapter 1 only.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    pytest

Python 3.11 or later. The code was developed on Python 3.13.

## Chapter 1

    python ch01/run_demo.py                  # retrieval only
    python ch01/run_demo.py --generate       # needs Ollama running and a pulled model

For the generation step, install Ollama from ollama.com, then run `ollama pull llama3.2`.

The corpus in `ch01/toy_corpus.py` is invented, so there is no external data to download.

## Layout

    ch01/        chapter code
    tests/       pytest suites, one file per chapter
    data/        downloaded datasets (git-ignored)
