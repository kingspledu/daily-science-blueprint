# DESIGN GUIDELINES — Evan-Moor Daily Science Edition Tokens

## 1. Print Reproduction Philosophy

*Daily Science* interior pages are engineered specifically for **high-contrast black-and-white classroom photocopying**:
- **Zero interior color**: All interior text, rules, badges, and illustrations use pure black (`#111111`) and calibrated neutral grayscale stops.
- **Line-art illustrations**: Clean 1.0–1.5 pt black ink outlines on pure white (`#FFFFFF`) so students can color, circle, or label diagrams directly.
- **Cover accent palette**: Rich educational purple (`#6A1B78` for Grade 1 TE; `#A31999` magenta-purple for Grades 2–3 SPB) paired with bright M-T-W-T-F day tiles (`#76B82A`, `#E84E0F`, `#7D3B8E`, `#008B9A`, `#F6A800`).

---

## 2. Color Tokens

| Token | Hex | Usage |
|---|---|---|
| `--ds-ink-primary` | `#1A1A1A` | Body copy, headings, activity prompts, answer lines |
| `--ds-ink-secondary` | `#4A4A4A` | Eyebrows (`Weekly Question`, `Big Idea`), footer metadata |
| `--ds-gray-badge` | `#C8C8C8` | Circular `Day 1–5` and `Unit Review` badge fill |
| `--ds-gray-sidebar` | `#E6E6E6` | Top-right `Big Idea` lightbulb header panel & Teacher Plan left rail |
| `--ds-gray-border` | `#9E9E9E` | Rounded-rect `Weekly Question` banner border (1.5pt), dotted dividers |
| `--ds-paper` | `#FFFFFF` | Page background, `WEEK N` pill fill, line-art canvas |
| `--ds-cover-g1` | `#6A1B78` | Grade 1 cover & UI accent |
| `--ds-cover-g2` | `#9C1F8B` | Grade 2 cover & UI accent |
| `--ds-cover-g3` | `#7A2E8E` | Grade 3 cover & UI accent |

---

## 3. Typography System

| Style ID | Role | Font Family | Size | Weight | Leading |
|---|---|---|---|---|---|
| `STYLE_QUESTION_TITLE` | Weekly Question / Unit Review title | Rounded Geometric Sans (Nunito / Futura / Century Gothic) | 18–20 pt | 800 (ExtraBold) | 1.15 |
| `STYLE_EYEBROW` | `Weekly Question`, `Comprehension`, `Hands-on Activity` | Italic Serif / SemiBold Sans | 10.5 pt | 700 Italic | 1.2 |
| `STYLE_DAY_BADGE` | Circular `Day 1–5` / `Unit Review` | Bold Display Sans | 13 pt | 800 | 1.05 |
| `STYLE_SCIENCE_INTRO` | Daily concept reading passage | Primary Elementary Sans (Century Gothic / Quicksand / Inter) | 13.5 pt (G1), 12 pt (G2), 11.5 pt (G3) | 400 (bold vocab 700) | 1.45 |
| `STYLE_ACTIVITY_PROMPT` | Numbered/lettered directions (`1.`, `A.`) | Elementary Sans | 11.5–12.5 pt | 700 | 1.35 |
| `STYLE_ACTIVITY_ITEM` | Questions, choices, cloze sentences | Elementary Sans | 11–12.5 pt | 400 | 1.45 |
| `STYLE_VOCAB_HEAD` | `Vocabulary` sidebar heading | Bold Sans | 11 pt | 800 | 1.2 |
| `STYLE_VOCAB_TERM` | Bold vocabulary word + italic definition | Sans (Term 700, Def 400 Italic) | 9.5–10 pt | 700 / 400i | 1.3 |
| `STYLE_TEACHER_BODY` | Teacher Background & Day One–Five scripts | Serif / Humanist Sans | 9.5–10 pt | 400 | 1.38 |
| `STYLE_FOOTER` | Page number & Evan-Moor copyright | Compact Sans | 8.5 pt | 400 / 700 | 1.0 |

---

## 4. Page Grid & Margins

- **Grade 1 TE**: `209.8 × 275.7 mm` (US Letter trimmed); margins: top `12 mm`, bottom `14 mm`, left `14 mm`, right `12 mm`.
- **Grades 2–3 SPB**: `209.9 × 297.0 mm` (A4 scan); margins: top `14 mm`, bottom `15 mm`, left `14 mm`, right `12 mm`.
- **Asymmetric 2-Column Student Grid**:
  - Left Main Column: `x = 14 mm` to `148 mm` (`width = 134 mm`, ~72% of printable width)
  - Dotted Vertical Divider: `x = 152 mm` (`1.2 pt dotted #777777`)
  - Right Sidebar: `x = 156 mm` to `200 mm` (`width = 44 mm`, ~23% of printable width)
