# mdclean

**Turn PDFs, Word docs, web pages, and YouTube videos into clean Markdown.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Built for notes (Obsidian), RAG / embeddings, and quick clipping.

```bash
mdclean convert report.pdf
mdclean convert "https://example.com/article"
mdclean convert "https://youtu.be/VIDEO_ID" --chunk-chars 1800 --jsonl
```

---

## What it does

| Input | Result |
|-------|--------|
| **PDF** | Text extraction, with OCR fallback for scanned pages |
| **DOCX** | Headings, lists, and tables as Markdown |
| **Web URL** | Main article body (via Trafilatura) |
| **YouTube** | Transcript from a URL or 11-character video ID |

Also adds:

- YAML frontmatter (`title`, `source`, `type`, `tags`, date)
- Optional Obsidian tags and `[[wikilinks]]`
- Optional character chunks (Markdown files or one JSONL file for RAG)

---

## Install

**Need:** Python 3.10+

```bash
git clone https://github.com/kerzdev/Mdclean.git
cd Mdclean
pip install -e .
```

Dev install (includes pytest):

```bash
pip install -e ".[dev]"
```

Check that the CLI works:

```bash
mdclean --help
```

> Not on PyPI yet — install from this repo as above.

### Optional: OCR for scanned PDFs

Only needed if you convert image-based PDFs. Install [Tesseract](https://github.com/tesseract-ocr/tesseract):

```bash
# macOS
brew install tesseract

# Ubuntu / Debian
sudo apt install tesseract-ocr
```

Windows: install from the Tesseract releases page, then ensure `tesseract` is on your `PATH`.

---

## Quick start

```bash
# Files
mdclean convert report.pdf
mdclean convert notes.docx -o clean-notes.md

# Web
mdclean convert "https://example.com/article"

# YouTube (URL or video ID)
mdclean convert "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
mdclean convert dQw4w9WgXcQ --lang en

# Whole folder of PDFs / DOCX
mdclean batch ./docs --out-dir ./out

# Chunk for embeddings (JSONL)
mdclean convert paper.pdf --chunk-chars 1800 --overlap 200 --jsonl

# Obsidian-style enrichment
mdclean convert article.pdf \
  --tag research \
  --auto-tags 5 \
  --heading-links 3 \
  --vault-dir ~/Obsidian/Vault
```

Default output directory is `./out` when you do not pass `-o`.

---

## Commands

| Command | Purpose |
|---------|---------|
| `mdclean convert SOURCE` | One file, URL, or YouTube ID |
| `mdclean batch FOLDER` | All `.pdf` / `.docx` in a folder |

### Useful `convert` options

| Option | Meaning | Default |
|--------|---------|---------|
| `-o`, `--output` | Output file or chunk folder | auto under `--out-dir` |
| `--out-dir` | Output directory if `-o` is omitted | `./out` |
| `--ocr` | `auto`, `always`, or `off` | `auto` |
| `--ocr-lang` | Tesseract language(s) | `eng` |
| `--tag` | Extra tag (repeatable) | — |
| `--link` | Related note title → `[[wikilink]]` (repeatable) | — |
| `--auto-tags N` | Add top N keywords as tags | `0` |
| `--heading-links N` | Add first N headings as wikilinks | `0` |
| `--vault-dir PATH` | Link note titles that already exist in a vault | — |
| `--chunk-chars N` | Max characters per chunk | off |
| `--overlap N` | Overlap between chunks | `200` |
| `--jsonl` | One JSONL file instead of many chunk `.md` files | off |
| `--lang` | Preferred YouTube transcript language(s) | `en` |

---

## Output format

Every note starts with frontmatter:

```yaml
---
title: "Document Title"
source: "/path/or/url"
type: pdf          # pdf | docx | web | youtube
converted: 2026-11-30
tags:
  - clippings
  - pdf
---
```

With enrichment options, a `## Related` section of `[[wikilinks]]` is added at the end.

---

## Troubleshooting

| Problem | What to try |
|---------|-------------|
| `mdclean: command not found` | Install with `pip install -e .` in the same Python env you use in the terminal. Run `which mdclean`. |
| `ModuleNotFoundError: mdclean` | From the repo root: `pip install -e .` |
| Empty or tiny PDF output | Likely a scan — use `--ocr always`. Check `tesseract --version`. |
| OCR errors | Install Tesseract and the language pack for `--ocr-lang`. |
| Web extract fails | Site may block bots, or the page has no main article. Open the URL in a browser to confirm. |
| YouTube fails | Use a full watch/shorts URL or an 11-character ID. Try `--lang`. Some videos have no captions. |
| `Unsupported input type` | `convert` accepts `.pdf`, `.docx`, `http(s)` URLs, and YouTube IDs only. |
| Overlap error | `--overlap` must be **less than** `--chunk-chars`. |
| Batch finds nothing | Only `.pdf` and `.docx`. Use subfolders with the recursive option if needed. |

---

## Development

```bash
git clone https://github.com/kerzdev/Mdclean.git
cd Mdclean
pip install -e ".[dev]"
pytest
```

```
Mdclean/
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
