import zipfile, xml.etree.ElementTree as ET, docx

with zipfile.ZipFile("Template - Report - CSE-AIE (1).docx") as z:
    print("Template zip files:", z.namelist())

doc = docx.Document("Template - Report - CSE-AIE (1).docx")
for si, sec in enumerate(doc.sections):
    print(f"\n=== SECTION {si} ===")
    print(f"w={sec.page_width.inches:.2f}, h={sec.page_height.inches:.2f}, L={sec.left_margin.inches:.2f}, R={sec.right_margin.inches:.2f}, T={sec.top_margin.inches:.2f}, B={sec.bottom_margin.inches:.2f}, hdrDist={sec.header_distance.inches:.2f}, ftrDist={sec.footer_distance.inches:.2f}, diffFirst={sec.different_first_page_header_footer}")
    for kind, hf in [("Header", sec.header), ("FirstHeader", sec.first_page_header), ("Footer", sec.footer), ("FirstFooter", sec.first_page_footer)]:
        txt = [p.text for p in hf.paragraphs]
        has_pg = "PAGE" in hf._element.xml
        print(f"  {kind}: linked={hf.is_linked_to_previous} has_PAGE={has_pg} texts={txt}")

print("\n=== ALL PARAGRAPHS ===")
for i, p in enumerate(doc.paragraphs):
    xml_s = p._p.xml
    has_img = "blip" in xml_s or "drawing" in xml_s
    has_pb = "pageBreakBefore" in xml_s or 'type="page"' in xml_s
    has_sec = "sectPr" in xml_s
    ppr = p._p.pPr
    ls = ppr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}spacing") if ppr is not None else None
    ls_str = ET.tostring(ls, encoding="unicode") if ls is not None else ""
    runs_info = [(r.font.name, r.font.size.pt if r.font.size else None, r.bold, r.italic) for r in p.runs[:2]]
    print(f"{i:03d} [{p.style.name}] img={has_img} pb={has_pb} sec={has_sec} align={p.alignment} {ls_str} runs={runs_info} | {repr(p.text)}")
