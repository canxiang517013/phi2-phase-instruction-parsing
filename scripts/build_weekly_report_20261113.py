#!/usr/bin/env python3
"""Build the 2026-11-13 weekly report as docx + markdown.

The content is intentionally centralized in BLOCKS so the Markdown source and
the Word submission cannot drift apart.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt

ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = ROOT / "docs" / "舒毓川_硕士研究生周报_20261113.docx"
MD_PATH = ROOT / "docs" / "舒毓川_硕士研究生周报_20261113.md"


from build_weekly_report_20261113_content import BLOCKS



def set_run_font(run, size_pt=12, bold=None, east="宋体", ascii_font="Times New Roman"):
    run.font.name = ascii_font
    run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), east)


def set_style_font(style, size_pt, east, bold=False):
    style.font.name = "Times New Roman"
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.color.rgb = None
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), "Times New Roman")
    rfonts.set(qn("w:hAnsi"), "Times New Roman")
    rfonts.set(qn("w:eastAsia"), east)


def add_bottom_border(paragraph):
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = ppr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        ppr.append(pbdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "000000")
    pbdr.append(bottom)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    set_run_font(run, 10.5, False)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE \\* arabic \\* MERGEFORMAT "
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(sep)
    run._r.append(end)


def set_cell_margins(cell, top=20, left=80, bottom=20, right=80):
    tcpr = cell._tc.get_or_add_tcPr()
    mar = tcpr.find(qn("w:tcMar"))
    if mar is None:
        mar = OxmlElement("w:tcMar")
        tcpr.append(mar)
    for tag, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)


def set_repeat_header(row):
    trpr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    trpr.append(header)


def set_cant_split(row):
    trpr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    cant.set(qn("w:val"), "true")
    trpr.append(cant)


def set_table_borders(table):
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, val, sz in (
        ("top", "single", "8"),
        ("left", "none", "0"),
        ("bottom", "single", "8"),
        ("right", "none", "0"),
        ("insideH", "none", "0"),
        ("insideV", "none", "0"),
    ):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), val)
        node.set(qn("w:sz"), sz)
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), "000000")
        borders.append(node)
    tblpr.append(borders)


def set_row_bottom_border(row, sz="4"):
    for cell in row.cells:
        tcpr = cell._tc.get_or_add_tcPr()
        borders = tcpr.find(qn("w:tcBorders"))
        if borders is None:
            borders = OxmlElement("w:tcBorders")
            tcpr.append(borders)
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), sz)
        bottom.set(qn("w:space"), "0")
        bottom.set(qn("w:color"), "000000")
        borders.append(bottom)


def add_table(doc, spec):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.keep_with_next = True
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(1)
    cap.paragraph_format.line_spacing = Pt(14)
    cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    r = cap.add_run(spec["caption_cn"])
    set_run_font(r, 10.5, True)

    cap_en = doc.add_paragraph()
    cap_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_en.paragraph_format.keep_with_next = True
    cap_en.paragraph_format.space_before = Pt(1)
    cap_en.paragraph_format.space_after = Pt(3)
    cap_en.paragraph_format.line_spacing = Pt(12)
    cap_en.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    r = cap_en.add_run(spec["caption_en"])
    set_run_font(r, 10.5, False)

    headers = spec["headers"]
    rows = spec["rows"]
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Normal Table"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblpr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)
    set_table_borders(table)
    font_size = float(spec.get("font_size", 10.5))
    line_pt = float(spec.get("line_pt", 14))
    header_font_size = float(spec.get("header_font_size", font_size))
    usable_cm = 15.7
    if spec.get("widths"):
        widths = [Cm(value) for value in spec["widths"]]
    else:
        widths = [Cm(usable_cm / len(headers)) for _ in headers]
    table.width = Cm(usable_cm)
    tblw = OxmlElement("w:tblW")
    tblw.set(qn("w:w"), "8900")
    tblw.set(qn("w:type"), "dxa")
    tblpr.append(tblw)
    grid_cols = table._tbl.tblGrid.findall(qn("w:gridCol"))
    for grid_col, width in zip(grid_cols, widths):
        grid_col.set(qn("w:w"), str(int(width.twips)))
    for idx, header in enumerate(headers):
        cell = table.rows[0].cells[idx]
        cell.width = widths[idx]
        set_cell_margins(cell, 40 if font_size >= 10 else 30, 90 if font_size >= 10 else 80, 40 if font_size >= 10 else 30, 90 if font_size >= 10 else 80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = Pt(line_pt)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(header)
        set_run_font(r, header_font_size, False)
    set_repeat_header(table.rows[0])
    set_cant_split(table.rows[0])
    set_row_bottom_border(table.rows[0])
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cell = cells[idx]
            cell.width = widths[idx]
            set_cell_margins(cell, 40 if font_size >= 10 else 30, 90 if font_size >= 10 else 80, 40 if font_size >= 10 else 30, 90 if font_size >= 10 else 80)
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = Pt(line_pt)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (idx == 0 or len(str(value)) <= 8) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(value))
            set_run_font(r, font_size, False)
        set_cant_split(table.rows[-1])
    return table


def build_docx():
    doc = Document()
    doc.core_properties.title = "硕士研究生周报（2026-11-13）"
    doc.core_properties.author = "舒毓川"

    styles = doc.styles
    normal = styles["Normal"]
    set_style_font(normal, 12, "宋体", False)
    normal.paragraph_format.line_spacing = Pt(20)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    for name, size, before, after, align in (
        ("Heading 1", 15, 30, 30, WD_ALIGN_PARAGRAPH.CENTER),
        ("Heading 2", 14, 20, 20, WD_ALIGN_PARAGRAPH.LEFT),
        ("Heading 3", 12, 10, 10, WD_ALIGN_PARAGRAPH.LEFT),
    ):
        style = styles[name]
        set_style_font(style, size, "黑体", True)
        style.paragraph_format.alignment = align
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = Pt(20)
        style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
        style.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(30)
    section.bottom_margin = Mm(25)
    section.left_margin = Mm(28)
    section.right_margin = Mm(25)
    section.header_distance = Mm(20)
    section.footer_distance = Mm(17.5)
    sect_pr = section._sectPr
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), "1")
    sect_pr.append(pg_num)
    doc_grid = sect_pr.find(qn("w:docGrid"))
    if doc_grid is None:
        doc_grid = OxmlElement("w:docGrid")
        sect_pr.append(doc_grid)
    doc_grid.set(qn("w:type"), "lines")
    doc_grid.set(qn("w:linePitch"), "312")
    doc_grid.set(qn("w:charSpace"), "0")

    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_p.paragraph_format.space_before = Pt(0)
    header_p.paragraph_format.space_after = Pt(0)
    add_bottom_border(header_p)
    hr = header_p.add_run("硕士研究生周报")
    set_run_font(hr, 9, False)

    footer_p = section.footer.paragraphs[0]
    add_page_number(footer_p)

    for block in BLOCKS:
        kind = block[0]
        if kind == "title":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(18)
            p.paragraph_format.line_spacing = Pt(21)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            r = p.add_run(block[1])
            set_run_font(r, 15, True, east="黑体")
        elif kind == "meta":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = Pt(20)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            r1 = p.add_run(block[1])
            set_run_font(r1, 12, True)
            r2 = p.add_run(block[2])
            set_run_font(r2, 12)
        elif kind == "h1":
            p = doc.add_paragraph(style="Heading 1")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(30)
            p.paragraph_format.space_after = Pt(30)
            p.paragraph_format.line_spacing = Pt(20)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            p.paragraph_format.keep_with_next = True
            r = p.add_run(block[1])
            set_run_font(r, 15, True, east="黑体")
        elif kind == "h2":
            p = doc.add_paragraph(style="Heading 2")
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(20)
            p.paragraph_format.space_after = Pt(20)
            p.paragraph_format.line_spacing = Pt(20)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            p.paragraph_format.keep_with_next = True
            r = p.add_run(block[1])
            set_run_font(r, 14, True, east="黑体")
        elif kind == "h3":
            p = doc.add_paragraph(style="Heading 3")
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(10)
            p.paragraph_format.line_spacing = Pt(20)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            p.paragraph_format.keep_with_next = True
            r = p.add_run(block[1])
            set_run_font(r, 12, True, east="黑体")
        elif kind == "p":
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Pt(24)
            p.paragraph_format.line_spacing = Pt(20)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(block[1])
            set_run_font(r, 12, False)
        elif kind == "table":
            add_table(doc, block[1])
    doc.save(DOCX_PATH)
    print(f"wrote {DOCX_PATH}")


def build_markdown():
    lines = []
    for block in BLOCKS:
        kind = block[0]
        if kind == "title":
            lines.append(f"# {block[1]}")
            lines.append("")
        elif kind == "meta":
            lines.append(f"**{block[1]}**{block[2]}  ")
        elif kind == "h1":
            lines.append("")
            lines.append(f"## {block[1]}")
            lines.append("")
        elif kind == "h2":
            lines.append("")
            lines.append(f"### {block[1]}")
            lines.append("")
        elif kind == "h3":
            lines.append("")
            lines.append(f"#### {block[1]}")
            lines.append("")
        elif kind == "p":
            lines.append(block[1])
            lines.append("")
        elif kind == "table":
            spec = block[1]
            lines.append(f"**{spec['caption_cn']}**  ")
            lines.append(f"*{spec['caption_en']}*")
            lines.append("")
            lines.append("| " + " | ".join(spec["headers"]) + " |")
            lines.append("|" + "|".join(["---"] * len(spec["headers"])) + "|")
            for row in spec["rows"]:
                lines.append("| " + " | ".join(row) + " |")
            lines.append("")
    MD_PATH.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    print(f"wrote {MD_PATH}")


if __name__ == "__main__":
    build_docx()
    build_markdown()
