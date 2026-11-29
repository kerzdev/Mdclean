from __future__ import annotations

import json
import pytest

from mdclean.chunker import chunk_markdown, chunks_to_jsonl


def test_chunk_markdown_strict_max_chars_with_overlap() -> None:
    sample_md = """---
title: "Guide"
source: "https://example.com"
type: web
converted: 2026-11-29
---

First paragraph with enough text to fill a chunk budget cleanly.

Second paragraph that should flow into the next chunk with overlap.

Third paragraph at the end of the document.
"""
    max_chars = 80
    chunks = chunk_markdown(sample_md, max_chars=max_chars, overlap_chars=30)
    assert len(chunks) >= 2
    assert all(c.char_count <= max_chars for c in chunks)
    assert all(c.approx_tokens >= 1 for c in chunks)
    assert [c.index for c in chunks] == list(range(len(chunks)))


def test_chunk_markdown_splits_oversized_single_block() -> None:
    oversized = "A" * 250
    max_chars = 100
    chunks = chunk_markdown(oversized, max_chars=max_chars, overlap_chars=20)
    assert len(chunks) >= 3
    assert all(c.char_count <= max_chars for c in chunks)
    assert all(set(c.text) == {"A"} for c in chunks)


def test_chunks_to_jsonl_valid_lines() -> None:
    md = "Paragraph one.\n\nParagraph two."
    chunks = chunk_markdown(md, max_chars=500, overlap_chars=0)
    jsonl_out = chunks_to_jsonl(chunks, source="doc.md", title="Doc")

    lines = [line for line in jsonl_out.splitlines() if line.strip()]
    assert len(lines) == 1
    row = json.loads(lines[0])
    assert row["title"] == "Doc"
    assert row["chunk_index"] == 0


@pytest.mark.parametrize(
    ("max_chars", "overlap"),
    [
        (0, 0),
        (-10, 0),
        (100, -1),
        (100, 100),
        (100, 150),
    ],
)
def test_chunk_markdown_invalid_params(max_chars: int, overlap: int) -> None:
    with pytest.raises(ValueError):
        chunk_markdown("Some text", max_chars=max_chars, overlap_chars=overlap)
