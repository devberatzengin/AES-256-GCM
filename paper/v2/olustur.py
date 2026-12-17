# -*- coding: utf-8 -*-
"""Makale v2'yi eski Makale.docx şablonunun stilleriyle üretir: python paper/v2/olustur.py
Çıktı: paper/v2/Makale_v2.docx (eski paper/Makale.docx değiştirilmez)."""
import copy
import os
import re
import sys
from xml.sax.saxutils import escape

import docx
from docx.oxml import parse_xml
from docx.shared import Cm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import icerik as I  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(HERE), "Makale.docx")
OUT = os.path.join(HERE, "Makale_v2.docx")
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"')

# ------------------------------------------------------------------ atıf numaraları
ORDER = []


def _cite_keys(text):
    for grp in re.findall(r"\[@([^\]]+)\]", text):
        for k in grp.split(";"):
            k = k.strip().lstrip("@")
            if k not in I.REFS:
                raise KeyError(f"kaynak yok: {k}")
            if k not in ORDER:
                ORDER.append(k)


for item in I.BODY:
    if item[0] in ("p", "h1", "h2", "h3"):
        _cite_keys(item[1])
    elif item[0] == "tab":
        for row in item[3]:
            for cell in row:
                _cite_keys(cell)
unused = [k for k in I.REFS if k not in ORDER]
if unused:
    raise SystemExit(f"metinde atıf yapılmayan kaynaklar: {unused}")


def cite(text):
    def r(mo):
        nums = sorted(ORDER.index(k.strip().lstrip("@")) + 1 for k in mo.group(1).split(";"))
        return "[" + ", ".join(map(str, nums)) + "]"
    return re.sub(r"\[@([^\]]+)\]", r, text)


# ------------------------------------------------------------------ satır içi biçim
TOK = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~)")


def runs(text, base="", ):
    text = cite(text)
    out = []
    for part in TOK.split(text):
        if not part:
            continue
        rpr = base
        if part.startswith("**"):
            part, rpr = part[2:-2], base + "<w:b/>"
        elif part.startswith("*"):
            part, rpr = part[1:-1], base + "<w:i/>"
        elif part.startswith("^"):
            part, rpr = part[1:-1], base + '<w:vertAlign w:val="superscript"/>'
        elif part.startswith("~"):
            part, rpr = part[1:-1], base + '<w:vertAlign w:val="subscript"/>'
        out.append(f'<w:r>{"<w:rPr>" + _order_rpr(rpr) + "</w:rPr>" if rpr else ""}'
                   f'<w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
    return "".join(out)


def _order_rpr(rpr):
    # şema sırası: rFonts, b, i, sz, vertAlign
    order = ["<w:rFonts", "<w:b/>", "<w:i/>", "<w:sz ", "<w:vertAlign"]
    parts = re.findall(r"<w:[^>]+/>", rpr)
    return "".join(sorted(parts, key=lambda p: next((i for i, o in enumerate(order) if p.startswith(o)), 9)))


def P(ppr, body):
    return parse_xml(f"<w:p {NS}><w:pPr>{ppr}</w:pPr>{body}</w:p>")


BODY_PPR = '<w:spacing w:after="120" w:line="276" w:lineRule="auto"/><w:ind w:firstLine="425"/><w:jc w:val="both"/>'

# ------------------------------------------------------------------ OMML
def mr(t, sty=None):
    s = f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>' if sty else ""
    return (f'<m:r>{s}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
            f'<m:t xml:space="preserve">{escape(t)}</m:t></m:r>')


def frac(n, d): return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
def sub(b, s): return f"<m:sSub><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>"
def dl(e, beg="(", end=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{beg}"/><m:endChr m:val="{end}"/></m:dPr><m:e>{e}</m:e></m:d>'
def nsum(lo, hi, e):
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
            f"<m:sub>{lo}</m:sub><m:sup>{hi}</m:sup><m:e>{e}</m:e></m:nary>")
def under(op, lim, e):
    return (f'<m:func><m:fName><m:limLow><m:e>{mr(op, "p")}</m:e><m:lim>{lim}</m:lim></m:limLow></m:fName>'
            f"<m:e>{e}</m:e></m:func>")
def fn(name, e): return f"<m:func><m:fName>{mr(name, 'p')}</m:fName><m:e>{e}</m:e></m:func>"


EQS = {
    "unicity": mr("U=") + frac(mr("H") + dl(mr("K")), mr("D")),
    "redundancy": mr("D=") + "<m:func><m:fName>" + sub(mr("log", "p"), mr("2")) + "</m:fName><m:e>" +
                  dl(mr("A"), "|", "|") + "</m:e></m:func>" + mr("−") + sub(mr("H"), mr("L")),
    "kn": sub(mr("P"), mr("N")) + dl(mr("w|h")) + mr("=") +
          frac(fn("max", dl(mr("c") + dl(mr("hw")) + mr("−") + sub(mr("D"), mr("N")) + mr(", 0"))), mr("c") + dl(mr("h•"))) +
          mr("+") + frac(sub(mr("D"), mr("N")) + mr("·") + sub(mr("N"), mr("1+")) + dl(mr("h•")), mr("c") + dl(mr("h•"))) +
          mr("·") + sub(mr("P"), mr("N−1")) + dl(mr("w|h′")),
    "score": mr("S") + dl(mr("x")) + mr("=") + frac(mr("1"), mr("N")) +
             nsum(mr("i=1"), mr("N"), fn("log", mr("P") + dl(sub(mr("x"), mr("i")) + mr(" | ") + sub(mr("x"), mr("i−4")) +
                                                          mr("…") + sub(mr("x"), mr("i−1"))))) +
             mr("+λ·Cov") + dl(mr("x")) + mr("+μ·M") + dl(mr("x")),
    "select": sub(mr("t"), mr("*")) + mr("=") +
              under("arg max", mr("t"), dl(mr("S") + dl(sub(mr("p"), mr("t"))) + mr("−") +
                                            frac(sub(mr("b"), mr("t")) + mr("·ln 2"), mr("N")), "[", "]")),
    "consistency": mr("T") + dl(mr("r")) + mr("=") + under("max", mr("K"), frac(mr("1"), mr("N")) +
                   nsum(mr("i=1"), mr("N"), mr("1") + dl(mr("D") + sub(dl(mr("c, K")), mr("i")) + mr("=") + sub(mr("r"), mr("i")), "[", "]"))),
    "accept": mr("kabul ⟺ T") + dl(mr("r")) + mr("≥τ  ∧  S") + dl(mr("D") + dl(mr("c, ") + '<m:acc><m:accPr><m:chr m:val="̂"/></m:accPr><m:e>' + mr("K") + "</m:e></m:acc>")) + mr("−S") +
              dl(sub(mr("p"), mr("0"))) + mr(">δ,   τ=0,70,  δ=0,04"),
}


def equation(name, num):
    return P('<w:tabs><w:tab w:val="center" w:pos="4535"/><w:tab w:val="right" w:pos="9071"/></w:tabs>'
             '<w:spacing w:before="80" w:after="160"/>',
             f"<w:r><w:tab/></w:r><m:oMath>{EQS[name]}</m:oMath><w:r><w:tab/><w:t>({num})</w:t></w:r>")


# ------------------------------------------------------------------ tablo
def table(header, rows, widths):
    def cell(text, w, hdr=False, first=False, last=False, bold=False):
        b = ""
        if hdr:
            b = ('<w:tcBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
                 '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>')
        elif last:
            b = '<w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tcBorders>'
        jc = "" if (first and not hdr) else '<w:jc w:val="center"/>'
        keep = "" if last else "<w:keepNext/>"
        base = '<w:sz w:val="20"/>' + ("<w:b/>" if (hdr or bold) else "")
        return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{b}<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr>{keep}<w:spacing w:before="30" w:after="30"/>{jc}</w:pPr>{runs(text, base)}</w:p></w:tc>')
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = ['<w:tr><w:trPr><w:tblHeader/><w:jc w:val="center"/></w:trPr>' +
           "".join(cell(h, w, hdr=True, first=i == 0) for i, (h, w) in enumerate(zip(header, widths))) + "</w:tr>"]
    for ri, row in enumerate(rows):
        last = ri == len(rows) - 1
        bold = row[0] in ("Toplam", "Bu çalışma")
        trs.append('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>' +
                   "".join(cell(c, w, first=i == 0, last=last, bold=bold) for i, (c, w) in enumerate(zip(row, widths))) +
                   "</w:tr>")
    return parse_xml(f'<w:tbl {NS}><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
                     f'<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" '
                     f'w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
                     f'<w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl>')


def caption(style, label, text):
    return P(f'<w:pStyle w:val="{style}"/><w:keepNext/><w:jc w:val="center"/>' if style == "TabloAd"
             else f'<w:pStyle w:val="{style}"/><w:jc w:val="center"/>',
             f'<w:r><w:rPr><w:b/></w:rPr><w:t>{label}</w:t></w:r>' + runs(" " + text))


# ------------------------------------------------------------------ belge
def main():
    d = docx.Document(TEMPLATE)
    body = d.element.body
    sect = body[-1]
    for el in list(body)[:-1]:
        body.remove(el)
    add = lambda el: sect.addprevious(el)  # noqa: E731

    add(P('<w:spacing w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="center"/>',
          runs(I.TITLE_TR, '<w:b/><w:sz w:val="28"/>')))
    authors = ["Mehmet BOZKURT", "Murat BAYRAK", "Berat ZENGİN", "Ebubekir Ömer YENİÇAĞ"]
    add(P('<w:spacing w:after="80" w:line="276" w:lineRule="auto"/><w:jc w:val="center"/>',
          runs(", ".join(a + "^1^" for a in authors))))
    add(P('<w:spacing w:after="280" w:line="276" w:lineRule="auto"/><w:jc w:val="center"/>',
          runs("^1^", '<w:sz w:val="18"/>') +
          runs("Manisa Celal Bayar Üniversitesi, Hasan Ferdi Turgutlu Teknoloji Fakültesi, Yazılım Mühendisliği "
               "Bölümü, Manisa, Türkiye", '<w:i/><w:sz w:val="18"/>')))

    def abstract(label, paras, kwlabel, kw, title=None):
        if title:
            add(P('<w:spacing w:before="240" w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="center"/>',
                  runs(title, '<w:b/><w:sz w:val="24"/>')))
        add(P('<w:keepNext/><w:spacing w:after="60" w:line="276" w:lineRule="auto"/>', runs(label, "<w:b/>")))
        for t in paras:
            add(P('<w:spacing w:after="80"/><w:jc w:val="both"/>', runs(t, '<w:sz w:val="20"/>')))
        add(P('<w:spacing w:after="200"/><w:jc w:val="both"/>',
              runs(kwlabel + " ", '<w:b/><w:sz w:val="20"/>') + runs(kw, '<w:sz w:val="20"/>')))

    abstract("Özet", I.OZET, "Anahtar Kelimeler:", I.KW_TR)
    abstract("Abstract", I.ABSTRACT, "Keywords:", I.KW_EN, title=I.TITLE_EN)

    tno = fno = 0
    first_h1 = True
    for item in I.BODY:
        kind = item[0]
        if kind == "h1":
            pb = "<w:pageBreakBefore/>" if first_h1 else ""
            first_h1 = False
            add(P(f'<w:pStyle w:val="Heading1"/>{pb}', runs(item[1])))
        elif kind == "h2":
            add(P('<w:pStyle w:val="Heading2"/>', runs(item[1])))
        elif kind == "h3":
            add(P('<w:pStyle w:val="Heading3"/>', runs(item[1])))
        elif kind == "p":
            add(P(BODY_PPR, runs(item[1])))
        elif kind == "eq":
            add(equation(item[1], item[2]))
        elif kind == "tab":
            tno += 1
            _, cap, header, rows, widths, note = item
            add(caption("TabloAd", f"Tablo {tno}.", cap))
            add(table(header, rows, widths))
            add(P('<w:spacing w:after="120"/>', ""))
        elif kind == "fig":
            fno += 1
            _, path, wcm, cap = item
            p = P('<w:keepNext/><w:spacing w:before="120"/><w:jc w:val="center"/>', "")
            add(p)
            para = docx.text.paragraph.Paragraph(p, d._body)
            para.add_run().add_picture(os.path.join(HERE, "sekil", path), width=Cm(wcm))
            add(caption("ekilAd", f"Şekil {fno}.", cap))

    for head, text in (("Teşekkür", I.ACK), ("Çıkar Çatışması", I.COI), ("Veri ve Kod Erişilebilirliği", I.DATA)):
        add(P('<w:pStyle w:val="Heading1"/>', runs(head)))
        add(P('<w:spacing w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="both"/>', runs(text)))

    add(P('<w:pStyle w:val="Heading1"/>', runs("Kaynaklar")))
    for i, k in enumerate(ORDER, 1):
        add(P('<w:tabs><w:tab w:val="left" w:pos="454"/></w:tabs><w:spacing w:after="40"/>'
              '<w:ind w:left="454" w:hanging="454"/><w:jc w:val="both"/>',
              runs(f"[{i}]", '<w:sz w:val="20"/>') + '<w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:tab/></w:r>' +
              runs(I.REFS[k], '<w:sz w:val="20"/>')))

    add(P('<w:pStyle w:val="Heading1"/><w:pageBreakBefore/>', runs("Ek. Düzeltme Döngüsünde Kullanılan İstem")))
    add(P('<w:spacing w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="both"/>', runs(I.APPENDIX_INTRO)))
    for line in I.APPENDIX_PROMPT:
        add(P('<w:ind w:left="340"/><w:spacing w:after="0"/>',
              runs(line if line else " ", '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/><w:sz w:val="18"/>')))

    d.core_properties.title = I.TITLE_TR
    d.save(OUT)
    print(OUT, "| kaynak:", len(ORDER), "| tablo:", tno, "| şekil:", fno)


if __name__ == "__main__":
    main()
