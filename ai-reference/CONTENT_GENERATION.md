# CONTENT GENERATION RULES — Fixed vs. Variable Slot Guide

## 1. Grade-Level Readability Calibration

When generating new *Daily Science* content for a target grade, AI MUST adhere to these quantitative ceilings:

| Metric | Grade 1 (`BOOK_001`) | Grade 2 (`BOOK_002`) | Grade 3 (`BOOK_003`) |
|---|---|---|---|
| **Daily Intro Length** | 2–3 sentences (18–35 words) | 3–5 sentences (35–65 words) | 1–2 paragraphs (65–110 words) |
| **Max Words / Sentence** | 8–12 words | 10–15 words | 12–18 words |
| **Vocab Terms / Day (Days 1–4)** | 1 term (rarely 2) | 1–2 terms | 1–2 terms |
| **Vocab Definition Length** | 3–8 simple words | 5–12 words | 6–15 words |
| **Activity Labeling** | `1.`, `2.`, `3.`, `4.` (flat) | `A.`, `B.` with `1.`, `2.`, `3.` sub-items | `A.`, `B.`, `C.` with numbered items |
| **Response Modes** | Circle, X-out, color, match, bubble A/B/C, word box | Fill-in-blank, circle/color, diagram label, short write | Constructed response, True/False, diagram analysis, compare |

---

## 2. Slot Rules by Page Template

### `TPL_STUDENT_DAY_1_4` (Daily Lesson Page)
- **Fixed**: `Name` line, circular `Day N` badge, `Weekly Question` eyebrow, `Big Idea N` lightbulb + `WEEK M` pill, dotted sidebar divider, `Vocabulary` header, footer structure.
- **Mutable Slots**:
  - `weekly_question`: Interrogative sentence (5–10 words), identical across Days 1–5 of the same week.
  - `vocabulary_items`: 1–2 objects `{ term, definition }` where every `term` appears **bolded** in `science_intro`.
  - `science_intro`: Grade-calibrated factual paragraph explaining the day's sub-concept.
  - `illustration_prompt`: Black-and-white line-art diagram or labeled figure matching the passage.
  - `activities`: 2–4 structured activity blocks matching grade response modes.

### `TPL_STUDENT_DAY_5` (Weekly Review Page)
- **Fixed**: `Day 5` circular badge, NO Vocabulary sidebar, dotted-border Word Bank pill on final cloze activity.
- **Mutable Slots**:
  - `visual_review_activity`: Compare/label/color two or more line-art items.
  - `boolean_check_items`: Exactly 3–4 `yes / no` (G1) or `true / false` (G2–G3) statements.
  - `word_bank`: Exactly 3–5 terms strictly drawn from that week's Days 1–4 vocabulary.
  - `cloze_sentences`: Exact 1-to-1 match with `word_bank` count.

### `TPL_HANDS_ON_ACTIVITY` (Week 5 Hands-on Lab)
- **Fixed**: `Unit Review` badge + `Hands-on Activity` eyebrow + `WEEK 5` lightbulb + 2-column `What You Need` | numbered steps + rounded `What Did You Discover?` box + `Talk` pill.
- **Mutable Slots**:
  - `activity_title`: Action-oriented 3–5 word title (e.g., *"Watch a Plant Drink!"*).
  - `materials`: 4–6 safe, everyday classroom/household items.
  - `steps`: Exactly 4–5 numbered steps (<= 16 words each).
  - `discovery_prompt`: Drawing/coloring/recording prompt inside `What Did You Discover?`.
  - `talk_prompt`: 1-sentence partner discussion prompt inside the `Talk` block.
