/* Frontend Controller for University Living Product Intelligence MVP */

const state = {
  blueprint: null,
  selectedStageStep: 4,
  playbooks: [],
  activePlaybookId: null,
  waVisibleCount: 2,
  leads: [],
  summary: null,
  selectedLeadId: null,
  inspectorTab: "overview", // 'overview' | 'profile360'
  activeBucket: "All",
  searchQuery: "",
};

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.hidden = false;
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => {
    el.hidden = true;
  }, 2800);
}

function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function getInitials(name) {
  return String(name || "UL")
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join("");
}

function bucketClass(bucket) {
  return `pill-${String(bucket || "low").toLowerCase()}`;
}

function sentimentClass(sentiment) {
  const s = String(sentiment || "").toLowerCase();
  if (s.includes("positive")) return "pill-high";
  if (s.includes("constructive")) return "pill-medium";
  if (s.includes("negative")) return "pill-neg";
  return "pill-low";
}

/* ==================== SIDEBAR NAV & MOBILE DRAWER ==================== */
document.querySelectorAll(".nav-tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    document.querySelector(".sidebar")?.classList.remove("open");
  });
});

document.getElementById("mobileMenuBtn")?.addEventListener("click", () => {
  document.querySelector(".sidebar")?.classList.toggle("open");
});

/* ==================== TAB 1: DOMAIN & JOURNEY ==================== */
async function loadJourneyBlueprint() {
  const res = await fetch("/api/journey-blueprint");
  state.blueprint = await res.json();
  renderJourneyBlueprint();
}

function renderJourneyBlueprint() {
  const bp = state.blueprint;
  if (!bp) return;

  document.getElementById("personaBanner").innerHTML = `
    <div>
      <div class="metric-label">Target Persona Example</div>
      <strong style="font-size:15.5px;">${escapeHtml(bp.persona.name)}</strong>
      <div class="muted" style="margin-top:3px;font-size:13px;">${escapeHtml(bp.persona.background)}</div>
      <div class="muted" style="margin-top:6px;font-size:12px;">
        <strong>Timeline Caveat:</strong> ${escapeHtml(bp.timeline_disclaimer || "")}
        ${(bp.official_sources || [])
          .map(
            (s) =>
              `<a href="${escapeHtml(s.url)}" target="_blank" rel="noopener" style="margin-left:6px;color:var(--indigo);font-weight:600;text-decoration:none;">${escapeHtml(s.label)} ↗</a>`
          )
          .join(" · ")}
      </div>
    </div>
    <div style="border-left:1px solid var(--border);padding-left:18px;">
      <div class="metric-label">Decision Unit &amp; Ticket</div>
      <div style="font-weight:700;font-size:13.5px;color:var(--midnight);">${escapeHtml(bp.persona.ticket_size)}</div>
      <div class="muted" style="font-size:12px;margin-top:3px;">${escapeHtml(bp.persona.decision_unit)}</div>
    </div>
  `;

  // Compact, refined SVG Urgency Curve
  const stages = bp.stages;
  const w = 960;
  const h = 150;
  const padL = 44;
  const padR = 38;
  const padT = 22;
  const padB = 28;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const points = stages.map((s, idx) => {
    const x = padL + (idx / (stages.length - 1)) * plotW;
    const y = padT + (1 - s.accommodation_intent_level / 100) * plotH;
    return { x, y, s };
  });

  const pathD = points
    .map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
    .join(" ");
  const areaD = `${pathD} L ${points[points.length - 1].x.toFixed(1)} ${(padT + plotH).toFixed(1)} L ${points[0].x.toFixed(1)} ${(padT + plotH).toFixed(1)} Z`;

  document.getElementById("journeyChartContainer").innerHTML = `
    <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block;">
      <defs>
        <linearGradient id="urgGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#4f46e5" stop-opacity="0.22" />
          <stop offset="100%" stop-color="#4f46e5" stop-opacity="0.01" />
        </linearGradient>
      </defs>
      <line x1="${padL}" y1="${padT}" x2="${w - padR}" y2="${padT}" stroke="#f1f5f9" />
      <line x1="${padL}" y1="${padT + plotH * 0.5}" x2="${w - padR}" y2="${padT + plotH * 0.5}" stroke="#f1f5f9" stroke-dasharray="4 4" />
      <line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#e2e8f0" />
      <text x="8" y="${padT + 4}" font-size="10.5" fill="#94a3b8">100%</text>
      <text x="14" y="${padT + plotH * 0.5 + 4}" font-size="10.5" fill="#94a3b8">50%</text>
      <text x="20" y="${padT + plotH + 4}" font-size="10.5" fill="#94a3b8">0%</text>
      <path d="${areaD}" fill="url(#urgGrad)" />
      <path d="${pathD}" fill="none" stroke="#4f46e5" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
      ${points
        .map((p) => {
          const active = p.s.step === state.selectedStageStep;
          return `
            <g style="cursor:pointer;" onclick="selectJourneyStage(${p.s.step})">
              <circle cx="${p.x}" cy="${p.y}" r="${active ? 7 : 5}" fill="${active ? "#10b981" : "#4f46e5"}" stroke="#fff" stroke-width="2" />
              <text x="${p.x}" y="${p.y - 11}" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">${p.s.accommodation_intent_level}%</text>
              <text x="${p.x}" y="${h - 6}" text-anchor="middle" font-size="10.5" font-weight="${active ? 700 : 500}" fill="${active ? "#4f46e5" : "#64748b"}">Stage ${p.s.step}</text>
            </g>
          `;
        })
        .join("")}
    </svg>
  `;

  document.getElementById("journeyStageGrid").innerHTML = stages
    .map(
      (s) => `
      <div class="stage-card ${s.step === state.selectedStageStep ? "active" : ""}" onclick="selectJourneyStage(${s.step})">
        <div class="stage-step">Stage ${s.step}</div>
        <div class="stage-name">${escapeHtml(s.stage)}</div>
        <div class="stage-win">${escapeHtml(s.window)}</div>
        <div class="urgency-bar-bg">
          <div class="urgency-bar-fill" style="width:${s.accommodation_intent_level}%"></div>
        </div>
      </div>
    `
    )
    .join("");

  const activeStage = stages.find((s) => s.step === state.selectedStageStep) || stages[0];
  document.getElementById("stageDetailPanel").innerHTML = `
    <div class="card-head" style="margin-bottom:8px;">
      <div>
        <span class="pill pill-medium">Stage ${activeStage.step} · ${escapeHtml(activeStage.window)}</span>
        <h2 style="margin-top:8px;">${escapeHtml(activeStage.stage)}</h2>
      </div>
      <span class="pill pill-high">${activeStage.accommodation_intent_level}% Est. Urgency</span>
    </div>
    <div class="detail-block" style="margin-top:6px;">
      <h4>Student Academic &amp; Admin Actions</h4>
      <ul style="margin:6px 0 0 18px;padding:0;font-size:13.5px;color:var(--ink);">
        ${activeStage.student_actions.map((a) => `<li>${escapeHtml(a)}</li>`).join("")}
      </ul>
    </div>
    <div class="detail-block">
      <h4>Accommodation Search Mindset</h4>
      <p style="margin:0;font-size:13.5px;color:var(--ink);">${escapeHtml(activeStage.accommodation_activity)}</p>
    </div>
    <div class="detail-block">
      <h4>Platform Touchpoint &amp; WABA Play</h4>
      <p style="margin:0 0 8px;font-size:13px;"><strong>Web Touchpoint:</strong> ${escapeHtml(activeStage.ul_touchpoint)}</p>
      <div class="notice-box soft-indigo"><strong>WABA Automation Play:</strong> ${escapeHtml(activeStage.waba_play)}</div>
    </div>
  `;

  document.getElementById("hookMatrixContainer").innerHTML = bp.website_hooks
    .map(
      (hk) => `
      <div class="hook-item">
        <div>
          <strong style="font-size:13.5px;">${escapeHtml(hk.hook)}</strong>
          <div class="muted" style="font-size:12px;">${escapeHtml(hk.signal_meaning)}</div>
        </div>
        <span class="pill pill-indigo">${escapeHtml(hk.base_intent)}</span>
      </div>
    `
    )
    .join("");
}

window.selectJourneyStage = function (step) {
  state.selectedStageStep = step;
  renderJourneyBlueprint();
};

/* ==================== TAB 2: META WABA ENGINE ==================== */
async function loadWabaPlaybooks() {
  const res = await fetch("/api/waba/playbooks");
  const data = await res.json();
  state.playbooks = data.playbooks;
  state.activePlaybookId = state.playbooks[0]?.id;
  state.waVisibleCount = 2;
  renderPlaybookSelector();
  renderActivePlaybook();
  renderUpliftResults(data.default_uplift);
}

function renderPlaybookSelector() {
  document.getElementById("playbookSelector").innerHTML = state.playbooks
    .map(
      (pb) => `
      <button class="playbook-pill ${pb.id === state.activePlaybookId ? "active" : ""}" onclick="selectPlaybook('${pb.id}')">
        ${escapeHtml(pb.title)}
      </button>
    `
    )
    .join("");
}

window.selectPlaybook = function (id) {
  state.activePlaybookId = id;
  state.waVisibleCount = 2;
  renderPlaybookSelector();
  renderActivePlaybook();
};

function renderActivePlaybook() {
  const pb = state.playbooks.find((p) => p.id === state.activePlaybookId);
  if (!pb) return;

  document.getElementById("playbookMeta").innerHTML = `
    <div><strong>Platform Fit:</strong> ${escapeHtml(pb.platform_fit)} · <span class="pill pill-high">${escapeHtml(pb.expected_lift)}</span></div>
    <div><strong>Trigger:</strong> ${escapeHtml(pb.trigger)}</div>
    <div><strong>Routing:</strong> ${escapeHtml(pb.multi_agent_routing)}</div>
  `;

  document.getElementById("waRoutingLabel").textContent = pb.platform_fit;

  const visibleMsgs = pb.messages.slice(0, state.waVisibleCount);
  const body = document.getElementById("waChatBody");
  body.innerHTML = visibleMsgs
    .map((m) => {
      const senderLabel =
        m.sender === "bot"
          ? "WABA Bot"
          : m.sender === "agent"
          ? "Counselor (Shared Inbox)"
          : "Student";
      return `
        <div class="wa-msg ${m.sender}">
          <div class="wa-tag">
            <span>${senderLabel} · ${escapeHtml(m.tag)}</span>
            <span>${escapeHtml(m.time)}</span>
          </div>
          <div>${escapeHtml(m.text)}</div>
          ${
            m.buttons
              ? `<div class="wa-buttons">${m.buttons.map((b) => `<span class="wa-btn-chip">${escapeHtml(b)}</span>`).join("")}</div>`
              : ""
          }
          ${m.crm_event ? `<div class="crm-event-banner">⚡ CRM Sync: ${escapeHtml(m.crm_event)}</div>` : ""}
        </div>
      `;
    })
    .join("");
  body.scrollTop = body.scrollHeight;
}

document.getElementById("waNextBtn").addEventListener("click", () => {
  const pb = state.playbooks.find((p) => p.id === state.activePlaybookId);
  if (!pb) return;
  if (state.waVisibleCount < pb.messages.length) {
    state.waVisibleCount += 1;
    renderActivePlaybook();
  } else {
    showToast("Playbook flow complete - click Reset or choose another playbook.");
  }
});

document.getElementById("waPlayAllBtn").addEventListener("click", () => {
  const pb = state.playbooks.find((p) => p.id === state.activePlaybookId);
  if (!pb) return;
  state.waVisibleCount = pb.messages.length;
  renderActivePlaybook();
});

document.getElementById("waResetBtn").addEventListener("click", () => {
  state.waVisibleCount = 1;
  renderActivePlaybook();
});

document.getElementById("upliftForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    monthly_leads: Number(document.getElementById("inMonthlyLeads").value),
    avg_booking_value_usd: Number(document.getElementById("inAvgValue").value),
    commission_rate_pct: Number(document.getElementById("inCommission").value),
    baseline_contact_rate_pct: Number(document.getElementById("inBaseContact").value),
    baseline_conversion_pct: Number(document.getElementById("inBaseConv").value),
    waba_contact_lift_pct: Number(document.getElementById("inWabaContact").value),
    waba_conversion_pct: Number(document.getElementById("inWabaConv").value),
  };
  const res = await fetch("/api/waba/simulate-uplift", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  renderUpliftResults(data);
});

function renderUpliftResults(data) {
  if (!data) return;
  const b = data.baseline;
  const w = data.with_waba_ai;
  const imp = data.impact;
  document.getElementById("upliftResults").innerHTML = `
    <div class="uplift-box">
      <div class="metric-label">Baseline (Illustrative Assumed Funnel)</div>
      <div class="metric-value" style="font-size:19px;">${b.bookings.toLocaleString()} Bookings/mo</div>
      <div class="metric-foot">Contacted: ${b.contacted_leads.toLocaleString()} · SLA: ${escapeHtml(b.speed_to_lead)}</div>
      <div style="margin-top:6px;font-weight:700;font-size:13px;">$${b.monthly_commission_usd.toLocaleString()}/mo Illustrative Commission</div>
    </div>
    <div class="uplift-box winner">
      <div class="metric-label">With Meta WABA + Intent (Hypothetical Target)</div>
      <div class="metric-value" style="font-size:19px;color:var(--success-text);">${w.bookings.toLocaleString()} Bookings/mo (+${imp.incremental_bookings} Est.)</div>
      <div class="metric-foot">Contacted: ${w.contacted_leads.toLocaleString()} · SLA: ${escapeHtml(w.speed_to_lead)}</div>
      <div style="margin-top:6px;font-weight:700;font-size:13px;color:var(--success-text);">$${w.monthly_commission_usd.toLocaleString()}/mo (+$${imp.incremental_monthly_revenue_usd.toLocaleString()} · ${imp.conversion_lift_pct}% Lift · ${imp.estimated_roi_multiple} Est. ROI*)</div>
      <div class="muted" style="font-size:11px;margin-top:4px;">*Assumes ~$${(imp.assumed_monthly_tooling_cost_usd || 1200).toLocaleString()}/mo WABA + tooling cost &amp; $${imp.assumed_vas_bonus_per_booking_usd || 85}/booking VAS (modeling assumption, not confirmed UL cost).</div>
    </div>
  `;
}

/* ==================== TAB 3: LEAD INTENT CRM ==================== */
async function loadLeads() {
  const res = await fetch("/api/leads");
  const data = await res.json();
  applyLeadDataset(data);
}

function applyLeadDataset(data) {
  state.leads = data.leads || [];
  state.summary = data.summary;
  if (!state.selectedLeadId || !state.leads.some((l) => l.lead_id === state.selectedLeadId)) {
    state.selectedLeadId = state.leads[0]?.lead_id || null;
  }
  renderIntentDashboard();
}

function recomputeClientSummary() {
  const buckets = { High: 0, Medium: 0, Potential: 0, Low: 0 };
  let totalScore = 0;
  let gmv = 0;
  state.leads.forEach((l) => {
    buckets[l.intent_bucket] = (buckets[l.intent_bucket] || 0) + 1;
    totalScore += l.total_score;
    if (l.intent_bucket === "High" || l.intent_bucket === "Medium") {
      gmv += Math.round(l.budget_gbp_week * 50 * 1.25);
    }
  });
  state.summary = {
    total_leads: state.leads.length,
    avg_intent_score: state.leads.length ? (totalScore / state.leads.length).toFixed(1) : 0,
    bucket_counts: buckets,
    priority_pipeline_gmv_usd: gmv,
    est_commission_at_8pct_usd: Math.round(gmv * 0.08),
  };
}

function renderIntentDashboard() {
  const s = state.summary;
  if (!s) return;

  document.getElementById("intentKpiGrid").innerHTML = `
    <div class="metric-card">
      <div class="metric-label">Total Leads (Sample)</div>
      <div class="metric-value">${s.total_leads}</div>
      <div class="metric-foot">Avg Score: ${s.avg_intent_score}/100</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">High Intent</div>
      <div class="metric-value" style="color:var(--success);">${s.bucket_counts.High || 0}</div>
      <div class="metric-foot">&lt;15m priority SLA</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Medium Intent</div>
      <div class="metric-value" style="color:var(--blue);">${s.bucket_counts.Medium || 0}</div>
      <div class="metric-foot">Carousel + tour</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Potential</div>
      <div class="metric-value" style="color:var(--warning);">${s.bucket_counts.Potential || 0}</div>
      <div class="metric-foot">Milestone WABA drip</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Low Intent</div>
      <div class="metric-value" style="color:var(--muted);">${s.bucket_counts.Low || 0}</div>
      <div class="metric-foot">Automated nurture</div>
    </div>
    <div class="metric-card">
      <div class="metric-label">Priority GMV (Est.)</div>
      <div class="metric-value">$${(s.priority_pipeline_gmv_usd / 1000).toFixed(1)}k</div>
      <div class="metric-foot">At 8% assump.: $${s.est_commission_at_8pct_usd.toLocaleString()}</div>
    </div>
  `;

  const q = state.searchQuery.trim().toLowerCase();
  const filtered = state.leads.filter((l) => {
    const matchBucket = state.activeBucket === "All" || l.intent_bucket === state.activeBucket;
    if (!matchBucket) return false;
    if (!q) return true;
    const blob = `${l.student_name} ${l.target_university} ${l.target_city} ${l.top_property} ${l.journey_stage} ${(l.blockers || []).join(" ")}`.toLowerCase();
    return blob.includes(q);
  });

  document.getElementById("leadCountLabel").textContent = `${filtered.length} of ${state.leads.length} leads`;

  document.getElementById("leadsTableBody").innerHTML = filtered
    .map((l) => {
      const ch = l.channel_scores;
      const mx = l.channel_max;
      const bar = (val, max, color) => {
        const pct = Math.min(100, Math.round((val / max) * 100));
        return `<div class="mini-bar-track"><div class="mini-bar-fill" style="height:${pct}%;background:${color};"></div></div>`;
      };
      return `
        <tr class="${l.lead_id === state.selectedLeadId ? "selected" : ""}" onclick="selectLead('${l.lead_id}')">
          <td>
            <div class="student-cell">
              <div class="initials-badge">${escapeHtml(getInitials(l.student_name))}</div>
              <div>
                <strong>${escapeHtml(l.student_name)}</strong>
                <div class="muted" style="font-size:11.5px;">${escapeHtml(l.target_university)} · ${escapeHtml(l.intake)}</div>
              </div>
            </div>
          </td>
          <td>
            <div style="font-size:12px;font-weight:600;">${escapeHtml(l.inquiry_hook.replaceAll("_", " "))}</div>
            <div class="muted" style="font-size:11.5px;">${escapeHtml(l.journey_stage)}</div>
          </td>
          <td>
            <div class="mini-bars" title="Web (${ch.web_app}/35) | Calls (${ch.calls}/25) | WABA (${ch.whatsapp_waba}/25) | CRM (${ch.crm_journey}/15)">
              ${bar(ch.web_app, mx.web_app, "#4f46e5")}
              ${bar(ch.calls, mx.calls, "#0891b2")}
              ${bar(ch.whatsapp_waba, mx.whatsapp_waba, "#10b981")}
              ${bar(ch.crm_journey, mx.crm_journey, "#8b5cf6")}
            </div>
          </td>
          <td><span class="pill ${sentimentClass(l.aggregated_sentiment)}">${escapeHtml(l.aggregated_sentiment)}</span></td>
          <td style="font-variant-numeric:tabular-nums;"><strong>${l.total_score}</strong></td>
          <td><span class="pill ${bucketClass(l.intent_bucket)}">${escapeHtml(l.intent_bucket)}</span></td>
        </tr>
      `;
    })
    .join("");

  renderLeadInspector();
}

window.selectLead = function (leadId) {
  state.selectedLeadId = leadId;
  renderIntentDashboard();
};

window.setInspectorTab = function (tabName) {
  state.inspectorTab = tabName;
  renderLeadInspector();
};

function renderLeadInspector() {
  const lead = state.leads.find((l) => l.lead_id === state.selectedLeadId);
  const el = document.getElementById("leadInspector");
  if (!lead) {
    el.innerHTML = `<p class="muted">Select a student lead from the queue to inspect multi-channel signals.</p>`;
    return;
  }

  const ch = lead.channel_scores;
  const mx = lead.channel_max;
  const barRow = (label, val, max, color) => {
    const pct = Math.min(100, Math.round((val / max) * 100));
    return `
      <div class="cb-row">
        <span>${label}</span>
        <div class="cb-track"><div class="cb-fill" style="width:${pct}%;background:${color};"></div></div>
        <strong style="text-align:right;font-variant-numeric:tabular-nums;">${val}/${max}</strong>
      </div>
    `;
  };

  const overviewHtml = `
    <div class="channel-bars">
      ${barRow("Web / App", ch.web_app, mx.web_app, "#4f46e5")}
      ${barRow("Call NLP", ch.calls, mx.calls, "#0891b2")}
      ${barRow("Meta WABA", ch.whatsapp_waba, mx.whatsapp_waba, "#10b981")}
      ${barRow("CRM Stage", ch.crm_journey, mx.crm_journey, "#8b5cf6")}
    </div>

    <div class="detail-block" style="margin-top:8px;">
      <h4>Point-by-Point Score Attribution (${lead.total_score}/100)</h4>
      <table class="clean-table compact">
        <thead><tr><th>Signal</th><th>Pts</th><th>Reason</th></tr></thead>
        <tbody>
          ${(lead.score_attribution || [])
            .map(
              (a) => `
            <tr>
              <td><strong>${escapeHtml(a.factor)}</strong><div class="muted" style="font-size:11px;">${escapeHtml(a.channel)}</div></td>
              <td><strong style="color:var(--indigo);">+${a.points}</strong></td>
              <td class="muted">${escapeHtml(a.detail)}</td>
            </tr>
          `
            )
            .join("")}
        </tbody>
      </table>
    </div>

    <div class="detail-block">
      <h4>Blockers &amp; VAS Opportunities</h4>
      <div class="tag-list">
        ${
          (lead.blockers || []).length
            ? lead.blockers.map((b) => `<span class="tag-chip tag-warn">⚠ ${escapeHtml(b)}</span>`).join("")
            : `<span class="tag-chip">No Critical Blockers</span>`
        }
        ${(lead.vas_opportunities || []).map((v) => `<span class="tag-chip tag-vas">+ ${escapeHtml(v)}</span>`).join("")}
      </div>
    </div>

    <div class="detail-block">
      <h4>Next-Best-Action · ${escapeHtml(lead.sla)}</h4>
      <p style="margin:0;font-size:13px;font-weight:600;">${escapeHtml(lead.next_best_action)}</p>
      <div class="draft-card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px;">
          <strong style="font-size:11.5px;color:var(--indigo);">Template-Drafted WABA Reply</strong>
          <button class="btn btn-xs btn-outline" onclick="copyDraftWaba()">Copy</button>
        </div>
        <div id="draftWabaText">${escapeHtml(lead.draft_waba_reply)}</div>
      </div>
    </div>
  `;

  const profile360Html = `
    <div class="tag-list" style="margin-bottom:10px;">
      <span class="pill ${sentimentClass(lead.aggregated_sentiment)}">Overall: ${escapeHtml(lead.aggregated_sentiment)}</span>
      <span class="tag-chip">Call: ${escapeHtml(lead.call_sentiment)}</span>
      <span class="tag-chip">WABA: ${escapeHtml(lead.waba_sentiment)}</span>
    </div>
    <div class="student-360-grid">
      <div class="s360-box">
        <strong>Website Activity</strong>
        Hook: ${escapeHtml(lead.inquiry_hook.replaceAll("_", " "))} · ${lead.property_page_views} views (${lead.time_spent_minutes}m dwell) · ${lead.shortlisted_count} shortlists · ${lead.virtual_tour_clicks} tours${lead.checkout_abandoned ? " · Checkout Drop" : ""}
      </div>
      <div class="s360-box">
        <strong>CRM &amp; Journey Status</strong>
        Stage: ${escapeHtml(lead.journey_stage)} (${escapeHtml(lead.offer_status)}) · Agent: ${escapeHtml(lead.assigned_agent)}<br/>
        Notes: ${escapeHtml(lead.crm_notes || "None")}
      </div>
      <div class="s360-box">
        <strong>Call Transcript (${lead.call_count} ${lead.call_count === 1 ? "call" : "calls"}, ${lead.call_duration_mins}m)</strong>
        ${escapeHtml(lead.call_transcript || "No call transcript logged yet.")}
      </div>
      <div class="s360-box">
        <strong>WhatsApp WABA (${lead.waba_replies_received}/${lead.waba_messages_sent} replies · ~${Math.round(lead.waba_avg_reply_mins)}m)</strong>
        ${escapeHtml(lead.waba_chat_log || "No WhatsApp reply logged yet.")}
      </div>
    </div>
  `;

  el.innerHTML = `
    <div class="insp-header">
      <div>
        <div class="muted small-text">${escapeHtml(lead.lead_id)} · ${escapeHtml(lead.assigned_agent)}</div>
        <h2 style="margin:2px 0;font-size:18px;">${escapeHtml(lead.student_name)}</h2>
        <div class="muted" style="font-size:12.5px;">${escapeHtml(lead.target_university)} (${escapeHtml(lead.course_level)} ${escapeHtml(lead.intake)}) · £${lead.budget_gbp_week}/wk · ${escapeHtml(lead.top_property)}</div>
      </div>
      <div style="text-align:right;">
        <div class="insp-score">${lead.total_score}</div>
        <span class="pill ${bucketClass(lead.intent_bucket)}" style="margin-top:4px;">${escapeHtml(lead.intent_bucket)}</span>
      </div>
    </div>

    <div class="insp-tabs">
      <button class="insp-tab ${state.inspectorTab === "overview" ? "active" : ""}" onclick="setInspectorTab('overview')">Score Math &amp; Action</button>
      <button class="insp-tab ${state.inspectorTab === "profile360" ? "active" : ""}" onclick="setInspectorTab('profile360')">Student 360° Profile</button>
    </div>

    ${state.inspectorTab === "overview" ? overviewHtml : profile360Html}

    <div class="sim-strip">
      <div class="metric-label" style="margin-bottom:4px;">Live Signal Simulator (Simulated Re-Scoring)</div>
      <div class="sim-actions">
        <button class="btn btn-xs btn-outline" onclick="simulateLeadEvent('web_spike')">+2 Views &amp; Tour</button>
        <button class="btn btn-xs btn-outline" onclick="simulateLeadEvent('checkout_drop')">Checkout Drop</button>
        <button class="btn btn-xs btn-outline" onclick="simulateLeadEvent('positive_call')">Deposit-Paid Call</button>
        <button class="btn btn-xs btn-outline" onclick="simulateLeadEvent('waba_urgency')">WABA Ready Query</button>
        <button class="btn btn-xs btn-outline" onclick="simulateLeadEvent('guarantor_blocker')">Guarantor Blocker</button>
      </div>
    </div>
  `;
}

window.copyDraftWaba = function () {
  const txt = document.getElementById("draftWabaText")?.textContent || "";
  navigator.clipboard?.writeText(txt);
  showToast("Copied template-drafted WhatsApp reply.");
};

window.simulateLeadEvent = async function (eventType) {
  const idx = state.leads.findIndex((l) => l.lead_id === state.selectedLeadId);
  if (idx === -1) return;
  const lead = { ...state.leads[idx] };

  if (eventType === "web_spike") {
    lead.property_page_views += 2;
    lead.virtual_tour_clicks += 1;
    lead.time_spent_minutes += 6.5;
  } else if (eventType === "checkout_drop") {
    lead.inquiry_hook = "booking_checkout_drop";
    lead.checkout_abandoned = true;
    lead.property_page_views += 1;
  } else if (eventType === "positive_call") {
    lead.journey_stage = "Tuition Deposit Paid";
    lead.offer_status = "Unconditional + Deposit Paid";
    lead.call_count += 1;
    lead.call_duration_mins += 6.0;
    lead.call_transcript = `${lead.call_transcript} Paid my university tuition deposit today, got unconditional offer and parents are ready to book now before CAS.`;
  } else if (eventType === "waba_urgency") {
    lead.waba_messages_sent += 2;
    lead.waba_replies_received += 2;
    lead.waba_avg_reply_mins = 5.0;
    lead.waba_carousel_clicks += 1;
    lead.waba_chat_log = `${lead.waba_chat_log} Yes, send the booking link and installment plan! Want to lock the en-suite today.`;
  } else if (eventType === "guarantor_blocker") {
    lead.waba_chat_log = `${lead.waba_chat_log} We don't have a UK guarantor, is there a guarantor waiver?`;
  }

  const res = await fetch("/api/leads/score", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(lead),
  });
  const updated = await res.json();
  const prevBucket = state.leads[idx].intent_bucket;
  const prevScore = state.leads[idx].total_score;
  state.leads[idx] = updated;
  state.leads.sort((a, b) => b.total_score - a.total_score);
  recomputeClientSummary();
  renderIntentDashboard();
  showToast(`Re-scored ${updated.student_name}: ${prevScore} (${prevBucket}) → ${updated.total_score} (${updated.intent_bucket})`);
};

document.getElementById("runPotentialDemoBtn").addEventListener("click", async () => {
  let target =
    state.leads.find((l) => l.lead_id === "UL-2709" && l.intent_bucket === "Potential") ||
    state.leads.find((l) => l.intent_bucket === "Potential");

  if (!target) {
    await loadLeads();
    target = state.leads.find((l) => l.intent_bucket === "Potential");
  }
  if (!target) return;

  const before = { ...target };
  const upgradedInput = {
    ...target,
    journey_stage: "Tuition Deposit Paid",
    offer_status: "Unconditional + Deposit Paid",
    inquiry_hook: "booking_checkout_drop",
    property_page_views: Math.max(target.property_page_views, 5),
    time_spent_minutes: Math.max(target.time_spent_minutes, 18.0),
    shortlisted_count: Math.max(target.shortlisted_count, 3),
    virtual_tour_clicks: Math.max(target.virtual_tour_clicks, 2),
    checkout_abandoned: true,
    call_count: target.call_count + 1,
    call_duration_mins: target.call_duration_mins + 7.0,
    call_transcript:
      "My UCL offer just turned unconditional and I paid my university tuition deposit today! Parents are ready to pay the accommodation holding deposit this week before CAS.",
    waba_messages_sent: target.waba_messages_sent + 2,
    waba_replies_received: target.waba_replies_received + 2,
    waba_avg_reply_mins: 4.0,
    waba_carousel_clicks: target.waba_carousel_clicks + 2,
    waba_chat_log:
      "Paid my UCL deposit! Please send the booking link & installment plan for Urbanest St Pancras - ready to book now.",
  };

  const res = await fetch("/api/leads/score", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(upgradedInput),
  });
  const after = await res.json();

  const idx = state.leads.findIndex((l) => l.lead_id === target.lead_id);
  state.leads[idx] = after;
  state.leads.sort((a, b) => b.total_score - a.total_score);
  state.selectedLeadId = after.lead_id;
  state.inspectorTab = "overview";
  recomputeClientSummary();
  renderIntentDashboard();

  const banner = document.getElementById("demoTransitionBanner");
  banner.hidden = false;
  banner.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;">
      <div>
        <span class="pill pill-high">SIMULATED DEMO TRANSITION</span>
        <strong style="margin-left:8px;">${escapeHtml(after.student_name)} (${escapeHtml(after.target_university)})</strong>
        <div style="font-size:13px;margin-top:4px;color:var(--ink);">
          Simulated trigger: <em>UCL Tuition Deposit Paid + Checkout Drop + Ready-to-Book WABA Reply</em> →
          Score jumped <strong>${before.total_score} (${before.intent_bucket})</strong> → <strong style="color:var(--success-text);">${after.total_score} (${after.intent_bucket})</strong> (+${(after.total_score - before.total_score).toFixed(1)} pts) ·
          SLA: <strong>${escapeHtml(after.sla)}</strong>
        </div>
      </div>
      <button class="btn btn-sm btn-outline" onclick="resetDemoDataset()">Reset Sample Leads</button>
    </div>
  `;
  showToast(`${after.student_name} promoted: ${before.intent_bucket} (${before.total_score}) → ${after.intent_bucket} (${after.total_score})`);
});

window.resetDemoDataset = async function () {
  document.getElementById("demoTransitionBanner").hidden = true;
  await loadLeads();
  showToast("Sample leads reset to baseline.");
};

document.querySelectorAll("#bucketFilters .filter-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll("#bucketFilters .filter-chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    state.activeBucket = chip.dataset.bucket;
    renderIntentDashboard();
  });
});

document.getElementById("leadSearchInput").addEventListener("input", (e) => {
  state.searchQuery = e.target.value;
  renderIntentDashboard();
});

/* ==================== CSV UPLOAD & NEW LEAD MODAL ==================== */
document.getElementById("csvUploadInput").addEventListener("change", async (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  const csvText = await file.text();

  const res = await fetch("/api/leads/upload-csv", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ filename: file.name, csv_text: csvText }),
  });
  if (!res.ok) {
    const err = await res.json();
    showToast(err.detail || "CSV upload failed.");
    return;
  }
  const data = await res.json();
  applyLeadDataset(data);
  document.querySelector('.nav-tab[data-tab="intent"]').click();
  showToast(`Scored ${data.leads.length} leads from ${file.name}.`);
});

const modal = document.getElementById("newLeadModal");
document.getElementById("openNewLeadBtn").addEventListener("click", () => (modal.hidden = false));
document.getElementById("closeNewLeadBtn").addEventListener("click", () => (modal.hidden = true));
document.getElementById("cancelNewLeadBtn").addEventListener("click", () => (modal.hidden = true));

document.getElementById("newLeadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const payload = {
    lead_id: `UL-SIM-${Math.floor(100 + Math.random() * 900)}`,
    student_name: fd.get("student_name"),
    target_university: fd.get("target_university"),
    target_city: fd.get("target_city"),
    top_property: fd.get("top_property"),
    journey_stage: fd.get("journey_stage"),
    offer_status: fd.get("offer_status"),
    inquiry_hook: fd.get("inquiry_hook"),
    property_page_views: Number(fd.get("property_page_views")),
    time_spent_minutes: Number(fd.get("time_spent_minutes")),
    waba_avg_reply_mins: Number(fd.get("waba_avg_reply_mins")),
    call_count: 1,
    call_duration_mins: 6.0,
    call_transcript: fd.get("call_transcript"),
    waba_messages_sent: 3,
    waba_replies_received: 2,
    waba_carousel_clicks: 1,
    waba_chat_log: fd.get("waba_chat_log"),
    shortlisted_count: 2,
    virtual_tour_clicks: 1,
    checkout_abandoned: fd.get("inquiry_hook") === "booking_checkout_drop",
  };

  const res = await fetch("/api/leads/score", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const scored = await res.json();
  state.leads.unshift(scored);
  state.leads.sort((a, b) => b.total_score - a.total_score);
  state.selectedLeadId = scored.lead_id;
  recomputeClientSummary();
  renderIntentDashboard();
  modal.hidden = true;
  showToast(`Added ${scored.student_name}: ${scored.total_score}/100 (${scored.intent_bucket})`);
});

/* ==================== TAB 4: ROADMAP ==================== */
async function loadRoadmap() {
  const res = await fetch("/api/roadmap");
  const data = await res.json();
  document.getElementById("roadmapMatrixCard").innerHTML = `
    <div class="notice-box" style="margin-bottom:16px;background:var(--warning-bg);border-color:#fde68a;color:var(--warning-text);">
      <strong>MVP Scope Clarity:</strong> ${escapeHtml(data.mvp_disclaimer)}
    </div>
    <table class="clean-table">
      <thead>
        <tr>
          <th>System Layer</th>
          <th>Current MVP (Built &amp; Verified)</th>
          <th>Production Target (Planned)</th>
          <th>Rollout</th>
        </tr>
      </thead>
      <tbody>
        ${data.comparison
          .map(
            (row) => `
          <tr>
            <td><strong>${escapeHtml(row.layer)}</strong></td>
            <td>${escapeHtml(row.mvp_current)}</td>
            <td>${escapeHtml(row.production_target)}</td>
            <td><span class="pill pill-medium">${escapeHtml(row.phase)}</span></td>
          </tr>
        `
          )
          .join("")}
      </tbody>
    </table>
  `;
}

/* Initial Boot */
loadJourneyBlueprint();
loadWabaPlaybooks();
loadLeads();
loadRoadmap();
