const textInput = document.getElementById("text-input");
const topNSelect = document.getElementById("top-n");
const ignoreStopWordsCheckbox = document.getElementById("ignore-stop-words");
const saveHistoryCheckbox = document.getElementById("save-history");
const saveHistoryWrap = document.getElementById("save-history-wrap");
const analyzeBtn = document.getElementById("analyze-btn");
const sampleBtn = document.getElementById("sample-btn");
const clearBtn = document.getElementById("clear-btn");
const fileInput = document.getElementById("file-input");
const exportCsvBtn = document.getElementById("export-csv-btn");
const wordFilterInput = document.getElementById("word-filter");

const userPill = document.getElementById("user-pill");
const loginLink = document.getElementById("login-link");
const logoutBtn = document.getElementById("logout-btn");
const statusBanner = document.getElementById("status-banner");

const topWordsContainer = document.getElementById("top-words-container");
const wordsTableBody = document.getElementById("words-table-body");
const historyContainer = document.getElementById("history-container");
const refreshHistoryBtn = document.getElementById("refresh-history-btn");

let lastResult = null;
let supabaseConfigured = false;

const SAMPLE_TEXT = `Python is an expressive, high-level programming language. Python makes text processing and word frequency analysis simple and fast. With FastAPI on the backend and Supabase for authentication and database storage, developers can build scalable web applications and deploy them effortlessly on Vercel.`;

function getToken() {
  return localStorage.getItem("wfc_token");
}

function showBanner(msg, type = "info") {
  statusBanner.textContent = msg;
  statusBanner.className = `alert alert-${type}`;
  statusBanner.classList.remove("hidden");
}

function hideBanner() {
  statusBanner.classList.add("hidden");
}

function updateAuthUI(user) {
  if (user && getToken()) {
    const label = user.user_metadata?.full_name || user.email || "Signed In";
    userPill.textContent = label;
    loginLink.classList.add("hidden");
    logoutBtn.classList.remove("hidden");
    saveHistoryWrap.classList.remove("hidden");
  } else {
    userPill.textContent = "Guest Mode";
    loginLink.classList.remove("hidden");
    logoutBtn.classList.add("hidden");
    saveHistoryWrap.classList.add("hidden");
  }
}

async function initSession() {
  try {
    const healthResp = await fetch("/api/health");
    const health = await healthResp.json();
    supabaseConfigured = Boolean(health.supabase_configured);
  } catch {
    supabaseConfigured = false;
  }

  const token = getToken();
  if (token && supabaseConfigured) {
    try {
      const resp = await fetch("/api/auth/me", {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (resp.ok) {
        const data = await resp.json();
        updateAuthUI(data.user);
        await loadHistory();
        return;
      }
      localStorage.removeItem("wfc_token");
      localStorage.removeItem("wfc_user");
    } catch {
      // Ignore network errors on startup
    }
  }

  updateAuthUI(null);
  if (!supabaseConfigured) {
    historyContainer.innerHTML =
      '<div class="empty-state">Configure <code>SUPABASE_URL</code> and <code>SUPABASE_ANON_KEY</code> in Vercel to enable cloud history.</div>';
  }
}

function renderStats(data) {
  document.getElementById("stat-total").textContent = data.total_words;
  document.getElementById("stat-unique").textContent = data.unique_words;
  document.getElementById("stat-sentences").textContent = data.sentence_count;
  document.getElementById("stat-chars").textContent = data.character_count;
  document.getElementById("stat-readtime").textContent = `${data.reading_time_seconds}s`;
}

function renderTopWords(topWords) {
  if (!topWords || topWords.length === 0) {
    topWordsContainer.innerHTML = '<div class="empty-state">No valid words found.</div>';
    exportCsvBtn.classList.add("hidden");
    return;
  }

  exportCsvBtn.classList.remove("hidden");
  const maxCount = topWords[0].count || 1;

  topWordsContainer.innerHTML = topWords
    .map((item) => {
      const widthPct = Math.max(6, Math.round((item.count / maxCount) * 100));
      return `
        <div class="bar-item">
          <div class="bar-meta">
            <span class="bar-word">${escapeHtml(item.word)}</span>
            <span><strong>${item.count}</strong> (${item.percentage}%)</span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width: ${widthPct}%"></div>
          </div>
        </div>
      `;
    })
    .join("");
}

function renderWordsTable(allWords, filterTerm = "") {
  const query = filterTerm.trim().toLowerCase();
  const filtered = query
    ? allWords.filter((item) => item.word.includes(query))
    : allWords;

  if (!filtered.length) {
    wordsTableBody.innerHTML =
      '<tr><td colspan="4" class="empty-state">No matching words found.</td></tr>';
    return;
  }

  wordsTableBody.innerHTML = filtered
    .map(
      (item, idx) => `
        <tr>
          <td>${idx + 1}</td>
          <td><span class="bar-word">${escapeHtml(item.word)}</span></td>
          <td>${item.count}</td>
          <td>${item.percentage}%</td>
        </tr>
      `
    )
    .join("");
}

async function runAnalysis() {
  const text = textInput.value.trim();
  if (!text) {
    showBanner("Please enter or upload some text before analyzing.", "error");
    return;
  }

  hideBanner();
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Analyzing...";

  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  try {
    const resp = await fetch("/api/analyze", {
      method: "POST",
      headers,
      body: JSON.stringify({
        text,
        top_n: Number(topNSelect.value),
        ignore_stop_words: ignoreStopWordsCheckbox.checked,
        save_history: Boolean(token && saveHistoryCheckbox.checked),
      }),
    });

    const data = await resp.json();
    if (!resp.ok) {
      throw new Error(data.detail || "Analysis failed.");
    }

    lastResult = data;
    renderStats(data);
    renderTopWords(data.top_words);
    renderWordsTable(data.all_words, wordFilterInput.value);

    if (data.saved_record) {
      await loadHistory();
    }
  } catch (err) {
    showBanner(err.message || "Failed to analyze text.", "error");
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "Analyze Text";
  }
}

async function loadHistory() {
  const token = getToken();
  if (!token || !supabaseConfigured) {
    return;
  }

  try {
    const resp = await fetch("/api/history", {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!resp.ok) return;
    const data = await resp.json();
    const items = data.items || [];

    if (!items.length) {
      historyContainer.innerHTML =
        '<div class="empty-state">No saved analyses yet. Run an analysis to save it!</div>';
      return;
    }

    historyContainer.innerHTML = items
      .map((item) => {
        const topPreview = (item.top_words || [])
          .slice(0, 3)
          .map((w) => `${w.word} (${w.count})`)
          .join(", ");
        const dateStr = new Date(item.created_at).toLocaleString();
        return `
          <div class="history-item">
            <div class="history-preview">${escapeHtml(item.text_preview)}</div>
            <div class="history-meta">
              <span>${item.total_words} words • Top: ${escapeHtml(topPreview || "—")}</span>
              <button type="button" class="btn btn-danger btn-sm" data-delete-id="${item.id}">Delete</button>
            </div>
            <div class="history-meta"><span>${dateStr}</span></div>
          </div>
        `;
      })
      .join("");
  } catch {
    // Ignore transient errors
  }
}

historyContainer.addEventListener("click", async (event) => {
  const btn = event.target.closest("[data-delete-id]");
  if (!btn) return;
  const recordId = btn.getAttribute("data-delete-id");
  const token = getToken();
  if (!token) return;

  btn.disabled = true;
  const resp = await fetch(`/api/history/${recordId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
  if (resp.ok) {
    await loadHistory();
  } else {
    btn.disabled = false;
  }
});

analyzeBtn.addEventListener("click", runAnalysis);

sampleBtn.addEventListener("click", () => {
  textInput.value = SAMPLE_TEXT;
  runAnalysis();
});

clearBtn.addEventListener("click", () => {
  textInput.value = "";
  lastResult = null;
  hideBanner();
  renderStats({
    total_words: 0,
    unique_words: 0,
    sentence_count: 0,
    character_count: 0,
    reading_time_seconds: 0,
  });
  topWordsContainer.innerHTML =
    '<div class="empty-state">Click <strong>Analyze Text</strong> to see the most frequent words.</div>';
  wordsTableBody.innerHTML =
    '<tr><td colspan="4" class="empty-state">No words analyzed yet.</td></tr>';
  exportCsvBtn.classList.add("hidden");
});

fileInput.addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  const content = await file.text();
  textInput.value = content;
  fileInput.value = "";
  runAnalysis();
});

wordFilterInput.addEventListener("input", () => {
  if (lastResult) {
    renderWordsTable(lastResult.all_words, wordFilterInput.value);
  }
});

exportCsvBtn.addEventListener("click", () => {
  if (!lastResult || !lastResult.all_words.length) return;
  const rows = ["word,count,percentage"];
  for (const item of lastResult.all_words) {
    rows.push(`"${item.word}",${item.count},${item.percentage}`);
  }
  const blob = new Blob([rows.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "word-frequency-results.csv";
  a.click();
  URL.revokeObjectURL(url);
});

logoutBtn.addEventListener("click", async () => {
  const token = getToken();
  if (token) {
    await fetch("/api/auth/logout", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    }).catch(() => {});
  }
  localStorage.removeItem("wfc_token");
  localStorage.removeItem("wfc_user");
  updateAuthUI(null);
  historyContainer.innerHTML =
    '<div class="empty-state"><a href="/login.html">Sign in</a> to save and view your past analyses.</div>';
});

refreshHistoryBtn.addEventListener("click", loadHistory);

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

initSession();
