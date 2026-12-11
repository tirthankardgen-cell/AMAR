"""Build the combined bench manual or a standalone module wiring guide."""
from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

from markdown_it import MarkdownIt
import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[2]
HARDWARE = ROOT / "docs/hardware"
GUIDES = ("MODULE1_MAIN_WIRING.md", "MODULE2_TAB_WIRING.md", "MODULE3_SCALE_WIRING.md")
INK = "#1E2225"
PARSER = MarkdownIt("commonmark", {"html": False, "xhtmlOut": True}).enable("table")


class WiringDocument(SimpleDocTemplate):
    """Expose the module pick lists and circuits in the PDF reader's bookmarks."""
    section_number = 0

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in {"Title", "Heading"}:
            self.section_number += 1
            key = f"section-{self.section_number}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(), key, level=int(flowable.style.name == "Heading"))


def inline(element: ET.Element, source: Path) -> str:
    text = escape(element.text or "")
    for child in element:
        content = inline(child, source)
        if child.tag == "a":
            address = child.attrib["href"]
            url = urlsplit(address)
            if not url.scheme:
                path = (source.parent / url.path).resolve().relative_to(ROOT)
                address = "https://github.com/tirthankardgen-cell/Immortals/blob/main/" + quote(path.as_posix())
                if url.fragment:
                    address += "#" + url.fragment
            content = f'<link href={quoteattr(address)} color="#006D67"><u>{content}</u></link>'
        elif child.tag == "code":
            content = f'<font name="Courier">{content}</font>'
        elif child.tag in {"strong", "em"}:
            tag = "b" if child.tag == "strong" else "i"
            content = f"<{tag}>{content}</{tag}>"
        elif child.tag == "br":
            content = "<br/>"
        else:
            raise ValueError(f"Unsupported inline element in {source.name}: {child.tag}")
        text += content + escape(child.tail or "")
    return text


def build(output: Path, module: int | None = None) -> None:
    if module is not None and not 1 <= module <= len(GUIDES):
        raise ValueError(f"module must be between 1 and {len(GUIDES)}")
    guides = GUIDES if module is None else (GUIDES[module - 1],)
    fonts = Path(reportlab.__file__).parent / "fonts"
    for name, file in (("Vera", "Vera.ttf"), ("VeraBold", "VeraBd.ttf"),
                       ("VeraItalic", "VeraIt.ttf"), ("VeraBoldItalic", "VeraBI.ttf")):
        pdfmetrics.registerFont(TTFont(name, fonts / file))
    pdfmetrics.registerFontFamily("Vera", normal="Vera", bold="VeraBold", italic="VeraItalic",
                                 boldItalic="VeraBoldItalic")
    body = ParagraphStyle("Body", fontName="Vera", fontSize=9, leading=13, spaceAfter=6)
    title = ParagraphStyle("Title", parent=body, fontName="VeraBold", fontSize=17,
                           leading=21, textColor=INK, spaceAfter=8, keepWithNext=True)
    heading = ParagraphStyle("Heading", parent=body, fontName="VeraBold", fontSize=11,
                             leading=15, textColor=INK, spaceBefore=5, spaceAfter=4, keepWithNext=True)
    cell = ParagraphStyle("Cell", parent=body, fontSize=8.6, leading=11.5, spaceAfter=0)
    label = ParagraphStyle("Label", parent=cell, fontName="VeraBold", textColor=colors.white)
    wiring = ParagraphStyle("Wiring", parent=body, fontName="Courier", fontSize=9, leading=12,
                            leftIndent=4, textColor=INK, spaceAfter=8)
    buffer = BytesIO()
    document = WiringDocument(buffer, pagesize=A4, leftMargin=42, rightMargin=42,
                                 topMargin=47, bottomMargin=43, invariant=1,
                                 title=("AMAR module wiring guide" if module is None
                                        else f"AMAR Module {module} wiring guide"),
                                 author="AMAR — Automated Medical Assessment & Recording")
    story = []
    for name in guides:
        if story:
            story.append(PageBreak())
        source = HARDWARE / name
        content = ET.fromstring("<article>" + PARSER.render(source.read_text(encoding="utf-8")) + "</article>")
        section = []
        for block in content:
            if block.tag in {"h1", "h2"} and section:
                story.append(KeepTogether(section))
                section = []
            if (block.tag == "p" and len(block) == 1 and block[0].tag == "img"
                    and not (block.text or "").strip() and not (block[0].tail or "").strip()):
                graphic = Image(str(source.parent / block[0].attrib["src"]))
                scale = min((document.width - 12) / graphic.imageWidth,
                            (document.height - 120) / graphic.imageHeight)
                graphic.drawWidth = graphic.imageWidth * scale
                graphic.drawHeight = graphic.imageHeight * scale
                section.extend((graphic, Spacer(1, 7)))
            elif block.tag in {"h1", "h2", "p"}:
                style = {"h1": title, "h2": heading, "p": body}[block.tag]
                section.append(Paragraph(inline(block, source), style))
            elif block.tag == "pre":
                section.append(Preformatted("".join(block.itertext()).rstrip("\n"), wiring))
            elif block.tag == "table":
                rows = [[Paragraph(inline(c, source), label if c.tag == "th" else cell)
                         for c in row] for row in block.findall("./*/tr")]
                fractions = (0.34, 0.66) if len(rows[0]) == 2 else (0.23, 0.34, 0.43)
                table = Table(rows, colWidths=[(document.width - 12) * f for f in fractions],
                              repeatRows=1, hAlign="LEFT")
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), INK),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, "#EDF7F6"]),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                section.extend((table, Spacer(1, 7)))
            else:
                raise ValueError(f"Unsupported block in {source.name}: {block.tag}")
        story.append(KeepTogether(section))

    def page_frame(canvas, doc):
        width, height = A4
        canvas.setFillColor(INK)
        canvas.setFont("VeraBold", 8)
        canvas.drawString(doc.leftMargin + 6, height - 29, "AMAR  /  Hardware build guide")
        canvas.setStrokeColor(colors.HexColor("#8BCBC6"))
        canvas.line(doc.leftMargin + 6, 32, width - doc.rightMargin - 6, 32)
        canvas.setFont("Vera", 8)
        canvas.drawRightString(width - doc.rightMargin - 6, 20, f"Page {doc.page}")

    document.build(story, onFirstPage=page_frame, onLaterPages=page_frame)
    output.write_bytes(buffer.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=int, choices=range(1, len(GUIDES) + 1),
                        help="Print only this module, with page numbers starting at 1.")
    parser.add_argument("--output", type=Path, help="Override the PDF destination.")
    args = parser.parse_args()
    filename = "MODULE_WIRING_GUIDE.pdf" if args.module is None else f"MODULE-{args.module}_WIRING_GUIDE.pdf"
    build(args.output or HARDWARE / filename, args.module)
