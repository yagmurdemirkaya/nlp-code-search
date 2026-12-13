"""Build report/build/rapor.docx from report/rapor.md with the look of report/template_2209a.docx.

Standard library only (zipfile + XML strings): the template's own parts (styles, numbering,
theme, settings, header, footer) are copied unchanged, and only ``word/document.xml`` is
generated, using the template's style ids:

=========================  =====================================================
Markdown                   Word (template style id / formatting)
=========================  =====================================================
``# text``                 ``Balk1`` (heading 1); ``{.center}`` at the end centers it
``## text``                ``Balk2`` (heading 2)
paragraph                  ``Normal`` (justified); ``**Lead.** text`` = bold lead-in
``- item``                 ``ListeMaddemi`` (List Bullet)
pipe table                 ``TabloKlavuzu`` (Table Grid), 8 pt cells, bold header row
``Tablo n. …`` / ``Şekil   ``SmallNote`` (Small Note caption)
n. …`` paragraph
``![Şekil n. …](png)``     centered inline picture + ``SmallNote`` caption below
paragraphs under           hanging indent 312 twips (template reference style)
``# KAYNAKLAR``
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

TEMPLATE = REPO / "report" / "template_2209a.docx"
SOURCE = REPO / "report" / "rapor.md"
OUT_DIR = REPO / "report" / "build"

HEADER_TEXT = "Doğal Dil İşleme Dersi • Dönem Projesi Raporu"
FOOTER_TEXT = "[Ad Soyad]  |  Doğal Dille Kod Arama  |  "
HEADER_PLACEHOLDER = "[Üst bilgi: ders adı / rapor türü]"
FOOTER_PLACEHOLDER = "[Ad Soyad]  |  [Proje adı]  |  "

# Text width of the template page: 12240 − 2 × 1247 twips = 9746 twips; 1 twip = 635 EMU.
TEXT_WIDTH_EMU = 9746 * 635
FIGURE_WIDTH_SHARE = 0.9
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


def runs(text: str, size: int | None = None, bold: bool = False) -> str:
    """Markdown inline text → ``<w:r>`` runs (bold, italic; code spans as plain text)."""
    out = []
    for part in INLINE_RE.split(text):
        if not part:
            continue
        b, i, t = bold, False, part
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            b, t = True, part[2:-2]
        elif part.startswith("`") and part.endswith("`"):
            t = part[1:-1]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            i, t = True, part[1:-1]
        rpr = "".join(
            [
                "<w:b/>" if b else "",
                "<w:i/>" if i else "",
                '<w:color w:val="auto"/>',
                f'<w:sz w:val="{size}"/>' if size else "",
            ]
        )
        out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
    return "".join(out)


def para(text: str, style: str | None = None, jc: str = "both", extra_ppr: str = "") -> str:
    ps = f'<w:pStyle w:val="{style}"/>' if style else ""
    ppr = (
        f'<w:pPr>{ps}{extra_ppr}<w:jc w:val="{jc}"/><w:rPr><w:color w:val="auto"/></w:rPr></w:pPr>'
    )
    return f"<w:p>{ppr}{runs(text)}</w:p>"


# ---------------------------------------------------------------------------------------------
# Tables and pictures
# ---------------------------------------------------------------------------------------------


def split_row(line: str) -> list[str]:
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def table_xml(rows: list[list[str]]) -> str:
    """Pipe table → template table: Table Grid, 100% width, 8 pt, bold header row."""
    n = max(len(r) for r in rows)
    lens = [max(3, max(len(r[i]) if i < len(r) else 0 for r in rows)) for i in range(n)]
    total = sum(lens)
    widths = [max(400, round(5000 * x / total)) for x in lens]  # fiftieths of a percent
    grid = "".join(f'<w:gridCol w:w="{round(9746 * w / 5000)}"/>' for w in widths)
    trs = []
    for ri, r in enumerate(rows):
        tcs = []
        for ci in range(n):
            txt = r[ci] if ci < len(r) else ""
            ppr = (
                '<w:pPr><w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>'
                '<w:jc w:val="left"/><w:rPr><w:color w:val="auto"/></w:rPr></w:pPr>'
            )
            tcs.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{widths[ci]}" w:type="pct"/></w:tcPr>'
                f"<w:p>{ppr}{runs(txt, size=16, bold=ri == 0)}</w:p></w:tc>"
            )
        hdr = "<w:trPr><w:tblHeader/></w:trPr>" if ri == 0 else ""
        trs.append(f"<w:tr>{hdr}{''.join(tcs)}</w:tr>")
    tblpr = (
        '<w:tblPr><w:tblStyle w:val="TabloKlavuzu"/><w:tblW w:w="5000" w:type="pct"/>'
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


def picture_xml(path: Path, rid: str, pid: int) -> str:
    w, h, dpi = png_size(path)
    cx = int(w / dpi * 914400)
    cy = int(h / dpi * 914400)
    max_cx = int(TEXT_WIDTH_EMU * FIGURE_WIDTH_SHARE)
    if cx > max_cx:
        cy = int(cy * max_cx / cx)
        cx = max_cx
    name = escape(path.name)
    return (
        '<w:p><w:pPr><w:keepNext/><w:spacing w:after="60"/><w:jc w:val="center"/></w:pPr>'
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


def body_xml(md: str, media: Media, repo: Path = REPO) -> str:
    """Convert the restricted Markdown of rapor.md into the body of word/document.xml."""
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.splitlines()
    out: list[str] = []
    in_refs = False
    i = 0
    pid = 100

    def flush(buf: list[str]) -> None:
        if not buf:
            return
        text = " ".join(s.strip() for s in buf)
        if CAPTION_RE.match(text):
            out.append(para(text, "SmallNote"))
        elif in_refs:
            out.append(para(text, extra_ppr='<w:ind w:left="312" w:hanging="312"/>'))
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
        m = re.match(r"^(#{1,2})\s+(.*)$", s)
        if m:
            flush(buf)
            text = m.group(2)
            jc = "both"
            if text.endswith("{.center}"):
                text, jc = text[: -len("{.center}")].rstrip(), "center"
            out.append(para(text, "Balk1" if len(m.group(1)) == 1 else "Balk2", jc=jc))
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
    """Keep the template's <w:sectPr> (page size, margins, header/footer refs)."""
    sect = re.search(r"<w:sectPr.*?</w:sectPr>", template_doc, re.S)
    if not sect:
        raise ValueError("template has no section properties")
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f"<w:document {W_NS}><w:body>{body}{sect.group(0)}</w:body></w:document>"
    )


def build_docx(md: str, out_path: Path, template: Path = TEMPLATE, repo: Path = REPO) -> Path:
    media = Media()
    body = body_xml(md, media, repo)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(template) as zin:
        names = zin.namelist()
        parts = {n: zin.read(n) for n in names}
    doc = document_xml(parts["word/document.xml"].decode("utf-8"), body)
    header = parts["word/header1.xml"].decode("utf-8")
    footer = parts["word/footer1.xml"].decode("utf-8")
    if escape(HEADER_PLACEHOLDER) not in header or escape(FOOTER_PLACEHOLDER) not in footer:
        raise ValueError("header/footer placeholders not found in the template")
    parts["word/header1.xml"] = header.replace(
        escape(HEADER_PLACEHOLDER), escape(HEADER_TEXT)
    ).encode("utf-8")
    parts["word/footer1.xml"] = footer.replace(
        escape(FOOTER_PLACEHOLDER), escape(FOOTER_TEXT)
    ).encode("utf-8")
    parts["word/document.xml"] = doc.encode("utf-8")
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
