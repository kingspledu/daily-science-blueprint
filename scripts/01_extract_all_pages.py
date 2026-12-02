import os
import json
import time
import fitz
import cv2
import numpy as np

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\daily-science-blueprint"

BOOKS = [
    {
        "id": "grade-1",
        "book_id": "BOOK_001",
        "title": "Daily Science, Grade 1",
        "pdf_path": r"C:\Users\고보민\Downloads\Daily Science\Daily Science Grade 1 - Evan Moor 오후 11.28.44.pdf",
        "base_path": "",
    },
    {
        "id": "grade-2",
        "book_id": "BOOK_002",
        "title": "Daily Science, Grade 2",
        "pdf_path": r"C:\Users\고보민\Downloads\Daily Science\Daily Science Grade 2 - Evan Moor 오후 11.27.10.pdf",
        "base_path": "books/grade-2",
    },
    {
        "id": "grade-3",
        "book_id": "BOOK_003",
        "title": "Daily Science, Grade 3",
        "pdf_path": r"C:\Users\고보민\Downloads\Daily Science\Daily Science Grade 3 - Evan Moor 오후 11.33.50.pdf",
        "base_path": "books/grade-3",
    },
]

SHARED_DIRS = [
    "data/schemas",
    "ai-reference",
    "templates/pages",
    "templates/components",
    "templates/styles",
    "engine",
    "scripts",
    "books",
]

BOOK_SUBDIRS = [
    "data/original/pages",
    "data/original/units",
    "data/architecture",
    "data/design",
    "data/components",
    "data/learning",
    "data/reproduction",
    "assets/original_pages",
    "assets/images",
    "assets/illustrations",
]

for d in SHARED_DIRS:
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)


def detect_visual_features(img, pno, width_mm, height_mm):
    h, w, _ = img.shape
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    sat = hsv[:, :, 1]
    val = hsv[:, :, 2]

    # Colorfulness check (cover vs B&W workbook interior)
    color_ratio = float((sat > 35).mean())
    is_color_page = color_ratio > 0.08

    # Non-white ratio
    non_white_mask = (val < 235) | (sat > 25)
    non_white_ratio = float(non_white_mask.mean())
    is_full_bleed = non_white_ratio > 0.55

    # Check grayscale shaded header/box presence (Evan-Moor uses light gray headers & rounded boxes)
    shaded_mask = (gray > 140) & (gray < 235) & (sat < 30)
    shaded_ratio = float(shaded_mask.mean())

    # Detect illustration / shaded box / photo regions
    image_regions = []
    if is_full_bleed:
        image_regions.append({
            "region_id": f"IMG_{pno:03d}_01",
            "type": "full_bleed_cover" if is_color_page else "full_page_graphic",
            "x_mm": 0.0,
            "y_mm": 0.0,
            "width_mm": width_mm,
            "height_mm": height_mm,
            "coverage_ratio": round(non_white_ratio, 3),
        })
    else:
        # Combine colored regions + shaded gray regions (illustrations, callout boxes, banners)
        if is_color_page:
            mask = ((sat > 35) & (val < 245)).astype(np.uint8) * 255
        else:
            # Grayscale workbook: detect shaded boxes and dense line-art illustrations
            mask = ((gray > 100) & (gray < 228)).astype(np.uint8) * 255

        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (19, 19))
        closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        idx = 1
        for cnt in contours:
            x, y, cw, ch = cv2.boundingRect(cnt)
            area_ratio = (cw * ch) / (w * h)
            if cw > w * 0.10 and ch > h * 0.05 and area_ratio > 0.012 and area_ratio < 0.75:
                image_regions.append({
                    "region_id": f"IMG_{pno:03d}_{idx:02d}",
                    "type": "color_graphic" if is_color_page else "illustration_or_shaded_box",
                    "x_mm": round(x / w * width_mm, 2),
                    "y_mm": round(y / h * height_mm, 2),
                    "width_mm": round(cw / w * width_mm, 2),
                    "height_mm": round(ch / h * height_mm, 2),
                    "coverage_ratio": round(area_ratio, 3),
                })
                idx += 1
        image_regions.sort(key=lambda r: (r["y_mm"], r["x_mm"]))

    return {
        "pixel_width": w,
        "pixel_height": h,
        "is_color_page": is_color_page,
        "color_ratio": round(color_ratio, 4),
        "shaded_ratio": round(shaded_ratio, 4),
        "is_full_bleed": is_full_bleed,
        "non_white_ratio": round(non_white_ratio, 3),
        "image_regions": image_regions,
    }


def extract_book(book):
    base_dir = os.path.join(ROOT, book["base_path"]) if book["base_path"] else ROOT
    for d in BOOK_SUBDIRS:
        os.makedirs(os.path.join(base_dir, d), exist_ok=True)

    img_dir = os.path.join(base_dir, "assets", "original_pages")
    doc = fitz.open(book["pdf_path"])
    total_pages = len(doc)
    print(f"\n=== Extracting {book['title']} ({total_pages} pages) ===")
    t0 = time.time()
    visual_meta = []

    for i in range(total_pages):
        pno = i + 1
        page = doc[i]
        rect = page.rect
        width_mm = round(rect.width * 25.4 / 72.0, 2)
        height_mm = round(rect.height * 25.4 / 72.0, 2)

        out_jpg = os.path.join(img_dir, f"page_{pno:03d}.jpg")
        if not os.path.exists(out_jpg):
            pix = page.get_pixmap(dpi=150)
            pix.save(out_jpg, jpg_quality=85)

        img = cv2.imdecode(np.fromfile(out_jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
        vf = detect_visual_features(img, pno, width_mm, height_mm)

        visual_meta.append({
            "pdf_page": pno,
            "page_id": f"PAGE_{pno:03d}",
            "width_pt": round(rect.width, 2),
            "height_pt": round(rect.height, 2),
            "width_mm": width_mm,
            "height_mm": height_mm,
            "dpi": 150,
            "image_path": f"assets/original_pages/page_{pno:03d}.jpg",
            **vf,
        })

        if pno % 50 == 0 or pno == total_pages:
            print(f"  {book['id']}: {pno}/{total_pages} pages ({time.time() - t0:.1f}s)")

    doc.close()
    meta_out = os.path.join(ROOT, "scripts", f"visual_meta_{book['id']}.json")
    with open(meta_out, "w", encoding="utf-8") as f:
        json.dump(visual_meta, f, ensure_ascii=False, indent=2)
    color_pages = [p["pdf_page"] for p in visual_meta if p["is_color_page"]]
    print(f"  Saved {meta_out} | Color pages: {color_pages[:10]} (total {len(color_pages)})")


if __name__ == "__main__":
    t_all = time.time()
    for b in BOOKS:
        extract_book(b)
    print(f"\nAll 3 books extracted in {time.time() - t_all:.1f}s")
