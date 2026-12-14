"""
Extract and analyze PowerPoint content from XML files
"""
import os
import xml.etree.ElementTree as ET
from pathlib import Path

def clean_text(text):
    """Clean and normalize text"""
    if text is None:
        return ""
    return ' '.join(text.split())

def extract_text_from_element(element, namespaces):
    """Recursively extract all text from an XML element"""
    texts = []
    
    # Find all text elements
    for t_elem in element.findall('.//a:t', namespaces):
        if t_elem.text:
            texts.append(t_elem.text)
    
    return ' '.join(texts)

def analyze_slide(slide_path):
    """Extract content from a single slide XML file"""
    namespaces = {
        'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
        'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    }
    
    tree = ET.parse(slide_path)
    root = tree.getroot()
    
    slide_content = {
        'title': '',
        'content': [],
        'notes': ''
    }
    
    # Extract title (usually the first text box)
    title_elem = root.find('.//p:cSld/p:spTree/p:sp[1]//a:t', namespaces)
    if title_elem is not None and title_elem.text:
        slide_content['title'] = clean_text(title_elem.text)
    
    # Extract all text content from shapes
    for shape in root.findall('.//p:cSld/p:spTree/p:sp', namespaces):
        text = extract_text_from_element(shape, namespaces)
        if text and text != slide_content['title']:
            slide_content['content'].append(clean_text(text))
    
    return slide_content

def extract_speaker_notes(notes_path):
    """Extract speaker notes from slide notes file"""
    if not os.path.exists(notes_path):
        return ""
    
    namespaces = {
        'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'
    }
    
    tree = ET.parse(notes_path)
    root = tree.getroot()
    
    notes_text = extract_text_from_element(root, namespaces)
    return clean_text(notes_text)

def main():
    extract_dir = Path(r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\temp_extract")
    slides_dir = extract_dir / "ppt" / "slides"
    notes_dir = extract_dir / "ppt" / "notesSlides"
    
    output_lines = []
    output_lines.append("=" * 80)
    output_lines.append("POWERPOINT CONTENT ANALYSIS")
    output_lines.append("=" * 80)
    output_lines.append("")
    
    # Get all slide files
    slide_files = sorted([f for f in os.listdir(slides_dir) if f.startswith('slide') and f.endswith('.xml')])
    
    for i, slide_file in enumerate(slide_files, 1):
        slide_path = slides_dir / slide_file
        slide_num = slide_file.replace('slide', '').replace('.xml', '')
        notes_path = notes_dir / f"notesSlide{slide_num}.xml"
        
        output_lines.append(f"\n{'=' * 80}")
        output_lines.append(f"SLIDE {i}")
        output_lines.append(f"{'=' * 80}\n")
        
        # Extract slide content
        slide_data = analyze_slide(slide_path)
        
        output_lines.append(f"TITLE: {slide_data['title']}")
        output_lines.append(f"\nCONTENT:")
        for content in slide_data['content']:
            output_lines.append(f"  • {content}")
        
        # Extract speaker notes
        notes = extract_speaker_notes(notes_path)
        if notes:
            output_lines.append(f"\nSPEAKER NOTES:")
            output_lines.append(f"  {notes}")
        else:
            output_lines.append(f"\nSPEAKER NOTES: None")
        
        output_lines.append("")
    
    # Write to output file
    output_path = Path(r"c:\Users\rdeek\Desktop\sem5\cloud\project\thin_client\thin_client\ppt\original_presentation_analysis.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))
    
    print(f"Analysis complete! Output saved to: {output_path}")
    print(f"Total slides analyzed: {len(slide_files)}")

if __name__ == "__main__":
    main()
