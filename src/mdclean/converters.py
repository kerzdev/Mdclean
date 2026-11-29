from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import parse_qs, urlparse

from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph
import pymupdf
import trafilatura
from youtube_transcript_api import YouTubeTranscriptApi


@dataclass
class ExtractedDoc:
    title: str
    source: str
    kind: str
    markdown: str
    tags: list[str] | None = None
    related: list[str] | None = None


def is_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def extract_youtube_id(url_or_id: str) -> str | None:
    if not is_url(url_or_id):
        return url_or_id if re.fullmatch(r"[A-Za-z0-9_-]{11}", url_or_id) else None

    parsed = urlparse(url_or_id)
    host = parsed.netloc.lower().removeprefix("www.")

    if host == "youtu.be":
        vid = parsed.path.strip("/").split("/")[0]
        return vid or None
    if host in {"youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in {"shorts", "embed", "live"}:
            return parts[1]
    return None


def _extract_page_text_with_ocr_fallback(
    page: pymupdf.Page,
    ocr_mode: str = "auto",
    ocr_lang: str = "eng",
    min_chars_per_page: int = 40,
) -> str:
    native_text = page.get_text("text").strip()
    if ocr_mode == "off":
        return native_text

    needs_ocr = ocr_mode == "always" or len(native_text) < min_chars_per_page
    if not needs_ocr:
        return native_text

    try:
        tp = page.get_textpage_ocr(language=ocr_lang, full=True)
        ocr_text = page.get_text("text", textpage=tp).strip()
        return ocr_text or native_text
    except Exception:
        return native_text


def convert_pdf(
    path: Path,
    ocr_mode: str = "auto",
    ocr_lang: str = "eng",
    min_chars_per_page: int = 40,
) -> ExtractedDoc:
    doc = pymupdf.open(path)
    try:
        title = (doc.metadata or {}).get("title") or path.stem
        pages_md: list[str] = []
        for idx, page in enumerate(doc, start=1):
            content = _extract_page_text_with_ocr_fallback(
                page,
                ocr_mode=ocr_mode,
                ocr_lang=ocr_lang,
                min_chars_per_page=min_chars_per_page,
            )
            if content:
                pages_md.append(f"## Page {idx}\n\n{content}")
    finally:
        doc.close()

    return ExtractedDoc(
        title=title.strip() or path.stem,
        source=str(path.resolve()),
        kind="pdf",
        markdown="\n\n".join(pages_md),
        tags=["clippings", "pdf"],
    )


def _table_to_markdown(table: Table) -> str:
    rows = [[cell.text.strip().replace("\n", " ") for cell in row.cells] for row in table.rows]
    if not rows:
        return ""
    header = rows[0]
    separator = ["---"] * len(header)
    body = rows[1:] if len(rows) > 1 else []
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(separator) + " |",
    ]
    for r in body:
        padded = r + [""] * max(0, len(header) - len(r))
        lines.append("| " + " | ".join(padded[: len(header)]) + " |")
    return "\n".join(lines)


def _paragraph_to_markdown(p: Paragraph) -> str:
    text = re.sub(r"\s+", " ", p.text).strip()
    if not text:
        return ""
    style_name = (p.style.name if p.style else "").lower()
    if style_name.startswith("heading"):
        match = re.search(r"(\d+)", style_name)
        level = min(max(int(match.group(1)), 1), 6) if match else 1
        return f"{'#' * level} {text}"
    if "list bullet" in style_name:
        return f"- {text}"
    if "list number" in style_name:
        return f"1. {text}"
    return text


def convert_docx(path: Path) -> ExtractedDoc:
    doc = Document(path)
    title = (doc.core_properties.title or "").strip() or path.stem
    blocks: list[str] = []

    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            md_p = _paragraph_to_markdown(Paragraph(child, doc))
            if md_p:
                blocks.append(md_p)
        elif isinstance(child, CT_Tbl):
            md_t = _table_to_markdown(Table(child, doc))
            if md_t:
                blocks.append(md_t)

    return ExtractedDoc(
        title=title,
        source=str(path.resolve()),
        kind="docx",
        markdown="\n\n".join(blocks),
    )


def convert_web(url: str) -> ExtractedDoc:
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        raise RuntimeError(f"Could not download URL: {url}")

    md = trafilatura.extract(
        downloaded,
        output_format="markdown",
        include_links=True,
        include_images=False,
        include_tables=True,
    )
    meta = trafilatura.extract_metadata(downloaded)
    title = (meta.title if meta and meta.title else None) or url

    if not md:
        raise RuntimeError(f"Trafilatura could not extract main content from: {url}")

    return ExtractedDoc(
        title=title.strip(),
        source=url,
        kind="web",
        markdown=md,
    )


def convert_youtube(url_or_id: str, languages: list[str] | None = None) -> ExtractedDoc:
    video_id = extract_youtube_id(url_or_id)
    if not video_id:
        raise ValueError(f"Invalid YouTube URL or video ID: {url_or_id}")

    ytt = YouTubeTranscriptApi()
    fetched = ytt.fetch(video_id, languages=languages or ["en"])

    lines: list[str] = []
    paragraph: list[str] = []
    for snippet in fetched:
        text = re.sub(r"\s+", " ", snippet.text).strip()
        if not text:
            continue
        paragraph.append(text)
        if len(paragraph) >= 8 or text.endswith((".", "!", "?")):
            lines.append(" ".join(paragraph))
            paragraph = []

    if paragraph:
        lines.append(" ".join(paragraph))

    return ExtractedDoc(
        title=f"YouTube Transcript ({video_id})",
        source=f"https://www.youtube.com/watch?v={video_id}",
        kind="youtube",
        markdown="\n\n".join(lines),
    )


def convert_source(
    source: str,
    languages: list[str] | None = None,
    ocr_mode: str = "auto",
    ocr_lang: str = "eng",
) -> ExtractedDoc:
    if extract_youtube_id(source):
        return convert_youtube(source, languages=languages)
    if is_url(source):
        return convert_web(source)

    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return convert_pdf(path, ocr_mode=ocr_mode, ocr_lang=ocr_lang)
    if suffix == ".docx":
        return convert_docx(path)

    raise ValueError(f"Unsupported input type: {source}")
