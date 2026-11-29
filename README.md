# mdclean

**Universal Anything-to-Clean-Markdown CLI**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Typer](https://img.shields.io/badge/cli-typer-black.svg)](https://typer.tiangolo.com)

Convert PDFs, Word docs, web articles, and YouTube transcripts into clean Markdown — ready for Obsidian, RAG pipelines, or plain notes.

```bash
mdclean convert report.pdf
mdclean convert "https://example.com/article"
mdclean convert "https://youtu.be/dQw4w9WgXcQ" --chunk-chars 1800 --jsonl
```

---

## Features

| Input | What you get |
|-------|----------------|
| **PDF** | Native text + OCR fallback (Tesseract) |
| **DOCX** | Headings, lists, and tables → Markdown |
| **Web** | Main content extraction (Trafilatura) |
| **YouTube** | Transcript by URL or video ID |
| **Enrichment** | YAML frontmatter, tags, `[[wikilinks]]`, auto-keywords |
| **Chunking** | Overlapping character chunks + optional JSONL |

---

## Install

**Requirements:** Python 3.10+

### From PyPI (recommended)

```bash
pip install mdclean
```

### From source

```bash
git clone https://github.com/example/mdclean.git
cd mdclean
pip install -e .
```

For development (includes pytest):

```bash
pip install -e ".[dev]"
```

### Verify

```bash
mdclean --help
```

### Optional: OCR for scanned PDFs

mdclean uses Tesseract for OCR. Install it only if you work with image-based PDFs:

```bash
# macOS
brew install tesseract

# Ubuntu / Debian
sudo apt install tesseract-ocr

# Windows
# Download from https://github.com/tesseract-ocr/tesseract
```

---

## Usage

### Single source

```bash
# Local files
mdclean convert report.pdf
mdclean convert notes.docx -o clean-notes.md

# Web article
mdclean convert "https://example.com/article"

# YouTube transcript
mdclean convert "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
mdclean convert dQw4w9WgXcQ --lang en --lang es
```

### Batch

```bash
mdclean batch ./docs --out-dir ./out
mdclean batch ./docs --recursive --chunk-chars 1800 --jsonl
```

### Obsidian enrichment

```bash
mdclean convert article.pdf \
  --tag research \
  --tag ai \
  --auto-tags 5 \
  --heading-links 3 \
  --vault-dir ~/Obsidian/Vault
```

### Chunk for RAG / embeddings

```bash
mdclean convert paper.pdf --chunk-chars 1800 --overlap 200 --jsonl
# → writes a .jsonl file with one chunk per line
```

---

## Options (`convert`)

| Option | Description | Default |
|--------|-------------|---------|
| `-o, --output` | Output file or chunk folder | auto |
| `--out-dir` | Directory when `-o` is omitted | `./out` |
| `--ocr` | `auto` / `always` / `off` | `auto` |
| `--ocr-lang` | Tesseract language code(s) | `eng` |
| `--tag` | Extra Obsidian tag (repeatable) | — |
| `--link` | Related note → `[[wikilink]]` (repeatable) | — |
| `--auto-tags N` | Top N keywords as tags | `0` |
| `--heading-links N` | First N headings as wikilinks | `0` |
| `--vault-dir` | Auto-link matching note titles | — |
| `--chunk-chars N` | Max characters per chunk | — |
| `--overlap N` | Overlap between chunks | `200` |
| `--jsonl` | Emit chunks as a single `.jsonl` | off |
| `--lang` | Preferred YouTube languages | `en` |

---

## Output

Every file starts with YAML frontmatter:

```yaml
---
title: "Document Title"
source: "/path/or/url"
type: pdf          # pdf | docx | web | youtube
converted: 2026-11-29
tags:
  - clippings
  - pdf
---
```

When enrichment is enabled, a `## Related` section with `[[wikilinks]]` is appended.

---

## Development

```bash
git clone <your-repo-url>
cd mdclean
pip install -e ".[dev]"
pytest
```

```
mdclean/
├── pyproject.toml
├── README.md
├── LICENSE
├── src/mdclean/
│   ├── cli.py
│   ├── converters.py
│   ├── cleaner.py
│   ├── enricher.py
│   └── chunker.py
└── tests/
```

---

## License

[MIT](LICENSE)
