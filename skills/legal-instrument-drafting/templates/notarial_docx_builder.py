# -*- coding: utf-8 -*-
"""Notarial-document builder skeleton (python-docx).

Copy next to the document you are drafting and edit BLOCKS. The whole document is
one readable literal, so it diffs cleanly and re-emits in place.

What this skeleton encodes:
  - The delta from the source instrument is exactly the fields that must change:
    parties, object, grant verb, date. Paste the source's own wording for every
    other clause -- do not write tidier ones of your own.
  - NO restrictive "без права ..." paragraph. The grant verb bounds the scope; a
    positive grant already excludes everything it does not name.
  - Names in the form the source document writes them (Cyrillic if that is what
    the source uses -- no parenthetical Latin transliteration, even when an ID's
    MRZ line offers one).
  - BLANK marks every value the packet does not evidence. List each one in the
    checklist file beside this script.

Emit: .docx (for the notary) + .txt twin (for diffing), then verify by reading the
.docx back with read_file -- it extracts automatically, so check the block count
and that the last block is the certification/signature block.
"""
import os
import datetime as dt
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
BLANK = "_" * 46          # every unevidenced value; list them in the checklist file

# ----------------------------------------------------------------- date in words
# Generate it, never hand-type it. Ordinal day (genitive) + genitive month +
# ordinal-genitive year: 11.09.2026 -> 'одиннадцатого сентября две тысячи
# двадцать шестого года'. Repeat the same string in the certification block,
# capitalised there because it opens the line.
_MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня",
           "июля", "августа", "сентября", "октября", "ноября", "декабря"]
_ORD = {1: "первого", 2: "второго", 3: "третьего", 4: "четвёртого", 5: "пятого",
        6: "шестого", 7: "седьмого", 8: "восьмого", 9: "девятого", 10: "десятого",
        11: "одиннадцатого", 12: "двенадцатого", 13: "тринадцатого",
        14: "четырнадцатого", 15: "пятнадцатого", 16: "шестнадцатого",
        17: "семнадцатого", 18: "восемнадцатого", 19: "девятнадцатого",
        20: "двадцатого", 21: "двадцать первого", 22: "двадцать второго",
        23: "двадцать третьего", 24: "двадцать четвёртого", 25: "двадцать пятого",
        26: "двадцать шестого", 27: "двадцать седьмого", 28: "двадцать восьмого",
        29: "двадцать девятого", 30: "тридцатого", 31: "тридцать первого"}
_TENS = {2: "двадцать", 3: "тридцать", 4: "сорок", 5: "пятьдесят",
         6: "шестьдесят", 7: "семьдесят", 8: "восемьдесят", 9: "девяносто"}
_TENS_ORD = {2: "двадцатого", 3: "тридцатого", 4: "сорокового",
             5: "пятидесятого", 6: "шестидесятого", 7: "семидесятого",
             8: "восьмидесятого", 9: "девяностого"}


def year_words(y):
    th, rest = divmod(y, 1000)
    head = {1: "одна тысяча", 2: "две тысячи", 3: "три тысячи"}.get(th, "")
    if rest == 0:
        return (head + "ного").strip()
    t, u = divmod(rest, 10)
    if u == 0:
        tail = _TENS_ORD[t] if t else ""
    elif t == 0:
        tail = _ORD[u]
    else:
        tail = _TENS[t] + " " + _ORD[u]
    return (head + " " + tail).strip()


def date_words(d=None):
    d = d or dt.date.today()
    return "%s %s %s" % (_ORD[d.day], _MONTHS[d.month - 1], year_words(d.year))


# kind: title | p (indented para) | plain (no indent) | lead (bold lead-in + rest)
BLOCKS = [
    ("title", "ДОВЕРЕННОСТЬ"),
    # leave the date blank unless asked for today's; date_words() gives the wording
    ("plain", "Город " + BLANK[:20] + ", " + BLANK[:40] + " года."),
    ("p", "Я, <ФИО доверителя, поля документа ВЕРБАТИМ: ДР, место рождения, "
          "гражданство, пол, документ, номер, кем и когда выдан, адрес регистрации>, "
          "настоящей доверенностью уполномочиваю"),
    ("p", "<ФИО поверенного в винительном падеже, те же поля, в конце "
          "'зарегистрированную по месту жительства по адресу: ...' >"),
    # operative part: change ONLY the grant verb of the source's own sentence,
    # then keep the source's 'для чего предоставляю право ...' continuation
    ("p", "<grant verb, e.g. 'поставить на государственный кадастровый учет и "
          "зарегистрировать право собственности на принадлежащую мне КВАРТИРУ, "
          "находящуюся по адресу: <адрес в формате источника>', "
          "для чего предоставляю право ...'>"),
    # powers: quote the source instrument's own paragraphs, bold lead-in intact
    ("lead", "с правом поставить",
     " <вставить пункт источника дословно>"),
    ("lead", "с правом представления и получения",
     " <вставить пункт источника дословно>"),
    ("p", "<вставить закрывающее поручение источника: 'подписывать, подавать от "
          "моего имени необходимые согласия, заявления, запросы, ходатайства ... "
          "расписываться за меня и совершать все действия, связанные с выполнением "
          "этих поручений.'>"),
    # boilerplate: the source's own closing block, its own words. No added clauses.
    ("p", "<boilerplate verbatim: не указание органа/наименование; действует при "
          "изменении адреса и замене паспорта; срок и запрет передоверия; "
          "ст. 185-189 ГК РФ разъяснены; заверение о банкротстве; прочитано лично "
          "и зачитано вслух>"),
    # only the grantor signs a доверенность
    ("plain", "доверитель  " + BLANK[:24] + "  /<фамилия>/"),
    ("plain", "Российская Федерация"),
    ("plain", "Город " + BLANK[:20] + ", <регион>"),
    ("plain", "<та же дата прописью>"),
    ("p", "Настоящая доверенность удостоверена мной, <ФИО нотариуса>, нотариусом "
          "нотариального округа <...>. Содержание доверенности соответствует "
          "волеизъявлению заявителя. Доверенность подписана в моем присутствии. "
          "Личность заявителя установлена, дееспособность проверена."),
    ("p", "Зарегистрировано в реестре: № " + BLANK[:20] + "."),
    ("p", "Уплачено за совершение нотариального действия: "
          + BLANK[:14] + " руб. " + BLANK[:8] + " коп."),
    ("plain", "Нотариус  " + BLANK[:24] + "  /____________________/"),
]

STYLE = dict(
    font="Times New Roman", size=Pt(12), line_spacing=1.15,
    space_after=Pt(6), first_line_indent=Cm(1.25),
    margins=dict(top=Cm(2), bottom=Cm(2), left=Cm(2.5), right=Cm(1.5)),
)


def _text(block):
    return block[1] + block[2] if block[0] == "lead" else block[1]


def build(out_stem, blocks=BLOCKS):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = STYLE["font"]
    st.font.size = STYLE["size"]
    st.paragraph_format.space_after = STYLE["space_after"]
    st.paragraph_format.line_spacing = STYLE["line_spacing"]
    for s in doc.sections:
        s.top_margin = STYLE["margins"]["top"]
        s.bottom_margin = STYLE["margins"]["bottom"]
        s.left_margin = STYLE["margins"]["left"]
        s.right_margin = STYLE["margins"]["right"]

    for block in blocks:
        kind = block[0]
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if kind == "title":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(block[1])
            r.bold = True
            r.font.size = Pt(14)
        elif kind == "lead":
            # the source's shape: flowing paragraph opening on a bold lead-in
            p.add_run(block[1]).bold = True
            p.add_run(block[2])
            p.paragraph_format.first_line_indent = STYLE["first_line_indent"]
        elif kind == "plain":
            p.add_run(block[1])
        else:
            p.add_run(block[1])
            p.paragraph_format.first_line_indent = STYLE["first_line_indent"]

    docx_path = out_stem + ".docx"
    doc.save(docx_path)
    txt_path = out_stem + ".txt"
    with open(txt_path, "w", encoding="utf-8") as fh:
        for b in blocks:
            fh.write(_text(b) + "\n\n")
    print("WROTE:", docx_path)
    print("WROTE:", txt_path)
    print("blocks:", len(blocks), "| words:", sum(len(_text(b).split()) for b in blocks))


if __name__ == "__main__":
    print("today in words:", date_words())
    build(os.path.join(HERE, "<output_stem>"))
