// JEV Job Hunter & Autonomous Application CRM - Frontend Controller

let allJobs = [];
let selectedJobId = null;
let currentDocuments = null;
let activeTab = "coverLetter";
let emailConfig = null;

document.addEventListener("DOMContentLoaded", () => {
  lucide.createIcons();
  loadJobs();
  loadEmailConfig();
  bindEvents();
});

function bindEvents() {
  document.getElementById("marketFilter").addEventListener("change", applyFilters);
  document.getElementById("statusFilter").addEventListener("change", applyFilters);
  
  document.getElementById("btnHarvest").addEventListener("click", runHarvest);
  document.getElementById("btnLaunchAutopilot").addEventListener("click", runAutopilot);
  document.getElementById("btnGenerateDocs").addEventListener("click", generateTailoredDocs);
  document.getElementById("btnSendApplicationEmail").addEventListener("click", sendSingleApplicationMail);
  document.getElementById("btnFollowUpDrafter").addEventListener("click", showFollowUpTab);

  document.getElementById("tabCoverLetter").addEventListener("click", () => switchTab("coverLetter"));
  document.getElementById("tabResume").addEventListener("click", () => switchTab("resume"));
  document.getElementById("tabFollowUp").addEventListener("click", () => switchTab("followUp"));

  document.getElementById("btnCopyDoc").addEventListener("click", copyCurrentDoc);
  document.getElementById("updateStatusSelect").addEventListener("change", updateJobStatus);

  // Email Config Modal
  const emailModal = document.getElementById("emailConfigModal");
  document.getElementById("btnOpenEmailModal").addEventListener("click", () => {
    emailModal.classList.remove("hidden");
    emailModal.classList.add("flex");
  });
  document.getElementById("btnCloseEmailModal").addEventListener("click", () => {
    emailModal.classList.add("hidden");
    emailModal.classList.remove("flex");
  });
  document.getElementById("btnCancelEmailModal").addEventListener("click", () => {
    emailModal.classList.add("hidden");
    emailModal.classList.remove("flex");
  });
  document.getElementById("emailConfigForm").addEventListener("submit", handleSaveEmailConfig);
  document.getElementById("btnTestEmail").addEventListener("click", handleTestEmail);

  // Outbox Modal
  const outboxModal = document.getElementById("outboxModal");
  document.getElementById("btnOpenOutboxModal").addEventListener("click", () => {
    outboxModal.classList.remove("hidden");
    outboxModal.classList.add("flex");
    loadOutbox();
  });
  document.getElementById("btnCloseOutboxModal").addEventListener("click", () => {
    outboxModal.classList.add("hidden");
    outboxModal.classList.remove("flex");
  });
  document.getElementById("btnCloseOutboxModal2").addEventListener("click", () => {
    outboxModal.classList.add("hidden");
    outboxModal.classList.remove("flex");
  });

  // Custom Job Modal
  const modal = document.getElementById("customJobModal");
  document.getElementById("btnAddJobModal").addEventListener("click", () => {
    modal.classList.remove("hidden");
    modal.classList.add("flex");
  });
  document.getElementById("btnCloseModal").addEventListener("click", () => {
    modal.classList.add("hidden");
    modal.classList.remove("flex");
  });
  document.getElementById("btnCancelModal").addEventListener("click", () => {
    modal.classList.add("hidden");
    modal.classList.remove("flex");
  });
  document.getElementById("customJobForm").addEventListener("submit", handleAddCustomJob);
}

async function loadJobs() {
  try {
    const res = await fetch("/api/jobs");
    if (!res.ok) throw new Error("Could not load saved jobs.");
    allJobs = await res.json();
    updateKpis();
    applyFilters();
    if (!selectedJobId && allJobs.length > 0) {
      selectJob(allJobs[0].id);
    }
    lucide.createIcons();
  } catch (err) {
    console.error("Error loading jobs:", err);
  }
}

async function loadEmailConfig() {
  try {
    const res = await fetch("/api/email/config");
    emailConfig = await res.json();
    const statusText = document.getElementById("gmailStatusText");
    const maskedSpan = document.getElementById("currentMaskedPass");

    if (emailConfig.is_configured) {
      statusText.innerHTML = `<span class="text-emerald-400 font-bold">🟢 Gmail Ready</span> (${emailConfig.sender_email})`;
      maskedSpan.innerText = `Configured: ${emailConfig.app_password_masked}`;
    } else {
      statusText.innerHTML = `<span class="text-amber-400 font-bold">🟡 Setup Gmail App Pass</span>`;
      maskedSpan.innerText = "No App Password entered yet.";
    }

    document.getElementById("cfgEmail").value = emailConfig.sender_email || "vinayak.gangan14@gmail.com";
    document.getElementById("cfgDailyLimit").value = emailConfig.daily_send_limit || 15;
    document.getElementById("cfgMinScore").value = emailConfig.min_jev_score_for_auto_send || 70;
  } catch (err) {
    console.error("Failed to load email config:", err);
  }
}

async function handleSaveEmailConfig(e) {
  e.preventDefault();
  const payload = {
    sender_email: document.getElementById("cfgEmail").value,
    app_password: document.getElementById("cfgAppPassword").value,
    daily_send_limit: parseInt(document.getElementById("cfgDailyLimit").value),
    min_jev_score_for_auto_send: parseFloat(document.getElementById("cfgMinScore").value)
  };

  try {
    const res = await fetch("/api/email/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    alert("Gmail settings saved successfully!");
    document.getElementById("emailConfigModal").classList.add("hidden");
    document.getElementById("emailConfigModal").classList.remove("flex");
    loadEmailConfig();
  } catch (err) {
    alert("Error saving settings: " + err.message);
  }
}

async function handleTestEmail() {
  const btn = document.getElementById("btnTestEmail");
  btn.innerText = "Sending Test...";
  btn.disabled = true;

  try {
    const res = await fetch("/api/email/test", { method: "POST" });
    const data = await res.json();
    alert(data.message || "Test email sent! Please check your inbox at " + emailConfig.sender_email);
  } catch (err) {
    alert("Test failed: " + err.message);
  } finally {
    btn.innerText = "Test Send to My Gmail";
    btn.disabled = false;
  }
}

async function runAutopilot() {
  if (!confirm("Launch Autonomous Auto-Apply?\n\nThe engine will scan all fresh jobs, evaluate with JEV, generate tailored ATS CVs & Cover Letters, and dispatch applications directly for all 70%+ matches.")) {
    return;
  }

  const btn = document.getElementById("btnLaunchAutopilot");
  const origText = btn.innerHTML;
  btn.innerHTML = `<span class="animate-spin">⚡</span> Auto-Applying...`;
  btn.disabled = true;

  try {
    const res = await fetch("/api/autopilot/run", { method: "POST" });
    const data = await res.json();
    
    let msg = `Autonomous Auto-Apply Completed!\n\n` +
      `High-Match Jobs Processed: ${data.processed_high_matches}\n` +
      `Applications Dispatched via Gmail: ${data.dispatched_emails}\n\n`;

    if (data.activity_log && data.activity_log.length > 0) {
      msg += "Activity:\n" + data.activity_log.slice(0, 5).join("\n");
    }
    alert(msg);
    await loadJobs();
  } catch (err) {
    alert("Autopilot error: " + err.message);
  } finally {
    btn.innerHTML = origText;
    btn.disabled = false;
    lucide.createIcons();
  }
}

async function sendSingleApplicationMail() {
  if (!selectedJobId) return;
  const job = allJobs.find(j => j.id === selectedJobId);
  if (!job) return;

  if (!confirm(`Dispatch tailored application email directly to ${job.company} (${job.contact_email})?`)) {
    return;
  }

  const btn = document.getElementById("btnSendApplicationEmail");
  btn.innerHTML = `<span class="animate-spin">✉️</span> Sending...`;
  btn.disabled = true;

  try {
    const res = await fetch(`/api/jobs/${encodeURIComponent(job.id)}/send-email`, { method: "POST" });
    const data = await res.json();
    if (!res.ok || !data.success) throw new Error(data.detail || "Application email could not be sent.");
    refreshSavedJob(data.job);
    alert(data.message);
  } catch (err) {
    alert("Send error: " + err.message);
  } finally {
    btn.innerHTML = `<i data-lucide="send" class="w-3.5 h-3.5"></i><span>Send Application Mail</span>`;
    btn.disabled = false;
    lucide.createIcons();
  }
}

async function loadOutbox() {
  const container = document.getElementById("outboxContainer");
  container.innerHTML = `<div class="text-center py-6 text-slate-500">Loading outbox logs...</div>`;

  try {
    const res = await fetch("/api/autopilot/outbox");
    const logs = await res.json();
    if (!logs || logs.length === 0) {
      container.innerHTML = `<div class="text-center py-8 text-slate-500">No dispatched emails recorded yet.</div>`;
      return;
    }

    container.innerHTML = logs.map(l => `
      <div class="p-3 rounded-xl border border-slate-800 bg-slate-950 flex items-center justify-between gap-3">
        <div>
          <div class="font-bold text-white text-xs">${escapeHtml(l.subject || 'Application')}</div>
          <div class="text-[11px] text-blue-400 mt-0.5">To: ${escapeHtml(l.recipient)}</div>
          <div class="text-[10px] text-slate-500 mt-0.5">${l.timestamp}</div>
        </div>
        <div>
          <span class="px-2 py-0.5 text-[10px] font-bold rounded ${l.status.includes('SENT') ? 'bg-emerald-950 text-emerald-400 border border-emerald-800' : 'bg-red-950 text-red-400 border border-red-800'}">
            ${l.status}
          </span>
        </div>
      </div>
    `).join("");
  } catch (err) {
    container.innerHTML = `<div class="text-red-400 p-4">Error loading outbox.</div>`;
  }
}

function updateKpis() {
  document.getElementById("statTotal").innerText = allJobs.length;
  const qualified = allJobs.filter(j => {
    const dec = j.jev_evaluation?.decision || "";
    const fit = j.jev_evaluation?.fit_score || 0;
    return fit >= 70 && dec.includes("APPLY");
  }).length;
  document.getElementById("statQualified").innerText = qualified;

  const applied = allJobs.filter(j => j.applied_date || ["APPLIED", "INTERVIEW_SCHEDULED", "OFFER_RECEIVED"].includes(j.status)).length;
  document.getElementById("statApplied").innerText = applied;
}

function applyFilters() {
  const market = document.getElementById("marketFilter").value;
  const status = document.getElementById("statusFilter").value;

  const filtered = allJobs.filter(job => {
    if (market !== "ALL" && job.market !== market) return false;
    if (status !== "ALL" && job.status !== status) return false;
    return true;
  });

  // Sort qualified/relevant roles first, highest fit score at the top, FILTERED_OUT at the bottom.
  filtered.sort((a, b) => {
    const aOut = a.status === "FILTERED_OUT" ? 1 : 0;
    const bOut = b.status === "FILTERED_OUT" ? 1 : 0;
    if (aOut !== bOut) return aOut - bOut;
    const aFit = a.jev_evaluation?.fit_score ?? 0;
    const bFit = b.jev_evaluation?.fit_score ?? 0;
    return bFit - aFit;
  });

  renderJobsList(filtered);
}

function renderJobsList(jobs) {
  const container = document.getElementById("jobsListContainer");
  if (!jobs || jobs.length === 0) {
    container.innerHTML = `<div class="p-8 text-center text-slate-500 text-xs">No matching jobs found in this filter view.</div>`;
    return;
  }

  container.innerHTML = jobs.map(job => {
    const jev = job.jev_evaluation || {};
    const dec = jev.decision || "PENDING";
    const fit = jev.fit_score || 0;
    const isSelected = job.id === selectedJobId;

    let badgeClass = "bg-slate-800 text-slate-400 border-slate-700";
    let badgeText = dec;

    if (dec.includes("AUTOPILOT") || dec === "APPLY_HIGH_PRIORITY") {
      badgeClass = "bg-emerald-950/80 text-emerald-400 border-emerald-700/60";
      badgeText = "JEV: 70%+ Auto-Apply Match";
    } else if (dec === "APPLY_STANDARD") {
      badgeClass = "bg-blue-950/80 text-blue-400 border-blue-700/60";
      badgeText = "JEV: Qualified";
    } else if (dec === "REJECT_STALE_JOB") {
      badgeClass = "bg-slate-800 text-slate-500 border-slate-700";
      badgeText = "Filtered: Stale (>9d)";
    } else if (dec === "REJECT_SALARY_BELOW_70L") {
      badgeClass = "bg-red-950/80 text-red-400 border-red-700/60";
      badgeText = "Filtered: < ₹70L CTC";
    } else if (dec === "REJECT_NO_SPONSOR") {
      badgeClass = "bg-amber-950/80 text-amber-400 border-amber-700/60";
      badgeText = "Filtered: No Visa Sponsor";
    }

    let statusPillClass = "bg-slate-800 text-slate-400";
    if (job.status === "APPLIED") statusPillClass = "bg-cyan-900/60 text-cyan-300 border border-cyan-700/40";
    if (job.status === "TAILORED") statusPillClass = "bg-indigo-900/60 text-indigo-300 border border-indigo-700/40";

    const daysAgo = job.days_ago !== undefined ? job.days_ago : 2;
    const freshnessTag = daysAgo <= 4 ? `🟢 ${daysAgo}d ago` : (daysAgo <= 9 ? `🟡 ${daysAgo}d ago` : `🔴 ${daysAgo}d ago`);

    return `
      <div onclick="selectJob('${job.id}')" class="job-card cursor-pointer p-4 rounded-xl border ${isSelected ? 'active border-blue-500 bg-blue-950/20' : 'border-slate-800 bg-slate-900/70 hover:border-slate-700'}">
        <div class="flex items-start justify-between gap-2">
          <div class="flex-1">
            <div class="flex items-center gap-2 mb-1 flex-wrap">
              <span class="text-[10px] font-bold px-1.5 py-0.5 rounded border ${badgeClass}">${badgeText}</span>
              <span class="text-[10px] px-1.5 py-0.5 rounded ${statusPillClass}">${job.status}</span>
              <span class="text-[10px] text-slate-400 bg-slate-950 px-1.5 py-0.5 rounded border border-slate-800">${freshnessTag}</span>
            </div>
            <h4 class="text-sm font-semibold text-white leading-snug">${escapeHtml(job.title)}</h4>
            <div class="text-xs text-blue-400 font-medium mt-0.5">${escapeHtml(job.company)}</div>
            <div class="text-[11px] text-slate-400 mt-0.5 flex items-center gap-1">
              <i data-lucide="map-pin" class="w-3 h-3 inline"></i>
              <span>${escapeHtml(job.location)}</span>
            </div>
          </div>
          <div class="text-right">
            <span class="text-sm font-black ${fit >= 70 ? 'text-emerald-400' : 'text-slate-400'}">${fit}%</span>
            <div class="text-[9px] text-slate-500 uppercase">Fit</div>
          </div>
        </div>
        <div class="mt-2.5 pt-2 border-t border-slate-800/80 flex items-center justify-between text-[11px]">
          <span class="text-slate-300 font-medium truncate max-w-[200px]">${escapeHtml(job.salary || 'Competitive')}</span>
          <span class="text-slate-500">${job.source || 'Aggregator'}</span>
        </div>
      </div>
    `;
  }).join("");

  lucide.createIcons();
}

function selectJob(jobId) {
  selectedJobId = jobId;
  const job = allJobs.find(j => j.id === jobId);
  if (!job) return;

  applyFilters();

  document.getElementById("emptyWorkspacePrompt").classList.add("hidden");
  const card = document.getElementById("activeJobCard");
  card.classList.remove("hidden");
  card.classList.add("flex");

  document.getElementById("activeJobMarket").innerText = job.market;
  document.getElementById("activeJobStatus").innerText = job.status;
  document.getElementById("activeJobTitle").innerText = job.title;
  document.getElementById("activeJobCompany").innerText = job.company;
  document.getElementById("activeJobLocation").innerText = job.location;
  document.getElementById("activeJobSalary").innerText = job.salary || "Undisclosed / Negotiable";
  document.getElementById("activeJobSponsor").innerText = job.sponsorship_stated || (job.market === "INDIA" ? "N/A (India Domestic)" : "Checking eligibility");
  document.getElementById("activeJobContact").innerText = `${job.contact_person || 'Hiring Team'} (${job.contact_email || 'Direct Portal'})`;

  const daysAgo = job.days_ago !== undefined ? job.days_ago : 2;
  const freshEl = document.getElementById("activeJobFreshness");
  if (daysAgo <= 4) {
    freshEl.innerText = `🟢 Posted ${daysAgo}d ago (Hot / Fresh)`;
    freshEl.className = "px-2 py-0.5 text-[10px] font-bold rounded bg-emerald-950 text-emerald-400 border border-emerald-700/50";
  } else if (daysAgo <= 9) {
    freshEl.innerText = `🟡 Posted ${daysAgo}d ago (Active Window)`;
    freshEl.className = "px-2 py-0.5 text-[10px] font-bold rounded bg-amber-950 text-amber-400 border border-amber-700/50";
  } else {
    freshEl.innerText = `🔴 Posted ${daysAgo}d ago (Stale/Late)`;
    freshEl.className = "px-2 py-0.5 text-[10px] font-bold rounded bg-red-950 text-red-400 border border-red-700/50";
  }

  document.getElementById("updateStatusSelect").value = job.status || "JEV_QUALIFIED";

  const jev = job.jev_evaluation || {};
  const fit = jev.fit_score || 0;
  document.getElementById("activeJobFitScore").innerText = `${fit}%`;
  document.getElementById("activeJobDecision").innerText = jev.decision || "PENDING";

  // Populate 5 Noul gates (Region, Freshness, Domain, Salary, Sponsor)
  const gatesBox = document.getElementById("jevGatesContainer");
  const regionNoul = jev.is_target_region || {};
  const freshNoul = jev.is_fresh_posting || {};
  const domainNoul = jev.is_domain_match || {};
  const salaryNoul = jev.is_salary_eligible || {};
  const sponsorNoul = jev.is_sponsorship_eligible || {};

  gatesBox.innerHTML = `
    <div class="p-2 rounded-lg ${regionNoul.value ? 'bg-emerald-950/40 border border-emerald-800/40 text-emerald-300' : 'bg-red-950/40 border border-red-800/40 text-red-300'}">
      <div class="font-bold flex items-center gap-1">${regionNoul.value ? '✓' : '✕'} Target Market</div>
      <div class="text-[10px] text-slate-400 mt-0.5 truncate" title="${regionNoul.rationale}">${job.market}</div>
    </div>
    <div class="p-2 rounded-lg ${freshNoul.value ? 'bg-emerald-950/40 border border-emerald-800/40 text-emerald-300' : 'bg-red-950/40 border border-red-800/40 text-red-300'}">
      <div class="font-bold flex items-center gap-1">${freshNoul.value ? '✓' : '✕'} Fresh Window</div>
      <div class="text-[10px] text-slate-400 mt-0.5 truncate" title="${freshNoul.rationale}">&le; 9d Active</div>
    </div>
    <div class="p-2 rounded-lg ${domainNoul.value ? 'bg-emerald-950/40 border border-emerald-800/40 text-emerald-300' : 'bg-red-950/40 border border-red-800/40 text-red-300'}">
      <div class="font-bold flex items-center gap-1">${domainNoul.value ? '✓' : '✕'} Chemical Domain</div>
      <div class="text-[10px] text-slate-400 mt-0.5 truncate" title="${domainNoul.rationale}">Polymer / Operations</div>
    </div>
    <div class="p-2 rounded-lg ${salaryNoul.value ? 'bg-emerald-950/40 border border-emerald-800/40 text-emerald-300' : 'bg-red-950/40 border border-red-800/40 text-red-300'}">
      <div class="font-bold flex items-center gap-1">${salaryNoul.value ? '✓' : '✕'} India >₹70L</div>
      <div class="text-[10px] text-slate-400 mt-0.5 truncate" title="${salaryNoul.rationale}">${job.market === 'INDIA' ? (salaryNoul.value ? 'Pass (>70L)' : 'Fail (<70L)') : 'N/A'}</div>
    </div>
    <div class="p-2 rounded-lg ${sponsorNoul.value ? 'bg-emerald-950/40 border border-emerald-800/40 text-emerald-300' : 'bg-red-950/40 border border-red-800/40 text-red-300'}">
      <div class="font-bold flex items-center gap-1">${sponsorNoul.value ? '✓' : '✕'} Visa Sponsor</div>
      <div class="text-[10px] text-slate-400 mt-0.5 truncate" title="${sponsorNoul.rationale}">${sponsorNoul.value ? 'Sponsor Verified' : 'No Sponsor'}</div>
    </div>
  `;

  const hlBox = document.getElementById("jevHighlightsBox");
  if (jev.rejection_reasons && jev.rejection_reasons.length > 0) {
    hlBox.innerHTML = `
      <div class="text-red-400 font-semibold mb-1">Disqualification Rationale:</div>
      <ul class="list-disc pl-4 text-slate-300 space-y-0.5">
        ${jev.rejection_reasons.map(r => `<li>${escapeHtml(r)}</li>`).join("")}
      </ul>
    `;
  } else if (jev.qualification_highlights && jev.qualification_highlights.length > 0) {
    hlBox.innerHTML = `
      <div class="text-emerald-400 font-semibold mb-1">Target Value Proposition Alignment:</div>
      <div class="flex flex-wrap gap-1.5 mt-1">
        ${jev.qualification_highlights.map(h => `<span class="px-2 py-0.5 rounded bg-emerald-900/30 text-emerald-300 text-[10px] border border-emerald-700/40">${escapeHtml(h)}</span>`).join("")}
      </div>
    `;
  } else {
    hlBox.innerHTML = "";
  }

  currentDocuments = null;
  document.getElementById("documentContentBox").innerText = `Click "Tailor CV & Letter" or "Send Application Mail" to dispatch tailored materials for ${job.title} at ${job.company}.`;
  document.getElementById("btnOpenHtml").classList.add("pointer-events-none", "opacity-50");
  switchTab("coverLetter");
  lucide.createIcons();
}

async function generateTailoredDocs() {
  if (!selectedJobId) return;
  const btn = document.getElementById("btnGenerateDocs");
  const origHtml = btn.innerHTML;
  btn.innerHTML = `<span class="animate-spin">⏳</span> Generating ATS Documents...`;
  btn.disabled = true;

  try {
    const res = await fetch(`/api/jobs/${selectedJobId}/generate-docs`, { method: "POST" });
    const data = await res.json();
    currentDocuments = data;

    const job = allJobs.find(j => j.id === selectedJobId);
    if (job) {
      if (job.status === "DISCOVERED" || job.status === "JEV_QUALIFIED") {
        job.status = "TAILORED";
        document.getElementById("activeJobStatus").innerText = "TAILORED";
        document.getElementById("updateStatusSelect").value = "TAILORED";
      }
    }
    updateKpis();
    applyFilters();

    const openBtn = document.getElementById("btnOpenHtml");
    openBtn.classList.remove("pointer-events-none", "opacity-50");
    openBtn.href = data.file_links.cover_letter_pdf || data.file_links.cover_letter_html;

    switchTab(activeTab);
  } catch (err) {
    alert("Error generating documents: " + err.message);
  } finally {
    btn.innerHTML = origHtml;
    btn.disabled = false;
    lucide.createIcons();
  }
}

async function showFollowUpTab() {
  switchTab("followUp");
}

function switchTab(tabName) {
  activeTab = tabName;
  document.querySelectorAll(".doc-tab").forEach(t => t.classList.remove("active"));
  
  const contentBox = document.getElementById("documentContentBox");
  const openBtn = document.getElementById("btnOpenHtml");

  if (tabName === "coverLetter") {
    document.getElementById("tabCoverLetter").classList.add("active");
    if (currentDocuments) {
      contentBox.innerText = currentDocuments.cover_letter.markdown;
      const link = currentDocuments.file_links.cover_letter_pdf || currentDocuments.file_links.cover_letter_html;
      openBtn.href = link ? `${link}?t=${Date.now()}` : "#";
    }
  } else if (tabName === "resume") {
    document.getElementById("tabResume").classList.add("active");
    if (currentDocuments) {
      contentBox.innerText = currentDocuments.resume.markdown;
      const link = currentDocuments.file_links.resume_pdf || currentDocuments.file_links.resume_html;
      openBtn.href = link ? `${link}?t=${Date.now()}` : "#";
    }
  } else if (tabName === "followUp") {
    document.getElementById("tabFollowUp").classList.add("active");
    loadFollowUpEmail();
  }
}

async function loadFollowUpEmail() {
  if (!selectedJobId) return;
  const contentBox = document.getElementById("documentContentBox");
  contentBox.innerText = "Drafting recruiter follow-up message...";

  try {
    const res = await fetch(`/api/jobs/${selectedJobId}/follow-up?stage=1`);
    const emailData = await res.json();
    contentBox.innerText = `SUBJECT: ${emailData.subject}\n\n${emailData.body}`;
  } catch (err) {
    contentBox.innerText = "Error drafting follow up.";
  }
}

function copyCurrentDoc() {
  const content = document.getElementById("documentContentBox").innerText;
  navigator.clipboard.writeText(content).then(() => {
    alert("Copied document to clipboard!");
  });
}

function refreshSavedJob(savedJob) {
  allJobs = allJobs.map(job => job.id === savedJob.id ? savedJob : job);
  if (selectedJobId === savedJob.id) {
    document.getElementById("activeJobStatus").innerText = savedJob.status;
    document.getElementById("updateStatusSelect").value = savedJob.status;
  }
  updateKpis();
  applyFilters();
}

async function updateJobStatus() {
  const job = allJobs.find(job => job.id === selectedJobId);
  if (!job) return;
  const select = document.getElementById("updateStatusSelect");
  const newStatus = select.value;
  select.disabled = true;
  try {
    const res = await fetch(`/api/jobs/${encodeURIComponent(job.id)}/status`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Could not save status.");
    refreshSavedJob(data.job);
  } catch (err) {
    if (selectedJobId === job.id) select.value = job.status;
    alert("Failed to update status: " + err.message);
  } finally {
    select.disabled = false;
  }
}

async function runHarvest() {
  const btn = document.getElementById("btnHarvest");
  btn.innerHTML = `<span class="animate-spin">⏳</span> Syncing Fresh Jobs...`;
  btn.disabled = true;

  try {
    const res = await fetch("/api/scrape/run", { method: "POST" });
    const isJson = res.headers.get("content-type")?.includes("application/json");
    const data = isJson ? await res.json() : null;
    if (!res.ok || !data) {
      throw new Error(data?.detail || (res.status === 504
        ? "The job search timed out. Try again."
        : `The server could not complete the sync (HTTP ${res.status}). Try again.`));
    }
    alert(data.message);
    await loadJobs();
  } catch (err) {
    alert("Harvest error: " + err.message);
  } finally {
    btn.innerHTML = `<i data-lucide="refresh-cw" class="w-3.5 h-3.5"></i><span>Sync Fresh Jobs</span>`;
    btn.disabled = false;
    lucide.createIcons();
  }
}

async function handleAddCustomJob(e) {
  e.preventDefault();
  const jobPayload = {
    title: document.getElementById("custTitle").value,
    company: document.getElementById("custCompany").value,
    location: document.getElementById("custLocation").value,
    salary: document.getElementById("custSalary").value,
    contact_email: document.getElementById("custContact").value,
    description: document.getElementById("custDesc").value
  };

  try {
    const res = await fetch("/api/jobs/custom", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(jobPayload)
    });
    const data = await res.json();
    document.getElementById("customJobModal").classList.add("hidden");
    document.getElementById("customJobModal").classList.remove("flex");
    document.getElementById("customJobForm").reset();

    await loadJobs();
    if (data.job?.id) {
      selectJob(data.job.id);
    }
  } catch (err) {
    alert("Failed to add job: " + err.message);
  }
}

function escapeHtml(str) {
  if (!str) return "";
  return str.replace(/[&<>"']/g, function(m) {
    return {
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#039;'
    }[m];
  });
}
