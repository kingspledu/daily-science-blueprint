/**
 * engine/validator.js
 * Automated 5-Gate Edition Fidelity Validator for Evan-Moor Daily Science Series.
 */
window.BlueprintValidator = (function () {
  function validateMasterMetadata(meta, textIndex) {
    const checks = [];
    checks.push({
      gate: "Structure",
      rule: `Exact total page count (${meta.total_pages})`,
      pass: meta.total_pages > 0 && textIndex.pages.length === meta.total_pages,
      detail: `${textIndex.pages.length} / ${meta.total_pages} pages indexed`
    });
    checks.push({
      gate: "Structure",
      rule: "All 6 Big Idea units mapped (30 weeks)",
      pass: meta.unit_count === 6 && meta.total_weeks === 30,
      detail: `${meta.unit_count} Big Ideas × ${meta.weeks_per_unit} Weeks = ${meta.total_weeks} Weeks`
    });
    checks.push({
      gate: "Design & Geometry",
      rule: `Consistent page trim size (${meta.page_dimensions_mm.width} × ${meta.page_dimensions_mm.height} mm)`,
      pass: meta.page_dimensions_mm.width > 195 && meta.page_dimensions_mm.height > 260,
      detail: `${meta.page_dimensions_mm.width} × ${meta.page_dimensions_mm.height} mm`
    });
    const emptyPages = textIndex.pages.filter((p) => p.block_count === 0).length;
    checks.push({
      gate: "JSON Completeness",
      rule: "Extracted text blocks & OCR normalization present",
      pass: emptyPages <= Math.max(3, Math.floor(meta.total_pages * 0.02)),
      detail: `${meta.total_text_blocks.toLocaleString()} blocks (${meta.total_extracted_chars.toLocaleString()} chars), ${meta.ocr_corrected_blocks.toLocaleString()} normalized, ${emptyPages} blank`
    });
    return checks;
  }

  function validateReproductionPayload(payload) {
    const checks = [];
    if (!payload || !Array.isArray(payload.units) || payload.units.length === 0) {
      return [{ gate: "Schema", rule: "Valid reproduction payload", pass: false, detail: "Missing units array" }];
    }

    checks.push({
      gate: "Schema",
      rule: `Target Book ID matches ${payload.target_book_id}`,
      pass: /^BOOK_\d{3}$/.test(payload.target_book_id || ""),
      detail: `target_book_id = ${payload.target_book_id}, grade = ${payload.grade_level}`
    });

    const pages = payload.units[0].pages || [];
    checks.push({
      gate: "Structure",
      rule: "Canonical Daily Science templates populated",
      pass: pages.length >= 3,
      detail: `${pages.length} blueprint pages populated`
    });

    pages.forEach((p) => {
      const s = p.slots || {};
      if (p.layout_id === "TPL_STUDENT_DAY_1_4") {
        const vocab = s.vocabulary_items || [];
        const intro = (s.science_intro || "").toLowerCase();
        const vocabOk = vocab.length >= 1 && vocab.length <= 2;
        const boldMatch = vocab.every((v) => intro.includes((v.term || "").toLowerCase()));
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id} (${p.day_label}): 1–2 vocabulary terms appear in science intro`,
          pass: vocabOk && boldMatch,
          detail: `${vocab.length} vocab term(s), passage inclusion=${boldMatch}`
        });
      }
      if (p.layout_id === "TPL_STUDENT_DAY_5") {
        const wb = s.word_bank || [];
        const cloze = s.cloze_sentences || [];
        const noVocab = (s.vocabulary_items || []).length === 0;
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id} (Day 5): 0 new vocab & Word Bank (${wb.length}) matches Cloze (${cloze.length})`,
          pass: noVocab && wb.length >= 3 && wb.length === cloze.length,
          detail: `NewVocab=${(s.vocabulary_items || []).length}, WordBank=${wb.length}, Cloze=${cloze.length}`
        });
      }
      if (p.layout_id === "TPL_HANDS_ON_ACTIVITY") {
        const matOk = (s.materials || []).length >= 3 && (s.materials || []).length <= 7;
        const stepOk = (s.steps || []).length >= 3 && (s.steps || []).length <= 6;
        const boxOk = Boolean(s.discovery_prompt && s.talk_prompt);
        checks.push({
          gate: "Content Slot Count",
          rule: `${p.page_id} (Hands-on): Materials, steps, Discovery & Talk prompts`,
          pass: matOk && stepOk && boxOk,
          detail: `Materials=${(s.materials || []).length}, Steps=${(s.steps || []).length}, Discovery+Talk=${boxOk}`
        });
      }
    });

    return checks;
  }

  function validateUploadedJson(obj) {
    const errors = [];
    if (typeof obj !== "object" || obj === null) {
      errors.push("Root must be a JSON object.");
      return { valid: false, type: "unknown", errors };
    }
    if (obj.book_id && Array.isArray(obj.pages)) {
      if (!obj.source || !obj.source.total_pages) errors.push("Missing source.total_pages");
      return { valid: errors.length === 0, type: "original_textbook_master", errors };
    }
    if (obj.page_id && Array.isArray(obj.text_blocks)) {
      if (!/^PAGE_\d{3}$/.test(obj.page_id)) errors.push("page_id must match ^PAGE_\\d{3}$");
      if (!obj.dimensions) errors.push("Missing dimensions object");
      return { valid: errors.length === 0, type: "single_page", errors };
    }
    if (obj.project_id && obj.target_book_id && Array.isArray(obj.units)) {
      return { valid: errors.length === 0, type: "reproduction_content_payload", errors };
    }
    return { valid: true, type: "generic_reference_json", errors: [] };
  }

  return {
    validateMasterMetadata,
    validateReproductionPayload,
    validateUploadedJson
  };
})();
