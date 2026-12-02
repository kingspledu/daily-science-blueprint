import os
import json

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\daily-science-blueprint"


def main():
    cat = json.load(open(os.path.join(ROOT, "books", "catalog.json"), encoding="utf-8"))
    errors = []

    for bk in cat["books"]:
        base = os.path.join(ROOT, bk["base_path"]) if bk["base_path"] else ROOT
        master = json.load(open(os.path.join(base, "data", "original", "original_textbook_master.json"), encoding="utf-8"))
        meta = json.load(open(os.path.join(base, "data", "original", "book_metadata.json"), encoding="utf-8"))
        tidx = json.load(open(os.path.join(base, "data", "original", "text_index.json"), encoding="utf-8"))
        repro = json.load(open(os.path.join(base, "data", "reproduction", "sample_new_unit1.json"), encoding="utf-8"))

        if len(master["pages"]) != bk["total_pages"]:
            errors.append(f"{bk['id']}: master page count mismatch")
        if len(tidx["pages"]) != bk["total_pages"]:
            errors.append(f"{bk['id']}: text_index page count mismatch")

        for pno in range(1, bk["total_pages"] + 1):
            pjson = os.path.join(base, "data", "original", "pages", f"page_{pno:03d}.json")
            pimg = os.path.join(base, "assets", "original_pages", f"page_{pno:03d}.jpg")
            if not os.path.exists(pjson):
                errors.append(f"{bk['id']}: missing {pjson}")
            if not os.path.exists(pimg):
                errors.append(f"{bk['id']}: missing {pimg}")

        if not repro.get("units") or not repro["units"][0].get("pages"):
            errors.append(f"{bk['id']}: invalid sample_new_unit1.json")
        print(f"[OK] {bk['title']} ({bk['emc_code']}): {meta['total_pages']} pp., {meta['total_text_blocks']} blocks, {len(repro['units'][0]['pages'])} repro pages")

    for s in ["original_textbook.schema.json", "page.schema.json", "component.schema.json", "content.schema.json"]:
        json.load(open(os.path.join(ROOT, "data", "schemas", s), encoding="utf-8"))
    for doc in ["AI_MASTER_REFERENCE.md", "BOOK_ARCHITECTURE.md", "PAGE_SPECIFICATIONS.md", "DESIGN_GUIDELINES.md", "CONTENT_GENERATION.md", "VALIDATION_RULES.md"]:
        if not os.path.exists(os.path.join(ROOT, "ai-reference", doc)):
            errors.append(f"Missing ai-reference/{doc}")

    print(f"Total validation errors: {len(errors)}")
    for e in errors[:20]:
        print("  ERR:", e)


if __name__ == "__main__":
    main()
