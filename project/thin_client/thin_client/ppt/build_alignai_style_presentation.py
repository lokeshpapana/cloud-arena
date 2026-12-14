"""
Build Cloud Arena presentation in AlignAI style:
- Clean beige/cream backgrounds
- Dark green/teal accents
- Serif headlines, sans-serif body
- Structured layouts with horizontal rules
- KEY TAKEAWAY footer on every slide
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement

# Create presentation
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# AlignAI-inspired color palette
CREAM = RGBColor(250, 248, 243)       # Background
DARK_GREEN = RGBColor(26, 71, 60)     # Primary text, accents
MEDIUM_GREEN = RGBColor(76, 121, 109) # Secondary green
LIGHT_GREEN = RGBColor(165, 189, 180) # Light accents
RUST = RGBColor(184, 92, 68)          # Accent color (for warnings/negatives)
DARK_GRAY = RGBColor(60, 60, 60)      # Body text
LIGHT_GRAY = RGBColor(180, 180, 180)  # Rules, borders
TAN = RGBColor(220, 210, 195)         # Bars, backgrounds

def add_horizontal_rule(slide, top, left=Inches(0.5), width=Inches(9)):
    """Add thin horizontal rule"""
    line = slide.shapes.add_shape(
        1,  # Rectangle
        left, top, width, Pt(1)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = LIGHT_GRAY
    line.line.fill.background()

def add_key_takeaway(slide, text, slide_num, total_slides):
    """Add KEY TAKEAWAY footer to slide"""
    # Horizontal rule
    add_horizontal_rule(slide, Inches(6.9))
    
    # KEY TAKEAWAY label
    label_box = slide.shapes.add_textbox(Inches(0.5), Inches(7.05), Inches(2), Inches(0.3))
    label_frame = label_box.text_frame
    label_frame.text = "KEY TAKEAWAY"
    p = label_frame.paragraphs[0]
    p.font.size = Pt(9)
    p.font.bold = True
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    
    # Takeaway text
    text_box = slide.shapes.add_textbox(Inches(2.7), Inches(7.05), Inches(6.3), Inches(0.3))
    text_frame = text_box.text_frame
    text_frame.text = text
    text_frame.word_wrap = True
    p = text_frame.paragraphs[0]
    p.font.size = Pt(9)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    
    # Slide number
    num_box = slide.shapes.add_textbox(Inches(9.2), Inches(7.05), Inches(0.3), Inches(0.3))
    num_frame = num_box.text_frame
    num_frame.text = f"{slide_num:02d} / {total_slides}"
    p = num_frame.paragraphs[0]
    p.font.size = Pt(9)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    p.alignment = PP_ALIGN.RIGHT

def add_title_slide(title, subtitle, authors, details):
    """Create title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    
    # Small header
    header_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.6), Inches(9), Inches(0.4))
    header_frame = header_box.text_frame
    header_frame.text = "END SEMESTER REVIEW"
    p = header_frame.paragraphs[0]
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    p.space_after = Pt(0)
    
    # Main title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.3), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_frame.text = title
    p = title_frame.paragraphs[0]
    p.font.size = Pt(56)
    p.font.bold = True
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Georgia"
    
    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.0), Inches(9), Inches(0.8))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = subtitle
    subtitle_frame.word_wrap = True
    p = subtitle_frame.paragraphs[0]
    p.font.size = Pt(16)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    
    # Details section
    y_pos = Inches(4.3)
    for label, value in details:
        label_box = slide.shapes.add_textbox(Inches(0.5), y_pos, Inches(2), Inches(0.3))
        label_frame = label_box.text_frame
        label_frame.text = label
        p = label_frame.paragraphs[0]
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = DARK_GRAY
        p.font.name = "Arial"
        
        value_box = slide.shapes.add_textbox(Inches(2.7), y_pos, Inches(6.8), Inches(0.3))
        value_frame = value_box.text_frame
        value_frame.text = value
        p = value_frame.paragraphs[0]
        p.font.size = Pt(10)
        p.font.color.rgb = DARK_GRAY
        p.font.name = "Arial"
        
        y_pos += Inches(0.35)
    
    # Authors
    y_pos += Inches(0.2)
    authors_label = slide.shapes.add_textbox(Inches(0.5), y_pos, Inches(2), Inches(0.3))
    authors_frame = authors_label.text_frame
    authors_frame.text = "PRESENTED BY"
    p = authors_frame.paragraphs[0]
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    
    y_pos += Inches(0.35)
    for author, roll in authors:
        name_box = slide.shapes.add_textbox(Inches(0.5), y_pos, Inches(3), Inches(0.25))
        name_frame = name_box.text_frame
        name_frame.text = author
        p = name_frame.paragraphs[0]
        p.font.size = Pt(10)
        p.font.color.rgb = DARK_GRAY
        p.font.name = "Arial"
        
        roll_box = slide.shapes.add_textbox(Inches(3.7), y_pos, Inches(2), Inches(0.25))
        roll_frame = roll_box.text_frame
        roll_frame.text = roll
        p = roll_frame.paragraphs[0]
        p.font.size = Pt(10)
        p.font.color.rgb = DARK_GRAY
        p.font.name = "Courier New"
        
        y_pos += Inches(0.3)
    
    # Takeaway at bottom
    add_key_takeaway(slide, 
        "Three techniques, one measurement: how data compression affects transfer time at 100 Mbps.",
        1, 16)
    
    return slide

def add_section_slide(section_num, section_name, title, takeaway, slide_num):
    """Create section content slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    
    # Section header
    header_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.3))
    header_frame = header_box.text_frame
    header_frame.text = f"{section_num:02d} - {section_name}"
    p = header_frame.paragraphs[0]
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    
    # Main title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.95), Inches(9), Inches(1))
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.word_wrap = True
    p = title_frame.paragraphs[0]
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Georgia"
    p.line_spacing = 1.1
    
    # Horizontal rule under title
    add_horizontal_rule(slide, Inches(2.1))
    
    # Takeaway
    add_key_takeaway(slide, takeaway, slide_num, 16)
    
    return slide

# SLIDE 1: Title
add_title_slide(
    "Cloud Arena",
    "Low bandwidth data transfer optimization: how Delta-RLE, RIFD-DLT and TurboQuant compress and transmit 10 MiB game state files.",
    [
        ("N. Jaswanth Sriram", "BL.SC.U4AIE24029"),
        ("Vijay Akshaj", "BL.SC.U4AIE24033"),
        ("R. Deekshith", "BL.SC.U4AIE24059")
    ],
    [
        ("FACULTY", "Dr. Ullas S"),
        ("SUBJECT", "Cloud Computing"),
        ("SUBJECT CODE", "22AIE###")
    ]
)

# SLIDE 2: Problem Statement
slide2 = add_section_slide(1, "PROBLEM", 
    "Transferring 10 MiB every update wastes time and bandwidth",
    "Full file transfer at 100 Mbps takes 838.86 ms; compression could reduce both time and data transmitted.",
    2)

# Add two-column content
left_box = slide2.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(4), Inches(3.5))
left_frame = left_box.text_frame
left_frame.word_wrap = True

items = [
    "Cloud Arena synchronizes 10 MiB game state files between server and clients.",
    "Baseline: full transfer at 100 Mbps = 838.86 ms per update.",
    "Frequent updates mean cumulative bandwidth and latency costs.",
    "Mutations are localized: only portions of the file change between updates.",
    "Opportunity: compress deltas instead of transmitting the full file."
]

for i, item in enumerate(items):
    if i > 0:
        left_frame.add_paragraph()
    p = left_frame.paragraphs[i]
    p.text = item
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    p.space_before = Pt(10)
    p.line_spacing = 1.3

right_box = slide2.shapes.add_textbox(Inches(5), Inches(2.5), Inches(4.5), Inches(3.5))
right_frame = right_box.text_frame
right_frame.word_wrap = True

header_p = right_frame.paragraphs[0]
header_p.text = "WHY IT MATTERS"
header_p.font.size = Pt(11)
header_p.font.bold = True
header_p.font.color.rgb = DARK_GRAY
header_p.font.name = "Arial"
header_p.space_after = Pt(12)

right_items = [
    "Lower latency improves player experience in real-time multiplayer games.",
    "Reduced bandwidth usage enables support for bandwidth-constrained networks.",
    "Mutation testing (60% file changes) represents substantial game state updates.",
    "Three techniques tested: Delta-RLE, RIFD-DLT, TurboQuant."
]

for item in right_items:
    right_frame.add_paragraph()
    p = right_frame.paragraphs[len(right_frame.paragraphs)-1]
    p.text = item
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    p.space_before = Pt(10)
    p.line_spacing = 1.3

# SLIDE 3: Solution Proposed
slide3 = add_section_slide(2, "SOLUTION",
    "Compress the delta, transmit the patch, reconstruct the file",
    "Three compression techniques tested against 838.86 ms baseline at 60% mutation rate.",
    3)

left_box = slide3.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(2.8), Inches(4))
left_frame = left_box.text_frame
left_frame.word_wrap = True

sections = [
    ("Delta-RLE", "Run-length encoding of changed regions. Optimized for sequential modifications."),
    ("RIFD-DLT", "Fixed-size chunking with rolling hash. Efficient for scattered modifications."),
    ("TurboQuant", "Aggressive quantization with lossless compression. Maximum compression ratio.")
]

for i, (name, desc) in enumerate(sections):
    if i > 0:
        left_frame.add_paragraph()
        left_frame.add_paragraph()
    
    p = left_frame.paragraphs[len(left_frame.paragraphs)-1]
    p.text = name
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = DARK_GREEN
    p.font.name = "Arial"
    p.space_before = Pt(16) if i > 0 else Pt(0)
    
    left_frame.add_paragraph()
    p = left_frame.paragraphs[len(left_frame.paragraphs)-1]
    p.text = desc
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.font.name = "Arial"
    p.space_before = Pt(6)
    p.line_spacing = 1.3

right_box = slide3.shapes.add_textbox(Inches(3.8), Inches(2.5), Inches(5.7), Inches(4))
right_frame = right_box.text_frame
right_frame.word_wrap = True

header_p = right_frame.paragraphs[0]
header_p.text = "WHAT WE MEASURED"
header_p.font.size = Pt(11)
header_p.font.bold = True
header_p.font.color.rgb = DARK_GRAY
header_p.font.name = "Arial"
header_p.space_after = Pt(12)

metrics = [
    ("Patch size (MiB)", "Size of compressed delta transmitted over network"),
    ("Transfer time (ms)", "Time to transmit patch at 100 Mbps"),
    ("Compute time (ms)", "Combined encode + decode overhead"),
    ("Total time (ms)", "Transfer + compute = end-to-end latency"),
    ("vs Baseline (%)", "Improvement or regression compared to 838.86 ms")
]

for label, desc in metrics:
    right_frame.add_paragraph()
    p = right_frame.paragraphs[len(right_frame.paragraphs)-1]
    run = p.add_run()
    run.text = f"{label}  "
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = DARK_GREEN
    run.font.name = "Arial"
    
    run2 = p.add_run()
    run2.text = desc
    run2.font.size = Pt(11)
    run2.font.color.rgb = DARK_GRAY
    run2.font.name = "Arial"
    p.space_before = Pt(8)
    p.line_spacing = 1.3

# SLIDE 4: Objectives
slide4 = add_section_slide(3, "OBJECTIVES",
    "Four objectives, each with a measured outcome",
    "Every claim is backed by a reported value from the original experiment.",
    4)

# Table data
table_data = [
    ["#", "OBJECTIVE", "OUTCOME"],
    ["O1", "Reduce transfer time below 838.86 ms baseline", "RIFD-DLT achieved 257.8 ms (69% improvement)"],
    ["O2", "Minimize patch size while maintaining data integrity", "RIFD-DLT: 2.90 MiB (97% reduction from 10 MiB)"],
    ["O3", "Keep compute overhead manageable for real-time use", "RIFD-DLT: 14.5 ms compute (acceptable)"],
    ["O4", "Validate across 60% mutation scenario", "All three techniques tested, results reported"]
]

left = Inches(0.5)
top = Inches(2.7)
width = Inches(9)
height = Inches(3.5)

table = slide4.shapes.add_table(len(table_data), len(table_data[0]), left, top, width, height).table

# Set column widths
table.columns[0].width = Inches(0.6)
table.columns[1].width = Inches(3.7)
table.columns[2].width = Inches(4.7)

for i, row_data in enumerate(table_data):
    for j, cell_text in enumerate(row_data):
        cell = table.cell(i, j)
        cell.text = cell_text
        
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.size = Pt(11)
            paragraph.font.name = "Arial"
            paragraph.space_before = Pt(6)
            paragraph.space_after = Pt(6)
            
            if i == 0:  # Header row
                paragraph.font.bold = True
                paragraph.font.color.rgb = DARK_GREEN
                paragraph.alignment = PP_ALIGN.LEFT
            else:
                paragraph.font.color.rgb = DARK_GRAY
                paragraph.alignment = PP_ALIGN.LEFT
        
        # Cell fill
        if i == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = TAN
        elif i % 2 == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = CREAM
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(255, 255, 255)

print("Building slides 1-4...")

# Save and continue building
output_path = r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\Cloud_Arena_AlignAI_Style_Presentation_Part1.pptx"
prs.save(output_path)
print(f"✓ Part 1 saved (4 slides): {output_path}")
print("Continuing with remaining slides...")
