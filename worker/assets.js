// Auto-generated static bundle for Cloudflare Workers
export const STATIC_INDEX_HTML = "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n  <meta charset=\"UTF-8\">\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n  <title>LegalEase - Multilingual Indian Legal Assistant</title>\n  <link rel=\"stylesheet\" href=\"/static/styles.css\">\n</head>\n<body>\n  <div id=\"app-root\">\n    <!-- Top Header -->\n    <header class=\"header\">\n      <div class=\"logo-area\">\n        <h1>⚖️ LegalEase</h1>\n        <p class=\"tagline\">Multilingual Indian Legal Assistant (RAG) · Zero-Hallucination Law</p>\n      </div>\n      <div class=\"status-bar\" id=\"status-bar\">\n        <span class=\"chip chip-warn\" id=\"chip-key\">Groq Key: Checking...</span>\n        <span class=\"chip chip-neutral\" id=\"chip-kb\">KB: Checking...</span>\n        <span class=\"chip chip-info\" id=\"chip-voice\">Voice: Ready</span>\n      </div>\n    </header>\n\n    <!-- Key Warning Banner -->\n    <div id=\"banner-container\" class=\"banner-container\"></div>\n\n    <main class=\"main-content\">\n      <!-- Navigation Tabs -->\n      <nav class=\"tabs\">\n        <button class=\"tab-btn active\" data-tab=\"tab-assistant\">💬 Legal Assistant</button>\n        <button class=\"tab-btn\" data-tab=\"tab-search\">🔍 Search & Verify</button>\n        <button class=\"tab-btn\" data-tab=\"tab-setup\">⚙️ Setup & Knowledge Base</button>\n      </nav>\n\n      <!-- TAB 1: Legal Assistant -->\n      <section id=\"tab-assistant\" class=\"tab-panel active\">\n        <!-- Language Selector -->\n        <div class=\"lang-row\">\n          <label class=\"section-label\">Select Input Language:</label>\n          <div class=\"lang-chips\" id=\"lang-chips\">\n            <button class=\"lang-chip active\" data-lang=\"auto\">Auto (স্বয়ংক্রিয়)</button>\n            <button class=\"lang-chip\" data-lang=\"en\">English</button>\n            <button class=\"lang-chip\" data-lang=\"hi\">हिन्दी</button>\n            <button class=\"lang-chip\" data-lang=\"bn\">বাংলা</button>\n            <button class=\"lang-chip\" data-lang=\"mr\">मराठी</button>\n            <button class=\"lang-chip\" data-lang=\"kn\">ಕನ್ನಡ</button>\n            <button class=\"lang-chip\" data-lang=\"ml\">മലയാളം</button>\n          </div>\n          <p class=\"hint-text\">Replies come back in the language you write or speak.</p>\n        </div>\n\n        <!-- Input Area -->\n        <div class=\"input-card\">\n          <div class=\"input-container\">\n            <textarea id=\"query-input\" rows=\"4\" placeholder=\"Describe your legal issue (e.g. 'Police detained me without giving grounds' or 'माझी जमीन जबरदस्तीने घेतली आहे')...\"></textarea>\n            <div class=\"input-actions\">\n              <button id=\"mic-btn\" class=\"mic-btn\" title=\"Click to speak\">🎤 Speak</button>\n              <button id=\"submit-btn\" class=\"btn btn-primary\">Analyze Issue</button>\n            </div>\n          </div>\n          <div id=\"transcript-confirm\" class=\"transcript-confirm hidden\">\n            <p><strong>Speech Transcript Detected:</strong></p>\n            <textarea id=\"edit-transcript\" rows=\"2\"></textarea>\n            <div class=\"confirm-actions\">\n              <button id=\"confirm-transcript-btn\" class=\"btn btn-sm btn-success\">Confirm & Analyze</button>\n              <button id=\"cancel-transcript-btn\" class=\"btn btn-sm btn-secondary\">Cancel</button>\n            </div>\n          </div>\n        </div>\n\n        <!-- Voice & Audio Settings -->\n        <div class=\"settings-strip\">\n          <div class=\"voice-picker\">\n            <label for=\"voice-select\">Voice:</label>\n            <select id=\"voice-select\"></select>\n            <button id=\"preview-voice-btn\" class=\"btn btn-sm\">Preview</button>\n            <button id=\"save-voice-btn\" class=\"btn btn-sm\">Save Preference</button>\n          </div>\n          <div class=\"rate-slider\">\n            <label for=\"speed-slider\">Speed: <span id=\"speed-val\">1.0x</span></label>\n            <input type=\"range\" id=\"speed-slider\" min=\"0.8\" max=\"1.25\" step=\"0.05\" value=\"1.0\">\n          </div>\n        </div>\n\n        <!-- Results Display -->\n        <div id=\"result-card\" class=\"result-card hidden\">\n          <div class=\"result-header\">\n            <h3>Legal Analysis & Verified Guidance</h3>\n            <div class=\"result-badges\">\n              <span id=\"badge-lang\" class=\"badge\">Language: EN</span>\n              <span id=\"badge-status\" class=\"badge badge-success\">VERIFIED</span>\n            </div>\n          </div>\n\n          <div id=\"guidance-text\" class=\"guidance-text\"></div>\n\n          <div class=\"audio-controls\">\n            <button id=\"tts-play-btn\" class=\"btn btn-secondary\">🔊 Read Aloud</button>\n            <button id=\"tts-stop-btn\" class=\"btn btn-secondary\">⏹ Stop</button>\n            <button id=\"receipt-download-btn\" class=\"btn btn-primary\">📄 Download Official PDF Receipt</button>\n          </div>\n\n          <!-- Verified Sources Panel -->\n          <div class=\"sources-panel\">\n            <h4>Verified Dataset Sources (Authoritative Grounding)</h4>\n            <div id=\"sources-list\" class=\"sources-list\"></div>\n            <p id=\"currency-notice\" class=\"currency-notice\"></p>\n          </div>\n\n          <div class=\"disclaimer-box\" id=\"disclaimer-box\"></div>\n        </div>\n      </section>\n\n      <!-- TAB 2: Search & Verify -->\n      <section id=\"tab-search\" class=\"tab-panel\">\n        <div class=\"card\">\n          <h3>Direct Legal Search (FTS5 Lexical & Hybrid RAG)</h3>\n          <p class=\"hint-text\">Search the Constitution and Case Precedents. Every result is verified for SHA-256 cryptographic integrity.</p>\n          <div class=\"search-form\">\n            <input type=\"text\" id=\"search-input\" placeholder=\"Search keywords (e.g. personal liberty, detention, Article 21)...\">\n            <select id=\"search-target\">\n              <option value=\"constitution\">Constitution Provisions</option>\n              <option value=\"cases\">Supreme Court Precedents</option>\n            </select>\n            <button id=\"search-btn\" class=\"btn btn-primary\">Search</button>\n          </div>\n          <div id=\"search-results\" class=\"search-results\"></div>\n        </div>\n\n        <div class=\"card\" style=\"margin-top: 20px;\">\n          <h3>Verify Citations & Quotes (Anti-Hallucination Tool)</h3>\n          <p class=\"hint-text\">Test whether an Article exists and whether a cited quote is verbatim.</p>\n          <div class=\"verify-form\">\n            <input type=\"text\" id=\"verify-art-no\" placeholder=\"Article No (e.g. 21, 22, 9999)\">\n            <input type=\"text\" id=\"verify-claimed-text\" placeholder=\"Claimed Quote (optional)\">\n            <button id=\"verify-art-btn\" class=\"btn btn-secondary\">Verify Article</button>\n          </div>\n          <div id=\"verify-result\" class=\"verify-result\"></div>\n        </div>\n      </section>\n\n      <!-- TAB 3: Setup & Knowledge Base -->\n      <section id=\"tab-setup\" class=\"tab-panel\">\n        <div class=\"card\">\n          <h3>Knowledge Base Initialization</h3>\n          <p>Bootstrap the database with one click: selects datasets, ingests authoritative Articles and Precedents, and configures embedding and TTS models.</p>\n          <div class=\"bootstrap-actions\">\n            <button id=\"bootstrap-btn\" class=\"btn btn-primary\">🚀 Set up knowledge base</button>\n            <button id=\"refresh-status-btn\" class=\"btn btn-secondary\">Check System Status</button>\n          </div>\n\n          <div id=\"progress-container\" class=\"progress-container hidden\">\n            <div class=\"progress-bar-bg\"><div id=\"progress-bar-fill\" class=\"progress-bar-fill\"></div></div>\n            <p id=\"progress-text\" class=\"progress-text\">Job running: 0%</p>\n            <div id=\"job-steps\" class=\"job-steps\"></div>\n          </div>\n        </div>\n\n        <!-- Manual Datasets Manifest -->\n        <div class=\"card\" style=\"margin-top: 20px;\">\n          <h3>Manual Dataset Manifest & Offline Downloads</h3>\n          <p class=\"hint-text\">If automatic download is unavailable or you prefer offline ingestion, download these files and click Ingest.</p>\n          <div id=\"manifest-table-container\"></div>\n          <div class=\"upload-section\">\n            <h4>Upload Dataset File Directly</h4>\n            <div class=\"upload-form\">\n              <input type=\"file\" id=\"upload-file\">\n              <input type=\"text\" id=\"upload-dataset-id\" placeholder=\"Dataset ID (e.g. L1, X2)\">\n              <select id=\"upload-kind\">\n                <option value=\"constitution\">Constitution</option>\n                <option value=\"cases\">Cases</option>\n              </select>\n              <input type=\"text\" id=\"upload-url\" placeholder=\"Source URL\">\n              <input type=\"text\" id=\"upload-license\" placeholder=\"License (e.g. MIT)\">\n              <button id=\"upload-submit-btn\" class=\"btn btn-primary\">Upload & Ingest</button>\n            </div>\n          </div>\n        </div>\n      </section>\n    </main>\n\n    <!-- Privacy & Compliance Footer -->\n    <footer class=\"footer\">\n      <div class=\"privacy-strip\">\n        <label>\n          <input type=\"checkbox\" id=\"consent-check\" checked>\n          I consent to storing anonymized English metadata for this session (DPDP Act compliant).\n        </label>\n        <button id=\"delete-data-btn\" class=\"btn btn-sm btn-danger\">Erase My Data</button>\n      </div>\n      <p class=\"copyright\">LegalEase · Designed for Bharat · Public Open Source Software</p>\n    </footer>\n  </div>\n  <script src=\"/static/app.js\"></script>\n</body>\n</html>\n";
export const STATIC_STYLES_CSS = ":root {\n  --primary: #1e3a8a;\n  --primary-light: #3b82f6;\n  --bg: #f8fafc;\n  --card-bg: #ffffff;\n  --text: #0f172a;\n  --text-muted: #64748b;\n  --border: #e2e8f0;\n  --success: #16a34a;\n  --warning: #ca8a04;\n  --danger: #dc2626;\n  --font-stack: \"Noto Sans\", \"Noto Sans Devanagari\", \"Noto Sans Bengali\", \"Noto Sans Kannada\", \"Noto Sans Malayalam\", system-ui, -apple-system, sans-serif;\n}\n\n* {\n  box-sizing: border-box;\n  margin: 0;\n  padding: 0;\n}\n\nbody {\n  font-family: var(--font-stack);\n  background-color: var(--bg);\n  color: var(--text);\n  line-height: 1.5;\n}\n\n#app-root {\n  max-width: 1080px;\n  margin: 0 auto;\n  padding: 20px 16px;\n  min-height: 100vh;\n  display: flex;\n  flex-direction: column;\n}\n\n.header {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  flex-wrap: wrap;\n  gap: 12px;\n  padding-bottom: 16px;\n  border-bottom: 2px solid var(--border);\n}\n\n.logo-area h1 {\n  font-size: 1.8rem;\n  color: var(--primary);\n  font-weight: 700;\n}\n\n.tagline {\n  font-size: 0.85rem;\n  color: var(--text-muted);\n}\n\n.status-bar {\n  display: flex;\n  gap: 8px;\n}\n\n.chip {\n  padding: 4px 10px;\n  border-radius: 9999px;\n  font-size: 0.75rem;\n  font-weight: 600;\n}\n\n.chip-success { background: #dcfce7; color: var(--success); }\n.chip-warn { background: #fef9c3; color: var(--warning); }\n.chip-info { background: #dbeafe; color: var(--primary-light); }\n.chip-neutral { background: #f1f5f9; color: var(--text-muted); }\n\n.banner-container {\n  margin: 12px 0;\n}\n\n.banner {\n  padding: 10px 14px;\n  background-color: #fef3c7;\n  border-left: 4px solid var(--warning);\n  color: #92400e;\n  border-radius: 4px;\n  font-size: 0.85rem;\n}\n\n.tabs {\n  display: flex;\n  gap: 8px;\n  margin-top: 16px;\n  border-bottom: 1px solid var(--border);\n}\n\n.tab-btn {\n  padding: 10px 18px;\n  background: none;\n  border: none;\n  border-bottom: 2px solid transparent;\n  cursor: pointer;\n  font-size: 0.95rem;\n  font-weight: 500;\n  color: var(--text-muted);\n}\n\n.tab-btn.active {\n  color: var(--primary);\n  border-bottom-color: var(--primary);\n  font-weight: 600;\n}\n\n.tab-panel {\n  display: none;\n  padding: 20px 0;\n}\n\n.tab-panel.active {\n  display: block;\n}\n\n.lang-row {\n  margin-bottom: 16px;\n}\n\n.section-label {\n  font-size: 0.85rem;\n  font-weight: 600;\n  color: var(--text-muted);\n  text-transform: uppercase;\n}\n\n.lang-chips {\n  display: flex;\n  flex-wrap: wrap;\n  gap: 8px;\n  margin-top: 8px;\n}\n\n.lang-chip {\n  padding: 6px 14px;\n  border: 1px solid var(--border);\n  background: var(--card-bg);\n  border-radius: 6px;\n  cursor: pointer;\n  font-size: 0.9rem;\n  transition: all 0.15s;\n}\n\n.lang-chip.active {\n  background: var(--primary);\n  color: #ffffff;\n  border-color: var(--primary);\n}\n\n.hint-text {\n  font-size: 0.8rem;\n  color: var(--text-muted);\n  margin-top: 6px;\n}\n\n.card {\n  background: var(--card-bg);\n  border: 1px solid var(--border);\n  border-radius: 8px;\n  padding: 20px;\n  box-shadow: 0 1px 3px rgba(0,0,0,0.05);\n}\n\n.input-card {\n  background: var(--card-bg);\n  border: 1px solid var(--border);\n  border-radius: 8px;\n  padding: 16px;\n}\n\n.input-container textarea {\n  width: 100%;\n  border: 1px solid var(--border);\n  border-radius: 6px;\n  padding: 12px;\n  font-size: 1rem;\n  font-family: inherit;\n  resize: vertical;\n}\n\n.input-actions {\n  display: flex;\n  justify-content: flex-end;\n  gap: 10px;\n  margin-top: 10px;\n}\n\n.btn {\n  padding: 8px 16px;\n  border-radius: 6px;\n  border: 1px solid transparent;\n  cursor: pointer;\n  font-size: 0.9rem;\n  font-weight: 500;\n  display: inline-flex;\n  align-items: center;\n  gap: 6px;\n}\n\n.btn-primary { background: var(--primary); color: #ffffff; }\n.btn-secondary { background: #f1f5f9; color: var(--text); border-color: var(--border); }\n.btn-success { background: var(--success); color: #ffffff; }\n.btn-danger { background: var(--danger); color: #ffffff; }\n.btn-sm { padding: 4px 10px; font-size: 0.8rem; }\n\n.mic-btn {\n  background: #f1f5f9;\n  border: 1px solid var(--border);\n  padding: 8px 16px;\n  border-radius: 6px;\n  cursor: pointer;\n  font-weight: 500;\n}\n\n.mic-btn.recording {\n  background: #fee2e2;\n  color: var(--danger);\n  border-color: var(--danger);\n  animation: pulse 1s infinite alternate;\n}\n\n@keyframes pulse {\n  from { opacity: 0.7; }\n  to { opacity: 1; }\n}\n\n.settings-strip {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  flex-wrap: wrap;\n  gap: 12px;\n  margin: 12px 0 20px 0;\n  padding: 10px 14px;\n  background: var(--card-bg);\n  border: 1px solid var(--border);\n  border-radius: 6px;\n  font-size: 0.85rem;\n}\n\n.voice-picker, .rate-slider {\n  display: flex;\n  align-items: center;\n  gap: 8px;\n}\n\nselect, input[type=\"text\"] {\n  padding: 6px 10px;\n  border: 1px solid var(--border);\n  border-radius: 4px;\n  font-family: inherit;\n}\n\n.result-card {\n  margin-top: 20px;\n  background: var(--card-bg);\n  border: 1px solid var(--border);\n  border-radius: 8px;\n  padding: 20px;\n}\n\n.result-header {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  border-bottom: 1px solid var(--border);\n  padding-bottom: 10px;\n}\n\n.badge {\n  font-size: 0.75rem;\n  padding: 3px 8px;\n  border-radius: 4px;\n  font-weight: 600;\n  background: #e2e8f0;\n}\n\n.badge-success { background: #dcfce7; color: var(--success); }\n\n.guidance-text {\n  margin: 16px 0;\n  font-size: 1.05rem;\n  line-height: 1.6;\n}\n\n.audio-controls {\n  display: flex;\n  gap: 10px;\n  margin-bottom: 16px;\n}\n\n.sources-panel {\n  background: #f8fafc;\n  border: 1px solid var(--border);\n  border-radius: 6px;\n  padding: 14px;\n  margin: 16px 0;\n}\n\n.sources-panel h4 {\n  font-size: 0.9rem;\n  margin-bottom: 10px;\n}\n\n.source-item {\n  background: #ffffff;\n  border: 1px solid var(--border);\n  border-radius: 4px;\n  padding: 10px;\n  margin-bottom: 8px;\n  font-size: 0.85rem;\n}\n\n.source-title {\n  font-weight: 600;\n  color: var(--primary);\n  margin-bottom: 4px;\n}\n\n.disclaimer-box {\n  font-size: 0.8rem;\n  color: var(--text-muted);\n  border-top: 1px solid var(--border);\n  padding-top: 10px;\n}\n\n.progress-container {\n  margin-top: 16px;\n}\n\n.progress-bar-bg {\n  width: 100%;\n  height: 10px;\n  background: var(--border);\n  border-radius: 5px;\n  overflow: hidden;\n}\n\n.progress-bar-fill {\n  height: 100%;\n  width: 0%;\n  background: var(--primary);\n  transition: width 0.3s;\n}\n\n.footer {\n  margin-top: auto;\n  padding-top: 24px;\n  border-top: 1px solid var(--border);\n  font-size: 0.85rem;\n  color: var(--text-muted);\n}\n\n.privacy-strip {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  flex-wrap: wrap;\n  gap: 10px;\n  margin-bottom: 8px;\n}\n\n.hidden { display: none !important; }\n";
export const STATIC_APP_JS = "// Vanilla JS Frontend for LegalEase\nlet activeLang = \"auto\";\nlet currentAnalysisId = null;\nlet currentReceiptId = null;\nlet recognition = null;\nlet mediaRecorder = null;\nlet audioChunks = [];\nlet audioPlayer = new Audio();\n\ndocument.addEventListener(\"DOMContentLoaded\", () => {\n  initTabs();\n  initLangChips();\n  initEventListeners();\n  fetchStatus();\n  fetchVoices();\n  fetchManifest();\n});\n\nfunction initTabs() {\n  document.querySelectorAll(\".tab-btn\").forEach(btn => {\n    btn.addEventListener(\"click\", () => {\n      document.querySelectorAll(\".tab-btn\").forEach(b => b.classList.remove(\"active\"));\n      document.querySelectorAll(\".tab-panel\").forEach(p => p.classList.remove(\"active\"));\n      btn.classList.add(\"active\");\n      const tabId = btn.getAttribute(\"data-tab\");\n      document.getElementById(tabId).classList.add(\"active\");\n    });\n  });\n}\n\nfunction initLangChips() {\n  document.querySelectorAll(\".lang-chip\").forEach(chip => {\n    chip.addEventListener(\"click\", () => {\n      document.querySelectorAll(\".lang-chip\").forEach(c => c.classList.remove(\"active\"));\n      chip.classList.add(\"active\");\n      activeLang = chip.getAttribute(\"data-lang\");\n      fetchVoices(activeLang === \"auto\" ? \"en\" : activeLang);\n    });\n  });\n}\n\nasync function fetchStatus() {\n  try {\n    const res = await fetch(\"/setup/status\");\n    const data = await res.json();\n    const keySet = data.keys.GROQ_API_KEY === \"set\";\n    const kbReady = data.kb.ready;\n\n    const chipKey = document.getElementById(\"chip-key\");\n    chipKey.textContent = keySet ? \"Groq Key: Set\" : \"Groq Key: Not Set\";\n    chipKey.className = keySet ? \"chip chip-success\" : \"chip chip-warn\";\n\n    const chipKb = document.getElementById(\"chip-kb\");\n    chipKb.textContent = kbReady ? `KB Ready (${data.kb.constitution_records} recs)` : \"KB: Empty\";\n    chipKb.className = kbReady ? \"chip chip-success\" : \"chip chip-neutral\";\n\n    // Show banner if key missing\n    const bannerContainer = document.getElementById(\"banner-container\");\n    if (!keySet) {\n      bannerContainer.innerHTML = `\n        <div class=\"banner\">\n          ⚠️ <strong>Key not set:</strong> Server-side transcription and legal reasoning are running in degraded mode. \n          Verified legal source search and browser speech typing continue to work fully without keys.\n        </div>\n      `;\n    } else {\n      bannerContainer.innerHTML = \"\";\n    }\n  } catch (err) {\n    console.error(\"Status fetch error\", err);\n  }\n}\n\nasync function fetchVoices(lang = \"en\") {\n  try {\n    const res = await fetch(`/voices?lang=${lang}`);\n    const data = await res.json();\n    const select = document.getElementById(\"voice-select\");\n    select.innerHTML = \"\";\n    (data.voices || []).forEach(v => {\n      const opt = document.createElement(\"option\");\n      opt.value = v.voice_id;\n      opt.textContent = `${v.name} (${v.lang.toUpperCase()} - ${v.gender})`;\n      select.appendChild(opt);\n    });\n  } catch (err) {\n    console.error(\"Voices fetch error\", err);\n  }\n}\n\nasync function fetchManifest() {\n  try {\n    const res = await fetch(\"/datasets/manual-manifest\");\n    const data = await res.json();\n    const container = document.getElementById(\"manifest-table-container\");\n    let html = `<table style=\"width:100%; border-collapse: collapse; font-size:0.85rem;\">\n      <thead><tr style=\"text-align:left; border-bottom:1px solid #ccc;\">\n        <th>ID</th><th>Name</th><th>Status</th><th>Target Folder</th><th>URL</th>\n      </tr></thead><tbody>`;\n    (data.datasets || []).forEach(d => {\n      html += `<tr style=\"border-bottom:1px solid #eee; padding:6px 0;\">\n        <td><strong>${d.id}</strong></td>\n        <td>${d.name}</td>\n        <td><span class=\"chip ${d.status === 'present' ? 'chip-success' : 'chip-neutral'}\">${d.status}</span></td>\n        <td><code>${d.folder}</code></td>\n        <td><a href=\"${d.url}\" target=\"_blank\" rel=\"noopener\">Open Source</a></td>\n      </tr>`;\n    });\n    html += `</tbody></table>`;\n    container.innerHTML = html;\n  } catch (err) {\n    console.error(\"Manifest error\", err);\n  }\n}\n\nfunction initEventListeners() {\n  document.getElementById(\"submit-btn\").addEventListener(\"click\", () => {\n    const text = document.getElementById(\"query-input\").value.trim();\n    if (text) analyzeIssue(text);\n  });\n\n  document.getElementById(\"mic-btn\").addEventListener(\"click\", toggleMic);\n\n  document.getElementById(\"preview-voice-btn\").addEventListener(\"click\", () => {\n    const voiceId = document.getElementById(\"voice-select\").value;\n    if (voiceId) {\n      audioPlayer.src = `/voices/${voiceId}/sample`;\n      audioPlayer.play();\n    }\n  });\n\n  document.getElementById(\"tts-play-btn\").addEventListener(\"click\", async () => {\n    const guidance = document.getElementById(\"guidance-text\").textContent;\n    const voiceId = document.getElementById(\"voice-select\").value;\n    const rate = parseFloat(document.getElementById(\"speed-slider\").value);\n    if (!guidance) return;\n    try {\n      const res = await fetch(\"/tts\", {\n        method: \"POST\",\n        headers: { \"Content-Type\": \"application/json\" },\n        body: JSON.stringify({\n          text: guidance,\n          lang: activeLang === \"auto\" ? \"en\" : activeLang,\n          voice_id: voiceId,\n          user_id: \"u_demo\",\n          speaking_rate: rate,\n        }),\n      });\n      const data = await res.json();\n      if (data.audio_url) {\n        audioPlayer.src = data.audio_url;\n        audioPlayer.play();\n      }\n    } catch (e) {\n      console.error(\"TTS error\", e);\n    }\n  });\n\n  document.getElementById(\"tts-stop-btn\").addEventListener(\"click\", () => {\n    audioPlayer.pause();\n    audioPlayer.currentTime = 0;\n  });\n\n  document.getElementById(\"receipt-download-btn\").addEventListener(\"click\", async () => {\n    if (!currentAnalysisId) return;\n    try {\n      const res = await fetch(\"/receipt\", {\n        method: \"POST\",\n        headers: { \"Content-Type\": \"application/json\" },\n        body: JSON.stringify({ analysis_id: currentAnalysisId }),\n      });\n      const data = await res.json();\n      if (data.download_url) {\n        window.open(data.download_url, \"_blank\");\n      }\n    } catch (e) {\n      console.error(\"Receipt error\", e);\n    }\n  });\n\n  document.getElementById(\"search-btn\").addEventListener(\"click\", performSearch);\n  document.getElementById(\"verify-art-btn\").addEventListener(\"click\", performArticleVerify);\n  document.getElementById(\"bootstrap-btn\").addEventListener(\"click\", triggerBootstrap);\n  document.getElementById(\"delete-data-btn\").addEventListener(\"click\", async () => {\n    if (confirm(\"Are you sure you want to delete all stored data for this session?\")) {\n      await fetch(\"/users/u_demo/data\", { method: \"DELETE\" });\n      alert(\"All user data erased.\");\n    }\n  });\n\n  document.getElementById(\"speed-slider\").addEventListener(\"input\", (e) => {\n    document.getElementById(\"speed-val\").textContent = `${e.target.value}x`;\n  });\n}\n\nasync function analyzeIssue(text) {\n  const submitBtn = document.getElementById(\"submit-btn\");\n  submitBtn.disabled = true;\n  submitBtn.textContent = \"Analyzing...\";\n\n  const consent = document.getElementById(\"consent-check\").checked;\n\n  try {\n    const res = await fetch(\"/analyze-issue\", {\n      method: \"POST\",\n      headers: { \"Content-Type\": \"application/json\" },\n      body: JSON.stringify({\n        user_id: \"u_demo\",\n        text: text,\n        input_lang: activeLang,\n        output_lang: \"same\",\n        consent_to_store: consent,\n      }),\n    });\n\n    const data = await res.json();\n    currentAnalysisId = data.analysis_id;\n\n    const resultCard = document.getElementById(\"result-card\");\n    resultCard.classList.remove(\"hidden\");\n\n    document.getElementById(\"badge-lang\").textContent = `Language: ${(data.reply_lang || 'en').toUpperCase()}`;\n    document.getElementById(\"badge-status\").textContent = data.status || \"OK\";\n\n    document.getElementById(\"guidance-text\").textContent = data.final_guidance_localized || data.final_guidance_en || data.message_localized || \"No guidance available.\";\n\n    // Render Sources\n    const sourcesContainer = document.getElementById(\"sources-list\");\n    sourcesContainer.innerHTML = \"\";\n    (data.sources || []).forEach(s => {\n      const div = document.createElement(\"div\");\n      div.className = \"source-item\";\n      div.innerHTML = `\n        <div class=\"source-title\">[${(s.kind || 'source').toUpperCase()}] ${s.article_no ? 'Article ' + s.article_no : (s.case_title || s.record_id)}</div>\n        <div>${s.excerpt || ''}</div>\n        <div style=\"font-size:0.75rem; color:#666; margin-top:4px;\">Provenance: ${s.source_repo || ''}@${s.revision || ''}</div>\n      `;\n      sourcesContainer.appendChild(div);\n    });\n\n    document.getElementById(\"currency-notice\").textContent = data.currency_notice || \"\";\n    document.getElementById(\"disclaimer-box\").textContent = data.disclaimer_localized || data.disclaimer || \"\";\n\n  } catch (err) {\n    console.error(\"Analysis error\", err);\n  } finally {\n    submitBtn.disabled = false;\n    submitBtn.textContent = \"Analyze Issue\";\n  }\n}\n\nasync function performSearch() {\n  const query = document.getElementById(\"search-input\").value.trim();\n  const target = document.getElementById(\"search-target\").value;\n  if (!query) return;\n\n  const endpoint = target === \"constitution\" ? \"/search/constitution\" : \"/search/cases\";\n  try {\n    const res = await fetch(endpoint, {\n      method: \"POST\",\n      headers: { \"Content-Type\": \"application/json\" },\n      body: JSON.stringify({ query: query, mode: \"hybrid\", top_k: 5 }),\n    });\n    const data = await res.json();\n    const container = document.getElementById(\"search-results\");\n    container.innerHTML = \"\";\n    (data.results || []).forEach(r => {\n      const div = document.createElement(\"div\");\n      div.className = \"source-item\";\n      div.innerHTML = `\n        <div class=\"source-title\">${r.article_no ? 'Article ' + r.article_no + ' - ' + r.title : r.case_title + ' (' + r.year + ')'}</div>\n        <div>${r.text}</div>\n        <div style=\"font-size:0.75rem; color:#16a34a; font-weight:600; margin-top:4px;\">Status: ${r.verification?.status || 'VERIFIED'} (Score: ${r.score})</div>\n      `;\n      container.appendChild(div);\n    });\n  } catch (e) {\n    console.error(\"Search error\", e);\n  }\n}\n\nasync function performArticleVerify() {\n  const artNo = document.getElementById(\"verify-art-no\").value.trim();\n  const quote = document.getElementById(\"verify-claimed-text\").value.trim();\n  if (!artNo) return;\n\n  try {\n    const res = await fetch(\"/verify/article\", {\n      method: \"POST\",\n      headers: { \"Content-Type\": \"application/json\" },\n      body: JSON.stringify({ article_no: artNo, claimed_text: quote || null }),\n    });\n    const data = await res.json();\n    const container = document.getElementById(\"verify-result\");\n    container.innerHTML = `\n      <div style=\"margin-top:10px; padding:10px; background:#f1f5f9; border-radius:4px;\">\n        <p><strong>Exists in Record Store:</strong> ${data.exists ? '✅ YES' : '❌ NO'}</p>\n        <p><strong>Status:</strong> ${data.status}</p>\n        ${data.quote_match?.checked ? `<p><strong>Verbatim Quote:</strong> ${data.quote_match.verbatim ? '✅ VERBATIM' : '❌ ALTERED/NOT MATCHED'} (Similarity: ${data.quote_match.similarity})</p>` : ''}\n      </div>\n    `;\n  } catch (e) {\n    console.error(\"Verify error\", e);\n  }\n}\n\nasync function triggerBootstrap() {\n  const btn = document.getElementById(\"bootstrap-btn\");\n  btn.disabled = true;\n  const progressContainer = document.getElementById(\"progress-container\");\n  progressContainer.classList.remove(\"hidden\");\n\n  try {\n    const res = await fetch(\"/setup/bootstrap\", {\n      method: \"POST\",\n      headers: { \"Content-Type\": \"application/json\" },\n      body: JSON.stringify({ max_case_chunks: 500 }),\n    });\n    const data = await res.json();\n    if (data.job_id) {\n      pollJob(data.job_id);\n    }\n  } catch (e) {\n    console.error(\"Bootstrap error\", e);\n    btn.disabled = false;\n  }\n}\n\nfunction pollJob(jobId) {\n  const interval = setInterval(async () => {\n    try {\n      const res = await fetch(`/setup/jobs/${jobId}`);\n      const data = await res.json();\n      document.getElementById(\"progress-bar-fill\").style.width = `${data.percent}%`;\n      document.getElementById(\"progress-text\").textContent = `Job ${data.status}: ${data.percent}%`;\n\n      const stepsContainer = document.getElementById(\"job-steps\");\n      stepsContainer.innerHTML = (data.steps || []).map(s => `\n        <div style=\"font-size:0.8rem; margin:3px 0;\">\n          <strong>${s.name}:</strong> ${s.status} ${s.detail ? '(' + s.detail + ')' : ''} ${s.reason ? '[' + s.reason + ']' : ''}\n        </div>\n      `).join(\"\");\n\n      if (data.status === \"succeeded\" || data.status === \"partial\" || data.status === \"failed\") {\n        clearInterval(interval);\n        document.getElementById(\"bootstrap-btn\").disabled = false;\n        fetchStatus();\n      }\n    } catch (e) {\n      clearInterval(interval);\n      document.getElementById(\"bootstrap-btn\").disabled = false;\n    }\n  }, 2000);\n}\n\nfunction toggleMic() {\n  const micBtn = document.getElementById(\"mic-btn\");\n  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;\n\n  if (SpeechRec) {\n    if (!recognition) {\n      recognition = new SpeechRec();\n      recognition.continuous = false;\n      recognition.interimResults = false;\n      recognition.lang = activeLang === \"auto\" ? \"en-IN\" : activeLang;\n      recognition.onstart = () => {\n        micBtn.classList.add(\"recording\");\n        micBtn.textContent = \"Listening...\";\n      };\n      recognition.onresult = (e) => {\n        const transcript = e.results[0][0].transcript;\n        document.getElementById(\"query-input\").value = transcript;\n        micBtn.classList.remove(\"recording\");\n        micBtn.textContent = \"🎤 Speak\";\n      };\n      recognition.onerror = () => {\n        micBtn.classList.remove(\"recording\");\n        micBtn.textContent = \"🎤 Speak\";\n      };\n      recognition.onend = () => {\n        micBtn.classList.remove(\"recording\");\n        micBtn.textContent = \"🎤 Speak\";\n      };\n    }\n    recognition.start();\n  } else {\n    alert(\"Browser speech recognition not supported on this browser. You can type your query.\");\n  }\n}\n";
export const STRINGS_DATA = {
  "no_verified_context": {
    "en": "No verified legal source was found for this issue, so no legal guidance is given. Please consult a qualified lawyer.",
    "hi": "इस मामले के लिए कोई सत्यापित कानूनी स्रोत नहीं मिला, इसलिए कोई कानूनी मार्गदर्शन नहीं दिया जा रहा है। कृपया किसी योग्य वकील से सलाह लें।",
    "bn": "এই বিষয়ের জন্য কোনো যাচাইকৃত আইনি উৎস পাওয়া যায়নি, তাই কোনো আইনি নির্দেশনা দেওয়া হচ্ছে না। অনুগ্রহ করে একজন যোগ্য আইনজীবীর পরামর্শ নিন।",
    "mr": "या प्रकरणासाठी कोणताही पडताळलेला कायदेशीर स्रोत सापडला नाही, त्यामुळे कोणतेही कायदेशीर मार्गदर्शन दिले जात नाही. कृपया पात्र वकिलाचा सल्ला घ्या.",
    "kn": "ಈ ವಿಷಯಕ್ಕೆ ಯಾವುದೇ ಪರಿಶೀಲಿತ ಕಾನೂನು ಮೂಲ ಸಿಗಲಿಲ್ಲ, ಆದ್ದರಿಂದ ಯಾವುದೇ ಕಾನೂನು ಮಾರ್ಗದರ್ಶನ ನೀಡಲಾಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಅರ್ಹ ವಕೀಲರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    "ml": "ഈ വിഷയത്തിന് സ്ഥിരീകരിച്ച നിയമ സ്രോതസ്സൊന്നും കണ്ടെത്താനായില്ല, അതിനാൽ നിയമപരമായ മാർഗ്ഗനിർദ്ദേശം നൽകുന്നില്ല. ദയവായി യോഗ്യതയുള്ള ഒരു അഭിഭാഷകനെ സമീപിക്കുക."
  },
  "disclaimer": {
    "en": "AI-generated informational summary, not formal legal counsel.",
    "hi": "यह AI द्वारा बनाया गया सूचनात्मक सारांश है, औपचारिक कानूनी सलाह नहीं।",
    "bn": "এটি AI-নির্মিত তথ্যমূলক সারসংক্ষেপ, আনুষ্ঠানিক আইনি পরামর্শ নয়।",
    "mr": "हा AI ने तयार केलेला माहितीपूर्ण सारांश आहे, औपचारिक कायदेशीर सल्ला नाही।",
    "kn": "ಇದು AI ರಚಿಸಿದ ಮಾಹಿತಿ ಸಾರಾಂಶ, ಔಪಚಾರಿಕ ಕಾನೂನು ಸಲಹೆಯಲ್ಲ.",
    "ml": "ഇത് AI തയ്യാറാക്കിയ വിവര സംഗ്രഹമാണ്, ഔപചാരിക നിയമോപദേശമല്ല."
  },
  "key_not_set": {
    "en": "This feature needs the GROQ_API_KEY, which is not set. Showing verified legal sources only.",
    "hi": "इस सुविधा के लिए GROQ_API_KEY आवश्यक है, जो सेट नहीं है। केवल सत्यापित कानूनी स्रोत दिखाए जा रहे हैं।",
    "bn": "এই সুবিধার জন্য GROQ_API_KEY প্রয়োজন, যা সেট করা নেই। শুধুমাত্র যাচাইকৃত আইনি উৎস দেখানো হচ্ছে।",
    "mr": "या सुविधेसाठी GROQ_API_KEY आवश्यक आहे, जी सेट केलेली नाही. फक्त पडताळलेले कायदेशीर स्रोत दाखवले जात आहेत.",
    "kn": "ಈ ಸೌಲಭ್ಯಕ್ಕೆ GROQ_API_KEY ಅಗತ್ಯವಿದೆ, ಅದನ್ನು ಹೊಂದಿಸಲಾಗಿಲ್ಲ. ಪರಿಶೀಲಿತ ಕಾನೂನು ಮೂಲಗಳನ್ನು ಮಾತ್ರ ತೋರಿಸಲಾಗುತ್ತಿದೆ.",
    "ml": "ഈ സൗകര്യത്തിന് GROQ_API_KEY ആവശ്യമാണ്, അത് സജ്ಜമാക്കിയിട്ടില്ല. സ്ഥിരീകരിച്ച നിയമ സ്രോതസ്സുകൾ മാത്രം കാണിക്കുന്നു."
  },
  "currency_notice": {
    "en": "Source datasets are snapshots dated 2026-11-27; later amendments or judgments may not be reflected.",
    "hi": "स्रोत डेटासेट 2026-11-27 तक के स्नैपशॉट हैं; बाद के संशोधन या निर्णय इसमें शामिल नहीं हो सकते हैं।",
    "bn": "উৎস ডেটাসেটগুলি 2026-11-27 তারিখের স্ন্যাপশট; পরবর্তী সংশোধনী বা রায় প্রতিফলিত নাও হতে পারে।",
    "mr": "स्रोत डेटासेट 2026-11-27 तारखेचे स्नॅपशॉट आहेत; नंतरच्या सुधारणा किंवा निकाल यात प्रतिबिंबित नसतील.",
    "kn": "ಮೂಲ ಡೇಟಾಸೆಟ್‌ಗಳು 2026-11-27 ದಿನಾಂಕದ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್‌ಗಳಾಗಿವೆ; ನಂತರದ ತಿದ್ದುಪಡಿಗಳು ಅಥವಾ ತೀರ್ಪುಗಳು ಪ್ರತಿಫಲಿಸದಿರಬಹುದು.",
    "ml": "ഉറവിട ഡാറ്റാസെറ്റുകൾ 2026-11-27 തീയതിയിലെ സ്നാപ്പ്ഷോട്ടുകളാണ്; പിന്നീടുള്ള ഭേദഗതികളോ വിധികളോ പ്രതിഫലിച്ചേക്കില്ല."
  },
  "voice_ack": {
    "READ_AGAIN": {
      "en": "Reading the guidance again.",
      "hi": "मार्गदर्शन दोबारा पढ़ा जा रहा है।",
      "bn": "নির্দেশনাটি আবার পড়ছি।",
      "mr": "मार्गदर्शन पुन्हा वाचत आहे.",
      "kn": "ಮಾರ್ಗದರ್ಶನವನ್ನು ಮತ್ತೆ ಓದಲಾಗುತ್ತಿದೆ.",
      "ml": "മാർഗ്ഗനിർദ്ദേശം വീണ്ടും വായിക്കുന്നു."
    },
    "STOP": {
      "en": "Playback stopped.",
      "hi": "प्लेबैक रोक दिया गया है।",
      "bn": "প্লেব্যাক বন্ধ করা হয়েছে।",
      "mr": "प्लेबॅक थांबवले आहे.",
      "kn": "ಪ್ಲೇಬ್ಯಾಕ್ ನಿಲ್ಲಿಸಲಾಗಿದೆ.",
      "ml": "പ്ലേബാക്ക് നിർത്തി."
    },
    "SLOWER": {
      "en": "Speaking slower now.",
      "hi": "अब गति धीमी कर दी गई है।",
      "bn": "গতি কমিয়ে বলছি।",
      "mr": "आता गती कमी केली आहे.",
      "kn": "ಈಗ ನಿಧಾನವಾಗಿ ಮಾತನಾಡಲಾಗುತ್ತಿದೆ.",
      "ml": "ഇനി പതുക്കെ സംസാരിക്കാം."
    },
    "FASTER": {
      "en": "Speaking faster now.",
      "hi": "अब गति बढ़ा दी गई है।",
      "bn": "গতি বাড়িয়ে বলছি।",
      "mr": "आता गती वाढवली आहे.",
      "kn": "ಈಗ ವೇಗವಾಗಿ ಮಾತನಾಡಲಾಗುತ್ತಿದೆ.",
      "ml": "ഇനി വേഗത്തിൽ സംസാരിക്കാം."
    },
    "CHANGE_VOICE": {
      "en": "Voice updated.",
      "hi": "आवाज़ बदल दी गई है।",
      "bn": "কণ্ঠস্বর পরিবর্তন করা হয়েছে।",
      "mr": "आवाज बदलला गेला आहे.",
      "kn": "ಧ್ವನಿಯನ್ನು ಬದಲಾಯಿಸಲಾಗಿದೆ.",
      "ml": "ശബ്ദം മാറ്റിയിരിക്കുന്നു."
    },
    "GENERATE_RECEIPT": {
      "en": "Generating your PDF receipt.",
      "hi": "आपकी PDF रसीद तैयार की जा रही है।",
      "bn": "আপনার PDF রশিদ তৈরি করা হচ্ছে।",
      "mr": "तुमची PDF पावती तयार केली जात आहे.",
      "kn": "ನಿಮ್ಮ PDF ರಶೀದಿಯನ್ನು ರಚಿಸಲಾಗುತ್ತಿದೆ.",
      "ml": "നിങ്ങളുടെ PDF രസീത് തയ്യാറാക്കുന്നു."
    },
    "NEW_QUESTION": {
      "en": "Ready for your next legal question.",
      "hi": "आपके अगले कानूनी प्रश्न के लिए तैयार हैं।",
      "bn": "আপনার পরবর্তী আইনি প্রশ্নের জন্য প্রস্তুত।",
      "mr": "तुमच्या पुढील कायदेशीर प्रश्नासाठी सज्ज आहे.",
      "kn": "ನಿಮ್ಮ ಮುಂದಿನ ಕಾನೂನು ಪ್ರಶ್ನೆಗೆ ಸಿದ್ಧವಾಗಿದೆ.",
      "ml": "നിങ്ങളുടെ അടുത്ത നിയമപരമായ ചോദ്യത്തിന് തയ്യാറാണ്."
    },
    "HELP": {
      "en": "You can ask legal questions or say commands like Read Again, Slower, Faster, Stop, or Receipt.",
      "hi": "आप कानूनी सवाल पूछ सकते हैं या दोबारा पढ़ें, धीमे बोलें, तेज बोलें, रोकें, या रसीद जैसे निर्देश दे सकते हैं।",
      "bn": "আপনি আইনি প্রশ্ন করতে পারেন বা আবার পড়ুন, আস্তে বলুন, দ্রুত বলুন, থামুন, বা রশিদের মতো আদেশ দিতে পারেন।",
      "mr": "तुम्ही कायदेशीर प्रश्न विचारू शकता किंवा पुन्हा वाचा, हळू बोला, जलद बोला, थांबा, किंवा पावती अशा आज्ञा देऊ शकता.",
      "kn": "ನೀವು ಕಾನೂನು ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಬಹುದು ಅಥವಾ ಮತ್ತೆ ಓದಿ, ನಿಧಾನವಾಗಿ, ವೇಗವಾಗಿ, ನಿಲ್ಲಿಸಿ ಅಥವಾ ರಶೀದಿ ಎಂದು ಆಜ್ಞೆ ನೀಡಬಹುದು.",
      "ml": "നിങ്ങൾക്ക് നിയമപരമായ ചോദ്യങ്ങൾ ചോദിക്കാം അല്ലെങ്കിൽ വീണ്ടും വായിക്കുക, പതുക്കെ, വേഗത്തിൽ, നിർത്തുക, രസീത് തുടങ്ങിയ കമാൻഡുകൾ പറയാം."
    }
  }
};
export const COMMANDS_DATA = {
  "intents": {
    "READ_AGAIN": {
      "en": [
        "read again",
        "repeat",
        "say again",
        "read it again"
      ],
      "hi": [
        "दोबारा पढ़ें",
        "फिर से पढ़ो",
        "दोबारा बोलो",
        "फिर से सुनाओ"
      ],
      "bn": [
        "আবার পড়ুন",
        "পুনরায় বলুন",
        "আবার বলো",
        "আবার শোনান"
      ],
      "mr": [
        "पुन्हा वाचा",
        "पुन्हा सांगा",
        "परत सांगा",
        "पुन्हा ऐकवा"
      ],
      "kn": [
        "ಮತ್ತೆ ಓದಿ",
        "ಪುನರಾವರ್ತಿಸಿ",
        "ಮತ್ತೆ ಹೇಳಿ"
      ],
      "ml": [
        "വീണ്ടും വായിക്കുക",
        "വീണ്ടും പറയുക",
        "ആവർത്തിക്കുക"
      ]
    },
    "STOP": {
      "en": [
        "stop",
        "pause",
        "be quiet",
        "shut up",
        "halt"
      ],
      "hi": [
        "रुको",
        "रुकिए",
        "बंद करो",
        "चुप रहो"
      ],
      "bn": [
        "থামুন",
        "বন্ধ করুন",
        "চুপ করুন"
      ],
      "mr": [
        "थांबा",
        "बंद करा"
      ],
      "kn": [
        "ನಿಲ್ಲಿಸಿ",
        "ಸಾಕು",
        "ಶಾಂತವಾಗಿರಿ"
      ],
      "ml": [
        "നിർത്തുക",
        "മതിയാക്കുക"
      ]
    },
    "SLOWER": {
      "en": [
        "slower",
        "speak slower",
        "slow down",
        "talk slower"
      ],
      "hi": [
        "धीमे बोलिए",
        "धीमे बोलो",
        "थोड़ा धीरे बोलिए",
        "रफ्तार कम करो"
      ],
      "bn": [
        "আস্তে বলুন",
        "ধীরে কথা বলুন",
        "গতি কমান"
      ],
      "mr": [
        "हळू बोला",
        "कमी वेगाने बोला",
        "थोडे हळू बोला"
      ],
      "kn": [
        "ನಿಧಾನವಾಗಿ ಮಾತನಾಡಿ",
        "ವೇಗ ಕಡಿಮೆ ಮಾಡಿ"
      ],
      "ml": [
        "പതുക്കെ സംസാരിക്കുക",
        "വേഗത കുറയ്ക്കുക"
      ]
    },
    "FASTER": {
      "en": [
        "faster",
        "speak faster",
        "speed up",
        "talk faster"
      ],
      "hi": [
        "तेज बोलिए",
        "तेज बोलो",
        "रफ्तार बढ़ाओ"
      ],
      "bn": [
        "দ্রুত বলুন",
        "তাড়াতাড়ি কথা বলুন",
        "গতি বাড়ান"
      ],
      "mr": [
        "जलद बोला",
        "वेगाने बोला"
      ],
      "kn": [
        "ವೇಗವಾಗಿ ಮಾತನಾಡಿ",
        "ವೇಗ ಹೆಚ್ಚಿಸಿ"
      ],
      "ml": [
        "വേഗത്തിൽ സംസാരിക്കുക",
        "വേഗത കൂട്ടുക"
      ]
    },
    "CHANGE_VOICE": {
      "en": [
        "change voice",
        "switch voice",
        "different voice"
      ],
      "hi": [
        "आवाज़ बदलो",
        "आवाज़ बदलें",
        "दूसरी आवाज़"
      ],
      "bn": [
        "কণ্ঠস্বর পরিবর্তন করুন",
        "অন্য কণ্ঠস্বর"
      ],
      "mr": [
        "आवाज बदला",
        "दुसरा आवाज"
      ],
      "kn": [
        "ಧ್ವನಿ ಬದಲಾಯಿಸಿ",
        "ಬೇರೆ ಧ್ವನಿ"
      ],
      "ml": [
        "ശബ്ദം മാറ്റുക",
        "മറ്റൊരു ശബ്ദം"
      ]
    },
    "GENERATE_RECEIPT": {
      "en": [
        "generate receipt",
        "download receipt",
        "give me receipt",
        "make receipt",
        "pdf receipt"
      ],
      "hi": [
        "रसीद बनाओ",
        "रसीद डाउनलोड करो",
        "रसीद दीजिए",
        "पीडीएफ रसीद"
      ],
      "bn": [
        "রশিদ তৈরি করুন",
        "রশিদ দিন",
        "পিডিএফ রশিদ"
      ],
      "mr": [
        "पावती बनवा",
        "पावती द्या",
        "पीडीएफ पावती"
      ],
      "kn": [
        "ರಶೀದಿ ರಚಿಸಿ",
        "ಪಿಡಿಎಫ್ ರಶೀದಿ"
      ],
      "ml": [
        "രസീത് ഉണ്ടാക്കുക",
        "പിഡിഎഫ് രസീത്"
      ]
    },
    "NEW_QUESTION": {
      "en": [
        "new question",
        "ask another question",
        "clear",
        "start over"
      ],
      "hi": [
        "नया सवाल",
        "दूसरा प्रश्न",
        "शुरुआत करो"
      ],
      "bn": [
        "নতুন প্রশ্ন",
        "অন্য প্রশ্ন",
        "নতুন করে শুরু করুন"
      ],
      "mr": [
        "नवीन प्रश्न",
        "दुसरा प्रश्न"
      ],
      "kn": [
        "ಹೊಸ ಪ್ರಶ್ನೆ",
        "ಮತ್ತೊಂದು ಪ್ರಶ್ನೆ"
      ],
      "ml": [
        "പുതിയ ചോദ്യം",
        "മറ്റൊരു ചോദ്യം"
      ]
    },
    "HELP": {
      "en": [
        "help",
        "what can you do",
        "commands",
        "instructions"
      ],
      "hi": [
        "मदद",
        "सहायता",
        "आप क्या कर सकते हैं"
      ],
      "bn": [
        "সাহায্য",
        "আপনি কি করতে পারেন"
      ],
      "mr": [
        "मदत",
        "मार्गदर्शन"
      ],
      "kn": [
        "ಸಹಾಯ",
        "ನೀವೇನು ಮಾಡಬಹುದು"
      ],
      "ml": [
        "സഹായം",
        "നിങ്ങൾക്ക് എന്തുചെയ്യാൻ കഴിയും"
      ]
    }
  }
};
