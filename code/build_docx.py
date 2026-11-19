"""Build a tightly typeset .docx from the bilingual proposal markdown.

LibreOffice's HTML import ignores font-size / line-height / page margins, which
turned a one-page brief into three loose pages. This writer emits OOXML directly
so the page geometry, leading and table widths are exact, and then converts to
PDF with soffice (deterministic, since the layout is already baked in).

Markdown subset understood (nothing else is needed):
  <!-- lang: X -->     small uppercase language label
  <!-- pagebreak -->   start a new page
  # text               title
  ## text              section heading
  ---                  horizontal rule
  | a | b | c |        table (second row is |---|---|)
  > text               small note block
  **text**             metadata line (bold, tight)
  anything else        justified paragraph
Inline: **bold**, *italic*, `code`.
"""

from __future__ import annotations

import html
import re
import sys
import zipfile
from pathlib import Path

LATIN = "Times New Roman"
CJK = "Noto Serif CJK SC"
MONO = "DejaVu Sans Mono"

PAGE_W, PAGE_H = 11906, 16838              # A4 in twips
MARGIN = dict(top=624, right=737, bottom=510, left=737)   # 11 / 13 / 9 / 13 mm
TEXT_W = PAGE_W - MARGIN["left"] - MARGIN["right"]        # 10432 twips


def esc(s: str) -> str:
    return html.escape(s, quote=False)


class Doc:
    def __init__(self) -> None:
        self.body: list[str] = []
        self.pending_break = False

    # ---------- low level ----------
    def run(self, text: str, *, bold=False, italic=False, mono=False,
            size=17, color=None, spacing=None) -> str:
        if not text:
            return ""
        rpr = [f'<w:rFonts w:ascii="{MONO if mono else LATIN}" '
               f'w:hAnsi="{MONO if mono else LATIN}" w:eastAsia="{CJK}" '
               f'w:cs="{MONO if mono else LATIN}"/>']
        if bold:
            rpr.append("<w:b/><w:bCs/>")
        if italic:
            rpr.append("<w:i/><w:iCs/>")
        if color:
            rpr.append(f'<w:color w:val="{color}"/>')
        if spacing:
            rpr.append(f'<w:spacing w:val="{spacing}"/>')
        rpr.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
        return (f'<w:r><w:rPr>{"".join(rpr)}</w:rPr>'
                f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r>')

    def rich(self, text: str, *, size=17, base_bold=False, color=None) -> str:
        out = []
        for tok in re.split(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+?`)", text):
            if not tok:
                continue
            if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
                out.append(self.run(tok[2:-2], bold=True, size=size, color=color))
            elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
                out.append(self.run(tok[1:-1], italic=True, size=size, color=color))
            elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
                out.append(self.run(tok[1:-1], mono=True, size=max(size - 1, 12), color=color))
            else:
                out.append(self.run(tok, bold=base_bold, size=size, color=color))
        return "".join(out)

    def para(self, inner: str, *, before=0, after=0, line=252,
             jc="both", indent=0, first_line=0, keep_next=False, page_break=False,
             border_bottom=False, border_top=False, shd=None) -> None:
        ppr = [f'<w:spacing w:before="{before}" w:after="{after}" '
               f'w:line="{line}" w:lineRule="auto"/>']
        if page_break or self.pending_break:
            ppr.append("<w:pageBreakBefore/>")
            self.pending_break = False
        if keep_next:
            ppr.append("<w:keepNext/>")
        if indent or first_line:
            bits = []
            if indent:
                bits.append(f'w:left="{indent}"')
            if first_line:
                bits.append(f'w:firstLine="{first_line}"')
            ppr.append(f'<w:ind {" ".join(bits)}/>')
        ppr.append(f'<w:jc w:val="{jc}"/>')
        if border_bottom or border_top:
            edges = []
            if border_top:
                edges.append('<w:top w:val="single" w:sz="4" w:space="4" w:color="BBBBBB"/>')
            if border_bottom:
                edges.append('<w:bottom w:val="single" w:sz="4" w:space="2" w:color="999999"/>')
            ppr.append(f'<w:pBdr>{"".join(edges)}</w:pBdr>')
        if shd:
            ppr.append(f'<w:shd w:val="clear" w:fill="{shd}"/>')
        self.body.append(f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{inner}</w:p>')

    def text_para(self, text: str, **kw) -> None:
        self.para(self.rich(text, size=kw.get("size", 17)), **kw)

    # ---------- blocks ----------
    def h1(self, text: str, lang: str) -> None:
        line, size = (296, 24) if lang == "en" else (262, 23)
        self.para(self.rich(text, size=size, base_bold=True),
                  after=64, line=line, jc="left", keep_next=True)

    def h2(self, text: str, lang: str) -> None:
        line, size, before, after = (258, 19, 112, 18) if lang == "en" else (278, 18, 82, 12)
        self.para(self.rich(text, size=size, base_bold=True),
                  before=before, after=after, line=line, jc="left", keep_next=True)

    def rule(self) -> None:
        self.para("", before=0, after=0, line=60, border_bottom=True)

    def table(self, rows: list[list[str]], widths: list[int], lang: str) -> None:
        size, line = (17, 246) if lang == "en" else (16, 262)
        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        out = [f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/>'
               '<w:tblBorders>'
               '<w:top w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
               '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
               '</w:tblBorders>'
               '<w:tblCellMar><w:top w:w="20" w:type="dxa"/>'
               '<w:left w:w="90" w:type="dxa"/><w:bottom w:w="20" w:type="dxa"/>'
               '<w:right w:w="90" w:type="dxa"/></w:tblCellMar>'
               '<w:tblLayout w:type="fixed"/></w:tblPr>'
               f'<w:tblGrid>{grid}</w:tblGrid>']
        for i, row in enumerate(rows):
            header = (i == 0)
            trpr = '<w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if header else '') + '</w:trPr>'
            cells = []
            for j, cell in enumerate(row):
                shd = '<w:shd w:val="clear" w:fill="F1F1F1"/>' if header else ''
                inner = self.rich(cell, size=size, base_bold=header)
                ppr = (f'<w:spacing w:before="20" w:after="20" w:line="{line}" '
                       'w:lineRule="auto"/><w:jc w:val="left"/>')
                cells.append(
                    f'<w:tc><w:tcPr><w:tcW w:w="{widths[j]}" w:type="dxa"/>{shd}'
                    f'</w:tcPr><w:p><w:pPr>{ppr}</w:pPr>{inner}</w:p></w:tc>')
            out.append(f'<w:tr>{trpr}{"".join(cells)}</w:tr>')
        out.append("</w:tbl>")
        self.body.append("".join(out))
        # a hair of space after the table, Word needs a paragraph anyway
        self.para("", after=0, line=80)

    def note(self, text: str, lang: str) -> None:
        self.para(self.rich(text, size=16 if lang == "en" else 15, color="333333"),
                  before=130, after=0, line=246 if lang == "en" else 268,
                  border_top=True, jc="both")

    def tag(self, text: str) -> None:
        """Small uppercase language label sitting above the title."""
        self.para(self.run(text, size=14, color="888888", spacing=40),
                  after=50, line=180, jc="left", keep_next=True)

    def page_break(self, lang: str) -> None:
        self._pending_break = True

    # ---------- output ----------
    def xml(self) -> str:
        sect = (f'<w:sectPr><w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/>'
                f'<w:pgMar w:top="{MARGIN["top"]}" w:right="{MARGIN["right"]}" '
                f'w:bottom="{MARGIN["bottom"]}" w:left="{MARGIN["left"]}" '
                'w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>')
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                f'<w:body>{"".join(self.body)}{sect}</w:body></w:document>')


STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Noto Serif CJK SC" w:cs="Times New Roman"/>
<w:sz w:val="17"/><w:szCs w:val="17"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:line="252" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
</w:styles>"""

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
</Types>"""

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>"""

DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""


def build(md_path: Path, out_path: Path, table_widths=(1400, 6150, 2880)) -> None:
    doc = Doc()
    lang = "en"
    pending_break = False
    lines = md_path.read_text(encoding="utf-8").splitlines()

    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.strip()

        if line.startswith("<!--"):
            m = re.match(r"<!--\s*lang:\s*(\S+)\s*-->", line)
            if m:
                lang = "zh" if m.group(1).lower().startswith(("中", "zh")) else "en"
                doc.tag("ENGLISH" if lang == "en" else "中文版")
            if "pagebreak" in line:
                doc.pending_break = True
            i += 1
            continue

        if not line:
            i += 1
            continue

        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i].strip())
                i += 1
            rows = []
            for k, row in enumerate(block):
                if re.fullmatch(r"\|[\s:|-]+\|", row):
                    continue
                cells = [c.strip() for c in row.strip("|").split("|")]
                rows.append(cells)
            widths = list(table_widths) if lang == "en" else [1500, 6050, 2880]
            doc.table(rows, widths, lang)
            continue

        if line == "---":
            doc.rule()
            i += 1
            continue

        if line.startswith("## "):
            doc.h2(line[3:], lang)
            i += 1
            continue

        if line.startswith("# "):
            doc.h1(line[2:], lang)
            i += 1
            continue

        if line.startswith("! "):
            # tiny reference line: no rule above, sits tight under the last section
            doc.para(doc.rich(line[2:], size=14, color="444444"),
                     before=90, after=0,
                     line=210 if lang == "en" else 252, jc="both")
            i += 1
            continue

        if line.startswith("> "):
            doc.note(line[2:], lang)
            i += 1
            continue

        if line.startswith("**") and line.endswith("**") and line.count("**") == 2:
            doc.para(doc.rich(line, size=17, base_bold=True), after=16,
                     line=264 if lang == "en" else 300, jc="left", keep_next=True)
            i += 1
            continue

        # metadata line (Team / 团队) sits tight; everything else is body text
        if line.startswith(("Team", "团队")):
            doc.para(doc.rich(line, size=17), after=14,
                     line=264 if lang == "en" else 296, jc="left")
        elif lang == "en":
            doc.para(doc.rich(line, size=18), after=44, line=256, jc="both")
        else:
            doc.para(doc.rich(line, size=17), after=0, line=292, jc="both", first_line=340)
        i += 1

    # first body paragraph of each page keeps the break
    xml = doc.xml()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", ROOT_RELS)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("word/document.xml", xml)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("docProps/core.xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                   'xmlns:dc="http://purl.org/dc/elements/1.1/">'
                   f'<dc:title>{out_path.stem}</dc:title>'
                   '</cp:coreProperties>')
    print(f"wrote {out_path}")


if __name__ == "__main__":
    md = Path(sys.argv[1] if len(sys.argv) > 1 else "PROPOSAL_bilingual.md")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else md.with_suffix(".docx"))
    build(md, out)
