"""Derive report/template_sonuc_raporu.docx from report/template_2209a.docx (Phase 15).

The course requires the "TÜBİTAK 2209-A Sonuç Raporu Formatı". This script keeps every part of
the original template (numbering, settings, footnotes, …) and changes only what the layout needs,
always in the styles, never by direct formatting in the report body:

* fonts: Times New Roman everywhere (document defaults, every style that named Aptos, the theme's
  major/minor Latin fonts, so heading styles that use theme fonts resolve to Times New Roman);
* body (``Normal``): 11 pt, line spacing 1.15, justified, 6 pt after, widow/orphan control;
* headings: ``Balk1`` 12 pt bold, ``Balk2`` 11 pt bold, both kept with the next paragraph;
* captions (``SmallNote``) 9 pt, left-aligned; new paragraph styles ``TabloMetni`` /
  ``TabloBaslik`` / ``TabloMetniSon`` (9 pt table cells, header bold, last row kept with the
  caption),
  ``SekilParagraf`` (centred picture kept with its caption),
  ``AraBaslik`` (a bold lead-in line kept with the next paragraph), ``Kaynakca`` (hanging indent),
  ``Kapak``, ``KapakBaslik``, ``KapakBosluk`` (cover page);
* page: A4, 2.5 cm margins on all sides; two sections. The cover section (its ``<w:sectPr>``
  sits in a marker paragraph of the template body) has an empty footer; the main section has the
  footer "Doğal Dil İşleme Dersi Projesi" left and the page number right (``AltBilgi`` style with
  one right tab at the text width) and restarts page numbering at 1. No header text.

The output is deterministic (fixed zip timestamps), so tests can check that the committed
template equals a fresh build. Standard library only.

Run: ``python -m report.make_template``.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / "report" / "template_2209a.docx"
TARGET = REPO / "report" / "template_sonuc_raporu.docx"

FONT = "Times New Roman"
FOOTER_TEXT = "Doğal Dil İşleme Dersi Projesi"
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)

# A4 portrait, 2.5 cm margins (1 cm = 567 twips; 2.5 cm = 1417.5, rounded up to 1418).
PAGE_W, PAGE_H, MARGIN = 11906, 16838, 1418
TEXT_WIDTH_TWIPS = PAGE_W - 2 * MARGIN  # 9070
TEXT_HEIGHT_TWIPS = PAGE_H - 2 * MARGIN  # 14002
HEADER_FOOTER_DIST = 709  # 1.25 cm

FONTS_XML = f'<w:rFonts w:ascii="{FONT}" w:eastAsia="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}"/>'

W_HDR_NS = (
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
)


def _rpr(size_half_pt: int, bold: bool = False) -> str:
    b = "<w:b/><w:bCs/>" if bold else ""
    return (
        f'<w:rPr>{FONTS_XML}{b}<w:color w:val="auto"/>'
        f'<w:sz w:val="{size_half_pt}"/><w:szCs w:val="{size_half_pt}"/></w:rPr>'
    )


def _pstyle(sid: str, name: str, ppr: str, rpr: str, based_on: str = "Normal",
            nxt: str | None = None, extra: str = "") -> str:  # fmt: skip
    nx = f'<w:next w:val="{nxt}"/>' if nxt else ""
    return (
        f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{name}"/>'
        f'<w:basedOn w:val="{based_on}"/>{nx}{extra}<w:qFormat/><w:pPr>{ppr}</w:pPr>{rpr}</w:style>'
    )


def _replace_style(styles: str, sid: str, new: str) -> str:
    pat = re.compile(rf'<w:style [^>]*w:styleId="{sid}".*?</w:style>', re.S)
    out, n = pat.subn(lambda _: new, styles)
    if n != 1:
        raise ValueError(f"style {sid} found {n} times")
    return out


def build_styles(styles: str) -> str:
    """Times New Roman layout styles (see the module docstring)."""
    styles = re.sub(
        r"<w:docDefaults>.*?</w:docDefaults>",
        "<w:docDefaults><w:rPrDefault><w:rPr>"
        f'{FONTS_XML}<w:sz w:val="22"/><w:szCs w:val="22"/>'
        '<w:lang w:val="tr-TR" w:eastAsia="en-US" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>'
        '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/>'
        "</w:pPr></w:pPrDefault></w:docDefaults>",
        styles,
        count=1,
        flags=re.S,
    )
    styles = styles.replace('w:ascii="Aptos" w:hAnsi="Aptos"', f'w:ascii="{FONT}" w:hAnsi="{FONT}"')
    body_ppr = '<w:widowControl/><w:spacing w:after="120" w:line="276" w:lineRule="auto"/>'
    styles = _replace_style(
        styles,
        "Normal",
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'
        f'<w:qFormat/><w:pPr>{body_ppr}<w:jc w:val="both"/></w:pPr>{_rpr(22)}</w:style>',
    )
    for sid, name, level, size, before in (
        ("Balk1", "heading 1", 0, 24, 240),
        ("Balk2", "heading 2", 1, 22, 180),
    ):
        styles = _replace_style(
            styles,
            sid,
            f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/>'
            f'<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:link w:val="{sid}Char"/>'
            '<w:uiPriority w:val="9"/><w:qFormat/><w:pPr><w:keepNext/><w:keepLines/>'
            f'<w:spacing w:before="{before}" w:after="120"/><w:jc w:val="left"/>'
            f'<w:outlineLvl w:val="{level}"/></w:pPr>{_rpr(size, bold=True)}</w:style>',
        )
        styles = re.sub(
            rf'(<w:style [^>]*w:styleId="{sid}Char".*?)<w:rPr>.*?</w:rPr>',
            lambda m, size=size: m.group(1) + _rpr(size, bold=True),
            styles,
            count=1,
            flags=re.S,
        )
    styles = _replace_style(
        styles,
        "SmallNote",
        _pstyle(
            "SmallNote",
            "Small Note",
            '<w:keepLines/><w:spacing w:before="60" w:after="160" w:line="240" w:lineRule="auto"/>'
            '<w:jc w:val="left"/>',  # left: long file paths would stretch a justified line
            _rpr(18),
        ),
    )
    styles = _replace_style(
        styles,
        "AltBilgi",
        '<w:style w:type="paragraph" w:styleId="AltBilgi"><w:name w:val="footer"/>'
        '<w:basedOn w:val="Normal"/><w:link w:val="AltBilgiChar"/><w:uiPriority w:val="99"/>'
        f'<w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="right" w:pos="{TEXT_WIDTH_TWIPS}"/>'
        '</w:tabs><w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/>'
        f"</w:pPr>{_rpr(18)}</w:style>",
    )
    tight = '<w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>'
    new_styles = [
        _pstyle("TabloMetni", "Tablo Metni", f'{tight}<w:jc w:val="left"/>', _rpr(18)),
        _pstyle("TabloBaslik", "Tablo Başlık Satırı", "", _rpr(18, bold=True), "TabloMetni"),
        # last table row: kept with the caption that follows the table
        _pstyle("TabloMetniSon", "Tablo Son Satır", "<w:keepNext/>", "<w:rPr/>", "TabloMetni"),
        _pstyle(
            "SekilParagraf",
            "Şekil Paragrafı",
            '<w:keepNext/><w:keepLines/><w:spacing w:before="120" w:after="60" w:line="240" '
            'w:lineRule="auto"/><w:jc w:val="center"/>',
            "<w:rPr/>",
        ),
        _pstyle("AraBaslik", "Ara Başlık", "<w:keepNext/><w:keepLines/>", _rpr(22, bold=True)),
        _pstyle(
            "Kaynakca",
            "Kaynakça",
            '<w:ind w:left="312" w:hanging="312"/><w:jc w:val="left"/>',
            "<w:rPr/>",
        ),  # fmt: skip
        _pstyle("Kapak", "Kapak", '<w:spacing w:after="120"/><w:jc w:val="center"/>', _rpr(24)),
        _pstyle(
            "KapakBaslik", "Kapak Başlık", '<w:spacing w:after="240"/>', _rpr(28, True), "Kapak"
        ),
        _pstyle("KapakBosluk", "Kapak Boşluk", '<w:spacing w:after="960"/>', "<w:rPr/>", "Kapak"),
    ]
    for sid in ("TabloMetni", "TabloBaslik", "SekilParagraf", "AraBaslik", "Kaynakca", "Kapak"):
        if f'w:styleId="{sid}"' in styles:
            raise ValueError(f"style {sid} already exists in the template")
    return styles.replace("</w:styles>", "".join(new_styles) + "</w:styles>")


def build_theme(theme: str) -> str:
    out, n = re.subn(r'<a:latin typeface="[^"]*"', f'<a:latin typeface="{FONT}"', theme)
    if n < 2:
        raise ValueError("theme major/minor Latin fonts not found")
    return out


def sect_pr(footer_rid: str, header_rid: str, cover: bool) -> str:
    """Section properties: A4, 2.5 cm margins; the cover is centred vertically, the main section
    starts on a new page with page number 1."""
    extra = '<w:vAlign w:val="center"/>' if cover else ""
    start = "" if cover else '<w:pgNumType w:start="1"/>'
    kind = "" if cover else '<w:type w:val="nextPage"/>'
    return (
        f'<w:sectPr><w:headerReference w:type="default" r:id="{header_rid}"/>'
        f'<w:footerReference w:type="default" r:id="{footer_rid}"/>{kind}'
        f'<w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/>'
        f'<w:pgMar w:top="{MARGIN}" w:right="{MARGIN}" w:bottom="{MARGIN}" w:left="{MARGIN}" '
        f'w:header="{HEADER_FOOTER_DIST}" w:footer="{HEADER_FOOTER_DIST}" w:gutter="0"/>'
        f'{start}<w:cols w:space="720"/>{extra}<w:docGrid w:linePitch="360"/></w:sectPr>'
    )


COVER_SECT = sect_pr("rIdFooterCover", "rId10", cover=True)
MAIN_SECT = sect_pr("rId11", "rId10", cover=False)


def build_document(document: str) -> str:
    """Template body: a cover marker paragraph holding the cover section, then the main section."""
    head = document[: document.index("<w:body>")]
    return (
        f"{head}<w:body>"
        f'<w:p><w:pPr><w:pStyle w:val="Kapak"/>{COVER_SECT}</w:pPr>'
        "<w:r><w:t>[Kapak]</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>[Rapor metni]</w:t></w:r></w:p>"
        f"{MAIN_SECT}</w:body></w:document>"
    )


def footer_xml(with_text: bool) -> str:
    if not with_text:
        body = '<w:p><w:pPr><w:pStyle w:val="AltBilgi"/></w:pPr></w:p>'
    else:
        body = (
            '<w:p><w:pPr><w:pStyle w:val="AltBilgi"/></w:pPr>'
            f'<w:r><w:t xml:space="preserve">{FOOTER_TEXT}</w:t></w:r><w:r><w:tab/></w:r>'
            '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>'
        )
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    return f"{head}<w:ftr {W_HDR_NS}>{body}</w:ftr>"


def header_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:hdr {W_HDR_NS}><w:p><w:pPr><w:pStyle w:val="stBilgi"/></w:pPr></w:p></w:hdr>'
    )


def build_template(source: Path = SOURCE, target: Path = TARGET) -> Path:
    with zipfile.ZipFile(source) as z:
        names = z.namelist()
        parts = {n: z.read(n) for n in names}

    def text(n: str) -> str:
        return parts[n].decode("utf-8")

    parts["word/styles.xml"] = build_styles(text("word/styles.xml")).encode("utf-8")
    parts["word/theme/theme1.xml"] = build_theme(text("word/theme/theme1.xml")).encode("utf-8")
    parts["word/document.xml"] = build_document(text("word/document.xml")).encode("utf-8")
    parts["word/header1.xml"] = header_xml().encode("utf-8")
    parts["word/footer1.xml"] = footer_xml(True).encode("utf-8")
    parts["word/footer2.xml"] = footer_xml(False).encode("utf-8")
    rels = text("word/_rels/document.xml.rels")
    if 'Id="rId10"' not in rels or 'Id="rId11"' not in rels:
        raise ValueError("header/footer relationships rId10/rId11 not found")
    parts["word/_rels/document.xml.rels"] = rels.replace(
        "</Relationships>",
        '<Relationship Id="rIdFooterCover" Type="http://schemas.openxmlformats.org/'
        'officeDocument/2006/relationships/footer" Target="footer2.xml"/></Relationships>',
    ).encode("utf-8")
    ct = text("[Content_Types].xml")
    parts["[Content_Types].xml"] = ct.replace(
        "</Types>",
        '<Override PartName="/word/footer2.xml" ContentType="application/'
        'vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>',
    ).encode("utf-8")
    order = names + [n for n in parts if n not in names]
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zout:
        for n in order:
            zi = zipfile.ZipInfo(n, FIXED_ZIP_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, parts[n])
    return target


def main() -> int:
    out = build_template()
    print(f"wrote {out.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
