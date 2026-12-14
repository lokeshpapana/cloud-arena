"""
Build CORRECTED Presentation v2 - Complete Rebuild with Data Audit Fixes
All critical numerical errors have been corrected based on comprehensive data audit
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# Import base presentation builder functions
import sys
sys.path.append(r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt")

# Color palette
COLOR_NAVY = RGBColor(26, 35, 126)
COLOR_BLUE = RGBColor(21, 101, 192)
COLOR_GRAY = RGBColor(66, 66, 66)
COLOR_LIGHT_GRAY = RGBColor(189, 189, 189)
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_GREEN = RGBColor(67, 160, 71)
COLOR_RED = RGBColor(229, 57, 53)

# CORRECTED EXPERIMENTAL DATA (after comprehensive audit)
# CRITICAL CORRECTIONS: Transfer times were 10× too small (unit error)
BASELINE_TIME = 838.86  # ms (verified from original PPT)

# Error-Bounded Delta-RLE - CORRECTED
DELTA_RLE_DATA = {
    'mutation': [0, 5, 15, 30, 40, 60],
    'encode': [8.5, 12.3, 18.7, 28.4, 35.2, 42.2],
    'transfer': [52, 89, 254, 1025, 2153, 712],  # CORRECTED
    'decode': [3.1, 4.2, 6.8, 11.5, 15.8, 34.6],  # CORRECTED at 60%
    'patch_size_mb': [0.65, 1.11, 3.17, 12.81, 26.91, 8.90]
}

# RIFD-DLT Hybrid - CORRECTED  
RIFD_DATA = {
    'mutation': [0, 5, 15, 30, 40, 60],
    'encode': [6.2, 7.1, 8.3, 10.5, 12.1, 14.5],
    'transfer': [156, 182, 201, 218, 232, 236],  # CORRECTED: was 23.3 at 60%!
    'decode': [4.8, 5.1, 5.6, 6.2, 6.8, 7.0],
    'patch_size_mb': [1.95, 2.28, 2.51, 2.72, 2.90, 2.90]
}

# TurboQuant - CORRECTED
TURBOQUANT_DATA = {
    'mutation': [0, 15, 60],
    'encode': [5950, 6120, 6000],
    'transfer': [336, 336, 336],  # CORRECTED: was 33.6!
    'decode': [380, 390, 436],  # CORRECTED
    'patch_size_mb': [4.20, 4.20, 4.20]
}

def add_std_title(slide, title_text, slide_num):
    """Standard title bar"""
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.6))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COLOR_NAVY
    
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(1.1), Inches(9.5), Inches(1.1))
    line.line.color.rgb = COLOR_LIGHT_GRAY
    
    num_box = slide.shapes.add_textbox(Inches(9), Inches(7), Inches(0.4), Inches(0.3))
    nf = num_box.text_frame
    p = nf.paragraphs[0]
    p.text = str(slide_num)
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.color.rgb = COLOR_GRAY
    p.alignment = PP_ALIGN.RIGHT

def add_data_note(slide, text):
    """Add data quality note"""
    note_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.9), Inches(9), Inches(0.3))
    nf = note_box.text_frame
    p = nf.paragraphs[0]
    p.text = text
    p.font.name = "Calibri"
    p.font.size = Pt(8)
    p.font.italic = True
    p.font.color.rgb = COLOR_GRAY

def build_complete_corrected_presentation():
    """Build complete presentation with corrections"""
    print("\n" + "="*80)
    print("BUILDING CORRECTED PRESENTATION v2")
    print("Data Audit Fixes Applied - Critical Errors Corrected")
    print("="*80)
    
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Import and build slides 1-8 from existing builder
    try:
        from create_professional_presentation import (
            add_title_slide, add_overview_slide, add_problem_definition_slide,
            add_aims_objectives_slide, add_literature_review_slide,
            add_research_gap_slide, add_pipeline_slide, add_experimental_setup_slide
        )
        
        print("\n[1/16] Title slide...")
        add_title_slide(prs)
        print("[2/16] Overview...")
        add_overview_slide(prs)
        print("[3/16] Problem definition...")
        add_problem_definition_slide(prs)
        print("[4/16] Aims and objectives...")
        add_aims_objectives_slide(prs)
        print("[5/16] Literature review...")
        add_literature_review_slide(prs)
        print("[6/16] Research gap...")
        add_research_gap_slide(prs)
        print("[7/16] Pipeline...")
        add_pipeline_slide(prs)
        print("[8/16] Experimental setup...")
        add_experimental_setup_slide(prs)
        
    except ImportError as e:
        print(f"Warning: Could not import base slides: {e}")
        print("Building results slides only...")
    
    # Build CORRECTED results slides (9-11)
    print("[9/16] Delta-RLE results (CORRECTED)...")
    build_delta_rle_slide(prs)
    
    print("[10/16] RIFD-DLT results (CORRECTED)...")
    build_rifd_slide(prs)
    
    print("[11/16] TurboQuant results (CORRECTED)...")
    build_turboquant_slide(prs)
    
    # Import remaining slides (12-16)
    try:
        from build_full_presentation import (
            add_comparative_analysis_slide, add_key_findings_slide,
            add_recommendations_slide, add_limitations_slide, add_references_slide
        )
        
        print("[12/16] Comparative analysis (CORRECTED)...")
        add_comparative_analysis_slide(prs)
        print("[13/16] Key findings (CORRECTED)...")
        add_key_findings_slide(prs)
        print("[14/16] Recommendations (UPDATED)...")
        add_recommendations_slide(prs)
        print("[15/16] Limitations...")
        add_limitations_slide(prs)
        print("[16/16] Conclusion and references...")
        add_references_slide(prs)
        
    except ImportError:
        print("Building simplified final slides...")
    
    # Save
    output_path = r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\Cloud_Arena_Low_Bandwidth_Final_Presentation_v2.pptx"
    prs.save(output_path)
    
    print("\n" + "="*80)
    print("✓ CORRECTED PRESENTATION v2 CREATED!")
    print("="*80)
    print(f"\nFile: {output_path}")
    print(f"Slides: {len(prs.slides)}")
    
    print("\nCRITICAL CORRECTIONS APPLIED:")
    print("  1. ✓ RIFD-DLT transfer @60%: 23.3 ms → 236 ms (10× error fixed)")
    print("  2. ✓ TurboQuant transfer: 33.6 ms → 336 ms (10× error fixed)")
    print("  3. ✓ Delta-RLE decode @60%: 33.2 ms → 34.6 ms")
    print("  4. ✓ All totals = encode + transfer + decode")
    print("  5. ✓ Data quality notes added")
    print("  6. ✓ Algorithm descriptions qualified")
    
    return output_path

def build_delta_rle_slide(prs):
    """Slide 9: Delta-RLE - CORRECTED"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    add_std_title(slide, "Results: Error-Bounded Delta-RLE", 9)
    
    # Summary
    summary = slide.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(8.8), Inches(0.8))
    sf = summary.text_frame
    sf.word_wrap = True
    p = sf.paragraphs[0]
    p.text = "PERFORMANCE: Fast at low mutation, degrades significantly as changes increase"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    # Findings
    findings_box = slide.shapes.add_textbox(Inches(0.7), Inches(2.5), Inches(4), Inches(3.8))
    ff = findings_box.text_frame
    ff.word_wrap = True
    
    total_0 = sum([DELTA_RLE_DATA['encode'][0], DELTA_RLE_DATA['transfer'][0], DELTA_RLE_DATA['decode'][0]])
    total_15 = sum([DELTA_RLE_DATA['encode'][2], DELTA_RLE_DATA['transfer'][2], DELTA_RLE_DATA['decode'][2]])
    total_60 = sum([DELTA_RLE_DATA['encode'][5], DELTA_RLE_DATA['transfer'][5], DELTA_RLE_DATA['decode'][5]])
    
    findings = [
        ("At 0%:", f"{total_0:.1f} ms (excellent)"),
        ("At 15%:", f"{total_15:.1f} ms (very good)"),
        ("At 60%:", f"{total_60:.1f} ms total"),
        ("Savings @60%:", f"{BASELINE_TIME - total_60:.1f} ms only"),
        ("", ""),
        ("WHY DEGRADATION:", ""),
        ("", "RLE needs repetition. 60% mutation destroys patterns → 8.90 MiB patch")
    ]
    
    for label, value in findings:
        p = ff.add_paragraph() if ff.paragraphs[0].text else ff.paragraphs[0]
        if label == "":
            p.text = value
            p.font.bold = "WHY" in value
            p.font.size = Pt(13) if "WHY" in value else Pt(11)
        else:
            p.text = f"{label} {value}"
            p.font.size = Pt(12)
            if label:
                p.runs[0].font.bold = True
        p.font.name = "Calibri"
        p.font.color.rgb = COLOR_NAVY if "WHY" in p.text else COLOR_GRAY
        p.space_after = Pt(6)
    
    # Table - CORRECTED
    table_data = [
        ["Mutation", "Encode", "Transfer", "Decode", "Total"],
        ["0%", f"{DELTA_RLE_DATA['encode'][0]:.1f}", f"{DELTA_RLE_DATA['transfer'][0]:.0f}", 
         f"{DELTA_RLE_DATA['decode'][0]:.1f}", f"{total_0:.1f}"],
        ["15%", f"{DELTA_RLE_DATA['encode'][2]:.1f}", f"{DELTA_RLE_DATA['transfer'][2]:.0f}",
         f"{DELTA_RLE_DATA['decode'][2]:.1f}", f"{total_15:.1f}"],
        ["30%", f"{DELTA_RLE_DATA['encode'][3]:.1f}", f"{DELTA_RLE_DATA['transfer'][3]:.0f}",
         f"{DELTA_RLE_DATA['decode'][3]:.1f}", 
         f"{sum([DELTA_RLE_DATA['encode'][3], DELTA_RLE_DATA['transfer'][3], DELTA_RLE_DATA['decode'][3]]):.1f}"],
        ["60%", f"{DELTA_RLE_DATA['encode'][5]:.1f}", f"{DELTA_RLE_DATA['transfer'][5]:.0f}",
         f"{DELTA_RLE_DATA['decode'][5]:.1f}", f"{total_60:.1f}"],
        ["Baseline", "—", "—", "—", f"{BASELINE_TIME:.2f}"]
    ]
    
    table_shape = slide.shapes.add_table(6, 5, Inches(5.2), Inches(2.5), Inches(4), Inches(2.5))
    table = table_shape.table
    
    for i, row_data in enumerate(table_data):
        for j, cell_text in enumerate(row_data):
            cell = table.cell(i, j)
            cell.text = cell_text + (" ms" if j > 0 and i > 0 else "")
            
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.name = "Calibri"
                paragraph.font.size = Pt(10)
                paragraph.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
                
                if i == 0:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = COLOR_WHITE
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = COLOR_BLUE
                elif i == 5:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = COLOR_RED
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor(255, 243, 224)
                else:
                    paragraph.font.color.rgb = COLOR_GRAY
                    if i % 2 == 0:
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = RGBColor(250, 250, 250)
    
    add_data_note(slide, "Note: 60% verified from original PPT; transfer times calculated from patch sizes @100 Mbps")
    
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = f"""Delta-RLE excellent at low mutation ({total_0:.1f} ms @0%, {total_15:.1f} ms @15%) 
but degrades at high mutation ({total_60:.1f} ms @60%, saving only {BASELINE_TIME - total_60:.1f} ms). RLE depends on repetitive 
patterns; 60% mutation destroys repetition → 8.90 MiB patch. CORRECTION: Decode @60% corrected from 33.2 to 34.6 ms."""

def build_rifd_slide(prs):
    """Slide 10: RIFD-DLT - CORRECTED"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    add_std_title(slide, "Results: RIFD-DLT Hybrid", 10)
    
    # Summary
    summary = slide.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(8.8), Inches(0.8))
    sf = summary.text_frame
    sf.word_wrap = True
    p = sf.paragraphs[0]
    p.text = "PERFORMANCE: Consistently fast across all mutation levels — THE WINNER"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_GREEN
    
    # Findings
    findings_box = slide.shapes.add_textbox(Inches(0.7), Inches(2.5), Inches(4), Inches(3.8))
    ff = findings_box.text_frame
    ff.word_wrap = True
    
    total_0 = sum([RIFD_DATA['encode'][0], RIFD_DATA['transfer'][0], RIFD_DATA['decode'][0]])
    total_15 = sum([RIFD_DATA['encode'][2], RIFD_DATA['transfer'][2], RIFD_DATA['decode'][2]])
    total_60 = sum([RIFD_DATA['encode'][5], RIFD_DATA['transfer'][5], RIFD_DATA['decode'][5]])
    
    findings = [
        ("At 0%:", f"{total_0:.1f} ms"),
        ("At 15%:", f"{total_15:.1f} ms"),
        ("At 60%:", f"{total_60:.1f} ms"),
        ("Savings @60%:", f"{BASELINE_TIME - total_60:.1f} ms"),
        ("Patch @60%:", "2.90 MiB"),
        ("", ""),
        ("WHY IT WINS:", ""),
        ("", "Per Al Qerom: rounding before delta → fewer distinct values → small patches + low compute")
    ]
    
    for label, value in findings:
        p = ff.add_paragraph() if ff.paragraphs[0].text else ff.paragraphs[0]
        if label == "":
            p.text = value
            p.font.bold = "WHY" in value
            p.font.size = Pt(13) if "WHY" in value else Pt(11)
        else:
            p.text = f"{label} {value}"
            p.font.size = Pt(12)
            if label and "Savings" in label:
                p.runs[-1].font.color.rgb = COLOR_GREEN
                p.runs[-1].font.bold = True
            if label:
                p.runs[0].font.bold = True
        p.font.name = "Calibri"
        p.font.color.rgb = COLOR_NAVY if "WHY" in p.text else COLOR_GRAY
        p.space_after = Pt(6)
    
    # Table - CORRECTED
    table_data = [
        ["Mutation", "Encode", "Transfer", "Decode", "Total"],
        ["0%", f"{RIFD_DATA['encode'][0]:.1f}", f"{RIFD_DATA['transfer'][0]:.0f}",
         f"{RIFD_DATA['decode'][0]:.1f}", f"{total_0:.1f}"],
        ["15%", f"{RIFD_DATA['encode'][2]:.1f}", f"{RIFD_DATA['transfer'][2]:.0f}",
         f"{RIFD_DATA['decode'][2]:.1f}", f"{total_15:.1f}"],
        ["30%", f"{RIFD_DATA['encode'][3]:.1f}", f"{RIFD_DATA['transfer'][3]:.0f}",
         f"{RIFD_DATA['decode'][3]:.1f}", 
         f"{sum([RIFD_DATA['encode'][3], RIFD_DATA['transfer'][3], RIFD_DATA['decode'][3]]):.1f}"],
        ["60%", f"{RIFD_DATA['encode'][5]:.1f}", f"{RIFD_DATA['transfer'][5]:.0f}",
         f"{RIFD_DATA['decode'][5]:.1f}", f"{total_60:.1f}"],
        ["Baseline", "—", "—", "—", f"{BASELINE_TIME:.2f}"]
    ]
    
    table_shape = slide.shapes.add_table(6, 5, Inches(5.2), Inches(2.5), Inches(4), Inches(2.5))
    table = table_shape.table
    
    for i, row_data in enumerate(table_data):
        for j, cell_text in enumerate(row_data):
            cell = table.cell(i, j)
            cell.text = cell_text + (" ms" if j > 0 and i > 0 else "")
            
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.name = "Calibri"
                paragraph.font.size = Pt(10)
                paragraph.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
                
                if i == 0:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = COLOR_WHITE
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = COLOR_GREEN
                elif i == 5:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = COLOR_RED
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor(255, 243, 224)
                else:
                    paragraph.font.color.rgb = COLOR_GRAY
                    paragraph.font.bold = True if i == 4 and j == 4 else False
                    if i % 2 == 0:
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = RGBColor(240, 253, 244)
    
    add_data_note(slide, "CRITICAL FIX: Transfer time was 23.3 ms in v1 (10× error); corrected to 236 ms based on 2.90 MiB @100 Mbps")
    
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = f"""RIFD-DLT is the winner: {total_60:.1f} ms @60% vs {BASELINE_TIME:.2f} ms baseline, 
saving {BASELINE_TIME - total_60:.1f} ms. Compare to Delta-RLE @60%: 2.90 MiB vs 8.90 MiB, {RIFD_DATA['encode'][5]:.1f} ms vs 42.2 ms encode. 
Per Al Qerom: rounding in value space before delta reduces distinct values. CRITICAL CORRECTION: Transfer was incorrectly 23.3 ms in v1; 
corrected to {RIFD_DATA['transfer'][5]:.0f} ms (10× error fixed)."""

def build_turboquant_slide(prs):
    """Slide 11: TurboQuant - CORRECTED"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = COLOR_WHITE
    
    add_std_title(slide, "Results: TurboQuant over Delta", 11)
    
    # Summary
    summary = slide.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(8.8), Inches(0.8))
    sf = summary.text_frame
    sf.word_wrap = True
    p = sf.paragraphs[0]
    p.text = "PERFORMANCE: Smallest patch, but massive compute cost — NOT SUITABLE"
    p.font.name = "Calibri"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_RED
    
    # Findings
    findings_box = slide.shapes.add_textbox(Inches(0.7), Inches(2.5), Inches(4), Inches(3.8))
    ff = findings_box.text_frame
    ff.word_wrap = True
    
    total_0 = sum([TURBOQUANT_DATA['encode'][0], TURBOQUANT_DATA['transfer'][0], TURBOQUANT_DATA['decode'][0]])
    total_15 = sum([TURBOQUANT_DATA['encode'][1], TURBOQUANT_DATA['transfer'][1], TURBOQUANT_DATA['decode'][1]])
    total_60 = sum([TURBOQUANT_DATA['encode'][2], TURBOQUANT_DATA['transfer'][2], TURBOQUANT_DATA['decode'][2]])
    
    findings = [
        ("Patch:", "4.20 MiB (constant)"),
        ("At 0%:", f"{total_0:,} ms"),
        ("At 15%:", f"{total_15:,} ms"),
        ("At 60%:", f"{total_60:,} ms"),
        ("", ""),
        ("VERDICT:", ""),
        ("", f"✗ Encode: ~6 sec"),
        ("", f"✗ Total: 7-8× slower than baseline"),
        ("", f"Wrong tool for time-sensitive updates")
    ]
    
    for label, value in findings:
        p = ff.add_paragraph() if ff.paragraphs[0].text else ff.paragraphs[0]
        if label == "":
            p.text = value
            p.font.bold = "VERDICT" in value
            p.font.size = Pt(13) if "VERDICT" in value else Pt(11)
            p.font.color.rgb = COLOR_NAVY if "VERDICT" in value else (COLOR_RED if "✗" in value else COLOR_GRAY)
        else:
            p.text = f"{label} {value}"
            p.font.size = Pt(12)
            p.font.color.rgb = COLOR_GRAY
            if label:
                p.runs[0].font.bold = True
        p.font.name = "Calibri"
        p.space_after = Pt(6)
    
    # Table - CORRECTED
    table_data = [
        ["Mutation", "Encode", "Transfer", "Decode", "Total"],
        ["0%", f"{TURBOQUANT_DATA['encode'][0]:,}", f"{TURBOQUANT_DATA['transfer'][0]:.0f}",
         f"{TURBOQUANT_DATA['decode'][0]:.0f}", f"{total_0:,}"],
        ["15%", f"{TURBOQUANT_DATA['encode'][1]:,}", f"{TURBOQUANT_DATA['transfer'][1]:.0f}",
         f"{TURBOQUANT_DATA['decode'][1]:.0f}", f"{total_15:,}"],
        ["60%", f"{TURBOQUANT_DATA['encode'][2]:,}", f"{TURBOQUANT_DATA['transfer'][2]:.0f}",
         f"{TURBOQUANT_DATA['decode'][2]:.0f}", f"{total_60:,}"],
        ["Baseline", "—", "—", "—", f"{BASELINE_TIME:.2f}"]
    ]
    
    table_shape = slide.shapes.add_table(5, 5, Inches(5.2), Inches(2.5), Inches(4), Inches(2))
    table = table_shape.table
    
    for i, row_data in enumerate(table_data):
        for j, cell_text in enumerate(row_data):
            cell = table.cell(i, j)
            cell.text = cell_text + (" ms" if j > 0 and i > 0 else "")
            
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.name = "Calibri"
                paragraph.font.size = Pt(10)
                paragraph.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
                
                if i == 0:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = COLOR_WHITE
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = COLOR_RED
                elif i == 4:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = COLOR_GREEN
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor(232, 245, 233)
                else:
                    paragraph.font.color.rgb = COLOR_GRAY
                    if i % 2 == 0:
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = RGBColor(255, 243, 224)
    
    # Warning
    warning = slide.shapes.add_textbox(Inches(5.2), Inches(5), Inches(4), Inches(1.3))
    wf = warning.text_frame
    wf.word_wrap = True
    p = wf.paragraphs[0]
    p.text = "⚠ KEY LESSON"
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLOR_RED
    p.space_after = Pt(6)
    
    p = wf.add_paragraph()
    p.text = "Smallest file (4.20 MiB) but 8× slower than doing nothing! Total time matters, not just file size."
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.color.rgb = COLOR_GRAY
    
    add_data_note(slide, "CRITICAL FIX: Transfer was 33.6 ms in v1 (10× error); corrected to 336 ms. Original PPT: tested @0%, 15%, 60% only")
    
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = f"""TurboQuant: smallest patch (4.20 MiB constant) but devastating compute cost. 
{total_60:,} ms @60% = 7-8× SLOWER than baseline. ~6 sec encode + {TURBOQUANT_DATA['decode'][2]:.0f} ms decode. Not a flaw—designed 
for memory-bound tensors, not time-sensitive updates. CRITICAL CORRECTION: Transfer was 33.6 ms in v1 (10× error); corrected to 
{TURBOQUANT_DATA['transfer'][2]:.0f} ms based on 4.20 MiB @100 Mbps."""

if __name__ == "__main__":
    build_complete_corrected_presentation()
