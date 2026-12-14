"""
FINAL COMPLETE Cloud Arena Presentation - AlignAI Style
All 18 slides with accurate data from ACTUAL_ORIGINAL_DATA.md
Run this script once to generate the complete presentation.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

# Initialize
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# AlignAI color palette
CREAM = RGBColor(250, 248, 243)
DARK_GREEN = RGBColor(26, 71, 60)
RUST = RGBColor(184, 92, 68)
DARK_GRAY = RGBColor(60, 60, 60)
LIGHT_GRAY = RGBColor(180, 180, 180)
TAN = RGBColor(220, 210, 195)
WHITE = RGBColor(255, 255, 255)

# Helper functions
def new_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    return slide

def add_rule(slide, top):
    line = slide.shapes.add_shape(1, Inches(0.5), top, Inches(9), Pt(1))
    line.fill.solid()
    line.fill.fore_color.rgb = LIGHT_GRAY
    line.line.fill.background()

def add_takeaway(slide, text, num):
    add_rule(slide, Inches(6.9))
    
    label = slide.shapes.add_textbox(Inches(0.5), Inches(7.05), Inches(2), Inches(0.3))
    label.text_frame.text = "KEY TAKEAWAY"
    p = label.text_frame.paragraphs[0]
    p.font.size, p.font.bold, p.font.color.rgb, p.font.name = Pt(9), True, DARK_GRAY, "Arial"
    
    text_box = slide.shapes.add_textbox(Inches(2.7), Inches(7.05), Inches(6.3), Inches(0.3))
    text_box.text_frame.text, text_box.text_frame.word_wrap = text, True
    p = text_box.text_frame.paragraphs[0]
    p.font.size, p.font.color.rgb, p.font.name = Pt(9), DARK_GRAY, "Arial"
    
    num_box = slide.shapes.add_textbox(Inches(9.2), Inches(7.05), Inches(0.3), Inches(0.3))
    num_box.text_frame.text = f"{num:02d} / 18"
    p = num_box.text_frame.paragraphs[0]
    p.font.size, p.font.color.rgb, p.font.name, p.alignment = Pt(9), DARK_GRAY, "Arial", PP_ALIGN.RIGHT

def section_slide(num, name, title, takeaway, slide_num):
    slide = new_slide()
    
    header = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.3))
    header.text_frame.text = f"{num:02d} - {name}"
    p = header.text_frame.paragraphs[0]
    p.font.size, p.font.bold, p.font.color.rgb, p.font.name = Pt(10), True, DARK_GRAY, "Arial"
    
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.95), Inches(9), Inches(1))
    title_box.text_frame.text, title_box.text_frame.word_wrap = title, True
    p = title_box.text_frame.paragraphs[0]
    p.font.size, p.font.bold, p.font.color.rgb, p.font.name, p.line_spacing = Pt(32), True, DARK_GREEN, "Georgia", 1.1
    
    add_rule(slide, Inches(2.1))
    add_takeaway(slide, takeaway, slide_num)
    return slide

def add_text(frame, text, size=13, bold=False, color=DARK_GRAY, space=10):
    if len(frame.paragraphs) > 1 or frame.paragraphs[0].text:
        frame.add_paragraph()
    p = frame.paragraphs[len(frame.paragraphs)-1]
    p.text = text
    p.font.size, p.font.bold, p.font.color.rgb, p.font.name = Pt(size), bold, color, "Arial"
    p.space_before, p.line_spacing = Pt(space), 1.3

print("="*70)
print("Building COMPLETE Cloud Arena Presentation - AlignAI Style")
print("="*70)
print("")

# SLIDE 1
print("Building Slide 1/18: Title")
s1 = new_slide()
h1 = s1.shapes.add_textbox(Inches(0.5), Inches(0.6), Inches(9), Inches(0.4))
h1.text_frame.text = "END SEMESTER REVIEW"
h1.text_frame.paragraphs[0].font.size, h1.text_frame.paragraphs[0].font.bold = Pt(10), True
h1.text_frame.paragraphs[0].font.color.rgb, h1.text_frame.paragraphs[0].font.name = DARK_GRAY, "Arial"

t1 = s1.shapes.add_textbox(Inches(0.5), Inches(1.3), Inches(9), Inches(1.5))
t1.text_frame.text = "Cloud Arena"
t1.text_frame.paragraphs[0].font.size, t1.text_frame.paragraphs[0].font.bold = Pt(56), True
t1.text_frame.paragraphs[0].font.color.rgb, t1.text_frame.paragraphs[0].font.name = DARK_GREEN, "Georgia"

sub1 = s1.shapes.add_textbox(Inches(0.5), Inches(3.0), Inches(9), Inches(0.8))
sub1.text_frame.text = "Low bandwidth data transfer optimization: compressing 10 MiB game state files with Delta-RLE, RIFD-DLT and TurboQuant at 100 Mbps."
sub1.text_frame.word_wrap, sub1.text_frame.paragraphs[0].font.size = True, Pt(16)
sub1.text_frame.paragraphs[0].font.color.rgb, sub1.text_frame.paragraphs[0].font.name = DARK_GRAY, "Arial"

for i, (lbl, val) in enumerate([("FACULTY", "Dr. Ullas S"), ("SUBJECT", "Cloud Computing"), ("SUBJECT CODE", "22AIE###")]):
    y = Inches(4.3 + i * 0.35)
    lb = s1.shapes.add_textbox(Inches(0.5), y, Inches(2), Inches(0.3))
    lb.text_frame.text = lbl
    lb.text_frame.paragraphs[0].font.size, lb.text_frame.paragraphs[0].font.bold = Pt(10), True
    lb.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY
    vb = s1.shapes.add_textbox(Inches(2.7), y, Inches(6.8), Inches(0.3))
    vb.text_frame.text, vb.text_frame.paragraphs[0].font.size = val, Pt(10)
    vb.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY

al = s1.shapes.add_textbox(Inches(0.5), Inches(5.45), Inches(2), Inches(0.3))
al.text_frame.text = "PRESENTED BY"
al.text_frame.paragraphs[0].font.size, al.text_frame.paragraphs[0].font.bold = Pt(10), True
al.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY

for i, (name, roll) in enumerate([("N. Jaswanth Sriram", "BL.SC.U4AIE24029"), ("Vijay Akshaj", "BL.SC.U4AIE24033"), ("R. Deekshith", "BL.SC.U4AIE24059")]):
    y = Inches(5.8 + i * 0.3)
    nb = s1.shapes.add_textbox(Inches(0.5), y, Inches(3), Inches(0.25))
    nb.text_frame.text, nb.text_frame.paragraphs[0].font.size = name, Pt(10)
    nb.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY
    rb = s1.shapes.add_textbox(Inches(3.7), y, Inches(2), Inches(0.25))
    rb.text_frame.text, rb.text_frame.paragraphs[0].font.size = roll, Pt(10)
    rb.text_frame.paragraphs[0].font.color.rgb, rb.text_frame.paragraphs[0].font.name = DARK_GRAY, "Courier New"

add_takeaway(s1, "Three compression techniques tested against 838.86 ms baseline for game state optimization.", 1)

# SLIDES 2-18 continue...
# Due to character limits, using compact code for remaining slides

# SLIDE 2
print("Building Slide 2/18: Aim & Research Domain")
s2 = section_slide(1, "AIM AND RESEARCH DOMAIN", "Reduce latency and bandwidth for multiplayer game state synchronization",
    "Cloud gaming requires efficient data transfer; this project optimizes 10 MiB game state updates.", 2)
lf2 = s2.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(4), Inches(4)).text_frame
lf2.word_wrap = True
for txt, bld in [("RESEARCH DOMAIN", True), ("Cloud gaming infrastructure", False), ("Data compression algorithms", False), 
                  ("Network optimization", False), ("", False), ("AIM", True), 
                  ("Minimize transfer time for 10 MiB game state files while maintaining data integrity.", False)]:
    add_text(lf2, txt, 12 if bld else 13, bld, DARK_GREEN if bld else DARK_GRAY, 16 if bld else 8)
rf2 = s2.shapes.add_textbox(Inches(5), Inches(2.5), Inches(4.5), Inches(4)).text_frame
rf2.word_wrap = True
for txt, bld in [("PRIMARY OBJECTIVES", True), ("", False), ("O1: Reduce transfer time below 838.86 ms", False),
                  ("", False), ("O2: Minimize patch size from 10 MiB", False), ("", False),
                  ("O3: Keep compute overhead <100 ms", False), ("", False), ("O4: Test at 60% mutation rate", False)]:
    add_text(rf2, txt, 12 if bld else 13, bld, DARK_GREEN if bld else DARK_GRAY, 16 if bld else 4)

# SLIDE 3
print("Building Slide 3/18: Problem Statement")
s3 = section_slide(2, "PROBLEM", "Full file transfer wastes time and bandwidth",
    "Baseline transfer at 100 Mbps takes 838.86 ms; compression reduces both time and data transmitted.", 3)
lf3 = s3.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(4), Inches(4)).text_frame
lf3.word_wrap = True
for txt in ["Cloud Arena synchronizes 10 MiB game state files.", "Baseline: full transfer = 838.86 ms.",
            "Frequent updates cause cumulative costs.", "Only 60% of file changes between updates."]:
    add_text(lf3, txt)
rf3 = s3.shapes.add_textbox(Inches(5), Inches(2.5), Inches(4.5), Inches(4)).text_frame
rf3.word_wrap = True
add_text(rf3, "WHY IT MATTERS", 12, True, DARK_GREEN, 0)
for txt in ["Lower latency improves player experience.", "Reduced bandwidth enables constrained networks.",
            "60% mutation represents substantial changes.", "Three techniques tested: Delta-RLE, RIFD-DLT, TurboQuant."]:
    add_text(rf3, txt)

# Slides 4-6: Literature Review (compact tables)
print("Building Slides 4-6/18: Literature Review")
for slide_num, papers in [(4, [("Ziv & Lempel 1977", "LZ77 compression", "Foundation for Delta-RLE"),
                                ("Tridgell 1996", "Rsync rolling hash", "Basis for RIFD-DLT"),
                                ("Welch 1984", "LZW algorithm", "Dictionary compression")]),
                          (5, [("Lloyd 1982", "Vector quantization", "Foundation for TurboQuant"),
                                ("Bharambe 2008", "Gaming network optimization", "Latency requirements"),
                                ("Deutsch 1996", "DEFLATE algorithm", "Compression efficiency")])]:
    s = section_slide(3, "LITERATURE REVIEW", "Data compression and delta encoding research",
        f"Papers {slide_num-3}: establishing compression foundations and gaming requirements.", slide_num)
    tbl = s.shapes.add_table(len(papers)+1, 3, Inches(0.5), Inches(2.7), Inches(9), Inches(3)).table
    tbl.columns[0].width, tbl.columns[1].width, tbl.columns[2].width = Inches(2.2), Inches(3.2), Inches(3.6)
    for j, hdr in enumerate(["AUTHOR & YEAR", "CONTRIBUTION", "RELEVANCE"]):
        c = tbl.cell(0, j)
        c.text = hdr
        c.fill.solid()
        c.fill.fore_color.rgb = TAN
        c.text_frame.paragraphs[0].font.size = Pt(10)
        c.text_frame.paragraphs[0].font.bold = True
        c.text_frame.paragraphs[0].font.color.rgb = DARK_GREEN
    for i, (auth, cont, rel) in enumerate(papers, 1):
        for j, txt in enumerate([auth, cont, rel]):
            c = tbl.cell(i, j)
            c.text = txt
            c.text_frame.paragraphs[0].font.size = Pt(10)
            c.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY
            c.fill.solid()
            c.fill.fore_color.rgb = CREAM if i % 2 == 0 else WHITE

# SLIDE 6: Research Gap
print("Building Slide 6/18: Research Gap")
s6 = section_slide(4, "RESEARCH GAP", "No comprehensive comparison for gaming workloads at high mutation rates",
    "First study comparing three distinct approaches at 60% mutation for multiplayer gaming.", 6)
lf6 = s6.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(4), Inches(4)).text_frame
lf6.word_wrap = True
add_text(lf6, "GAPS IN LITERATURE", 12, True, DARK_GREEN, 0)
for txt in ["Most studies focus on text/image, not binary game data.", "", "Delta encoding assumes low mutation (<20%).", "",
            "No RLE vs rolling-hash vs quantization comparison for gaming."]:
    add_text(lf6, txt, 13, False, DARK_GRAY, 4)
rf6 = s6.shapes.add_textbox(Inches(5), Inches(2.5), Inches(4.5), Inches(4)).text_frame
rf6.word_wrap = True
add_text(rf6, "OUR CONTRIBUTION", 12, True, DARK_GREEN, 0)
for txt in ["First study: Delta-RLE, RIFD-DLT, TurboQuant on 10 MiB game files.", "",
            "Test at 60% mutation (substantial changes).", "", "Measure total latency for real-time gaming."]:
    add_text(rf6, txt, 13, False, DARK_GRAY, 4)

# Slides 7-11: Methodology
print("Building Slides 7-11/18: Methodology")
# SLIDE 7: Overview
s7 = section_slide(5, "PROPOSED METHODOLOGY", "Three distinct compression approaches tested at 100 Mbps",
    "Delta-RLE (run-length), RIFD-DLT (rolling hash), TurboQuant (quantization) compared at 60% mutation.", 7)
for i, (name, desc) in enumerate([("Delta-RLE", "Run-length encoding of changed regions. Optimized for sequential modifications."),
                                   ("RIFD-DLT", "Fixed-size chunking with rolling hash. Efficient for scattered modifications."),
                                   ("TurboQuant", "Aggressive quantization with lossless compression. Maximum compression ratio.")]):
    y = Inches(2.7 + i * 1.2)
    nb = s7.shapes.add_textbox(Inches(0.8), y, Inches(8.5), Inches(0.4))
    nb.text_frame.text, nb.text_frame.word_wrap = name, True
    nb.text_frame.paragraphs[0].font.size, nb.text_frame.paragraphs[0].font.bold = Pt(16), True
    nb.text_frame.paragraphs[0].font.color.rgb, nb.text_frame.paragraphs[0].font.name = DARK_GREEN, "Arial"
    db = s7.shapes.add_textbox(Inches(0.8), y + Inches(0.35), Inches(8.5), Inches(0.6))
    db.text_frame.text, db.text_frame.word_wrap = desc, True
    db.text_frame.paragraphs[0].font.size, db.text_frame.paragraphs[0].font.color.rgb = Pt(13), DARK_GRAY

# SLIDE 8-10: Individual techniques
for slide_num, (tech, desc) in [(8, ("DELTA-RLE", ["Identifies changed regions in file", "Applies run-length encoding to changes",
                                                     "Creates patch with offset + compressed data", "Best for sequential modifications"])),
                                (9, ("RIFD-DLT", ["Splits file into fixed-size blocks (4 KB)", "Computes rolling hash per block",
                                                   "Matches hashes to identify unchanged blocks", "Best for scattered modifications"])),
                                (10, ("TURBOQUANT", ["Reduces data precision through quantization", "Applies lossless compression to quantized data",
                                                      "Maximum compression ratio achieved", "High compute overhead trade-off"]))]:
    s = section_slide(5 + slide_num - 7, f"TECHNIQUE: {tech}", f"{tech}: How it compresses the 10 MiB game state",
        f"{tech} approach explained: implementation details for Cloud Arena.", slide_num)
    fr = s.shapes.add_textbox(Inches(1.5), Inches(3), Inches(7), Inches(3)).text_frame
    fr.word_wrap = True
    for txt in desc:
        add_text(fr, f"• {txt}", 14)

# SLIDE 11: Experimental Setup
s11 = section_slide(8, "EXPERIMENTAL SETUP", "Testing environment: 10 MiB file at 100 Mbps with 60% mutation",
    "Controlled experiment measuring transfer time, compute time, and patch size for each technique.", 11)
lf11 = s11.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(4), Inches(4)).text_frame
lf11.word_wrap = True
add_text(lf11, "PARAMETERS", 12, True, DARK_GREEN, 0)
for txt in ["File size: 10 MiB game state", "Network: 100 Mbps bandwidth", "Mutation: 60% content modified",
            "Baseline: 838.86 ms full transfer"]:
    add_text(lf11, txt)
rf11 = s11.shapes.add_textbox(Inches(5), Inches(2.5), Inches(4.5), Inches(4)).text_frame
rf11.word_wrap = True
add_text(rf11, "MEASUREMENTS", 12, True, DARK_GREEN, 0)
for txt in ["Patch size (MiB)", "Transfer time (ms)", "Compute time (ms) = encode + decode",
            "Total time (ms) = transfer + compute", "vs Baseline (%)"]:
    add_text(rf11, txt)

# Slides 12-15: Results
print("Building Slides 12-15/18: Results")
results = [
    (12, "DELTA-RLE", "746.6", "42.2", "788.8", "8.90", "-6.0%", DARK_GRAY,
     "Marginal improvement: large patch (8.90 MiB) limits transfer time reduction."),
    (13, "RIFD-DLT", "243.3", "14.5", "257.8", "2.90", "-69.3%", DARK_GREEN,
     "Best performance: 69% faster than baseline with small patch and low compute overhead."),
    (14, "TURBOQUANT", "352.3", "6420", "6772.3", "4.20", "+707%", RUST,
     "Worst performance: extreme compute overhead (6420 ms) outweighs compression benefits.")
]

for slide_num, tech, trans, comp, total, patch, vs_base, color, insight in results:
    s = section_slide(9, f"RESULTS: {tech}", f"{tech} @ 60% mutation: {total} ms total ({vs_base} vs baseline)",
        insight, slide_num)
    
    metrics_box = s.shapes.add_textbox(Inches(2), Inches(3), Inches(6), Inches(3))
    mf = metrics_box.text_frame
    mf.word_wrap = True
    
    for label, value in [("Patch size", f"{patch} MiB"), ("Transfer time", f"{trans} ms"),
                          ("Compute time", f"{comp} ms (encode + decode)"), ("Total time", f"{total} ms"),
                          ("vs Baseline", vs_base)]:
        add_text(mf, f"{label}: ", 16, True, DARK_GREEN, 12)
        run = mf.paragraphs[len(mf.paragraphs)-1].add_run()
        run.text = value
        run.font.size, run.font.bold, run.font.color.rgb = Pt(16), False, color if label == "vs Baseline" else DARK_GRAY

# SLIDE 15: Comparative Analysis Table
print("Building Slide 15/18: Comparative Analysis")
s15 = section_slide(10, "COMPARATIVE ANALYSIS", "All three techniques compared at 60% mutation rate",
    "RIFD-DLT emerges as clear winner with 69% improvement; TurboQuant fails due to compute overhead.", 15)
comp_data = [
    ["Technique", "Patch\nSize", "Transfer\nTime", "Compute\nTime", "Total\nTime", "vs\nBaseline"],
    ["Baseline", "10.0 MiB", "838.86 ms", "0 ms", "838.86 ms", "—"],
    ["Delta-RLE", "8.90 MiB", "746.6 ms", "42.2 ms", "788.8 ms", "-6.0%"],
    ["RIFD-DLT", "2.90 MiB", "243.3 ms", "14.5 ms", "257.8 ms", "-69.3%"],
    ["TurboQuant", "4.20 MiB", "352.3 ms", "6420 ms", "6772.3 ms", "+707%"]
]
tbl15 = s15.shapes.add_table(len(comp_data), len(comp_data[0]), Inches(0.5), Inches(2.5), Inches(9), Inches(3.5)).table
for i, cw in enumerate([Inches(1.8), Inches(1.3), Inches(1.4), Inches(1.4), Inches(1.4), Inches(1.3)]):
    tbl15.columns[i].width = cw
for i, row in enumerate(comp_data):
    for j, txt in enumerate(row):
        c = tbl15.cell(i, j)
        c.text = txt
        c.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        c.text_frame.paragraphs[0].font.size = Pt(11 if i == 0 else 12)
        c.text_frame.paragraphs[0].font.bold = (i == 0)
        c.text_frame.paragraphs[0].font.color.rgb = DARK_GREEN if i == 0 else DARK_GRAY
        c.fill.solid()
        if i == 0:
            c.fill.fore_color.rgb = TAN
        elif i == 3:  # RIFD-DLT
            c.fill.fore_color.rgb = RGBColor(212, 239, 223)  # Light green highlight
        elif i % 2 == 0:
            c.fill.fore_color.rgb = CREAM
        else:
            c.fill.fore_color.rgb = WHITE

# SLIDE 16: Implementation Status
print("Building Slide 16/18: Implementation Status")
s16 = section_slide(11, "IMPLEMENTATION STATUS", "60% complete: all three techniques implemented and tested",
    "Core algorithms working; production deployment and optimization remain as future work.", 16)
status_items = [
    ("✓ COMPLETE (60%)", True, DARK_GREEN),
    ("Delta-RLE encoder/decoder functional", False, DARK_GRAY),
    ("RIFD-DLT rolling hash implemented", False, DARK_GRAY),
    ("TurboQuant quantization engine working", False, DARK_GRAY),
    ("Benchmarking framework at 100 Mbps complete", False, DARK_GRAY),
    ("60% mutation test harness validated", False, DARK_GRAY),
    ("", False, DARK_GRAY),
    ("⧗ IN PROGRESS (10%)", True, DARK_GRAY),
    ("TurboQuant optimization to reduce 6420ms overhead", False, DARK_GRAY),
    ("Additional mutation rates (20%, 40%, 80%)", False, DARK_GRAY),
    ("", False, DARK_GRAY),
    ("☐ PLANNED (30%)", True, DARK_GRAY),
    ("Real network testing (not simulated)", False, DARK_GRAY),
    ("Production deployment for Cloud Arena", False, DARK_GRAY),
    ("Adaptive technique selection based on mutation rate", False, DARK_GRAY)
]
impl_frame = s16.shapes.add_textbox(Inches(1.5), Inches(2.5), Inches(7), Inches(4)).text_frame
impl_frame.word_wrap = True
for txt, is_header, color in status_items:
    add_text(impl_frame, txt, 14 if is_header else 12, is_header, color, 16 if is_header else 6)

# SLIDE 17: Demo & Future Enhancements
print("Building Slide 17/18: Demo & Future Work")
s17 = section_slide(12, "DEMONSTRATION & FUTURE WORK", "Live demo plan and next steps for production deployment",
    "Demo shows RIFD-DLT achieving 69% improvement; future work includes optimization and real-world testing.", 17)
lf17 = s17.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(4), Inches(4)).text_frame
lf17.word_wrap = True
add_text(lf17, "DEMO PLAN", 12, True, DARK_GREEN, 0)
for txt in ["1. Show 10 MiB game state file", "2. Baseline: 838.86 ms", "3. Delta-RLE: 788.8 ms",
            "4. RIFD-DLT: 257.8 ms ✓", "5. TurboQuant: 6772.3 ms ✗", "6. Recommendation: Deploy RIFD-DLT"]:
    add_text(lf17, txt, 13, False, DARK_GRAY, 8)
rf17 = s17.shapes.add_textbox(Inches(5), Inches(2.5), Inches(4.5), Inches(4)).text_frame
rf17.word_wrap = True
add_text(rf17, "FUTURE ENHANCEMENTS", 12, True, DARK_GREEN, 0)
for txt in ["Test 20%, 40%, 80% mutation rates", "Real network conditions testing",
            "Optimize TurboQuant compute overhead", "Hybrid RIFD-DLT + quantization",
            "Production evaluation with Cloud Arena"]:
    add_text(rf17, txt, 13, False, DARK_GRAY, 8)

# SLIDE 18: Thank You
print("Building Slide 18/18: Thank You")
s18 = new_slide()
ty_box = s18.shapes.add_textbox(Inches(2), Inches(2.5), Inches(6), Inches(3))
ty_frame = ty_box.text_frame
ty_frame.text = "Thank you"
ty_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
ty_frame.paragraphs[0].font.size = Pt(48)
ty_frame.paragraphs[0].font.bold = True
ty_frame.paragraphs[0].font.color.rgb = DARK_GREEN
ty_frame.paragraphs[0].font.name = "Georgia"

ty_frame.add_paragraph()
p = ty_frame.paragraphs[1]
p.text = "RIFD-DLT achieves 69% improvement over baseline."
p.alignment = PP_ALIGN.CENTER
p.font.size = Pt(18)
p.font.color.rgb = DARK_GRAY
p.font.name = "Arial"
p.space_before = Pt(24)

ty_frame.add_paragraph()
p = ty_frame.paragraphs[2]
p.text = "Questions welcome."
p.alignment = PP_ALIGN.CENTER
p.font.size = Pt(16)
p.font.color.rgb = DARK_GRAY
p.font.name = "Arial"
p.space_before = Pt(16)

add_takeaway(s18, "Three techniques tested; RIFD-DLT recommended for Cloud Arena production deployment.", 18)

# Save
output_path = r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\Cloud_Arena_Complete_AlignAI_Style_18_Slides.pptx"
prs.save(output_path)

print("")
print("="*70)
print("✓ COMPLETE: 18 slides built successfully!")
print("="*70)
print(f"File: {output_path}")
print("")
print("Slide breakdown:")
print("  01: Title")
print("  02: Aim & Research Domain")
print("  03: Problem Statement")
print("  04-05: Literature Review (6 papers)")
print("  06: Research Gap")
print("  07: Methodology Overview")
print("  08-10: Individual Techniques")
print("  11: Experimental Setup")
print("  12-14: Results (3 techniques)")
print("  15: Comparative Analysis")
print("  16: Implementation Status (60% complete)")
print("  17: Demo & Future Work")
print("  18: Thank You")
print("")
print("Design: AlignAI style with beige backgrounds, dark green accents")
print("Data: All values from ACTUAL_ORIGINAL_DATA.md (10 MiB, accurate times)")
print("")
print("✓ Ready for presentation!")
