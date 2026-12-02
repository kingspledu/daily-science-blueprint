# AI MASTER REFERENCE — Evan-Moor Daily Science Series (Grades 1–3)

> **Purpose**: This master specification enables any AI system to reproduce an exact edition-equivalent *Daily Science* workbook (Grade 1 Teacher's Edition or Grades 2–3 Student Practice Book) **without ever viewing the original PDFs**.

---

## 1. Series Overview (3 Books · 488 Pages Total)

| Book ID | Title | EMC Code | Edition Type | Pages | Trim Size (mm) | Big Ideas |
|---|---|---|---|---:|---|---:|
| `BOOK_001` | **Daily Science, Grade 1** | EMC 5011 | Teacher's Edition (Reproducible) | 196 | 209.8 × 275.7 | 6 Big Ideas (30 Weeks) |
| `BOOK_002` | **Daily Science, Grade 2** | EMC 6872 | Student Practice Book | 146 | 209.9 × 297.0 | 6 Big Ideas (30 Weeks) |
| `BOOK_003` | **Daily Science, Grade 3** | EMC 6873 | Student Practice Book | 146 | 209.9 × 297.0 | 6 Big Ideas (30 Weeks) |

---

## 2. Core Principle: Fixed vs. Variable Elements

To guarantee **identical edition fidelity**, AI MUST strictly separate fixed structural/visual elements from variable pedagogical content:

### Fixed Elements (NEVER Modify)
- **Total page count & exact page order** (196 pp. for Grade 1 TE; 146 pp. for Grades 2–3 SPB)
- **Trim size, margins, and 2-column asymmetric grid** (72% main inquiry column + 23% right sidebar with vertical dotted divider)
- **Lightbulb `Big Idea N` badge** with `Daily Science` arc and `WEEK N` pill
- **Circular `Day 1–5` / `Unit Review` badge** overlapping the rounded-rectangle `Weekly Question` / `Unit Review` banner
- **Component count & slot structure per page type** (e.g., Reading Intro + Vocabulary Sidebar + 2–4 numbered activities; Week 5 = Comprehension, Vocabulary, Visual Literacy, Hands-on Activity)
- **Monochrome reproducible print palette** (interior pages are pure black `#111111` + 4 grayscale tint stops `#4A4A4A`, `#8C8C8C`, `#D9D9D9`, `#EFEFEF` on `#FFFFFF` so teachers can photocopy cleanly; full-color purple `#6A1B78` / `#A31999` reserved strictly for Cover)
- **Running footer format**: Page number + `Big Idea N • Week M` (Grade 1 TE) or page number (Grades 2–3 SPB) + `Daily Science • EMC XXXX • © Evan-Moor Corp.`

### Variable Elements (Replace for New Editions)
- **Big Idea statements** (6 overarching scientific concepts per grade)
- **Weekly Questions** (24 inquiry questions per grade, 4 per Big Idea)
- **Science vocabulary sets** (1–2 terms per Day 1–4 with child-friendly definitions)
- **Daily science reading passages** (grade-calibrated length & sentence complexity)
- **Activity prompts, diagrams, line-art illustrations, multiple-choice options, cloze word banks, and hands-on lab procedures**
- **Teacher Background essays & Day One–Five scripts** (Grade 1 TE)
- **Answer Key entries** (Grade 1 TE)

---

## 3. Data Hierarchy (8 Layers)

1. **Book Layer**: `data/original/book_metadata.json`, `data/architecture/book_architecture.json`
2. **Unit Layer (Big Idea)**: `data/original/units/unit_001.json` … `unit_006.json`
3. **Page Layer**: `data/original/pages/page_001.json` … `page_NNN.json`
4. **Section Layer**: Header (`Name` + Day/Question Banner), Right Sidebar (`Big Idea` Lightbulb + `Vocabulary`), Main Activity Canvas, Footer
5. **Component Layer**: `data/components/components.json` (14 canonical Daily Science components)
6. **Text Layer**: `data/original/original_textbook_master.json`, `data/original/text_index.json`
7. **Style Layer**: `data/design/design_tokens.json`, `typography.json`, `colors.json`, `grid_system.json`, `styles.json`
8. **Asset Layer**: `assets/original_pages/page_NNN.jpg` + `image_regions` coordinates

---

## 4. Mandatory AI Generation Workflow

1. Select target `book_id` (`BOOK_001`, `BOOK_002`, or `BOOK_003`) from `books/catalog.json`.
2. Load `book_architecture.json` and `page_templates.json` to lock page count, unit boundaries, and `layout_id` per page.
3. Load `learning_structure.json`, `vocabulary_rules.json`, `sentence_rules.json`, and `exercise_patterns.json` to calibrate grade-level readability.
4. Generate new content strictly inside the mutable `slots` of each page's `layout_id` (see `CONTENT_GENERATION.md`).
5. Pass the generated payload through `BlueprintValidator` (see `VALIDATION_RULES.md`) before rendering via `BlueprintRenderer` (`templates/styles/edition.css`).
6. If any slot overflows its fixed box height or word-count cap, **rewrite the text to fit**—NEVER expand margins, shrink fonts below spec, or add/remove pages.
