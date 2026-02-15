#!/usr/bin/env python3
"""
Build cards.json from printable-cards-en.html (categories, card order, titles)
and match with PowerPoint (detailed descriptions when available).
"""
import os
import re
import json
import zipfile
PRINTABLE = "printable-cards-en.html"
PPTX = "INTEROPERABLE DIGITAL HEALTH ROADMAP - COMPONENTS.pptx"
SLIDES_DIR = "pptx_extract/ppt/slides"
OUT = "cards.json"


def parse_printable_cards(html):
    """Extract cards from printable-cards-en.html (title, category, content)."""
    titles = re.findall(r'<div class="card-title">([^<]+)</div>', html)
    badges = re.findall(r'<div class="category-badge">([^<]+)</div>', html)
    functions = re.findall(r'<div class="function">\s*<strong>Function:</strong>\s*([^<]+)</div>', html)
    usecases = re.findall(r'<div class="use-case">\s*<strong>(?:Use Case|Examples):</strong>\s*([^<]*)</div>', html)
    standards = re.findall(r'<div class="standards">\s*<strong>Standards:</strong>\s*([^<]*)</div>', html)
    notes = re.findall(r'<div class="note">\s*([^<]*)\s*</div>', html)
    cards = []
    for i, (t, b) in enumerate(zip(titles, badges)):
        card = {"title": t.strip(), "category": b.strip()}
        if i < len(functions):
            card["function"] = functions[i].strip()
        if i < len(usecases):
            card["usecase"] = usecases[i].strip()
        if i < len(standards):
            card["standards"] = standards[i].strip()
        if i < len(notes):
            card["note"] = notes[i].strip()
        cards.append(card)
    return cards


def extract_slide(path):
    """Extract title and body from slide XML."""
    title, body = "", ""
    try:
        with open(path, "r", encoding="utf-8") as f:
            xml = f.read()
    except Exception:
        return title, body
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
        body_parts = re.findall(r"<a:t>([^<]*)</a:t>", body_match.group(1))
        body = " ".join(t.strip() for t in body_parts if t.strip())
    if not title and not body:
        texts = re.findall(r"<a:t>([^<]+)</a:t>", xml)
        if texts:
            title = texts[0].strip()
            body = " ".join(t.strip() for t in texts[1:] if t.strip())
    return title, body


def normalize(s):
    """Normalize for matching (uppercase, remove parentheticals)."""
    s = re.sub(r"\s*\([^)]*\)\s*", " ", s).strip()
    s = re.sub(r"\s+", " ", s).upper()
    return s


def build_ppt_slides():
    """Extract all slides from PPT."""
    if not os.path.exists(SLIDES_DIR):
        with zipfile.ZipFile(PPTX, "r") as z:
            z.extractall("pptx_extract")
    slides = []
    for i in range(1, 64):
        path = os.path.join(SLIDES_DIR, f"slide{i}.xml")
        if os.path.exists(path):
            title, body = extract_slide(path)
            slides.append({"num": i, "title": title, "description": body, "norm": normalize(title)})
    return slides


# Manual mappings: printable card title → PPT slide title (for ambiguous matches)
CARD_TO_PPT = {
    "PRACTITIONER IDENTITY": "Provider Directory",
    "ORGANIZATION IDENTITY": "Provider Directory",
    "DEVICE IDENTITY": "Device Directory",
    "PATIENT IDENTITY": "Patient Identity",
    "FHIR GATEWAY": "API Gateway",  # PPT has API Gateway; FHIR Gateway is different - check
    "FHIR TERMINOLOGY SERVER": "Terminology Access",
    "FHIR MAPPING SERVICE": "Artifact Transformation Engine",
    "FHIR BULK DATA ACCESS": "FHIR Bulk Export",
    "FHIR SUBSCRIPTION SERVICE": "Subscription Services",
    "FHIR OPERATIONS": "FHIR RESTful API",
    "FHIR BULK IMPORT": "FHIR Bulk Import Service",
    "FHIR RESTFUL API": "FHIR RESTful API",
    "IPS GENERATOR": "IPS Generator",
    "SMART-ON-FHIR APPS": "SMART-on-FHIR Apps",
    "DE-IDENTIFICATION": "De-Identification Services",
    "FHIR BULK EXPORT": "FHIR Bulk Export",
    "FHIR-TO-OMOP": "FHIR-to-OMOP Transformer",
    "SQL-ON-FHIR": "SQL-on-FHIR Engine",
    "FHIR-TO-PARQUET": "FHIR-to-Parquet",
    "RESOURCE VALIDATION": "Resource Validation",
    "PROFILE VALIDATION": "Resource Validation",
    "TERMINOLOGY VALIDATION": "Terminology Access",
    "TERMINOLOGY ACCESS": "Terminology Access",
    "DATA QUALITY VERIFICATION": "Resource Validation",
}


def find_matching_slide(card_title, slides):
    """Find best-matching PPT slide for a card title."""
    cn = normalize(card_title)
    if cn in CARD_TO_PPT:
        target = normalize(CARD_TO_PPT[cn])
        for s in slides:
            if target in s["norm"] or s["norm"] in target:
                return s
    best, best_score = None, 0
    for s in slides:
        if cn in s["norm"] or s["norm"] in cn:
            score = min(len(cn), len(s["norm"]))
            if score > best_score:
                best, best_score = s, score
    if best:
        return best
    for s in slides:
        overlap = set(cn.split()) & set(s["norm"].split())
        if len(overlap) >= 2 or (len(overlap) == 1 and len(cn.split()) <= 2):
            score = len(overlap) * 10 - abs(len(cn) - len(s["norm"]))
            if score > best_score:
                best, best_score = s, score
    return best


def main():
    # Parse printable cards
    with open(PRINTABLE, "r", encoding="utf-8") as f:
        html = f.read()
    cards_from_html = parse_printable_cards(html)

    slides = build_ppt_slides()

    result = []
    for i, card in enumerate(cards_from_html):
        card_id = i + 1
        title = card.get("title", f"Card {card_id}")
        category = card.get("category", "OTHER")
        slide = find_matching_slide(title, slides)
        if slide and slide.get("description"):
            desc = slide["description"]
        else:
            parts = []
            if card.get("function"):
                parts.append(f"Function: {card['function']}")
            if card.get("usecase"):
                parts.append(f"Use Case: {card['usecase']}")
            if card.get("standards"):
                parts.append(f"Standards: {card['standards']}")
            if card.get("note"):
                parts.append(card["note"])
            desc = " ".join(parts)
        result.append({
            "id": card_id,
            "title": title,
            "category": category,
            "description": desc
        })

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    matched = sum(1 for c in result if find_matching_slide(c["title"], slides))
    cats = {c["category"] for c in result}
    print(f"Wrote {OUT}: {len(result)} cards, {len(cats)} categories, {matched} matched to PPT")


if __name__ == "__main__":
    main()
