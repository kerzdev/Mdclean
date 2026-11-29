from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re

from mdclean.converters import ExtractedDoc
from mdclean.enricher import extract_headings, extract_keywords, match_vault_notes


def _escape_yaml(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def _sanitize_tag(tag: str) -> str:
    cleaned = tag.strip().lstrip("#").lower()
    cleaned = re.sub(r"[^a-z0-9/_-]+", "-", cleaned)
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-/")
    return cleaned


def _format_wikilink(target: str) -> str:
    trimmed = target.strip()
    if trimmed.startswith("[[") and trimmed.endswith("]]"):
        return trimmed
    cleaned = re.sub(r"[\[\]|#^]", "", trimmed).strip()
    return f"[[{cleaned}]]" if cleaned else ""


def clean_markdown(
    doc: ExtractedDoc,
    tags: list[str] | None = None,
    related: list[str] | None = None,
    obsidian: bool = True,
    auto_tags: int = 0,
    heading_links: int = 0,
    vault_dir: Path | None = None,
) -> str:
    text = doc.markdown.replace("\r\n", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = "\n".join(line.rstrip() for line in text.split("\n")).strip()

    merged_tags: list[str] = []
    raw_tags = list(doc.tags or [])
    if obsidian and doc.kind not in raw_tags:
        raw_tags.append(doc.kind)
    if tags:
        raw_tags.extend(tags)
    if auto_tags > 0:
        raw_tags.extend(extract_keywords(text, limit=auto_tags))

    for t in raw_tags:
        st = _sanitize_tag(t)
        if st and st not in merged_tags:
            merged_tags.append(st)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    fm_lines = [
        "---",
        f'title: "{_escape_yaml(doc.title)}"',
        f'source: "{_escape_yaml(doc.source)}"',
        f"type: {doc.kind}",
        f"converted: {now}",
    ]
    if merged_tags:
        fm_lines.append("tags:")
        fm_lines.extend(f"  - {t}" for t in merged_tags)
    fm_lines.append("---")

    related_items: list[str] = list(doc.related or [])
    if related:
        related_items.extend(related)
    if vault_dir:
        related_items.extend(match_vault_notes(text, vault_dir=vault_dir))
    if heading_links > 0:
        related_items.extend(extract_headings(text, limit=heading_links))

    wikilinks = [wl for item in related_items if (wl := _format_wikilink(item))]
    if wikilinks:
        links_block = "\n".join(f"- {wl}" for wl in dict.fromkeys(wikilinks))
        text = f"{text}\n\n## Related\n\n{links_block}"

    return "\n".join(fm_lines) + f"\n\n{text}\n"
