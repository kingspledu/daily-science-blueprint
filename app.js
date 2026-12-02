/**
 * app.js
 * 13-Menu AI Reference Website Controller for Evan-Moor Daily Science Series (Grades 1–3).
 */
(async function () {
  const state = {
    catalog: null,
    activeBook: null,
    bundle: null,
    activeSection: "overview",
    selectedPageNum: 14,
    searchQuery: "",
    unitFilter: "ALL",
    typeFilter: "ALL",
    activeAiDoc: "AI_MASTER_REFERENCE.md"
  };

  const SECTION_META = {
    overview: ["01. Overview", "Series coverage, extraction metrics, and 3-book catalog"],
    original: ["02. Original Textbook", "Full-text search, page browser, and raw vs. normalized OCR viewer"],
    json: ["03. JSON Reference", "Inspect, validate, upload, and download structured JSON datasets"],
    architecture: ["04. Book Architecture", "6 Big Ideas × 5 Weeks macro structure and template distribution"],
    blueprint: ["05. Page Blueprint", "Interactive coordinate overlay (text blocks & image regions in mm)"],
    design: ["06. Design System", "Monochrome reproducible tokens, typography scale, and 2-column grid"],
    components: ["07. Component Library", "14 canonical Daily Science UI & pedagogical components"],
    learning: ["08. Learning Structure", "5-day inquiry cadence, Week 5 unit review, and science domains"],
    rules: ["09. Content Rules", "Grade-calibrated readability, vocabulary, sentence, and exercise constraints"],
    "ai-instructions": ["10. AI Instructions", "6 authoritative markdown manuals for PDF-free AI reproduction"],
    preview: ["11. Live Preview", "Side-by-side Original Scan vs. New-Theme AI Reproduced Edition"],
    validation: ["12. Validation", "5-Gate Automated Edition Fidelity Validator"],
    export: ["13. Export", "Download master JSON, per-page JSON, schemas, and reproduction packages"]
  };

  const viewContainer = document.getElementById("viewContainer");
  const viewTitle = document.getElementById("viewTitle");
  const viewSubtitle = document.getElementById("viewSubtitle");
  const topbarStats = document.getElementById("topbarStats");
  const bookPillList = document.getElementById("bookPillList");

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderBookPills() {
    bookPillList.innerHTML = state.catalog.books
      .map(
        (b) => `
        <button class="book-pill ${b.id === state.activeBook.id ? "active" : ""}" data-book-id="${b.id}">
          <span>${esc(b.short_label)}</span>
          <small>${b.total_pages} pp.</small>
        </button>`
      )
      .join("");

    bookPillList.querySelectorAll(".book-pill").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const target = state.catalog.books.find((x) => x.id === btn.dataset.bookId);
        if (target && target.id !== state.activeBook.id) {
          await switchBook(target);
        }
      });
    });
  }

  async function switchBook(book) {
    state.activeBook = book;
    state.selectedPageNum = book.default_page || 1;
    state.unitFilter = "ALL";
    state.typeFilter = "ALL";
    document.documentElement.style.setProperty("--accent", book.accent_color || "#6a1b78");
    renderBookPills();
    viewContainer.innerHTML = `<div class="loading-box">Loading ${esc(book.title)} (${book.total_pages} pages)...</div>`;
    state.bundle = await BlueprintLoader.loadCoreBundle(book.base_path);
    const m = state.bundle.metadata;
    topbarStats.textContent = `${book.emc_code} · ${m.total_pages} pp. · ${m.total_text_blocks.toLocaleString()} blocks`;
    document.getElementById("activeBookSub").textContent = `${book.title} · ${book.emc_code}`;
    await renderSection(state.activeSection);
  }

  function setSection(sec) {
    state.activeSection = sec;
    document.querySelectorAll(".nav-item").forEach((b) => {
      b.classList.toggle("active", b.dataset.section === sec);
    });
    const [t, sub] = SECTION_META[sec] || [sec, ""];
    viewTitle.textContent = t;
    viewSubtitle.textContent = sub;
    renderSection(sec);
  }

  async function renderSection(sec) {
    const b = state.bundle;
    const m = b.metadata;

    if (sec === "overview") {
      viewContainer.innerHTML = `
        <div class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-label">Active Edition</div>
            <div class="kpi-val">${esc(state.activeBook.short_label)}</div>
            <div class="kpi-sub">${esc(m.emc_code)} · ${esc(m.edition)}</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Pages Extracted</div>
            <div class="kpi-val">${m.total_pages} / ${m.total_pages}</div>
            <div class="kpi-sub">${m.page_dimensions_mm.width} × ${m.page_dimensions_mm.height} mm (100%)</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Structured Blocks</div>
            <div class="kpi-val">${m.total_text_blocks.toLocaleString()}</div>
            <div class="kpi-sub">${m.total_extracted_chars.toLocaleString()} chars · ${m.ocr_corrected_blocks.toLocaleString()} normalized</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Curriculum Spine</div>
            <div class="kpi-val">${m.unit_count} Big Ideas</div>
            <div class="kpi-sub">${m.total_weeks} Weeks (4 Inquiry + 1 Review / Unit)</div>
          </div>
        </div>

        <div class="card">
          <h3>Evan-Moor Daily Science Series Catalog (Total ${state.catalog.total_series_pages} Pages)</h3>
          <table class="data-table">
            <thead><tr><th>Book ID</th><th>Title</th><th>EMC Code</th><th>Edition Type</th><th>Pages</th><th>Units</th><th>Action</th></tr></thead>
            <tbody>
              ${state.catalog.books
                .map(
                  (bk) => `
                  <tr>
                    <td><code>${esc(bk.book_id)}</code></td>
                    <td><strong>${esc(bk.title)}</strong></td>
                    <td><span class="pill pill-purple">${esc(bk.emc_code)}</span></td>
                    <td>${esc(bk.edition)}</td>
                    <td>${bk.total_pages}</td>
                    <td>${bk.unit_count} Big Ideas</td>
                    <td><button class="btn btn-sm ${bk.id === state.activeBook.id ? "btn-primary" : "btn-secondary"} switch-bk-btn" data-id="${bk.id}">${bk.id === state.activeBook.id ? "Active" : "Switch"}</button></td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>

        <div class="card">
          <h3>Units &amp; Big Ideas (${esc(m.book_title)})</h3>
          <table class="data-table">
            <thead><tr><th>Unit ID</th><th>Title / Big Idea Statement</th><th>Pages</th><th>Count</th></tr></thead>
            <tbody>
              ${b.architecture.units
                .map(
                  (u) => `
                  <tr>
                    <td><code>${esc(u.unit_id)}</code></td>
                    <td>${esc(u.title)}</td>
                    <td>pp. ${u.start_page}–${u.end_page}</td>
                    <td>${u.page_count} pp.</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;
      viewContainer.querySelectorAll(".switch-bk-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          const target = state.catalog.books.find((x) => x.id === btn.dataset.id);
          if (target) await switchBook(target);
        });
      });
      return;
    }

    if (sec === "original") {
      const units = [...new Set(b.textIndex.pages.map((p) => p.unit_id))];
      const types = [...new Set(b.textIndex.pages.map((p) => p.page_type))];
      const matches = BlueprintLoader.searchIndex(b.textIndex, state.searchQuery, {
        unitId: state.unitFilter,
        pageType: state.typeFilter
      });
      const shown = matches.slice(0, 60);

      viewContainer.innerHTML = `
        <div class="card">
          <div style="display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
            <input id="origSearchInput" class="input-text" style="flex:1; min-width:220px;" placeholder="Search original textbook text (e.g. rock, butterfly, dolphin, vocabulary)..." value="${esc(state.searchQuery)}" />
            <select id="origUnitFilter" class="input-select">
              <option value="ALL">All Units</option>
              ${units.map((u) => `<option value="${u}" ${state.unitFilter === u ? "selected" : ""}>${u}</option>`).join("")}
            </select>
            <select id="origTypeFilter" class="input-select">
              <option value="ALL">All Page Types</option>
              ${types.map((t) => `<option value="${t}" ${state.typeFilter === t ? "selected" : ""}>${t}</option>`).join("")}
            </select>
            <span class="pill pill-purple">${matches.length} pages matched</span>
          </div>
        </div>

        <div class="card">
          <table class="data-table">
            <thead><tr><th>Page ID</th><th>Printed</th><th>Unit / Week / Day</th><th>Layout</th><th>Blocks</th><th>Extracted Text Excerpt</th><th>Inspect</th></tr></thead>
            <tbody>
              ${shown
                .map(
                  (p) => `
                  <tr>
                    <td><code>${esc(p.page_id)}</code></td>
                    <td>${esc(p.printed_page)}</td>
                    <td>${esc(p.unit_id)}${p.week_number ? ` · W${p.week_number}` : ""}${p.day_number ? ` D${p.day_number}` : ""}</td>
                    <td><span class="pill pill-gray">${esc(p.layout_id)}</span></td>
                    <td>${p.block_count}</td>
                    <td style="max-width:460px;">${esc((p.full_text || "").slice(0, 150))}${p.full_text.length > 150 ? "…" : ""}</td>
                    <td><button class="btn btn-secondary btn-sm inspect-pg-btn" data-pno="${p.page_number}">Blueprint</button></td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
          ${matches.length > 60 ? `<p class="muted" style="margin-top:10px;">Showing first 60 of ${matches.length} matching pages. Refine your search query to narrow results.</p>` : ""}
        </div>
      `;

      viewContainer.querySelector("#origSearchInput").addEventListener("input", (e) => {
        state.searchQuery = e.target.value;
        renderSection("original");
      });
      viewContainer.querySelector("#origUnitFilter").addEventListener("change", (e) => {
        state.unitFilter = e.target.value;
        renderSection("original");
      });
      viewContainer.querySelector("#origTypeFilter").addEventListener("change", (e) => {
        state.typeFilter = e.target.value;
        renderSection("original");
      });
      viewContainer.querySelectorAll(".inspect-pg-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.selectedPageNum = Number(btn.dataset.pno);
          setSection("blueprint");
        });
      });
      return;
    }

    if (sec === "json") {
      const datasets = [
        { label: "book_metadata.json", obj: b.metadata },
        { label: "book_architecture.json", obj: b.architecture },
        { label: "page_templates.json", obj: b.pageTemplates },
        { label: "design_tokens.json", obj: b.designTokens },
        { label: "components.json", obj: b.components },
        { label: "learning_structure.json", obj: b.learningStructure },
        { label: "sample_new_unit1.json", obj: b.sampleNewUnit }
      ];
      viewContainer.innerHTML = `
        <div class="grid-2">
          <div class="card">
            <h3>Inspect &amp; Download Core JSON Datasets</h3>
            <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:12px;">
              <select id="jsonDatasetSel" class="input-select" style="flex:1;">
                ${datasets.map((d, i) => `<option value="${i}">${d.label}</option>`).join("")}
              </select>
              <button class="btn btn-primary btn-sm" id="dlCurrentJsonBtn">Download JSON</button>
            </div>
            <pre class="code-box" id="jsonViewerPre">${esc(JSON.stringify(datasets[0].obj, null, 2))}</pre>
          </div>

          <div class="card">
            <h3>Upload &amp; Validate Custom JSON</h3>
            <p class="muted">Upload a page JSON, master JSON, or new-edition reproduction payload to validate against the Daily Science schema and register a version.</p>
            <input type="file" id="jsonUploadInput" accept=".json" style="margin-bottom:12px;" />
            <div id="uploadResultBox"></div>
            <h4 style="margin-top:18px;">Data Version History</h4>
            <ul id="versionList" style="padding-left:18px; font-size:12.5px;">
              ${BlueprintLoader.getVersions()
                .map((v) => `<li><strong>v${esc(v.version)}</strong> — ${esc(v.note)} <span class="muted">(${v.timestamp.slice(0, 19)})</span></li>`)
                .join("")}
            </ul>
          </div>
        </div>
      `;

      const sel = viewContainer.querySelector("#jsonDatasetSel");
      const pre = viewContainer.querySelector("#jsonViewerPre");
      sel.addEventListener("change", () => {
        pre.textContent = JSON.stringify(datasets[Number(sel.value)].obj, null, 2);
      });
      viewContainer.querySelector("#dlCurrentJsonBtn").addEventListener("click", () => {
        const d = datasets[Number(sel.value)];
        BlueprintLoader.downloadJson(d.obj, `${state.activeBook.id}_${d.label}`);
      });
      viewContainer.querySelector("#jsonUploadInput").addEventListener("change", async (e) => {
        const file = e.target.files[0];
        if (!file) return;
        const box = viewContainer.querySelector("#uploadResultBox");
        try {
          const parsed = JSON.parse(await file.text());
          const res = BlueprintValidator.validateUploadedJson(parsed);
          if (res.valid) {
            const ver = BlueprintLoader.registerUploadedJson(file.name, parsed);
            box.innerHTML = `<div class="pill pill-green">VALID (${esc(res.type)}) · Registered as v${esc(ver)}</div>`;
            pre.textContent = JSON.stringify(parsed, null, 2);
            document.getElementById("versionList").innerHTML = BlueprintLoader.getVersions()
              .map((v) => `<li><strong>v${esc(v.version)}</strong> — ${esc(v.note)}</li>`)
              .join("");
          } else {
            box.innerHTML = `<div class="pill pill-amber">INVALID: ${esc(res.errors.join("; "))}</div>`;
          }
        } catch (err) {
          box.innerHTML = `<div class="pill pill-amber">Parse error: ${esc(err.message)}</div>`;
        }
      });
      return;
    }

    if (sec === "architecture") {
      viewContainer.innerHTML = `
        <div class="card">
          <h3>Canonical Page Template Distribution (${esc(m.book_title)})</h3>
          <table class="data-table">
            <thead><tr><th>Layout ID</th><th>Template Name</th><th>Page Count</th><th>Structural Regions</th></tr></thead>
            <tbody>
              ${b.pageTemplates.templates
                .map(
                  (t) => `
                  <tr>
                    <td><code>${esc(t.layout_id)}</code></td>
                    <td><strong>${esc(t.label)}</strong></td>
                    <td>${t.count}</td>
                    <td>${t.regions.map((r) => `<span class="pill pill-gray" style="margin:2px;">${esc(r)}</span>`).join("")}</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
        <div class="grid-2">
          <div class="card">
            <h3>Cross-Page Dependency Rules</h3>
            <table class="data-table">
              <thead><tr><th>From</th><th>To</th><th>Rule</th></tr></thead>
              <tbody>
                ${b.dependencyMap.dependencies
                  .map((d) => `<tr><td><strong>${esc(d.from)}</strong></td><td>${esc(d.to)}</td><td>${esc(d.rule)}</td></tr>`)
                  .join("")}
              </tbody>
            </table>
          </div>
          <div class="card">
            <h3>Fixed Architectural Principles</h3>
            <ul>
              ${b.architecture.fixed_principles.map((p) => `<li style="margin-bottom:8px;">${esc(p)}</li>`).join("")}
            </ul>
          </div>
        </div>
      `;
      return;
    }

    if (sec === "blueprint") {
      const pageData = await BlueprintLoader.loadPage(state.selectedPageNum);
      const imgUrl = BlueprintLoader.resolvePath(pageData.source_image);
      const wMm = pageData.dimensions.width_mm || 210;
      const hMm = pageData.dimensions.height_mm || 280;

      viewContainer.innerHTML = `
        <div class="card">
          <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
            <button class="btn btn-secondary btn-sm" id="prevPgBtn">&larr; Prev</button>
            <label><strong>Page:</strong></label>
            <input type="number" id="pgNumInput" class="input-text" style="width:84px;" min="1" max="${m.total_pages}" value="${state.selectedPageNum}" />
            <span class="muted">of ${m.total_pages}</span>
            <button class="btn btn-secondary btn-sm" id="nextPgBtn">Next &rarr;</button>
            <span class="pill pill-purple">${esc(pageData.layout_id)}</span>
            <span class="pill pill-gray">${esc(pageData.unit_id)}${pageData.week_number ? ` · Week ${pageData.week_number}` : ""}${pageData.day_number ? ` · Day ${pageData.day_number}` : ""}</span>
            <button class="btn btn-primary btn-sm" id="dlSinglePageBtn" style="margin-left:auto;">Download ${esc(pageData.page_id)}.json</button>
          </div>
          <p class="muted" style="margin:8px 0 0;">${esc(pageData.pedagogical_purpose)}</p>
        </div>

        <div class="grid-2">
          <div class="card" style="text-align:center;">
            <div class="blueprint-stage">
              <img src="${imgUrl}" alt="${esc(pageData.page_id)}" />
              ${pageData.image_regions
                .map((r) => {
                  const left = (r.x_mm / wMm) * 100;
                  const top = (r.y_mm / hMm) * 100;
                  const width = (r.width_mm / wMm) * 100;
                  const height = (r.height_mm / hMm) * 100;
                  return `<div class="bbox-img-region" title="${esc(r.region_id)} (${esc(r.type)})" style="left:${left}%;top:${top}%;width:${width}%;height:${height}%;"></div>`;
                })
                .join("")}
              ${pageData.text_blocks
                .map((blk) => {
                  const left = (blk.position.x / wMm) * 100;
                  const top = (blk.position.y / hMm) * 100;
                  const width = (blk.position.width / wMm) * 100;
                  const height = (blk.position.height / hMm) * 100;
                  return `<div class="bbox-overlay" title="${esc(blk.block_id)} [${esc(blk.component_type)}]: ${esc(blk.normalized_text)}" style="left:${left}%;top:${top}%;width:${width}%;height:${height}%;"></div>`;
                })
                .join("")}
            </div>
            <div class="muted" style="margin-top:8px;">Purple boxes = Text Blocks (${pageData.text_blocks.length}) · Dashed blue = Image/Shaded Regions (${pageData.image_regions.length})</div>
          </div>

          <div class="card" style="max-height:760px; overflow:auto;">
            <h3>Extracted Text Blocks &amp; Coordinates (${pageData.text_blocks.length})</h3>
            <table class="data-table">
              <thead><tr><th>ID</th><th>Component / Fixed</th><th>Normalized Text (Raw OCR preserved)</th><th>Pos (mm)</th></tr></thead>
              <tbody>
                ${pageData.text_blocks
                  .map(
                    (blk) => `
                    <tr>
                      <td><code>${esc(blk.block_id)}</code></td>
                      <td><span class="pill ${blk.is_fixed ? "pill-gray" : "pill-purple"}">${esc(blk.component_type)}</span></td>
                      <td>
                        <div>${esc(blk.normalized_text)}</div>
                        ${blk.ocr_corrected ? `<div class="muted">Raw OCR: ${esc(blk.original_text)}</div>` : ""}
                      </td>
                      <td class="muted">${blk.position.x}, ${blk.position.y} (${blk.position.width}×${blk.position.height})</td>
                    </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;

      viewContainer.querySelector("#prevPgBtn").addEventListener("click", () => {
        if (state.selectedPageNum > 1) { state.selectedPageNum--; renderSection("blueprint"); }
      });
      viewContainer.querySelector("#nextPgBtn").addEventListener("click", () => {
        if (state.selectedPageNum < m.total_pages) { state.selectedPageNum++; renderSection("blueprint"); }
      });
      viewContainer.querySelector("#pgNumInput").addEventListener("change", (e) => {
        const v = Math.max(1, Math.min(m.total_pages, Number(e.target.value) || 1));
        state.selectedPageNum = v;
        renderSection("blueprint");
      });
      viewContainer.querySelector("#dlSinglePageBtn").addEventListener("click", () => {
        BlueprintLoader.downloadJson(pageData, `${state.activeBook.id}_${pageData.page_id.toLowerCase()}.json`);
      });
      return;
    }

    if (sec === "design") {
      viewContainer.innerHTML = `
        <div class="card">
          <h3>Interior Monochrome Reproducible Palette</h3>
          <div class="swatch-grid">
            ${b.colors.interior_palette
              .map(
                (c) => `
                <div class="swatch-card">
                  <div class="swatch-color" style="background:${c.hex};"></div>
                  <div class="swatch-meta">
                    <strong>${esc(c.name)}</strong><br/>
                    <code>${esc(c.hex)}</code> · <code>${esc(c.token)}</code><br/>
                    <span class="muted">${esc(c.usage)}</span>
                  </div>
                </div>`
              )
              .join("")}
          </div>
        </div>
        <div class="card">
          <h3>Cover Accent Palette</h3>
          <div class="swatch-grid">
            ${b.colors.cover_palette
              .map(
                (c) => `
                <div class="swatch-card">
                  <div class="swatch-color" style="background:${c.hex};"></div>
                  <div class="swatch-meta"><strong>${esc(c.name)}</strong><br/><code>${esc(c.hex)}</code></div>
                </div>`
              )
              .join("")}
          </div>
        </div>
        <div class="card">
          <h3>Typography Scale (Grade ${m.grade_level})</h3>
          <table class="data-table">
            <thead><tr><th>Style ID</th><th>Font Family</th><th>Size (pt)</th><th>Weight</th><th>Leading</th><th>Usage</th></tr></thead>
            <tbody>
              ${b.typography.styles
                .map(
                  (s) => `
                  <tr>
                    <td><code>${esc(s.style_id)}</code></td>
                    <td>${esc(s.family)}</td>
                    <td>${s.size_pt} pt</td>
                    <td>${s.weight}</td>
                    <td>${s.line_height}</td>
                    <td>${esc(s.usage)}</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;
      return;
    }

    if (sec === "components") {
      viewContainer.innerHTML = `
        <div class="grid-3">
          ${b.components.components
            .map(
              (c) => `
              <div class="card" style="margin-bottom:0;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                  <code>${esc(c.component_id)}</code>
                  <span class="pill pill-purple">${esc(c.category)}</span>
                </div>
                <h3 style="font-size:15px; margin-bottom:6px;">${esc(c.name)}</h3>
                <p class="muted" style="margin-bottom:10px;">${esc(c.description)}</p>
                <div style="font-size:12px;">
                  <strong>Slots:</strong>
                  <ul style="padding-left:16px; margin:4px 0 0;">
                    ${c.slots
                      .map(
                        (sl) =>
                          `<li><code>${esc(sl.slot_id)}</code> (${sl.mutable ? "Variable" : "Fixed"}) — ${esc(sl.constraints)}</li>`
                      )
                      .join("")}
                  </ul>
                </div>
              </div>`
            )
            .join("")}
        </div>
      `;
      return;
    }

    if (sec === "learning") {
      const ls = b.learningStructure;
      viewContainer.innerHTML = `
        <div class="card">
          <h3>5-Day Inquiry Micro-Cycle (Weeks 1–4 of Every Big Idea)</h3>
          <p class="muted">${esc(ls.curriculum_model)}</p>
          <table class="data-table">
            <thead><tr><th>Day</th><th>Pedagogical Role</th><th>New Vocabulary</th><th>Instructional Focus</th></tr></thead>
            <tbody>
              ${ls.weekly_cycle
                .map(
                  (d) => `
                  <tr>
                    <td><span class="pill pill-purple">Day ${d.day}</span></td>
                    <td><strong>${esc(d.role)}</strong></td>
                    <td>${esc(d.new_vocab)}</td>
                    <td>${esc(d.focus)}</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
        <div class="grid-2">
          <div class="card">
            <h3>Week 5 Unit Review Sequence</h3>
            <ol>${ls.unit_review_cycle.map((x) => `<li style="margin-bottom:6px;"><strong>${esc(x)}</strong></li>`).join("")}</ol>
          </div>
          <div class="card">
            <h3>Science Domains Covered</h3>
            <ul>${ls.science_domains.map((x) => `<li style="margin-bottom:6px;">${esc(x)}</li>`).join("")}</ul>
          </div>
        </div>
      `;
      return;
    }

    if (sec === "rules") {
      viewContainer.innerHTML = `
        <div class="grid-2">
          <div class="card">
            <h3>Vocabulary Rules (Grade ${m.grade_level})</h3>
            <pre class="code-box">${esc(JSON.stringify(b.vocabRules, null, 2))}</pre>
          </div>
          <div class="card">
            <h3>Sentence &amp; Readability Rules (Grade ${m.grade_level})</h3>
            <pre class="code-box">${esc(JSON.stringify(b.sentenceRules, null, 2))}</pre>
          </div>
          <div class="card">
            <h3>Grammar &amp; Prompt Rules</h3>
            <pre class="code-box">${esc(JSON.stringify(b.grammarRules, null, 2))}</pre>
          </div>
          <div class="card">
            <h3>Canonical Exercise Patterns</h3>
            <pre class="code-box">${esc(JSON.stringify(b.exercisePatterns, null, 2))}</pre>
          </div>
        </div>
      `;
      return;
    }

    if (sec === "ai-instructions") {
      const docs = [
        "AI_MASTER_REFERENCE.md",
        "BOOK_ARCHITECTURE.md",
        "PAGE_SPECIFICATIONS.md",
        "DESIGN_GUIDELINES.md",
        "CONTENT_GENERATION.md",
        "VALIDATION_RULES.md"
      ];
      const mdText = await BlueprintLoader.fetchText(`ai-reference/${state.activeAiDoc}`);
      viewContainer.innerHTML = `
        <div class="card">
          <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:14px;">
            ${docs
              .map(
                (d) =>
                  `<button class="btn btn-sm ${d === state.activeAiDoc ? "btn-primary" : "btn-secondary"} ai-doc-btn" data-doc="${d}">${d}</button>`
              )
              .join("")}
          </div>
          <pre class="code-box" style="max-height:680px; white-space:pre-wrap; background:#ffffff; color:#111827; border:1px solid #e5e7eb;">${esc(mdText)}</pre>
        </div>
      `;
      viewContainer.querySelectorAll(".ai-doc-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.activeAiDoc = btn.dataset.doc;
          renderSection("ai-instructions");
        });
      });
      return;
    }

    if (sec === "preview") {
      BlueprintPreview.mount(viewContainer, b, state.activeBook);
      return;
    }

    if (sec === "validation") {
      const metaChecks = BlueprintValidator.validateMasterMetadata(m, b.textIndex);
      const reproChecks = BlueprintValidator.validateReproductionPayload(b.sampleNewUnit);
      const all = [...metaChecks, ...reproChecks];
      const passCount = all.filter((c) => c.pass).length;

      viewContainer.innerHTML = `
        <div class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-label">Overall Status</div>
            <div class="kpi-val" style="color:${passCount === all.length ? "#16a34a" : "#d97706"};">${passCount} / ${all.length} PASS</div>
            <div class="kpi-sub">${esc(m.book_title)}</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Master Data Gates</div>
            <div class="kpi-val">${metaChecks.filter((c) => c.pass).length} / ${metaChecks.length}</div>
            <div class="kpi-sub">Structure, Geometry &amp; Completeness</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Reproduction Gates</div>
            <div class="kpi-val">${reproChecks.filter((c) => c.pass).length} / ${reproChecks.length}</div>
            <div class="kpi-sub">Fixed vs. Variable Slot Compliance</div>
          </div>
        </div>
        <div class="card">
          <h3>5-Gate Edition Fidelity Report</h3>
          <table class="data-table">
            <thead><tr><th>Status</th><th>Gate</th><th>Rule</th><th>Detail</th></tr></thead>
            <tbody>
              ${all
                .map(
                  (c) => `
                  <tr>
                    <td><span class="pill ${c.pass ? "pill-green" : "pill-amber"}">${c.pass ? "PASS" : "FAIL"}</span></td>
                    <td><strong>${esc(c.gate)}</strong></td>
                    <td>${esc(c.rule)}</td>
                    <td class="muted">${esc(c.detail)}</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;
      return;
    }

    if (sec === "export") {
      viewContainer.innerHTML = `
        <div class="grid-2">
          <div class="card">
            <h3>Export Active Book Datasets (${esc(m.book_title)})</h3>
            <p class="muted">Download machine-readable JSON files to feed directly into any external AI system without the original PDF.</p>
            <div style="display:flex; flex-direction:column; gap:10px; margin-top:14px;">
              <button class="btn btn-primary" id="expMasterBtn">Download Full Master JSON (original_textbook_master.json)</button>
              <button class="btn btn-secondary" id="expMetaBundleBtn">Download Meta-Architecture &amp; Design Bundle (.json)</button>
              <button class="btn btn-secondary" id="expReproBtn">Download Sample New-Edition Reproduction Payload (.json)</button>
            </div>
          </div>
          <div class="card">
            <h3>Series Catalog &amp; JSON Schemas</h3>
            <p class="muted">Download the 3-book series index or the 4 Draft-07 JSON Schema files.</p>
            <div style="display:flex; flex-direction:column; gap:10px; margin-top:14px;">
              <button class="btn btn-secondary" id="expCatalogBtn">Download Series Catalog (books/catalog.json)</button>
              <button class="btn btn-secondary" id="expPageSchemaBtn">Download Page Schema (page.schema.json)</button>
              <button class="btn btn-secondary" id="expContentSchemaBtn">Download Content Payload Schema (content.schema.json)</button>
            </div>
          </div>
        </div>
      `;

      viewContainer.querySelector("#expMasterBtn").addEventListener("click", async () => {
        const master = await BlueprintLoader.fetchJson("data/original/original_textbook_master.json");
        BlueprintLoader.downloadJson(master, `${state.activeBook.id}_original_textbook_master.json`);
      });
      viewContainer.querySelector("#expMetaBundleBtn").addEventListener("click", () => {
        BlueprintLoader.downloadJson(
          {
            book_id: m.book_id,
            architecture: b.architecture,
            page_templates: b.pageTemplates,
            design_tokens: b.designTokens,
            typography: b.typography,
            components: b.components,
            learning_structure: b.learningStructure
          },
          `${state.activeBook.id}_meta_blueprint_bundle.json`
        );
      });
      viewContainer.querySelector("#expReproBtn").addEventListener("click", () => {
        BlueprintLoader.downloadJson(b.sampleNewUnit, `${state.activeBook.id}_sample_reproduction.json`);
      });
      viewContainer.querySelector("#expCatalogBtn").addEventListener("click", () => {
        BlueprintLoader.downloadJson(state.catalog, "daily_science_series_catalog.json");
      });
      viewContainer.querySelector("#expPageSchemaBtn").addEventListener("click", async () => {
        const s = await BlueprintLoader.fetchJson("data/schemas/page.schema.json");
        BlueprintLoader.downloadJson(s, "page.schema.json");
      });
      viewContainer.querySelector("#expContentSchemaBtn").addEventListener("click", async () => {
        const s = await BlueprintLoader.fetchJson("data/schemas/content.schema.json");
        BlueprintLoader.downloadJson(s, "content.schema.json");
      });
    }
  }

  // Wire navigation
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => setSection(btn.dataset.section));
  });
  document.getElementById("quickPreviewBtn").addEventListener("click", () => setSection("preview"));

  // Boot
  try {
    state.catalog = await BlueprintLoader.loadCatalog();
    document.getElementById("sidebarPageStatus").textContent = `${state.catalog.total_series_pages} / ${state.catalog.total_series_pages} Series Pages`;
    await switchBook(state.catalog.books[0]);
  } catch (err) {
    viewContainer.innerHTML = `<div class="card"><h3>Failed to load database</h3><p>${esc(err.message)}</p></div>`;
  }
})();
