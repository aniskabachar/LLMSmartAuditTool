"""Revision 2: apply every change of the guide's second round to the user's H3 draft in one pass.
Usage: py paper/edit_rev2.py <H3.docx> <H4.docx>
Text: paper/rev2_text.py; numbers of new tables: paper/rev2_tables.py (from the stored analyses).
New elements are deep copies of existing ones, so the user's formatting is kept."""
import copy, re, sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docx_helpers as H
import rev2_text as T
import rev2_tables as TB

src, out = sys.argv[1], sys.argv[2]
d = Document(src)
body = d.element.body
P = lambda start, contains=None: H.find_para(d, start, contains)
tables = d.tables

# templates (taken before any change)
tpl_head = P("I. Live versus replay evaluation")
tpl_body = P("Fig. 8a breaks the detection rate down by vulnerability type.")         # plain body paragraph
tpl_lead = P("In live audits of unseen contracts, the coordinator did not beat")      # bold lead sentence + body
tpl_cap = P("Table XIX.")
tpl_note = P("p: two-sided paired bootstrap over contracts.")
tpl_table = [t for t in tables if t.rows[0].cells[0].text.strip() == "Evaluation"][0]._tbl
tpl_blank = tpl_note.getnext()
assert H.text_of(tpl_blank).strip() == ""


def blank(after):
    b = copy.deepcopy(tpl_blank)
    after.addnext(b)
    return b


def table_block(after, label, title, header, rows, note=None, widths=None):
    """caption + table + note (+ blank) after `after`; returns the last element."""
    b0 = blank(after)
    cap = copy.deepcopy(tpl_cap)
    H.set_caption(cap, label, title)
    b0.addnext(cap)
    t = H.make_table(tpl_table, header, rows, widths)
    cap.addnext(t)
    last = t
    if note:
        last = H.clone_para(tpl_note, note, t)
    return blank(last)


def lead_para(after, text):
    """Paragraph whose first sentence is bold, as the user marked the answers to the guide's main issues."""
    lead, rest = text.split(". ", 1)
    new = H.clone_rich(tpl_lead, " " + rest, after, keep_lead=True)
    new.findall(qn("w:r"))[0].find(qn("w:t")).text = lead + "."
    return new


def section(after, heading, paras, lead=False):
    h = H.clone_para(tpl_head, heading, after)
    last = h
    if lead:
        last = lead_para(last, paras[0])
        paras = paras[1:]
    for p in paras:
        last = H.clone_rich(tpl_body, p, last)
    return last


# ── abstract, introduction ──────────────────────────────────────────────────────────────────────────────────
H.set_rich(P("Abstract—"), T.ABSTRACT, keep_lead=True)          # "Abstract—" run kept, body as before
H.replace_in_para(P("C2. Controlled evaluation protocol."),
                  "Findings are scored at two levels, vulnerability category and function location.",
                  "Findings are scored at three levels: vulnerability category, function and statement.")
H.replace_in_para(P("C3. Empirical comparison."),
                  "three supervised routers and a per-contract oracle.",
                  "three supervised routers, a GPTLens-style auditor-critic pipeline and a per-contract oracle, on "
                  "the development data, the base paper's benchmark, live audits and an independent set of 100 "
                  "audited DApp contracts and 50 verified safe contracts.")
H.replace_in_para(P("RO3:"), "on an external benchmark and in live audits, at category and location level.",
                  "on an external benchmark, on an independent set of audited and verified safe contracts and in "
                  "live audits, at category, function and statement level.")

# ── II.A related work ───────────────────────────────────────────────────────────────────────────────────────
p25 = P("LLM-based auditing has moved from single prompts")
H.replace_in_para(p25, "Table I summarises representative detection studies.", "")
H.clone_rich(p25, T.RW_RECENT + " Table I summarises representative detection studies.", p25)
t1 = [t for t in tables if t.rows[0].cells[0].text.strip() == "No." and "Tools / Models" in t.rows[0].cells[4].text][0]
H.add_table_rows(t1._tbl, T.TABLE1_ROWS)

# ── III methodology / IV metrics ───────────────────────────────────────────────────────────────────────────
H.replace_in_para(P("We evaluate at two levels."),
                  "Naming the right category for the wrong function thus scores in stage 1 and fails in stage 2.",
                  "Naming the right category for the wrong function thus scores in stage 1 and fails in stage 2. "
                  "As a finer check we also compare the statements a finding points to with the labelled vulnerable "
                  "statements (Sections V-C and VI-K).")
H.replace_in_para(P("Step 8:"), "then audit real-bug contracts not seen before in live mode.",
                  "then audit real-bug contracts not seen before in live mode. Finally, test once on an independent "
                  "set of audited DApp contracts and verified safe contracts.")

# ── V case implementation ──────────────────────────────────────────────────────────────────────────────────
p79 = P("We used six contract sets (Table IV).")
H.replace_in_para(p79, "We used six contract sets (Table IV).", "We used eight contract sets (Table IV).")
H.clone_rich(p79, T.DATA_INDEP, p79)
t4 = [t for t in tables if t.rows[0].cells[0].text.strip() == "Set" and len(t.columns) == 4][0]
H.add_table_rows(t4._tbl, T.TABLE4_ROWS)
H.replace_in_para(P("The base paper also describes 96 Code4rena files"), T.DATA_P84_OLD, T.DATA_P84_NEW)
naming = P("Naming. We use the following names throughout.")
gl = H.clone_rich(naming, T.GPTLENS_IMPL_BODY, naming, keep_lead=True)
lead = gl.findall(qn("w:r"))[0].find(qn("w:t"))
lead.text = "Baseline from the literature."
p93 = P("Calls were distributed across several free API keys.")
H.clone_rich(p93, T.COLLECT_INDEP, p93)
p95 = P("The function-level labels for stage 2 come from the benchmark files themselves.")
H.clone_rich(p95, T.LOC_STMT, p95)
p97 = P("Table VI lists the settings.")
H.clone_rich(p97, T.PROTO_INDEP, p97)

# ── VI results ─────────────────────────────────────────────────────────────────────────────────────────────
H.set_rich(P("Results are organised as follows:"), T.OVERVIEW)
# H: GPTLens on the external benchmark
H.clone_rich(tpl_body, T.H_GPTLENS, P("On the external benchmark the coordinator matched the base framework"))
t18 = [t for t in tables if t.rows[0].cells[0].text.strip() == "Method" and "Safe flagged" in
       " ".join(c.text for c in t.rows[0].cells)][0]
ta_row = [i for i, r in enumerate(t18.rows) if r.cells[0].text.strip() == "TA mode (n = 3)"][0]
H.add_table_rows(t18._tbl, [T.TABLE18_GPTLENS_ROW], template_row=ta_row, before=ta_row)
H.set_text(P("Precision to safe flagged refer to the run with embeddings."), T.TABLE18_NOTE)
H.replace_in_para(P("Fig. 8a breaks the detection rate down by vulnerability type."),
                  "Adding safe contracts to training is the obvious fix.",
                  "Adding safe contracts to training is the obvious fix. On mature library code the picture is "
                  "better: the coordinator flagged a third of the 50 safe OpenZeppelin contracts (Section VI-J).")

# new subsections J-M before the discussion
disc = P("J. Discussion")
anchor = disc.getprevious()
last = section(anchor, T.J_HEAD, T.J_PARAS)
last = table_block(last, "Table XX.", T.TABLE20_TITLE, *TB.table20(), note=T.TABLE20_NOTE,
                   widths=[2000, 1200, 1200, 700, 640, 600, 640, 720, 1260, 1407])
last = section(last, T.K_HEAD, [T.K_P1, T.K_P2, T.K_P3_TEMPLATE.format(**TB.k_numbers())])
last = table_block(last, "Table XXI.", T.TABLE21_TITLE, *TB.table21(), note=T.TABLE21_NOTE)
last = section(last, T.L_HEAD, [T.L_P1, T.L_P2, T.L_P3], lead=True)
last = table_block(last, "Table XXII.", T.TABLE22_TITLE, *TB.table22(), note=T.TABLE22_NOTE,
                   widths=[1500, 1150, 1050, 1050, 1050, 1050, 1050, 1050, 1367])
last = H.clone_rich(tpl_body, T.L_P4, last)
last = table_block(last, "Table XXIII.", T.TABLE23_TITLE, *TB.table23())
last = H.clone_rich(tpl_body, T.L_P5, last)
last = table_block(last, "Table XXIV.", T.TABLE24_TITLE, *TB.table24(), note=T.TABLE24_NOTE)
last = H.clone_rich(tpl_body, T.L_P6, last)
last = section(last, T.M_HEAD, T.M_PARAS[:2], lead=True)
last = table_block(last, "Table XXV.", T.TABLE25_TITLE, *T.table25(), note=T.TABLE25_NOTE,
                   widths=[2300, 1150, 1150, 2000, 1267, 1250, 1250])
for ptxt in T.M_PARAS[2:]:
    last = H.clone_rich(tpl_body, ptxt, last)
H.set_text(disc, "N. Discussion")

# discussion
H.set_rich(P("Interpretation. A few findings held in every setting."), T.DISC_INTERP, keep_lead=True)
H.set_rich(P("Is reinforcement learning needed?"), T.DISC_RL, keep_lead=True)
H.set_rich(P("Practical significance."), T.DISC_PRACTICAL, keep_lead=True)
H.set_rich(P("Threats to validity."), T.DISC_THREATS, keep_lead=True)

# conclusions
H.set_rich(P("RO3. Under project-grouped cross-validation"), T.CONC_RO3)
H.set_rich(P("When does adaptive coordination help?"), T.CONC_WHEN, keep_lead=True)
H.set_rich(P("Do the savings carry over to deployment?"), T.CONC_DEPLOY, keep_lead=True)
H.set_rich(P("What would production use require?"), T.CONC_PROD, keep_lead=True)
H.set_rich(P("Next steps include"), T.CONC_NEXT)

H.replace_in_para(P("Code and data availability."), T.CODE_OLD, T.CODE_NEW)

# references
last_ref = P("[72]")
for r in T.REFS:                                      # same label spacing as [72]: two no-break spaces
    last_ref = H.clone_para(last_ref, re.sub(r"^(\[\d+\])\s+", lambda m: m.group(1) + "  ", r), last_ref)

d.core_properties.author = d.core_properties.last_modified_by = ""
d.save(out)
print("saved", out)
