"""References section (APA 7), from paper/refs.py."""

from docx.shared import Inches
from refs import R, apa


def references(P):
    P.heading("References")
    for r in sorted(R, key=lambda r: (r["a"][0][0].lower().replace("İ", "i"), r["y"])):
        p = P.para(apa(r), align="justify", space_after=4, indent=0.3)
        p.paragraph_format.first_line_indent = -Inches(0.3)
