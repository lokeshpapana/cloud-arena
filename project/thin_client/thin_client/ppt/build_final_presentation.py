"""
Complete Cloud Arena Presentation - AlignAI Style (All 18 Slides)
Preserves Slides 1-6 from Cloud_Arena_Complete_AlignAI_Style.pptx (with minor spacing/content fixes)
and completes Slides 7-18 with consistent AlignAI visual identity, diagrams, charts, tables,
and comprehensive speaker notes for all 18 slides.
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

SRC_PPTX = "Cloud_Arena_Complete_AlignAI_Style.pptx"
OUT_PPTX = "Cloud_Arena_Complete_Final_Presentation.pptx"
CHART_DIR = r"C:\Users\rdeek\.gemini\antigravity\brain\2ca06ab3-b485-48a5-8f4f-a6b67aee8c05\scratch\charts"

# Exact AlignAI Color Palette
CREAM         = RGBColor(250, 248, 243)
DARK_GREEN    = RGBColor(26, 71, 60)
MED_GREEN     = RGBColor(76, 121, 109)
LIGHT_GREEN   = RGBColor(165, 189, 180)
SOFT_GREEN_BG = RGBColor(235, 243, 240)
WIN_ROW_BG    = RGBColor(218, 238, 228)
RUST          = RGBColor(184, 92, 68)
SOFT_RUST_BG  = RGBColor(253, 243, 240)
SLATE         = RGBColor(90, 101, 112)
DARK_GRAY     = RGBColor(60, 60, 60)
MUTED_GRAY    = RGBColor(105, 105, 105)
LIGHT_GRAY    = RGBColor(180, 180, 180)
BORDER_TAN    = RGBColor(212, 204, 190)
TAN           = RGBColor(220, 210, 195)
ALT_ROW       = RGBColor(246, 243, 236)
WHITE         = RGBColor(255, 255, 255)


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()


def set_cell_margins(cell, left=0.10, right=0.10, top=0.06, bottom=0.06):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.set("marL", str(int(Inches(left))))
    tcPr.set("marR", str(int(Inches(right))))
    tcPr.set("marT", str(int(Inches(top))))
    tcPr.set("marB", str(int(Inches(bottom))))


def set_cell_border(cell, color_hex="D4CCBE", width_pt=0.75):
    tcPr = cell._tc.get_or_add_tcPr()
    w = str(int(width_pt * 12700))
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{edge}"))
        if old is not None:
            tcPr.remove(old)
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", w)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solid = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", color_hex)
        solid.append(srgb)
        ln.append(solid)
        tcPr.append(ln)


def add_rule(slide, top, left=Inches(0.5), width=Inches(9.0), color=LIGHT_GRAY):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Pt(1))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
    return line


def add_takeaway(slide, text, slide_num, total=18):
    add_rule(slide, Inches(6.9))

    lbl = slide.shapes.add_textbox(Inches(0.5), Inches(7.03), Inches(1.8), Inches(0.3))
    lbl.text_frame.text = "KEY TAKEAWAY"
    p = lbl.text_frame.paragraphs[0]
    p.font.size = Pt(9)
    p.font.bold = True
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"

    tb = slide.shapes.add_textbox(Inches(2.70), Inches(7.03), Inches(6.15), Inches(0.32))
    tb.text_frame.word_wrap = True
    tb.text_frame.text = text
    p = tb.text_frame.paragraphs[0]
    p.font.size = Pt(9)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"

    nb = slide.shapes.add_textbox(Inches(8.90), Inches(7.03), Inches(0.60), Inches(0.3))
    nb.text_frame.text = f"{slide_num:02d} / {total}"
    p = nb.text_frame.paragraphs[0]
    p.font.size = Pt(9)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    p.alignment = PP_ALIGN.RIGHT


def new_section_slide(prs, sec_num, sec_name, title, takeaway, slide_num, title_size=28):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM

    hdr = slide.shapes.add_textbox(Inches(0.5), Inches(0.48), Inches(9.0), Inches(0.28))
    hdr.text_frame.text = f"{sec_num:02d} - {sec_name}"
    p = hdr.text_frame.paragraphs[0]
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"

    tbox = slide.shapes.add_textbox(Inches(0.5), Inches(0.86), Inches(9.0), Inches(1.12))
    tbox.text_frame.word_wrap = True
    tbox.text_frame.text = title
    p = tbox.text_frame.paragraphs[0]
    p.font.size = Pt(title_size)
    p.font.bold = True
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Georgia"
    p.line_spacing = 1.12

    add_rule(slide, Inches(2.1))
    add_takeaway(slide, takeaway, slide_num)
    return slide


def add_card(slide, left, top, width, height, fill=WHITE, border=BORDER_TAN, radius=0.04, border_pt=1.0):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border is not None:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def add_tb(slide, left, top, width, height, text="", size=12, bold=False, color=DARK_GRAY, font="Arial", align=PP_ALIGN.LEFT, line_spacing=1.25):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    if text:
        tf.text = text
        p = tf.paragraphs[0]
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.font.name = font
        p.alignment = align
        p.line_spacing = line_spacing
    return tf


def add_para(tf, text, size=11.5, bold=False, color=DARK_GRAY, font="Arial", space_before=5, align=PP_ALIGN.LEFT, line_spacing=1.22):
    p = tf.add_paragraph() if (len(tf.paragraphs) > 1 or tf.paragraphs[0].text) else tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font
    p.space_before = Pt(space_before)
    p.alignment = align
    p.line_spacing = line_spacing
    return p


def add_badge(slide, left, top, width, height, text, fill=DARK_GREEN, text_color=WHITE, size=10, bold=True, font="Arial"):
    sh = add_card(slide, left, top, width, height, fill=fill, border=None, radius=0.22)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.text = text
    p = tf.paragraphs[0]
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = text_color
    p.font.name = font
    p.alignment = PP_ALIGN.CENTER
    return sh


def style_table(table, col_widths, headers, rows, aligns=None, font_size=10, highlight_row=None, highlight_color=WIN_ROW_BG, header_size=10):
    for j, w in enumerate(col_widths):
        table.columns[j].width = Inches(w)

    for j, hdr in enumerate(headers):
        c = table.cell(0, j)
        c.text = hdr
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(c, 0.08, 0.08, 0.05, 0.05)
        set_cell_border(c, "C9C0B0", 0.75)
        c.fill.solid()
        c.fill.fore_color.rgb = TAN
        for p in c.text_frame.paragraphs:
            p.font.size = Pt(header_size)
            p.font.bold = True
            p.font.color.rgb = DARK_GREEN
            p.font.name = "Arial"
            p.alignment = aligns[j] if aligns else PP_ALIGN.LEFT

    for i, row_data in enumerate(rows, 1):
        for j, val in enumerate(row_data):
            c = table.cell(i, j)
            c.text = val
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_margins(c, 0.08, 0.08, 0.05, 0.05)
            set_cell_border(c, "DDD6C9", 0.5)
            c.fill.solid()
            if highlight_row is not None and i == highlight_row:
                c.fill.fore_color.rgb = highlight_color
            elif i % 2 == 0:
                c.fill.fore_color.rgb = ALT_ROW
            else:
                c.fill.fore_color.rgb = WHITE

            for p in c.text_frame.paragraphs:
                p.font.size = Pt(font_size)
                p.font.name = "Arial"
                p.alignment = aligns[j] if aligns else PP_ALIGN.LEFT
                p.line_spacing = 1.15
                is_winner_row = (highlight_row is not None and i == highlight_row)
                if j == 0 or is_winner_row:
                    p.font.bold = True
                    p.font.color.rgb = DARK_GREEN if is_winner_row else DARK_GRAY
                elif "SEVERE" in val or val.startswith("-") and "ms" in val or val.startswith("+707"):
                    p.font.bold = True
                    p.font.color.rgb = RUST
                elif val.startswith("+") and "ms" in val:
                    p.font.bold = True
                    p.font.color.rgb = DARK_GREEN
                else:
                    p.font.color.rgb = DARK_GRAY


def main():
    prs = Presentation(SRC_PPTX)
    assert len(prs.slides) == 6, f"Expected 6 slides in {SRC_PPTX}, found {len(prs.slides)}"

    # ========================================================================
    # SLIDES 1-6: Preserve existing AlignAI slides, apply surgical spacing/ref fixes + notes
    # ========================================================================

    # SLIDE 1: Title Slide (untouched layout, add speaker notes)
    s1 = prs.slides[0]
    set_notes(s1, (
        "Welcome everyone. Today we present Cloud Arena, our End Semester Review project on "
        "low-bandwidth data transfer optimization for real-time multiplayer gaming.\n\n"
        "The central question we investigate is not simply which algorithm produces the smallest file, "
        "but which compression and delta transfer scheme gets a 10 MiB game state update across a "
        "100 Mbps network link and decoded fastest end-to-end.\n\n"
        "An uncompressed full resend of 10.00 MiB takes 838.86 ms. We evaluate three techniques—"
        "Error-Bounded Delta-RLE, RIFD-DLT Hybrid, and TurboQuant over Delta—up to 60% state mutation."
    ))

    # SLIDE 2: 01 - AIM AND RESEARCH DOMAIN (untouched layout, add speaker notes)
    s2 = prs.slides[1]
    set_notes(s2, (
        "Our research domain spans cloud gaming infrastructure, data compression algorithms, "
        "delta transfer, and real-time multiplayer state synchronization.\n\n"
        "Our aim is to design and evaluate a low-bandwidth transfer system that minimizes end-to-end "
        "update latency for 10 MiB game state files at 100 Mbps while preserving data fidelity and "
        "keeping compute overhead practical.\n\n"
        "We set concrete objectives: beat the 838.86 ms uncompressed full-resend baseline, minimize "
        "patch size, keep compute overhead low, and stress-test up to 60% state mutation across all three methods."
    ))

    # SLIDE 3: 02 - PROBLEM (fix title size so it doesn't touch y=2.1 rule, add equation banner)
    s3 = prs.slides[2]
    # TextBox 2 is the main title
    for sh in s3.shapes:
        if sh.name == "TextBox 2":
            sh.text_frame.paragraphs[0].font.size = Pt(28)
            sh.height = Inches(1.0)
        elif sh.name in ("TextBox 8", "TextBox 9"):
            sh.top = Inches(2.35)
            sh.height = Inches(3.4)
            for p in sh.text_frame.paragraphs:
                p.font.size = Pt(12)
                p.space_before = Pt(6)
    # Add dark-green equation callout banner cleanly below columns
    eq_box = add_card(s3, Inches(0.5), Inches(5.88), Inches(9.0), Inches(0.76), fill=DARK_GREEN, border=None, radius=0.08)
    tf_eq = add_tb(s3, Inches(0.75), Inches(5.96), Inches(5.4), Inches(0.60),
                   "T = T_encode + T_transfer + T_decode", size=15, bold=True, color=WHITE, font="Courier New")
    add_para(tf_eq, "End-to-end update latency includes both wire time and compute overhead", size=9.5, color=LIGHT_GREEN, font="Arial", space_before=2)
    add_tb(s3, Inches(6.35), Inches(6.04), Inches(2.95), Inches(0.45),
           "Goal: T < 838.86 ms", size=14, bold=True, color=RGBColor(244, 211, 130), font="Courier New", align=PP_ALIGN.RIGHT)
    set_notes(s3, (
        "This slide frames the core engineering trade-off.\n\n"
        "A naive full resend sends all 10.00 MiB on every update: fixed cost of 838.86 ms on a 100 Mbps link, "
        "zero compute overhead, but wasteful whenever portions of the game state have not changed.\n\n"
        "Delta compression shrinks the network payload, but introduces encoding and decoding time. "
        "As captured by our governing equation, T = T_encode + T_transfer + T_decode, our goal is T < 838.86 ms. "
        "File size alone is misleading if compute time exceeds the bandwidth saved."
    ))

    # SLIDE 4: 03 - LITERATURE REVIEW (preserve AlignAI table style, present the 3 core evaluated papers)
    s4 = prs.slides[3]
    for sh in s4.shapes:
        if sh.name == "TextBox 2":
            sh.text_frame.paragraphs[0].font.size = Pt(27)
        elif sh.name == "TextBox 6":
            sh.text_frame.text = "Three core algorithms evaluated alongside foundational compression and networking literature."
            sh.text_frame.paragraphs[0].font.size = Pt(9)
            sh.text_frame.paragraphs[0].font.name = "Arial"
            sh.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY
        elif sh.has_table:
            sp = sh._element
            sp.getparent().remove(sp)
    tbl4 = s4.shapes.add_table(4, 3, Inches(0.5), Inches(2.45), Inches(9.0), Inches(3.95)).table
    style_table(
        tbl4,
        [2.7, 3.0, 3.3],
        ["TECHNIQUE & REFERENCE", "CORE PIPELINE", "STUDY OUTCOME & RELEVANCE"],
        [
            [
                "Error-Bounded Delta-RLE\nK. Zhang (Aug. 2025)\nNatl. High School J. of Science",
                "Delta extraction + bucketed error bounding + run-length encoding",
                "12.60 ms at 0% -> 788.80 ms at 60% (8.90 MiB patch). Depends heavily on data repetition."
            ],
            [
                "RIFD-DLT Hybrid\nM. Al Qerom (2025)\nInt. J. Data & Stream Processing",
                "Value-space rounding + delta computation + division (DLT)",
                "6.70 ms at 0% -> 257.80 ms at 60% (2.90 MiB patch). Rounding reduces distinct delta symbols."
            ],
            [
                "TurboQuant over Delta\nZandieh, Daliri, Hadian & Mirrokni\nICLR 2026 (arXiv:2504.19874)",
                "Polar rotation + QJL sketch + 4-bit vector quantization",
                "Fixed 4.20 MiB patch at all levels; 6,332.30-6,772.30 ms total. Built for memory-bound tensors."
            ]
        ],
        font_size=10
    )
    set_notes(s4, (
        "Slide 4 reviews the three core techniques and primary research papers evaluated in this study.\n\n"
        "First, K. Zhang (2025) proposed Error-Bounded Delta-RLE: delta extraction followed by bucketed error "
        "bounding and run-length encoding. It excels when updates are sparse (12.60 ms at 0%), but balloons to "
        "8.90 MiB and 788.80 ms at 60% mutation.\n\n"
        "Second, M. Al Qerom introduced RIFD-DLT Hybrid, applying value-space rounding before delta computation "
        "and division, achieving 257.80 ms total even at 60% mutation.\n\n"
        "Third, Zandieh et al. (ICLR 2026) introduced TurboQuant—polar rotation, QJL sketching, and 4-bit vector "
        "quantization—which yields a fixed 4.20 MiB patch but incurs roughly 6 seconds of compute overhead."
    ))

    # SLIDE 5: 03 - LITERATURE REVIEW (CONTINUED) (fix title spacing & polish foundational table)
    s5 = prs.slides[4]
    for sh in s5.shapes:
        if sh.name == "TextBox 2":
            sh.text_frame.paragraphs[0].font.size = Pt(27)
        elif sh.name == "TextBox 6":
            sh.text_frame.text = "Foundational LZ77/LZW, Rsync delta, quantization, and multiplayer networking literature."
            sh.text_frame.paragraphs[0].font.size = Pt(9)
            sh.text_frame.paragraphs[0].font.name = "Arial"
            sh.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY
        elif sh.has_table:
            sp = sh._element
            sp.getparent().remove(sp)
    tbl5 = s5.shapes.add_table(5, 3, Inches(0.5), Inches(2.45), Inches(9.0), Inches(3.95)).table
    style_table(
        tbl5,
        [2.4, 3.3, 3.3],
        ["FOUNDATIONAL WORK", "CONTRIBUTION", "RELEVANCE TO CLOUD ARENA"],
        [
            ["Ziv & Lempel (1977, 1978)", "LZ77 sliding-window & LZ78 dictionary lossless compression", "Theoretical baseline for redundancy & run-length bounds"],
            ["Welch (1984)", "LZW adaptive dictionary compression", "Benchmark context for dictionary vs. delta methods"],
            ["Tridgell & Mackerras (1996)", "Rsync differential synchronization over slow links", "Established delta-transfer paradigm for state updates"],
            ["Lloyd (1982) & Bharambe et al. (2008)", "Optimal vector quantization; P2P/multiplayer network optimization", "Quantization theory (TurboQuant) & real-time latency budgets"]
        ],
        font_size=10
    )
    set_notes(s5, (
        "Building on the three core papers, Slide 5 situates our work within foundational compression and "
        "distributed systems literature: Ziv and Lempel's LZ77/LZ78 lossless foundations, Welch's LZW dictionary "
        "coding, Tridgell and Mackerras's Rsync delta synchronization paradigm, Lloyd's vector quantization "
        "theory underlying TurboQuant, and Bharambe et al.'s multiplayer networking latency analysis."
    ))

    # SLIDE 6: 04 - RESEARCH GAP (fix title overlap with y=2.1 rule, refine copy)
    s6 = prs.slides[5]
    for sh in s6.shapes:
        if sh.name == "TextBox 2":
            sh.text_frame.paragraphs[0].font.size = Pt(26)
        elif sh.name == "TextBox 8":
            tf = sh.text_frame
            tf.clear()
            add_para(tf, "GAPS IN LITERATURE", 11.5, True, DARK_GREEN, "Arial", 0)
            add_para(tf, "1. What Exists: Schemes built for scientific arrays, images, or large neural tensors—optimized primarily for file size.", 12, False, DARK_GRAY, "Arial", 12)
            add_para(tf, "2. Low-Mutation Bias: Prior delta studies typically assume sparse (<20%) updates rather than heavy 60% state churn.", 12, False, DARK_GRAY, "Arial", 12)
            add_para(tf, "3. Missing End-to-End Metric: Few compare wall-clock latency once encode + decode compute is added back in.", 12, False, DARK_GRAY, "Arial", 12)
        elif sh.name == "TextBox 9":
            tf = sh.text_frame
            tf.clear()
            add_para(tf, "OUR CONTRIBUTION", 11.5, True, DARK_GREEN, "Arial", 0)
            add_para(tf, "Like-for-like end-to-end timing study of Delta-RLE, RIFD-DLT Hybrid, and TurboQuant on 10.00 MiB game state files.", 12, False, DARK_GRAY, "Arial", 12)
            add_para(tf, "Systematic sweep across 0% to 60% mutation levels on a 100 Mbps link against the 838.86 ms baseline.", 12, False, DARK_GRAY, "Arial", 12)
            add_para(tf, "Actionable deployment criteria showing why smallest patch size does not equal fastest state synchronization.", 12, False, DARK_GRAY, "Arial", 12)
    set_notes(s6, (
        "Slide 6 highlights the research gap and our specific contribution.\n\n"
        "Existing compression schemes were evaluated mainly for scientific datasets, static images, or large "
        "high-dimensional tensors, focusing on compression ratio rather than end-to-end synchronization latency "
        "under heavy state mutations.\n\n"
        "Our contribution is a controlled, like-for-like timing study of Delta-RLE, RIFD-DLT Hybrid, and "
        "TurboQuant across 0% to 60% mutation on a 10.00 MiB patch over 100 Mbps, measuring full encode + transfer + decode "
        "against the 838.86 ms baseline."
    ))

    # ========================================================================
    # SLIDE 7: 05 - PROPOSED METHODOLOGY (Pipeline Diagram + 3 Technique Cards)
    # ========================================================================
    s7 = new_section_slide(
        prs, 5, "PROPOSED METHODOLOGY",
        "End-to-end transfer pipeline and evaluated techniques",
        "Every update is timed end-to-end: T = T_encode + T_transfer + T_decode against the 838.86 ms baseline.",
        7, title_size=28
    )

    # 5-stage pipeline diagram (y = 2.35 .. 3.45)
    stages = [
        ("1. Previous State", "Last synced\n10.00 MiB snapshot", SOFT_GREEN_BG, DARK_GREEN),
        ("2. Delta Transfer", "Identify modified\nstate regions", SOFT_GREEN_BG, DARK_GREEN),
        ("3. Compression", "Shrink delta via\ncandidate scheme", SOFT_GREEN_BG, DARK_GREEN),
        ("4. 100 Mbps Link", "Transmit compact\npatch over wire", SOFT_GREEN_BG, DARK_GREEN),
        ("5. Decode & Apply", "Reconstruct state\non receiver", DARK_GREEN, WHITE),
    ]
    box_w, gap_w = 1.62, 0.22
    for idx, (st_title, st_desc, bg_col, txt_col) in enumerate(stages):
        x = Inches(0.5 + idx * (box_w + gap_w))
        add_card(s7, x, Inches(2.34), Inches(box_w), Inches(1.06), fill=bg_col, border=MED_GREEN if idx < 4 else None, radius=0.08)
        tf = add_tb(s7, x + Inches(0.06), Inches(2.42), Inches(box_w - 0.12), Inches(0.92))
        add_para(tf, st_title, 10, True, txt_col, space_before=0, align=PP_ALIGN.CENTER)
        sub_col = LIGHT_GREEN if idx == 4 else DARK_GRAY
        add_para(tf, st_desc, 9, False, sub_col, space_before=5, align=PP_ALIGN.CENTER, line_spacing=1.15)
        if idx < 4:
            arr = s7.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(box_w + 0.03), Inches(2.77), Inches(0.16), Inches(0.20))
            arr.fill.solid()
            arr.fill.fore_color.rgb = MED_GREEN
            arr.line.fill.background()

    # Baseline bypass bar (y = 3.55 .. 4.00)
    add_card(s7, Inches(0.5), Inches(3.54), Inches(9.0), Inches(0.46), fill=ALT_ROW, border=BORDER_TAN, radius=0.10)
    add_tb(s7, Inches(0.68), Inches(3.62), Inches(8.65), Inches(0.30),
           "Full Resend Baseline Bypass:  Skips stages 1-3  ->  Sends full 10.00 MiB uncompressed  ->  838.86 ms total (0.00 ms compute)",
           size=10, bold=True, color=SLATE, font="Arial", align=PP_ALIGN.CENTER)

    # 3 technique cards below (y = 4.18 .. 6.65)
    cards7 = [
        ("1. Error-Bounded Delta-RLE", "K. Zhang (Aug. 2025)",
         "Delta + bucketed error + RLE",
         "Exploits repetition in sparse deltas; fast at 0-15% mutation but degrades when heavy churn breaks runs.",
         RUST),
        ("2. RIFD-DLT Hybrid", "M. Al Qerom (2025)",
         "Value rounding + delta + division",
         "Rounds values prior to delta computation to collapse distinct symbols; stays fast and compact up to 60%.",
         DARK_GREEN),
        ("3. TurboQuant over Delta", "Zandieh et al. (ICLR 2026)",
         "Polar rotation + QJL + 4-bit VQ",
         "Produces a constant 4.20 MiB payload regardless of mutation, but rotation + QJL compute exceeds 6 seconds.",
         SLATE),
    ]
    cw = 2.86
    for idx, (c_title, c_auth, c_pipe, c_desc, accent) in enumerate(cards7):
        x = Inches(0.5 + idx * (cw + 0.21))
        add_card(s7, x, Inches(4.18), Inches(cw), Inches(2.48), fill=WHITE, border=BORDER_TAN, radius=0.05)
        bar = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(4.18), Inches(cw), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()

        tf = add_tb(s7, x + Inches(0.14), Inches(4.34), Inches(cw - 0.28), Inches(2.22))
        add_para(tf, c_title, 11.5, True, DARK_GREEN, space_before=0)
        add_para(tf, c_auth, 9, True, MUTED_GRAY, space_before=2)
        add_para(tf, c_pipe, 9.5, True, accent, "Courier New", space_before=8)
        add_para(tf, c_desc, 10, False, DARK_GRAY, space_before=8, line_spacing=1.22)

    set_notes(s7, (
        "Slide 7 illustrates our end-to-end transfer pipeline and the three evaluated compression schemes.\n\n"
        "In our pipeline, the sender starts from the last synced 10.00 MiB snapshot, computes the delta, "
        "compresses the delta using one of the three algorithms, transmits the patch over a 100 Mbps link, "
        "and the receiver decodes and applies it to rebuild the current state.\n\n"
        "Every update is timed end-to-end: T = T_encode + T_transfer + T_decode. In contrast, the full-resend "
        "baseline skips delta extraction and compression, transmitting all 10.00 MiB in 838.86 ms with zero compute."
    ))

    # ========================================================================
    # SLIDE 8: 06 - TECHNIQUE 1: ERROR-BOUNDED DELTA-RLE
    # ========================================================================
    s8 = new_section_slide(
        prs, 6, "TECHNIQUE: ERROR-BOUNDED DELTA-RLE",
        "Delta + bucketed error bounding + run-length encoding",
        "Fast on sparse changes (12.60 ms at 0%), but 60% mutation breaks runs and inflates patch to 8.90 MiB.",
        8, title_size=28
    )

    # Left: Visual Pipeline Illustration Card
    add_card(s8, Inches(0.5), Inches(2.35), Inches(4.35), Inches(4.30), fill=WHITE, border=BORDER_TAN, radius=0.04)
    add_tb(s8, Inches(0.72), Inches(2.48), Inches(3.9), Inches(0.32), "DELTA-RLE ENCODING ARCHITECTURE", 10.5, True, DARK_GREEN)

    rle_steps = [
        ("1. State Differencing", "Subtract previous snapshot from current 10.00 MiB state", SOFT_GREEN_BG, DARK_GREEN),
        ("2. Bucketed Error Bounding", "Quantize small residual deltas within bounded tolerance", SOFT_GREEN_BG, DARK_GREEN),
        ("3. Run-Length Encoding (RLE)", "Collapse consecutive zero/repeated runs into (count, val)", TAN, DARK_GRAY),
        ("4. Variable Output Patch", "0.01 MiB @ 0%  ->  1.12 MiB @ 15%  ->  8.90 MiB @ 60%", SOFT_RUST_BG, RUST),
    ]
    for idx, (st_t, st_d, bg, tc) in enumerate(rle_steps):
        y = Inches(2.90 + idx * 0.92)
        add_card(s8, Inches(0.72), y, Inches(3.90), Inches(0.74), fill=bg, border=BORDER_TAN, radius=0.08)
        tf = add_tb(s8, Inches(0.84), y + Inches(0.06), Inches(3.66), Inches(0.62))
        add_para(tf, st_t, 10.5, True, tc, space_before=0)
        add_para(tf, st_d, 9.2, False, DARK_GRAY, space_before=2, line_spacing=1.12)
        if idx < 3:
            dn = s8.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(2.58), y + Inches(0.75), Inches(0.18), Inches(0.15))
            dn.fill.solid()
            dn.fill.fore_color.rgb = MED_GREEN
            dn.line.fill.background()

    # Right: Mechanism, Behavior, Citation
    add_card(s8, Inches(5.10), Inches(2.35), Inches(4.40), Inches(1.38), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.05)
    tf8a = add_tb(s8, Inches(5.28), Inches(2.45), Inches(4.04), Inches(1.20))
    add_para(tf8a, "HOW IT WORKS & SOURCE", 10, True, DARK_GREEN, space_before=0)
    add_para(tf8a, "Based on K. Zhang (Aug. 2025), The National High School Journal of Science. Captures state deltas, applies bucketed error bounding to smooth minor jitter, and compresses runs with RLE.", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    add_card(s8, Inches(5.10), Inches(3.90), Inches(4.40), Inches(1.28), fill=WHITE, border=BORDER_TAN, radius=0.05)
    tf8b = add_tb(s8, Inches(5.28), Inches(4.00), Inches(4.04), Inches(1.10))
    add_para(tf8b, "STRENGTH: SPARSE MUTATION (0%-15%)", 10, True, DARK_GREEN, space_before=0)
    add_para(tf8b, "When <=15% of game state changes, long runs of unchanged zeros remain intact. Total update latency is 12.60 ms (0%) to 112.30 ms (15%), saving >726 ms.", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    add_card(s8, Inches(5.10), Inches(5.35), Inches(4.40), Inches(1.30), fill=SOFT_RUST_BG, border=RUST, radius=0.05)
    tf8c = add_tb(s8, Inches(5.28), Inches(5.45), Inches(4.04), Inches(1.12))
    add_para(tf8c, "LIMITATION: RUN FRAGMENTATION AT 60%", 10, True, RUST, space_before=0)
    add_para(tf8c, "Heavy mutation breaks contiguous zero runs into scattered non-zero symbols. Patch size balloons to 8.90 MiB (746.6 ms transfer + 42.2 ms compute = 788.8 ms).", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    set_notes(s8, (
        "Slide 8 details our first technique: Error-Bounded Delta-RLE, from K. Zhang (Aug 2025).\n\n"
        "The pipeline extracts the delta between the previous and current 10 MiB state, applies bucketed error "
        "bounding, and runs RLE to collapse consecutive repeated values.\n\n"
        "This works wonderfully when little changes—at 0% to 15% mutation, long zero runs keep the patch under "
        "1.12 MiB and total time under 113 ms. However, RLE strictly depends on repetition. When 60% of the state "
        "mutates, those runs shatter, causing the patch to balloon to 8.90 MiB and leaving only 50.06 ms of savings."
    ))

    # ========================================================================
    # SLIDE 9: 07 - TECHNIQUE 2: RIFD-DLT HYBRID
    # ========================================================================
    s9 = new_section_slide(
        prs, 7, "TECHNIQUE: RIFD-DLT HYBRID",
        "Value-space rounding before delta keeps patches compact",
        "Value-space rounding achieves a 2.90 MiB patch and 14.5 ms compute at 60% mutation.",
        9, title_size=28
    )

    add_card(s9, Inches(0.5), Inches(2.35), Inches(4.35), Inches(4.30), fill=WHITE, border=BORDER_TAN, radius=0.04)
    add_tb(s9, Inches(0.72), Inches(2.48), Inches(3.9), Inches(0.32), "RIFD-DLT HYBRID ARCHITECTURE", 10.5, True, DARK_GREEN)

    rifd_steps = [
        ("1. Value-Space Rounding", "Round state values first to reduce entropy & distinct symbols", SOFT_GREEN_BG, DARK_GREEN),
        ("2. Delta Computation", "Compute difference over rounded values (far fewer changes)", SOFT_GREEN_BG, DARK_GREEN),
        ("3. Division / DLT Encoding", "Apply division transform to produce dense compact tokens", SOFT_GREEN_BG, DARK_GREEN),
        ("4. Compact Output Patch", "0.01 MiB @ 0%  ->  0.28 MiB @ 15%  ->  2.90 MiB @ 60%", DARK_GREEN, WHITE),
    ]
    for idx, (st_t, st_d, bg, tc) in enumerate(rifd_steps):
        y = Inches(2.90 + idx * 0.92)
        add_card(s9, Inches(0.72), y, Inches(3.90), Inches(0.74), fill=bg, border=MED_GREEN if idx < 3 else None, radius=0.08)
        tf = add_tb(s9, Inches(0.84), y + Inches(0.06), Inches(3.66), Inches(0.62))
        add_para(tf, st_t, 10.5, True, tc, space_before=0)
        d_col = LIGHT_GREEN if idx == 3 else DARK_GRAY
        add_para(tf, st_d, 9.2, False, d_col, space_before=2, line_spacing=1.12)
        if idx < 3:
            dn = s9.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(2.58), y + Inches(0.75), Inches(0.18), Inches(0.15))
            dn.fill.solid()
            dn.fill.fore_color.rgb = DARK_GREEN
            dn.line.fill.background()

    add_card(s9, Inches(5.10), Inches(2.35), Inches(4.40), Inches(1.38), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.05)
    tf9a = add_tb(s9, Inches(5.28), Inches(2.45), Inches(4.04), Inches(1.20))
    add_para(tf9a, "HOW IT WORKS & SOURCE", 10, True, DARK_GREEN, space_before=0)
    add_para(tf9a, "Based on M. Al Qerom (Int. Journal of Data and Stream Processing). Performs value-space rounding before delta computation and division encoding rather than compressing raw unrounded bytes.", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    add_card(s9, Inches(5.10), Inches(3.90), Inches(4.40), Inches(1.28), fill=WHITE, border=BORDER_TAN, radius=0.05)
    tf9b = add_tb(s9, Inches(5.28), Inches(4.00), Inches(4.04), Inches(1.10))
    add_para(tf9b, "WHY ROUNDING FIRST WINS", 10, True, DARK_GREEN, space_before=0)
    add_para(tf9b, "Rounding prior to delta extraction eliminates minor floating-point noise and leaves far fewer distinct values for the encoder—dramatically reducing both patch size and compute complexity.", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    add_card(s9, Inches(5.10), Inches(5.35), Inches(4.40), Inches(1.30), fill=WIN_ROW_BG, border=DARK_GREEN, radius=0.05)
    tf9c = add_tb(s9, Inches(5.28), Inches(5.45), Inches(4.04), Inches(1.12))
    add_para(tf9c, "WORST-CASE RESILIENCE (60% MUTATION)", 10, True, DARK_GREEN, space_before=0)
    add_para(tf9c, "Even at 60% mutation, RIFD-DLT sends only 2.90 MiB (vs. 8.90 MiB for Delta-RLE) and spends just 14.5 ms on compute—delivering 257.8 ms total latency (-69.3%).", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    set_notes(s9, (
        "Slide 9 explains RIFD-DLT Hybrid, based on M. Al Qerom's work.\n\n"
        "Unlike Delta-RLE, which computes raw deltas first and relies on repetition, RIFD-DLT rounds values in "
        "value space before computing the delta and applying division encoding.\n\n"
        "Because rounding suppresses minor noise and collapses the alphabet of distinct delta values, the resulting "
        "patch stays compact—only 2.90 MiB at 60% mutation compared to 8.90 MiB for Delta-RLE—and compute stays "
        "under 15 ms (14.5 ms at 60%), giving 257.8 ms total time."
    ))

    # ========================================================================
    # SLIDE 10: 08 - TECHNIQUE 3: TURBOQUANT OVER DELTA
    # ========================================================================
    s10 = new_section_slide(
        prs, 8, "TECHNIQUE: TURBOQUANT OVER DELTA",
        "Polar rotation, QJL sketch, and 4-bit vector quantization",
        "Produces a fixed 4.20 MiB patch at every mutation level, but ~6 s of compute makes it ~8x slower than baseline.",
        10, title_size=28
    )

    add_card(s10, Inches(0.5), Inches(2.35), Inches(4.35), Inches(4.30), fill=WHITE, border=BORDER_TAN, radius=0.04)
    add_tb(s10, Inches(0.72), Inches(2.48), Inches(3.9), Inches(0.32), "TURBOQUANT OVER DELTA ARCHITECTURE", 10.5, True, DARK_GREEN)

    tq_steps = [
        ("1. Delta State Vector", "Treat 10.00 MiB delta state as high-dimensional vector", ALT_ROW, DARK_GRAY),
        ("2. Random Polar Rotation", "Apply orthogonal random rotation across vector blocks", SOFT_RUST_BG, RUST),
        ("3. QJL Sketch + 4-bit VQ", "Quantized Johnson-Lindenstrauss sketch + 4-bit quantization", SOFT_RUST_BG, RUST),
        ("4. Constant Output Patch", "Always 4.20 MiB (0%, 15%, 60%)  |  ~6,000-6,420 ms compute", RUST, WHITE),
    ]
    for idx, (st_t, st_d, bg, tc) in enumerate(tq_steps):
        y = Inches(2.90 + idx * 0.92)
        add_card(s10, Inches(0.72), y, Inches(3.90), Inches(0.74), fill=bg, border=RUST if idx in (1, 2) else BORDER_TAN, radius=0.08)
        tf = add_tb(s10, Inches(0.84), y + Inches(0.06), Inches(3.66), Inches(0.62))
        add_para(tf, st_t, 10.5, True, tc, space_before=0)
        d_col = WHITE if idx == 3 else DARK_GRAY
        add_para(tf, st_d, 9.2, False, d_col, space_before=2, line_spacing=1.12)
        if idx < 3:
            dn = s10.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(2.58), y + Inches(0.75), Inches(0.18), Inches(0.15))
            dn.fill.solid()
            dn.fill.fore_color.rgb = RUST
            dn.line.fill.background()

    add_card(s10, Inches(5.10), Inches(2.35), Inches(4.40), Inches(1.38), fill=ALT_ROW, border=BORDER_TAN, radius=0.05)
    tf10a = add_tb(s10, Inches(5.28), Inches(2.45), Inches(4.04), Inches(1.20))
    add_para(tf10a, "HOW IT WORKS & SOURCE", 10, True, DARK_GREEN, space_before=0)
    add_para(tf10a, "From Zandieh, Daliri, Hadian & Mirrokni (ICLR 2026, arXiv:2504.19874). Combines polar rotation with QJL sketching and 4-bit vector quantization.", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    add_card(s10, Inches(5.10), Inches(3.90), Inches(4.40), Inches(1.28), fill=WHITE, border=BORDER_TAN, radius=0.05)
    tf10b = add_tb(s10, Inches(5.28), Inches(4.00), Inches(4.04), Inches(1.10))
    add_para(tf10b, "MUTATION-INVARIANT 4.20 MiB PAYLOAD", 10, True, DARK_GREEN, space_before=0)
    add_para(tf10b, "Because 4-bit quantization compresses the full vector representation regardless of sparsity, patch size stays fixed at 4.20 MiB (352.3 ms transfer) at 0%, 15%, and 60%.", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    add_card(s10, Inches(5.10), Inches(5.35), Inches(4.40), Inches(1.30), fill=SOFT_RUST_BG, border=RUST, radius=0.05)
    tf10c = add_tb(s10, Inches(5.28), Inches(5.45), Inches(4.04), Inches(1.12))
    add_para(tf10c, "TOOL-WORKLOAD MISMATCH (~6.4 s COMPUTE)", 10, True, RUST, space_before=0)
    add_para(tf10c, "Not a flaw in the paper—TurboQuant targets large high-dimensional tensors where memory is the bottleneck. For real-time 10 MiB snapshots, 6,420 ms compute ruins latency.", 10.5, False, DARK_GRAY, space_before=4, line_spacing=1.22)

    set_notes(s10, (
        "Slide 10 examines TurboQuant over Delta, from Zandieh, Daliri, Hadian, and Mirrokni (ICLR 2026).\n\n"
        "It applies polar random rotation, a QJL sketch, and 4-bit vector quantization. Because quantization encodes "
        "the entire vector representation regardless of how little changed, the patch is always 4.20 MiB (352.3 ms "
        "transfer).\n\n"
        "However, the rotation and QJL steps cost around 6 seconds per update (5,980 to 6,420 ms). This is not a "
        "flaw in the algorithm itself—it is a mismatch of tool and job. TurboQuant is designed for memory-bound "
        "high-dimensional ML tensors, whereas game state synchronization is strictly compute-and-latency bound."
    ))

    # ========================================================================
    # SLIDE 11: 09 - EXPERIMENTAL SETUP & PROTOCOL
    # ========================================================================
    s11 = new_section_slide(
        prs, 9, "EXPERIMENTAL SETUP",
        "Controlled benchmark: 10.00 MiB state on a 100 Mbps link",
        "Four-step protocol evaluates 0% to 60% state mutation against the 838.86 ms uncompressed baseline.",
        11, title_size=28
    )

    # Left: Dark Green Baseline Hero Card
    add_card(s11, Inches(0.5), Inches(2.35), Inches(4.15), Inches(4.30), fill=DARK_GREEN, border=None, radius=0.05)
    tf11 = add_tb(s11, Inches(0.75), Inches(2.52), Inches(3.65), Inches(0.32), "FULL RESEND BASELINE", 10.5, True, LIGHT_GREEN)
    eq_p = add_card(s11, Inches(0.75), Inches(2.90), Inches(3.65), Inches(0.86), fill=RGBColor(18, 52, 44), border=MED_GREEN, radius=0.08)
    tf_e = add_tb(s11, Inches(0.88), Inches(2.98), Inches(3.40), Inches(0.70))
    add_para(tf_e, "T = T_encode + T_transfer + T_decode", 10.5, True, WHITE, "Courier New", 0)
    add_para(tf_e, "T_baseline = 838.86 ms  |  win if T < 838.86 ms", 9.5, True, RGBColor(244, 211, 130), "Courier New", 6)

    kpis = [
        ("10.00 MiB", "fixed game state patch size"),
        ("100 Mbps", "controlled network link bandwidth"),
        ("838.86 ms", "full resend total time (0.00 ms compute)"),
    ]
    for idx, (val, lbl) in enumerate(kpis):
        y = Inches(3.96 + idx * 0.72)
        add_tb(s11, Inches(0.75), y, Inches(1.45), Inches(0.45), val, 18, True, RGBColor(244, 211, 130) if idx == 2 else WHITE, "Georgia")
        add_tb(s11, Inches(2.25), y + Inches(0.06), Inches(2.25), Inches(0.42), lbl, 10, False, LIGHT_GREEN, "Arial")

    add_tb(s11, Inches(0.75), Inches(6.14), Inches(3.65), Inches(0.40),
           "Mutation level = share of state changed between updates (0% to 60%).",
           9.2, False, LIGHT_GREEN, "Arial")

    # Right: 4 Numbered Protocol Cards
    steps11 = [
        ("1", "Fix", "Hold state payload constant at one 10.00 MiB binary snapshot over a 100 Mbps link."),
        ("2", "Mutate", "Vary state mutation across 0%, 5%, 15%, 30%, 40%, and 60% (TurboQuant sampled at 0%, 15%, 60%)."),
        ("3", "Time", "Measure patch size (MiB), network transfer time (ms), and combined compute (encode + decode, ms)."),
        ("4", "Compare", "Compute end-to-end latency T and net milliseconds saved vs. the 838.86 ms uncompressed full resend."),
    ]
    for idx, (num, st_name, st_desc) in enumerate(steps11):
        y = Inches(2.35 + idx * 1.10)
        add_card(s11, Inches(4.92), y, Inches(4.58), Inches(0.95), fill=WHITE, border=BORDER_TAN, radius=0.06)
        circ = s11.shapes.add_shape(MSO_SHAPE.OVAL, Inches(5.12), y + Inches(0.24), Inches(0.46), Inches(0.46))
        circ.fill.solid()
        circ.fill.fore_color.rgb = MED_GREEN
        circ.line.fill.background()
        ctf = circ.text_frame
        ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
        ctf.text = num
        ctf.paragraphs[0].font.size = Pt(13)
        ctf.paragraphs[0].font.bold = True
        ctf.paragraphs[0].font.color.rgb = WHITE
        ctf.paragraphs[0].alignment = PP_ALIGN.CENTER

        tf = add_tb(s11, Inches(5.72), y + Inches(0.11), Inches(3.64), Inches(0.76))
        add_para(tf, st_name, 12, True, DARK_GREEN, space_before=0)
        add_para(tf, st_desc, 10, False, DARK_GRAY, space_before=3, line_spacing=1.18)

    set_notes(s11, (
        "Slide 11 summarizes our experimental setup and evaluation protocol.\n\n"
        "On the left, our full-resend baseline sends an uncompressed 10.00 MiB state patch over a 100 Mbps link, "
        "taking 838.86 ms with zero compute. Any candidate wins only if its combined encode, transfer, and decode "
        "time is strictly below 838.86 ms.\n\n"
        "On the right is our four-step protocol: fix the 10.00 MiB patch and 100 Mbps link; sweep mutation from "
        "0% to 60% (with TurboQuant sampled at 0%, 15%, and 60%); record transfer and combined compute times; "
        "and compare net latency saved against 838.86 ms."
    ))

    # ========================================================================
    # SLIDE 12: 10 - RESULTS: ERROR-BOUNDED DELTA-RLE
    # ========================================================================
    s12 = new_section_slide(
        prs, 10, "RESULTS: ERROR-BOUNDED DELTA-RLE",
        "Fast on sparse updates, near breakdown at 60% mutation",
        "At 60% mutation: 8.90 MiB patch, 746.6 ms transfer + 42.2 ms compute = 788.8 ms (+50.06 ms saved).",
        12, title_size=28
    )

    # Left: Full 0%-60% table
    tbl12 = s12.shapes.add_table(8, 6, Inches(0.5), Inches(2.35), Inches(4.55), Inches(3.55)).table
    style_table(
        tbl12,
        [0.68, 0.78, 0.78, 0.73, 0.78, 0.80],
        ["Mut.", "Patch", "Trans.", "Comp.", "Total", "Saved"],
        [
            ["Base", "10.00 MiB", "838.86", "0.00", "838.86", "Ref."],
            ["0%", "0.01 MiB", "0.50", "12.10", "12.60", "+826.26"],
            ["5%", "0.38 MiB", "31.80", "14.80", "46.60", "+792.26"],
            ["15%", "1.12 MiB", "93.90", "18.40", "112.30", "+726.56"],
            ["30%", "2.45 MiB", "205.60", "24.10", "229.70", "+609.16"],
            ["40%", "3.90 MiB", "327.10", "31.50", "358.60", "+480.26"],
            ["60%", "8.90 MiB", "746.60", "42.20", "788.80", "+50.06"],
        ],
        aligns=[PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=8.8, header_size=9.0
    )

    # Bottom-left insight card
    add_card(s12, Inches(0.5), Inches(6.02), Inches(4.55), Inches(0.72), fill=SOFT_RUST_BG, border=RUST, radius=0.06)
    tf12 = add_tb(s12, Inches(0.64), Inches(6.08), Inches(4.28), Inches(0.60))
    add_para(tf12, "60% Mutation: 788.8 ms (-6.0% vs baseline)  |  Near Breakdown", 9.5, True, RUST, space_before=0)
    add_para(tf12, "All times in ms. Heavy mutation breaks RLE runs, shrinking savings to +50.06 ms.", 8.8, False, DARK_GRAY, space_before=2)

    # Right: Matplotlib Chart
    add_card(s12, Inches(5.20), Inches(2.35), Inches(4.30), Inches(4.39), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s12.shapes.add_picture(os.path.join(CHART_DIR, "chart_delta_rle.png"), Inches(5.26), Inches(2.68), width=Inches(4.18))
    add_tb(s12, Inches(5.32), Inches(6.18), Inches(4.06), Inches(0.42),
           "Patch grows 890x from 0.01 MiB (0%) to 8.90 MiB (60%).",
           9.0, False, MUTED_GRAY, align=PP_ALIGN.CENTER)

    set_notes(s12, (
        "Slide 12 presents the full results for Error-Bounded Delta-RLE.\n\n"
        "At low mutation, it performs very well: 12.60 ms at 0%, 46.60 ms at 5%, and 112.30 ms at 15% mutation. "
        "However, as mutation climbs past 30%, performance degrades rapidly.\n\n"
        "At 60% mutation, the patch reaches 8.90 MiB—nearly the size of the original 10 MiB file—requiring "
        "746.6 ms to transfer plus 42.2 ms compute, totaling 788.8 ms. That saves only 50.06 ms (6.0%) over full resend."
    ))

    # ========================================================================
    # SLIDE 13: 11 - RESULTS: RIFD-DLT HYBRID
    # ========================================================================
    s13 = new_section_slide(
        prs, 11, "RESULTS: RIFD-DLT HYBRID",
        "Consistently fast at every level — saving 581 ms at 60%",
        "RIFD-DLT achieves 257.8 ms total at 60% mutation (243.3 ms transfer + 14.5 ms compute, -69.3% vs baseline).",
        13, title_size=28
    )

    tbl13 = s13.shapes.add_table(7, 6, Inches(0.5), Inches(2.35), Inches(4.55), Inches(3.55)).table
    style_table(
        tbl13,
        [0.65, 0.80, 0.78, 0.72, 0.78, 0.82],
        ["Mut.", "Patch", "Trans.", "Comp.", "Total", "Saved"],
        [
            ["0%", "0.01 MiB", "0.50", "6.20", "6.70", "+832.16"],
            ["5%", "0.12 MiB", "10.10", "7.40", "17.50", "+821.36"],
            ["15%", "0.28 MiB", "23.50", "8.20", "31.70", "+807.16"],
            ["30%", "0.62 MiB", "52.00", "9.80", "61.80", "+777.06"],
            ["40%", "1.05 MiB", "88.10", "11.20", "99.30", "+739.56"],
            ["60%", "2.90 MiB", "243.30", "14.50", "257.80", "+581.06"],
        ],
        aligns=[PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=9.0, header_size=9.0, highlight_row=6
    )

    add_card(s13, Inches(0.5), Inches(6.02), Inches(4.55), Inches(0.72), fill=WIN_ROW_BG, border=DARK_GREEN, radius=0.06)
    tf13 = add_tb(s13, Inches(0.64), Inches(6.08), Inches(4.28), Inches(0.60))
    add_para(tf13, "WINNER @ 60%: 257.8 ms (-69.3% vs baseline)  |  STABLE", 9.5, True, DARK_GREEN, space_before=0)
    add_para(tf13, "All times in ms. Compute stays <=14.50 ms; patch is 3.1x smaller than Delta-RLE.", 8.8, False, DARK_GRAY, space_before=2)

    add_card(s13, Inches(5.20), Inches(2.35), Inches(4.30), Inches(4.39), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s13.shapes.add_picture(os.path.join(CHART_DIR, "chart_rifd_dlt.png"), Inches(5.26), Inches(2.68), width=Inches(4.18))
    add_tb(s13, Inches(5.32), Inches(6.18), Inches(4.06), Inches(0.42),
           "Sub-100 ms up to 40% mutation; 257.8 ms even at 60% stress test.",
           9.0, False, DARK_GREEN, align=PP_ALIGN.CENTER)

    set_notes(s13, (
        "Slide 13 presents the results for RIFD-DLT Hybrid, our clear winner.\n\n"
        "From 0% through 40% mutation, total end-to-end latency remains under 100 ms—just 6.70 ms at 0%, 31.70 ms "
        "at 15%, and 99.30 ms at 40%.\n\n"
        "At the 60% worst-case stress test, RIFD-DLT sends only 2.90 MiB in 243.3 ms with just 14.5 ms of "
        "compute, totaling 257.8 ms. Compared to the 838.86 ms baseline, that saves 581.06 ms—a 69.3% reduction "
        "in end-to-end latency, and 3x faster than Delta-RLE."
    ))

    # ========================================================================
    # SLIDE 14: 12 - RESULTS: TURBOQUANT OVER DELTA
    # ========================================================================
    s14 = new_section_slide(
        prs, 12, "RESULTS: TURBOQUANT OVER DELTA",
        "Small 4.20 MiB payload, prohibitive ~6 s compute bill",
        "TurboQuant spends 6,420 ms compute at 60% (6,772.3 ms total, +707%) — unsuitable for live updates.",
        14, title_size=28
    )

    # Top: Clean 4-row table
    tbl14 = s14.shapes.add_table(4, 7, Inches(0.5), Inches(2.32), Inches(9.0), Inches(1.70)).table
    style_table(
        tbl14,
        [0.95, 1.05, 1.15, 1.35, 1.35, 1.45, 1.70],
        ["Mutation", "Patch Size", "Transfer", "Compute", "Total Time", "Net Saved", "Status"],
        [
            ["0%", "4.20 MiB", "352.30 ms", "5,980.00 ms", "6,332.30 ms", "-5,493.44 ms", "Compute Bottleneck"],
            ["15%", "4.20 MiB", "352.30 ms", "6,110.00 ms", "6,462.30 ms", "-5,623.44 ms", "Compute Bottleneck"],
            ["60%", "4.20 MiB", "352.30 ms", "6,420.00 ms", "6,772.30 ms", "-5,933.44 ms", "SEVERE LOSS (+707%)"],
        ],
        aligns=[PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.CENTER],
        font_size=9.5, header_size=9.5
    )

    # Bottom Left: Chart
    add_card(s14, Inches(0.5), Inches(4.16), Inches(5.30), Inches(2.58), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s14.shapes.add_picture(os.path.join(CHART_DIR, "chart_turboquant.png"), Inches(0.62), Inches(4.24), width=Inches(4.96))

    # Bottom Right: Analysis Card
    add_card(s14, Inches(5.96), Inches(4.16), Inches(3.54), Inches(2.58), fill=SOFT_RUST_BG, border=RUST, radius=0.05)
    tf14 = add_tb(s14, Inches(6.14), Inches(4.28), Inches(3.18), Inches(2.36))
    add_para(tf14, "WHY SMALLEST PATCH != FASTEST", 10.5, True, RUST, space_before=0)
    add_para(tf14, "• Fixed 4.20 MiB patch ignores mutation sparsity (352.3 ms wire time).", 9.8, False, DARK_GRAY, space_before=8, line_spacing=1.2)
    add_para(tf14, "• Random polar rotation + QJL steps spend 5.98-6.42 s on compute per update.", 9.8, False, DARK_GRAY, space_before=6, line_spacing=1.2)
    add_para(tf14, "• 6,772.3 ms total is ~8.1x slower than sending the 10 MiB file uncompressed.", 9.8, True, RUST, space_before=6, line_spacing=1.2)

    set_notes(s14, (
        "Slide 14 shows the experimental results for TurboQuant over Delta across 0%, 15%, and 60% mutation.\n\n"
        "Notice that the patch size is completely invariant at 4.20 MiB, taking 352.3 ms over the 100 Mbps link. "
        "However, compute time is 5,980 ms at 0%, 6,110 ms at 15%, and 6,420 ms at 60%, bringing total time at "
        "60% mutation to 6,772.3 ms—a net loss of 5,933.44 ms (+707% worse than baseline).\n\n"
        "This proves that optimizing patch size alone without accounting for compute cost leads to severe regressions."
    ))

    # ========================================================================
    # SLIDE 15: 13 - COMPARATIVE ANALYSIS (0%-60% Curve + 60% Split + Summary Table)
    # ========================================================================
    s15 = new_section_slide(
        prs, 13, "COMPARATIVE ANALYSIS",
        "All techniques side by side: RIFD-DLT wins at every level",
        "60% results: RIFD-DLT 257.8 ms, Delta-RLE 788.8 ms, Full Resend 838.86 ms, TurboQuant 6,772.3 ms.",
        15, title_size=28
    )

    # Left: Comparative line chart (0%-60%)
    add_card(s15, Inches(0.5), Inches(2.32), Inches(4.55), Inches(4.42), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s15.shapes.add_picture(os.path.join(CHART_DIR, "chart_comparative_curves.png"), Inches(0.56), Inches(2.50), width=Inches(4.42))
    add_tb(s15, Inches(0.56), Inches(6.34), Inches(4.42), Inches(0.32),
           "TurboQuant (6,332-6,772.3 ms) is 7-8x above baseline (omitted from axis).",
           8.3, False, RUST, align=PP_ALIGN.CENTER)

    # Right Top: 60% Transfer + Compute stacked bar chart
    add_card(s15, Inches(5.20), Inches(2.32), Inches(4.30), Inches(2.32), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s15.shapes.add_picture(os.path.join(CHART_DIR, "chart_60pct_breakdown.png"), Inches(5.26), Inches(2.37), width=Inches(4.18))

    # Right Bottom: Exact 60% Mutation Summary Table
    tbl15 = s15.shapes.add_table(5, 6, Inches(5.20), Inches(4.76), Inches(4.30), Inches(1.98)).table
    style_table(
        tbl15,
        [1.00, 0.64, 0.68, 0.66, 0.68, 0.64],
        ["60% Mut.", "Patch", "Trans.", "Comp.", "Total", "vs Base"],
        [
            ["Full Resend", "10.0 MiB", "838.86", "0 ms", "838.86", "—"],
            ["Delta-RLE", "8.90 MiB", "746.6", "42.2", "788.8", "-6.0%"],
            ["RIFD-DLT", "2.90 MiB", "243.3", "14.5", "257.8", "-69.3%"],
            ["TurboQuant", "4.20 MiB", "352.3", "6420", "6772.3", "+707%"],
        ],
        aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=8.2, header_size=8.2, highlight_row=3
    )

    set_notes(s15, (
        "Slide 15 brings all four options side by side.\n\n"
        "On the left chart, across 0% to 60% mutation, RIFD-DLT remains comfortably below the 838.86 ms baseline "
        "the entire way. Delta-RLE starts fast at 12.60 ms but climbs steeply toward the baseline, reaching 788.8 ms "
        "at 60%. TurboQuant sits between 6,332.3 ms and 6,772.3 ms—seven to eight times higher—so it is kept off the main axis.\n\n"
        "On the right, the 60% breakdown chart and summary table confirm the exact numbers: Full resend 838.86 ms, "
        "Delta-RLE 788.8 ms, RIFD-DLT 257.8 ms, and TurboQuant 6,772.3 ms."
    ))

    # ========================================================================
    # SLIDE 16: 14 - KEY INSIGHTS & IMPLEMENTATION STATUS
    # ========================================================================
    s16 = new_section_slide(
        prs, 14, "KEY INSIGHTS & IMPLEMENTATION STATUS",
        "Four research findings and current 60% build progress",
        "The best compressor wins after adding compute time back in; core benchmarks are 60% complete.",
        16, title_size=28
    )

    # 2x2 Key Insight KPI Cards (y = 2.30 .. 5.16)
    insights = [
        ("+581 ms", "Delta with rounding wins everywhere",
         "RIFD-DLT is fastest at every mutation level: 257.8 ms vs. 838.86 ms even at 60%.", DARK_GREEN, WIN_ROW_BG),
        ("8.90 MiB", "Run-length encoding needs repetition",
         "Heavy mutation breaks runs, inflating Delta-RLE patch size and saving only 50.06 ms at 60%.", RUST, SOFT_RUST_BG),
        ("2.90 MiB", "Round first, then delta",
         "At 60% RIFD-DLT sends 2.90 MiB vs. 8.90 MiB, with 14.5 ms compute vs. 42.2 ms.", DARK_GREEN, SOFT_GREEN_BG),
        ("~6.4 s", "Smallest patch is not the fastest",
         "TurboQuant keeps 4.20 MiB at every level but spends 6,420 ms on compute (~8x baseline).", RUST, SOFT_RUST_BG),
    ]
    cw16, ch16 = 4.38, 1.32
    for idx, (metric, headline, desc, accent, bg) in enumerate(insights):
        col = idx % 2
        row = idx // 2
        x = Inches(0.5 + col * (cw16 + 0.24))
        y = Inches(2.30 + row * (ch16 + 0.16))
        add_card(s16, x, y, Inches(cw16), Inches(ch16), fill=WHITE, border=BORDER_TAN, radius=0.05)
        pill = add_card(s16, x + Inches(0.14), y + Inches(0.16), Inches(1.22), Inches(0.46), fill=bg, border=accent, radius=0.14)
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        ptf.text = metric
        ptf.paragraphs[0].font.size = Pt(14)
        ptf.paragraphs[0].font.bold = True
        ptf.paragraphs[0].font.color.rgb = accent
        ptf.paragraphs[0].font.name = "Georgia"
        ptf.paragraphs[0].alignment = PP_ALIGN.CENTER

        add_tb(s16, x + Inches(1.48), y + Inches(0.16), Inches(2.76), Inches(0.42), headline, 10.5, True, DARK_GREEN)
        add_tb(s16, x + Inches(0.14), y + Inches(0.70), Inches(4.10), Inches(0.54), desc, 9.5, False, DARK_GRAY, line_spacing=1.18)

    # Bottom: Implementation Progress Tracker (y = 5.26 .. 6.72)
    add_card(s16, Inches(0.5), Inches(5.26), Inches(9.0), Inches(1.46), fill=WHITE, border=BORDER_TAN, radius=0.04)
    add_tb(s16, Inches(0.70), Inches(5.36), Inches(8.60), Inches(0.28), "IMPLEMENTATION STATUS (60% COMPLETE)", 10, True, DARK_GREEN)

    # Segmented Progress Bar (width = 8.60 in -> 60% = 5.16, 10% = 0.86, 30% = 2.58)
    segs = [
        (5.16, DARK_GREEN, "60% Complete", WHITE),
        (0.86, MED_GREEN, "10%", WHITE),
        (2.58, TAN, "30% Planned", DARK_GRAY),
    ]
    sx = 0.70
    for sw, sfill, slbl, stc in segs:
        seg = s16.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(5.68), Inches(sw), Inches(0.28))
        seg.fill.solid()
        seg.fill.fore_color.rgb = sfill
        seg.line.color.rgb = WHITE
        seg.line.width = Pt(1)
        stf = seg.text_frame
        stf.vertical_anchor = MSO_ANCHOR.MIDDLE
        stf.text = slbl
        stf.paragraphs[0].font.size = Pt(8.5)
        stf.paragraphs[0].font.bold = True
        stf.paragraphs[0].font.color.rgb = stc
        stf.paragraphs[0].alignment = PP_ALIGN.CENTER
        sx += sw

    cols16 = [
        ("DONE (60%):", "Delta-RLE, RIFD-DLT, TurboQuant encoders; 100 Mbps benchmark & 0-60% harness.", DARK_GREEN),
        ("IN PROGRESS (10%):", "TurboQuant compute profiling; finer mutation sweeps.", MED_GREEN),
        ("PLANNED (30%):", "Live WAN testing & adaptive selector in Cloud Arena.", MUTED_GRAY),
    ]
    for idx, (lbl, txt, col) in enumerate(cols16):
        cx = Inches(0.70 + idx * 2.90)
        tf = add_tb(s16, cx, Inches(6.04), Inches(2.78), Inches(0.62))
        add_para(tf, lbl, 8.8, True, col, space_before=0)
        add_para(tf, txt, 8.6, False, DARK_GRAY, space_before=2, line_spacing=1.15)

    set_notes(s16, (
        "Slide 16 distills our four core research insights alongside our current 60% implementation status.\n\n"
        "First, RIFD-DLT wins at every mutation level, saving 581 ms at 60%. Second, Delta-RLE needs repetition, "
        "so heavy mutation inflates its patch to 8.90 MiB. Third, rounding before delta cuts both patch size (2.90 vs "
        "8.90 MiB) and compute (14.5 vs 42.2 ms). Fourth, TurboQuant proves that smallest patch size does not equal "
        "fastest update.\n\n"
        "On implementation status: 60% is complete (all three algorithms and the 100 Mbps 0-60% benchmark harness), "
        "10% is in progress (compute profiling), and 30% is planned (real network testing and Cloud Arena integration)."
    ))

    # ========================================================================
    # SLIDE 17: 15 - RECOMMENDATIONS, LIMITATIONS & FUTURE WORK
    # ========================================================================
    s17 = new_section_slide(
        prs, 15, "RECOMMENDATIONS & LIMITATIONS",
        "What we would ship, study boundaries, and future scope",
        "Deploy RIFD-DLT as primary, keep Delta-RLE as <15% fallback, skip TurboQuant, and validate on live networks.",
        17, title_size=28
    )

    # Left Column: What We'd Ship (3 numbered cards) + Demo Flow Strip
    add_tb(s17, Inches(0.5), Inches(2.26), Inches(4.55), Inches(0.28), "DEPLOYMENT RECOMMENDATIONS (WHAT WE'D SHIP)", 10, True, DARK_GREEN)
    recs = [
        ("1", "Use RIFD-DLT as Primary", "Fastest at every mutation level; saves 581.06 ms (-69.3%) even at 60% mutation.", DARK_GREEN, WIN_ROW_BG),
        ("2", "Keep Delta-RLE as Fallback", "Excellent under 15% mutation (<=112.3 ms), but marginal past 40%; fall back above 40%.", MED_GREEN, WHITE),
        ("3", "Skip TurboQuant for Live Sync", "~6.4 s compute alone is 8x slower than baseline. Reserve for memory-bound tensors.", RUST, SOFT_RUST_BG),
    ]
    for idx, (num, r_title, r_desc, accent, bg) in enumerate(recs):
        y = Inches(2.60 + idx * 1.12)
        add_card(s17, Inches(0.5), y, Inches(4.55), Inches(0.98), fill=bg, border=accent if idx != 1 else BORDER_TAN, radius=0.06)
        c = s17.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.66), y + Inches(0.25), Inches(0.46), Inches(0.46))
        c.fill.solid()
        c.fill.fore_color.rgb = accent
        c.line.fill.background()
        c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.text_frame.text = num
        c.text_frame.paragraphs[0].font.size = Pt(12)
        c.text_frame.paragraphs[0].font.bold = True
        c.text_frame.paragraphs[0].font.color.rgb = WHITE
        c.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        tf = add_tb(s17, Inches(1.24), y + Inches(0.10), Inches(3.68), Inches(0.80))
        add_para(tf, r_title, 11, True, DARK_GREEN if idx != 2 else RUST, space_before=0)
        add_para(tf, r_desc, 9.5, False, DARK_GRAY, space_before=3, line_spacing=1.16)

    # Demo flow strip at bottom-left
    add_card(s17, Inches(0.5), Inches(5.96), Inches(4.55), Inches(0.76), fill=ALT_ROW, border=BORDER_TAN, radius=0.06)
    tf17d = add_tb(s17, Inches(0.64), Inches(6.02), Inches(4.28), Inches(0.64))
    add_para(tf17d, "LIVE DEMO BENCHMARK FLOW (60% MUTATION)", 9.0, True, DARK_GREEN, space_before=0)
    add_para(tf17d, "10 MiB State  ->  Baseline 838.86 ms  ->  Delta-RLE 788.8 ms  ->  RIFD-DLT 257.8 ms  ->  TQ 6,772.3 ms", 8.8, False, DARK_GRAY, "Courier New", space_before=4)

    # Right Column: Study Limitations & Future Enhancements
    add_tb(s17, Inches(5.30), Inches(2.26), Inches(4.20), Inches(0.28), "LIMITATIONS & FUTURE ENHANCEMENTS", 10, True, DARK_GREEN)
    add_card(s17, Inches(5.30), Inches(2.60), Inches(4.20), Inches(2.42), fill=WHITE, border=BORDER_TAN, radius=0.05)
    tf17l = add_tb(s17, Inches(5.46), Inches(2.70), Inches(3.88), Inches(2.24))
    add_para(tf17l, "STUDY LIMITATIONS", 9.8, True, RUST, space_before=0)
    lims = [
        "One patch size: All tests use a single 10.00 MiB state patch.",
        "One link speed: Measured on a controlled 100 Mbps link only.",
        "Mutation range: Tested 0% to 60% state mutation.",
        "TurboQuant sampled: Evaluated at 0%, 15%, and 60% only.",
        "Domain mismatch: TurboQuant targets large memory-bound tensors.",
    ]
    for lm in lims:
        add_para(tf17l, f"• {lm}", 9.2, False, DARK_GRAY, space_before=4, line_spacing=1.14)

    add_card(s17, Inches(5.30), Inches(5.16), Inches(4.20), Inches(1.56), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.05)
    tf17f = add_tb(s17, Inches(5.46), Inches(5.26), Inches(3.88), Inches(1.38))
    add_para(tf17f, "FUTURE WORK", 9.8, True, DARK_GREEN, space_before=0)
    futs = [
        "Vary patch sizes (1-100 MiB) and link speeds (10 Mbps-1 Gbps).",
        "Test on real WAN jitter/packet loss and live game state traces.",
        "Build adaptive selector (RIFD-DLT default, Delta-RLE when sparse).",
    ]
    for ft in futs:
        add_para(tf17f, f"-> {ft}", 9.2, False, DARK_GRAY, space_before=4, line_spacing=1.14)

    set_notes(s17, (
        "Slide 17 outlines our engineering recommendations, study limitations, and next steps.\n\n"
        "What we would ship: first, use RIFD-DLT as the primary compressor because it wins at every mutation level "
        "and saves 581 ms at 60%. Second, keep Delta-RLE as a lightweight fallback below 15% mutation. Third, skip "
        "TurboQuant for live synchronization due to its 6-second compute bill.\n\n"
        "We also explicitly bound our claims: all measurements reflect one 10.00 MiB patch on a 100 Mbps link across "
        "0-60% mutation, with TurboQuant sampled at 0%, 15%, and 60%. Future work will test varied link speeds, "
        "real WAN conditions, and adaptive selection."
    ))

    # ========================================================================
    # SLIDE 18: 16 - CONCLUSION, REFERENCES & THANK YOU
    # ========================================================================
    s18 = new_section_slide(
        prs, 16, "CONCLUSION & REFERENCES",
        "Total latency—not patch size—determines the winner",
        "RIFD-DLT achieves 257.8 ms (-69.3% vs 838.86 ms baseline) at 60% mutation — recommended for Cloud Arena.",
        18, title_size=28
    )

    # Top Dark Green Conclusion Banner + 3 KPI Badges
    add_card(s18, Inches(0.5), Inches(2.32), Inches(9.0), Inches(1.40), fill=DARK_GREEN, border=None, radius=0.05)
    tf18c = add_tb(s18, Inches(0.75), Inches(2.44), Inches(4.95), Inches(1.16))
    add_para(tf18c, "CONCLUSION", 9.5, True, LIGHT_GREEN, space_before=0)
    add_para(tf18c, "The best compressor is the one that wins after you add the compute time back in. RIFD-DLT Hybrid delivers the fastest end-to-end state synchronization across 0%-60% mutation.", 11.2, False, WHITE, space_before=5, line_spacing=1.22)

    badges18 = [
        ("838.86 ms", "Full Resend Baseline"),
        ("257.8 ms", "RIFD-DLT @ 60%"),
        ("-69.3%", "Latency Reduction"),
    ]
    for idx, (bv, bl) in enumerate(badges18):
        bx = Inches(5.88 + idx * 1.15)
        add_card(s18, bx, Inches(2.53), Inches(1.07), Inches(0.98), fill=RGBColor(18, 52, 44), border=MED_GREEN, radius=0.08)
        btf = add_tb(s18, bx + Inches(0.03), Inches(2.65), Inches(1.01), Inches(0.78))
        add_para(btf, bv, 11.5, True, RGBColor(244, 211, 130) if idx > 0 else WHITE, "Georgia", 0, PP_ALIGN.CENTER)
        add_para(btf, bl, 7.8, False, LIGHT_GREEN, "Arial", 6, PP_ALIGN.CENTER, 1.12)

    # Middle: References [1], [2], [3] verbatim from original presentation
    add_tb(s18, Inches(0.5), Inches(3.84), Inches(9.0), Inches(0.28), "REFERENCES", 10.5, True, DARK_GREEN)
    refs = [
        ("1", "K. Zhang, \"Error-Bounded Delta-RLE,\" The National High School Journal of Science, Aug. 2025.", 0.46),
        ("2", "M. Al Qerom, \"RIFD-DLT Hybrid,\" International Journal of Data and Stream Processing.", 0.46),
        ("3", "A. Zandieh, M. Daliri, M. Hadian, and V. Mirrokni, \"TurboQuant,\" International Conference on Learning Representations (ICLR), 2026, arXiv:2504.19874.", 0.62),
    ]
    ry = 4.16
    for rnum, rtxt, rh in refs:
        add_card(s18, Inches(0.5), Inches(ry), Inches(9.0), Inches(rh), fill=WHITE, border=BORDER_TAN, radius=0.06)
        add_badge(s18, Inches(0.62), Inches(ry + (rh - 0.30) / 2), Inches(0.32), Inches(0.30), rnum, fill=MED_GREEN, text_color=WHITE, size=10)
        add_tb(s18, Inches(1.06), Inches(ry + 0.09), Inches(8.30), Inches(rh - 0.14), rtxt, 9.8, False, DARK_GRAY, line_spacing=1.18)
        ry += rh + 0.08

    # Bottom: Thank You Banner
    add_card(s18, Inches(0.5), Inches(6.02), Inches(9.0), Inches(0.70), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.06)
    add_tb(s18, Inches(0.75), Inches(6.10), Inches(5.5), Inches(0.50), "Thank You — Questions Welcome", 19, True, DARK_GREEN, "Georgia")
    add_tb(s18, Inches(6.35), Inches(6.18), Inches(2.90), Inches(0.36),
           "P.Lokesh  |  K.Ravi Kiran  |  R. Deekshith", 9.5, True, MUTED_GRAY, "Arial", PP_ALIGN.RIGHT)

    set_notes(s18, (
        "To conclude: the takeaway in one line is that the best compressor is the one that wins after you add "
        "compute time back in.\n\n"
        "Across our evaluation of 10.00 MiB game state updates on a 100 Mbps link, RIFD-DLT Hybrid achieves "
        "257.8 ms even at 60% mutation—saving 581.06 ms or 69.3% over the 838.86 ms full resend—compared to "
        "788.8 ms for Error-Bounded Delta-RLE and 6,772.3 ms for TurboQuant over Delta.\n\n"
        "Our three primary references are Zhang (2025), Al Qerom, and Zandieh et al. (ICLR 2026). "
        "Thank you for your time, and we are happy to take your questions."
    ))

    prs.save(OUT_PPTX)
    print(f"Saved complete 18-slide presentation to: {OUT_PPTX}")


if __name__ == "__main__":
    main()
