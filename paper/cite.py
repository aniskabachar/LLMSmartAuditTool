"""
paper/cite.py

Finds APA in-text citations ("(Luu et al., 2016; Feist et al., 2019)", "Durieux et al. (2020)",
table cells "Luu et al., 2016") and maps them to entries of refs.BY_KEY. Used to check that every
citation has a reference and every reference is cited, and by the IEEE builder to number them.
"""

from __future__ import annotations
import re
from refs import BY_KEY

NAME = r"[A-ZÀ-ɏİ][\w'\-À-ɏ]+(?: Group)?(?: et al\.| and [A-ZÀ-ɏ][\w'\-À-ɏ]+)?"
PART = rf"({NAME}), (\d{{4}})"
PAREN = re.compile(rf"\(((?:{NAME}), \d{{4}}(?:; (?:{NAME}), \d{{4}})*)\)")
NARR = re.compile(rf"({NAME}) \((\d{{4}})\)")
CELL = re.compile(rf"^{PART}$")


def surname(names: str) -> str:
    return re.split(r" et al\.| and ", names)[0]


def key_of(names, year):
    k = (surname(names), int(year))
    if k not in BY_KEY:
        raise KeyError(f"citation without reference: {names}, {year}")
    return k


def keys_in(text: str) -> list:
    out = []
    for m in PAREN.finditer(text):
        for n, y in re.findall(PART, m.group(1)):
            out.append(key_of(n, y))
    for m in NARR.finditer(text):
        out.append(key_of(m.group(1), m.group(2)))
    m = CELL.match(text.strip())
    if m:
        out.append(key_of(m.group(1), m.group(2)))
    return out


class Numberer:
    """IEEE numbering in order of first citation."""

    def __init__(self):
        self.num = {}

    def n(self, k):
        if k not in self.num:
            self.num[k] = len(self.num) + 1
        return self.num[k]

    def convert(self, text: str) -> str:
        def paren(m):
            nums = [self.n(key_of(n, y)) for n, y in re.findall(PART, m.group(1))]
            return ", ".join(f"[{x}]" for x in nums)
        text = PAREN.sub(paren, text)
        text = NARR.sub(lambda m: f"{m.group(1)} [{self.n(key_of(m.group(1), m.group(2)))}]", text)
        m = CELL.match(text.strip())
        if m:
            text = f"{m.group(1)} [{self.n(key_of(m.group(1), m.group(2)))}]"
        return text
