# mdclean

**Turn PDFs, Word docs, web pages, and YouTube videos into clean Markdown.**

(If you are on a phone, put it in a desktop site option) 

https://mdclean-t36kcrzj.manus.space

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

**Need:** Python **3.10+** and `git`  
**Note:** Not on PyPI yet — install from this repo.

### Linux (Ubuntu / Debian / similar)

```bash
# System packages
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git

# Optional: OCR for scanned PDFs
sudo apt install -y tesseract-ocr

# Clone and install
git clone https://github.com/kerzdev/Mdclean.git
cd Mdclean
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .

# Verify
mdclean --help
```

Fedora / RHEL-style:

```bash
sudo dnf install -y python3 python3-pip git tesseract
```

Arch:

```bash
sudo pacman -S python python-pip git tesseract
```

### Windows 10 / 11

1. Install **Python 3.10+** from [python.org](https://www.python.org/downloads/windows/)  
   - Check **“Add python.exe to PATH”** during setup.
2. Install **Git** from [git-scm.com](https://git-scm.com/download/win).
3. (Optional OCR) Install [Tesseract for Windows](https://github.com/UB-Mannheim/tesseract/wiki), then add its folder (e.g. `C:\Program Files\Tesseract-OCR`) to your system **PATH**.

Open **PowerShell** or **Command Prompt**:

```powershell
git clone https://github.com/kerzdev/Mdclean.git
cd Mdclean
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -e .
mdclean --help
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Or use Command Prompt:

```cmd
.git\..  &  .venv\Scripts\activate.bat
```

```cmd
.venv\Scripts\activate.bat
pip install -e .
```

### Android (Termux)

Install [Termux](https://termux.dev/) from F-Droid (recommended) or the official site — not the Play Store build.

```bash
pkg update && pkg upgrade -y
pkg install -y python git

# Optional OCR (heavier; only if you need scanned PDFs)
pkg install -y tesseract

git clone https://github.com/kerzdev/Mdclean.git
cd Mdclean
pip install -U pip
pip install -e .

mdclean --help
```

Tips on Termux:

- Keep the venv optional; Termux’s global `pip` is fine for a personal install.
- Put files under `~/storage` after `termux-setup-storage` if you want access to phone Downloads.
- PDF OCR on phones can be slow; prefer native-text PDFs when possible.

### Dev install (any platform)

```bash
pip install -e ".[dev]"
pytest
```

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

### Command / install

| Problem | What to try |
|---------|-------------|
| `mdclean: command not found` | Activate the venv first (`source .venv/bin/activate` on Linux/Termux, `.\.venv\Scripts\Activate.ps1` on Windows). Re-run `pip install -e .`. |
| `python` / `python3` not found | Install Python 3.10+ and ensure it is on `PATH`. On Windows, re-run the installer with “Add to PATH”. |
| `pip: command not found` | Use `python3 -m pip` (Linux/Termux) or `python -m pip` (Windows). |
| `ModuleNotFoundError: mdclean` | Install from the repo root: `pip install -e .` |
| PowerShell: scripts disabled | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Termux: `pkg` fails / old packages | `pkg update && pkg upgrade -y`, then retry. Prefer F-Droid Termux. |
| Windows: long path / permission errors | Run the terminal as a normal user in your home folder; avoid protected dirs like `Program Files`. |

### Conversion

| Problem | What to try |
|---------|-------------|
| Empty or tiny PDF output | Scanned PDF — use `--ocr always`. Check `tesseract --version`. |
| OCR fails or falls back to native text | Install Tesseract and the language pack for `--ocr-lang` (default `eng`). On Windows, confirm Tesseract is on `PATH`. |
| Web extract fails | Site may block bots, or the page has no main article. Open the URL in a browser to confirm. |
| YouTube fails | Use a full watch/shorts URL or an 11-character ID. Try `--lang`. Some videos have no captions. |
| `Unsupported input type` | `convert` accepts `.pdf`, `.docx`, `http(s)` URLs, and YouTube IDs only. |
| Overlap error | `--overlap` must be **less than** `--chunk-chars`. |
| Batch finds nothing | Only `.pdf` and `.docx`. Use recursive mode if files are in subfolders. |
| Termux runs out of memory on large PDFs | Convert smaller files, disable OCR (`--ocr off`), or run on a desktop. |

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
