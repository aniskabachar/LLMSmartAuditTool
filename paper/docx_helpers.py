"""
paper/docx_helpers.py

Small python-docx layer that reproduces the layout of the reference paper
(REFERENCE_seema.docx): A4, 1-inch margins, Times New Roman 12 pt, 1.5 line spacing,
justified text, bold numbered headings, tables with single borders and a peach
(F7CAAC) header row, centred bold captions (tables above, figures below), and
equations in a borderless two-column table with the number on the right.

Inline markup in paragraph text: **bold**, *italic*, ^{superscript}, _{subscript}.
"""

from __future__ import annotations
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FONT = "Times New Roman"
HEADER_FILL = "F7CAAC"
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^\{.+?\}|_\{.+?\})")


class Paper:
    def __init__(self):
        self.doc = Document()
        self.n_table = 0
        self.n_fig = 0
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
        for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(sec, side, Inches(1))
        st = self.doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = st.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(4)
        pf.space_before = Pt(0)
        self._page_numbers()

    # ── text ──
    def _runs(self, p, text, size=None, bold=None, italic=None):
        for part in TOKEN.split(text):
            if not part:
                continue
            b, i, sup, sub = bold, italic, False, False
            if part.startswith("**") and part.endswith("**"):
                part, b = part[2:-2], True
            elif part.startswith("*") and part.endswith("*") and len(part) > 1:
                part, i = part[1:-1], True
            elif part.startswith("^{"):
                part, sup = part[2:-1], True
            elif part.startswith("_{"):
                part, sub = part[2:-1], True
            r = p.add_run(part)
            r.font.name = FONT
            if size:
                r.font.size = Pt(size)
            if b:
                r.bold = True
            if i:
                r.italic = True
            r.font.superscript = sup or None
            r.font.subscript = sub or None
        return p

    def para(self, text, align="justify", size=None, bold=None, italic=None, space_after=4,
             indent=None, keep_next=False):
        p = self.doc.add_paragraph()
        p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                       "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
        p.paragraph_format.space_after = Pt(space_after)
        if indent is not None:
            p.paragraph_format.left_indent = Inches(indent)
        if keep_next:
            p.paragraph_format.keep_with_next = True
        return self._runs(p, text, size, bold, italic)

    def title(self, text):
        p = self.para(text, align="center", size=14, bold=True, space_after=8)
        return p

    def heading(self, text, level=1):
        p = self.para(text, align="left", bold=True, space_after=4, keep_next=True)
        p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
        return p

    def labelled(self, label, text):
        """'Label: text' with a bold label (structured abstract, research objectives)."""
        return self.para(f"**{label}** {text}")

    def steps(self, items, indent=0.3):
        for it in items:
            self.para(it, indent=indent, space_after=2)

    def bullets(self, items, indent=0.3):
        for it in items:
            p = self.para("", indent=indent, space_after=2)
            p.paragraph_format.first_line_indent = Inches(-0.2)
            self._runs(p, "•  " + it)

    # ── tables ──
    def _borders(self, table, val="single"):
        tbl = table._tbl
        pr = tbl.tblPr
        b = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}")
            e.set(qn("w:val"), val)
            e.set(qn("w:sz"), "4")
            e.set(qn("w:space"), "0")
            e.set(qn("w:color"), "000000" if val != "none" else "auto")
            b.append(e)
        pr.append(b)

    @staticmethod
    def _shade(cell, fill):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)

    @staticmethod
    def _repeat_header(row):
        trPr = row._tr.get_or_add_trPr()
        h = OxmlElement("w:tblHeader")
        h.set(qn("w:val"), "true")
        trPr.append(h)

    def table(self, header, rows, widths, caption, size=10, align=None, note=None):
        """widths in inches (sum ~6.27 for full text width); align: list of 'l'/'c' per column."""
        self.n_table += 1
        self.para(f"**Table {self.n_table}. {caption}**", align="center", space_after=2, keep_next=True)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        self._borders(t)
        align = align or (["l"] + ["c"] * (len(header) - 1))
        for r_i, values in enumerate([header] + rows):
            row = t.rows[r_i]
            for c_i, v in enumerate(values):
                cell = row.cells[c_i]
                cell.width = Inches(widths[c_i])
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = cell.paragraphs[0]
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.space_before = Pt(1)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (r_i == 0 or align[c_i] == "c") else WD_ALIGN_PARAGRAPH.LEFT
                self._runs(p, str(v), size=size, bold=True if r_i == 0 else None)
                if r_i == 0:
                    self._shade(cell, HEADER_FILL)
        self._repeat_header(t.rows[0])
        for c_i, w in enumerate(widths):
            t.columns[c_i].width = Inches(w)
        if note:
            self.para(note, size=10, space_after=6, align="justify")
        else:
            self.para("", space_after=2)
        return t

    # ── figures and equations ──
    def figure(self, path: Path, caption, width=6.2):
        self.n_fig += 1
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Inches(width))
        self.para(f"**Figure {self.n_fig}. {caption}**", align="center", space_after=8)
        return self.n_fig

    def equation(self, img: Path, number: int, height=None):
        t = self.doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        self._borders(t, "none")
        c0, c1 = t.rows[0].cells
        c0.width, c1.width = Inches(5.6), Inches(0.67)
        for c in (c0, c1):
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.line_spacing = 1.0
        from PIL import Image
        w_px, h_px = Image.open(img).size
        h_in = height or min(0.62, h_px / 300 * 0.9)
        w_in = w_px / h_px * h_in
        if w_in > 5.4:
            w_in, h_in = 5.4, 5.4 * h_px / w_px
        p0.add_run().add_picture(str(img), width=Inches(w_in))
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        self._runs(p1, f"({number})")
        t.columns[0].width, t.columns[1].width = Inches(5.6), Inches(0.67)
        return t

    def page_break(self):
        from docx.enum.text import WD_BREAK
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def _page_numbers(self):
        p = self.doc.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
            if tag:
                f = OxmlElement("w:fldChar")
                f.set(qn("w:fldCharType"), tag)
                r._r.append(f)
            else:
                it = OxmlElement("w:instrText")
                it.set(qn("xml:space"), "preserve")
                it.text = text
                r._r.append(it)
        r.font.name = FONT
        r.font.size = Pt(10)

    def save(self, path: Path):
        self.doc.save(str(path))
