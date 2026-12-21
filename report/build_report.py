"""Build report/build/rapor.docx from report/rapor.md in the look of the Phase 15 template
(report/template_sonuc_raporu.docx).

Standard library only (zipfile + XML strings): the template's own parts (styles, numbering,
theme, settings, header, footers) are copied unchanged, and only ``word/document.xml`` is
generated. All layout comes from the template's styles (report/make_template.py, Phase 15:
Times New Roman, A4, 2.5 cm margins); the body carries no direct font, size or spacing:

=========================  =====================================================
Markdown                   Word (template style id)
=========================  =====================================================
``# text``                 ``Balk1`` (heading 1); ``{.center}`` at the end centers it
``## text``                ``Balk2`` (heading 2)
paragraph                  ``Normal``; ``**Lead.** text`` = bold lead-in
``**whole line bold**``    ``AraBaslik`` (kept with the next paragraph)
``text {.kapak}``          ``Kapak`` (cover line); ``{.kapakbaslik}`` = ``KapakBaslik``
``\\vspace``               ``KapakBosluk`` (empty cover spacer)
``\\sectionbreak``         end of the cover section (template's cover ``<w:sectPr>``)
``- item``                 ``ListeMaddemi`` (List Bullet)
pipe table                 ``TabloKlavuzu`` (Table Grid), full text width, fixed layout; cells
                           ``TabloBaslik`` (header row, repeated) / ``TabloMetni`` /
                           ``TabloMetniSon`` (last row, kept with the caption); rows never
                           split; header row kept with the next row; tables under half a
                           page kept on one page; empty trailing header cells merge into
                           the first
``Tablo n. …`` / ``Şekil   ``SmallNote`` (caption)
n. …`` paragraph
``![Şekil n. …](png)``     ``SekilParagraf`` picture at text width + ``SmallNote`` caption below
paragraphs under           ``Kaynakca`` (hanging indent), numbered "1. ", "2. ", … in list
``# KAYNAKLAR``            order
``\\newpage``              page break
``<!-- … -->``             dropped
=========================  =====================================================

``{{num:id}}`` is replaced by the registry value (report/numbers.yaml). By default the build
first runs every check of report/check_numbers.py and stops on a failure (``--no-verify`` skips
the registry re-derivation, never the unknown-id check). ``--pdf`` additionally asks Pages
(macOS) to export the docx to PDF; the team exports the final PDF itself.

Run: ``python -m report.build_report [--pdf] [--no-verify]``.
"""

from __future__ import annotations

import argparse
import re
import struct
import subprocess
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

from report.check_numbers import (
    REPO,
    load_references,
    load_registry,
    render_citations,
    render_refs,
    run_checks,
    strip_comments,
)
from report.make_template import TARGET as TEMPLATE
from report.make_template import TEXT_HEIGHT_TWIPS, TEXT_WIDTH_TWIPS

SOURCE = REPO / "report" / "rapor.md"
OUT_DIR = REPO / "report" / "build"

TWIP_EMU = 635
TEXT_WIDTH_EMU = TEXT_WIDTH_TWIPS * TWIP_EMU
MAX_FIGURE_HEIGHT_EMU = int(TEXT_HEIGHT_TWIPS * TWIP_EMU * 0.6)
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)
REFERENCES_HEADING = "KAYNAKLAR"

W_NS = (
    'xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
    'xmlns:o="urn:schemas-microsoft-com:office:office" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
    'xmlns:v="urn:schemas-microsoft-com:vml" '
    'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:w10="urn:schemas-microsoft-com:office:word" '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
    'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml" '
    'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
    'xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk" '
    'xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml" '
    'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
    'mc:Ignorable="w14 w15 wp14"'
)


# ---------------------------------------------------------------------------------------------
# Inline formatting
# ---------------------------------------------------------------------------------------------

INLINE_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))")


def runs(text: str) -> str:
    """Markdown inline text → ``<w:r>`` runs (bold, italic; code spans as plain text)."""
    out = []
    for part in INLINE_RE.split(text):
        if not part:
            continue
        b, i, t = False, False, part
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            b, t = True, part[2:-2]
        elif part.startswith("`") and part.endswith("`"):
            t = part[1:-1]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            i, t = True, part[1:-1]
        rpr = ("<w:b/>" if b else "") + ("<w:i/>" if i else "")
        rpr = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
        out.append(f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
    return "".join(out)


def para(text: str, style: str | None = None, center: bool = False) -> str:
    ps = f'<w:pStyle w:val="{style}"/>' if style else ""
    jc = '<w:jc w:val="center"/>' if center else ""
    ppr = f"<w:pPr>{ps}{jc}</w:pPr>" if ps or jc else ""
    return f"<w:p>{ppr}{runs(text)}</w:p>"


def empty_para(style: str, inner_ppr: str = "") -> str:
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{inner_ppr}</w:pPr></w:p>'


# ---------------------------------------------------------------------------------------------
# Tables and pictures
# ---------------------------------------------------------------------------------------------


def split_row(line: str) -> list[str]:
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def _visible(cell: str) -> str:
    return re.sub(r"\*\*|`", "", cell)


def column_widths(rows: list[list[str]], total: int = TEXT_WIDTH_TWIPS) -> list[int]:
    """Column widths (twips) summing to ``total``.

    Each column is at least as wide as its widest unbreakable token, measured with Times New
    Roman metrics at 9 pt (bold in the header row), so that no token ("MRR@10", "ΔRecall@10",
    "13.12.2026") is broken inside (a line may still wrap after a hyphen); a short body cell
    (at most 12 characters, e.g. "Faz 0") is kept on one line; header cells wrap at spaces.
    The minimum is capped at 35% of the width; the remaining width is shared in proportion to
    the longest cell text.
    """
    n = len(rows[0])
    minw = []
    for i in range(n):
        need = 0.0
        for ri, r in enumerate(rows):
            t = _visible(r[i]).replace("*", "")
            units = [t] if ri > 0 and len(t) <= 12 else unbreakable_units(t)
            for u in units:
                need = max(need, text_twips(u, bold=ri == 0))
        minw.append(min(0.35 * total, need / USABLE_FACTOR + CELL_MARGIN_TWIPS + 20))
    want = [max(3, min(60, max(len(_visible(r[i])) for r in rows))) for i in range(n)]
    fixed: dict[int, float] = {}
    while True:
        free = [i for i in range(n) if i not in fixed]
        room = total - sum(fixed.values())
        share = {i: room * want[i] / sum(want[j] for j in free) for i in free}
        low = [i for i in free if share[i] < minw[i]]
        if not low:
            break
        for i in low:
            fixed[i] = minw[i]
        if len(fixed) == n:  # everything at its minimum: scale down proportionally
            scale = total / sum(fixed.values())
            share = {i: fixed[i] * scale for i in range(n)}
            fixed = {}
            break
    widths = {**fixed, **share}
    out = [round(widths[i]) for i in range(n)]
    out[-1] += total - sum(out)
    return out


#: Advance widths of Times Roman in 1/1000 em (Adobe Times-Roman AFM, metric-compatible with
#: Times New Roman); Turkish letters take the width of their base letter, anything else 556.
_TIMES_WIDTHS: dict[str, int] = {
    **dict.fromkeys(" ,.", 250),
    **dict.fromkeys("ijlt:;/ıİI", 278),
    **dict.fromkeys("fr()[]-'", 333),
    **dict.fromkeys("sşJ", 389),
    **dict.fromkeys("aceçzv?", 444),
    **dict.fromkeys("bdghknopquxyüöğ0123456789_#*$", 500),
    **dict.fromkeys("FPSŞZ", 556),
    **dict.fromkeys("ELT=+<>×−∈", 611),
    **dict.fromkeys("BCÇR", 667),
    **dict.fromkeys("ADGĞHKNOÖQUÜVXY", 722),
    **dict.fromkeys("wm", 778),
    **dict.fromkeys("%M", 889),
    "W": 944,
    "@": 921,
    '"': 408,
    "{": 480,
    "}": 480,
    "&": 778,
    "Δ": 612,
    "→": 1000,
    "–": 500,
    "—": 1000,
    "κ": 500,
    "⊂": 713,
    "≥": 549,
}
#: Height of one 9 pt table line (single spacing, Times New Roman) and the extra height of a row
#: (paragraph spacing 20 + 20 twips plus some padding), in twips.
TABLE_LINE_TWIPS, TABLE_PARA_EXTRA_TWIPS = 210, 80


#: Left + right cell margins (twips) and the share of the remaining width counted as usable, so
#: that a line the renderer would just break is counted as broken.
CELL_MARGIN_TWIPS, USABLE_FACTOR = 216, 0.96


#: Phrases a table cell never breaks (their space becomes a no-break space).
NOBREAK_PHRASES = ("McNemar p",)
_SPACES_RE = re.compile(r"[ \t\r\n]+")  # not U+00A0: a no-break space joins a unit


def nobreak(text: str) -> str:
    for ph in NOBREAK_PHRASES:
        text = text.replace(ph, ph.replace(" ", "\u00a0"))
    return text


def unbreakable_units(text: str) -> list[str]:
    """Pieces a renderer cannot break: split at spaces and after a hyphen-minus
    ("paraphrase-multilingual-…" may wrap after "-"; "MRR@10" and "−0,175" may not)."""
    words = [w for w in _SPACES_RE.split(nobreak(text)) if w]
    return [u for w in words for u in re.findall(r"[^-]+-?|-", w)]


def text_twips(s: str, bold: bool = False) -> float:
    """Width of ``s`` at 9 pt Times New Roman in twips (bold about 8% wider)."""
    scale = 9 * 20 / 1000 * (1.08 if bold else 1.0)
    return sum(_TIMES_WIDTHS.get(ch, 556) for ch in s) * scale


def table_cell_lines(text: str, width: int, bold: bool = False) -> int:
    """Lines a cell needs at 9 pt Times New Roman: greedy wrap at spaces (long tokens wrap
    anywhere)."""
    usable = (width - CELL_MARGIN_TWIPS) * USABLE_FACTOR

    def w(s: str) -> float:
        return text_twips(s, bold)

    lines, cur, space = 1, 0.0, w(" ")
    for word in (w for w in _SPACES_RE.split(nobreak(_visible(text).replace("*", ""))) if w):
        ww = w(word)
        if cur and cur + space + ww <= usable:
            cur += space + ww
            continue
        if cur:
            lines += 1
        while ww > usable:  # an unbreakable token longer than the cell
            lines += 1
            ww -= usable
        cur = ww
    return lines


#: A table whose estimated height is below this is kept on one page (every row "keep with
#: next"); a longer table may split between rows, but never directly after its header row.
#: Word honours these flags; Pages (used for the PDF export) ignores "keep with next" between
#: table rows, so a short table that would still split there gets a ``\\newpage`` in rapor.md.
KEEP_TABLE_MAX_TWIPS = TEXT_HEIGHT_TWIPS // 2


def table_xml(rows: list[list[str]]) -> str:
    """Pipe table → full-width Table Grid with fixed layout (long tokens wrap inside the page).

    Column widths: :func:`column_widths`. The header row repeats on every page and is kept with
    the first body row; no row is split across pages; the last row is kept with the caption
    below. A table shorter than half a page (estimated) is kept on one page.
    Empty trailing cells of the header row are merged into the last non-empty one (gridSpan).
    """
    n = max(len(r) for r in rows)
    rows = [[nobreak(c) for c in r] + [""] * (n - len(r)) for r in rows]
    tw = column_widths(rows)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in tw)
    last = len(rows) - 1
    layout: list[tuple[list[tuple[str, int, int]], int]] = []  # (cells, row height)
    for ri, r in enumerate(rows):
        cells: list[tuple[str, int, int]] = []  # (text, span, width)
        for ci in range(n):
            if ri == 0 and ci > 0 and r[ci] == "" and all(c == "" for c in r[ci:]):
                txt, span, w = cells[-1]
                cells[-1] = (txt, span + 1, w + tw[ci])
            else:
                cells.append((r[ci], 1, tw[ci]))
        # minimum row height from the estimated line count: Pages' PDF export otherwise sizes
        # some rows one line short and clips their last line
        lines = max(table_cell_lines(txt, w, bold=ri == 0) for txt, _, w in cells)
        layout.append((cells, lines * TABLE_LINE_TWIPS + TABLE_PARA_EXTRA_TWIPS))
    keep_all = sum(h for _, h in layout) < KEEP_TABLE_MAX_TWIPS
    trs = []
    for ri, (cells, h) in enumerate(layout):
        style = "TabloBaslik" if ri == 0 else ("TabloMetniSon" if ri == last else "TabloMetni")
        keep = "<w:keepNext/>" if ri < last and (ri == 0 or keep_all) else ""
        tcs = []
        for txt, span, w in cells:
            gs = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
            tcs.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{gs}</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{keep}</w:pPr>{runs(txt)}</w:p></w:tc>'
            )
        hdr = "<w:tblHeader/>" if ri == 0 else ""
        trs.append(
            f'<w:tr><w:trPr><w:cantSplit/><w:trHeight w:val="{h}" w:hRule="atLeast"/>{hdr}'
            f"</w:trPr>{''.join(tcs)}</w:tr>"
        )
    tblpr = (
        f'<w:tblPr><w:tblStyle w:val="TabloKlavuzu"/><w:tblW w:w="{TEXT_WIDTH_TWIPS}" '
        'w:type="dxa"/><w:tblLayout w:type="fixed"/>'
        '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
        'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
    )
    return f"<w:tbl>{tblpr}<w:tblGrid>{grid}</w:tblGrid>{''.join(trs)}</w:tbl>"



def png_size(path: Path) -> tuple[int, int, float]:
    """Width, height (pixels) and horizontal DPI of a PNG, read from its header (no PIL)."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"not a PNG: {path}")
    w, h = struct.unpack(">II", data[16:24])
    dpi = 96.0
    i = 8
    while i < len(data):
        (length,) = struct.unpack(">I", data[i : i + 4])
        kind = data[i + 4 : i + 8]
        if kind == b"pHYs":
            ppu_x, _, unit = struct.unpack(">IIB", data[i + 8 : i + 17])
            if unit == 1:
                dpi = ppu_x * 0.0254
            break
        if kind == b"IDAT":
            break
        i += 12 + length
    return w, h, dpi


@dataclass
class Media:
    items: list[tuple[str, Path]] = field(default_factory=list)  # (rId, path)

    def add(self, path: Path) -> str:
        rid = f"rIdImg{len(self.items) + 1}"
        self.items.append((rid, path))
        return rid


def figure_extent(w: int, h: int) -> tuple[int, int]:
    """Picture size in EMU: text width, scaled down only if taller than 60% of the text height."""
    cx = TEXT_WIDTH_EMU
    cy = int(cx * h / w)
    if cy > MAX_FIGURE_HEIGHT_EMU:
        cx = int(cx * MAX_FIGURE_HEIGHT_EMU / cy)
        cy = MAX_FIGURE_HEIGHT_EMU
    return cx, cy


def picture_xml(path: Path, rid: str, pid: int) -> str:
    w, h, _ = png_size(path)
    cx, cy = figure_extent(w, h)
    name = escape(path.name)
    return (
        '<w:p><w:pPr><w:pStyle w:val="SekilParagraf"/></w:pPr>'
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{pid}" name="{name}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{pid}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch>'
        '</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/>'
        f'<a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        "</pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>"
    )


# ---------------------------------------------------------------------------------------------
# Block parser
# ---------------------------------------------------------------------------------------------

IMAGE_RE = re.compile(r"^!\[(.*)\]\(([^)]+)\)\s*$")
CAPTION_RE = re.compile(r"^(?:\*\*)?(Tablo|Şekil)\s+\d+\.")
CLASS_RE = re.compile(r"\s*\{\.(kapak|kapakbaslik)\}\s*$")
WHOLE_BOLD_RE = re.compile(r"^\*\*[^*]+\*\*$")
SECT_IN_PARA_RE = re.compile(r"<w:pPr>(?:(?!</w:pPr>).)*?(<w:sectPr\b.*?</w:sectPr>)</w:pPr>", re.S)
FINAL_SECT_RE = re.compile(r"(<w:sectPr\b(?:(?!<w:sectPr\b).)*?</w:sectPr>)\s*</w:body>", re.S)


def template_sections(template_doc: str) -> tuple[str, str]:
    """(cover section, main section) ``<w:sectPr>`` of the template's document.xml."""
    cover = SECT_IN_PARA_RE.search(template_doc)
    main = FINAL_SECT_RE.search(template_doc)
    if not cover or not main:
        raise ValueError("template lacks the cover or the main section properties")
    return cover.group(1), main.group(1)


def body_xml(md: str, media: Media, repo: Path = REPO, cover_sect: str = "") -> str:
    """Convert the restricted Markdown of rapor.md into the body of word/document.xml."""
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.splitlines()
    out: list[str] = []
    in_refs = False
    ref_no = [0]  # KAYNAKLAR entries are numbered 1..n in their (alphabetical) order
    i = 0
    pid = 100

    def flush(buf: list[str]) -> None:
        if not buf:
            return
        text = " ".join(s.strip() for s in buf)
        cls = CLASS_RE.search(text)
        if cls:
            style = "KapakBaslik" if cls.group(1) == "kapakbaslik" else "Kapak"
            out.append(para(text[: cls.start()], style))
        elif CAPTION_RE.match(text):
            out.append(para(text, "SmallNote"))
        elif in_refs:
            ref_no[0] += 1
            out.append(para(f"{ref_no[0]}. {text}", "Kaynakca"))
        elif WHOLE_BOLD_RE.match(text):
            out.append(para(text, "AraBaslik"))
        else:
            out.append(para(text))
        buf.clear()

    buf: list[str] = []
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush(buf)
            i += 1
            continue
        if s == "\\newpage":
            flush(buf)
            out.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
            i += 1
            continue
        if s == "\\vspace":
            flush(buf)
            out.append(empty_para("KapakBosluk"))
            i += 1
            continue
        if s == "\\sectionbreak":
            flush(buf)
            if not cover_sect:
                raise ValueError("\\sectionbreak needs the template's cover section")
            out.append(empty_para("Kapak", cover_sect))
            i += 1
            continue
        m = re.match(r"^(#{1,2})\s+(.*)$", s)
        if m:
            flush(buf)
            text = m.group(2)
            center = text.endswith("{.center}")
            if center:
                text = text[: -len("{.center}")].rstrip()
            out.append(para(text, "Balk1" if len(m.group(1)) == 1 else "Balk2", center=center))
            in_refs = len(m.group(1)) == 1 and text.strip().upper() == REFERENCES_HEADING
            i += 1
            continue
        if s.startswith("|"):
            flush(buf)
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = split_row(lines[i])
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in r):
                    rows.append(r)
                i += 1
            out.append(table_xml(rows))
            continue
        im = IMAGE_RE.match(s)
        if im:
            flush(buf)
            path = (repo / im.group(2)).resolve()
            pid += 1
            out.append(picture_xml(path, media.add(path), pid))
            if im.group(1):
                out.append(para(im.group(1), "SmallNote"))
            i += 1
            continue
        if s.startswith("- "):
            flush(buf)
            out.append(para(s[2:], "ListeMaddemi"))
            i += 1
            continue
        buf.append(s)
        i += 1
    flush(buf)
    return "".join(out)


# ---------------------------------------------------------------------------------------------
# Package
# ---------------------------------------------------------------------------------------------


def document_xml(template_doc: str, body: str) -> str:
    """Body + the template's main <w:sectPr> (page size, margins, footer, page numbering)."""
    _, main_sect = template_sections(template_doc)
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f"<w:document {W_NS}><w:body>{body}{main_sect}</w:body></w:document>"
    )


def build_docx(md: str, out_path: Path, template: Path = TEMPLATE, repo: Path = REPO) -> Path:
    media = Media()
    with zipfile.ZipFile(template) as zin:
        names = zin.namelist()
        parts = {n: zin.read(n) for n in names}
    template_doc = parts["word/document.xml"].decode("utf-8")
    cover_sect, _ = template_sections(template_doc)
    body = body_xml(md, media, repo, cover_sect)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    parts["word/document.xml"] = document_xml(template_doc, body).encode("utf-8")
    rels = parts["word/_rels/document.xml.rels"].decode("utf-8")
    extra = []
    for k, (rid, path) in enumerate(media.items, start=1):
        target = f"media/image{k}.png"
        extra.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/'
            f'2006/relationships/image" Target="{target}"/>'
        )
        parts[f"word/{target}"] = path.read_bytes()
    parts["word/_rels/document.xml.rels"] = rels.replace(
        "</Relationships>", "".join(extra) + "</Relationships>"
    ).encode("utf-8")
    order = names + [n for n in parts if n not in names]
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for n in order:
            zi = zipfile.ZipInfo(n, FIXED_ZIP_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, parts[n])
    return out_path


def export_pdf_with_pages(docx: Path, pdf: Path) -> Path:
    """Ask Pages (macOS) to open the docx and export a PDF. Layout is Pages' rendering."""
    script = f'''
    set inFile to POSIX file "{docx}"
    set outFile to POSIX file "{pdf}"
    tell application id "com.apple.Pages"
        set d to open inFile
        export d to outFile as PDF
        close d saving no
    end tell
    '''
    subprocess.run(["osascript", "-e", script], check=True, capture_output=True, text=True)
    return pdf


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build report/build/rapor.docx")
    ap.add_argument("--source", type=Path, default=SOURCE)
    ap.add_argument("--out", type=Path, default=OUT_DIR / "rapor.docx")
    ap.add_argument("--no-verify", action="store_true", help="skip the registry re-derivation")
    ap.add_argument("--pdf", action="store_true", help="also export a PDF with Pages (macOS)")
    args = ap.parse_args(argv)
    registry = load_registry()
    if not args.no_verify and not run_checks(report_path=args.source, skip=["pytest"]):
        print("build stopped: number or citation checks failed", file=sys.stderr)
        return 1
    source = args.source.read_text(encoding="utf-8")
    md = render_refs(render_citations(strip_comments(source), load_references()), registry)
    out = build_docx(md, args.out)
    print(f"wrote {out.relative_to(REPO) if out.is_relative_to(REPO) else out}")
    if args.pdf:
        pdf = export_pdf_with_pages(out.resolve(), out.with_suffix(".pdf").resolve())
        print(f"wrote {pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
