/**
 * engine/preview.js
 * Side-by-side Original Scanned Page vs. New-Theme AI Reproduction Live Preview + JSON Editor.
 */
window.BlueprintPreview = (function () {
  function mount(container, bundle, activeBook) {
    let payload = JSON.parse(JSON.stringify(bundle.sampleNewUnit));
    const pages = (payload.units && payload.units[0] && payload.units[0].pages) || [];
    let selectedIdx = 0;

    function render() {
      const pObj = pages[selectedIdx];
      const pageNum = parseInt(String(pObj.page_id || "PAGE_001").replace("PAGE_", ""), 10) || 1;
      const origImgPath = BlueprintLoader.resolvePath(
        `assets/original_pages/page_${String(pageNum).padStart(3, "0")}.jpg`
      );
      const checks = BlueprintValidator.validateReproductionPayload(payload);
      const passed = checks.filter((c) => c.pass).length;

      container.innerHTML = `
        <div class="card" style="margin-bottom:16px;">
          <div class="preview-toolbar">
            <div>
              <strong>New-Theme Reproduction:</strong> ${payload.new_theme}
              <span class="pill pill-purple" style="margin-left:8px;">${payload.target_book_id} · Grade ${payload.grade_level}</span>
              <span class="pill ${passed === checks.length ? "pill-green" : "pill-amber"}" style="margin-left:6px;">
                Validator: ${passed}/${checks.length} PASS
              </span>
            </div>
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
              <select id="previewPageSelect" class="input-select">
                ${pages
                  .map(
                    (pg, i) =>
                      `<option value="${i}" ${i === selectedIdx ? "selected" : ""}>${pg.page_id} · ${pg.day_label} (${pg.layout_id})</option>`
                  )
                  .join("")}
              </select>
              <button class="btn btn-secondary btn-sm" id="toggleJsonEditBtn">Edit Slot JSON</button>
              <button class="btn btn-secondary btn-sm" id="downloadReproBtn">Download JSON</button>
              <button class="btn btn-primary btn-sm" id="printPdfBtn">Print / Save PDF</button>
            </div>
          </div>
          <div id="jsonEditorWrap" style="display:none; margin-top:12px;">
            <textarea id="reproJsonTextarea" class="code-textarea" rows="12">${JSON.stringify(pObj, null, 2)}</textarea>
            <div style="margin-top:8px; display:flex; gap:8px; align-items:center;">
              <button class="btn btn-primary btn-sm" id="applyJsonEditBtn">Apply &amp; Re-Render</button>
              <span id="jsonEditStatus" class="muted"></span>
            </div>
          </div>
        </div>

        <div class="compare-grid">
          <div class="compare-pane">
            <div class="compare-pane-header">
              <span>Original Scanned Page (${pObj.page_id})</span>
              <span class="muted">Fixed Reference Geometry</span>
            </div>
            <div class="compare-pane-body">
              <img src="${origImgPath}" alt="Original ${pObj.page_id}" class="orig-scan-img" />
            </div>
          </div>

          <div class="compare-pane">
            <div class="compare-pane-header">
              <span>AI Reproduced Edition (${pObj.layout_id})</span>
              <span class="muted">New Science Content · Fixed Layout</span>
            </div>
            <div class="compare-pane-body" style="overflow-x:auto;">
              ${BlueprintRenderer.renderPage(pObj, activeBook.emc_code)}
            </div>
          </div>
        </div>
      `;

      container.querySelector("#previewPageSelect").addEventListener("change", (e) => {
        selectedIdx = Number(e.target.value);
        render();
      });

      container.querySelector("#toggleJsonEditBtn").addEventListener("click", () => {
        const wrap = container.querySelector("#jsonEditorWrap");
        wrap.style.display = wrap.style.display === "none" ? "block" : "none";
      });

      container.querySelector("#applyJsonEditBtn").addEventListener("click", () => {
        const statusEl = container.querySelector("#jsonEditStatus");
        try {
          const parsed = JSON.parse(container.querySelector("#reproJsonTextarea").value);
          pages[selectedIdx] = parsed;
          render();
        } catch (err) {
          statusEl.textContent = "JSON Error: " + err.message;
          statusEl.style.color = "#dc2626";
        }
      });

      container.querySelector("#downloadReproBtn").addEventListener("click", () => {
        BlueprintLoader.downloadJson(payload, `${payload.project_id.toLowerCase()}.json`);
      });

      container.querySelector("#printPdfBtn").addEventListener("click", () => {
        window.print();
      });
    }

    render();
  }

  return { mount };
})();
