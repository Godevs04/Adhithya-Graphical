"""
Convert the Markdown documentation sources to editable Word (.docx) files.

    pip install -r requirements-docs.txt
    python scripts/build_documents.py

Sources: documentation/markdown/*.md   Output: documentation/docx/*.docx
Supported Markdown subset: # headings, paragraphs, - bullets, 1. numbered lists,
pipe tables, fenced code blocks, images ![caption](path), **bold**, *italic*,
`code`, and the <!-- pagebreak --> marker.
"""

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401  (kept for students who want landscape pages)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "documentation"
SRC = ROOT / "markdown"
OUT = ROOT / "docx"

OUTPUT_NAMES = {
    "01_abstract": "abstract",
    "02_project_report": "project_report",
    "03_srs": "srs",
    "04_uml_and_diagrams": "uml_and_diagrams",
    "05_data_dictionary": "data_dictionary",
    "06_user_manual": "user_manual",
    "07_admin_manual": "admin_manual",
    "08_testing_report": "testing_report",
    "09_viva_questions": "viva_questions",
    "10_demonstration_script": "demonstration_script",
    "references": "references",
}

NAVY = RGBColor(0x0F, 0x17, 0x2A)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
MAX_W = Inches(6.3)
MAX_H = Inches(8.3)
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)")


def shade(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_inline(paragraph, text, size=None, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            run = paragraph.add_run(part)
        if bold:
            run.bold = True
        if size:
            run.font.size = size


def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for level, size in ((1, 20), (2, 15), (3, 12.5), (4, 11.5)):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = NAVY if level == 1 else BLUE
        style.paragraph_format.space_before = Pt(14 if level <= 2 else 10)
        style.paragraph_format.space_after = Pt(6)
    for section in doc.sections:
        section.left_margin = section.right_margin = Cm(2.3)
        section.top_margin = section.bottom_margin = Cm(2.2)


def add_footer(doc, text):
    for section in doc.sections:
        p = section.footer.paragraphs[0]
        p.text = text
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)


def add_table(doc, rows):
    header, body = rows[0], rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = ""
        add_inline(cell.paragraphs[0], text, size=Pt(9.5), bold=True)
        shade(cell, "DBEAFE")
    for row in body:
        cells = table.add_row().cells
        for i in range(len(header)):
            cells[i].text = ""
            add_inline(cells[i].paragraphs[0], row[i] if i < len(row) else "", size=Pt(9.5))
            if row and row[-1].strip() == "PASS" and i == len(header) - 1:
                shade(cells[i], "DCFCE7")
    doc.add_paragraph()


def add_image(doc, md_file, caption, rel_path):
    path = (md_file.parent / rel_path).resolve()
    if not path.exists():
        p = doc.add_paragraph(f"[Missing image: {rel_path}]")
        p.runs[0].font.color.rgb = RGBColor(0xDC, 0x26, 0x26)
        return
    with Image.open(path) as img:
        w, h = img.size
    width = MAX_W
    if width * h / w > MAX_H:
        width = int(MAX_H * w / h)
    doc.add_picture(str(path), width=width)
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if caption:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(caption)
        run.italic = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def add_code(doc, lines):
    table = doc.add_table(rows=1, cols=1)
    cell = table.rows[0].cells[0]
    shade(cell, "F1F5F9")
    cell.text = ""
    para = cell.paragraphs[0]
    for i, line in enumerate(lines):
        run = para.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
        if i < len(lines) - 1:
            run.add_break()
    doc.add_paragraph()


def split_row(line):
    line = line.strip().strip("|")
    return [c.strip() for c in line.split("|")]


def convert(md_file, out_file):
    doc = Document()
    setup_styles(doc)
    lines = md_file.read_text(encoding="utf-8").splitlines()
    title_line = next((line for line in lines if line.startswith("# ")), md_file.stem)
    add_footer(doc, "Graphical Password Authentication System – " + title_line.lstrip("# ").strip())
    i = 0
    first_heading = True
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped == "<!-- pagebreak -->":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            i += 1
            continue
        if stripped.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i].rstrip())
                i += 1
            add_code(doc, block)
            i += 1
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)", stripped)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).replace("**", "")
            if level == 1 and first_heading:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(text)
                run.bold = True
                run.font.size = Pt(24)
                run.font.color.rgb = NAVY
                first_heading = False
            else:
                doc.add_heading(text, level=level)
            i += 1
            continue
        image = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", stripped)
        if image:
            add_image(doc, md_file, image.group(1), image.group(2))
            i += 1
            continue
        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = split_row(lines[i])
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in row if c):
                    rows.append(row)
                i += 1
            if rows:
                add_table(doc, rows)
            continue
        bullet = re.match(r"^[-*]\s+(.*)", stripped)
        if bullet:
            add_inline(doc.add_paragraph(style="List Bullet"), bullet.group(1))
            i += 1
            continue
        number = re.match(r"^\d+[.)]\s+(.*)", stripped)
        if number:
            add_inline(doc.add_paragraph(style="List Number"), number.group(1))
            i += 1
            continue
        # Paragraph: join consecutive plain lines.
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or re.match(r"^(#|\||```|!\[|[-*]\s|\d+[.)]\s|<!--)", nxt):
                break
            para_lines.append(nxt)
            i += 1
        add_inline(doc.add_paragraph(), " ".join(para_lines))
    doc.save(out_file)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sources = sorted(SRC.glob("*.md"))
    if not sources:
        sys.exit(f"No Markdown files in {SRC}")
    for md in sources:
        name = OUTPUT_NAMES.get(md.stem, md.stem)
        target = OUT / f"{name}.docx"
        convert(md, target)
        print(f"  {md.name:32} -> docx/{target.name}")


if __name__ == "__main__":
    main()
