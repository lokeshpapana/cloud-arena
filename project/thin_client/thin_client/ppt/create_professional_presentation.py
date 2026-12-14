"""
Create Professional Academic Presentation for Low Bandwidth Data Transfer Project
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# Color palette - Professional research lab aesthetic
COLOR_NAVY = RGBColor(26, 35, 126)  # Deep navy for headers
COLOR_BLUE = RGBColor(21, 101, 192)  # Professional blue for accents
COLOR_LIGHT_BLUE = RGBColor(100, 181, 246)  # Light blue for highlights
COLOR_GRAY = RGBColor(66, 66, 66)  # Dark gray for body text
COLOR_LIGHT_GRAY = RGBColor(189, 189, 189)  # Light gray for lines
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_GREEN = RGBColor(67, 160, 71)  # For positive results
COLOR_RED = RGBColor(229, 57, 53)  # For negative results
COLOR_BACKGROUND = RGBColor(250, 250, 250)  # Very light background

def add_title_slide(prs):
    """Slide 1: Professional title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    
    # Background
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = COLOR_WHITE
    
    # University header bar (optional - can be customized)
    header_shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0), Inches(10), Inches(0.5)
    )
    header_shape.fill.solid()
    header_shape.fill.fore_color.rgb = COLOR_NAVY
    header_shape.line.fill.background()
    
    # Main title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_frame.word_wrap = True
    p = title_frame.paragraphs[0]
    p.text = "Low Bandwidth Data Optimized Transferring Network System"
    p.font.name = "Calibri"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    p.alignment = PP_ALIGN.CENTER
    
    # Subtitle / Research Question
    subtitle_box = slide.shapes.add_textbox(Inches(1), Inches(3.7), Inches(8), Inches(1))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.word_wrap = True
    p = subtitle_frame.paragraphs[0]
    p.text = "Comparative Analysis of Data Compression and Delta Transfer Schemes"
    p.font.name = "Calibri"
    p.font.size = Pt(20)
    p.font.color.rgb = COLOR_GRAY
    p.alignment = PP_ALIGN.CENTER
    
    # Research question
    question_box = slide.shapes.add_textbox(Inches(1.5), Inches(4.8), Inches(7), Inches(0.8))
    question_frame = question_box.text_frame
    question_frame.word_wrap = True
    p = question_frame.paragraphs[0]
    p.text = "Which compression scheme achieves the fastest end-to-end update time?"
    p.font.name = "Calibri Light"
    p.font.size = Pt(16)
    p.font.italic = True
    p.font.color.rgb = COLOR_BLUE
    p.alignment = PP_ALIGN.CENTER
    
    # Footer - presenter details (customize as needed)
    footer_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.8), Inches(9), Inches(0.4))
    footer_frame = footer_box.text_frame
    p = footer_frame.paragraphs[0]
    p.text = "Cloud Computing Project | Academic Year 2026"
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.color.rgb = COLOR_GRAY
    p.alignment = PP_ALIGN.CENTER
    
    # Add notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """Welcome and introduction. This presentation addresses a fundamental question in distributed systems: 
when transferring state updates over bandwidth-constrained networks, which compression and delta transfer scheme 
provides the fastest end-to-end performance? We're not just looking at file size—we're measuring the complete time 
from encoding through transmission to decoding. Our baseline for comparison is a full resend, which takes 838.86 ms 
for a 10 MiB patch over a 100 Mbps connection."""

def add_overview_slide(prs):
    """Slide 2: Project Overview and Motivation"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = "Project Overview and Motivation"
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    # Divider line
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    # Content box 1 - The Challenge
    content1_box = slide.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(4.2), Inches(2))
    cf1 = content1_box.text_frame
    cf1.word_wrap = True
    
    p = cf1.paragraphs[0]
    p.text = "THE CHALLENGE"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    p.space_after = Pt(10)
    
    p = cf1.add_paragraph()
    p.text = "Real-time distributed systems require frequent state synchronization. Traditional full-resend approaches waste bandwidth by transmitting unchanged data."
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.color.rgb = COLOR_GRAY
    p.level = 0
    
    # Content box 2 - Our Approach
    content2_box = slide.shapes.add_textbox(Inches(5.3), Inches(1.5), Inches(4.2), Inches(2))
    cf2 = content2_box.text_frame
    cf2.word_wrap = True
    
    p = cf2.paragraphs[0]
    p.text = "OUR APPROACH"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    p.space_after = Pt(10)
    
    p = cf2.add_paragraph()
    p.text = "Evaluate three compression techniques on the complete transfer pipeline: encoding time + network transfer + decoding time."
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.color.rgb = COLOR_GRAY
    p.level = 0
    
    # Key metrics box
    metrics_box = slide.shapes.add_textbox(Inches(0.7), Inches(3.8), Inches(8.8), Inches(2.5))
    mf = metrics_box.text_frame
    mf.word_wrap = True
    
    p = mf.paragraphs[0]
    p.text = "KEY EXPERIMENTAL PARAMETERS"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    p.space_after = Pt(12)
    
    metrics = [
        ("Original State Patch:", "10 MiB"),
        ("Network Bandwidth:", "100 Mbps"),
        ("Mutation Levels:", "0%, 5%, 15%, 30%, 40%, 60%"),
        ("Full Resend Baseline:", "838.86 ms"),
        ("Measurement Focus:", "Total time (encode + transfer + decode)")
    ]
    
    for label, value in metrics:
        p = mf.add_paragraph()
        p.text = f"{label} "
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_GRAY
        p.level = 0
        
        run = p.runs[0]
        run.font.bold = True
        
        run = p.add_run()
        run.text = value
        run.font.bold = False
        run.font.color.rgb = COLOR_NAVY
    
    # Slide number
    add_slide_number(slide, 2)
    
    # Notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """This slide sets the context. In distributed systems like multiplayer games or collaborative applications, 
we constantly need to synchronize state across clients. A naive approach sends the entire state every time, which is wasteful. 
Our experiment uses a 10 MiB state patch over a 100 Mbps network. The full resend baseline is 838.86 milliseconds. 
We test at different mutation levels—the percentage of state that actually changed—from 0% (no changes) to 60% (heavy changes). 
The goal is to beat that 838.86 ms baseline by using compression and delta transfer effectively."""

def add_problem_definition_slide(prs):
    """Slide 3: Problem Definition"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = "Problem Definition"
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    # Divider line
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    # Central equation box
    eq_box = slide.shapes.add_textbox(Inches(2), Inches(1.6), Inches(6), Inches(0.8))
    ef = eq_box.text_frame
    ef.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = ef.paragraphs[0]
    p.text = "T = T_encode + T_transfer + T_decode"
    p.font.name = "Courier New"
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    p.alignment = PP_ALIGN.CENTER
    
    # Goal
    goal_box = slide.shapes.add_textbox(Inches(2.5), Inches(2.5), Inches(5), Inches(0.5))
    gf = goal_box.text_frame
    p = gf.paragraphs[0]
    p.text = "Goal: T < 838.86 ms"
    p.font.name = "Calibri"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = COLOR_RED
    p.alignment = PP_ALIGN.CENTER
    
    # Two approaches comparison
    # Full Resend box
    fr_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.7), Inches(3.3), Inches(4.1), Inches(2.8)
    )
    fr_box.fill.solid()
    fr_box.fill.fore_color.rgb = RGBColor(255, 243, 224)
    fr_box.line.color.rgb = COLOR_RED
    fr_box.line.width = Pt(2)
    
    fr_text = fr_box.text_frame
    fr_text.word_wrap = True
    fr_text.margin_top = Inches(0.1)
    fr_text.margin_left = Inches(0.15)
    fr_text.margin_right = Inches(0.15)
    
    p = fr_text.paragraphs[0]
    p.text = "FULL RESEND"
    p.font.name = "Calibri"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_RED
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(10)
    
    items = [
        "✗ Sends entire 10 MiB patch",
        "✗ Ignores unchanged data",
        "✓ Fixed 838.86 ms cost",
        "✓ Zero compute overhead"
    ]
    
    for item in items:
        p = fr_text.add_paragraph()
        p.text = item
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_GRAY
        p.space_after = Pt(6)
    
    # Compression + Delta box
    cd_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(5.2), Inches(3.3), Inches(4.1), Inches(2.8)
    )
    cd_box.fill.solid()
    cd_box.fill.fore_color.rgb = RGBColor(232, 245, 233)
    cd_box.line.color.rgb = COLOR_GREEN
    cd_box.line.width = Pt(2)
    
    cd_text = cd_box.text_frame
    cd_text.word_wrap = True
    cd_text.margin_top = Inches(0.1)
    cd_text.margin_left = Inches(0.15)
    cd_text.margin_right = Inches(0.15)
    
    p = cd_text.paragraphs[0]
    p.text = "COMPRESSION + DELTA"
    p.font.name = "Calibri"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_GREEN
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(10)
    
    items = [
        "✓ Sends only changes",
        "✓ Smaller patch sizes",
        "✗ Adds encoding time",
        "✗ Adds decoding time"
    ]
    
    for item in items:
        p = cd_text.add_paragraph()
        p.text = item
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_GRAY
        p.space_after = Pt(6)
    
    # Key insight box
    insight_box = slide.shapes.add_textbox(Inches(1), Inches(6.3), Inches(8), Inches(0.8))
    if_frame = insight_box.text_frame
    if_frame.word_wrap = True
    p = if_frame.paragraphs[0]
    p.text = "⚠ KEY INSIGHT: Smallest file size ≠ Fastest total time"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    p.alignment = PP_ALIGN.CENTER
    
    # Slide number
    add_slide_number(slide, 3)
    
    # Notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """This slide presents the core tradeoff. The equation shows what we're measuring: 
total time equals encoding time plus transfer time plus decoding time. Our goal is to beat 838.86 ms.
On the left, full resend is simple but wasteful—it sends everything regardless of what changed. 
Zero compute but maximum bandwidth usage. On the right, compression and delta transfer are smarter 
but add computational overhead. The key insight here, which will be crucial later, is that the smallest 
file doesn't necessarily give you the fastest update. We'll see this dramatically with TurboQuant, 
which produces tiny patches but takes 6 seconds to compute them."""

def add_aims_objectives_slide(prs):
    """Slide 4: Aim, Objectives, and Research Domain"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = "Aim, Objectives, and Research Domain"
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    # Divider line
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    # AIM box
    aim_box = slide.shapes.add_textbox(Inches(0.7), Inches(1.4), Inches(8.8), Inches(0.9))
    af = aim_box.text_frame
    af.word_wrap = True
    
    p = af.paragraphs[0]
    p.text = "AIM"
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    p.space_after = Pt(6)
    
    p = af.add_paragraph()
    p.text = "Design and evaluate a low-bandwidth transfer system using data compression and delta transfer to deliver state updates faster than full resend"
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.color.rgb = COLOR_GRAY
    
    # Objectives - 4 columns
    obj_data = [
        ("O1", "Apply Data Compression", "Three techniques tested on 10 MiB state patch"),
        ("O2", "Apply Delta Transfer", "Send only changed data (0% to 60% mutation)"),
        ("O3", "Measure Complete Pipeline", "Encode + transfer + decode on 100 Mbps"),
        ("O4", "Beat Full Resend", "Target: Total time < 838.86 ms")
    ]
    
    for i, (num, title, desc) in enumerate(obj_data):
        x_pos = 0.7 + (i * 2.2)
        
        obj_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(2.6), Inches(2), Inches(1.5)
        )
        obj_box.fill.solid()
        obj_box.fill.fore_color.rgb = RGBColor(227, 242, 253)
        obj_box.line.color.rgb = COLOR_BLUE
        
        tf = obj_box.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.1)
        tf.margin_left = Inches(0.1)
        tf.margin_right = Inches(0.1)
        
        p = tf.paragraphs[0]
        p.text = num
        p.font.name = "Calibri"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = COLOR_BLUE
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(6)
        
        p = tf.add_paragraph()
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(6)
        
        p = tf.add_paragraph()
        p.text = desc
        p.font.name = "Calibri"
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_GRAY
        p.alignment = PP_ALIGN.CENTER
    
    # Research domain box
    domain_box = slide.shapes.add_textbox(Inches(0.7), Inches(4.4), Inches(8.8), Inches(2.3))
    df = domain_box.text_frame
    df.word_wrap = True
    
    p = df.paragraphs[0]
    p.text = "RESEARCH DOMAIN"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    p.space_after = Pt(10)
    
    domains = [
        "Low-bandwidth networking and bandwidth optimization",
        "Data compression algorithms and techniques",
        "Delta (differential) transfer and synchronization",
        "Real-time state synchronization in distributed systems"
    ]
    
    for domain in domains:
        p = df.add_paragraph()
        p.text = f"• {domain}"
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_GRAY
        p.space_after = Pt(6)
    
    # Slide number
    add_slide_number(slide, 4)
    
    # Notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """Our research aim is to design and evaluate compression-based transfer systems. 
We have four specific objectives. O1: Apply data compression—we test three different techniques. 
O2: Apply delta transfer—we vary the mutation level from 0% to 60% to see how performance degrades 
when more data changes. O3: Measure the complete pipeline end-to-end, not just file sizes. 
O4: Beat the full resend baseline of 838.86 ms. The research domain spans low-bandwidth networking, 
compression algorithms, delta synchronization, and real-time distributed systems. This work is relevant 
to multiplayer gaming, collaborative editing tools, IoT systems, and any application requiring efficient 
state synchronization over constrained networks."""

def add_literature_review_slide(prs):
    """Slide 5: Literature Review - Three Techniques"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = "Literature Review: Three Compression Techniques"
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    # Divider line
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    # Three technique boxes
    techniques = [
        {
            "num": "1",
            "name": "Error-Bounded\nDelta-RLE",
            "author": "K. Zhang (2025)",
            "desc": "Delta extraction → bucketed error bounding → run-length encoding",
            "strength": "Fast encoding when changes are sparse",
            "weakness": "Degrades with high mutation"
        },
        {
            "num": "2",
            "name": "RIFD-DLT\nHybrid",
            "author": "M. Al Qerom",
            "desc": "Rounding in value space → delta computation → discrete logarithmic transform",
            "strength": "Consistent performance across mutation levels",
            "weakness": "Moderate computational overhead"
        },
        {
            "num": "3",
            "name": "TurboQuant\nover Delta",
            "author": "Zandieh et al. (2026)",
            "desc": "Random rotation → quantized Johnson-Lindenstrauss projection",
            "strength": "Smallest patch size achieved",
            "weakness": "Very high compute cost (~6s)"
        }
    ]
    
    for i, tech in enumerate(techniques):
        x_pos = 0.5 + (i * 3.17)
        
        # Main box
        tech_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(1.6), Inches(2.9), Inches(4.8)
        )
        tech_box.fill.solid()
        tech_box.fill.fore_color.rgb = RGBColor(250, 250, 250)
        tech_box.line.color.rgb = COLOR_BLUE
        tech_box.line.width = Pt(1.5)
        
        tf = tech_box.text_frame
        tf.word_wrap = True
        tf.margin_top = Inches(0.15)
        tf.margin_left = Inches(0.15)
        tf.margin_right = Inches(0.15)
        
        # Number badge
        p = tf.paragraphs[0]
        p.text = tech["num"]
        p.font.name = "Calibri"
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = COLOR_BLUE
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(6)
        
        # Name
        p = tf.add_paragraph()
        p.text = tech["name"]
        p.font.name = "Calibri"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(4)
        
        # Author
        p = tf.add_paragraph()
        p.text = tech["author"]
        p.font.name = "Calibri"
        p.font.size = Pt(10)
        p.font.italic = True
        p.font.color.rgb = COLOR_GRAY
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(10)
        
        # Description
        p = tf.add_paragraph()
        p.text = "Method:"
        p.font.name = "Calibri"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = COLOR_BLUE
        p.space_after = Pt(4)
        
        p = tf.add_paragraph()
        p.text = tech["desc"]
        p.font.name = "Calibri"
        p.font.size = Pt(9)
        p.font.color.rgb = COLOR_GRAY
        p.space_after = Pt(10)
        
        # Strength
        p = tf.add_paragraph()
        p.text = "✓ Strength:"
        p.font.name = "Calibri"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = COLOR_GREEN
        p.space_after = Pt(4)
        
        p = tf.add_paragraph()
        p.text = tech["strength"]
        p.font.name = "Calibri"
        p.font.size = Pt(9)
        p.font.color.rgb = COLOR_GRAY
        p.space_after = Pt(10)
        
        # Weakness
        p = tf.add_paragraph()
        p.text = "✗ Weakness:"
        p.font.name = "Calibri"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = COLOR_RED
        p.space_after = Pt(4)
        
        p = tf.add_paragraph()
        p.text = tech["weakness"]
        p.font.name = "Calibri"
        p.font.size = Pt(9)
        p.font.color.rgb = COLOR_GRAY
    
    # Slide number
    add_slide_number(slide, 5)
    
    # Notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """This slide introduces the three techniques we're comparing. First, Error-Bounded Delta-RLE 
by K. Zhang uses delta extraction, error bounding, and run-length encoding. It's fast when little changes, 
but performance degrades as mutation increases because RLE needs repetition. Second, RIFD-DLT Hybrid by Al Qerom 
rounds values first, then computes deltas and applies a discrete logarithmic transform. This maintains more consistent 
performance across different mutation levels. Third, TurboQuant by Zandieh and colleagues uses random rotation and 
quantized Johnson-Lindenstrauss projection. It was originally designed for large high-dimensional tensors where memory 
is the bottleneck. As we'll see, it produces the smallest patches but has enormous compute costs—around 6 seconds per update."""

def add_research_gap_slide(prs):
    """Slide 6: Research Gap and Contribution"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = "Research Gap and Our Contribution"
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    # Divider line
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    # Three-step progression
    steps = [
        {
            "num": "1",
            "title": "WHAT EXISTS",
            "content": "Previous research developed compression techniques for scientific data, images, and high-dimensional tensors, optimizing primarily for file size reduction.",
            "color": RGBColor(255, 243, 224)
        },
        {
            "num": "2",
            "title": "THE GAP",
            "content": "No comparative study measuring end-to-end performance (encode + transfer + decode) for real-time state updates at varying mutation levels.",
            "color": RGBColor(255, 235, 238)
        },
        {
            "num": "3",
            "title": "OUR CONTRIBUTION",
            "content": "A systematic timing study comparing three techniques at 0% to 60% mutation, judged against a 838.86 ms full resend baseline, measuring total time not just file size.",
            "color": RGBColor(232, 245, 233)
        }
    ]
    
    y_start = 1.6
    for i, step in enumerate(steps):
        y_pos = y_start + (i * 1.7)
        
        # Number circle
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(0.7), Inches(y_pos + 0.15), Inches(0.5), Inches(0.5)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = COLOR_BLUE
        circle.line.color.rgb = COLOR_NAVY
        
        circle_text = circle.text_frame
        p = circle_text.paragraphs[0]
        p.text = step["num"]
        p.font.name = "Calibri"
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE
        p.alignment = PP_ALIGN.CENTER
        circle_text.vertical_anchor = MSO_ANCHOR.MIDDLE
        
        # Content box
        content_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(1.5), Inches(y_pos), Inches(8), Inches(1.4)
        )
        content_box.fill.solid()
        content_box.fill.fore_color.rgb = step["color"]
        content_box.line.color.rgb = COLOR_LIGHT_GRAY
        
        cf = content_box.text_frame
        cf.word_wrap = True
        cf.margin_top = Inches(0.1)
        cf.margin_left = Inches(0.15)
        cf.margin_right = Inches(0.15)
        
        p = cf.paragraphs[0]
        p.text = step["title"]
        p.font.name = "Calibri"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY
        p.space_after = Pt(6)
        
        p = cf.add_paragraph()
        p.text = step["content"]
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_GRAY
    
    # Slide number
    add_slide_number(slide, 6)
    
    # Notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """This slide positions our research contribution. What exists: several compression techniques 
developed for different domains—scientific data, images, and high-dimensional tensors. These were optimized for file size. 
The gap: no one had done a systematic comparison measuring the complete end-to-end time for real-time state updates 
across different mutation levels. This matters because in real applications, you care about wall-clock time from 
when you start encoding to when the receiver finishes decoding. Our contribution: a like-for-like timing study of three 
techniques at six mutation levels, from 0% to 60%, measuring encoding, transfer, and decoding time together against 
a clear baseline. This gives practitioners actionable guidance on which technique to use in production."""

def add_pipeline_slide(prs):
    """Slide 7: System Architecture - Transfer Pipeline"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = "System Architecture: Transfer Pipeline"
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    # Divider line
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    # Pipeline stages
    stages = [
        ("Previous\nState", "Last synced\nsnapshot", RGBColor(255, 243, 224)),
        ("Delta\nExtraction", "Find what\nchanged", RGBColor(227, 242, 253)),
        ("Data\nCompression", "Shrink\nthe delta", RGBColor(227, 242, 253)),
        ("Network\nTransfer", "100 Mbps\nlink", RGBColor(232, 245, 233)),
        ("Decode &\nApply", "Rebuild\nstate", RGBColor(227, 242, 253))
    ]
    
    stage_width = 1.5
    stage_height = 1.3
    arrow_width = 0.4
    start_x = 0.8
    y_pos = 2.5
    
    for i, (title, subtitle, color) in enumerate(stages):
        x_pos = start_x + (i * (stage_width + arrow_width))
        
        # Stage box
        stage_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(y_pos), Inches(stage_width), Inches(stage_height)
        )
        stage_box.fill.solid()
        stage_box.fill.fore_color.rgb = color
        stage_box.line.color.rgb = COLOR_BLUE
        stage_box.line.width = Pt(2)
        
        tf = stage_box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(4)
        
        p = tf.add_paragraph()
        p.text = subtitle
        p.font.name = "Calibri"
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_GRAY
        p.alignment = PP_ALIGN.CENTER
        
        # Arrow (except after last stage)
        if i < len(stages) - 1:
            arrow_x = x_pos + stage_width
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(arrow_x), Inches(y_pos + 0.45), Inches(arrow_width), Inches(0.4)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = COLOR_BLUE
            arrow.line.fill.background()
    
    # Timing measurement box
    timing_box = slide.shapes.add_textbox(Inches(1.5), Inches(4.2), Inches(7), Inches(0.6))
    tf = timing_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "⏱ TIMING MEASUREMENT: T = T_encode + T_transfer + T_decode"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    p.alignment = PP_ALIGN.CENTER
    
    # Baseline comparison
    baseline_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(1.5), Inches(5.2), Inches(7), Inches(1.3)
    )
    baseline_box.fill.solid()
    baseline_box.fill.fore_color.rgb = RGBColor(255, 243, 224)
    baseline_box.line.color.rgb = COLOR_RED
    baseline_box.line.width = Pt(2)
    
    bf = baseline_box.text_frame
    bf.word_wrap = True
    bf.margin_top = Inches(0.15)
    
    p = bf.paragraphs[0]
    p.text = "FULL RESEND BASELINE (For Comparison)"
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLOR_RED
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(8)
    
    p = bf.add_paragraph()
    p.text = "Skips delta extraction and compression stages → Sends entire 10 MiB patch → Total time: 838.86 ms"
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.color.rgb = COLOR_GRAY
    p.alignment = PP_ALIGN.CENTER
    
    # Slide number
    add_slide_number(slide, 7)
    
    # Notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """This diagram shows our complete transfer pipeline. We start with the previous state—the last 
synced snapshot. Then we perform delta extraction to find what changed. Next, data compression shrinks that delta. 
The compressed patch travels over our 100 Mbps network link. Finally, the receiver decodes and applies the patch 
to rebuild the current state. Every update is timed end-to-end: encoding time plus transfer time plus decoding time. 
The full resend baseline skips the first three intelligent stages and just sends all 10 MiB, taking 838.86 ms with 
zero compute overhead. Our goal is to beat that number using smart compression and delta transfer."""

def add_experimental_setup_slide(prs):
    """Slide 8: Experimental Setup"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    title_frame = title_box.text_frame
    p = title_frame.paragraphs[0]
    p.text = "Experimental Setup and Protocol"
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    # Divider line
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    # Baseline box (prominent)
    baseline_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.7), Inches(1.5), Inches(3.8), Inches(2.2)
    )
    baseline_box.fill.solid()
    baseline_box.fill.fore_color.rgb = RGBColor(255, 243, 224)
    baseline_box.line.color.rgb = COLOR_RED
    baseline_box.line.width = Pt(3)
    
    bf = baseline_box.text_frame
    bf.word_wrap = True
    bf.margin_top = Inches(0.15)
    bf.margin_left = Inches(0.15)
    bf.margin_right = Inches(0.15)
    
    p = bf.paragraphs[0]
    p.text = "FULL RESEND BASELINE"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_RED
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(10)
    
    baseline_items = [
        ("Patch Size:", "10.00 MiB (uncompressed)"),
        ("Network:", "100 Mbps link"),
        ("Total Time:", "838.86 ms"),
        ("Compute:", "Zero overhead"),
        ("Goal:", "T < 838.86 ms")
    ]
    
    for label, value in baseline_items:
        p = bf.add_paragraph()
        p.text = label
        p.font.name = "Calibri"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = COLOR_NAVY
        p.space_after = Pt(2)
        
        p = bf.add_paragraph()
        p.text = value
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_GRAY
        p.space_after = Pt(8)
    
    # Test protocol - 4 steps
    protocol_title = slide.shapes.add_textbox(Inches(5), Inches(1.5), Inches(4.5), Inches(0.4))
    pt = protocol_title.text_frame
    p = pt.paragraphs[0]
    p.text = "TEST PROTOCOL"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    steps = [
        ("1. FIX", "One 10 MiB state patch\n100 Mbps network link"),
        ("2. MUTATE", "Change 0%, 5%, 15%, 30%,\n40%, and 60% of state"),
        ("3. TIME", "Record encode, transfer,\nand decode time"),
        ("4. COMPARE", "Calculate savings vs.\n838.86 ms baseline")
    ]
    
    for i, (title, desc) in enumerate(steps):
        y_pos = 2.0 + (i * 1.15)
        
        step_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(5), Inches(y_pos), Inches(4.5), Inches(1)
        )
        step_box.fill.solid()
        step_box.fill.fore_color.rgb = RGBColor(227, 242, 253)
        step_box.line.color.rgb = COLOR_BLUE
        
        sf = step_box.text_frame
        sf.word_wrap = True
        sf.margin_top = Inches(0.1)
        sf.margin_left = Inches(0.15)
        
        p = sf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = COLOR_BLUE
        p.space_after = Pt(4)
        
        p = sf.add_paragraph()
        p.text = desc
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_GRAY
    
    # Mutation level explanation
    mutation_box = slide.shapes.add_textbox(Inches(0.7), Inches(4), Inches(8.8), Inches(2.5))
    mf = mutation_box.text_frame
    mf.word_wrap = True
    
    p = mf.paragraphs[0]
    p.text = "MUTATION LEVEL: Share of state that changed between updates"
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    p.space_after = Pt(10)
    
    mutation_examples = [
        ("0% mutation:", "No changes (best case for delta transfer)"),
        ("15% mutation:", "Light updates (typical gaming scenario)"),
        ("30% mutation:", "Moderate changes"),
        ("60% mutation:", "Heavy changes (stress test)")
    ]
    
    for label, desc in mutation_examples:
        p = mf.add_paragraph()
        p.text = f"{label} {desc}"
        p.font.name = "Calibri"
        p.font.size = Pt(12)
        p.font.color.rgb = COLOR_GRAY
        p.space_after = Pt(6)
    
    # Slide number
    add_slide_number(slide, 8)
    
    # Notes
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = """Our experimental setup has a clear baseline and rigorous protocol. The full resend baseline 
sends 10 MiB uncompressed over 100 Mbps, taking exactly 838.86 ms with zero compute. Our protocol has four steps. 
First, we fix the parameters: one 10 MiB patch and one network speed. Second, we mutate the state at different levels 
from 0% to 60%. Third, we time each stage—encode, transfer, decode. Fourth, we compare total time against the baseline. 
Mutation level is critical. At 0%, nothing changed, so delta transfer has maximum advantage. At 60%, more than half 
the state changed, which is a stress test for compression algorithms. Real gaming scenarios typically see 15-30% mutation."""

def add_slide_number(slide, number):
    """Add slide number to bottom right"""
    num_box = slide.shapes.add_textbox(Inches(9), Inches(7), Inches(0.4), Inches(0.3))
    nf = num_box.text_frame
    p = nf.paragraphs[0]
    p.text = str(number)
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.color.rgb = COLOR_GRAY
    p.alignment = PP_ALIGN.RIGHT

# Create the presentation
def create_presentation():
    """Create the complete professional presentation"""
    prs = Presentation()
    
    # Set slide size to widescreen 16:9
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    print("Creating slides...")
    print("  [1/16] Title slide")
    add_title_slide(prs)
    
    print("  [2/16] Overview slide")
    add_overview_slide(prs)
    
    print("  [3/16] Problem definition")
    add_problem_definition_slide(prs)
    
    print("  [4/16] Aims and objectives")
    add_aims_objectives_slide(prs)
    
    print("  [5/16] Literature review")
    add_literature_review_slide(prs)
    
    print("  [6/16] Research gap")
    add_research_gap_slide(prs)
    
    print("  [7/16] Pipeline architecture")
    add_pipeline_slide(prs)
    
    print("  [8/16] Experimental setup")
    add_experimental_setup_slide(prs)
    
    # We'll continue with more slides in the next part
    print("  [9/16] Results - Delta-RLE (to be added)")
    print("  [10/16] Results - RIFD-DLT (to be added)")
    print("  [11/16] Results - TurboQuant (to be added)")
    print("  [12/16] Comparative analysis (to be added)")
    print("  [13/16] Key findings (to be added)")
    print("  [14/16] Recommendations (to be added)")
    print("  [15/16] Limitations (to be added)")
    print("  [16/16] References (to be added)")
    
    # Save
    output_path = r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\Cloud_Arena_Low_Bandwidth_Final_Presentation.pptx"
    prs.save(output_path)
    print(f"\n✓ Presentation saved to: {output_path}")
    return output_path

if __name__ == "__main__":
    create_presentation()
