from __future__ import annotations

from collections import Counter
from pathlib import Path
import re

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "has", "have", "he", "her", "his", "if", "in", "into", "is", "it", "its",
    "may", "more", "most", "no", "not", "of", "on", "or", "our", "out", "over",
    "per", "said", "she", "so", "some", "such", "than", "that", "the", "their",
    "them", "then", "there", "these", "they", "this", "to", "up", "use", "used",
    "using", "via", "was", "we", "were", "what", "when", "where", "which", "who",
    "will", "with", "would", "you", "your",
    "page", "section", "chapter", "figure", "table", "note", "notes", "video",
    "transcript", "article",
}


def _strip_frontmatter(md_text: str) -> str:
    return re.sub(r"^---\n.*?\n---\n+", "", md_text, count=1, flags=re.DOTALL)


def _strip_code_and_links(md_text: str) -> str:
    no_fences = re.sub(r"```.*?```", " ", md_text, flags=re.DOTALL)
    no_inline_code = re.sub(r"`[^`]+`", " ", no_fences)
    no_md_links = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", no_inline_code)
    return no_md_links


def extract_keywords(md_text: str, limit: int = 5, min_len: int = 4) -> list[str]:
    if limit <= 0:
        return []

    body = _strip_code_and_links(_strip_frontmatter(md_text)).lower()
    tokens = re.findall(r"[a-z][a-z0-9_-]{1,}", body)

    filtered = [
        tok.strip("-_")
        for tok in tokens
        if len(tok) >= min_len and tok not in STOPWORDS and not tok.isdigit()
    ]
    counts = Counter(filtered)
    return [word for word, _ in counts.most_common(limit)]


def extract_headings(md_text: str, min_level: int = 2, max_level: int = 3, limit: int = 6) -> list[str]:
    if limit <= 0:
        return []

    body = _strip_frontmatter(md_text)
    headings: list[str] = []
    for line in body.splitlines():
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if not m:
            continue
        level = len(m.group(1))
        title = m.group(2).strip()
        if re.fullmatch(r"page\s+\d+", title, flags=re.IGNORECASE):
            continue
        if min_level <= level <= max_level and title not in headings:
            headings.append(title)
            if len(headings) >= limit:
                break
    return headings


def match_vault_notes(md_text: str, vault_dir: Path, limit: int = 6) -> list[str]:
    if limit <= 0 or not vault_dir.is_dir():
        return []

    body = _strip_code_and_links(_strip_frontmatter(md_text)).lower()
    word_set = set(re.findall(r"[a-z0-9]{2,}", body))
    matches: list[str] = []

    for note_path in sorted(vault_dir.rglob("*.md")):
        stem = note_path.stem.strip()
        if len(stem) < 3:
            continue
        if " " in stem:
            if stem.lower() in body and stem not in matches:
                matches.append(stem)
        else:
            if stem.lower() in word_set and stem not in matches:
                matches.append(stem)

        if len(matches) >= limit:
            break

    return matches
