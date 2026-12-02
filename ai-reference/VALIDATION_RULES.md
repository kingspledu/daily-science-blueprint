# VALIDATION RULES — 5-Gate Edition Fidelity Verification

Every extracted dataset and every AI-generated reproduction payload MUST pass all 5 validation gates in `engine/validator.js`:

## Gate 1: Structure Validation
- Exact total page count matches source book (`196` for Grade 1 TE; `146` for Grades 2–3 SPB).
- Exact 6 Big Ideas mapped in ascending order (`UNIT_001` through `UNIT_006`).
- Every Big Idea contains Weeks 1–4 (Days 1–5) + Week 5 (Comprehension, Vocabulary, Visual Literacy, Hands-on Activity).
- Every page references a valid canonical `layout_id` from `page_templates.json`.

## Gate 2: Design & Geometry Validation
- Page trim dimensions match target book (`209.8 × 275.7 mm` or `209.9 × 297.0 mm`, tolerance `±1.0 mm`).
- All text block bounding boxes stay inside printable safe margins (`x >= 10 mm`, `x + w <= width_mm - 8 mm`).
- Monochrome reproducible print rule enforced on all interior pages (`is_color_page === false` for `page_number >= 2 && page_number < total_pages`).

## Gate 3: Content Slot Validation
- `TPL_STUDENT_DAY_1_4`: Must contain 1–2 vocabulary items, and every vocabulary term MUST appear in `science_intro`.
- `TPL_STUDENT_DAY_5`: `word_bank.length` MUST equal `cloze_sentences.length`; `vocabulary_items` MUST be empty (review day).
- `TPL_HANDS_ON_ACTIVITY`: Must have 3–7 materials, 3–6 numbered steps, a `discovery_prompt`, and a `talk_prompt`.
- `TPL_UNIT_REVIEW_ASSESSMENT`: Must have 3–6 numbered/lettered assessment items.

## Gate 4: JSON Schema Validation
- `original_textbook_master.json` validates against `data/schemas/original_textbook.schema.json`.
- Every `page_NNN.json` validates against `data/schemas/page.schema.json` (`page_id` matches `^PAGE_\d{3}$`, `reading_order` references valid `block_id`s).
- Every reproduction payload validates against `data/schemas/content.schema.json`.

## Gate 5: Visual & Overflow Validation
- Zero text overflow beyond fixed slot height in `BlueprintRenderer` (`templates/styles/edition.css`).
- Side-by-side comparison in **11. Live Preview** confirms visual alignment of Day badge, Weekly Question banner, Right Lightbulb sidebar, and Activity canvas against the original scanned page image.
