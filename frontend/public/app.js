/* ──────────────────────────────────────────────────────────────
   Ripple – Frontend Application Logic (Swiss Noir)
   ────────────────────────────────────────────────────────────── */

const API_BASE = window.location.origin;

const headlineInput   = document.getElementById('headline-input');
const btnAnalyse      = document.getElementById('btn-analyse');
const impactContainer = document.getElementById('impact-container');
const emptyState      = document.getElementById('empty-state');
const scenarioChips   = document.getElementById('scenario-chips');
const dateEl          = document.getElementById('current-date');

// Set Date in Masthead
const today = new Date();
dateEl.textContent = `Vol. 1 — No. 1 • ${today.toLocaleDateString('en-GB').replace(/\//g, '.')}`;

// Boot: fetch graph stats
(async function loadStats() {
  try {
    const res = await fetch(`${API_BASE}/graph/stats`);
    if (!res.ok) return;
    const data = await res.json();

    const counts = {};
    (data.nodes || []).forEach(n => { counts[n.label] = n.count; });

    let totalEdges = 0;
    (data.edges || []).forEach(e => { totalEdges += e.count; });

    document.getElementById('stat-companies').textContent   = String(counts.Company || 0).padStart(3, '0');
    document.getElementById('stat-commodities').textContent  = String(counts.Commodity || 0).padStart(3, '0');
    document.getElementById('stat-suppliers').textContent     = String(counts.Supplier || 0).padStart(3, '0');
    document.getElementById('stat-edges').textContent         = String(totalEdges || 0).padStart(4, '0');
  } catch (_) { }
})();

// Scenario chip click
scenarioChips.addEventListener('click', (e) => {
  const chip = e.target.closest('.chip');
  if (!chip) return;
  headlineInput.value = chip.dataset.headline;
  headlineInput.focus();
});

// Analyse button
btnAnalyse.addEventListener('click', analyseHeadline);
headlineInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    analyseHeadline();
  }
});

async function analyseHeadline() {
  const headline = headlineInput.value.trim();
  if (!headline) return headlineInput.focus();

  btnAnalyse.classList.add('loading');
  btnAnalyse.querySelector('.btn-text').textContent = "COMPUTING...";
  btnAnalyse.disabled = true;

  try {
    const res = await fetch(`${API_BASE}/analyse`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ headline }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${res.status}`);
    }

    const card = await res.json();
    renderImpactDossier(card);
  } catch (err) {
    renderError(err.message);
  } finally {
    btnAnalyse.classList.remove('loading');
    btnAnalyse.querySelector('.btn-text').textContent = "EXECUTE ANALYSIS";
    btnAnalyse.disabled = false;
  }
}

function renderImpactDossier(card) {
  emptyState.style.display = 'none';
  impactContainer.className = ''; 

  const groups = { 'Downside Risk': [], 'Upside Potential': [], 'Neutral': [] };
  (card.entries || []).forEach(e => {
    const key = groups[e.category] !== undefined ? e.category : 'Neutral';
    groups[key].push(e);
  });

  const timestamp = new Date().toLocaleTimeString('en-US', { hour12: false });

  let html = `
    <div class="dossier-card">
      <div class="dossier-header">
        <h3 class="headline-echo">"${escHtml(card.headline)}"</h3>
        <div class="dossier-meta">
          <div>COMMODITY EXPOSURE: <span>${escHtml(card.commodity)}</span></div>
          <div>TIMESTAMP: <span>${timestamp}</span></div>
          <div>SOURCE: <span>RIPPLE ALGORITHM</span></div>
        </div>
      </div>
  `;

  // Stagger animation delay counter
  let delay = 0.2;

  ['Downside Risk', 'Upside Potential', 'Neutral'].forEach(cat => {
    if (groups[cat].length) {
      const cls = cat.split(' ')[0].toLowerCase();
      html += renderCategoryBlock(cat, cls, groups[cat], delay);
      delay += groups[cat].length * 0.1;
    }
  });

  if (!card.entries || card.entries.length === 0) {
    html += `<div class="empty-dossier"><p>ZERO AFFECTED ENTITIES FOUND.</p></div>`;
  }

  html += `</div>`;
  impactContainer.innerHTML = html;
}

function renderCategoryBlock(label, cls, entries, startDelay) {
  let html = `
    <div class="category-group cat-${cls}">
      <div class="category-title-bar">
        <div>[ ${label.toUpperCase()} : ${String(entries.length).padStart(2,'0')} ]</div>
        <div class="severity-bar"></div>
      </div>
  `;

  entries.forEach((e, i) => {
    const conf = e.confidence != null ? Math.round(e.confidence * 100) : '--';
    const animationDelay = (startDelay + (i * 0.1)).toFixed(2);
    
    html += `
      <div class="entry-item" style="animation-delay: ${animationDelay}s">
        <div class="entry-col-confidence">
          <div class="conf-box">
            ${conf}
            <div class="lbl">RSK</div>
          </div>
        </div>
        <div class="entry-col-data">
          <div class="company-name">${escHtml(e.company)}</div>
          <div class="reason-text">${escHtml(e.reason)}</div>
          ${e.citation ? `<div class="citation-tag">REF: ${escHtml(e.citation)}</div>` : ''}
        </div>
      </div>
    `;
  });

  html += `</div>`;
  return html;
}

function renderError(msg) {
  emptyState.style.display = 'none';
  impactContainer.className = '';
  impactContainer.innerHTML = `
    <div class="empty-dossier">
      <div class="empty-icon" style="color:var(--accent-red)">[ FATAL ERROR ]</div>
      <p>${escHtml(msg)}</p>
    </div>
  `;
}

function escHtml(str) {
  const div = document.createElement('div');
  div.textContent = str || '';
  return div.innerHTML;
}
