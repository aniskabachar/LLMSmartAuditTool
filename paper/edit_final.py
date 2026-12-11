"""Edit the user's final IEEE draft: remove author block, restyle tables like the manuscript, rewrite research gaps.
Usage: py edit_final.py <in.docx> <out.docx>"""
import copy, re, sys
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

src, out = sys.argv[1], sys.argv[2]
d = Document(src)
body = d.element.body
txt = lambda el: "".join(t.text or "" for t in el.iter() if t.tag == qn("w:t"))

# 1. author block ---------------------------------------------------------------------------
author = [t for t in d.tables if re.search(r"Aniska|Gupta|Nagrani", t._tbl.xpath("string(.)"))]
assert len(author) == 1
tbl = author[0]._tbl
nxt = tbl.getnext()
tbl.getparent().remove(tbl)
# drop one empty spacer paragraph that followed the block (never one carrying a section break)
if nxt is not None and nxt.tag == qn("w:p") and not txt(nxt).strip() and nxt.find(".//" + qn("w:sectPr")) is None:
    nxt.getparent().remove(nxt)
cp = d.core_properties
cp.author = cp.last_modified_by = ""

# 2. tables -----------------------------------------------------------------------------------
def border(parent, side, sz):
    el = parent.find(qn(f"w:{side}"))
    if el is None:
        el = OxmlElement(f"w:{side}")
        parent.append(el)
    if sz:
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(sz)); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "000000")
    else:
        el.set(qn("w:val"), "nil")
        for a in ("w:sz", "w:space", "w:color"):
            el.attrib.pop(qn(a), None)

def set_tbl_borders(t, spec):
    tblPr = t._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border(b, side, spec.get(side, 0))
    # schema order: tblBorders goes before tblLayout/tblLook etc.; insert after jc/tblW if present
    anchor = tblPr.find(qn("w:tblLayout"))
    if anchor is not None:
        anchor.addprevious(b)
    else:
        tblPr.append(b)

def header_bottom(t, sz):
    for c in t.rows[0].cells:
        tcPr = c._tc.get_or_add_tcPr()
        tb = tcPr.find(qn("w:tcBorders"))
        if tb is None:
            tb = OxmlElement("w:tcBorders")
            w = tcPr.find(qn("w:tcW"))
            (w.addnext(tb) if w is not None else tcPr.insert(0, tb))
        border(tb, "bottom", sz)

def caption_of(t):
    """The two IEEE caption paragraphs ('Table N', title) directly above a table."""
    p2 = t._tbl.getprevious()
    p1 = p2.getprevious() if p2 is not None else None
    if p1 is not None and re.fullmatch(r"Table [IVXLC]+", txt(p1).strip()):
        return p1, p2
    return None, None

n_lit = n_data = 0
for t in d.tables:
    if len(t.rows) < 2:
        continue                                  # equation layout tables
    first = t.rows[0].cells[0].text.strip()
    lit = first in ("No.", "System")
    if lit:   # literature tables: boxed, no inner rules (manuscript Table 1)
        set_tbl_borders(t, {"top": 24, "left": 24, "bottom": 24, "right": 24})
        header_bottom(t, 18)
        n_lit += 1
    else:     # results tables: three rules, no verticals (manuscript Table 3)
        set_tbl_borders(t, {"top": 18, "bottom": 18})
        header_bottom(t, 8)
        n_data += 1
    for c in t.rows[0].cells:                     # header: bold, peach fill (already); body: not bold
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
    for row in t.rows[1:]:
        for c in row.cells:
            for p in c.paragraphs:
                for r in p.runs:
                    r.bold = None
    p1, p2 = caption_of(t)
    if p1 is None:
        continue
    # manuscript caption: one line, "Table N." bold + title in normal type, left aligned
    from docx.text.paragraph import Paragraph
    P1, P2 = Paragraph(p1, None), Paragraph(p2, None)
    label = P1.text.strip()
    title = P2.text.strip()
    size = (P2.runs[0].font.size if P2.runs else None)
    for r in list(P1.runs):
        r._r.getparent().remove(r._r)
    a = P1.add_run(label + ". "); a.bold = True
    b = P1.add_run(title)
    for r in (a, b):
        r.font.small_caps = False
        r.font.name = "Times New Roman"
        if size: r.font.size = size
    P1.alignment = 0                              # left
    P1.paragraph_format.keep_with_next = True
    P1.paragraph_format.space_after = P2.paragraph_format.space_after
    p2.getparent().remove(p2)

print("literature tables", n_lit, "results tables", n_data)

# 3. research gaps ----------------------------------------------------------------------------
GAP1 = ("The studies reviewed above have moved smart contract auditing forward in important ways. Durieux et al. "
        "[9] and Ghaleb and Pattabiraman [10] built the annotated and bug-injected benchmarks on which analysis "
        "tools can be compared fairly, and DAppSCAN [32] extended this to weaknesses reported in real audits. "
        "GPTLens [14] showed that separating an auditor from a critic removes many false positives, GPTScan [15] "
        "confirmed the logic-bug candidates proposed by GPT with static checks, and PropertyGPT [36] and iAudit "
        "[37] tied LLM output to formal verification and to fine-tuned detectors with ranking and critic agents. "
        "LLM-SmartAudit [16] organised role-playing agents into broad-analysis and targeted-analysis modes with "
        "consensus rounds. In parallel, FrugalGPT [18], RouteLLM [19], Hybrid LLM [20], AutoMix [21] and "
        "mixture-of-thought cascades [22] showed that a learned router or cascade can keep much of the quality of "
        "a strong model at a fraction of its cost, RouterBench [23] gave such routers a common benchmark, and "
        "contextual bandits [45], [47] offer well-understood ways of choosing one action per input.")
GAP2 = ("However, these two strands have not yet been brought together, and four gaps remain. First, multi-agent "
        "auditors such as LLM-SmartAudit run the same pipeline on every contract, so their cost is fixed by the "
        "design, and few studies measure how much of that cost actually buys extra detections. Second, cost-aware "
        "routers were developed for single-answer tasks with models ordered by strength; they have not been "
        "studied for security auditing, where a static analyser and LLM agents complement each other and the "
        "output is a set of categories that grows as analysers are added. Third, comparisons between LLM auditors "
        "and other approaches often mix contracts or models, or use benchmark files whose comments state the bug "
        "outright, and few compare like with like using paired statistics, score findings at the location level, "
        "or report offline and live results separately. Fourth, it has not been tested whether a sequential policy "
        "is needed at all, or whether a bandit, a supervised router or a fixed subset would do as well, nor whether "
        "a coordinator can learn when to switch between model families. Therefore, the present study trains a "
        "cost-aware reinforcement learning coordinator over a hybrid pool of Slither and LLM agents from two model "
        "families, and evaluates it against these alternatives within a controlled, leakage-checked evaluation.")

paras = d.paragraphs
h = [i for i, p in enumerate(paras) if p.text.strip() == "C. Research Gaps"]
assert len(h) == 1
g = paras[h[0] + 1]
assert g.text.startswith("We see four gaps")
r0 = g.runs[0]
for r in g.runs[1:]:
    r._r.getparent().remove(r._r)
r0.text = GAP1
new = copy.deepcopy(g._p)
g._p.addnext(new)
from docx.text.paragraph import Paragraph
P = Paragraph(new, g._parent)
P.runs[0].text = GAP2
d.save(out)
print("saved", out)
