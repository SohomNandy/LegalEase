// Vanilla JS Frontend for LegalEase
let activeLang = "auto";
let currentAnalysisId = null;
let currentReceiptId = null;
let recognition = null;
let mediaRecorder = null;
let audioChunks = [];
let audioPlayer = new Audio();

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initLangChips();
  initEventListeners();
  fetchStatus();
  fetchVoices();
  fetchManifest();
});

function initTabs() {
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
      btn.classList.add("active");
      const tabId = btn.getAttribute("data-tab");
      document.getElementById(tabId).classList.add("active");
    });
  });
}

function initLangChips() {
  document.querySelectorAll(".lang-chip").forEach(chip => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".lang-chip").forEach(c => c.classList.remove("active"));
      chip.classList.add("active");
      activeLang = chip.getAttribute("data-lang");
      fetchVoices(activeLang === "auto" ? "en" : activeLang);
    });
  });
}

async function fetchStatus() {
  try {
    const res = await fetch("/setup/status");
    const data = await res.json();
    const keySet = data.keys.GROQ_API_KEY === "set";
    const kbReady = data.kb.ready;

    const chipKey = document.getElementById("chip-key");
    chipKey.textContent = keySet ? "Groq Key: Set" : "Groq Key: Not Set";
    chipKey.className = keySet ? "chip chip-success" : "chip chip-warn";

    const chipKb = document.getElementById("chip-kb");
    chipKb.textContent = kbReady ? `KB Ready (${data.kb.constitution_records} recs)` : "KB: Empty";
    chipKb.className = kbReady ? "chip chip-success" : "chip chip-neutral";

    // Show banner if key missing
    const bannerContainer = document.getElementById("banner-container");
    if (!keySet) {
      bannerContainer.innerHTML = `
        <div class="banner">
          ⚠️ <strong>Key not set:</strong> Server-side transcription and legal reasoning are running in degraded mode. 
          Verified legal source search and browser speech typing continue to work fully without keys.
        </div>
      `;
    } else {
      bannerContainer.innerHTML = "";
    }
  } catch (err) {
    console.error("Status fetch error", err);
  }
}

async function fetchVoices(lang = "en") {
  try {
    const res = await fetch(`/voices?lang=${lang}`);
    const data = await res.json();
    const select = document.getElementById("voice-select");
    select.innerHTML = "";
    (data.voices || []).forEach(v => {
      const opt = document.createElement("option");
      opt.value = v.voice_id;
      opt.textContent = `${v.name} (${v.lang.toUpperCase()} - ${v.gender})`;
      select.appendChild(opt);
    });
  } catch (err) {
    console.error("Voices fetch error", err);
  }
}

async function fetchManifest() {
  try {
    const res = await fetch("/datasets/manual-manifest");
    const data = await res.json();
    const container = document.getElementById("manifest-table-container");
    let html = `<table style="width:100%; border-collapse: collapse; font-size:0.85rem;">
      <thead><tr style="text-align:left; border-bottom:1px solid #ccc;">
        <th>ID</th><th>Name</th><th>Status</th><th>Target Folder</th><th>URL</th>
      </tr></thead><tbody>`;
    (data.datasets || []).forEach(d => {
      html += `<tr style="border-bottom:1px solid #eee; padding:6px 0;">
        <td><strong>${d.id}</strong></td>
        <td>${d.name}</td>
        <td><span class="chip ${d.status === 'present' ? 'chip-success' : 'chip-neutral'}">${d.status}</span></td>
        <td><code>${d.folder}</code></td>
        <td><a href="${d.url}" target="_blank" rel="noopener">Open Source</a></td>
      </tr>`;
    });
    html += `</tbody></table>`;
    container.innerHTML = html;
  } catch (err) {
    console.error("Manifest error", err);
  }
}

function initEventListeners() {
  document.getElementById("submit-btn").addEventListener("click", () => {
    const text = document.getElementById("query-input").value.trim();
    if (text) analyzeIssue(text);
  });

  document.getElementById("mic-btn").addEventListener("click", toggleMic);

  document.getElementById("preview-voice-btn").addEventListener("click", () => {
    const voiceId = document.getElementById("voice-select").value;
    if (voiceId) {
      audioPlayer.src = `/voices/${voiceId}/sample`;
      audioPlayer.play();
    }
  });

  document.getElementById("tts-play-btn").addEventListener("click", async () => {
    const guidance = document.getElementById("guidance-text").textContent;
    const voiceId = document.getElementById("voice-select").value;
    const rate = parseFloat(document.getElementById("speed-slider").value);
    if (!guidance) return;
    try {
      const res = await fetch("/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: guidance,
          lang: activeLang === "auto" ? "en" : activeLang,
          voice_id: voiceId,
          user_id: "u_demo",
          speaking_rate: rate,
        }),
      });
      const data = await res.json();
      if (data.audio_url) {
        audioPlayer.src = data.audio_url;
        audioPlayer.play();
      }
    } catch (e) {
      console.error("TTS error", e);
    }
  });

  document.getElementById("tts-stop-btn").addEventListener("click", () => {
    audioPlayer.pause();
    audioPlayer.currentTime = 0;
  });

  document.getElementById("receipt-download-btn").addEventListener("click", async () => {
    if (!currentAnalysisId) return;
    try {
      const res = await fetch("/receipt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ analysis_id: currentAnalysisId }),
      });
      const data = await res.json();
      if (data.download_url) {
        window.open(data.download_url, "_blank");
      }
    } catch (e) {
      console.error("Receipt error", e);
    }
  });

  document.getElementById("search-btn").addEventListener("click", performSearch);
  document.getElementById("verify-art-btn").addEventListener("click", performArticleVerify);
  document.getElementById("bootstrap-btn").addEventListener("click", triggerBootstrap);
  document.getElementById("delete-data-btn").addEventListener("click", async () => {
    if (confirm("Are you sure you want to delete all stored data for this session?")) {
      await fetch("/users/u_demo/data", { method: "DELETE" });
      alert("All user data erased.");
    }
  });

  document.getElementById("speed-slider").addEventListener("input", (e) => {
    document.getElementById("speed-val").textContent = `${e.target.value}x`;
  });
}

async function analyzeIssue(text) {
  const submitBtn = document.getElementById("submit-btn");
  submitBtn.disabled = true;
  submitBtn.textContent = "Analyzing...";

  const consent = document.getElementById("consent-check").checked;

  try {
    const res = await fetch("/analyze-issue", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: "u_demo",
        text: text,
        input_lang: activeLang,
        output_lang: "same",
        consent_to_store: consent,
      }),
    });

    const data = await res.json();
    currentAnalysisId = data.analysis_id;

    const resultCard = document.getElementById("result-card");
    resultCard.classList.remove("hidden");

    document.getElementById("badge-lang").textContent = `Language: ${(data.reply_lang || 'en').toUpperCase()}`;
    document.getElementById("badge-status").textContent = data.status || "OK";

    document.getElementById("guidance-text").textContent = data.final_guidance_localized || data.final_guidance_en || data.message_localized || "No guidance available.";

    // Render Sources
    const sourcesContainer = document.getElementById("sources-list");
    sourcesContainer.innerHTML = "";
    (data.sources || []).forEach(s => {
      const div = document.createElement("div");
      div.className = "source-item";
      div.innerHTML = `
        <div class="source-title">[${(s.kind || 'source').toUpperCase()}] ${s.article_no ? 'Article ' + s.article_no : (s.case_title || s.record_id)}</div>
        <div>${s.excerpt || ''}</div>
        <div style="font-size:0.75rem; color:#666; margin-top:4px;">Provenance: ${s.source_repo || ''}@${s.revision || ''}</div>
      `;
      sourcesContainer.appendChild(div);
    });

    document.getElementById("currency-notice").textContent = data.currency_notice || "";
    document.getElementById("disclaimer-box").textContent = data.disclaimer_localized || data.disclaimer || "";

  } catch (err) {
    console.error("Analysis error", err);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Analyze Issue";
  }
}

async function performSearch() {
  const query = document.getElementById("search-input").value.trim();
  const target = document.getElementById("search-target").value;
  if (!query) return;

  const endpoint = target === "constitution" ? "/search/constitution" : "/search/cases";
  try {
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: query, mode: "hybrid", top_k: 5 }),
    });
    const data = await res.json();
    const container = document.getElementById("search-results");
    container.innerHTML = "";
    (data.results || []).forEach(r => {
      const div = document.createElement("div");
      div.className = "source-item";
      div.innerHTML = `
        <div class="source-title">${r.article_no ? 'Article ' + r.article_no + ' - ' + r.title : r.case_title + ' (' + r.year + ')'}</div>
        <div>${r.text}</div>
        <div style="font-size:0.75rem; color:#16a34a; font-weight:600; margin-top:4px;">Status: ${r.verification?.status || 'VERIFIED'} (Score: ${r.score})</div>
      `;
      container.appendChild(div);
    });
  } catch (e) {
    console.error("Search error", e);
  }
}

async function performArticleVerify() {
  const artNo = document.getElementById("verify-art-no").value.trim();
  const quote = document.getElementById("verify-claimed-text").value.trim();
  if (!artNo) return;

  try {
    const res = await fetch("/verify/article", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ article_no: artNo, claimed_text: quote || null }),
    });
    const data = await res.json();
    const container = document.getElementById("verify-result");
    container.innerHTML = `
      <div style="margin-top:10px; padding:10px; background:#f1f5f9; border-radius:4px;">
        <p><strong>Exists in Record Store:</strong> ${data.exists ? '✅ YES' : '❌ NO'}</p>
        <p><strong>Status:</strong> ${data.status}</p>
        ${data.quote_match?.checked ? `<p><strong>Verbatim Quote:</strong> ${data.quote_match.verbatim ? '✅ VERBATIM' : '❌ ALTERED/NOT MATCHED'} (Similarity: ${data.quote_match.similarity})</p>` : ''}
      </div>
    `;
  } catch (e) {
    console.error("Verify error", e);
  }
}

async function triggerBootstrap() {
  const btn = document.getElementById("bootstrap-btn");
  btn.disabled = true;
  const progressContainer = document.getElementById("progress-container");
  progressContainer.classList.remove("hidden");

  try {
    const res = await fetch("/setup/bootstrap", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ max_case_chunks: 500 }),
    });
    const data = await res.json();
    if (data.job_id) {
      pollJob(data.job_id);
    }
  } catch (e) {
    console.error("Bootstrap error", e);
    btn.disabled = false;
  }
}

function pollJob(jobId) {
  const interval = setInterval(async () => {
    try {
      const res = await fetch(`/setup/jobs/${jobId}`);
      const data = await res.json();
      document.getElementById("progress-bar-fill").style.width = `${data.percent}%`;
      document.getElementById("progress-text").textContent = `Job ${data.status}: ${data.percent}%`;

      const stepsContainer = document.getElementById("job-steps");
      stepsContainer.innerHTML = (data.steps || []).map(s => `
        <div style="font-size:0.8rem; margin:3px 0;">
          <strong>${s.name}:</strong> ${s.status} ${s.detail ? '(' + s.detail + ')' : ''} ${s.reason ? '[' + s.reason + ']' : ''}
        </div>
      `).join("");

      if (data.status === "succeeded" || data.status === "partial" || data.status === "failed") {
        clearInterval(interval);
        document.getElementById("bootstrap-btn").disabled = false;
        fetchStatus();
      }
    } catch (e) {
      clearInterval(interval);
      document.getElementById("bootstrap-btn").disabled = false;
    }
  }, 2000);
}

function toggleMic() {
  const micBtn = document.getElementById("mic-btn");
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;

  if (SpeechRec) {
    if (!recognition) {
      recognition = new SpeechRec();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = activeLang === "auto" ? "en-IN" : activeLang;
      recognition.onstart = () => {
        micBtn.classList.add("recording");
        micBtn.textContent = "Listening...";
      };
      recognition.onresult = (e) => {
        const transcript = e.results[0][0].transcript;
        document.getElementById("query-input").value = transcript;
        micBtn.classList.remove("recording");
        micBtn.textContent = "🎤 Speak";
      };
      recognition.onerror = () => {
        micBtn.classList.remove("recording");
        micBtn.textContent = "🎤 Speak";
      };
      recognition.onend = () => {
        micBtn.classList.remove("recording");
        micBtn.textContent = "🎤 Speak";
      };
    }
    recognition.start();
  } else {
    alert("Browser speech recognition not supported on this browser. You can type your query.");
  }
}
