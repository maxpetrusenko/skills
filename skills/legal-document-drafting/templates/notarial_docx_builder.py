# -*- coding: utf-8 -*-
"""Build a notary-form .docx (+ a plain-text twin) from a block list.

Copy this next to the source documents, replace BLOCKS, run it. A revision is one edited block
plus a re-run -- never hand-edit the .docx and never re-lay-out by hand.

Block kinds:
  ("title", text)                centred, bold, 14 pt      -- the instrument's name
  ("p", text)                    body paragraph, first-line indent -- most clauses
  ("lead", bold_part, rest)      paragraph whose clause opener is bold, as the source bolds it
  ("plain", text)                no indent: sign-off lines, address of the notarial act

Requirements: python-docx (import docx) -- present in the default Hermes python env.
"""
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_STEM = "DocType_Party_Purpose"        # rename per document

BLANK = "_" * 46                          # the only placeholder used in the body; list every one
                                          # of these in the fill-in checklist you ship alongside

BLOCKS = [
    ("title", "ДОВЕРЕННОСТЬ"),
    ("plain", "Город ____________________, «____» ____________________ 20____ года."),
    ("p", "Я, гр. ... , настоящей доверенностью уполномочиваю"),
    ("p", "гр. ... ,"),
    ("p", "<the grant verb + object + address, copied from the source and narrowed to the task>,"),
    ("lead", "с правом представления и получения", " всех необходимых документов ...;"),
    ("lead", "с правом поставить", " указанную недвижимость на кадастровый учет ... ,"),
    ("p", "<standard closing block, verbatim from the source>"),
    ("plain", "доверитель  ________________________________  /________________/"),
    ("plain", "Нотариус  ________________________________  /____________________/"),
]

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(12)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for s in doc.sections:
    s.top_margin = Cm(2); s.bottom_margin = Cm(2)
    s.left_margin = Cm(2.5); s.right_margin = Cm(1.5)

for block in BLOCKS:
    kind = block[0]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if kind == "title":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(block[1]); r.bold = True; r.font.size = Pt(14)
    elif kind == "lead":
        p.add_run(block[1]).bold = True          # bold clause opener, then the rest normal
        p.add_run(block[2])
        p.paragraph_format.first_line_indent = Cm(1.25)
    elif kind == "plain":
        p.add_run(block[1])
    else:
        p.add_run(block[1])
        p.paragraph_format.first_line_indent = Cm(1.25)

docx_path = os.path.join(HERE, OUT_STEM + ".docx")
doc.save(docx_path)

# plain-text twin: readable in a terminal, diffable against the source OCR
txt_path = os.path.join(HERE, OUT_STEM + ".txt")
with open(txt_path, "w", encoding="utf-8") as fh:
    for b in BLOCKS:
        fh.write((b[1] + b[2] if b[0] == "lead" else b[1]) + "\n\n")

print("WROTE:", docx_path)
print("WROTE:", txt_path)

# --- verify: prove a requested removal actually landed ----------------------------
full = " ".join((b[1] + b[2]) if b[0] == "lead" else b[1] for b in BLOCKS).lower()
for banned in ("продаж", "дарени", "мены", "задатка", "отчуждени", "без права"):
    print(("FOUND  " if banned in full else "absent "), banned)
