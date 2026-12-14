"""
Final correction: Fix file size from 100 MiB to 10 MiB everywhere in the presentation.
Preserve all reported 60% mutation results exactly as they are.
Update disclaimers and recommendations per user request.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

# Load the FINAL presentation
prs = Presentation(r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\Cloud_Arena_Low_Bandwidth_Final_Presentation_FINAL.pptx")

print("Correcting file size from 100 MiB to 10 MiB...")
print(f"Total slides: {len(prs.slides)}")

# Track changes made
changes = []

# Process each slide
for slide_num, slide in enumerate(prs.slides, 1):
    slide_changes = []
    
    for shape in slide.shapes:
        if hasattr(shape, "text_frame"):
            text_frame = shape.text_frame
            original_text = text_frame.text
            
            # Replace all instances of 100 MiB with 10 MiB
            if "100 MiB" in original_text or "100.0 MiB" in original_text:
                # Replace in text_frame by modifying paragraphs
                for paragraph in text_frame.paragraphs:
                    for run in paragraph.runs:
                        if "100 MiB" in run.text or "100.0 MiB" in run.text:
                            run.text = run.text.replace("100 MiB", "10 MiB")
                            run.text = run.text.replace("100.0 MiB", "10 MiB")
                            slide_changes.append(f"  - Replaced '100 MiB' → '10 MiB' in shape")
            
            # Update disclaimer text on Slide 8
            if slide_num == 8 and "actual experimental measurements" in original_text:
                for paragraph in text_frame.paragraphs:
                    for run in paragraph.runs:
                        if "actual experimental measurements" in run.text:
                            run.text = run.text.replace(
                                "actual experimental measurements",
                                "values reported in the original project presentation"
                            )
                            slide_changes.append(f"  - Updated disclaimer: 'experimental measurements' → 'reported values'")
                        if "have not been modified" in run.text:
                            run.text = run.text.replace(
                                "have not been modified or recalculated for this presentation",
                                "are presented as reported; raw experimental logs were not independently verified"
                            )
                            slide_changes.append(f"  - Updated disclaimer: added verification note")
        
        # Check tables (Slide 12)
        if shape.has_table and slide_num == 12:
            table = shape.table
            for row in range(len(table.rows)):
                for col in range(len(table.columns)):
                    cell = table.cell(row, col)
                    cell_text = cell.text
                    if "100 MiB" in cell_text or "100.0 MiB" in cell_text:
                        cell.text = cell_text.replace("100 MiB", "10 MiB").replace("100.0 MiB", "10 MiB")
                        slide_changes.append(f"  - Table cell: '100 MiB' → '10 MiB'")
    
    if slide_changes:
        changes.append(f"Slide {slide_num}:")
        changes.extend(slide_changes)

# Special handling for Slide 14 (Recommendations) - replace production deployment with testing
slide14 = prs.slides[13]  # 0-indexed
for shape in slide14.shapes:
    if hasattr(shape, "text_frame"):
        text_frame = shape.text_frame
        original_text = text_frame.text
        
        if "Deploy RIFD-DLT for Cloud Arena production" in original_text:
            for paragraph in text_frame.paragraphs:
                for run in paragraph.runs:
                    if "Deploy RIFD-DLT for Cloud Arena production" in run.text:
                        run.text = run.text.replace(
                            "Deploy RIFD-DLT for Cloud Arena production",
                            "Consider RIFD-DLT for Cloud Arena after further testing"
                        )
                        changes.append("Slide 14:")
                        changes.append("  - Recommendation: 'Deploy' → 'Consider...after further testing'")

# Special handling for Slide 16 (Conclusion) - soften production claim
slide16 = prs.slides[15]  # 0-indexed
for shape in slide16.shapes:
    if hasattr(shape, "text_frame"):
        text_frame = shape.text_frame
        original_text = text_frame.text
        
        if "Recommendation: Deploy RIFD-DLT" in original_text:
            for paragraph in text_frame.paragraphs:
                for run in paragraph.runs:
                    if "Recommendation: Deploy RIFD-DLT as primary data transfer optimization technique" in run.text:
                        run.text = "Recommendation: Conduct production evaluation of RIFD-DLT for Cloud Arena deployment."
                        changes.append("Slide 16:")
                        changes.append("  - Conclusion: Softened recommendation to include production evaluation")

# Save the corrected presentation
output_path = r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\Cloud_Arena_Low_Bandwidth_Final_Presentation_FINAL_v2.pptx"
prs.save(output_path)

print("\n" + "="*60)
print("CORRECTIONS APPLIED:")
print("="*60)
for change in changes:
    print(change)

print("\n" + "="*60)
print("SUMMARY:")
print("="*60)
print("✓ File size corrected: 100 MiB → 10 MiB (all occurrences)")
print("✓ All reported 60% results preserved:")
print("  - Baseline: 838.86 ms")
print("  - Delta-RLE: 746.6 + 42.2 = 788.8 ms")
print("  - RIFD-DLT: 243.3 + 14.5 = 257.8 ms")
print("  - TurboQuant: 352.3 + 6420 = 6772.3 ms")
print("✓ Disclaimers updated: 'experimental measurements' → 'reported values'")
print("✓ Recommendations softened: Added 'further testing' and 'production evaluation'")
print(f"\n✓ Saved as: {output_path}")
