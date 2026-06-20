/* ════════════════════════════════════════════════════════════════════════
   script.js — AI Music Generation
   Shared frontend logic: API helpers, toast notifications, status polling,
   and page-specific wiring for dataset / training / generator pages.
   ════════════════════════════════════════════════════════════════════════ */

// ─── Small fetch helpers ────────────────────────────────────────────────
async function postJSON(url, body) {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body || {}),
    });
    return await res.json();
  } catch (err) {
    console.error("Request failed:", url, err);
    return { success: false, message: "Network error — is the Flask server running?" };
  }
}

async function getJSON(url) {
  try {
    const res = await fetch(url);
    return await res.json();
  } catch (err) {
    console.error("Request failed:", url, err);
    return null;
  }
}

// ─── Toast notifications ────────────────────────────────────────────────
function showToast(message, type) {
  let container = document.getElementById("toast-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "toast-container";
    document.body.appendChild(container);
  }
  const toast = document.createElement("div");
  toast.className = "toast" + (type ? " " + type : "");
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transition = "opacity 0.3s ease";
    setTimeout(() => toast.remove(), 300);
  }, 4200);
}

// ─── Mobile nav toggle ──────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", () => links.classList.toggle("open"));
  }
});

// ─── Status polling engine ──────────────────────────────────────────────
// Polls /api/status every `intervalMs` and feeds the result into a
// status-panel DOM block. `onDone` and `onError` are optional callbacks
// fired once when the corresponding state is first reached.
class StatusPoller {
  constructor({ panelId, fillId, pctId, msgId, intervalMs = 1200, onDone, onError }) {
    this.panel = document.getElementById(panelId);
    this.fill = document.getElementById(fillId);
    this.pct = document.getElementById(pctId);
    this.msg = document.getElementById(msgId);
    this.intervalMs = intervalMs;
    this.onDone = onDone;
    this.onError = onError;
    this.timer = null;
    this.finished = false;
  }

  start() {
    this.finished = false;
    this.poll();
    this.timer = setInterval(() => this.poll(), this.intervalMs);
  }

  stop() {
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
  }

  async poll() {
    const data = await getJSON("/api/status");
    if (!data) return;
    this.render(data);

    if (!this.finished && (data.done || data.error)) {
      this.finished = true;
      this.stop();
      if (data.error && this.onError) this.onError(data);
      if (data.done && !data.error && this.onDone) this.onDone(data);
    }
  }

  render(data) {
    if (this.fill) this.fill.style.width = `${data.progress || 0}%`;
    if (this.pct) this.pct.textContent = `${data.progress || 0}%`;
    if (this.msg) this.msg.textContent = data.message || "";
    if (this.panel) {
      this.panel.classList.remove("error", "done");
      if (data.error) this.panel.classList.add("error");
      else if (data.done) this.panel.classList.add("done");
    }
  }
}

// ─── Range input live value display ─────────────────────────────────────
function wireRangeDisplay(rangeId, displayId, suffix) {
  const range = document.getElementById(rangeId);
  const display = document.getElementById(displayId);
  if (!range || !display) return;
  const update = () => { display.textContent = range.value + (suffix || ""); };
  range.addEventListener("input", update);
  update();
}

// ════════════════════════════════════════════════════════════════════════
//  Dataset page
// ════════════════════════════════════════════════════════════════════════
function initDatasetPage() {
  const btn = document.getElementById("create-dataset-btn");
  if (!btn) return;

  const poller = new StatusPoller({
    panelId: "dataset-status-panel",
    fillId: "dataset-progress-fill",
    pctId: "dataset-progress-pct",
    msgId: "dataset-status-msg",
    onDone: (data) => {
      showToast(data.message || "Dataset created successfully!", "success");
      btn.disabled = false;
      setTimeout(() => window.location.reload(), 1400);
    },
    onError: (data) => {
      showToast(data.message || "Dataset creation failed.", "error");
      btn.disabled = false;
    },
  });

  btn.addEventListener("click", async () => {
    btn.disabled = true;
    const panel = document.getElementById("dataset-status-panel");
    if (panel) panel.style.display = "block";
    const res = await postJSON("/api/create_dataset", {});
    if (!res.success) {
      showToast(res.message, "error");
      btn.disabled = false;
      return;
    }
    showToast(res.message, "success");
    poller.start();
  });
}

// ════════════════════════════════════════════════════════════════════════
//  Training page
// ════════════════════════════════════════════════════════════════════════
function initTrainingPage() {
  const btn = document.getElementById("start-training-btn");
  if (!btn) return;

  wireRangeDisplay("epochs-range", "epochs-value");
  wireRangeDisplay("batch-range", "batch-value");

  const poller = new StatusPoller({
    panelId: "training-status-panel",
    fillId: "training-progress-fill",
    pctId: "training-progress-pct",
    msgId: "training-status-msg",
    intervalMs: 1500,
    onDone: (data) => {
      showToast(data.message || "Training complete! Model saved.", "success");
      btn.disabled = false;
      btn.textContent = "Train Again";
      setTimeout(() => window.location.reload(), 1600);
    },
    onError: (data) => {
      showToast(data.message || "Training failed.", "error");
      btn.disabled = false;
      btn.textContent = "Start Training";
    },
  });

  btn.addEventListener("click", async () => {
    const epochsEl = document.getElementById("epochs-range");
    const batchEl = document.getElementById("batch-range");
    const epochs = epochsEl ? parseInt(epochsEl.value, 10) : 50;
    const batch_size = batchEl ? parseInt(batchEl.value, 10) : 64;

    btn.disabled = true;
    btn.textContent = "Training…";
    const panel = document.getElementById("training-status-panel");
    if (panel) panel.style.display = "block";

    const res = await postJSON("/api/train", { epochs, batch_size });
    if (!res.success) {
      showToast(res.message, "error");
      btn.disabled = false;
      btn.textContent = "Start Training";
      return;
    }
    showToast(res.message, "success");
    poller.start();
  });
}

// ════════════════════════════════════════════════════════════════════════
//  Generator page
// ════════════════════════════════════════════════════════════════════════
function initGeneratorPage() {
  const btn = document.getElementById("generate-btn");
  if (!btn) return;

  wireRangeDisplay("notes-range", "notes-value");
  wireRangeDisplay("temp-range", "temp-value");

  const poller = new StatusPoller({
    panelId: "generator-status-panel",
    fillId: "generator-progress-fill",
    pctId: "generator-progress-pct",
    msgId: "generator-status-msg",
    intervalMs: 1000,
    onDone: (data) => {
      showToast(data.message || "Music generated successfully!", "success");
      btn.disabled = false;
      btn.textContent = "Generate Music";
      setTimeout(() => { window.location.href = "/result"; }, 1200);
    },
    onError: (data) => {
      showToast(data.message || "Generation failed.", "error");
      btn.disabled = false;
      btn.textContent = "Generate Music";
    },
  });

  btn.addEventListener("click", async () => {
    if (btn.dataset.modelExists !== "true") {
      showToast("No trained model found. Please train the model first.", "error");
      return;
    }

    const notesEl = document.getElementById("notes-range");
    const tempEl = document.getElementById("temp-range");
    const num_notes = notesEl ? parseInt(notesEl.value, 10) : 200;
    const temperature = tempEl ? parseFloat(tempEl.value) : 1.0;

    btn.disabled = true;
    btn.textContent = "Generating…";
    const panel = document.getElementById("generator-status-panel");
    if (panel) panel.style.display = "block";

    const res = await postJSON("/api/generate", { num_notes, temperature });
    if (!res.success) {
      showToast(res.message, "error");
      btn.disabled = false;
      btn.textContent = "Generate Music";
      return;
    }
    showToast(res.message, "success");
    poller.start();
  });
}

// ════════════════════════════════════════════════════════════════════════
//  Result page
// ════════════════════════════════════════════════════════════════════════
function initResultPage() {
  const resetBtn = document.getElementById("reset-btn");
  if (!resetBtn) return;
  resetBtn.addEventListener("click", async () => {
    const res = await postJSON("/api/reset", {});
    if (res.success) {
      showToast("Status reset.", "success");
    } else {
      showToast(res.message || "Reset failed.", "error");
    }
  });
}

// ════════════════════════════════════════════════════════════════════════
//  Contact page (client-side only — no backend email sending configured)
// ════════════════════════════════════════════════════════════════════════
function initContactPage() {
  const form = document.getElementById("contact-form");
  if (!form) return;
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    showToast("Thanks! This is a demo form — no message was actually sent.", "success");
    form.reset();
  });
}

// ─── Boot ────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  initDatasetPage();
  initTrainingPage();
  initGeneratorPage();
  initResultPage();
  initContactPage();
});