from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import pytest
from docx import Document
import pymupdf

import mdclean.converters as conv


def test_is_url_and_extract_youtube_id() -> None:
    assert conv.is_url("https://example.com/post") is True
    assert conv.is_url("not-a-url") is False

    assert conv.extract_youtube_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert conv.extract_youtube_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s") == "dQw4w9WgXcQ"
    assert conv.extract_youtube_id("https://youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert conv.extract_youtube_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert conv.extract_youtube_id("https://example.com/watch") is None


def test_convert_pdf_native_and_ocr_fallback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pdf_path = tmp_path / "sample.pdf"
    doc = pymupdf.open()
    page1 = doc.new_page()
    page1.insert_text((72, 72), "Native PDF paragraph with enough characters to skip OCR.")
    doc.new_page()
    doc.save(pdf_path)
    doc.close()

    ocr_calls: list[str] = []

    class FakeTextPage:
        pass

    def fake_get_textpage_ocr(self: pymupdf.Page, language: str = "eng", full: bool = True) -> FakeTextPage:
        ocr_calls.append(f"{self.number}:{language}:{full}")
        return FakeTextPage()

    orig_get_text = pymupdf.Page.get_text

    def fake_get_text(self: pymupdf.Page, *args: object, **kwargs: object) -> object:
        if "textpage" in kwargs:
            return f"OCR text from page {self.number + 1}"
        return orig_get_text(self, *args, **kwargs)

    monkeypatch.setattr(pymupdf.Page, "get_textpage_ocr", fake_get_textpage_ocr)
    monkeypatch.setattr(pymupdf.Page, "get_text", fake_get_text)

    extracted = conv.convert_pdf(pdf_path, ocr_mode="auto", ocr_lang="eng")
    assert extracted.kind == "pdf"
    assert "Native PDF paragraph" in extracted.markdown
    assert "OCR text from page 2" in extracted.markdown
    assert ocr_calls == ["1:eng:True"]


def test_convert_docx_headings_lists_and_tables(tmp_path: Path) -> None:
    docx_path = tmp_path / "notes.docx"
    doc = Document()
    doc.core_properties.title = "Project Spec"
    doc.add_heading("Overview", level=1)
    doc.add_paragraph("First paragraph line.")
    doc.add_paragraph("Bullet item", style="List Bullet")

    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Feature"
    table.cell(0, 1).text = "Status"
    table.cell(1, 0).text = "PDF"
    table.cell(1, 1).text = "Ready"
    doc.save(docx_path)

    extracted = conv.convert_docx(docx_path)
    assert extracted.title == "Project Spec"
    assert extracted.kind == "docx"
    assert "# Overview" in extracted.markdown
    assert "First paragraph line." in extracted.markdown
    assert "- Bullet item" in extracted.markdown
    assert "| Feature | Status |" in extracted.markdown
    assert "| PDF | Ready |" in extracted.markdown
