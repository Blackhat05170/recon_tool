const form = document.getElementById("query-form");
const queryInput = document.getElementById("query-input");
const resultsList = document.getElementById("results-list");
const streamList = document.getElementById("stream-list");
const summaryText = document.getElementById("summary-text");
const resultsCaption = document.getElementById("results-caption");
const graphViewport = document.getElementById("graph-viewport");
const graphDetails = document.getElementById("graph-details");
const cardDetails = document.getElementById("card-details");
const planButton = document.getElementById("plan-button");
const exportJsonButton = document.getElementById("export-json");
const exportCsvButton = document.getElementById("export-csv");
const exportDotButton = document.getElementById("export-dot");
const progressBar = document.getElementById("progress-bar");
const modeButtons = Array.from(document.querySelectorAll(".mode-button"));
const imageModal = document.getElementById("image-modal");
const imageModalImg = document.getElementById("image-modal-img");
const imageModalCaption = document.getElementById("image-modal-caption");
const imageModalClose = document.getElementById("image-modal-close");

let latestReport = null;
let latestPlan = null;
let currentMode = "manual";
let zoomLevel = 1;
const FALLBACK_IMAGE = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240' viewBox='0 0 240 240'><rect width='240' height='240' fill='%2308111f'/><text x='50%' y='50%' dominant-baseline='middle' text-anchor='middle' fill='%2350c6ff' font-family='monospace' font-size='18'>NO PREVIEW</text></svg>";

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function badgeClass(level) {
  if (level === "HIGH") return "badge";
  if (level === "MEDIUM") return "badge medium";
  return "badge low";
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function setMode(mode) {
  currentMode = mode;
  for (const button of modeButtons) {
    button.classList.toggle("active", button.dataset.mode === mode);
  }
}

function resetPanels() {
  latestPlan = null;
  latestReport = null;
  streamList.innerHTML = "";
  resultsList.innerHTML = "";
  graphViewport.innerHTML = "";
  graphDetails.textContent = "Node details will appear here.";
  cardDetails.textContent = "Select a profile card to inspect its public details.";
  progressBar.style.width = "0%";
}

function addStreamItem(title, body, tone = "normal") {
  const item = document.createElement("article");
  item.className = "stream-item";
  item.innerHTML = `
    <div class="stream-head">
      <h3>${escapeHtml(title)}</h3>
      <span class="${tone === "warn" ? "badge medium" : "badge"}">${tone === "warn" ? "WAIT" : "LIVE"}</span>
    </div>
    <p>${escapeHtml(body)}</p>
  `;
  streamList.appendChild(item);
}

function openImageModal(url, caption) {
  if (!url) return;
  imageModalImg.src = url;
  imageModalImg.alt = caption;
  imageModalCaption.textContent = caption;
  imageModal.classList.remove("hidden");
}

function closeImageModal() {
  imageModal.classList.add("hidden");
  imageModalImg.src = "";
  imageModalCaption.textContent = "";
}

function renderCardDetails(result, heading = "Selected Profile") {
  const profile = result.profile || {};
  const media = result.media || {};
  const profileImage = media.profile_image?.url || "";
  const publicPostLinks = (media.public_post_links || [])
    .map((item) => `<li><a href="${escapeHtml(item)}" target="_blank" rel="noreferrer">${escapeHtml(item)}</a></li>`)
    .join("");
  const evidenceHtml = (result.evidence || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const limitationsHtml = (result.limitations || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const comparisons = (latestReport?.avatar_comparisons || []).filter((item) => item.image_a === profileImage || item.image_b === profileImage);
  const comparisonsHtml = comparisons
    .map((item) => `<li>${escapeHtml(item.platform_a)} vs ${escapeHtml(item.platform_b)}: ${escapeHtml(item.similarity_score)}% - ${escapeHtml(item.note)}</li>`)
    .join("");

  cardDetails.innerHTML = `
    <div class="detail-head">
      <h3>${escapeHtml(heading)}</h3>
      <span class="${badgeClass(result.confidence_level)}">${result.confidence_score}% ${result.confidence_level}</span>
    </div>
    ${profileImage ? `<button type="button" class="detail-image-button" data-image-url="${escapeHtml(profileImage)}" data-image-caption="${escapeHtml((profile.display_name || profile.username || result.source) + " - " + result.source)}"><img class="detail-image" src="${escapeHtml(profileImage)}" alt="Public profile preview" loading="lazy" onerror="this.src='${FALLBACK_IMAGE}'"></button>` : ""}
    <p><strong>Platform:</strong> ${escapeHtml(result.source)}</p>
    <p><strong>Username:</strong> ${escapeHtml(profile.username || "")}</p>
    <p><strong>Profile URL:</strong> ${result.url ? `<a href="${escapeHtml(result.url)}" target="_blank" rel="noreferrer">${escapeHtml(result.url)}</a>` : "N/A"}</p>
    ${profile.display_name ? `<p><strong>Display Name:</strong> ${escapeHtml(profile.display_name)}</p>` : ""}
    ${profile.bio ? `<p><strong>Bio:</strong> ${escapeHtml(profile.bio)}</p>` : ""}
    <p><strong>Explanation:</strong> ${escapeHtml(result.explanation)}</p>
    <strong>Evidence</strong>
    <ul>${evidenceHtml || "<li>No evidence lines recorded.</li>"}</ul>
    ${publicPostLinks ? `<strong>Public Post Links</strong><ul>${publicPostLinks}</ul>` : ""}
    ${comparisonsHtml ? `<strong>Avatar Similarity</strong><ul>${comparisonsHtml}</ul>` : ""}
    <strong>Limitations</strong>
    <ul>${limitationsHtml || "<li>No extra limitations.</li>"}</ul>
  `;

  const detailButton = cardDetails.querySelector(".detail-image-button");
  if (detailButton) {
    detailButton.addEventListener("click", () => {
      openImageModal(detailButton.dataset.imageUrl, detailButton.dataset.imageCaption);
    });
  }
}

function renderResults(report) {
  latestReport = report;
  summaryText.textContent = report.summary || "No summary available.";
  const profileCount = report.media?.public_profiles?.length || 0;
  const imageCount = report.media?.profile_images?.length || 0;
  resultsCaption.textContent = `${report.results.length} findings | ${report.high_confidence_findings.length} high confidence | ${profileCount} public profiles | ${imageCount} public images`;
  resultsList.innerHTML = "";

  if (!report.results || report.results.length === 0) {
    resultsList.innerHTML = "<div class='result-card'><p>No results found.</p></div>";
    cardDetails.textContent = "No public profile details available.";
    return;
  }

  for (const [index, result] of report.results.entries()) {
    const card = document.createElement("article");
    card.className = "result-card";
    const profile = result.profile || {};
    const media = result.media || {};
    const profileImage = media.profile_image && media.profile_image.url ? media.profile_image.url : "";
    const bioSnippet = (profile.bio || result.explanation || "").slice(0, 120);
    card.innerHTML = `
      <header class="card-header">
        <span class="card-platform">${escapeHtml(result.source)}</span>
        <span class="${badgeClass(result.confidence_level)}">${result.confidence_score}% ${result.confidence_level}</span>
      </header>
      <div class="card-body">
        <button type="button" class="card-image-button" ${profileImage ? `data-image-url="${escapeHtml(profileImage)}" data-image-caption="${escapeHtml((profile.display_name || profile.username || result.source) + " - " + result.source)}"` : "disabled"}>
          <img class="profile-thumb" src="${escapeHtml(profileImage || FALLBACK_IMAGE)}" alt="Public profile image for ${escapeHtml(result.source)}" loading="lazy" onerror="this.src='${FALLBACK_IMAGE}'">
        </button>
        <div class="profile-copy">
          <h3>${escapeHtml(profile.display_name || profile.username || result.source)}</h3>
          <p class="card-username">@${escapeHtml(profile.username || "")}</p>
          <p class="card-bio">${escapeHtml(bioSnippet)}</p>
          ${result.url ? `<a class="card-link" href="${escapeHtml(result.url)}" target="_blank" rel="noreferrer">Open public profile</a>` : ""}
        </div>
      </div>
      <div class="confidence-meter"><span style="width:${result.confidence_score}%"></span></div>
    `;

    card.addEventListener("mouseenter", () => renderCardDetails(result, "Quick Preview"));
    card.addEventListener("click", () => {
      document.querySelectorAll(".result-card.selected").forEach((item) => item.classList.remove("selected"));
      card.classList.add("selected");
      renderCardDetails(result, "Selected Profile");
    });

    const imageButton = card.querySelector(".card-image-button");
    if (imageButton && !imageButton.disabled) {
      imageButton.addEventListener("click", (event) => {
        event.stopPropagation();
        openImageModal(imageButton.dataset.imageUrl, imageButton.dataset.imageCaption);
      });
    }

    if (index === 0) {
      card.classList.add("selected");
    }

    resultsList.appendChild(card);
  }

  renderCardDetails(report.results[0], "Selected Profile");
}

function renderPlan(plan) {
  latestPlan = plan;
  summaryText.textContent = `${plan.mode.toUpperCase()} planning sequence`;
  streamList.innerHTML = "";
  resultsList.innerHTML = "";
  progressBar.style.width = "0%";

  for (const item of plan.steps || []) {
    addStreamItem(`Step ${item.step}: ${item.module}`, `${item.action}. ${item.reason}`, "warn");
  }
}

function attachDrag(group, node, viewport) {
  let dragging = false;

  group.addEventListener("mousedown", () => {
    dragging = true;
  });

  viewport.addEventListener("mousemove", (event) => {
    if (!dragging) return;
    const point = viewport.createSVGPoint();
    point.x = event.clientX;
    point.y = event.clientY;
    const transformed = point.matrixTransform(viewport.getScreenCTM().inverse());
    node.x = transformed.x;
    node.y = transformed.y;
    group.setAttribute("transform", `translate(${node.x}, ${node.y})`);
  });

  window.addEventListener("mouseup", () => {
    dragging = false;
  });
}

function edgeColor(edge) {
  if (edge.relationship.includes("DNS")) return "#50c6ff";
  if (edge.relationship.includes("username")) return "#5affb8";
  return "#ff59c7";
}

function renderGraph(graph) {
  graphViewport.innerHTML = "";
  graphDetails.textContent = "Node details will appear here.";

  if (!graph || !graph.nodes || graph.nodes.length === 0) {
    return;
  }

  const width = 820;
  const height = 540;
  const radius = Math.min(width, height) * 0.34;
  const centerX = width / 2;
  const centerY = height / 2;

  const nodes = graph.nodes.map((label, index) => {
    const angle = (Math.PI * 2 * index) / graph.nodes.length;
    return {
      label,
      x: centerX + Math.cos(angle) * radius,
      y: centerY + Math.sin(angle) * radius,
    };
  });

  const nodeMap = Object.fromEntries(nodes.map((node) => [node.label, node]));

  for (const edge of graph.edges || []) {
    const start = nodeMap[edge.from];
    const end = nodeMap[edge.to];
    if (!start || !end) continue;

    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("x1", start.x);
    line.setAttribute("y1", start.y);
    line.setAttribute("x2", end.x);
    line.setAttribute("y2", end.y);
    line.setAttribute("class", "edge");
    line.style.stroke = edgeColor(edge);
    line.style.opacity = "0.75";
    line.style.strokeWidth = edge.relationship.includes("resolved") ? "3" : "2";
    graphViewport.appendChild(line);
  }

  const svg = document.getElementById("graph-svg");
  for (const node of nodes) {
    const group = document.createElementNS("http://www.w3.org/2000/svg", "g");
    group.setAttribute("class", "node");
    group.setAttribute("transform", `translate(${node.x}, ${node.y})`);
    group.style.cursor = "grab";

    const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    circle.setAttribute("r", "18");
    circle.style.fill = "#08111f";
    circle.style.stroke = "#50c6ff";
    circle.style.filter = "drop-shadow(0 0 10px rgba(80,198,255,0.6))";

    const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
    text.setAttribute("x", "24");
    text.setAttribute("y", "4");
    text.textContent = node.label;

    group.appendChild(circle);
    group.appendChild(text);
    group.addEventListener("click", () => {
      graphDetails.textContent = node.label;
    });
    attachDrag(group, node, svg);
    graphViewport.appendChild(group);
  }
}

async function loadRecon(query) {
  const response = await fetch(`/api/recon?query=${encodeURIComponent(query)}`);
  const report = await response.json();
  renderResults(report);
  renderGraph(report.graph || {});
}

async function loadPlan(query) {
  const response = await fetch(`/api/plan?query=${encodeURIComponent(query)}`);
  const plan = await response.json();
  renderPlan(plan);
  graphViewport.innerHTML = "";
}

async function loadAutonomous(query) {
  resetPanels();
  addStreamItem("Autonomous Mode", "Classifying target and preparing recon sequence.", "warn");
  const response = await fetch(`/api/autonomous?query=${encodeURIComponent(query)}`);
  const payload = await response.json();
  const plan = payload.plan;
  const report = payload.report;

  latestPlan = plan;
  for (let index = 0; index < plan.steps.length; index += 1) {
    const item = plan.steps[index];
    progressBar.style.width = `${((index + 1) / Math.max(plan.steps.length, 1)) * 100}%`;
    addStreamItem(`Step ${item.step}: ${item.module}`, `${item.action}. ${item.reason}`);
    await sleep(220);
  }

  const logs = report.enrichment?.execution?.logs || [];
  for (const log of logs) {
    addStreamItem("Execution", log);
    await sleep(120);
  }

  renderResults(report);
  renderGraph(report.graph || {});
}

function exportText(filename, content, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function exportJson() {
  if (!latestReport && !latestPlan) return;
  exportText("black_recon.json", JSON.stringify(latestReport || latestPlan, null, 2), "application/json");
}

function exportCsv() {
  if (!latestReport || !latestReport.results) return;
  const rows = [["source", "url", "confidence_score", "confidence_level", "explanation"]];
  for (const result of latestReport.results) {
    rows.push([result.source, result.url, result.confidence_score, result.confidence_level, result.explanation]);
  }
  const csv = rows.map((row) => row.map((item) => `"${String(item).replaceAll('"', '""')}"`).join(",")).join("\n");
  exportText("black_recon.csv", csv, "text/csv");
}

function exportDot() {
  if (!latestReport || !latestReport.graph || !latestReport.graph.dot) return;
  exportText("black_recon.dot", latestReport.graph.dot, "text/plain");
}

document.getElementById("graph-svg").addEventListener("wheel", (event) => {
  event.preventDefault();
  zoomLevel += event.deltaY < 0 ? 0.1 : -0.1;
  zoomLevel = Math.max(0.5, Math.min(2.4, zoomLevel));
  graphViewport.setAttribute("transform", `scale(${zoomLevel})`);
});

modeButtons.forEach((button) => {
  button.addEventListener("click", () => setMode(button.dataset.mode));
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = queryInput.value.trim();
  if (!query) return;

  if (currentMode === "autonomous") {
    await loadAutonomous(query);
    return;
  }

  resetPanels();
  await loadRecon(query);
});

planButton.addEventListener("click", async () => {
  const query = queryInput.value.trim();
  if (!query) return;
  resetPanels();
  await loadPlan(query);
});

exportJsonButton.addEventListener("click", exportJson);
exportCsvButton.addEventListener("click", exportCsv);
exportDotButton.addEventListener("click", exportDot);
imageModalClose.addEventListener("click", closeImageModal);
imageModal.addEventListener("click", (event) => {
  if (event.target === imageModal) {
    closeImageModal();
  }
});
window.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeImageModal();
  }
});
