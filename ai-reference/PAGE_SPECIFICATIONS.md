# PAGE SPECIFICATIONS — Canonical Page Templates

Every page in the *Daily Science* series maps to one of **10 canonical `layout_id` templates**:

| Layout ID | Page Type | Used In | Primary Regions & Coordinates (mm, 210 × 276–297) |
|---|---|---|---|
| `TPL_COVER` | `cover` | G1, G2, G3 (p. 1) | Full-bleed purple header bar, `Daily Science` logo, Grade badge, M-T-W-T-F vertical day tiles on right (`x: 162–198 mm`). |
| `TPL_FRONT_MATTER` | `front_matter` | G1 (pp. 2–7), G2–G3 (p. 2) | Title/copyright box, TOC table of 6 Big Ideas, teacher orientation notes. |
| `TPL_BIG_IDEA_OPENER` | `big_idea_opener` | G1 TE (6 pp.) | Top-left Lightbulb `Big Idea N` (`x: 14–86, y: 12–88`), Top-right Big Idea Statement + Key Concept + National Standard (`x: 96–196`), Dotted divider (`y: 92`), Left Overview + 4 arrow bullets (`x: 14–86`), Right `Teacher Background` pill + 2 paragraphs (`x: 90–196`). |
| `TPL_UNIT_OVERVIEW` | `unit_overview` | G1 TE (6 pp.) | Left summary column + 5-week pacing table mapping Weeks 1–5 questions, concepts, and page numbers. |
| `TPL_WEEKLY_TEACHER_PLAN` | `weekly_teacher_plan` | G1 TE (24 pp.) | Left gray sidebar (`x: 0–52`) with Lightbulb + Big Idea + Day One–Five Vocabulary/Materials; Right column (`x: 58–196`) with `Week N`, Weekly Question, background paragraph, and Day One–Five scripts separated by 0.5pt rules. |
| `TPL_STUDENT_DAY_1_4` | `student_daily_lesson` | G1, G2, G3 (96 pp./book) | Top-left `Name` line (`y: 15`), circular `Day N` badge (`x: 14, y: 24, d: 24mm`) overlapping rounded `Weekly Question` banner (`x: 32–134`), Right gray sidebar (`x: 156–204`) with Lightbulb + `WEEK N` pill + dotted vertical divider (`x: 154`) + `Vocabulary` block, Main canvas (`x: 14–148`) with Science Intro paragraph + 2–4 numbered/lettered activities. |
| `TPL_STUDENT_DAY_5` | `student_weekly_review` | G1, G2, G3 (24 pp./book) | Same top header with `Day 5` badge + Right Lightbulb (`WEEK N`), NO Vocabulary list; Full-width review canvas (`x: 14–196` below sidebar) with visual comparison, Yes/No or True/False, and dotted-border Word Bank cloze. |
| `TPL_UNIT_REVIEW_ASSESSMENT` | `unit_review_assessment` | G1, G2, G3 (18 pp./book) | Circular `Unit Review` badge overlapping banner (`Comprehension` / `Vocabulary` / `Visual Literacy` + topic title), Right Lightbulb (`WEEK 5`), structured assessment items. |
| `TPL_HANDS_ON_ACTIVITY` | `unit_review_hands_on` | G1, G2, G3 (6 pp./book) | `Unit Review · Hands-on Activity` banner, intro sentence, 2-column split (`What You Need` bullet list `x: 14–68` | vertical rule | numbered steps `x: 74–196`), bottom rounded `What Did You Discover?` observation box (`y: 148–258`) with `Talk` speech pill and recording space/illustration. |
| `TPL_ANSWER_KEY` | `answer_key` | G1 TE (pp. 188–196) | Multi-column reduced answer key grid organized by Big Idea, Week, and Day. |

---

## Coordinate System & Reading Order Rules

- All coordinates in `page_NNN.json` are stored in **millimeters (`unit: "mm"`)** relative to the top-left page origin `(0, 0)`.
- `reading_order` strictly follows student eye flow:
  1. `student_name_line` → `day_badge` → `weekly_question_banner`
  2. `sidebar_big_idea` → `vocabulary_box` (on Days 1–4)
  3. `science_intro_passage`
  4. `activity_1` → `activity_2` → `activity_3` (→ `activity_4`)
  5. `page_footer`
