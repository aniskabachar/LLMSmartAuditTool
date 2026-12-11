"""Small helpers for editing the user's IEEE draft in place (revision 2).
Every new element is a deep copy of an existing one, so fonts, spacing and table rules stay exactly as
the user formatted them."""
from __future__ import annotations
import copy, re
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

W_T = qn("w:t")


def text_of(el) -> str:
    return "".join(t.text or "" for t in el.iter(W_T))


def body_items(doc):
    """Top-level paragraphs and tables of the body, in order."""
    return [el for el in doc.element.body.iterchildren() if el.tag in (qn("w:p"), qn("w:tbl"))]


def find_para(doc, start: str, contains: str | None = None):
    """The unique top-level paragraph whose text starts with `start` (and contains `contains`)."""
    hits = [el for el in doc.element.body.iterchildren() if el.tag == qn("w:p")
            and text_of(el).strip().startswith(start) and (contains is None or contains in text_of(el))]
    assert len(hits) == 1, f"{len(hits)} paragraphs start with {start!r}"
    return hits[0]


def set_text(p, text: str):
    """Replace a paragraph's text, keeping the formatting of its first run."""
    runs = p.findall(qn("w:r"))
    assert runs, "paragraph has no run"
    for r in runs[1:]:
        p.remove(r)
    for t in runs[0].findall(W_T)[1:]:
        runs[0].remove(t)
    t = runs[0].find(W_T)
    if t is None:
        t = OxmlElement("w:t")
        runs[0].append(t)
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    # drop hyperlinks / other run containers left over
    for h in p.findall(qn("w:hyperlink")):
        p.remove(h)
    return p


def clone_para(template, text: str, after):
    """Copy `template` (formatting), give it `text`, insert it after element `after`; returns the copy."""
    new = copy.deepcopy(template)
    set_text(new, text)
    after.addnext(new)
    return new


def replace_in_para(p, old: str, new: str):
    """Replace text inside a paragraph; the paragraph must contain `old` exactly once.
    Works across runs by rewriting the whole text into the first run when needed."""
    full = text_of(p)
    assert full.count(old) == 1, f"{full.count(old)} occurrences of {old[:60]!r}"
    for t in p.iter(W_T):                       # easy case: inside one run
        if t.text and old in t.text:
            t.text = t.text.replace(old, new)
            return p
    return set_text(p, full.replace(old, new))


def set_caption(cap, label: str, title: str):
    """Caption paragraph of the user's style: bold 'Table N. ' run + normal title run."""
    runs = cap.findall(qn("w:r"))
    assert len(runs) >= 2
    for r in runs[2:]:
        cap.remove(r)
    for r, s in ((runs[0], label + " "), (runs[1], title)):
        ts = r.findall(W_T)
        for t in ts[1:]:
            r.remove(t)
        ts[0].text = s
        ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return cap


def _cell_set(tc, text: str, width: int, align: str | None = None):
    tcPr = tc.find(qn("w:tcPr"))
    w = tcPr.find(qn("w:tcW"))
    w.set(qn("w:w"), str(width))
    w.set(qn("w:type"), "dxa")
    ps = tc.findall(qn("w:p"))
    for p in ps[1:]:
        tc.remove(p)
    p = ps[0]
    set_text(p, text)
    if align:
        jc = p.find(qn("w:pPr")).find(qn("w:jc"))
        if jc is not None:
            jc.set(qn("w:val"), align)


def make_table(template_tbl, header: list[str], rows: list[list[str]], widths: list[int] | None = None,
               total: int | None = None):
    """New table in the style of `template_tbl` (a results table with >= 2 rows, >= 2 columns).
    First column left-aligned, others centred, as in the template."""
    t = copy.deepcopy(template_tbl)
    grid = t.find(qn("w:tblGrid"))
    old_w = [int(g.get(qn("w:w"))) for g in grid.findall(qn("w:gridCol"))]
    total = total or sum(old_w)
    n = len(header)
    if widths is None:
        first = int(total * 0.26) if n > 2 else total // 2
        rest = (total - first) // (n - 1)
        widths = [first] + [rest] * (n - 1)
    for g in grid.findall(qn("w:gridCol")):
        grid.remove(g)
    for wv in widths:
        g = OxmlElement("w:gridCol")
        g.set(qn("w:w"), str(wv))
        grid.append(g)
    trs = t.findall(qn("w:tr"))
    head_tr, body_tr = trs[0], trs[1]
    for tr in trs:
        t.remove(tr)
    h_first, h_other = head_tr.findall(qn("w:tc"))[0], head_tr.findall(qn("w:tc"))[1]
    b_first, b_other = body_tr.findall(qn("w:tc"))[0], body_tr.findall(qn("w:tc"))[1]

    def build(tr_tpl, c_first, c_other, values):
        tr = copy.deepcopy(tr_tpl)
        for tc in tr.findall(qn("w:tc")):
            tr.remove(tc)
        for j, v in enumerate(values):
            tc = copy.deepcopy(c_first if j == 0 else c_other)
            _cell_set(tc, str(v), widths[j])
            tr.append(tc)
        return tr
    t.append(build(head_tr, h_first, h_other, header))
    for r in rows:
        assert len(r) == n, (len(r), n, r)
        t.append(build(body_tr, b_first, b_other, r))
    return t


def add_table_rows(tbl, rows: list[list[str]], template_row: int = -1, before: int | None = None):
    """Append rows to an existing table, copying the formatting of row `template_row`."""
    trs = tbl.findall(qn("w:tr"))
    tpl = trs[template_row]
    anchor = trs[before] if before is not None else None
    for vals in rows:
        tr = copy.deepcopy(tpl)
        tcs = tr.findall(qn("w:tc"))
        assert len(tcs) == len(vals), (len(tcs), len(vals))
        for tc, v in zip(tcs, vals):
            ps = tc.findall(qn("w:p"))
            for p in ps[1:]:
                tc.remove(p)
            set_text(ps[0], str(v))
        if anchor is not None:
            anchor.addprevious(tr)
        else:
            tbl.append(tr)


def roman(n: int) -> str:
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
            (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


_PVAL = re.compile(r"(?<![\w\-])p(?= (?:[<=≤>]|\d)|-value)")


def _run_with(tpl_r, text: str, italic: bool | None):
    r = copy.deepcopy(tpl_r)
    for t in r.findall(W_T)[1:]:
        r.remove(t)
    t = r.find(W_T)
    if t is None:
        t = OxmlElement("w:t")
        r.append(t)
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    rPr = r.find(qn("w:rPr"))
    if rPr is None:
        rPr = OxmlElement("w:rPr")
        r.insert(0, rPr)
    i = rPr.find(qn("w:i"))
    if italic and i is None:
        i = OxmlElement("w:i")
        rPr.append(i)
    elif not italic and i is not None:
        rPr.remove(i)
    return r


def set_rich(p, text: str, keep_lead: bool = False):
    """Set a body paragraph's text with italic p-values, in the user's style.
    keep_lead: keep the first run (a bold lead-in such as 'Interpretation.') and write `text` after it,
    formatted like the second run. Otherwise the first run's formatting is used for everything."""
    runs = p.findall(qn("w:r"))
    assert runs
    if keep_lead:
        assert len(runs) >= 2, "no body run after the lead-in"
        tpl = runs[1]
        keep = runs[:1]
    else:
        tpl = runs[0]
        keep = []
    tpl = copy.deepcopy(tpl)
    for r in runs:
        if r not in keep:
            p.remove(r)
    for h in p.findall(qn("w:hyperlink")):
        p.remove(h)
    parts = _PVAL.split(text)
    anchor = keep[-1] if keep else None
    new = []
    for k, part in enumerate(parts):
        if part:
            new.append(_run_with(tpl, part, False))
        if k < len(parts) - 1:
            new.append(_run_with(tpl, "p", True))
    for r in new:
        if anchor is None:
            p.append(r)
        else:
            anchor.addnext(r)
        anchor = r
    return p


def clone_rich(template, text: str, after, keep_lead: bool = False):
    new = copy.deepcopy(template)
    set_rich(new, text, keep_lead)
    after.addnext(new)
    return new
