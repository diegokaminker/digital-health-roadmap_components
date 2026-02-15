#!/usr/bin/env python3
"""Extract category from bottom-right of each card image via OCR."""
import os
import json
from PIL import Image
import pytesseract

CARDS_DIR = "card-jpgs"
CARDS_JSON = "cards.json"
# Crop region: bottom-right corner where category tag is (e.g. STORE, INFRA, REGISTRY)
CROP_RATIO_W = 0.40
CROP_RATIO_H = 0.22


def extract_category(img_path):
    """OCR the bottom-right corner of the card image for category label."""
    try:
        img = Image.open(img_path).convert("RGB")
        w, h = img.size
        left = int(w * (1 - CROP_RATIO_W))
        top = int(h * (1 - CROP_RATIO_H))
        crop = img.crop((left, top, w, h))
        text = pytesseract.image_to_string(crop, config="--psm 7 --oem 3").strip().upper()
        words = [w for w in text.replace("\n", " ").split() if len(w) >= 2 and w.isalpha()]
        if words:
            return words[-1]
        return ""
    except Exception:
        return ""


def main():
    if not os.path.exists(CARDS_JSON):
        print("Run extract_from_pptx.py first to create cards.json")
        return

    with open(CARDS_JSON, "r", encoding="utf-8") as f:
        cards = json.load(f)

    for card in cards:
        path = os.path.join(CARDS_DIR, f"{card['id']:03d}.jpg")
        if os.path.exists(path):
            cat = extract_category(path)
            card["category"] = cat if cat else card.get("category", f"Card {card['id']}")
        else:
            card["category"] = card.get("category", f"Card {card['id']}")

    with open(CARDS_JSON, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=2)

    cats = {c["category"] for c in cards if c.get("category")}
    print(f"Updated {CARDS_JSON} with categories from card images: {len(cats)} unique")


if __name__ == "__main__":
    main()
