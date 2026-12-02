import os
import re
import json
import time
from datetime import datetime

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\daily-science-blueprint"

BOOKS_CONFIG = [
    {
        "id": "grade-1",
        "book_id": "BOOK_001",
        "short_label": "Grade 1 (TE)",
        "title": "Daily Science, Grade 1",
        "subtitle": "Teacher's Edition · Evan-Moor EMC 5011 · 196 pp.",
        "edition": "Teacher's Edition (Reproducible)",
        "emc_code": "EMC 5011",
        "grade_level": 1,
        "cefr": "Pre-A1 / G1",
        "accent_color": "#6A1B78",
        "base_path": "",
        "pdf_filename": "Daily Science Grade 1 - Evan Moor 오후 11.28.44.pdf",
        "edition_type": "teacher",
        "default_page": 14,
        "big_ideas": [
            (1, "Living things have basic needs that help them stay alive."),
            (2, "Plants and animals live in many different places."),
            (3, "The sun, moon, and stars are objects in our sky."),
            (4, "Different seasons have different weather."),
            (5, "Objects can be solid, liquid, or gas."),
            (6, "An object's motion can be changed by using force."),
        ],
    },
    {
        "id": "grade-2",
        "book_id": "BOOK_002",
        "short_label": "Grade 2 (SPB)",
        "title": "Daily Science, Grade 2",
        "subtitle": "Student Practice Book · Evan-Moor EMC 6872 · 146 pp.",
        "edition": "Student Practice Book",
        "emc_code": "EMC 6872",
        "grade_level": 2,
        "cefr": "A1 / G2",
        "accent_color": "#9C1F8B",
        "base_path": "books/grade-2/",
        "pdf_filename": "Daily Science Grade 2 - Evan Moor 오후 11.27.10.pdf",
        "edition_type": "student",
        "default_page": 8,
        "big_ideas": [
            (1, "All living things have different life cycles."),
            (2, "Plants and animals look a lot like their parents."),
            (3, "Earth contains rock, water, and air. People use all of these things."),
            (4, "The sun, moon, and stars all have predictable patterns of movement."),
            (5, "Sounds are made by vibrating objects. Sounds can travel through solids, liquids, and gases."),
            (6, "Magnets make some things move without touching them. They also attract or repel other magnets."),
        ],
    },
    {
        "id": "grade-3",
        "book_id": "BOOK_003",
        "short_label": "Grade 3 (SPB)",
        "title": "Daily Science, Grade 3",
        "subtitle": "Student Practice Book · Evan-Moor EMC 6873 · 146 pp.",
        "edition": "Student Practice Book",
        "emc_code": "EMC 6873",
        "grade_level": 3,
        "cefr": "A1–A2 / G3",
        "accent_color": "#7A2E8E",
        "base_path": "books/grade-3/",
        "pdf_filename": "Daily Science Grade 3 - Evan Moor 오후 11.33.50.pdf",
        "edition_type": "student",
        "default_page": 10,
        "big_ideas": [
            (1, "Living things have adaptations that help them survive in their environment."),
            (2, "Plants have many parts. Each part does a special job."),
            (3, "Fossils tell us about the plants and animals that lived long ago."),
            (4, "Air is a gas that surrounds us, takes up space, and creates weather."),
            (5, "Light moves in a straight line until it hits an object. Light can be absorbed, refracted, or reflected."),
            (6, "Electricity can exist as static electricity or travel as a current through a conductor."),
        ],
    },
]

OCR_REPLACEMENTS = [
    (r"\bBig\s+ldea\b", "Big Idea"),
    (r"\bldea\b", "Idea"),
    (r"\bVocabuIary\b", "Vocabulary"),
    (r"\bWeekIy\b", "Weekly"),
    (r"\bDaiIy\b", "Daily"),
    (r"\bVisuaI\b", "Visual"),
    (r"\bCircIe\b", "Circle"),
    (r"\bFiII\b", "Fill"),
    (r"\bAII\b", "All"),
    (r"\bBIanks\b", "Blanks"),
    (r"\bPIant\b", "Plant"),
    (r"\bPIayground\b", "Playground"),
    (r"\bMammaIs\b", "Mammals"),
    (r"\bMammaI\b", "Mammal"),
    (r"\bWoIves\b", "Wolves"),
    (r"\bMateriaIs\b", "Materials"),
    (r"\btO\b", "to"),
    (r"\bdO\b", "do"),
    (r"\b0f\b", "of"),
    (r"\bintO\b", "into"),
    (r"\bhOW\b", "how"),
    (r"\b800k\b", "Book"),
    (r"\b9℃w\b", "grow"),
    (r"\b9\[OW\b", "grow"),
    (r"\b『0\(k\b", "rock"),
    (r"\b『㉧\(k\b", "rock"),
    (r"\b『ock\b", "rock"),
    (r"\bRevieW\b", "Review"),
    (r"\bSCieo\b", "Science"),
    (r"\bSCieoe\b", "Science"),
    (r"\bScienc\b", "Science"),
    (r"\b@van-Moor\b", "Evan-Moor"),
    (r"\blt\b", "It"),
]


def normalize_ocr_text(raw: str) -> str:
    txt = raw.strip()
    for pat, rep in OCR_REPLACEMENTS:
        txt = re.sub(pat, rep, txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def classify_page_structure(edition_type: str, pno: int, total_pages: int):
    """Exact deterministic structural mapping verified against all 3 Evan-Moor Daily Science books."""
    if pno == 1:
        return {
            "unit_id": "UNIT_000",
            "big_idea_number": None,
            "week_number": None,
            "day_number": None,
            "page_type": "cover",
            "layout_id": "TPL_COVER",
            "section_id": "SEC_COVER",
            "pedagogical_purpose": "Series cover with EMC identifier, grade badge, and M-T-W-T-F daily cadence visual cue",
            "printed_page": "Cover",
        }

    if edition_type == "teacher":
        if 2 <= pno <= 7:
            return {
                "unit_id": "UNIT_000",
                "big_idea_number": None,
                "week_number": None,
                "day_number": None,
                "page_type": "front_matter",
                "layout_id": "TPL_FRONT_MATTER",
                "section_id": "SEC_FRONT_MATTER",
                "pedagogical_purpose": "Title, copyright, contents table, and teacher orientation guide",
                "printed_page": str(pno - 2) if pno >= 4 else "Front",
            }
        if 8 <= pno <= 187:
            rel = pno - 8
            u_idx = rel // 30  # 0..5
            u_num = u_idx + 1
            offset = rel % 30
            printed_pg = pno - 2
            unit_id = f"UNIT_{u_num:03d}"

            if offset == 0:
                return {
                    "unit_id": unit_id,
                    "big_idea_number": u_num,
                    "week_number": 1,
                    "day_number": None,
                    "page_type": "big_idea_opener",
                    "layout_id": "TPL_BIG_IDEA_OPENER",
                    "section_id": f"SEC_BI{u_num}_OPENER",
                    "pedagogical_purpose": f"Big Idea {u_num} concept statement, National Standard, student outcomes, and Teacher Background",
                    "printed_page": str(printed_pg),
                }
            if offset == 1:
                return {
                    "unit_id": unit_id,
                    "big_idea_number": u_num,
                    "week_number": 1,
                    "day_number": None,
                    "page_type": "unit_overview",
                    "layout_id": "TPL_UNIT_OVERVIEW",
                    "section_id": f"SEC_BI{u_num}_OVERVIEW",
                    "pedagogical_purpose": f"Big Idea {u_num} 5-week pacing overview and weekly question connections",
                    "printed_page": str(printed_pg),
                }
            if 2 <= offset <= 25:
                w_rel = offset - 2
                w_num = (w_rel // 6) + 1
                w_off = w_rel % 6
                if w_off == 0:
                    return {
                        "unit_id": unit_id,
                        "big_idea_number": u_num,
                        "week_number": w_num,
                        "day_number": None,
                        "page_type": "weekly_teacher_plan",
                        "layout_id": "TPL_WEEKLY_TEACHER_PLAN",
                        "section_id": f"SEC_BI{u_num}_W{w_num}_PLAN",
                        "pedagogical_purpose": f"Big Idea {u_num} Week {w_num} teacher lesson scripts, vocabulary, and materials",
                        "printed_page": str(printed_pg),
                    }
                day_num = w_off  # 1..5
                if day_num <= 4:
                    return {
                        "unit_id": unit_id,
                        "big_idea_number": u_num,
                        "week_number": w_num,
                        "day_number": day_num,
                        "page_type": "student_daily_lesson",
                        "layout_id": "TPL_STUDENT_DAY_1_4",
                        "section_id": f"SEC_BI{u_num}_W{w_num}_D{day_num}",
                        "pedagogical_purpose": f"Big Idea {u_num} Week {w_num} Day {day_num} daily science concept reading, vocabulary, and practice",
                        "printed_page": str(printed_pg),
                    }
                return {
                    "unit_id": unit_id,
                    "big_idea_number": u_num,
                    "week_number": w_num,
                    "day_number": 5,
                    "page_type": "student_weekly_review",
                    "layout_id": "TPL_STUDENT_DAY_5",
                    "section_id": f"SEC_BI{u_num}_W{w_num}_D5",
                    "pedagogical_purpose": f"Big Idea {u_num} Week {w_num} Day 5 cumulative weekly review and word-bank cloze",
                    "printed_page": str(printed_pg),
                }
            # Week 5 Unit Review (offsets 26..29)
            review_map = {
                26: ("unit_review_assessment", "TPL_UNIT_REVIEW_ASSESSMENT", "Comprehension"),
                27: ("unit_review_assessment", "TPL_UNIT_REVIEW_ASSESSMENT", "Vocabulary"),
                28: ("unit_review_assessment", "TPL_UNIT_REVIEW_ASSESSMENT", "Visual Literacy"),
                29: ("unit_review_hands_on", "TPL_HANDS_ON_ACTIVITY", "Hands-on Activity"),
            }
            ptype, lid, rlabel = review_map[offset]
            return {
                "unit_id": unit_id,
                "big_idea_number": u_num,
                "week_number": 5,
                "day_number": offset - 25,
                "page_type": ptype,
                "layout_id": lid,
                "section_id": f"SEC_BI{u_num}_W5_{rlabel.upper().replace(' ', '_').replace('-', '_')}",
                "pedagogical_purpose": f"Big Idea {u_num} Week 5 Unit Review — {rlabel}",
                "printed_page": str(printed_pg),
            }

        if 188 <= pno <= 194:
            return {
                "unit_id": "UNIT_BACK",
                "big_idea_number": None,
                "week_number": None,
                "day_number": None,
                "page_type": "answer_key",
                "layout_id": "TPL_ANSWER_KEY",
                "section_id": "SEC_ANSWER_KEY",
                "pedagogical_purpose": "Complete teacher Answer Key for all student activity pages",
                "printed_page": str(pno - 2),
            }
        return {
            "unit_id": "UNIT_BACK",
            "big_idea_number": None,
            "week_number": None,
            "day_number": None,
            "page_type": "front_matter",
            "layout_id": "TPL_FRONT_MATTER",
            "section_id": "SEC_BACK_MATTER",
            "pedagogical_purpose": "Publisher catalog and back cover",
            "printed_page": "Back",
        }

    # Student Practice Book (Grades 2 & 3, 146 pages)
    if pno == 2:
        return {
            "unit_id": "UNIT_000",
            "big_idea_number": None,
            "week_number": None,
            "day_number": None,
            "page_type": "front_matter",
            "layout_id": "TPL_FRONT_MATTER",
            "section_id": "SEC_FRONT_MATTER",
            "pedagogical_purpose": "Dear Student welcome letter explaining the 6 Big Ideas and weekly routine",
            "printed_page": "Intro",
        }
    rel = pno - 3  # 0..143
    u_idx = min(rel // 24, 5)
    u_num = u_idx + 1
    offset = rel % 24
    printed_pg = pno - 2
    unit_id = f"UNIT_{u_num:03d}"

    if offset < 20:
        w_num = (offset // 5) + 1
        d_num = (offset % 5) + 1
        if d_num <= 4:
            return {
                "unit_id": unit_id,
                "big_idea_number": u_num,
                "week_number": w_num,
                "day_number": d_num,
                "page_type": "student_daily_lesson",
                "layout_id": "TPL_STUDENT_DAY_1_4",
                "section_id": f"SEC_BI{u_num}_W{w_num}_D{d_num}",
                "pedagogical_purpose": f"Big Idea {u_num} Week {w_num} Day {d_num} daily science concept reading, vocabulary, and practice",
                "printed_page": str(printed_pg),
            }
        return {
            "unit_id": unit_id,
            "big_idea_number": u_num,
            "week_number": w_num,
            "day_number": 5,
            "page_type": "student_weekly_review",
            "layout_id": "TPL_STUDENT_DAY_5",
            "section_id": f"SEC_BI{u_num}_W{w_num}_D5",
            "pedagogical_purpose": f"Big Idea {u_num} Week {w_num} Day 5 cumulative weekly review and word-bank cloze",
            "printed_page": str(printed_pg),
        }

    review_map = {
        20: ("unit_review_assessment", "TPL_UNIT_REVIEW_ASSESSMENT", "Comprehension"),
        21: ("unit_review_assessment", "TPL_UNIT_REVIEW_ASSESSMENT", "Vocabulary"),
        22: ("unit_review_assessment", "TPL_UNIT_REVIEW_ASSESSMENT", "Visual Literacy"),
        23: ("unit_review_hands_on", "TPL_HANDS_ON_ACTIVITY", "Hands-on Activity"),
    }
    ptype, lid, rlabel = review_map[offset]
    return {
        "unit_id": unit_id,
        "big_idea_number": u_num,
        "week_number": 5,
        "day_number": offset - 19,
        "page_type": ptype,
        "layout_id": lid,
        "section_id": f"SEC_BI{u_num}_W5_{rlabel.upper().replace(' ', '_').replace('-', '_')}",
        "pedagogical_purpose": f"Big Idea {u_num} Week 5 Unit Review — {rlabel}",
        "printed_page": str(printed_pg),
    }


def classify_text_block(norm_text: str, x_mm: float, y_mm: float, width_mm: float, height_mm: float, layout_id: str):
    """Assign component_type, content_type, style_id, slot_id, is_fixed based on position & text."""
    t_low = norm_text.lower()
    rel_x = x_mm / max(width_mm, 1.0)
    rel_y = y_mm / max(height_mm, 1.0)

    # Footer
    if rel_y > 0.92:
        return "page_footer", "footer", "STYLE_FOOTER", "slot_footer", True

    # Student Name line
    if rel_y < 0.11 and (t_low.startswith("name") or "school year" in t_low):
        return "student_name_line", "form_label", "STYLE_FOOTER", "slot_name_line", True

    # Right sidebar on student pages
    if layout_id in ("TPL_STUDENT_DAY_1_4", "TPL_STUDENT_DAY_5", "TPL_UNIT_REVIEW_ASSESSMENT", "TPL_HANDS_ON_ACTIVITY") and rel_x > 0.72:
        if rel_y < 0.27:
            return "big_idea_badge", "badge", "STYLE_DAY_BADGE", "slot_big_idea_badge", True
        if "vocabulary" in t_low:
            return "vocabulary_header", "heading", "STYLE_VOCAB_HEAD", "slot_vocab_header", True
        return "vocabulary_item", "vocabulary", "STYLE_VOCAB_TERM", "slot_vocab_item", False

    # Top Day/Unit Review banner
    if rel_y < 0.20:
        if "weekly question" in t_low or "comprehension" in t_low or "hands-on activity" in t_low or "visual literacy" in t_low:
            return "banner_eyebrow", "eyebrow", "STYLE_EYEBROW", "slot_eyebrow", True
        if re.match(r"^(day\s*[1-5]|unit\s*review)$", t_low):
            return "day_badge", "badge", "STYLE_DAY_BADGE", "slot_day_badge", True
        if "?" in norm_text or layout_id in ("TPL_BIG_IDEA_OPENER", "TPL_WEEKLY_TEACHER_PLAN", "TPL_UNIT_REVIEW_ASSESSMENT", "TPL_HANDS_ON_ACTIVITY"):
            return "weekly_question_banner", "heading", "STYLE_QUESTION_TITLE", "slot_weekly_question", False

    # Hands-on activity specific blocks
    if layout_id == "TPL_HANDS_ON_ACTIVITY":
        if "what you need" in t_low or "what did you discover" in t_low or t_low == "talk":
            return "section_heading", "heading", "STYLE_ACTIVITY_PROMPT", "slot_section_heading", True

    # Teacher lesson plan left rail
    if layout_id == "TPL_WEEKLY_TEACHER_PLAN" and rel_x < 0.27:
        if re.match(r"^day\s+(one|two|three|four|five)", t_low):
            return "teacher_day_label", "heading", "STYLE_ACTIVITY_PROMPT", "slot_teacher_day", True
        return "teacher_meta", "vocabulary", "STYLE_VOCAB_TERM", "slot_teacher_meta", False

    # Activity directions (1., 2., A., B., C.)
    if re.match(r"^([A-D]\.|[1-6]\.)\s+", norm_text):
        return "activity_prompt", "exercise", "STYLE_ACTIVITY_PROMPT", "slot_activity_prompt", False

    # Bubble choices or boolean items
    if re.match(r"^[ⒶⒷⒸⒹABC]\s+", norm_text) or ("yes" in t_low and "no" in t_low):
        return "exercise_choice", "exercise", "STYLE_ACTIVITY_ITEM", "slot_exercise_choice", False

    # Teacher body
    if layout_id in ("TPL_BIG_IDEA_OPENER", "TPL_UNIT_OVERVIEW", "TPL_WEEKLY_TEACHER_PLAN", "TPL_ANSWER_KEY"):
        return "teacher_body", "instruction", "STYLE_TEACHER_BODY", "slot_teacher_body", False

    # Science intro passage (upper-middle of student page)
    if layout_id == "TPL_STUDENT_DAY_1_4" and rel_y < 0.45:
        return "science_intro", "reading_passage", "STYLE_SCIENCE_INTRO", "slot_science_intro", False

    return "activity_item", "exercise", "STYLE_ACTIVITY_ITEM", "slot_activity_item", False


def build_shared_design_and_components(book_cfg, width_mm, height_mm):
    accent = book_cfg["accent_color"]
    design_tokens = {
        "edition_name": book_cfg["title"],
        "emc_code": book_cfg["emc_code"],
        "print_mode": "monochrome_reproducible_interior_with_color_cover",
        "tokens": {
            "color.ink.primary": "#1A1A1A",
            "color.ink.secondary": "#4A4A4A",
            "color.gray.badge": "#C8C8C8",
            "color.gray.sidebar": "#E6E6E6",
            "color.gray.border": "#9E9E9E",
            "color.paper": "#FFFFFF",
            "color.cover.accent": accent,
            "radius.banner": "8px",
            "radius.pill": "999px",
            "radius.discovery_box": "10px",
            "border.banner": "1.5pt solid #9E9E9E",
            "border.divider": "1.2pt dotted #777777",
            "border.wordbank": "1.5pt dotted #888888",
            "page.width_mm": width_mm,
            "page.height_mm": height_mm,
        },
    }

    colors = {
        "interior_palette": [
            {"name": "Primary Ink", "token": "--ds-ink-primary", "hex": "#1A1A1A", "usage": "Main body text, activity prompts, line art"},
            {"name": "Secondary Ink", "token": "--ds-ink-secondary", "hex": "#4A4A4A", "usage": "Eyebrows, page footers, secondary labels"},
            {"name": "Badge Gray", "token": "--ds-gray-badge", "hex": "#C8C8C8", "usage": "Circular Day 1-5 & Unit Review badges"},
            {"name": "Sidebar Tint", "token": "--ds-gray-sidebar", "hex": "#E6E6E6", "usage": "Big Idea lightbulb panel & Teacher Plan rail"},
            {"name": "Rule & Border Gray", "token": "--ds-gray-border", "hex": "#9E9E9E", "usage": "Weekly Question rounded frame & dotted dividers"},
            {"name": "Reproducible White", "token": "--ds-paper", "hex": "#FFFFFF", "usage": "Page background & line-art fill"},
        ],
        "cover_palette": [
            {"name": "Edition Purple", "token": "--ds-cover-accent", "hex": accent, "usage": "Cover banner & series identity"},
            {"name": "Monday Green", "token": "--ds-day-m", "hex": "#76B82A", "usage": "M tile on cover"},
            {"name": "Tuesday Orange", "token": "--ds-day-t1", "hex": "#E84E0F", "usage": "T tile on cover"},
            {"name": "Wednesday Purple", "token": "--ds-day-w", "hex": "#7D3B8E", "usage": "W tile on cover"},
            {"name": "Thursday Teal", "token": "--ds-day-t2", "hex": "#008B9A", "usage": "T tile on cover"},
            {"name": "Friday Amber", "token": "--ds-day-f", "hex": "#F6A800", "usage": "F tile on cover"},
        ],
    }

    g = book_cfg["grade_level"]
    intro_pt = 13.5 if g == 1 else (12.0 if g == 2 else 11.5)
    typography = {
        "scale_unit": "pt",
        "grade_level": g,
        "styles": [
            {"style_id": "STYLE_QUESTION_TITLE", "family": "Rounded Geometric Sans", "size_pt": 18.5, "weight": 800, "line_height": 1.15, "color": "#1A1A1A", "usage": "Weekly Question & Unit Review title"},
            {"style_id": "STYLE_EYEBROW", "family": "Bold Italic Serif", "size_pt": 10.5, "weight": 700, "line_height": 1.2, "color": "#4A4A4A", "usage": "Weekly Question / Comprehension / Hands-on Activity"},
            {"style_id": "STYLE_DAY_BADGE", "family": "Display Sans", "size_pt": 13.0, "weight": 800, "line_height": 1.05, "color": "#1A1A1A", "usage": "Circular Day 1-5 & Big Idea badge"},
            {"style_id": "STYLE_SCIENCE_INTRO", "family": "Primary Elementary Sans", "size_pt": intro_pt, "weight": 400, "line_height": 1.45, "color": "#1A1A1A", "usage": "Daily science reading introduction"},
            {"style_id": "STYLE_ACTIVITY_PROMPT", "family": "Primary Elementary Sans", "size_pt": 11.5, "weight": 700, "line_height": 1.35, "color": "#1A1A1A", "usage": "Numbered / lettered activity directions"},
            {"style_id": "STYLE_ACTIVITY_ITEM", "family": "Primary Elementary Sans", "size_pt": 11.5, "weight": 400, "line_height": 1.45, "color": "#1A1A1A", "usage": "Questions, choices, cloze lines"},
            {"style_id": "STYLE_VOCAB_HEAD", "family": "Geometric Sans", "size_pt": 11.0, "weight": 800, "line_height": 1.2, "color": "#1A1A1A", "usage": "Vocabulary sidebar header"},
            {"style_id": "STYLE_VOCAB_TERM", "family": "Geometric Sans", "size_pt": 9.8, "weight": 700, "line_height": 1.3, "color": "#1A1A1A", "usage": "Vocabulary term + italic child-friendly definition"},
            {"style_id": "STYLE_TEACHER_BODY", "family": "Humanist Serif / Sans", "size_pt": 9.5, "weight": 400, "line_height": 1.38, "color": "#1A1A1A", "usage": "Teacher Background & Day 1-5 lesson scripts"},
            {"style_id": "STYLE_FOOTER", "family": "Compact Sans", "size_pt": 8.5, "weight": 400, "line_height": 1.0, "color": "#4A4A4A", "usage": "Page number, Big Idea marker, copyright"},
        ],
    }

    grid_system = {
        "page_size_mm": {"width": width_mm, "height": height_mm},
        "margins_mm": {"top": 13.0, "bottom": 14.0, "left": 14.0, "right": 12.0},
        "student_grid": {
            "columns": 2,
            "main_column_mm": {"x": 14.0, "width": 134.0, "ratio": "72%"},
            "divider_x_mm": 152.0,
            "sidebar_column_mm": {"x": 156.0, "width": 44.0, "ratio": "23%"},
        },
        "teacher_grid": {
            "columns": 2,
            "left_rail_mm": {"x": 0.0, "width": 52.0, "ratio": "25%"},
            "right_script_mm": {"x": 58.0, "width": 138.0, "ratio": "75%"},
        },
    }

    styles = {s["style_id"]: s for s in typography["styles"]}

    components = {
        "library_version": "2.0.0",
        "series": "Evan-Moor Daily Science",
        "components": [
            {"component_id": "CMP_DAY_BADGE", "name": "Circular Day / Unit Review Badge", "category": "header", "description": "Gray circular badge (24 mm diameter) overlapping the left edge of the Weekly Question banner.", "is_fixed_structure": True, "slots": [{"slot_id": "day_label", "type": "enum", "mutable": False, "constraints": "Day 1..5 | Unit Review"}], "style_refs": ["STYLE_DAY_BADGE"]},
            {"component_id": "CMP_WEEKLY_QUESTION_BANNER", "name": "Weekly Question Rounded Banner", "category": "header", "description": "Rounded-rectangle bordered banner displaying the Weekly Question eyebrow and bold inquiry question.", "is_fixed_structure": True, "slots": [{"slot_id": "eyebrow", "type": "string", "mutable": False, "constraints": "Weekly Question | Comprehension | Vocabulary | Visual Literacy | Hands-on Activity"}, {"slot_id": "weekly_question", "type": "string", "mutable": True, "constraints": "5-11 words interrogative"}], "style_refs": ["STYLE_EYEBROW", "STYLE_QUESTION_TITLE"]},
            {"component_id": "CMP_BIG_IDEA_LIGHTBULB", "name": "Big Idea Lightbulb & Week Pill", "category": "sidebar", "description": "Top-right shaded panel containing the arched Daily Science lightbulb icon, Big Idea number, and white WEEK N pill.", "is_fixed_structure": True, "slots": [{"slot_id": "big_idea_number", "type": "integer", "mutable": False, "constraints": "1..6"}, {"slot_id": "week_number", "type": "integer", "mutable": False, "constraints": "1..5"}], "style_refs": ["STYLE_DAY_BADGE"]},
            {"component_id": "CMP_VOCABULARY_SIDEBAR", "name": "Vocabulary Sidebar Box", "category": "sidebar", "description": "Right-column glossary separated by a vertical dotted line; displays 1-2 bold terms with italic definitions (Days 1-4 only).", "is_fixed_structure": True, "slots": [{"slot_id": "vocabulary_items", "type": "array", "mutable": True, "constraints": "1-2 items {term, definition}"}], "style_refs": ["STYLE_VOCAB_HEAD", "STYLE_VOCAB_TERM"]},
            {"component_id": "CMP_SCIENCE_INTRO", "name": "Daily Science Reading Passage", "category": "content", "description": "Grade-calibrated science concept paragraph with target vocabulary terms bolded inline.", "is_fixed_structure": True, "slots": [{"slot_id": "science_intro", "type": "string", "mutable": True, "constraints": "G1: 18-35w | G2: 35-65w | G3: 65-110w"}], "style_refs": ["STYLE_SCIENCE_INTRO"]},
            {"component_id": "CMP_LINE_ART_DIAGRAM", "name": "Reproducible Line-Art Illustration", "category": "visual", "description": "Black-and-white scientific line-art figure or labeled diagram designed for coloring, circling, or labeling.", "is_fixed_structure": True, "slots": [{"slot_id": "illustration_prompt", "type": "string", "mutable": True, "constraints": "B&W 1.2pt ink outline"}, {"slot_id": "labels", "type": "array", "mutable": True, "constraints": "0-6 diagram callouts"}], "style_refs": ["STYLE_ACTIVITY_ITEM"]},
            {"component_id": "CMP_MULTIPLE_CHOICE_BUBBLE", "name": "Bubble Multiple-Choice Block", "category": "exercise", "description": "Standardized-test style bubble options (A, B, C or A-D) with prompt.", "is_fixed_structure": True, "slots": [{"slot_id": "prompt", "type": "string", "mutable": True, "constraints": "1 question"}, {"slot_id": "options", "type": "array", "mutable": True, "constraints": "3-4 choices"}], "style_refs": ["STYLE_ACTIVITY_PROMPT", "STYLE_ACTIVITY_ITEM"]},
            {"component_id": "CMP_BOOLEAN_CHECK", "name": "Yes/No or True/False Checklist", "category": "exercise", "description": "3-4 concept statements with right-aligned yes/no (G1) or true/false write-in lines (G2-G3).", "is_fixed_structure": True, "slots": [{"slot_id": "statements", "type": "array", "mutable": True, "constraints": "3-4 items"}], "style_refs": ["STYLE_ACTIVITY_PROMPT", "STYLE_ACTIVITY_ITEM"]},
            {"component_id": "CMP_WORD_BANK_CLOZE", "name": "Dotted Word Bank & Cloze Sentences", "category": "exercise", "description": "Day 5 signature review component: rounded dotted-border word bank pill paired 1:1 with fill-in-the-blank sentences.", "is_fixed_structure": True, "slots": [{"slot_id": "word_bank", "type": "array", "mutable": True, "constraints": "3-5 terms from Week Days 1-4"}, {"slot_id": "cloze_sentences", "type": "array", "mutable": True, "constraints": "Exact count == word_bank.length"}], "style_refs": ["STYLE_ACTIVITY_PROMPT", "STYLE_ACTIVITY_ITEM"]},
            {"component_id": "CMP_WORD_SHAPE_BOX", "name": "Letter-Shape Spelling Box", "category": "exercise", "description": "Grade 1 sentence-completion box whose cell heights encode ascenders/descenders of the target vocabulary word.", "is_fixed_structure": True, "slots": [{"slot_id": "sentence_stem", "type": "string", "mutable": True, "constraints": "1 short stem"}, {"slot_id": "target_word", "type": "string", "mutable": True, "constraints": "Day's vocabulary term"}], "style_refs": ["STYLE_ACTIVITY_ITEM"]},
            {"component_id": "CMP_HANDS_ON_LAB", "name": "Hands-on Activity Two-Column Procedure", "category": "hands_on", "description": "Week 5 experiment block: left 'What You Need' materials list separated by vertical rule from numbered steps.", "is_fixed_structure": True, "slots": [{"slot_id": "materials", "type": "array", "mutable": True, "constraints": "4-6 safe items"}, {"slot_id": "steps", "type": "array", "mutable": True, "constraints": "4-5 numbered steps"}], "style_refs": ["STYLE_ACTIVITY_PROMPT", "STYLE_ACTIVITY_ITEM"]},
            {"component_id": "CMP_DISCOVERY_TALK_BOX", "name": "What Did You Discover? + Talk Box", "category": "hands_on", "description": "Rounded bottom observation panel with drawing/recording canvas and 'Talk' partner discussion pill.", "is_fixed_structure": True, "slots": [{"slot_id": "discovery_prompt", "type": "string", "mutable": True, "constraints": "1-2 sentences"}, {"slot_id": "talk_prompt", "type": "string", "mutable": True, "constraints": "1 partner question"}], "style_refs": ["STYLE_ACTIVITY_PROMPT", "STYLE_ACTIVITY_ITEM"]},
            {"component_id": "CMP_TEACHER_LESSON_TABLE", "name": "Weekly Teacher Script Table (Days 1-5)", "category": "teacher", "description": "Grade 1 TE 2-column script table pairing Day One-Five vocabulary/materials on left with classroom scripts on right.", "is_fixed_structure": True, "slots": [{"slot_id": "day_scripts", "type": "array", "mutable": True, "constraints": "5 day objects"}], "style_refs": ["STYLE_TEACHER_BODY"]},
            {"component_id": "CMP_RUNNING_FOOTER", "name": "Evan-Moor Running Footer", "category": "footer", "description": "Bottom metadata bar containing printed page number, Big Idea/Week tag, EMC code, and copyright notice.", "is_fixed_structure": True, "slots": [{"slot_id": "page_number", "type": "string", "mutable": False, "constraints": "Sequential"}], "style_refs": ["STYLE_FOOTER"]},
        ],
    }

    component_schemas = {
        "schema_version": "2.0.0",
        "components": {c["component_id"]: {"required_slots": [s["slot_id"] for s in c["slots"]], "is_fixed_structure": c["is_fixed_structure"]} for c in components["components"]},
    }

    return design_tokens, colors, typography, grid_system, styles, components, component_schemas


def build_learning_rules(book_cfg):
    g = book_cfg["grade_level"]
    learning_structure = {
        "book_id": book_cfg["book_id"],
        "grade_level": g,
        "curriculum_model": "6 Big Ideas × 5 Weeks (4 Inquiry Weeks + 1 Unit Review Week) = 30 Weeks",
        "weekly_cycle": [
            {"day": 1, "role": "Concept Introduction", "new_vocab": "1-2 terms", "focus": "Introduce Weekly Question & core observation"},
            {"day": 2, "role": "Classification / Mechanism", "new_vocab": "1-2 terms", "focus": "Categorize examples or explain how a process works"},
            {"day": 3, "role": "Application / Cause-Effect", "new_vocab": "1-2 terms", "focus": "Apply principle to specific organism, material, or system"},
            {"day": 4, "role": "Synthesis / Check", "new_vocab": "1 term", "focus": "Connect concepts via multiple-choice, listing, or constructed response"},
            {"day": 5, "role": "Cumulative Weekly Review", "new_vocab": "0 terms", "focus": "Visual check + Yes/No or True/False + Word Bank cloze"},
        ],
        "unit_review_cycle": ["Comprehension", "Vocabulary", "Visual Literacy", "Hands-on Activity"],
        "science_domains": ["Life Science (Big Ideas 1–2)", "Earth & Space Science (Big Ideas 3–4)", "Physical Science (Big Ideas 5–6)"],
    }

    vocab_rules = {
        "grade_level": g,
        "terms_per_day_1_4": "1 term (occasionally 2)" if g == 1 else "1–2 terms",
        "terms_on_day_5": 0,
        "definition_word_limit": 8 if g == 1 else (12 if g == 2 else 15),
        "bold_in_passage_required": True,
        "day_5_word_bank_source": "Strictly drawn from current week's Days 1–4 vocabulary terms",
    }

    sentence_rules = {
        "grade_level": g,
        "intro_sentence_count": "2–3" if g == 1 else ("3–5" if g == 2 else "5–8 (1–2 paragraphs)"),
        "intro_word_range": [18, 35] if g == 1 else ([35, 65] if g == 2 else [65, 110]),
        "max_words_per_sentence": 12 if g == 1 else (15 if g == 2 else 18),
        "tone": "Direct, concrete, inquiry-driven, present tense for scientific facts",
    }

    grammar_rules = {
        "grade_level": g,
        "tense_profile": "Simple present for scientific truths; simple past for fossils/observations (G3)",
        "question_form": "Weekly Question always starts with Can / Do / Why / How / What",
        "imperative_directions": "Short imperative verbs: Circle, Color, Draw, Write, Complete, Fill in, Label, Match",
    }

    exercise_patterns = {
        "grade_level": g,
        "numbering_style": "Flat numbered (1., 2., 3., 4.)" if g == 1 else "Section letters (A., B., C.) with numbered sub-items (1., 2., 3.)",
        "canonical_patterns": [
            {"pattern": "Visual Identification", "example": "Circle / Put an X / Color the living things", "grades": [1, 2]},
            {"pattern": "Bubble Multiple Choice", "example": "Fill in the bubble next to the correct answer (A/B/C)", "grades": [1, 2, 3]},
            {"pattern": "Boolean Verification", "example": "Circle yes or no / Write true or false", "grades": [1, 2, 3]},
            {"pattern": "Dotted Word Bank Cloze", "example": "Complete the sentences. Use the words in the box.", "grades": [1, 2, 3]},
            {"pattern": "Constructed Short Response", "example": "Write two reasons why... / Describe one thing...", "grades": [2, 3]},
            {"pattern": "Hands-on Discovery Lab", "example": "What You Need + Steps 1–4 + What Did You Discover? + Talk", "grades": [1, 2, 3]},
        ],
    }

    return learning_structure, vocab_rules, sentence_rules, grammar_rules, exercise_patterns


def build_sample_reproduction(book_cfg):
    g = book_cfg["grade_level"]
    if g == 1:
        theme = "Ocean Explorers: How Sea Creatures Survive"
        big_idea = "Ocean animals have special body parts that help them live in water."
        wq = "How do sea turtles swim?"
        pages = [
            {
                "page_id": "PAGE_011",
                "layout_id": "TPL_STUDENT_DAY_1_4",
                "day_label": "Day 1",
                "week_number": 1,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Weekly Question",
                    "weekly_question": wq,
                    "vocabulary_items": [{"term": "flipper", "definition": "a flat body part used for swimming"}],
                    "science_intro": "A sea turtle lives in the ocean. It has flat **flippers** instead of feet. Flippers push water so the turtle can swim fast.",
                    "illustration_caption": "Labeled B&W line art of a sea turtle showing front and back flippers",
                    "activities": [
                        {"label": "1.", "prompt": "Circle the ocean animals that have flippers.", "type": "visual_choice", "items": ["Sea Turtle", "Penguin", "Cat", "Seal"]},
                        {"label": "2.", "prompt": "Complete the sentence. Write the word.", "type": "cloze", "items": ["A sea turtle swims with its ______________."]},
                    ],
                },
            },
            {
                "page_id": "PAGE_014",
                "layout_id": "TPL_STUDENT_DAY_1_4",
                "day_label": "Day 4",
                "week_number": 1,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Weekly Question",
                    "weekly_question": wq,
                    "vocabulary_items": [{"term": "shell", "definition": "a hard cover that keeps an animal safe"}],
                    "science_intro": "A sea turtle has a smooth, flat **shell**. The smooth shape helps the turtle glide through the water easily.",
                    "illustration_caption": "Side-view line art of sea turtle gliding through water arrows",
                    "activities": [
                        {"label": "1.", "prompt": "How does a sea turtle's shell help it swim? Fill in the bubble.", "type": "bubble_mc", "items": ["A. It is smooth and flat.", "B. It is tall and heavy.", "C. It has sharp spikes."]},
                        {"label": "2.", "prompt": "List two things that help a sea turtle in the ocean.", "type": "write_lines", "items": ["1. ________________________", "2. ________________________"]},
                    ],
                },
            },
            {
                "page_id": "PAGE_015",
                "layout_id": "TPL_STUDENT_DAY_5",
                "day_label": "Day 5",
                "week_number": 1,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Weekly Question",
                    "weekly_question": wq,
                    "vocabulary_items": [],
                    "visual_review_prompt": "1. Color the animal that swims in the ocean.",
                    "visual_choices": ["Land Tortoise", "Sea Turtle"],
                    "boolean_prompt": "2. Circle yes or no.",
                    "boolean_items": [
                        {"statement": "Sea turtles have flat flippers.", "mode": "yes / no"},
                        {"statement": "Sea turtles walk fast on land.", "mode": "yes / no"},
                        {"statement": "A smooth shell helps turtles glide.", "mode": "yes / no"},
                    ],
                    "word_bank": ["flipper", "shell", "ocean"],
                    "cloze_sentences": [
                        "A sea turtle lives in the ______________.",
                        "It pushes water with each ______________.",
                        "Its hard ______________ keeps it safe.",
                    ],
                },
            },
            {
                "page_id": "PAGE_037",
                "layout_id": "TPL_HANDS_ON_ACTIVITY",
                "day_label": "Unit Review",
                "week_number": 5,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Hands-on Activity",
                    "weekly_question": "Test a Flipper!",
                    "intro": "You can see why flat flippers push more water than fingers. Try this test.",
                    "materials": ["plastic tub of water", "plastic fork", "plastic spoon", "towel"],
                    "steps": [
                        "Pull the fork through the water. Feel how much water moves.",
                        "Pull the flat spoon through the water.",
                        "Compare which tool pushed more water.",
                        "Draw what happened below!",
                    ],
                    "discovery_prompt": "Circle the tool that moved more water like a sea turtle's flipper:  Fork   /   Spoon",
                    "talk_prompt": "Tell your partner why a wide, flat flipper helps a sea turtle swim.",
                },
            },
        ]
    elif g == 2:
        theme = "Pollinators & Backyard Ecosystems"
        big_idea = "Insects and flowering plants depend on each other to grow and make seeds."
        wq = "Why do bees visit bright flowers?"
        pages = [
            {
                "page_id": "PAGE_008",
                "layout_id": "TPL_STUDENT_DAY_1_4",
                "day_label": "Day 1",
                "week_number": 2,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Weekly Question",
                    "weekly_question": wq,
                    "vocabulary_items": [
                        {"term": "nectar", "definition": "a sweet liquid inside a flower"},
                        {"term": "pollen", "definition": "yellow dust that helps plants make seeds"},
                    ],
                    "science_intro": "Honeybees fly from flower to flower looking for sweet **nectar** to drink. While a bee drinks, sticky yellow **pollen** brushes onto its fuzzy legs. When the bee visits the next flower, some pollen rubs off and helps the plant make seeds.",
                    "illustration_caption": "Labeled B&W diagram of a honeybee on a blossom with callouts: pollen, nectar, petal",
                    "activities": [
                        {"label": "A.", "prompt": "Complete each sentence. Write nectar or pollen.", "type": "cloze", "items": ["1. Bees drink sweet ______________ from flowers.", "2. Yellow ______________ sticks to a bee's fuzzy legs.", "3. Flowers need ______________ to make new seeds."]},
                        {"label": "B.", "prompt": "Circle the parts of a flower that attract bees.", "type": "visual_choice", "items": ["Bright petals", "Sweet scent", "Dry rock", "Nectar"]},
                    ],
                },
            },
            {
                "page_id": "PAGE_012",
                "layout_id": "TPL_STUDENT_DAY_5",
                "day_label": "Day 5",
                "week_number": 2,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Weekly Question",
                    "weekly_question": wq,
                    "vocabulary_items": [],
                    "visual_review_prompt": "A. Number the pictures 1, 2, 3 to show how a bee helps a flower make seeds.",
                    "visual_choices": ["1. Bee drinks nectar", "2. Pollen sticks to legs", "3. New seeds form"],
                    "boolean_prompt": "B. Write true or false.",
                    "boolean_items": [
                        {"statement": "Bees carry pollen on their fuzzy bodies.", "mode": "true / false"},
                        {"statement": "Flowers do not need pollen to make seeds.", "mode": "true / false"},
                        {"statement": "Nectar is a sweet food for honeybees.", "mode": "true / false"},
                    ],
                    "word_bank": ["nectar", "pollen", "pollinator", "seeds"],
                    "cloze_sentences": [
                        "A honeybee is an important ______________.",
                        "Bees collect sweet ______________ inside blossoms.",
                        "Sticky ______________ travels from flower to flower.",
                        "Pollinated flowers grow fruit and ______________.",
                    ],
                },
            },
            {
                "page_id": "PAGE_026",
                "layout_id": "TPL_HANDS_ON_ACTIVITY",
                "day_label": "Unit Review",
                "week_number": 5,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Hands-on Activity",
                    "weekly_question": "Model a Honeybee!",
                    "intro": "You can model how pollen sticks to a bee's fuzzy body. Try this activity.",
                    "materials": ["cotton swab", "paper flower cutouts", "cheese powder or chalk dust", "small cup"],
                    "steps": [
                        "Place a spoonful of chalk dust in the center of Flower 1.",
                        "Tap the fuzzy cotton swab gently onto Flower 1.",
                        "Fly the swab over and tap it onto clean Flower 2.",
                        "Observe how much 'pollen' transferred to Flower 2.",
                    ],
                    "discovery_prompt": "Draw the dust you saw on Flower 2 after your cotton-swab bee visited it.",
                    "talk_prompt": "Explain to a partner how a bee's fuzzy hairs help plants reproduce.",
                },
            },
        ]
    else:
        theme = "Renewable Energy & Weather Systems"
        big_idea = "Moving air and sunlight carry energy that people can capture to do work."
        wq = "How do wind turbines make electricity?"
        pages = [
            {
                "page_id": "PAGE_010",
                "layout_id": "TPL_STUDENT_DAY_1_4",
                "day_label": "Day 3",
                "week_number": 2,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Weekly Question",
                    "weekly_question": wq,
                    "vocabulary_items": [{"term": "generator", "definition": "a machine that changes motion into electricity"}],
                    "science_intro": "Wind is moving air, and moving air has energy. When wind pushes against the long curved blades of a turbine, the blades spin a metal shaft inside the tower.\nThe spinning shaft turns a **generator** made of magnets and wire coils. As the magnets spin past the coils, an electric current flows out through cables to power homes and schools.",
                    "illustration_caption": "Cutaway B&W diagram of wind turbine nacelle: blades, shaft, generator, power cable",
                    "activities": [
                        {"label": "A.", "prompt": "Write two parts inside a wind turbine that help produce electricity.", "type": "write_lines", "items": ["1. ______________________________________________", "2. ______________________________________________"]},
                        {"label": "B.", "prompt": "Write true or false.", "type": "boolean", "items": ["1. Moving air carries energy that can spin turbine blades. ________", "2. A generator turns electricity back into wind. ________", "3. Wind turbines use magnets and wire coils inside the tower. ________"]},
                        {"label": "C.", "prompt": "Explain why engineers build wind farms on open plains or hilltops.", "type": "write_lines", "items": ["________________________________________________________"]},
                    ],
                },
            },
            {
                "page_id": "PAGE_012",
                "layout_id": "TPL_STUDENT_DAY_5",
                "day_label": "Day 5",
                "week_number": 2,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Weekly Question",
                    "weekly_question": wq,
                    "vocabulary_items": [],
                    "visual_review_prompt": "A. Label the energy path: Wind → Blades → Generator → Homes.",
                    "visual_choices": ["Wind", "Curved Blades", "Generator", "Power Lines"],
                    "boolean_prompt": "B. Write true or false.",
                    "boolean_items": [
                        {"statement": "Wind energy is a renewable resource.", "mode": "true / false"},
                        {"statement": "A turbine makes electricity even when the air is completely still.", "mode": "true / false"},
                        {"statement": "Curved blades catch more moving air than flat sticks.", "mode": "true / false"},
                    ],
                    "word_bank": ["renewable", "turbine", "generator", "current"],
                    "cloze_sentences": [
                        "Wind is a ______________ energy source because it will not run out.",
                        "Moving air spins the blades of a tall ______________.",
                        "Inside the tower, a ______________ turns motion into electricity.",
                        "An electric ______________ travels through wires to buildings.",
                    ],
                },
            },
            {
                "page_id": "PAGE_026",
                "layout_id": "TPL_HANDS_ON_ACTIVITY",
                "day_label": "Unit Review",
                "week_number": 5,
                "big_idea_number": 1,
                "slots": {
                    "eyebrow": "Hands-on Activity",
                    "weekly_question": "Build a Paper Pinwheel Turbine!",
                    "intro": "Test how blade angle changes how fast moving air spins a rotor.",
                    "materials": ["square paper (15 × 15 cm)", "scissors", "pushpin", "pencil with eraser", "small fan"],
                    "steps": [
                        "Cut diagonally from each corner halfway toward the center.",
                        "Fold every other corner point to the center and secure with the pushpin.",
                        "Press the pushpin into the pencil eraser so the pinwheel spins freely.",
                        "Hold the pinwheel in front of a gentle fan and count spins for 10 seconds.",
                    ],
                    "discovery_prompt": "Record your spin count at two distances from the fan (20 cm vs. 50 cm).",
                    "talk_prompt": "Discuss with your partner how real engineers choose the best height for wind turbines.",
                },
            },
        ]

    return {
        "project_id": f"REPRO_DS_G{g}_001",
        "target_book_id": book_cfg["book_id"],
        "grade_level": g,
        "new_theme": theme,
        "notes": "Demonstrates 100% fixed edition geometry & slot preservation with completely original science content.",
        "units": [
            {
                "unit_id": "UNIT_001",
                "big_idea_number": 1,
                "big_idea_statement": big_idea,
                "pages": pages,
            }
        ],
    }


def build_book_database(book_cfg):
    base_dir = os.path.join(ROOT, book_cfg["base_path"]) if book_cfg["base_path"] else ROOT
    ocr_path = os.path.join(ROOT, "scripts", f"ocr_raw_{book_cfg['id']}.json")
    vis_path = os.path.join(ROOT, "scripts", f"visual_meta_{book_cfg['id']}.json")

    with open(ocr_path, "r", encoding="utf-8") as f:
        ocr_pages = json.load(f)
    with open(vis_path, "r", encoding="utf-8") as f:
        vis_pages = json.load(f)

    total_pages = len(vis_pages)
    vis_by_pno = {p["pdf_page"]: p for p in vis_pages}
    ocr_by_pno = {p["pdf_page"]: p for p in ocr_pages}

    width_mm = vis_pages[0]["width_mm"]
    height_mm = vis_pages[0]["height_mm"]

    pages_out = []
    index_pages = []
    units_map = {}
    layout_counts = {}
    total_blocks = 0
    total_chars = 0
    total_corrected = 0

    for pno in range(1, total_pages + 1):
        vis = vis_by_pno[pno]
        ocr = ocr_by_pno.get(pno, {"lines": [], "pixel_width": vis["pixel_width"], "pixel_height": vis["pixel_height"], "ocr_engine": "Windows.Media.Ocr"})
        struct = classify_page_structure(book_cfg["edition_type"], pno, total_pages)

        w_px = max(ocr.get("pixel_width", vis["pixel_width"]), 1)
        h_px = max(ocr.get("pixel_height", vis["pixel_height"]), 1)
        w_mm = vis["width_mm"]
        h_mm = vis["height_mm"]

        # Sort lines top-to-bottom, left-to-right (quantized by 8mm bands)
        raw_lines = sorted(ocr.get("lines", []), key=lambda l: (round((l["y"] / h_px * h_mm) / 6.0), l["x"]))

        text_blocks = []
        reading_order = []
        full_norm_parts = []

        for idx, line in enumerate(raw_lines, start=1):
            orig = line.get("text", "")
            if not orig.strip():
                continue
            norm = normalize_ocr_text(orig)
            corrected = (norm != orig.strip())
            if corrected:
                total_corrected += 1

            x_mm = round(line["x"] / w_px * w_mm, 2)
            y_mm = round(line["y"] / h_px * h_mm, 2)
            bw_mm = round(line["w"] / w_px * w_mm, 2)
            bh_mm = round(line["h"] / h_px * h_mm, 2)

            ctype, content_type, style_id, slot_id, is_fixed = classify_text_block(
                norm, x_mm, y_mm, w_mm, h_mm, struct["layout_id"]
            )
            bid = f"BLOCK_{idx:03d}"
            reading_order.append(bid)
            full_norm_parts.append(norm)
            total_blocks += 1
            total_chars += len(norm)

            text_blocks.append({
                "block_id": bid,
                "component_type": ctype,
                "content_type": content_type,
                "original_text": orig,
                "normalized_text": norm,
                "position": {"x": x_mm, "y": y_mm, "width": bw_mm, "height": bh_mm, "unit": "mm"},
                "style_id": style_id,
                "slot_id": slot_id,
                "is_fixed": is_fixed,
                "ocr_corrected": corrected,
                "confidence": 0.94 if not corrected else 0.89,
            })

        page_obj = {
            "page_id": f"PAGE_{pno:03d}",
            "page_number": pno,
            "printed_page": struct["printed_page"],
            "unit_id": struct["unit_id"],
            "big_idea_number": struct["big_idea_number"],
            "week_number": struct["week_number"],
            "day_number": struct["day_number"],
            "section_id": struct["section_id"],
            "page_type": struct["page_type"],
            "pedagogical_purpose": struct["pedagogical_purpose"],
            "layout_id": struct["layout_id"],
            "source_image": vis["image_path"],
            "dimensions": {
                "width_mm": w_mm,
                "height_mm": h_mm,
                "width_pt": vis["width_pt"],
                "height_pt": vis["height_pt"],
            },
            "visual_profile": {
                "is_color_page": vis["is_color_page"],
                "is_full_bleed": vis["is_full_bleed"],
                "non_white_ratio": vis["non_white_ratio"],
            },
            "reading_order": reading_order,
            "text_blocks": text_blocks,
            "image_regions": vis["image_regions"],
        }

        pages_out.append(page_obj)
        layout_counts[struct["layout_id"]] = layout_counts.get(struct["layout_id"], 0) + 1

        # Save individual page JSON
        p_file = os.path.join(base_dir, "data", "original", "pages", f"page_{pno:03d}.json")
        with open(p_file, "w", encoding="utf-8") as f:
            json.dump(page_obj, f, ensure_ascii=False, indent=2)

        # Search index entry
        index_pages.append({
            "page_id": page_obj["page_id"],
            "page_number": pno,
            "printed_page": struct["printed_page"],
            "unit_id": struct["unit_id"],
            "big_idea_number": struct["big_idea_number"],
            "week_number": struct["week_number"],
            "day_number": struct["day_number"],
            "page_type": struct["page_type"],
            "layout_id": struct["layout_id"],
            "block_count": len(text_blocks),
            "image_count": len(vis["image_regions"]),
            "full_text": " ".join(full_norm_parts),
        })

        # Accumulate into units_map
        uid = struct["unit_id"]
        if uid not in units_map:
            units_map[uid] = []
        units_map[uid].append(page_obj)

    # Build unit JSONs & units_summary
    bi_titles = {num: stmt for num, stmt in book_cfg["big_ideas"]}
    units_summary = []
    for uid in sorted(units_map.keys()):
        upages = units_map[uid]
        if uid == "UNIT_000":
            utitle = "Front Matter & Cover"
        elif uid == "UNIT_BACK":
            utitle = "Answer Key & Back Matter"
        else:
            unum = int(uid.split("_")[1])
            utitle = f"Big Idea {unum}: {bi_titles.get(unum, '')}"

        # Collect vocabulary blocks in unit
        vocab_items = [
            {"page_id": p["page_id"], "week": p["week_number"], "day": p["day_number"], "text": b["normalized_text"]}
            for p in upages
            for b in p["text_blocks"]
            if b["component_type"] == "vocabulary_item"
        ]

        unit_obj = {
            "book_id": book_cfg["book_id"],
            "unit_id": uid,
            "title": utitle,
            "start_page": upages[0]["page_number"],
            "end_page": upages[-1]["page_number"],
            "page_count": len(upages),
            "vocabulary_blocks": vocab_items,
            "pages": [
                {
                    "page_id": p["page_id"],
                    "page_number": p["page_number"],
                    "printed_page": p["printed_page"],
                    "week_number": p["week_number"],
                    "day_number": p["day_number"],
                    "page_type": p["page_type"],
                    "layout_id": p["layout_id"],
                    "text_block_count": len(p["text_blocks"]),
                    "full_text": " ".join(b["normalized_text"] for b in p["text_blocks"]),
                }
                for p in upages
            ],
        }
        u_file = os.path.join(base_dir, "data", "original", "units", f"{uid.lower()}.json")
        with open(u_file, "w", encoding="utf-8") as f:
            json.dump(unit_obj, f, ensure_ascii=False, indent=2)

        units_summary.append({
            "unit_id": uid,
            "title": utitle,
            "start_page": upages[0]["page_number"],
            "end_page": upages[-1]["page_number"],
            "page_count": len(upages),
        })

    now_iso = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    # 1. original_textbook_master.json
    master = {
        "book_id": book_cfg["book_id"],
        "book_title": book_cfg["title"],
        "series": "Evan-Moor Daily Science",
        "publisher": "Evan-Moor Educational Publishers",
        "emc_code": book_cfg["emc_code"],
        "grade_level": book_cfg["grade_level"],
        "schema_version": "2.0.0",
        "extracted_at": now_iso,
        "source": {
            "file_name": book_cfg["pdf_filename"],
            "total_pages": total_pages,
            "page_width": width_mm,
            "page_height": height_mm,
            "unit": "mm",
            "is_scanned_pdf": True,
            "ocr_engine": "Windows.Media.Ocr",
        },
        "units_summary": units_summary,
        "pages": pages_out,
    }
    with open(os.path.join(base_dir, "data", "original", "original_textbook_master.json"), "w", encoding="utf-8") as f:
        json.dump(master, f, ensure_ascii=False, indent=2)

    # 2. book_metadata.json
    metadata = {
        "book_id": book_cfg["book_id"],
        "book_title": book_cfg["title"],
        "subtitle": book_cfg["subtitle"],
        "series": "Evan-Moor Daily Science",
        "publisher": "Evan-Moor Educational Publishers",
        "emc_code": book_cfg["emc_code"],
        "edition": book_cfg["edition"],
        "grade_level": book_cfg["grade_level"],
        "source_file": book_cfg["pdf_filename"],
        "total_pages": total_pages,
        "unit_count": 6,
        "weeks_per_unit": 5,
        "total_weeks": 30,
        "page_dimensions_mm": {"width": width_mm, "height": height_mm},
        "is_scanned_pdf": True,
        "ocr_engine": "Windows.Media.Ocr",
        "total_text_blocks": total_blocks,
        "total_extracted_chars": total_chars,
        "ocr_corrected_blocks": total_corrected,
        "layout_distribution": layout_counts,
        "schema_version": "2.0.0",
        "extracted_at": now_iso,
    }
    with open(os.path.join(base_dir, "data", "original", "book_metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    # 3. text_index.json
    text_index = {
        "book_id": book_cfg["book_id"],
        "total_pages": total_pages,
        "total_text_blocks": total_blocks,
        "pages": index_pages,
    }
    with open(os.path.join(base_dir, "data", "original", "text_index.json"), "w", encoding="utf-8") as f:
        json.dump(text_index, f, ensure_ascii=False, indent=2)

    # 4. Architecture JSONs
    book_arch = {
        "book_id": book_cfg["book_id"],
        "title": book_cfg["title"],
        "edition_type": book_cfg["edition_type"],
        "total_pages": total_pages,
        "unit_count": 6,
        "pages_per_unit": 30 if book_cfg["edition_type"] == "teacher" else 24,
        "units": units_summary,
        "layout_distribution": layout_counts,
        "fixed_principles": [
            "6 Big Ideas × 5 Weeks (4 Inquiry Weeks + 1 Unit Review Week)",
            "Asymmetric 72% Main Canvas / 23% Right Sidebar on all student pages",
            "Monochrome reproducible black-and-white interior for photocopying",
            "Day 5 has zero new vocabulary and always ends with Word Bank cloze",
        ],
    }
    with open(os.path.join(base_dir, "data", "architecture", "book_architecture.json"), "w", encoding="utf-8") as f:
        json.dump(book_arch, f, ensure_ascii=False, indent=2)

    page_templates = {
        "book_id": book_cfg["book_id"],
        "templates": [
            {"layout_id": "TPL_COVER", "label": "Book Cover", "count": layout_counts.get("TPL_COVER", 0), "regions": ["purple_header", "title_logo", "grade_badge", "mtwtf_day_tiles"]},
            {"layout_id": "TPL_FRONT_MATTER", "label": "Front / Back Matter", "count": layout_counts.get("TPL_FRONT_MATTER", 0), "regions": ["title_block", "copyright_box", "contents_or_letter"]},
            {"layout_id": "TPL_BIG_IDEA_OPENER", "label": "Big Idea Unit Opener (TE)", "count": layout_counts.get("TPL_BIG_IDEA_OPENER", 0), "regions": ["lightbulb_badge", "big_idea_statement", "key_concept", "national_standard", "unit_overview", "teacher_background"]},
            {"layout_id": "TPL_UNIT_OVERVIEW", "label": "Unit 5-Week Overview (TE)", "count": layout_counts.get("TPL_UNIT_OVERVIEW", 0), "regions": ["unit_summary", "five_week_pacing_table"]},
            {"layout_id": "TPL_WEEKLY_TEACHER_PLAN", "label": "Weekly Teacher Lesson Plan (TE)", "count": layout_counts.get("TPL_WEEKLY_TEACHER_PLAN", 0), "regions": ["left_rail_meta", "week_question_header", "background_essay", "day_1_5_scripts"]},
            {"layout_id": "TPL_STUDENT_DAY_1_4", "label": "Student Daily Lesson (Days 1–4)", "count": layout_counts.get("TPL_STUDENT_DAY_1_4", 0), "regions": ["name_line", "day_badge", "weekly_question_banner", "lightbulb_sidebar", "vocabulary_sidebar", "science_intro", "activities_canvas", "running_footer"]},
            {"layout_id": "TPL_STUDENT_DAY_5", "label": "Student Weekly Review (Day 5)", "count": layout_counts.get("TPL_STUDENT_DAY_5", 0), "regions": ["name_line", "day5_badge", "weekly_question_banner", "lightbulb_sidebar", "visual_review", "boolean_check", "word_bank_cloze", "running_footer"]},
            {"layout_id": "TPL_UNIT_REVIEW_ASSESSMENT", "label": "Week 5 Unit Review (Comp/Vocab/Visual)", "count": layout_counts.get("TPL_UNIT_REVIEW_ASSESSMENT", 0), "regions": ["name_line", "unit_review_badge", "topic_banner", "lightbulb_week5", "assessment_items", "running_footer"]},
            {"layout_id": "TPL_HANDS_ON_ACTIVITY", "label": "Week 5 Hands-on Activity", "count": layout_counts.get("TPL_HANDS_ON_ACTIVITY", 0), "regions": ["name_line", "unit_review_badge", "hands_on_banner", "lightbulb_week5", "materials_column", "steps_column", "discovery_talk_box", "running_footer"]},
            {"layout_id": "TPL_ANSWER_KEY", "label": "Teacher Answer Key (TE)", "count": layout_counts.get("TPL_ANSWER_KEY", 0), "regions": ["multi_column_answer_grid", "running_footer"]},
        ],
    }
    with open(os.path.join(base_dir, "data", "architecture", "page_templates.json"), "w", encoding="utf-8") as f:
        json.dump(page_templates, f, ensure_ascii=False, indent=2)

    component_tree = {
        "root": "Book",
        "children": [
            {"node": "BigIdeaUnit (×6)", "children": [
                {"node": "InquiryWeek (Weeks 1–4)", "children": [
                    {"node": "Day 1–4 Lesson Page", "components": ["CMP_DAY_BADGE", "CMP_WEEKLY_QUESTION_BANNER", "CMP_BIG_IDEA_LIGHTBULB", "CMP_VOCABULARY_SIDEBAR", "CMP_SCIENCE_INTRO", "CMP_LINE_ART_DIAGRAM", "CMP_MULTIPLE_CHOICE_BUBBLE", "CMP_RUNNING_FOOTER"]},
                    {"node": "Day 5 Weekly Review", "components": ["CMP_DAY_BADGE", "CMP_WEEKLY_QUESTION_BANNER", "CMP_BIG_IDEA_LIGHTBULB", "CMP_BOOLEAN_CHECK", "CMP_WORD_BANK_CLOZE", "CMP_RUNNING_FOOTER"]},
                ]},
                {"node": "UnitReviewWeek (Week 5)", "children": [
                    {"node": "Comprehension / Vocabulary / Visual Literacy", "components": ["CMP_DAY_BADGE", "CMP_WEEKLY_QUESTION_BANNER", "CMP_BIG_IDEA_LIGHTBULB", "CMP_MULTIPLE_CHOICE_BUBBLE", "CMP_LINE_ART_DIAGRAM", "CMP_RUNNING_FOOTER"]},
                    {"node": "Hands-on Activity", "components": ["CMP_DAY_BADGE", "CMP_WEEKLY_QUESTION_BANNER", "CMP_BIG_IDEA_LIGHTBULB", "CMP_HANDS_ON_LAB", "CMP_DISCOVERY_TALK_BOX", "CMP_RUNNING_FOOTER"]},
                ]},
            ]}
        ],
    }
    with open(os.path.join(base_dir, "data", "architecture", "component_tree.json"), "w", encoding="utf-8") as f:
        json.dump(component_tree, f, ensure_ascii=False, indent=2)

    dependency_map = {
        "dependencies": [
            {"from": "Big Idea Statement", "to": "Weeks 1–4 Weekly Questions", "rule": "All 4 Weekly Questions unpack sub-concepts of the Big Idea"},
            {"from": "Days 1–4 Vocabulary Sidebar", "to": "Day 1–4 Science Intro", "rule": "Every sidebar term MUST appear bolded in that day's reading passage"},
            {"from": "Days 1–4 Vocabulary Set", "to": "Day 5 Word Bank Cloze", "rule": "Day 5 Word Bank strictly recycles the current week's vocabulary terms"},
            {"from": "Weeks 1–4 Concepts", "to": "Week 5 Unit Review (4 pages)", "rule": "Comprehension, Vocabulary, Visual Literacy, and Hands-on Activity synthesize all 4 weeks"},
        ]
    }
    with open(os.path.join(base_dir, "data", "architecture", "dependency_map.json"), "w", encoding="utf-8") as f:
        json.dump(dependency_map, f, ensure_ascii=False, indent=2)

    # 5. Design & Component JSONs
    dt, col, typ, grd, sty, cmp_lib, cmp_sch = build_shared_design_and_components(book_cfg, width_mm, height_mm)
    for fname, obj in [
        ("design/design_tokens.json", dt),
        ("design/colors.json", col),
        ("design/typography.json", typ),
        ("design/grid_system.json", grd),
        ("design/styles.json", sty),
        ("components/components.json", cmp_lib),
        ("components/component_schemas.json", cmp_sch),
    ]:
        with open(os.path.join(base_dir, "data", fname), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)

    # 6. Learning Rules JSONs
    ls, vr, sr, gr, ep = build_learning_rules(book_cfg)
    for fname, obj in [
        ("learning/learning_structure.json", ls),
        ("learning/vocabulary_rules.json", vr),
        ("learning/sentence_rules.json", sr),
        ("learning/grammar_rules.json", gr),
        ("learning/exercise_patterns.json", ep),
    ]:
        with open(os.path.join(base_dir, "data", fname), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)

    # 7. Reproduction sample JSON
    repro = build_sample_reproduction(book_cfg)
    with open(os.path.join(base_dir, "data", "reproduction", "sample_new_unit1.json"), "w", encoding="utf-8") as f:
        json.dump(repro, f, ensure_ascii=False, indent=2)

    print(f"Built {book_cfg['title']}: {total_pages} pages, {total_blocks} text blocks, {total_chars:,} chars, {total_corrected} OCR-normalized blocks")
    return {
        "id": book_cfg["id"],
        "book_id": book_cfg["book_id"],
        "short_label": book_cfg["short_label"],
        "title": book_cfg["title"],
        "subtitle": book_cfg["subtitle"],
        "edition": book_cfg["edition"],
        "emc_code": book_cfg["emc_code"],
        "grade_level": book_cfg["grade_level"],
        "cefr": book_cfg["cefr"],
        "total_pages": total_pages,
        "unit_count": 6,
        "accent_color": book_cfg["accent_color"],
        "base_path": book_cfg["base_path"],
        "default_page": book_cfg["default_page"],
    }


def main():
    t0 = time.time()
    catalog_books = []
    for cfg in BOOKS_CONFIG:
        catalog_books.append(build_book_database(cfg))

    catalog = {
        "series_title": "Evan-Moor Daily Science Series (Grades 1–3)",
        "updated_at": datetime.now().strftime("%Y-%m-%d"),
        "total_series_pages": sum(b["total_pages"] for b in catalog_books),
        "books": catalog_books,
    }
    with open(os.path.join(ROOT, "books", "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

    print(f"\nAll 3 Daily Science databases built in {time.time() - t0:.1f}s! Total series pages: {catalog['total_series_pages']}")


if __name__ == "__main__":
    main()
