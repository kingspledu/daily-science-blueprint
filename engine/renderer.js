/**
 * engine/renderer.js
 * Renders Evan-Moor Daily Science reproduction JSON into exact edition-fidelity HTML.
 */
window.BlueprintRenderer = (function () {
  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatInlineBold(str) {
    return esc(str).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  }

  function renderLightbulbSidebar(bigIdeaNum, weekNum) {
    return `
      <div class="ds-sidebar-panel">
        <div class="ds-lightbulb">
          <div class="ds-lightbulb-arc">Daily Science</div>
          <div class="ds-lightbulb-big">Big</div>
          <div class="ds-lightbulb-sub">Idea ${esc(bigIdeaNum || 1)}</div>
        </div>
        <div class="ds-bulb-base"></div>
        <div class="ds-week-pill">WEEK ${esc(weekNum || 1)}</div>
      </div>
    `;
  }

  function renderHeader(pageObj) {
    const s = pageObj.slots || {};
    const dayParts = String(pageObj.day_label || "Day 1").split(" ");
    const badgeHtml = dayParts.length >= 2
      ? `<span>${esc(dayParts[0])}</span><span>${esc(dayParts.slice(1).join(" "))}</span>`
      : `<span>${esc(pageObj.day_label)}</span>`;

    return `
      <div class="ds-top-grid">
        <div>
          <div class="ds-name-line"><span>Name</span><span class="ds-name-rule"></span></div>
          <div class="ds-banner-wrap">
            <div class="ds-day-circle">${badgeHtml}</div>
            <div class="ds-question-frame">
              <div class="ds-eyebrow">${esc(s.eyebrow || "Weekly Question")}</div>
              <div class="ds-question-title">${esc(s.weekly_question || "")}</div>
            </div>
          </div>
        </div>
        ${renderLightbulbSidebar(pageObj.big_idea_number, pageObj.week_number)}
      </div>
    `;
  }

  function renderFooter(pageObj, emcCode) {
    const pNum = String(pageObj.page_id || "PAGE_001").replace("PAGE_", "");
    return `
      <div class="ds-footer">
        <div><strong>${parseInt(pNum, 10) || 1}</strong> &nbsp; <em>Big Idea ${esc(pageObj.big_idea_number || 1)} &bull; Week ${esc(pageObj.week_number || 1)}</em></div>
        <div>Daily Science &bull; ${esc(emcCode || "EMC 5011")} &bull; &copy; Evan-Moor Corp. (AI Blueprint Reproduction)</div>
      </div>
    `;
  }

  function renderDay1To4(pageObj, emcCode) {
    const s = pageObj.slots || {};
    const paras = String(s.science_intro || "")
      .split("\n")
      .filter(Boolean)
      .map((p) => `<p>${formatInlineBold(p)}</p>`)
      .join("");

    const vocabHtml = (s.vocabulary_items || [])
      .map(
        (v) => `
          <div class="ds-vocab-item">
            <span class="ds-vocab-term">${esc(v.term)}</span>
            <span class="ds-vocab-def">${esc(v.definition)}</span>
          </div>`
      )
      .join("");

    const actsHtml = (s.activities || [])
      .map((a) => {
        if (a.type === "visual_choice") {
          return `
            <div class="ds-activity-block">
              <div class="ds-activity-prompt">${esc(a.label)} ${esc(a.prompt)}</div>
              <div class="ds-choice-pills">
                ${(a.items || []).map((it) => `<span class="ds-choice-chip">${esc(it)}</span>`).join("")}
              </div>
            </div>`;
        }
        return `
          <div class="ds-activity-block">
            <div class="ds-activity-prompt">${esc(a.label)} ${esc(a.prompt)}</div>
            <ul class="ds-activity-list">
              ${(a.items || []).map((it) => `<li>${esc(it)}</li>`).join("")}
            </ul>
          </div>`;
      })
      .join("");

    return `
      <div class="ds-page">
        <div>
          ${renderHeader(pageObj)}
          <div class="ds-body-grid">
            <div>
              <div class="ds-intro-passage">${paras}</div>
              ${
                s.illustration_caption
                  ? `<div class="ds-illus-placeholder"><strong>[Line-Art Slot]</strong> <span>${esc(s.illustration_caption)}</span></div>`
                  : ""
              }
              ${actsHtml}
            </div>
            <div class="ds-vocab-rail">
              <div class="ds-vocab-title">Vocabulary</div>
              ${vocabHtml}
            </div>
          </div>
        </div>
        ${renderFooter(pageObj, emcCode)}
      </div>
    `;
  }

  function renderDay5(pageObj, emcCode) {
    const s = pageObj.slots || {};
    return `
      <div class="ds-page">
        <div>
          ${renderHeader(pageObj)}
          <div class="ds-body-full">
            <div class="ds-activity-block">
              <div class="ds-activity-prompt">${esc(s.visual_review_prompt || "1. Visual Review")}</div>
              <div class="ds-choice-pills">
                ${(s.visual_choices || []).map((c) => `<span class="ds-choice-chip">${esc(c)}</span>`).join("")}
              </div>
            </div>
            <div class="ds-activity-block">
              <div class="ds-activity-prompt">${esc(s.boolean_prompt || "2. Circle yes or no.")}</div>
              ${(s.boolean_items || [])
                .map(
                  (b) => `
                    <div class="ds-boolean-row">
                      <span>${esc(b.statement)}</span>
                      <span class="ds-boolean-opts">${esc(b.mode || "yes / no")}</span>
                    </div>`
                )
                .join("")}
            </div>
            <div class="ds-activity-block">
              <div class="ds-activity-prompt">3. Complete the sentences. Use the words in the box.</div>
              <div class="ds-wordbank-pill">
                ${(s.word_bank || []).map((w) => `<span>${esc(w)}</span>`).join("")}
              </div>
              <ul class="ds-activity-list">
                ${(s.cloze_sentences || []).map((c) => `<li>${esc(c)}</li>`).join("")}
              </ul>
            </div>
          </div>
        </div>
        ${renderFooter(pageObj, emcCode)}
      </div>
    `;
  }

  function renderHandsOn(pageObj, emcCode) {
    const s = pageObj.slots || {};
    return `
      <div class="ds-page">
        <div>
          ${renderHeader(pageObj)}
          <div class="ds-body-full">
            <div class="ds-intro-passage"><p>${esc(s.intro || "")}</p></div>
            <div class="ds-hands-on-split">
              <div class="ds-materials-col">
                <h4>What You Need</h4>
                <ul>
                  ${(s.materials || []).map((m) => `<li>${esc(m)}</li>`).join("")}
                </ul>
              </div>
              <div class="ds-steps-col">
                <ol>
                  ${(s.steps || []).map((st) => `<li>${esc(st)}</li>`).join("")}
                </ol>
              </div>
            </div>
            <div class="ds-discovery-box">
              <div class="ds-discovery-label">What Did You Discover?</div>
              <p style="margin: 10px 0 12px; font-size: 13px;">${esc(s.discovery_prompt || "")}</p>
              <div class="ds-talk-pill">Talk</div>
              <p style="margin: 4px 0 0; font-size: 12.5px;">${esc(s.talk_prompt || "")}</p>
            </div>
          </div>
        </div>
        ${renderFooter(pageObj, emcCode)}
      </div>
    `;
  }

  function renderPage(pageObj, emcCode) {
    if (!pageObj) return `<div class="ds-page"><p>No page selected.</p></div>`;
    if (pageObj.layout_id === "TPL_STUDENT_DAY_5") return renderDay5(pageObj, emcCode);
    if (pageObj.layout_id === "TPL_HANDS_ON_ACTIVITY") return renderHandsOn(pageObj, emcCode);
    return renderDay1To4(pageObj, emcCode);
  }

  return { renderPage };
})();
