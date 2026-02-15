#!/usr/bin/env python3
"""Extract card titles and descriptions from PowerPoint.
Card N uses content from Slide (N+3): slides 4-63 → cards 1-60. Cards 61-74 have no PPT match.
Category labels match the card bottom-right (STORE, INFRA, REGISTRY, etc.) from PPT structure."""
import os
import re
import json
import zipfile

PPTX = "INTEROPERABLE DIGITAL HEALTH ROADMAP - COMPONENTS.pptx"
OUT = "cards.json"
SLIDES_DIR = "pptx_extract/ppt/slides"


def extract_slide(path):
    """Extract title and body from slide XML. Title from p:ph type=\"title\", body from type=\"body\"."""
    title, body = "", ""
    try:
        with open(path, "r", encoding="utf-8") as f:
            xml = f.read()
    except Exception as e:
        return title, body

    # Split by shape boundaries: each <p:sp> contains nvPr (placeholder) and txBody
    # Match placeholder type then capture text until next </p:sp> or </p:txBody>
    texts = re.findall(r"<a:t>([^<]*)</a:t>", xml)
    if not texts:
        return title, body

    # Find title: first occurrence after <p:ph type="title" or type="ctrTitle"
    # Find body: first occurrence after <p:ph type="body" or idx="1" type="body"
    title_match = re.search(
        r'<p:ph[^>]*type="(?:title|ctrTitle)"[^>]*/>.*?<p:txBody>.*?<a:t>([^<]+)</a:t>',
        xml, re.DOTALL
    )
    body_match = re.search(
        r'<p:ph[^>]*type="body"[^>]*/>.*?<p:txBody>(.*?)</p:txBody>',
        xml, re.DOTALL
    )

    if title_match:
        title = title_match.group(1).strip()
    if body_match:
        body_txt = body_match.group(1)
        body_parts = re.findall(r"<a:t>([^<]*)</a:t>", body_txt)
        body = " ".join(t.strip() for t in body_parts if t.strip())

    # Fallback: use first text as title, rest as body
    if not title and not body and texts:
        title = texts[0].strip()
        body = " ".join(t.strip() for t in texts[1:] if t.strip())
    elif not title and texts:
        title = texts[0].strip()
    elif not body and len(texts) > 1:
        body = " ".join(t.strip() for t in texts[1:] if t.strip())

    return title, body


# PPT category headers (slide title) → card category label (bottom-right)
CATEGORY_MAP = {
    "Clinical Data Stores": "STORE",
    "Infrastructure": "INFRA",
    "Registries": "REGISTRY",
    "Integration": "INTEGRATION",
    "Secondary Use": "SECONDARY USE",
    "Validation": "VALIDATION",
    "Artificial Intelligence": "AI",
    "Notification Services": "NOTIFICATION",
    "Diagram": "DIAGRAM",
    "Methodology": "INTRO",
    "Fractal": "INTRO",
    "Component Categories": "INTRO",
}


def get_category_for_slide(title):
    """Map slide title to card category label (as shown in bottom-right)."""
    for key, cat in CATEGORY_MAP.items():
        if key in title:
            return cat
    return ""


def main():
    if not os.path.exists(SLIDES_DIR):
        with zipfile.ZipFile(PPTX, "r") as z:
            z.extractall("pptx_extract")

    cards = []
    current_category = "OTHER"
    for card_id in range(1, 75):
        slide_num = card_id + 3  # card 1 = slide 4, ..., card 60 = slide 63
        path = os.path.join(SLIDES_DIR, f"slide{slide_num}.xml")
        if os.path.exists(path):
            title, body = extract_slide(path)
            cat = get_category_for_slide(title)
            if cat:
                current_category = cat
            cards.append({
                "id": card_id,
                "title": title or f"Card {card_id}",
                "description": body,
                "category": current_category
            })
        else:
            cards.append({
                "id": card_id,
                "title": f"Card {card_id}",
                "description": "",
                "category": "OTHER"
            })

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=2)

    matched = sum(1 for c in cards if c["description"] or (c["title"] and not c["title"].startswith("Card ")))
    print(f"Wrote {OUT}: {len(cards)} cards, {matched} with PPT content")


if __name__ == "__main__":
    main()
