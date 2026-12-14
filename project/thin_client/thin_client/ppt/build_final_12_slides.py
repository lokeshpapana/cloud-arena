"""
Complete 12-Slide Cloud Arena Presentation - AlignAI Style
Strictly 12 slides (01 / 12 to 12 / 12) preserving:
- Exact AlignAI visual identity (#FAF8F3 cream, #1A473C dark green, #4C796D, #B85C44 rust, Georgia + Arial)
- Slide 1 presenter details from Cloud_Arena_Complete_AlignAI_Style.pptx
- All original equations, 0%-60% mutation sweeps, exact 60% results (838.86, 788.8, 257.8, 6772.3 ms)
- All charts, diagrams, references [1]-[3], and speaker notes for all 12 slides.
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

TOTAL_SLIDES = 12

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
    slide.notes_slide.notes_text_frame.text = text.strip()


def set_cell_margins(cell, left=0.09, right=0.09, top=0.05, bottom=0.05):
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


def add_takeaway(slide, text, slide_num):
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
    nb.text_frame.text = f"{slide_num:02d} / {TOTAL_SLIDES}"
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
                elif "SEVERE" in val or (val.startswith("-") and "ms" in val) or val.startswith("+707"):
                    p.font.bold = True
                    p.font.color.rgb = RUST
                elif val.startswith("+") and "ms" in val:
                    p.font.bold = True
                    p.font.color.rgb = DARK_GREEN
                else:
                    p.font.color.rgb = DARK_GRAY


def main():
    # Load Slide 1 from original uploaded file to preserve user's exact Title Slide
    src = Presentation(SRC_PPTX)
    # Remove slides 2-6 from the copied Presentation XML cleanly, keeping Slide 1 intact
    prs = Presentation(SRC_PPTX)
    while len(prs.slides) > 1:
        rId = prs.slides._sldIdLst[-1].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[-1]

    # ========================================================================
    # SLIDE 1 (01 / 12): Title Slide (Preserved from Cloud_Arena_Complete_AlignAI_Style.pptx)
    # ========================================================================
    s1 = prs.slides[0]
    for sh in s1.shapes:
        if sh.name == "TextBox 20":
            sh.left = Inches(8.90)
            sh.width = Inches(0.60)
            sh.text_frame.text = f"01 / {TOTAL_SLIDES}"
            p = sh.text_frame.paragraphs[0]
            p.font.size = Pt(9)
            p.font.color.rgb = DARK_GRAY
            p.font.name = "Arial"
            p.alignment = PP_ALIGN.RIGHT
    set_notes(s1, (
        "Welcome everyone. Today we present Cloud Arena, our End Semester Review project on "
        "low-bandwidth data transfer optimization for real-time multiplayer gaming.\n\n"
        "Our central question is not which compressor creates the smallest file, but which scheme gets "
        "a 10 MiB game state update across a 100 Mbps link and decoded fastest end-to-end.\n\n"
        "A plain full resend costs 838.86 ms. We benchmark Error-Bounded Delta-RLE, RIFD-DLT Hybrid, "
        "and TurboQuant over Delta up to 60% state mutation."
    ))

    # ========================================================================
    # SLIDE 2 (02 / 12): 01 - AIM, OBJECTIVES & PROBLEM DEFINITION
    # ========================================================================
    s2 = new_section_slide(
        prs, 1, "AIM, OBJECTIVES & PROBLEM DEFINITION",
        "Beating the 838.86 ms full-resend baseline for 10 MiB updates",
        "Compressing deltas lowers wire time, but total latency T = T_encode + T_transfer + T_decode must beat 838.86 ms.",
        2, title_size=28
    )

    # Left Column: Aim, Domain & Objectives
    add_card(s2, Inches(0.5), Inches(2.28), Inches(4.45), Inches(3.48), fill=WHITE, border=BORDER_TAN, radius=0.04)
    tf2l = add_tb(s2, Inches(0.68), Inches(2.38), Inches(4.10), Inches(3.28))
    add_para(tf2l, "AIM & RESEARCH DOMAIN", 10, True, DARK_GREEN, space_before=0)
    add_para(tf2l, "Design and evaluate a low-bandwidth transfer system using compression and delta encoding across cloud gaming, data compression, and real-time synchronization.", 10, False, DARK_GRAY, space_before=4, line_spacing=1.18)
    add_para(tf2l, "PRIMARY OBJECTIVES", 10, True, DARK_GREEN, space_before=10)
    objs = [
        "O1: Apply 3 compression schemes to 10.00 MiB state patches.",
        "O2: Transfer only changed state across 0%-60% mutation.",
        "O3: Measure full pipeline (encode + transfer + decode) at 100 Mbps.",
        "O4: Beat the 838.86 ms uncompressed full-resend baseline.",
    ]
    for ob in objs:
        add_para(tf2l, ob, 9.6, False, DARK_GRAY, space_before=4, line_spacing=1.15)

    # Right Column: Two Pulling Forces (Full Resend vs Delta + Compression)
    add_card(s2, Inches(5.15), Inches(2.28), Inches(4.35), Inches(1.66), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.05)
    tf2r1 = add_tb(s2, Inches(5.33), Inches(2.38), Inches(3.98), Inches(1.48))
    add_para(tf2r1, "FULL RESEND BASELINE (UNCOMPRESSED)", 10, True, DARK_GREEN, space_before=0)
    add_para(tf2r1, "• Sends the entire 10.00 MiB patch on every update.", 9.8, False, DARK_GRAY, space_before=5)
    add_para(tf2r1, "• Fixed 838.86 ms cost at 100 Mbps with zero compute.", 9.8, False, DARK_GRAY, space_before=4)
    add_para(tf2r1, "• Wastes bandwidth whenever most of the state is unchanged.", 9.8, False, DARK_GRAY, space_before=4)

    add_card(s2, Inches(5.15), Inches(4.10), Inches(4.35), Inches(1.66), fill=SOFT_RUST_BG, border=RUST, radius=0.05)
    tf2r2 = add_tb(s2, Inches(5.33), Inches(4.20), Inches(3.98), Inches(1.48))
    add_para(tf2r2, "COMPRESSION + DELTA TRANSFER", 10, True, RUST, space_before=0)
    add_para(tf2r2, "• Sends only what changed in a smaller delta patch.", 9.8, False, DARK_GRAY, space_before=5)
    add_para(tf2r2, "• Adds encode and decode compute time on sender & receiver.", 9.8, False, DARK_GRAY, space_before=4)
    add_para(tf2r2, "• Key insight: smallest patch != fastest update if compute is huge.", 9.8, True, RUST, space_before=4)

    # Bottom Equation Banner
    add_card(s2, Inches(0.5), Inches(5.92), Inches(9.0), Inches(0.80), fill=DARK_GREEN, border=None, radius=0.07)
    tf_eq = add_tb(s2, Inches(0.75), Inches(6.00), Inches(5.6), Inches(0.64),
                   "T = T_encode + T_transfer + T_decode", size=15, bold=True, color=WHITE, font="Courier New")
    add_para(tf_eq, "Why file size alone is wrong: TurboQuant sends 4.20 MiB yet spends ~6 s on compute.", size=9.2, color=LIGHT_GREEN, font="Arial", space_before=3)
    add_tb(s2, Inches(6.45), Inches(6.10), Inches(2.85), Inches(0.42),
           "Goal: T < 838.86 ms", size=14, bold=True, color=RGBColor(244, 211, 130), font="Courier New", align=PP_ALIGN.RIGHT)

    set_notes(s2, (
        "Slide 2 establishes our aim, research domain, objectives, and core problem formulation.\n\n"
        "Our domain spans cloud gaming, low-bandwidth networking, compression algorithms, and real-time state "
        "synchronization. A naive full resend sends all 10.00 MiB every update, costing 838.86 ms on a 100 Mbps link.\n\n"
        "Compression and delta transfer shrink the payload, but introduce encoding and decoding overhead. "
        "Our governing equation is T = T_encode + T_transfer + T_decode, and we win only when T < 838.86 ms. "
        "File size alone is misleading—as we will see with TurboQuant, a small 4.20 MiB patch can still lose badly."
    ))

    # ========================================================================
    # SLIDE 3 (03 / 12): 02 - LITERATURE REVIEW & RESEARCH GAP
    # ========================================================================
    s3 = new_section_slide(
        prs, 2, "LITERATURE REVIEW & RESEARCH GAP",
        "Prior compression schemes lack end-to-end timing under heavy churn",
        "Three core methods evaluated alongside foundational LZ77/Rsync/VQ theory across 0%-60% mutation.",
        3, title_size=26
    )

    # Top: Core 3 Papers Table (y = 2.24 .. 4.42)
    tbl3 = s3.shapes.add_table(4, 3, Inches(0.5), Inches(2.24), Inches(9.0), Inches(2.14)).table
    style_table(
        tbl3,
        [2.7, 3.0, 3.3],
        ["TECHNIQUE & REFERENCE", "CORE PIPELINE", "STUDY OUTCOME & RELEVANCE"],
        [
            [
                "Error-Bounded Delta-RLE\nK. Zhang (Aug. 2025), NHSJS",
                "Delta extraction + bucketed error bounding + run-length encoding",
                "12.60 ms (0%) -> 788.80 ms (60%). Relies on repetition in delta data."
            ],
            [
                "RIFD-DLT Hybrid\nM. Al Qerom (2025), IJDSP",
                "Value-space rounding + delta computation + division (DLT)",
                "6.70 ms (0%) -> 257.80 ms (60%). Rounding shrinks distinct symbols."
            ],
            [
                "TurboQuant over Delta\nZandieh et al. (ICLR 2026)",
                "Polar rotation + QJL sketch + 4-bit vector quantization",
                "Fixed 4.20 MiB patch; 6,332-6,772.3 ms total. Built for ML tensors."
            ]
        ],
        font_size=9.2, header_size=9.5
    )

    # Foundational literature strip (y = 4.46 .. 4.92)
    add_card(s3, Inches(0.5), Inches(4.46), Inches(9.0), Inches(0.46), fill=ALT_ROW, border=BORDER_TAN, radius=0.08)
    add_tb(s3, Inches(0.66), Inches(4.53), Inches(8.68), Inches(0.32),
           "Foundational Context:  LZ77/LZ78 (Ziv & Lempel 1977/78)  |  Vector Quantization (Lloyd 1982)  |  LZW (Welch 1984)  |  Rsync Delta (Tridgell 1996)  |  Gaming Latency (Bharambe 2008)",
           size=8.6, bold=True, color=DARK_GRAY, align=PP_ALIGN.CENTER)

    # Bottom: 2-Column Research Gap & Contribution (y = 5.04 .. 6.74)
    add_card(s3, Inches(0.5), Inches(5.04), Inches(4.38), Inches(1.70), fill=SOFT_RUST_BG, border=RUST, radius=0.05)
    tf3g = add_tb(s3, Inches(0.68), Inches(5.12), Inches(4.02), Inches(1.54))
    add_para(tf3g, "THE RESEARCH GAP", 10, True, RUST, space_before=0)
    add_para(tf3g, "• Existing schemes target scientific arrays, images, or large tensors—optimizing file size alone.", 9.4, False, DARK_GRAY, space_before=4, line_spacing=1.15)
    add_para(tf3g, "• Prior delta work assumes low (<20%) mutation rather than heavy 60% live game churn.", 9.4, False, DARK_GRAY, space_before=3, line_spacing=1.15)
    add_para(tf3g, "• No like-for-like study measured total latency once encode + decode compute is added back.", 9.4, False, DARK_GRAY, space_before=3, line_spacing=1.15)

    add_card(s3, Inches(5.12), Inches(5.04), Inches(4.38), Inches(1.70), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.05)
    tf3c = add_tb(s3, Inches(5.30), Inches(5.12), Inches(4.02), Inches(1.54))
    add_para(tf3c, "OUR CONTRIBUTION", 10, True, DARK_GREEN, space_before=0)
    add_para(tf3c, "• Controlled timing study comparing Delta-RLE, RIFD-DLT, and TurboQuant on 10.00 MiB files.", 9.4, False, DARK_GRAY, space_before=4, line_spacing=1.15)
    add_para(tf3c, "• Systematic 0%-60% mutation sweep on a 100 Mbps link against the 838.86 ms baseline.", 9.4, False, DARK_GRAY, space_before=3, line_spacing=1.15)
    add_para(tf3c, "• Clear deployment criteria proving total time—not patch size—governs real-time sync.", 9.4, False, DARK_GRAY, space_before=3, line_spacing=1.15)

    set_notes(s3, (
        "Slide 3 covers the literature review and research gap.\n\n"
        "The table summarizes the three evaluated algorithms: K. Zhang's Error-Bounded Delta-RLE (2025), "
        "M. Al Qerom's RIFD-DLT Hybrid, and Zandieh et al.'s TurboQuant (ICLR 2026), built upon foundational work "
        "by Ziv and Lempel, Lloyd, Welch, Tridgell and Mackerras, and Bharambe et al.\n\n"
        "The gap: prior studies targeted scientific data or large ML tensors and assumed sparse updates. "
        "Our contribution is a controlled, like-for-like end-to-end timing study up to 60% mutation against "
        "the 838.86 ms full-resend baseline."
    ))

    # ========================================================================
    # SLIDE 4 (04 / 12): 03 - METHODOLOGY: PIPELINE & TECHNIQUE ARCHITECTURES
    # ========================================================================
    s4 = new_section_slide(
        prs, 3, "METHODOLOGY: PIPELINE & TECHNIQUES",
        "End-to-end transfer pipeline and internal compressor stages",
        "Every candidate runs inside the same 5-stage timed pipeline: T = T_encode + T_transfer + T_decode.",
        4, title_size=28
    )

    stages = [
        ("1. Previous State", "Last synced\n10.00 MiB snapshot", SOFT_GREEN_BG, DARK_GREEN),
        ("2. Delta Transfer", "Find modified\nstate regions", SOFT_GREEN_BG, DARK_GREEN),
        ("3. Compression", "Shrink delta via\ncandidate scheme", SOFT_GREEN_BG, DARK_GREEN),
        ("4. 100 Mbps Link", "Transmit patch\nover wire", SOFT_GREEN_BG, DARK_GREEN),
        ("5. Decode & Apply", "Rebuild state\non receiver", DARK_GREEN, WHITE),
    ]
    box_w, gap_w = 1.62, 0.22
    for idx, (st_title, st_desc, bg_col, txt_col) in enumerate(stages):
        x = Inches(0.5 + idx * (box_w + gap_w))
        add_card(s4, x, Inches(2.26), Inches(box_w), Inches(0.96), fill=bg_col, border=MED_GREEN if idx < 4 else None, radius=0.08)
        tf = add_tb(s4, x + Inches(0.06), Inches(2.33), Inches(box_w - 0.12), Inches(0.84))
        add_para(tf, st_title, 9.8, True, txt_col, space_before=0, align=PP_ALIGN.CENTER)
        sub_col = LIGHT_GREEN if idx == 4 else DARK_GRAY
        add_para(tf, st_desc, 8.6, False, sub_col, space_before=4, align=PP_ALIGN.CENTER, line_spacing=1.12)
        if idx < 4:
            arr = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(box_w + 0.03), Inches(2.64), Inches(0.16), Inches(0.18))
            arr.fill.solid()
            arr.fill.fore_color.rgb = MED_GREEN
            arr.line.fill.background()

    add_card(s4, Inches(0.5), Inches(3.32), Inches(9.0), Inches(0.40), fill=ALT_ROW, border=BORDER_TAN, radius=0.10)
    add_tb(s4, Inches(0.65), Inches(3.38), Inches(8.70), Inches(0.28),
           "Full Resend Baseline Bypass:  Skips stages 1-3  ->  Sends all 10.00 MiB uncompressed  ->  838.86 ms (0.00 ms compute)",
           size=9.5, bold=True, color=SLATE, align=PP_ALIGN.CENTER)

    # 3 Detailed Technique Architecture Cards below (y = 3.84 .. 6.74)
    tech_cards = [
        (
            "1. Error-Bounded Delta-RLE", "K. Zhang (Aug. 2025)", RUST, SOFT_RUST_BG,
            ["Step 1: Byte-wise state delta", "Step 2: Bucketed error bounding", "Step 3: Run-length encoding (RLE)"],
            "Fast when sparse (0.01 MiB @ 0%), but 60% churn breaks runs -> 8.90 MiB."
        ),
        (
            "2. RIFD-DLT Hybrid", "M. Al Qerom (2025)", DARK_GREEN, WIN_ROW_BG,
            ["Step 1: Value-space rounding", "Step 2: Delta over rounded vals", "Step 3: Division / DLT encoding"],
            "Rounding first collapses symbols -> 2.90 MiB patch & 14.5 ms compute @ 60%."
        ),
        (
            "3. TurboQuant over Delta", "Zandieh et al. (ICLR 2026)", SLATE, ALT_ROW,
            ["Step 1: Polar random rotation", "Step 2: QJL sketch projection", "Step 3: 4-bit vector quantization"],
            "Fixed 4.20 MiB patch at all rates, but ~6 s rotation + QJL compute overhead."
        ),
    ]
    cw = 2.86
    for idx, (t_name, t_src, accent, pill_bg, steps_list, summary) in enumerate(tech_cards):
        x = Inches(0.5 + idx * (cw + 0.21))
        add_card(s4, x, Inches(3.84), Inches(cw), Inches(2.90), fill=WHITE, border=BORDER_TAN, radius=0.05)
        bar = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(3.84), Inches(cw), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()

        tf = add_tb(s4, x + Inches(0.14), Inches(3.98), Inches(cw - 0.28), Inches(0.62))
        add_para(tf, t_name, 11, True, DARK_GREEN, space_before=0)
        add_para(tf, t_src, 8.8, True, MUTED_GRAY, space_before=2)

        for s_idx, s_txt in enumerate(steps_list):
            sy = Inches(4.62 + s_idx * 0.44)
            add_card(s4, x + Inches(0.14), sy, Inches(cw - 0.28), Inches(0.36), fill=pill_bg, border=BORDER_TAN, radius=0.10)
            add_tb(s4, x + Inches(0.20), sy + Inches(0.06), Inches(cw - 0.40), Inches(0.24), s_txt, 9.0, True, DARK_GRAY, align=PP_ALIGN.CENTER)

        add_tb(s4, x + Inches(0.14), Inches(5.98), Inches(cw - 0.28), Inches(0.68), summary, 9.0, False, accent if idx != 2 else DARK_GRAY, line_spacing=1.15)

    set_notes(s4, (
        "Slide 4 shows our end-to-end transfer pipeline and the internal stages of each evaluated compressor.\n\n"
        "Every scheme operates inside the same 5-stage pipeline from previous state to decoded state over a 100 Mbps "
        "link, whereas full resend bypasses delta and compression and sends all 10.00 MiB in 838.86 ms.\n\n"
        "Below are the internal mechanics: Delta-RLE relies on RLE runs after bucketed error; RIFD-DLT rounds "
        "values before delta and division, keeping symbols few and compute low; TurboQuant applies polar rotation, "
        "QJL sketching, and 4-bit vector quantization, yielding a fixed 4.20 MiB patch at ~6 s compute cost."
    ))

    # ========================================================================
    # SLIDE 5 (05 / 12): 04 - EXPERIMENTAL SETUP & PROTOCOL
    # ========================================================================
    s5 = new_section_slide(
        prs, 4, "EXPERIMENTAL SETUP",
        "Controlled benchmark: 10.00 MiB state on a 100 Mbps link",
        "Four-step protocol evaluates 0% to 60% state mutation against the 838.86 ms uncompressed baseline.",
        5, title_size=28
    )

    add_card(s5, Inches(0.5), Inches(2.35), Inches(4.15), Inches(4.30), fill=DARK_GREEN, border=None, radius=0.05)
    add_tb(s5, Inches(0.75), Inches(2.52), Inches(3.65), Inches(0.32), "FULL RESEND BASELINE", 10.5, True, LIGHT_GREEN)
    add_card(s5, Inches(0.75), Inches(2.90), Inches(3.65), Inches(0.86), fill=RGBColor(18, 52, 44), border=MED_GREEN, radius=0.08)
    tf_e = add_tb(s5, Inches(0.88), Inches(2.98), Inches(3.40), Inches(0.70))
    add_para(tf_e, "T = T_encode + T_transfer + T_decode", 10.5, True, WHITE, "Courier New", 0)
    add_para(tf_e, "T_baseline = 838.86 ms  |  win if T < 838.86 ms", 9.5, True, RGBColor(244, 211, 130), "Courier New", 6)

    for idx, (val, lbl) in enumerate([
        ("10.00 MiB", "fixed game state patch size"),
        ("100 Mbps", "controlled network link bandwidth"),
        ("838.86 ms", "full resend total time (0.00 ms compute)"),
    ]):
        y = Inches(3.96 + idx * 0.72)
        add_tb(s5, Inches(0.75), y, Inches(1.45), Inches(0.45), val, 18, True, RGBColor(244, 211, 130) if idx == 2 else WHITE, "Georgia")
        add_tb(s5, Inches(2.25), y + Inches(0.06), Inches(2.25), Inches(0.42), lbl, 10, False, LIGHT_GREEN, "Arial")

    add_tb(s5, Inches(0.75), Inches(6.14), Inches(3.65), Inches(0.40),
           "Mutation level = share of state changed between updates (0% to 60%).",
           9.2, False, LIGHT_GREEN, "Arial")

    steps5 = [
        ("1", "Fix", "Hold state payload constant at one 10.00 MiB binary snapshot over a 100 Mbps link."),
        ("2", "Mutate", "Vary state mutation across 0%, 5%, 15%, 30%, 40%, and 60% (TurboQuant sampled at 0%, 15%, 60%)."),
        ("3", "Time", "Measure patch size (MiB), network transfer time (ms), and combined compute (encode + decode, ms)."),
        ("4", "Compare", "Compute end-to-end latency T and net milliseconds saved vs. the 838.86 ms uncompressed full resend."),
    ]
    for idx, (num, st_name, st_desc) in enumerate(steps5):
        y = Inches(2.35 + idx * 1.10)
        add_card(s5, Inches(4.92), y, Inches(4.58), Inches(0.95), fill=WHITE, border=BORDER_TAN, radius=0.06)
        circ = s5.shapes.add_shape(MSO_SHAPE.OVAL, Inches(5.12), y + Inches(0.24), Inches(0.46), Inches(0.46))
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

        tf = add_tb(s5, Inches(5.72), y + Inches(0.11), Inches(3.64), Inches(0.76))
        add_para(tf, st_name, 12, True, DARK_GREEN, space_before=0)
        add_para(tf, st_desc, 10, False, DARK_GRAY, space_before=3, line_spacing=1.18)

    set_notes(s5, (
        "Slide 5 summarizes our experimental setup and evaluation protocol.\n\n"
        "On the left, our full-resend baseline sends 10.00 MiB uncompressed over 100 Mbps in 838.86 ms with zero "
        "compute. Any candidate wins only if its combined encode, transfer, and decode latency is below 838.86 ms.\n\n"
        "On the right is our 4-step protocol: fix patch size and link speed, sweep mutation from 0% to 60% "
        "(sampling TurboQuant at 0%, 15%, and 60%), time transfer and compute, and compare net savings vs. baseline."
    ))

    # ========================================================================
    # SLIDE 6 (06 / 12): 05 - RESULTS: ERROR-BOUNDED DELTA-RLE
    # ========================================================================
    s6 = new_section_slide(
        prs, 5, "RESULTS: ERROR-BOUNDED DELTA-RLE",
        "Fast on sparse updates, near breakdown at 60% mutation",
        "At 60% mutation: 8.90 MiB patch, 746.6 ms transfer + 42.2 ms compute = 788.8 ms (+50.06 ms saved).",
        6, title_size=28
    )

    tbl6 = s6.shapes.add_table(8, 6, Inches(0.5), Inches(2.35), Inches(4.55), Inches(3.55)).table
    style_table(
        tbl6,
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

    add_card(s6, Inches(0.5), Inches(6.02), Inches(4.55), Inches(0.72), fill=SOFT_RUST_BG, border=RUST, radius=0.06)
    tf6 = add_tb(s6, Inches(0.64), Inches(6.08), Inches(4.28), Inches(0.60))
    add_para(tf6, "60% Mutation: 788.8 ms (-6.0% vs baseline)  |  Near Breakdown", 9.5, True, RUST, space_before=0)
    add_para(tf6, "All times in ms. Heavy mutation breaks RLE runs, shrinking savings to +50.06 ms.", 8.8, False, DARK_GRAY, space_before=2)

    add_card(s6, Inches(5.20), Inches(2.35), Inches(4.30), Inches(4.39), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s6.shapes.add_picture(os.path.join(CHART_DIR, "chart_delta_rle.png"), Inches(5.26), Inches(2.68), width=Inches(4.18))
    add_tb(s6, Inches(5.32), Inches(6.18), Inches(4.06), Inches(0.42),
           "Patch grows 890x from 0.01 MiB (0%) to 8.90 MiB (60%).",
           9.0, False, MUTED_GRAY, align=PP_ALIGN.CENTER)

    set_notes(s6, (
        "Slide 6 presents the full results for Error-Bounded Delta-RLE.\n\n"
        "At low mutation, it is fast: 12.60 ms at 0%, 46.60 ms at 5%, and 112.30 ms at 15%. As mutation climbs "
        "past 30%, performance degrades rapidly because run-length encoding depends on repetition.\n\n"
        "At 60% mutation, the patch balloons to 8.90 MiB (746.6 ms transfer + 42.2 ms compute = 788.8 ms), "
        "saving only 50.06 ms (6.0%) over the 838.86 ms baseline."
    ))

    # ========================================================================
    # SLIDE 7 (07 / 12): 06 - RESULTS: RIFD-DLT HYBRID
    # ========================================================================
    s7 = new_section_slide(
        prs, 6, "RESULTS: RIFD-DLT HYBRID",
        "Consistently fast at every level — saving 581 ms at 60%",
        "RIFD-DLT achieves 257.8 ms total at 60% mutation (243.3 ms transfer + 14.5 ms compute, -69.3% vs baseline).",
        7, title_size=28
    )

    tbl7 = s7.shapes.add_table(7, 6, Inches(0.5), Inches(2.35), Inches(4.55), Inches(3.55)).table
    style_table(
        tbl7,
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

    add_card(s7, Inches(0.5), Inches(6.02), Inches(4.55), Inches(0.72), fill=WIN_ROW_BG, border=DARK_GREEN, radius=0.06)
    tf7 = add_tb(s7, Inches(0.64), Inches(6.08), Inches(4.28), Inches(0.60))
    add_para(tf7, "WINNER @ 60%: 257.8 ms (-69.3% vs baseline)  |  STABLE", 9.5, True, DARK_GREEN, space_before=0)
    add_para(tf7, "All times in ms. Compute stays <=14.50 ms; patch is 3.1x smaller than Delta-RLE.", 8.8, False, DARK_GRAY, space_before=2)

    add_card(s7, Inches(5.20), Inches(2.35), Inches(4.30), Inches(4.39), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s7.shapes.add_picture(os.path.join(CHART_DIR, "chart_rifd_dlt.png"), Inches(5.26), Inches(2.68), width=Inches(4.18))
    add_tb(s7, Inches(5.32), Inches(6.18), Inches(4.06), Inches(0.42),
           "Sub-100 ms up to 40% mutation; 257.8 ms even at 60% stress test.",
           9.0, False, DARK_GREEN, align=PP_ALIGN.CENTER)

    set_notes(s7, (
        "Slide 7 presents the results for RIFD-DLT Hybrid, the clear winner.\n\n"
        "From 0% through 40% mutation, total end-to-end latency stays under 100 ms—6.70 ms at 0%, 31.70 ms at 15%, "
        "and 99.30 ms at 40%.\n\n"
        "At 60% mutation, RIFD-DLT sends just 2.90 MiB in 243.3 ms with 14.5 ms compute, totaling 257.8 ms and "
        "saving 581.06 ms (-69.3%) compared to full resend."
    ))

    # ========================================================================
    # SLIDE 8 (08 / 12): 07 - RESULTS: TURBOQUANT OVER DELTA
    # ========================================================================
    s8 = new_section_slide(
        prs, 7, "RESULTS: TURBOQUANT OVER DELTA",
        "Small 4.20 MiB payload, prohibitive ~6 s compute bill",
        "TurboQuant spends 6,420 ms compute at 60% (6,772.3 ms total, +707%) — unsuitable for live updates.",
        8, title_size=28
    )

    tbl8 = s8.shapes.add_table(4, 7, Inches(0.5), Inches(2.32), Inches(9.0), Inches(1.70)).table
    style_table(
        tbl8,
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

    add_card(s8, Inches(0.5), Inches(4.16), Inches(5.30), Inches(2.58), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s8.shapes.add_picture(os.path.join(CHART_DIR, "chart_turboquant.png"), Inches(0.62), Inches(4.24), width=Inches(4.96))

    add_card(s8, Inches(5.96), Inches(4.16), Inches(3.54), Inches(2.58), fill=SOFT_RUST_BG, border=RUST, radius=0.05)
    tf8 = add_tb(s8, Inches(6.14), Inches(4.28), Inches(3.18), Inches(2.36))
    add_para(tf8, "WHY SMALLEST PATCH != FASTEST", 10.5, True, RUST, space_before=0)
    add_para(tf8, "• Fixed 4.20 MiB patch ignores mutation sparsity (352.3 ms wire time).", 9.8, False, DARK_GRAY, space_before=8, line_spacing=1.2)
    add_para(tf8, "• Random polar rotation + QJL steps spend 5.98-6.42 s on compute per update.", 9.8, False, DARK_GRAY, space_before=6, line_spacing=1.2)
    add_para(tf8, "• 6,772.3 ms total is ~8.1x slower than sending the 10 MiB file uncompressed.", 9.8, True, RUST, space_before=6, line_spacing=1.2)

    set_notes(s8, (
        "Slide 8 shows the results for TurboQuant over Delta at 0%, 15%, and 60% mutation.\n\n"
        "The patch stays fixed at 4.20 MiB (352.3 ms transfer), because 4-bit vector quantization ignores sparsity. "
        "However, polar rotation and QJL compute cost 5,980 to 6,420 ms, yielding 6,772.3 ms total at 60% "
        "(+707% worse than full resend).\n\n"
        "This is a tool-workload mismatch: TurboQuant targets memory-bound ML tensors, not time-bound state sync."
    ))

    # ========================================================================
    # SLIDE 9 (09 / 12): 08 - COMPARATIVE ANALYSIS
    # ========================================================================
    s9 = new_section_slide(
        prs, 8, "COMPARATIVE ANALYSIS",
        "All techniques side by side: RIFD-DLT wins at every level",
        "60% results: RIFD-DLT 257.8 ms, Delta-RLE 788.8 ms, Full Resend 838.86 ms, TurboQuant 6,772.3 ms.",
        9, title_size=28
    )

    add_card(s9, Inches(0.5), Inches(2.32), Inches(4.55), Inches(4.42), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s9.shapes.add_picture(os.path.join(CHART_DIR, "chart_comparative_curves.png"), Inches(0.56), Inches(2.50), width=Inches(4.42))
    add_tb(s9, Inches(0.56), Inches(6.34), Inches(4.42), Inches(0.32),
           "TurboQuant (6,332-6,772.3 ms) is 7-8x above baseline (omitted from axis).",
           8.3, False, RUST, align=PP_ALIGN.CENTER)

    add_card(s9, Inches(5.20), Inches(2.32), Inches(4.30), Inches(2.32), fill=WHITE, border=BORDER_TAN, radius=0.04)
    s9.shapes.add_picture(os.path.join(CHART_DIR, "chart_60pct_breakdown.png"), Inches(5.26), Inches(2.37), width=Inches(4.18))

    tbl9 = s9.shapes.add_table(5, 6, Inches(5.20), Inches(4.76), Inches(4.30), Inches(1.98)).table
    style_table(
        tbl9,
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

    set_notes(s9, (
        "Slide 9 compares all four approaches side by side.\n\n"
        "On the left chart across 0%-60% mutation, RIFD-DLT stays far below the 838.86 ms baseline at every level. "
        "Delta-RLE approaches the baseline at 60%, and TurboQuant sits 7-8x higher off the chart.\n\n"
        "On the right, the 60% split chart and table confirm: Full resend 838.86 ms, Delta-RLE 788.8 ms, "
        "RIFD-DLT 257.8 ms (-69.3%), and TurboQuant 6,772.3 ms (+707%)."
    ))

    # ========================================================================
    # SLIDE 10 (10 / 12): 09 - KEY INSIGHTS & IMPLEMENTATION STATUS
    # ========================================================================
    s10 = new_section_slide(
        prs, 9, "KEY INSIGHTS & IMPLEMENTATION STATUS",
        "Four research findings and current 60% build progress",
        "The best compressor wins after adding compute time back in; core benchmarks are 60% complete.",
        10, title_size=28
    )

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
    cw10, ch10 = 4.38, 1.32
    for idx, (metric, headline, desc, accent, bg) in enumerate(insights):
        col, row = idx % 2, idx // 2
        x = Inches(0.5 + col * (cw10 + 0.24))
        y = Inches(2.30 + row * (ch10 + 0.16))
        add_card(s10, x, y, Inches(cw10), Inches(ch10), fill=WHITE, border=BORDER_TAN, radius=0.05)
        pill = add_card(s10, x + Inches(0.14), y + Inches(0.16), Inches(1.22), Inches(0.46), fill=bg, border=accent, radius=0.14)
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        ptf.text = metric
        ptf.paragraphs[0].font.size = Pt(14)
        ptf.paragraphs[0].font.bold = True
        ptf.paragraphs[0].font.color.rgb = accent
        ptf.paragraphs[0].font.name = "Georgia"
        ptf.paragraphs[0].alignment = PP_ALIGN.CENTER

        add_tb(s10, x + Inches(1.48), y + Inches(0.16), Inches(2.76), Inches(0.42), headline, 10.5, True, DARK_GREEN)
        add_tb(s10, x + Inches(0.14), y + Inches(0.70), Inches(4.10), Inches(0.54), desc, 9.5, False, DARK_GRAY, line_spacing=1.18)

    add_card(s10, Inches(0.5), Inches(5.26), Inches(9.0), Inches(1.46), fill=WHITE, border=BORDER_TAN, radius=0.04)
    add_tb(s10, Inches(0.70), Inches(5.36), Inches(8.60), Inches(0.28), "IMPLEMENTATION STATUS (60% COMPLETE)", 10, True, DARK_GREEN)

    sx = 0.70
    for sw, sfill, slbl, stc in [
        (5.16, DARK_GREEN, "60% Complete", WHITE),
        (0.86, MED_GREEN, "10%", WHITE),
        (2.58, TAN, "30% Planned", DARK_GRAY),
    ]:
        seg = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(5.68), Inches(sw), Inches(0.28))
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

    for idx, (lbl, txt, col) in enumerate([
        ("DONE (60%):", "Delta-RLE, RIFD-DLT, TurboQuant encoders; 100 Mbps benchmark & 0-60% harness.", DARK_GREEN),
        ("IN PROGRESS (10%):", "TurboQuant compute profiling; finer mutation sweeps.", MED_GREEN),
        ("PLANNED (30%):", "Live WAN testing & adaptive selector in Cloud Arena.", MUTED_GRAY),
    ]):
        cx = Inches(0.70 + idx * 2.90)
        tf = add_tb(s10, cx, Inches(6.04), Inches(2.78), Inches(0.62))
        add_para(tf, lbl, 8.8, True, col, space_before=0)
        add_para(tf, txt, 8.6, False, DARK_GRAY, space_before=2, line_spacing=1.15)

    set_notes(s10, (
        "Slide 10 summarizes our four key insights and current 60% implementation status.\n\n"
        "RIFD-DLT wins across all mutation levels (+581 ms at 60%), Delta-RLE suffers from run fragmentation (8.90 MiB), "
        "rounding before delta cuts both payload and compute, and TurboQuant proves smallest patch != fastest update.\n\n"
        "On progress: 60% is complete (core algorithms and 0-60% 100 Mbps harness), 10% is in progress (profiling), "
        "and 30% is planned (live WAN evaluation and Cloud Arena integration)."
    ))

    # ========================================================================
    # SLIDE 11 (11 / 12): 10 - RECOMMENDATIONS & LIMITATIONS
    # ========================================================================
    s11 = new_section_slide(
        prs, 10, "RECOMMENDATIONS & LIMITATIONS",
        "What we would ship, study boundaries, and future scope",
        "Deploy RIFD-DLT as primary, keep Delta-RLE as <15% fallback, skip TurboQuant, and validate on live networks.",
        11, title_size=28
    )

    add_tb(s11, Inches(0.5), Inches(2.26), Inches(4.55), Inches(0.28), "DEPLOYMENT RECOMMENDATIONS (WHAT WE'D SHIP)", 10, True, DARK_GREEN)
    recs = [
        ("1", "Use RIFD-DLT as Primary", "Fastest at every mutation level; saves 581.06 ms (-69.3%) even at 60% mutation.", DARK_GREEN, WIN_ROW_BG),
        ("2", "Keep Delta-RLE as Fallback", "Excellent under 15% mutation (<=112.3 ms), but marginal past 40%; fall back above 40%.", MED_GREEN, WHITE),
        ("3", "Skip TurboQuant for Live Sync", "~6.4 s compute alone is 8x slower than baseline. Reserve for memory-bound tensors.", RUST, SOFT_RUST_BG),
    ]
    for idx, (num, r_title, r_desc, accent, bg) in enumerate(recs):
        y = Inches(2.60 + idx * 1.12)
        add_card(s11, Inches(0.5), y, Inches(4.55), Inches(0.98), fill=bg, border=accent if idx != 1 else BORDER_TAN, radius=0.06)
        c = s11.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.66), y + Inches(0.25), Inches(0.46), Inches(0.46))
        c.fill.solid()
        c.fill.fore_color.rgb = accent
        c.line.fill.background()
        c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.text_frame.text = num
        c.text_frame.paragraphs[0].font.size = Pt(12)
        c.text_frame.paragraphs[0].font.bold = True
        c.text_frame.paragraphs[0].font.color.rgb = WHITE
        c.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        tf = add_tb(s11, Inches(1.24), y + Inches(0.10), Inches(3.68), Inches(0.80))
        add_para(tf, r_title, 11, True, DARK_GREEN if idx != 2 else RUST, space_before=0)
        add_para(tf, r_desc, 9.5, False, DARK_GRAY, space_before=3, line_spacing=1.16)

    add_card(s11, Inches(0.5), Inches(5.96), Inches(4.55), Inches(0.76), fill=ALT_ROW, border=BORDER_TAN, radius=0.06)
    tf11d = add_tb(s11, Inches(0.64), Inches(6.02), Inches(4.28), Inches(0.64))
    add_para(tf11d, "LIVE DEMO BENCHMARK FLOW (60% MUTATION)", 9.0, True, DARK_GREEN, space_before=0)
    add_para(tf11d, "10 MiB State  ->  Baseline 838.86 ms  ->  Delta-RLE 788.8 ms  ->  RIFD-DLT 257.8 ms  ->  TQ 6,772.3 ms", 8.8, False, DARK_GRAY, "Courier New", space_before=4)

    add_tb(s11, Inches(5.30), Inches(2.26), Inches(4.20), Inches(0.28), "LIMITATIONS & FUTURE ENHANCEMENTS", 10, True, DARK_GREEN)
    add_card(s11, Inches(5.30), Inches(2.60), Inches(4.20), Inches(2.42), fill=WHITE, border=BORDER_TAN, radius=0.05)
    tf11l = add_tb(s11, Inches(5.46), Inches(2.70), Inches(3.88), Inches(2.24))
    add_para(tf11l, "STUDY LIMITATIONS", 9.8, True, RUST, space_before=0)
    for lm in [
        "One patch size: All tests use a single 10.00 MiB state patch.",
        "One link speed: Measured on a controlled 100 Mbps link only.",
        "Mutation range: Tested 0% to 60% state mutation.",
        "TurboQuant sampled: Evaluated at 0%, 15%, and 60% only.",
        "Domain mismatch: TurboQuant targets large memory-bound tensors.",
    ]:
        add_para(tf11l, f"• {lm}", 9.2, False, DARK_GRAY, space_before=4, line_spacing=1.14)

    add_card(s11, Inches(5.30), Inches(5.16), Inches(4.20), Inches(1.56), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.05)
    tf11f = add_tb(s11, Inches(5.46), Inches(5.26), Inches(3.88), Inches(1.38))
    add_para(tf11f, "FUTURE WORK", 9.8, True, DARK_GREEN, space_before=0)
    for ft in [
        "Vary patch sizes (1-100 MiB) and link speeds (10 Mbps-1 Gbps).",
        "Test on real WAN jitter/packet loss and live game state traces.",
        "Build adaptive selector (RIFD-DLT default, Delta-RLE when sparse).",
    ]:
        add_para(tf11f, f"-> {ft}", 9.2, False, DARK_GRAY, space_before=4, line_spacing=1.14)

    set_notes(s11, (
        "Slide 11 presents our deployment recommendations, limitations, and future work.\n\n"
        "We recommend shipping RIFD-DLT as the primary compressor, keeping Delta-RLE as a sparse-update fallback "
        "under 15%, and skipping TurboQuant for live state sync.\n\n"
        "Our limitations—single 10 MiB patch, 100 Mbps link, 0-60% mutation range, and 3-point TurboQuant sampling—"
        "guide our next phase of testing across variable WAN links and adaptive technique selection."
    ))

    # ========================================================================
    # SLIDE 12 (12 / 12): 11 - CONCLUSION & REFERENCES
    # ========================================================================
    s12 = new_section_slide(
        prs, 11, "CONCLUSION & REFERENCES",
        "Total latency—not patch size—determines the winner",
        "RIFD-DLT achieves 257.8 ms (-69.3% vs 838.86 ms baseline) at 60% mutation — recommended for Cloud Arena.",
        12, title_size=28
    )

    add_card(s12, Inches(0.5), Inches(2.32), Inches(9.0), Inches(1.40), fill=DARK_GREEN, border=None, radius=0.05)
    tf12c = add_tb(s12, Inches(0.75), Inches(2.44), Inches(4.95), Inches(1.16))
    add_para(tf12c, "CONCLUSION", 9.5, True, LIGHT_GREEN, space_before=0)
    add_para(tf12c, "The best compressor is the one that wins after you add the compute time back in. RIFD-DLT Hybrid delivers the fastest end-to-end state synchronization across 0%-60% mutation.", 11.2, False, WHITE, space_before=5, line_spacing=1.22)

    for idx, (bv, bl) in enumerate([
        ("838.86 ms", "Full Resend Baseline"),
        ("257.8 ms", "RIFD-DLT @ 60%"),
        ("-69.3%", "Latency Reduction"),
    ]):
        bx = Inches(5.88 + idx * 1.15)
        add_card(s12, bx, Inches(2.53), Inches(1.07), Inches(0.98), fill=RGBColor(18, 52, 44), border=MED_GREEN, radius=0.08)
        btf = add_tb(s12, bx + Inches(0.03), Inches(2.65), Inches(1.01), Inches(0.78))
        add_para(btf, bv, 11.5, True, RGBColor(244, 211, 130) if idx > 0 else WHITE, "Georgia", 0, PP_ALIGN.CENTER)
        add_para(btf, bl, 7.8, False, LIGHT_GREEN, "Arial", 6, PP_ALIGN.CENTER, 1.12)

    add_tb(s12, Inches(0.5), Inches(3.84), Inches(9.0), Inches(0.28), "REFERENCES", 10.5, True, DARK_GREEN)
    refs = [
        ("1", "K. Zhang, \"Error-Bounded Delta-RLE,\" The National High School Journal of Science, Aug. 2025.", 0.46),
        ("2", "M. Al Qerom, \"RIFD-DLT Hybrid,\" International Journal of Data and Stream Processing.", 0.46),
        ("3", "A. Zandieh, M. Daliri, M. Hadian, and V. Mirrokni, \"TurboQuant,\" International Conference on Learning Representations (ICLR), 2026, arXiv:2504.19874.", 0.62),
    ]
    ry = 4.16
    for rnum, rtxt, rh in refs:
        add_card(s12, Inches(0.5), Inches(ry), Inches(9.0), Inches(rh), fill=WHITE, border=BORDER_TAN, radius=0.06)
        add_badge(s12, Inches(0.62), Inches(ry + (rh - 0.30) / 2), Inches(0.32), Inches(0.30), rnum, fill=MED_GREEN, text_color=WHITE, size=10)
        add_tb(s12, Inches(1.06), Inches(ry + 0.09), Inches(8.30), Inches(rh - 0.14), rtxt, 9.8, False, DARK_GRAY, line_spacing=1.18)
        ry += rh + 0.08

    add_card(s12, Inches(0.5), Inches(6.02), Inches(9.0), Inches(0.70), fill=SOFT_GREEN_BG, border=MED_GREEN, radius=0.06)
    add_tb(s12, Inches(0.75), Inches(6.10), Inches(5.5), Inches(0.50), "Thank You — Questions Welcome", 19, True, DARK_GREEN, "Georgia")
    add_tb(s12, Inches(6.35), Inches(6.18), Inches(2.90), Inches(0.36),
           "P.Lokesh  |  K.Ravi Kiran  |  R. Deekshith", 9.5, True, MUTED_GRAY, "Arial", PP_ALIGN.RIGHT)

    set_notes(s12, (
        "In conclusion: the best compressor is the one that wins after you add compute time back in.\n\n"
        "At 60% mutation on a 10.00 MiB patch over 100 Mbps, RIFD-DLT Hybrid delivers 257.8 ms (-69.3% vs the "
        "838.86 ms baseline), outperforming Delta-RLE (788.8 ms) and TurboQuant (6,772.3 ms).\n\n"
        "Our three references are Zhang (2025), Al Qerom, and Zandieh et al. (ICLR 2026). Thank you—we welcome questions."
    ))

    prs.save(OUT_PPTX)
    print(f"Saved complete 12-slide presentation to: {OUT_PPTX}")


if __name__ == "__main__":
    main()
