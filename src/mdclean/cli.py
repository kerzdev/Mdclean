from __future__ import annotations

from pathlib import Path
import re
from typing import Annotated

import typer

from mdclean.chunker import chunk_markdown, chunks_to_jsonl
from mdclean.cleaner import clean_markdown
from mdclean.converters import convert_source

app = typer.Typer(help="Convert PDFs, DOCX, web articles, and YouTube transcripts into clean Markdown.")

SUPPORTED_FILE_EXTS = {".pdf", ".docx"}


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.strip().lower()).strip("-")
    return slug[:80] or "output"


def _write_outputs(
    cleaned: str,
    title: str,
    source: str,
    out_dir: Path,
    output: Path | None,
    chunk_chars: int | None,
    overlap: int,
    jsonl: bool,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)

    if chunk_chars:
        chunks = chunk_markdown(cleaned, max_chars=chunk_chars, overlap_chars=overlap)
        if jsonl:
            target = output if output else out_dir / f"{_slugify(title)}.jsonl"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(chunks_to_jsonl(chunks, source=source, title=title), encoding="utf-8")
            return target

        chunk_dir = output if output else out_dir / f"{_slugify(title)}_chunks"
        chunk_dir.mkdir(parents=True, exist_ok=True)
        for c in chunks:
            (chunk_dir / f"chunk_{c.index:04d}.md").write_text(c.text + "\n", encoding="utf-8")
        return chunk_dir

    target = output if output else out_dir / f"{_slugify(title)}.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(cleaned, encoding="utf-8")
    return target


@app.command()
def convert(
    source: Annotated[str, typer.Argument(help="File path (.pdf, .docx), article URL, or YouTube URL/ID.")],
    output: Annotated[Path | None, typer.Option("-o", "--output", help="Output file or chunk folder path.")] = None,
    out_dir: Annotated[Path, typer.Option("--out-dir", help="Output directory when -o is omitted.")] = Path("./out"),
    lang: Annotated[
        list[str] | None,
        typer.Option("--lang", help="Preferred YouTube transcript languages in priority order."),
    ] = None,
    ocr: Annotated[
        str,
        typer.Option("--ocr", help="PDF OCR mode: auto, always, or off."),
    ] = "auto",
    ocr_lang: Annotated[
        str,
        typer.Option("--ocr-lang", help="Tesseract language code(s) for scanned PDFs (e.g. eng, fra)."),
    ] = "eng",
    tag: Annotated[
        list[str] | None,
        typer.Option("--tag", help="Obsidian tag to include in YAML frontmatter (repeatable)."),
    ] = None,
    link: Annotated[
        list[str] | None,
        typer.Option("--link", help="Related note title for a [[wikilink]] in ## Related (repeatable)."),
    ] = None,
    auto_tags: Annotated[
        int,
        typer.Option("--auto-tags", help="Number of top keywords to add as Obsidian tags (0 to disable)."),
    ] = 0,
    heading_links: Annotated[
        int,
        typer.Option("--heading-links", help="Number of headings to include as [[wikilinks]] in ## Related."),
    ] = 0,
    vault_dir: Annotated[
        Path | None,
        typer.Option("--vault-dir", help="Obsidian vault folder to auto-link existing note titles found in text."),
    ] = None,
    chunk_chars: Annotated[
        int | None,
        typer.Option("--chunk-chars", help="Split output into chunks up to N characters (e.g. 1800)."),
    ] = None,
    overlap: Annotated[
        int,
        typer.Option("--overlap", help="Character overlap between consecutive chunks."),
    ] = 200,
    jsonl: Annotated[
        bool,
        typer.Option("--jsonl", help="Write chunks as a single .jsonl file instead of separate .md files."),
    ] = False,
) -> None:
    if ocr not in {"auto", "always", "off"}:
        typer.secho("Error: --ocr must be one of: auto, always, off", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    try:
        extracted = convert_source(source, languages=lang, ocr_mode=ocr, ocr_lang=ocr_lang)
        cleaned = clean_markdown(
            extracted,
            tags=tag,
            related=link,
            auto_tags=auto_tags,
            heading_links=heading_links,
            vault_dir=vault_dir,
        )
        written = _write_outputs(
            cleaned=cleaned,
            title=extracted.title,
            source=extracted.source,
            out_dir=out_dir,
            output=output,
            chunk_chars=chunk_chars,
            overlap=overlap,
            jsonl=jsonl,
        )
    except Exception as exc:
        typer.secho(f"Error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    typer.secho(f"Wrote {written}", fg=typer.colors.GREEN)


@app.command()
def batch(
    folder: Annotated[Path, typer.Argument(help="Input folder containing .pdf and .docx files.")],
    out_dir: Annotated[Path, typer.Option("--out-dir", help="Destination directory.")] = Path("./out"),
    recursive: Annotated[bool, typer.Option("--recursive", help="Scan subfolders too.")] = True,
    chunk_chars: Annotated[int | None, typer.Option("--chunk-chars", help="Optional chunk size in chars.")] = None,
    overlap: Annotated[int, typer.Option("--overlap", help="Character overlap between chunks.")] = 200,
    jsonl: Annotated[bool, typer.Option("--jsonl", help="Export chunks as .jsonl per document.")] = False,
) -> None:
    if not folder.is_dir():
        typer.secho(f"Error: Not a directory: {folder}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    pattern = "**/*" if recursive else "*"
    files = [
        p for p in sorted(folder.glob(pattern))
        if p.is_file() and p.suffix.lower() in SUPPORTED_FILE_EXTS
    ]

    if not files:
        typer.secho("No supported .pdf or .docx files found.", fg=typer.colors.YELLOW)
        raise typer.Exit(code=0)

    ok_count = 0
    for file_path in files:
        rel_parent = file_path.parent.relative_to(folder)
        target_dir = out_dir / rel_parent
        try:
            extracted = convert_source(str(file_path))
            cleaned = clean_markdown(extracted)
            _write_outputs(
                cleaned=cleaned,
                title=extracted.title,
                source=extracted.source,
                out_dir=target_dir,
                output=None,
                chunk_chars=chunk_chars,
                overlap=overlap,
                jsonl=jsonl,
            )
            typer.secho(f"[OK] {file_path.name}", fg=typer.colors.GREEN)
            ok_count += 1
        except Exception as exc:
            typer.secho(f"[FAIL] {file_path.name}: {exc}", fg=typer.colors.RED, err=True)

    typer.echo(f"Completed {ok_count}/{len(files)} files.")


if __name__ == "__main__":
    app()
