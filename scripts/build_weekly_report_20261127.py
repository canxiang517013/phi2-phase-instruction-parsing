#!/usr/bin/env python3
"""Build the 2026-11-27 weekly report as docx + markdown.

Reuses the approved 11-13 rendering code (fonts, tables, page setup) and only
swaps the content BLOCKS and output paths, so the submission format cannot
drift from the approved 11-06/11-13/11-20 template.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document

import build_weekly_report_20261113 as base
from build_weekly_report_20261127_content import BLOCKS

ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = ROOT / "docs" / "舒毓川_硕士研究生周报_20261127.docx"
MD_PATH = ROOT / "docs" / "舒毓川_硕士研究生周报_20261127.md"


def main() -> None:
    base.DOCX_PATH = DOCX_PATH
    base.MD_PATH = MD_PATH
    base.BLOCKS = BLOCKS
    base.build_docx()
    base.build_markdown()
    doc = Document(DOCX_PATH)
    doc.core_properties.title = "硕士研究生周报（2026-11-23 至 2026-11-27）"
    doc.save(DOCX_PATH)


if __name__ == "__main__":
    main()
