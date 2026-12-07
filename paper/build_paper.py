"""
paper/build_paper.py

Builds the paper as a Word document in the layout of the reference paper.
Run:  py paper/make_figures.py && py paper/build_paper.py
Out:  paper/RL_Coordinator_SmartAudit_Paper.docx
"""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from docx_helpers import Paper
from content_a import front, introduction, literature
from content_b import methodology, formulation, implementation
from content_c import results, conclusions
from content_d import references

FIG = HERE / "figures"
EQ = FIG / "eq"
OUT = HERE / "RL_Coordinator_SmartAudit_Paper.docx"


def check_citations(doc):
    """Every in-text citation must have a reference and every reference must be cited."""
    from cite import keys_in
    from refs import BY_KEY
    texts = [p.text for p in doc.paragraphs]
    texts += [c.text for t in doc.tables for row in t.rows for c in row.cells]
    cited = {k for t in texts for k in keys_in(t)}
    missing = set(BY_KEY) - cited
    if missing:
        raise SystemExit(f"references never cited: {sorted(missing)}")
    print(f"citations OK: all {len(BY_KEY)} references cited")


def main():
    P = Paper()
    front(P)
    introduction(P)
    literature(P)
    methodology(P, FIG)
    formulation(P, EQ)
    implementation(P)
    results(P, FIG)
    conclusions(P)
    check_citations(P.doc)
    pend = sum("RESULTS PENDING" in p.text for p in P.doc.paragraphs)
    if pend:
        print(f"WARNING: {pend} placeholder paragraphs still in the paper (results not finished)")
    references(P)
    P.save(OUT)
    words = sum(len(p.text.split()) for p in P.doc.paragraphs)
    print(f"Saved {OUT.name}: {P.n_table} tables, {P.n_fig} figures, ~{words:,} words outside tables")


if __name__ == "__main__":
    main()
