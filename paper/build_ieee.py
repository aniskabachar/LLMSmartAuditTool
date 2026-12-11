"""
paper/build_ieee.py

IEEE two-column version of the paper (same content as build_paper.py):
US Letter, margins 0.75 in top, 1 in bottom, 0.625 in sides, two columns with 0.25 in gap;
Times New Roman 10 pt single spaced with first-line indents; 24 pt title; author blocks;
"Abstract—" and "Index Terms—" in bold 9 pt; Roman-numeral small-caps section headings,
lettered italic subsections; "TABLE I" captions above tables, "Fig. 1." captions below figures;
numbered citations [n] in order of first appearance; IEEE reference list.
Wide tables and figures span both columns (one-column section between continuous breaks).

Run:  py paper/make_figures.py && py paper/build_ieee.py
Out:  paper/RL_Coordinator_SmartAudit_IEEE.docx
"""

from __future__ import annotations
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

from docx_helpers import Paper, FONT, HEADER_FILL
from cite import Numberer
from refs import BY_KEY, ieee
from content_a import introduction, literature, TITLE
from results_data import key_numbers, pv
from content_b import methodology, formulation, implementation
from content_c import results, conclusions

FIG = HERE / "figures"
EQ = FIG / "eq_ieee"
OUT = HERE / "RL_Coordinator_SmartAudit_IEEE.docx"
COL_W, FULL_W = 3.5, 7.25


def roman(n: int) -> str:
    vals = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in vals:
        while n >= v:
            out, n = out + s, n - v
    return out


def set_cols(section, n):
    sp = section._sectPr
    for c in sp.findall(qn("w:cols")):
        sp.remove(c)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), "360")
    sp.append(cols)


class IEEEPaper(Paper):
    def __init__(self):
        self.doc = Document()
        self.n_table = self.n_fig = 0
        self.cites = Numberer()
        self.sec_no, self.sub_no = 0, 0
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
        sec.top_margin, sec.bottom_margin = Inches(0.75), Inches(1.0)
        sec.left_margin = sec.right_margin = Inches(0.625)
        st = self.doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(10)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = st.paragraph_format
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        self._page_numbers()
        set_cols(sec, 1)

    # ── layout helpers ──
    def columns(self, n):
        new = self.doc.add_section(WD_SECTION.CONTINUOUS)
        set_cols(new, n)

    def xform(self, text: str) -> str:
        text = self.cites.convert(text)
        text = re.sub(r"\bTables? (\d+)\b", lambda m: m.group(0).split()[0] + " " + roman(int(m.group(1))), text)
        text = re.sub(r"\bFigure (\d+)\b", r"Fig. \1", text)
        text = re.sub(r"\bSection (\d+)\.(\d+)\b",
                      lambda m: f"Section {roman(int(m.group(1)))}-{chr(64 + int(m.group(2)))}", text)
        text = re.sub(r"\bSection (\d+)\b", lambda m: f"Section {roman(int(m.group(1)))}", text)
        # run-in labels "**4.1 Title:**" -> italic "A. Title:"
        text = re.sub(r"^\*\*\d+\.(\d+) ([^*]+)\*\*", lambda m: f"*{chr(64 + int(m.group(1)))}. {m.group(2)}*", text)
        return text

    # ── text ──
    def para(self, text, align="justify", size=None, bold=None, italic=None, space_after=0,
             indent=None, keep_next=False, first_indent=True):
        text = self.xform(text)
        p = self.doc.add_paragraph()
        p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                       "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
        p.paragraph_format.space_after = Pt(space_after if space_after < 4 else 0)
        if indent is not None:
            p.paragraph_format.left_indent = Inches(indent)
        elif first_indent and align == "justify":
            p.paragraph_format.first_line_indent = Inches(0.14)
        if keep_next:
            p.paragraph_format.keep_with_next = True
        return self._runs(p, text, size, bold, italic)

    def heading(self, text, level=1):
        m = re.match(r"^(\d+)(?:\.(\d+))?\.?\s+(.*)$", text)
        p = self.doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        if text == "References":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(8), Pt(4)
            r = p.add_run("References")
            r.font.small_caps = True
            return p
        if m and m.group(2) is None:                         # "1. Introduction"
            self.sec_no, self.sub_no = int(m.group(1)), 0
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(8), Pt(4)
            r = p.add_run(f"{roman(self.sec_no)}. {m.group(3)}")
            r.font.small_caps = True
        else:                                                # "2.1 ..."
            self.sub_no += 1
            title = m.group(3) if m else text
            p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(4), Pt(2)
            r = p.add_run(f"{chr(64 + self.sub_no)}. {title}")
            r.italic = True
        r.font.name = FONT
        r.font.size = Pt(10)
        return p

    def steps(self, items, indent=0.15):
        for it in items:
            p = self.para(it, indent=indent, first_indent=False)
            p.paragraph_format.first_line_indent = Inches(-0.0)

    # ── tables ──
    def table(self, header, rows, widths, caption, size=10, align=None, note=None):
        self.n_table += 1
        total = sum(widths)
        wide = len(header) > 3 or total > COL_W + 0.2
        if wide:
            self.columns(1)
        target = (FULL_W if wide else COL_W) - 0.05
        widths = [w * target / total for w in widths]
        for line, sc in ((f"Table {roman(self.n_table)}", True), (caption, True)):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6 if line.startswith("Table") else 0)
            r = p.add_run(self.cites.convert(line))
            r.font.small_caps = sc
            r.font.size = Pt(8)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        self._borders(t)
        align = align or (["l"] + ["c"] * (len(header) - 1))
        for r_i, values in enumerate([header] + rows):
            for c_i, v in enumerate(values):
                cell = t.rows[r_i].cells[c_i]
                cell.width = Inches(widths[c_i])
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = cell.paragraphs[0]
                p.paragraph_format.first_line_indent = Inches(0)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (r_i == 0 or align[c_i] == "c") else WD_ALIGN_PARAGRAPH.LEFT
                self._runs(p, self.cites.convert(str(v)), size=8, bold=True if r_i == 0 else None)
                if r_i == 0:
                    self._shade(cell, HEADER_FILL)
        self._repeat_header(t.rows[0])
        # keep each table on one page: rows may not break, and every row stays with the next one
        for r_i, row in enumerate(t.rows):
            trPr = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit")
            trPr.append(cs)
            if r_i < len(t.rows) - 1:
                for cell in row.cells:
                    for q in cell.paragraphs:
                        q.paragraph_format.keep_with_next = True
        for c_i, w in enumerate(widths):
            t.columns[c_i].width = Inches(w)
        if note:
            p = self.para(note, size=8, first_indent=False)
            p.paragraph_format.space_after = Pt(4)
        else:
            self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        if wide:
            self.columns(2)
        return t

    # ── figures and equations ──
    def figure(self, path: Path, caption, width=6.2):
        self.n_fig += 1
        self.columns(1)
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(4)
        p.add_run().add_picture(str(path), width=Inches(min(width, 6.3)))
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(6)
        r = cap.add_run(f"Fig. {self.n_fig}. ")
        r.font.size = Pt(8)
        self._runs(cap, self.cites.convert(caption), size=8)
        self.columns(2)
        return self.n_fig

    def equation(self, img: Path, number: int, height=None):
        img = EQ / Path(img).name
        t = self.doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        self._borders(t, "none")
        c0, c1 = t.rows[0].cells
        c0.width, c1.width = Inches(3.0), Inches(0.45)
        for c in (c0, c1):
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        from PIL import Image
        w_px, _ = Image.open(img).size
        p0.add_run().add_picture(str(img), width=Inches(min(w_px / 300, 2.95)))
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        self._runs(p1, f"({number})", size=10)
        t.columns[0].width, t.columns[1].width = Inches(3.0), Inches(0.45)
        return t

    def references(self):
        self.heading("References")
        order = sorted(self.cites.num.items(), key=lambda kv: kv[1])
        uncited = [k for k in BY_KEY if k not in self.cites.num]
        if uncited:
            raise SystemExit(f"references never cited: {uncited}")
        for k, n in order:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.first_line_indent = Inches(-0.3)
            p.paragraph_format.space_after = Pt(1)
            self._runs(p, f"[{n}]  " + ieee(BY_KEY[k]), size=8)


def front(P: IEEEPaper):
    p = P.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(TITLE)
    r.font.size = Pt(24)
    authors = [("Aniska Bachar", "Student"), ("Dr. Shiwani Gupta", "Guide"), ("Mrs. Seema Nagrani", "Co-guide")]
    t = P.doc.add_table(rows=1, cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    P._borders(t, "none")
    for c, (name, role) in zip(t.rows[0].cells, authors):
        c.width = Inches(FULL_W / 3)
        lines = [(name, 11, False), ("Dept. of Artificial Intelligence and Machine Learning", 10, True),
                 ("Thakur College of Engineering and Technology", 10, True), ("Mumbai, India", 10, False)]
        first = True
        for text, size, italic in lines:
            q = c.paragraphs[0] if first else c.add_paragraph()
            first = False
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rr = q.add_run(text)
            rr.font.size, rr.italic = Pt(size), italic
    P.doc.add_paragraph().paragraph_format.space_after = Pt(6)
    P.columns(2)

    k = key_numbers()
    c, cu, ce = k["dev_c"], k["uni_c"], k["ext_c"]
    abstract = (
        "Multi-agent large language model (LLM) auditors such as LLM-SmartAudit detect smart contract "
        "vulnerabilities by sending every contract through the same agents and review rounds, so their cost is "
        "fixed by the design rather than by the contract. This paper presents a cost-aware coordinator, trained "
        "with Proximal Policy Optimization (PPO), that decides for each contract which of 13 analysers to run next "
        "and when to stop: the Slither static analyser, the base framework's six targeted specialists and three "
        "broad-analysis agents on gpt-oss-120b, and three agents on Qwen 3.8 27B. Its reward is the gain in "
        "detection score minus a normalised price on time and tokens. All replies are collected once and "
        "replayed, so every method is compared on identical outputs, under project-grouped cross-validation with "
        "five seeds, clustered bootstrap intervals and Holm-corrected two-sided tests. On 269 SmartBugs and "
        f"SolidiFI contracts the coordinator scored {k['dev']['score']:.3f} against {k['dev_ta']['score']:.3f} "
        f"for the base Targeted Analysis mode (Holm p {pv(c['base TA mode (n = 3)'][4])}) with "
        f"1/{k['tok_ratio']:.0f} of its tokens, and beat bandit, deep Q-learning and greedy baselines; its lead "
        "over the best fixed subset was not significant, and a supervised router tied it. With code embeddings "
        f"on a 365-contract set it beat the best fixed subset ({k['uni']['score']:.3f} against "
        f"{k['uni_bf']['score']:.3f}, Holm p {pv(cu['best-fixed'][4])}). On the base paper's own benchmark it "
        f"matched Targeted Analysis ({k['ext']['score']:.3f} against {k['ext_ta']['score']:.3f}, p = "
        f"{ce['base TA mode (n = 3)'][2]:.2f}) at {k['ext']['tokens']:,.0f} instead of "
        f"{k['ext_ta']['tokens']:,.0f} tokens per contract, and in live audits it did not beat the best single "
        "agent. The coordinator offers multi-agent accuracy at about the cost of one LLM call, as an assistant to "
        "human auditors.")
    p = P.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run("Abstract—")
    r.bold, r.italic, r.font.size = True, True, Pt(9)
    r = p.add_run(abstract)
    r.bold, r.font.size = True, Pt(9)
    p = P.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(6), Pt(4)
    r = p.add_run("Index Terms—")
    r.bold, r.italic, r.font.size = True, True, Pt(9)
    r = p.add_run("smart contracts, vulnerability detection, large language models, multi-agent systems, "
                  "reinforcement learning, proximal policy optimization, cost-aware routing.")
    r.bold, r.font.size = True, Pt(9)


def main():
    P = IEEEPaper()
    front(P)
    introduction(P)
    literature(P)
    methodology(P, FIG)
    formulation(P, EQ)
    implementation(P)
    results(P, FIG)
    conclusions(P)
    P.references()
    P.save(OUT)
    print(f"Saved {OUT.name}: {P.n_table} tables, {P.n_fig} figures, {len(P.cites.num)} references")


if __name__ == "__main__":
    main()
