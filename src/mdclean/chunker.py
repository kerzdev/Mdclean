from __future__ import annotations

from dataclasses import dataclass
import json
import re


@dataclass
class Chunk:
    index: int
    text: str
    char_count: int
    approx_tokens: int


def _make_chunk(index: int, text: str) -> Chunk:
    return Chunk(
        index=index,
        text=text,
        char_count=len(text),
        approx_tokens=max(1, len(text) // 4),
    )


def _split_blocks(markdown_body: str) -> list[str]:
    body = re.sub(r"^---\n.*?\n---\n+", "", markdown_body, count=1, flags=re.DOTALL)
    return [b.strip() for b in re.split(r"\n{2,}", body) if b.strip()]


def _slice_oversized_unit(unit: str, max_chars: int) -> list[str]:
    if len(unit) <= max_chars:
        return [unit]
    slices: list[str] = []
    start = 0
    while start < len(unit):
        piece = unit[start : start + max_chars].strip()
        if piece:
            slices.append(piece)
        start += max_chars
    return slices


def chunk_markdown(
    markdown_text: str,
    max_chars: int = 1800,
    overlap_chars: int = 200,
) -> list[Chunk]:
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if overlap_chars < 0 or overlap_chars >= max_chars:
        raise ValueError("overlap_chars must be >= 0 and less than max_chars")

    raw_units = _split_blocks(markdown_text)
    units: list[str] = []
    for raw in raw_units:
        units.extend(_slice_oversized_unit(raw, max_chars))

    chunks: list[Chunk] = []
    current: list[str] = []
    current_len = 0

    def flush_current() -> str:
        nonlocal current, current_len
        joined = "\n\n".join(current)
        chunks.append(_make_chunk(len(chunks), joined))
        current = []
        current_len = 0
        return joined

    for unit in units:
        sep_len = 2 if current else 0
        if current and current_len + sep_len + len(unit) > max_chars:
            prev_joined = flush_current()
            if overlap_chars > 0:
                tail = prev_joined[-overlap_chars:].lstrip()
                # Keep overlap only when it fits with the next unit AND avoids injecting \n\n
                # into a split slice of the same oversized block (e.g. "A"*100 -> "A"*100).
                if tail and len(tail) <= max_chars and len(tail) + 2 + len(unit) <= max_chars:
                    if not (set(tail) == {"\n"} or (len(set(tail)) == 1 and set(unit) == set(tail))):
                        current = [tail]
                        current_len = len(tail)

        sep_after = 2 if current else 0
        current.append(unit)
        current_len += sep_after + len(unit)

    if current:
        flush_current()

    return chunks


def chunks_to_jsonl(chunks: list[Chunk], source: str, title: str) -> str:
    rows = [
        json.dumps(
            {
                "chunk_index": c.index,
                "title": title,
                "source": source,
                "char_count": c.char_count,
                "approx_tokens": c.approx_tokens,
                "text": c.text,
            },
            ensure_ascii=False,
        )
        for c in chunks
    ]
    return "\n".join(rows) + ("\n" if rows else "")
