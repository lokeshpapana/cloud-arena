import json
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

prs = Presentation("Cloud_Arena_Complete_AlignAI_Style.pptx")
print(f"Slide width: {prs.slide_width.inches:.2f} in, height: {prs.slide_height.inches:.2f} in")
print(f"Total slides: {len(prs.slides)}")
print("Layouts:", [l.name for l in prs.slide_layouts])

summary = []
for idx, slide in enumerate(prs.slides, 1):
    s_info = {
        "slide": idx,
        "layout": slide.slide_layout.name,
        "bg_fill": str(slide.background.fill.type) if slide.background.fill else None,
        "shapes_count": len(slide.shapes),
        "images": 0,
        "tables": 0,
        "charts": 0,
        "notes": slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else "",
        "shapes": []
    }
    for sh in slide.shapes:
        sh_type = str(sh.shape_type)
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            s_info["images"] += 1
        elif sh.has_table:
            s_info["tables"] += 1
        elif sh.has_chart:
            s_info["charts"] += 1
        
        fill_info = ""
        try:
            if sh.fill and sh.fill.type is not None:
                fill_info = str(sh.fill.type)
                if hasattr(sh.fill, "fore_color") and sh.fill.fore_color and sh.fill.fore_color.type is not None:
                    try:
                        fill_info += f":{sh.fill.fore_color.rgb}"
                    except Exception:
                        pass
        except Exception:
            pass

        text_preview = ""
        fonts = set()
        colors = set()
        sizes = set()
        if sh.has_text_frame:
            text_preview = sh.text_frame.text.replace("\n", " | ")[:200]
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if r.font.name: fonts.add(r.font.name)
                    if r.font.size: sizes.add(round(r.font.size.pt, 1))
                    if r.font.color and r.font.color.type is not None:
                        try: colors.add(str(r.font.color.rgb))
                        except Exception: pass
        elif sh.has_table:
            rows = []
            for row in sh.table.rows:
                rows.append([c.text.strip().replace("\n", " ") for c in row.cells])
            text_preview = f"TABLE({len(rows)}x{len(rows[0]) if rows else 0}): " + str(rows)[:300]

        s_info["shapes"].append({
            "name": sh.name,
            "type": sh_type,
            "pos": [round(sh.left.inches, 2), round(sh.top.inches, 2), round(sh.width.inches, 2), round(sh.height.inches, 2)],
            "fill": fill_info,
            "fonts": list(fonts),
            "sizes": list(sizes),
            "colors": list(colors),
            "text": text_preview
        })
    summary.append(s_info)

with open("inspect_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

for s in summary:
    print(f"\n=== Slide {s['slide']} (layout={s['layout']}, shapes={s['shapes_count']}, imgs={s['images']}, tbls={s['tables']}, bg={s['bg_fill']}) ===")
    for sh in s["shapes"]:
        if sh["text"] or "PICTURE" in sh["type"] or sh["fill"]:
            print(f"  - [{sh['type']}] {sh['name']} pos={sh['pos']} fill={sh['fill']} fonts={sh['fonts']} sizes={sh['sizes']} colors={sh['colors']}")
            if sh["text"]:
                print(f"      text: {sh['text']}")
    if s["notes"]:
        print(f"  NOTES ({len(s['notes'])} chars): {s['notes'][:150]}...")
