from __future__ import annotations

from pathlib import Path

from mdclean.cleaner import clean_markdown
from mdclean.converters import ExtractedDoc
from mdclean.enricher import extract_headings, extract_keywords, match_vault_notes


def test_extract_keywords_ignores_stopwords_and_code() -> None:
    md = """
# Indexing Notes

Indexing pipelines index embeddings quickly. Indexing embeddings helps search queries.

```python
def ignored_function():
    return "code_should_not_dominate"
```
"""
    keywords = extract_keywords(md, limit=3, min_len=4)
    assert "indexing" in keywords
    assert "embeddings" in keywords
    assert "ignored_function" not in keywords


def test_match_vault_notes_and_clean_markdown(tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    vault.mkdir()
    (vault / "Knowledge Graph.md").write_text("# Knowledge Graph\n", encoding="utf-8")
    (vault / "Obsidian.md").write_text("# Obsidian\n", encoding="utf-8")

    doc = ExtractedDoc(
        title="Graph RAG Guide",
        source="https://example.com/graph-rag",
        kind="web",
        markdown="## Retrieval Flow\n\nCombine a Knowledge Graph with Obsidian notes.",
    )

    assert match_vault_notes(doc.markdown, vault_dir=vault) == ["Knowledge Graph", "Obsidian"]

    rendered = clean_markdown(
        doc,
        tags=["AI / Agents", "#rag"],
        related=["MOC - AI"],
        auto_tags=3,
        heading_links=2,
        vault_dir=vault,
    )

    assert 'title: "Graph RAG Guide"' in rendered
    assert "- [[Knowledge Graph]]" in rendered
    assert "- [[Retrieval Flow]]" in rendered
