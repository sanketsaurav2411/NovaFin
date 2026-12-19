"""Reusable python-docx institutional styling, tables, callouts, formulas, and figure helpers
for the NovaFin Group MLF Capstone Final Report.

Harmonized White-Paper Pastel & Institutional Slate-Forest Theme:
  Primary Ink  #2B3A4A | Accent Forest #246B4D | Muted Slate #64748B
  Table Header #2B3A4A | Soft Canvas   #F6F8FA | Hairline Border #D9E2EC
  Pastel Callouts: Ice #EBF3FE | Mint #E7F6EF | Cream #FEF5E6 | Blush #FDEEEF | Lavender #F1EEFC
  Gold Accent #D6AA55
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple, Union

import docx
import latex2mathml.converter
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor
from lxml import etree

_MML2OMML_XSL = Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL")
if not _MML2OMML_XSL.exists():
    raise FileNotFoundError(f"Office Math XSL stylesheet not found: {_MML2OMML_XSL}")
_MML2OMML_XSLT = etree.XSLT(etree.parse(str(_MML2OMML_XSL)))
_M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def _fix_omml_nary_empty_bases(root: etree._Element) -> etree._Element:
    """Populate empty <m:e/> nodes inside <m:nary> from the immediately following sibling."""
    for nary in root.xpath(".//m:nary", namespaces={"m": _M_NS}):
        e = nary.find(f"{{{_M_NS}}}e")
        if e is not None and len(e) == 0:
            parent = nary.getparent()
            idx = list(parent).index(nary)
            if idx + 1 < len(parent):
                nxt = parent[idx + 1]
                parent.remove(nxt)
                e.append(nxt)
    return root


def latex_to_omml_element(latex_str: str, display: bool = True, jc: str = "left") -> etree._Element:
    """Convert LaTeX equation string to native Word OMML (<m:oMathPara> or <m:oMath>)."""
    mml_str = latex2mathml.converter.convert(latex_str)
    mml_root = etree.fromstring(mml_str.encode("utf-8"))
    omml_root = _fix_omml_nary_empty_bases(_MML2OMML_XSLT(mml_root).getroot())
    if not display:
        return omml_root
    omath_para = etree.Element(f"{{{_M_NS}}}oMathPara")
    pr = etree.SubElement(omath_para, f"{{{_M_NS}}}oMathParaPr")
    jc_el = etree.SubElement(pr, f"{{{_M_NS}}}jc")
    jc_el.set(f"{{{_M_NS}}}val", jc)
    omath_para.append(omml_root)
    return omath_para

HEX = {
    "ink": "2B3A4A",
    "muted": "64748B",
    "forest": "246B4D",
    "slate": "2B3A4A",
    "emerald": "2E9B67",
    "tint": "E7F6EF",
    "canvas": "F6F8FA",
    "border": "D9E2EC",
    "gold": "D6AA55",
    "pos": "2E9B67",
    "warn": "D99A3D",
    "neg": "C66A5A",
    "white": "FFFFFF",
    # Pastel callout surfaces & crisp accent borders
    "ice": "EBF3FE",
    "ice_bdr": "5B8DEF",
    "mint": "E7F6EF",
    "mint_bdr": "246B4D",
    "cream": "FEF5E6",
    "cream_bdr": "D99A3D",
    "blush": "FDEEEF",
    "blush_bdr": "C66A5A",
    "lavender": "F1EEFC",
    "lav_bdr": "7C6AE6",
}

RGB = {k: RGBColor.from_string(v) for k, v in HEX.items()}

CALLOUT_KINDS = {
    "info": (HEX["ice"], HEX["ice_bdr"]),
    "positive": (HEX["mint"], HEX["mint_bdr"]),
    "warning": (HEX["cream"], HEX["cream_bdr"]),
    "alert": (HEX["blush"], HEX["blush_bdr"]),
    "theory": (HEX["lavender"], HEX["lav_bdr"]),
}


class ReportBuilder:
    """Wrapper around python-docx Document with sequential figure/table numbering and pastel white-paper theme."""

    def __init__(self) -> None:
        self.doc = docx.Document()
        self.fig_counter = 0
        self.tbl_counter = 0
        self.figure_registry: List[Tuple[str, str, str]] = []  # (label, caption, source)
        self.table_registry: List[Tuple[str, str]] = []       # (label, caption)
        self._configure_page_and_styles()

    def _configure_page_and_styles(self) -> None:
        sec = self.doc.sections[0]
        sec.page_width = Inches(8.27)    # A4
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(0.78)
        sec.bottom_margin = Inches(0.78)
        sec.left_margin = Inches(0.80)
        sec.right_margin = Inches(0.80)
        sec.different_first_page_header_footer = True

        # Running Header (content pages)
        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r_h = hdr.add_run(
            "NovaFin Group — ML-Driven Enterprise Financial Strategy, Risk & Decision Support  |  IIT Bombay ePGD AI & DS"
        )
        r_h.font.name = "Calibri"
        r_h.font.size = Pt(8.3)
        r_h.font.color.rgb = RGB["muted"]
        self._set_para_bottom_border(hdr, HEX["border"], "4")

        # Running Footer (content pages): crisp top separator rule, left Sanket Saurav & flush-right Page X of Y
        ftr_empty = sec.footer.paragraphs[0]
        ftr_tbl = sec.footer.add_table(rows=1, cols=2, width=Inches(6.67))
        ftr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        ftr_tbl.autofit = False
        ftr_tbl._tbl.tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
            f'<w:insideH w:val="none"/><w:insideV w:val="none"/>'
            f'</w:tblBorders>'
        ))
        fc_left = ftr_tbl.cell(0, 0)
        fc_right = ftr_tbl.cell(0, 1)
        fc_left.width = Inches(3.34)
        fc_right.width = Inches(3.33)
        self._set_cell_margins(fc_left, top=55, bottom=0, left=0, right=0)
        self._set_cell_margins(fc_right, top=55, bottom=0, left=0, right=0)

        pl = fc_left.paragraphs[0]
        pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pl.paragraph_format.space_before = Pt(0.0)
        pl.paragraph_format.space_after = Pt(0.0)
        rl = pl.add_run("Sanket Saurav")
        rl.font.name = "Calibri"
        rl.font.size = Pt(8.3)
        rl.font.color.rgb = RGB["muted"]

        pr = fc_right.paragraphs[0]
        pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        pr.paragraph_format.space_before = Pt(0.0)
        pr.paragraph_format.space_after = Pt(0.0)
        rr1 = pr.add_run("Page ")
        rr1.font.name = "Calibri"
        rr1.font.size = Pt(8.3)
        rr1.font.color.rgb = RGB["muted"]
        self._add_field(pr, "PAGE", size_pt=8.3, color=RGB["muted"])
        rr2 = pr.add_run(" of ")
        rr2.font.name = "Calibri"
        rr2.font.size = Pt(8.3)
        rr2.font.color.rgb = RGB["muted"]
        self._add_field(pr, "NUMPAGES", size_pt=8.3, color=RGB["muted"])
        ftr_empty._element.getparent().remove(ftr_empty._element)

        # Base Normal style
        normal = self.doc.styles["Normal"]
        normal.font.name = "Calibri"
        normal.font.size = Pt(10.0)
        normal.font.color.rgb = RGB["ink"]
        normal.paragraph_format.line_spacing = 1.15
        normal.paragraph_format.space_after = Pt(4.8)

        # Heading 1..3
        h1 = self.doc.styles["Heading 1"]
        h1.font.name = "Calibri"
        h1.font.size = Pt(16.0)
        h1.font.bold = True
        h1.font.color.rgb = RGB["ink"]
        h1.paragraph_format.space_before = Pt(10.0)
        h1.paragraph_format.space_after = Pt(6.0)
        h1.paragraph_format.keep_with_next = True

        h2 = self.doc.styles["Heading 2"]
        h2.font.name = "Calibri"
        h2.font.size = Pt(12.2)
        h2.font.bold = True
        h2.font.color.rgb = RGB["forest"]
        h2.paragraph_format.space_before = Pt(9.5)
        h2.paragraph_format.space_after = Pt(3.5)
        h2.paragraph_format.keep_with_next = True

        h3 = self.doc.styles["Heading 3"]
        h3.font.name = "Calibri"
        h3.font.size = Pt(10.6)
        h3.font.bold = True
        h3.font.color.rgb = RGB["ink"]
        h3.paragraph_format.space_before = Pt(6.5)
        h3.paragraph_format.space_after = Pt(2.5)
        h3.paragraph_format.keep_with_next = True

    @staticmethod
    def _set_para_top_border(p, hex_color: str, sz: str = "4") -> None:
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="{sz}" w:space="4" w:color="{hex_color}"/></w:pBdr>'
        )
        pPr.append(pBdr)

    @staticmethod
    def _set_para_bottom_border(p, hex_color: str, sz: str = "8") -> None:
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{hex_color}"/></w:pBdr>'
        )
        pPr.append(pBdr)

    @staticmethod
    def _set_cell_shading(cell, hex_color: str) -> None:
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))

    @staticmethod
    def _set_cell_margins(cell, top: int = 80, bottom: int = 80, left: int = 110, right: int = 110) -> None:
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'<w:top w:w="{top}" w:type="dxa"/>'
            f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
            f'<w:left w:w="{left}" w:type="dxa"/>'
            f'<w:right w:w="{right}" w:type="dxa"/>'
            f'</w:tcMar>'
        )
        tcPr.append(tcMar)

    @staticmethod
    def _set_table_borders(table, border_hex: str = HEX["border"]) -> None:
        tblPr = table._tbl.tblPr
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{HEX["slate"]}"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{HEX["slate"]}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
            f'</w:tblBorders>'
        )
        tblPr.append(borders)

    @staticmethod
    def _add_field(paragraph, field_instr: str, size_pt: float = 10.0, color: Optional[RGBColor] = None) -> None:
        run_begin = paragraph.add_run()
        run_begin._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'))

        run_instr = paragraph.add_run()
        run_instr._r.append(parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {field_instr} </w:instrText>'))

        run_sep = paragraph.add_run()
        run_sep._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'))

        run_val = paragraph.add_run("1")
        run_val.font.name = "Calibri"
        run_val.font.size = Pt(size_pt)
        if color:
            run_val.font.color.rgb = color

        run_end = paragraph.add_run()
        run_end._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'))

    def page_break(self) -> None:
        self.doc.add_page_break()

    def next_fig_label(self) -> str:
        return f"Figure {self.fig_counter + 1}"

    def next_tbl_label(self) -> str:
        return f"Table {self.tbl_counter + 1}"

    def h1(self, text: str, page_break_before: bool = True, kicker: str = "") -> None:
        if page_break_before:
            self.page_break()
        if kicker:
            pk = self.doc.add_paragraph()
            pk.paragraph_format.space_before = Pt(2.0)
            pk.paragraph_format.space_after = Pt(1.0)
            pk.paragraph_format.keep_with_next = True
            rk = pk.add_run(kicker.upper())
            rk.bold = True
            rk.font.size = Pt(8.0)
            rk.font.color.rgb = RGB["forest"]
        p = self.doc.add_heading(text, level=1)
        self._set_para_bottom_border(p, HEX["forest"], "10")

    def h2(self, text: str) -> None:
        self.doc.add_heading(text, level=2)

    def h3(self, text: str) -> None:
        self.doc.add_heading(text, level=3)

    def body(self, text: str, bold_prefix: str = "") -> None:
        p = self.doc.add_paragraph()
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.bold = True
            rb.font.color.rgb = RGB["ink"]
        r = p.add_run(text)
        r.font.color.rgb = RGB["ink"]

    def bullet(self, lead: str, text: str) -> None:
        p = self.doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2.8)
        p.paragraph_format.line_spacing = 1.12
        if lead:
            rl = p.add_run(lead)
            rl.bold = True
            rl.font.color.rgb = RGB["ink"]
        rt = p.add_run(text)
        rt.font.color.rgb = RGB["ink"]

    def callout(
        self,
        title: str,
        lines_or_text: Union[Sequence[str], str],
        kind: str = "info",
        accent_hex: Optional[str] = None,
    ) -> None:
        bg_hex, default_accent = CALLOUT_KINDS.get(kind, (HEX["ice"], HEX["ice_bdr"]))
        bar_hex = accent_hex or default_accent
        lines = [lines_or_text] if isinstance(lines_or_text, str) else list(lines_or_text)

        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.cell(0, 0)
        cell.width = Inches(6.67)
        self._set_cell_shading(cell, bg_hex)
        self._set_cell_margins(cell, top=100, bottom=100, left=155, right=140)
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{bar_hex}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'</w:tcBorders>'
        ))
        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

        p0 = cell.paragraphs[0]
        p0.paragraph_format.space_after = Pt(3.0)
        rt = p0.add_run(title)
        rt.bold = True
        rt.font.size = Pt(10.0)
        rt.font.color.rgb = RGBColor.from_string(bar_hex)

        for idx, line in enumerate(lines):
            p = cell.add_paragraph()
            p.paragraph_format.space_after = Pt(2.0 if idx < len(lines) - 1 else 0.0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(line)
            r.font.size = Pt(9.4)
            r.font.color.rgb = RGB["ink"]

        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3.5)

    def formula_box(
        self,
        title: str,
        formulas: Sequence[Union[Tuple[str, str, str], Tuple[str, str], str]],
        note: str = "",
    ) -> None:
        """Render mathematical equations using native Word OMML (<m:oMathPara> / Cambria Math) inside a pastel card."""
        total_rows = 1 + len(formulas) + (1 if note else 0)
        tbl = self.doc.add_table(rows=total_rows, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False

        # Outer & inner borders across the equation card
        tblPr = tbl._tbl.tblPr
        tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="20" w:space="0" w:color="{HEX["ice_bdr"]}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'</w:tblBorders>'
        ))

        # Row 0: Card Header
        hdr_row = tbl.rows[0]
        hdr_row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        hc = hdr_row.cells[0]
        hc.width = Inches(6.67)
        self._set_cell_shading(hc, HEX["ice"])
        self._set_cell_margins(hc, top=75, bottom=75, left=145, right=140)
        hp = hc.paragraphs[0]
        hp.paragraph_format.space_after = Pt(0.0)
        hp.paragraph_format.keep_with_next = True
        rt = hp.add_run(title)
        rt.bold = True
        rt.font.size = Pt(9.6)
        rt.font.color.rgb = RGB["slate"]

        # Rows 1..k: Native OMML Equation Rows
        for idx, item in enumerate(formulas):
            row = tbl.rows[1 + idx]
            row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            cell = row.cells[0]
            cell.width = Inches(6.67)
            self._set_cell_shading(cell, HEX["canvas"] if idx % 2 == 0 else HEX["white"])
            self._set_cell_margins(cell, top=65, bottom=70, left=145, right=135)

            if isinstance(item, str):
                p0 = cell.paragraphs[0]
                p0.paragraph_format.space_after = Pt(0.0)
                r0 = p0.add_run(item)
                r0.font.name = "Cambria Math"
                r0.font.size = Pt(9.4)
                r0.font.color.rgb = RGB["ink"]
                continue

            if len(item) == 2:
                eq_label, latex_expr = item
                param_note = ""
            else:
                eq_label, latex_expr, param_note = item

            p_lbl = cell.paragraphs[0]
            p_lbl.paragraph_format.space_after = Pt(2.0)
            p_lbl.paragraph_format.keep_with_next = True
            rl = p_lbl.add_run(eq_label)
            rl.bold = True
            rl.font.size = Pt(8.8)
            rl.font.color.rgb = RGB["forest"]
            if param_note:
                rn = p_lbl.add_run(f"   [{param_note}]")
                rn.font.size = Pt(8.3)
                rn.font.color.rgb = RGB["muted"]

            p_eq = cell.add_paragraph()
            p_eq.paragraph_format.left_indent = Inches(0.14)
            p_eq.paragraph_format.space_before = Pt(1.0)
            p_eq.paragraph_format.space_after = Pt(1.5)
            p_eq._p.append(latex_to_omml_element(latex_expr, display=True, jc="left"))

        # Optional Footer Note Row
        if note:
            nrow = tbl.rows[-1]
            nrow._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            nc = nrow.cells[0]
            nc.width = Inches(6.67)
            self._set_cell_shading(nc, HEX["canvas"])
            self._set_cell_margins(nc, top=60, bottom=65, left=145, right=135)
            pn = nc.paragraphs[0]
            pn.paragraph_format.space_after = Pt(0.0)
            pn.paragraph_format.line_spacing = 1.10
            rn = pn.add_run(note)
            rn.italic = True
            rn.font.size = Pt(8.6)
            rn.font.color.rgb = RGB["muted"]

        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4.0)

    def styled_table(
        self,
        caption: str,
        headers: Sequence[str],
        rows: Sequence[Sequence[str]],
        col_widths_in: Optional[Sequence[float]] = None,
        right_align_cols: Iterable[int] = (),
        highlight_last_row: bool = False,
        font_size_pt: float = 8.4,
    ) -> str:
        self.tbl_counter += 1
        lbl = f"Table {self.tbl_counter}"
        self.table_registry.append((lbl, caption))

        cap_p = self.doc.add_paragraph()
        cap_p.paragraph_format.space_before = Pt(4.5)
        cap_p.paragraph_format.space_after = Pt(2.5)
        cap_p.paragraph_format.keep_with_next = True
        rc1 = cap_p.add_run(f"{lbl}: ")
        rc1.bold = True
        rc1.font.size = Pt(9.4)
        rc1.font.color.rgb = RGB["forest"]
        rc2 = cap_p.add_run(caption)
        rc2.bold = True
        rc2.font.size = Pt(9.4)
        rc2.font.color.rgb = RGB["ink"]

        n_cols = len(headers)
        if col_widths_in is None:
            col_widths_in = [6.67 / n_cols] * n_cols
        right_set = set(right_align_cols)

        tbl = self.doc.add_table(rows=1 + len(rows), cols=n_cols)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        self._set_table_borders(tbl)

        # Header Row (Executive Slate-Navy)
        hdr_row = tbl.rows[0]
        trPr = hdr_row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for j, h_text in enumerate(headers):
            c = hdr_row.cells[j]
            c.width = Inches(col_widths_in[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            self._set_cell_shading(c, HEX["slate"])
            self._set_cell_margins(c, top=65, bottom=65, left=75, right=75)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0.0)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in right_set else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(h_text))
            r.bold = True
            r.font.size = Pt(font_size_pt)
            r.font.color.rgb = RGB["white"]

        # Body Rows
        for i, row_vals in enumerate(rows):
            row = tbl.rows[i + 1]
            rPr = row._tr.get_or_add_trPr()
            rPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            is_last = highlight_last_row and (i == len(rows) - 1)
            bg = HEX["mint"] if is_last else (HEX["canvas"] if i % 2 == 1 else HEX["white"])
            for j, val in enumerate(row_vals):
                c = row.cells[j]
                c.width = Inches(col_widths_in[j])
                c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                self._set_cell_shading(c, bg)
                self._set_cell_margins(c, top=50, bottom=50, left=75, right=75)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0.0)
                p.paragraph_format.line_spacing = 1.08
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in right_set else WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(str(val))
                r.font.size = Pt(font_size_pt)
                r.bold = bool(is_last or j == 0)
                r.font.color.rgb = RGB["forest"] if is_last else RGB["ink"]

        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3.5)
        return lbl

    def add_figure(
        self,
        image_path: Path,
        caption: str,
        source: str,
        width_in: float = 6.45,
    ) -> str:
        if not image_path.exists():
            raise FileNotFoundError(f"Required figure image not found: {image_path}")
        self.fig_counter += 1
        lbl = f"Figure {self.fig_counter}"
        self.figure_registry.append((lbl, caption, source))

        p_img = self.doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4.5)
        p_img.paragraph_format.space_after = Pt(2.0)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(image_path), width=Inches(width_in))

        p_cap = self.doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(6.0)
        r1 = p_cap.add_run(f"{lbl}: {caption} ")
        r1.bold = True
        r1.font.size = Pt(8.6)
        r1.font.color.rgb = RGB["ink"]
        r2 = p_cap.add_run(f"[Source: {source}]")
        r2.italic = True
        r2.font.size = Pt(8.1)
        r2.font.color.rgb = RGB["muted"]
        return lbl

    def add_toc_block(self) -> None:
        p = self.doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5.0)
        self._add_field(p, 'TOC \\o "1-3" \\h \\z \\u', size_pt=9.6, color=RGB["ink"])
