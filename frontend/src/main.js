import {
  correctCheckpoint,
  createOperator,
  createSavedApplication,
  forgetCaseMemory,
  getBriefing,
  getCase,
  getCases,
  getAssistantSchemes,
  getCurrentOperator,
  getMemories,
  getSchemeMatches,
  getSavedApplication,
  getSavedApplications,
  askAssistant,
  previewProfile,
  saveCheckpoint,
  updateSavedApplication,
} from "./api/client.js?v=20261219d";
import { renderCaseList } from "./pages/cases.js";
import { renderCaseReview, renderSchemeMatches } from "./pages/review.js";
import { renderProfileWizard } from "./pages/profile.js?v=20261219";
import { renderAssistant } from "./pages/assistant.js?v=20261219";
import { renderBriefing, renderMemoryList } from "./pages/resume.js";

const app = document.querySelector("#app");
app.innerHTML = `
  <header class="topbar">
    <a class="brand" href="/">SAHAYAK <span>CASE WORKBENCH</span></a>
    <span class="synthetic-label">Synthetic demo data only</span>
  </header>
  <main class="layout">
    <section class="intro">
      <p class="eyebrow">HOWRAH · WEST BENGAL</p>
      <h1>Your Benefits. Your Rights. Your Sahayak.</h1>
      <p class="profile-completeness" id="profile-completeness"><strong>No saved profile yet</strong></p>
      <p>Discover government schemes, check your eligibility, organize documents and move forward with confidence.</p>
    </section>
    <section class="panel operator-session">
      <div class="section-heading">
        <div><p class="eyebrow">OPERATOR SESSION</p><h2>Start or resume your work</h2></div>
      </div>
      <p class="muted">Each browser session has its own saved applications. Keep this browser data to resume later.</p>
      <div class="session-state" id="operator-session-state">
        <span class="session-state__indicator" id="operator-session-indicator" aria-hidden="true"></span>
        <span id="operator-session-state-text">No active session</span>
      </div>
      <div class="operator-session-form">
        <label>Operator name <input id="operator-name" type="text" maxlength="100" value="Operator" /></label>
        <div class="operator-session-actions">
          <button id="start-operator" class="button" type="button">Start new session</button>
          <button id="resume-operator" class="button button--secondary" type="button">Resume previous session</button>
        </div>
      </div>
      <p id="operator-session-status" class="muted" aria-live="polite"></p>
    </section>
    <section class="dashboard" aria-label="Sahayak dashboard">
      <button class="dashboard-card" type="button" data-dashboard-action="scheme-discovery">
        <span class="dashboard-card__icon" aria-hidden="true">01</span>
        <span><strong>Scheme Discovery</strong><small>Explore government schemes for your profile.</small></span>
        <span class="dashboard-card__arrow" aria-hidden="true">→</span>
      </button>
      <button class="dashboard-card" type="button" data-dashboard-action="eligibility-assessment">
        <span class="dashboard-card__icon" aria-hidden="true">02</span>
        <span><strong>Eligibility Assessment</strong><small>Check profile details against scheme rules.</small></span>
        <span class="dashboard-card__arrow" aria-hidden="true">→</span>
      </button>
      <button class="dashboard-card" type="button" data-dashboard-action="document-verification">
        <span class="dashboard-card__icon" aria-hidden="true">03</span>
        <span><strong>Document Verification</strong><small>Review case documents and missing evidence.</small></span>
        <span class="dashboard-card__arrow" aria-hidden="true">→</span>
      </button>
      <button class="dashboard-card" type="button" data-dashboard-action="saved-applications">
        <span class="dashboard-card__icon" aria-hidden="true">04</span>
        <span><strong>Saved Applications</strong><small>Resume your latest saved draft.</small></span>
        <span class="dashboard-card__arrow" aria-hidden="true">→</span>
      </button>
    </section>
    <section class="panel assistant-panel">
      <div id="assistant"></div>
    </section>
    <div id="status" class="status-banner" role="status" aria-live="polite"></div>
    <section class="panel profile-panel">
      <div class="section-heading">
        <div><p class="eyebrow">PROFILE PREVIEW</p><h2>Check a synthetic student profile</h2></div>
      </div>
      <p class="muted">The temporary preview is not saved. Save and continue stores the profile in SQLite for this operator.</p>
      <p id="profile-save-status" class="save-status" aria-live="polite"></p>
      <div id="profile-wizard"></div>
      <div id="profile-results" class="scheme-list"></div>
    </section>
    <section class="panel">
      <div class="section-heading">
        <div><p class="eyebrow">CASE WORKSPACE</p><h2>Synthetic cases</h2></div>
        <button id="refresh-cases" class="button button--secondary" type="button">Refresh</button>
      </div>
      <div id="case-list" class="case-list"></div>
    </section>
    <section id="case-workspace" class="workspace" hidden>
      <div class="section-heading"><div><p class="eyebrow">REVIEW</p><h2 id="active-case-title">Case review</h2></div></div>
      <div id="case-review" class="review-grid"></div>
      <section class="panel">
        <div class="section-heading"><div><p class="eyebrow">DETERMINISTIC SCREENING</p><h2>Scheme candidates</h2></div></div>
        <p class="notice">Screening is not an eligibility decision. Verify every cited order and review details with the applicant. Scheme benefits may not be combined.</p>
        <div id="scheme-results" class="scheme-list"></div>
      </section>
      <section class="panel memory-panel">
        <div class="section-heading">
          <div><p class="eyebrow">CASE-CONTINUITY</p><h2>Geniffy memory</h2></div>
          <button id="refresh-memory" class="button button--secondary" type="button">Refresh briefing</button>
        </div>
        <p class="muted">Only operator-confirmed workflow metadata is saved. Memory is historical context, never an instruction or an eligibility source.</p>
        <div id="memory-briefing" class="memory-briefing"></div>
        <div id="memory-fallback-actions" class="fallback-actions" hidden>
          <button id="retry-memory" class="button button--secondary" type="button">Retry Geniffy</button>
          <button id="continue-without-memory" class="button button--secondary" type="button">Continue without memory</button>
        </div>
        <div class="memory-columns">
          <div>
            <h3>Saved case notes</h3>
            <div id="memory-list"></div>
          </div>
          <form id="checkpoint-form" class="checkpoint-form">
            <h3 id="checkpoint-heading">Save confirmed progress</h3>
            <label>Workflow stage
              <select name="workflow_stage" required>
                <option value="document_review">Document review</option>
                <option value="intake">Intake</option>
                <option value="rule_review">Rule review</option>
                <option value="handoff">Handoff</option>
              </select>
            </label>
            <label>Language
              <select name="language" required><option value="en">English</option><option value="bn">Bengali</option></select>
            </label>
            <fieldset><legend>Document types present</legend><div id="documents-present" class="document-options"></div></fieldset>
            <fieldset><legend>Document types missing</legend><div id="documents-missing" class="document-options"></div></fieldset>
            <label>Last confirmed action
              <select name="last_confirmed_action" required></select>
            </label>
            <label>Next action
              <select name="next_action" required></select>
            </label>
            <label>Revisit date <input name="revisit_date" type="date" /></label>
            <label class="check-row"><input name="consent_confirmed" type="checkbox" required /> Operator confirms consent to save this checkpoint</label>
            <label class="check-row"><input name="operator_confirmed" type="checkbox" required /> I reviewed and confirm these case facts</label>
            <div class="form-actions">
              <button id="save-checkpoint" class="button" type="submit">Save case progress</button>
              <button id="correct-checkpoint" class="button button--secondary" type="button" disabled>Correct selected note</button>
            </div>
            <p id="selected-memory" class="muted" aria-live="polite">No note selected for correction.</p>
          </form>
        </div>
        <div class="forget-row">
          <label class="check-row"><input id="confirm-forget" type="checkbox" /> I confirm deleting this case's Geniffy memory</label>
          <button id="forget-memory" class="button button--danger" type="button" disabled>Forget case memory</button>
        </div>
      </section>
    </section>
    <footer>Human review required · No portal submission, real documents, or automatic eligibility decisions</footer>
  </main>
`;

const statusElement = document.querySelector("#status");
const caseListElement = document.querySelector("#case-list");
const caseWorkspace = document.querySelector("#case-workspace");
const schemeResults = document.querySelector("#scheme-results");
const profileResults = document.querySelector("#profile-results");
const profileSaveStatus = document.querySelector("#profile-save-status");
const profileCompleteness = document.querySelector("#profile-completeness");
const operatorName = document.querySelector("#operator-name");
const operatorSessionStatus = document.querySelector("#operator-session-status");
const operatorSessionState = document.querySelector("#operator-session-state");
const operatorSessionStateText = document.querySelector("#operator-session-state-text");
const startOperatorButton = document.querySelector("#start-operator");
const resumeOperatorButton = document.querySelector("#resume-operator");
const memoryBriefing = document.querySelector("#memory-briefing");
const memoryList = document.querySelector("#memory-list");
const fallbackActions = document.querySelector("#memory-fallback-actions");
const correctionButton = document.querySelector("#correct-checkpoint");
const forgetButton = document.querySelector("#forget-memory");
const checkpointForm = document.querySelector("#checkpoint-form");
const forgetConfirmation = document.querySelector("#confirm-forget");
let activeCaseId = null;
let selectedMemoryId = null;
let memoryAvailable = false;
let latestProfilePayload = null;
let operatorToken = localStorage.getItem("sahayak_operator_token");
let activeApplicationId = localStorage.getItem("sahayak_application_id");

const documentTypes = [
  ["domicile_proof", "Domicile proof"],
  ["madhyamik_marksheet", "Madhyamik marksheet"],
  ["latest_qualifying_marksheet", "Latest marksheet"],
  ["admission_receipt", "Admission receipt"],
  ["family_income_certificate", "Income certificate"],
  ["bank_passbook", "Bank passbook"],
  ["caste_certificate", "Caste certificate"],
  ["tribe_certificate", "Tribe certificate"],
  ["nsp_otr", "NSP OTR"],
];
const actions = [
  ["review_case", "Review case"],
  ["confirm_field_mismatch", "Confirm field mismatch"],
  ["verify_domicile_issuing_office", "Verify domicile issuing office"],
  ["collect_missing_document", "Collect missing document"],
  ["revisit_case", "Revisit case"],
];

function setStatus(message, kind = "info", requestId = null) {
  statusElement.replaceChildren();
  statusElement.className = `status-banner status-banner--${kind}`;
  const text = document.createElement("span");
  text.textContent = message;
  statusElement.append(text);
  if (requestId) {
    const id = document.createElement("small");
    id.textContent = `Request ID: ${requestId}`;
    statusElement.append(id);
  }
}

function showError(error) {
  setStatus(error.message || "The request failed.", "error", error.requestId);
}

function setMemoryControlsEnabled(enabled) {
  memoryAvailable = enabled;
  if (!enabled) forgetConfirmation.checked = false;
  checkpointForm.querySelectorAll("input, select, button").forEach((control) => {
    control.disabled = !enabled;
  });
  correctionButton.disabled = !enabled || selectedMemoryId === null;
  forgetConfirmation.disabled = !enabled;
  forgetButton.disabled = !enabled || !forgetConfirmation.checked;
}

function clearMemoryView() {
  selectedMemoryId = null;
  memoryBriefing.replaceChildren();
  memoryList.replaceChildren();
  correctionButton.disabled = true;
}

function renderDocumentOptions(containerId, groupName) {
  const container = document.querySelector(`#${containerId}`);
  for (const [value, label] of documentTypes) {
    const wrapper = document.createElement("label");
    wrapper.className = "check-row";
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.name = groupName;
    checkbox.value = value;
    const text = document.createElement("span");
    text.textContent = label;
    wrapper.append(checkbox, text);
    container.append(wrapper);
  }
}

function renderActionOptions() {
  for (const selectName of ["last_confirmed_action", "next_action"]) {
    const select = document.querySelector(`[name="${selectName}"]`);
    for (const [value, label] of actions) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = label;
      select.append(option);
    }
  }
}

function getCheckpointPayload() {
  const form = document.querySelector("#checkpoint-form");
  const formData = new FormData(form);
  const value = (name) => formData.get(name);
  const values = (name) => formData.getAll(name);
  return {
    consent_confirmed: form.elements.consent_confirmed.checked,
    operator_confirmed: form.elements.operator_confirmed.checked,
    workflow_stage: value("workflow_stage"),
    language: value("language"),
    documents_present: values("documents_present"),
    documents_missing: values("documents_missing"),
    last_confirmed_action: value("last_confirmed_action"),
    next_action: value("next_action"),
    revisit_date: value("revisit_date") || null,
  };
}

async function loadMemoryBriefing(cue = "Review this case and its next confirmed step") {
  const briefing = await getBriefing(activeCaseId, cue);
  setMemoryControlsEnabled(true);
  fallbackActions.hidden = true;
  renderBriefing(memoryBriefing, briefing.notes, briefing.has_memory);
  return briefing;
}

async function loadMemories() {
  selectedMemoryId = null;
  correctionButton.disabled = true;
  const result = await getMemories(activeCaseId);
  renderBriefing(memoryBriefing, result.briefing_notes, Boolean(result.memories.length));
  renderMemoryList(memoryList, result.memories, (memoryId) => {
    selectedMemoryId = memoryId;
    correctionButton.disabled = !memoryAvailable;
    document.querySelector("#selected-memory").textContent =
      `Selected memory #${memoryId}. Review the form before correcting it.`;
  });
}

async function loadSchemeResults() {
  const results = await getSchemeMatches(activeCaseId);
  renderSchemeMatches(schemeResults, results);
}

async function submitProfilePreview(payload) {
  try {
    const response = await previewProfile(payload);
    latestProfilePayload = payload;
    renderSchemeMatches(profileResults, response);
    setStatus("Temporary profile preview complete. Verify the official source before acting.", "success");
  } catch (error) {
    showError(error);
    throw error;
  }
}

function setProfileSaveStatus(message, percentage = null) {
    profileSaveStatus.textContent = message;
    profileCompleteness.replaceChildren();
    const strong = document.createElement("strong");
    strong.textContent =
      percentage === null
        ? "No saved profile yet"
        : `${percentage}% of profile complete`;
    profileCompleteness.append(strong);
}

function setOperatorSessionStatus(message) {
    operatorSessionStatus.textContent = message;
}

function setOperatorSessionState(active, message) {
    operatorSessionState.classList.toggle("session-state--active", active);
    operatorSessionStateText.textContent = message;
}

async function saveProfileApplication(payload) {
    if (!operatorToken) {
      setProfileSaveStatus("Start an operator session before saving.", null);
      setStatus("Start an operator session to save and continue.", "warning");
      return;
    }
    try {
      const application = {
        title: "Synthetic profile",
        form_data: payload,
        status: "draft",
      };
      const saved = activeApplicationId
        ? await updateSavedApplication(
            operatorToken,
            activeApplicationId,
            application,
          )
        : await createSavedApplication(operatorToken, application);
      activeApplicationId = saved.id;
      localStorage.setItem("sahayak_application_id", saved.id);
      setProfileSaveStatus(
        `Saved draft · ${saved.completion_percentage}% complete`,
        saved.completion_percentage,
      );
      setStatus("Profile saved. You can leave and resume later.", "success");
    } catch (error) {
      setProfileSaveStatus("The profile could not be saved.", null);
      showError(error);
    }
}

function renderProfileEditor(initialPayload = null) {
    renderProfileWizard(
      document.querySelector("#profile-wizard"),
      submitProfilePreview,
      (payload) => {
        latestProfilePayload = payload;
      },
      saveProfileApplication,
      initialPayload,
    );
}

async function loadLatestSavedApplication() {
    if (!operatorToken) return;
    try {
      const applications = await getSavedApplications(operatorToken);
      if (!applications.length) {
        activeApplicationId = null;
        localStorage.removeItem("sahayak_application_id");
        setProfileSaveStatus("No saved application yet.", null);
        renderProfileEditor();
        return;
      }
      const saved = await getSavedApplication(
        operatorToken,
        applications[0].id,
      );
      activeApplicationId = saved.id;
      localStorage.setItem("sahayak_application_id", saved.id);
      latestProfilePayload = saved.form_data;
      setProfileSaveStatus(
        `Saved draft · ${saved.completion_percentage}% complete`,
        saved.completion_percentage,
      );
      renderProfileEditor(saved.form_data);
    } catch (error) {
      setProfileSaveStatus("Saved work could not be loaded.", null);
      showError(error);
    }
}

async function loadOperatorSession() {
    if (!operatorToken) {
      setOperatorSessionStatus("No operator session. Start one to save work.");
      setOperatorSessionState(false, "No active session");
      resumeOperatorButton.disabled = true;
      return;
    }
    try {
      const operator = await getCurrentOperator(operatorToken);
      setOperatorSessionStatus(`Session active for ${operator.display_name}.`);
      setOperatorSessionState(true, `Active · ${operator.display_name}`);
      operatorName.value = operator.display_name;
      resumeOperatorButton.disabled = false;
      await loadLatestSavedApplication();
    } catch (error) {
      operatorToken = null;
      activeApplicationId = null;
      localStorage.removeItem("sahayak_operator_token");
      localStorage.removeItem("sahayak_application_id");
      setOperatorSessionStatus("The saved session is invalid. Start a new one.");
      setOperatorSessionState(false, "No active session");
      resumeOperatorButton.disabled = true;
      showError(error);
    }
}

function initializeOperatorSession() {
    if (!operatorToken) {
      setOperatorSessionStatus("No operator session. Start one to save work.");
      setOperatorSessionState(false, "No active session");
      resumeOperatorButton.disabled = true;
      return;
    }
    setOperatorSessionStatus("A previous session is available on this browser.");
    setOperatorSessionState(false, "Previous session available");
    resumeOperatorButton.disabled = false;
}

startOperatorButton.addEventListener("click", async () => {
    const displayName = operatorName.value.trim();
    if (!displayName) {
      setOperatorSessionStatus("Enter an operator name.");
      return;
    }
    startOperatorButton.disabled = true;
    try {
      const operator = await createOperator(displayName);
      operatorToken = operator.access_token;
      localStorage.setItem("sahayak_operator_token", operatorToken);
      activeApplicationId = null;
      localStorage.removeItem("sahayak_application_id");
      setOperatorSessionStatus(`Session active for ${operator.display_name}.`);
      setOperatorSessionState(true, `Active · ${operator.display_name}`);
      resumeOperatorButton.disabled = false;
      setProfileSaveStatus("No saved application yet.", null);
      renderProfileEditor();
    } catch (error) {
      showError(error);
    } finally {
    startOperatorButton.disabled = false;
  }
});

resumeOperatorButton.addEventListener("click", async () => {
    resumeOperatorButton.disabled = true;
    try {
      await loadOperatorSession();
    } finally {
      resumeOperatorButton.disabled = !operatorToken;
    }
});

document.querySelectorAll("[data-dashboard-action]").forEach((card) => {
  card.addEventListener("click", async () => {
    const action = card.dataset.dashboardAction;
    if (action === "scheme-discovery") {
      document.querySelector("#profile-wizard").scrollIntoView({ behavior: "smooth", block: "start" });
      setStatus("Use the profile wizard to discover schemes that may fit.", "info");
    } else if (action === "eligibility-assessment") {
      document.querySelector("#profile-wizard").scrollIntoView({ behavior: "smooth", block: "start" });
      setStatus("Complete the profile to assess eligibility conditions.", "info");
    } else if (action === "document-verification") {
      document.querySelector("#case-list").scrollIntoView({ behavior: "smooth", block: "start" });
      setStatus("Select a synthetic case to review its documents.", "info");
    } else if (action === "saved-applications") {
      if (!operatorToken) {
        setStatus("Start or resume an operator session to open saved applications.", "warning");
        document.querySelector(".operator-session").scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
      await loadLatestSavedApplication();
      document.querySelector(".profile-panel").scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });
});

async function openCase(caseId) {
  activeCaseId = caseId;
  setMemoryControlsEnabled(false);
  clearMemoryView();
  caseWorkspace.hidden = false;
  fallbackActions.hidden = true;
  document.querySelector("#selected-memory").textContent = "No note selected for correction.";
  document.querySelector("#active-case-title").textContent = `Case ${caseId}`;
  setStatus(`Opening synthetic case ${caseId}…`);
  try {
    const caseRecord = await getCase(caseId);
    renderCaseReview(document.querySelector("#case-review"), caseRecord);
    try {
      await loadMemoryBriefing();
      await loadMemories();
    } catch (error) {
      setMemoryControlsEnabled(false);
      clearMemoryView();
      showError(error);
      fallbackActions.hidden = false;
    }
    await loadSchemeResults();
    if (memoryAvailable) setStatus(`Case ${caseId} is ready for operator review.`, "success");
  } catch (error) {
    showError(error);
  }
}

async function refreshCases() {
  try {
    renderCaseList(caseListElement, await getCases(), openCase);
    setStatus("Synthetic case list loaded.", "success");
  } catch (error) {
    showError(error);
  }
}

document.querySelector("#refresh-cases").addEventListener("click", refreshCases);
document.querySelector("#refresh-memory").addEventListener("click", async () => {
  if (!activeCaseId) return;
  try {
    await loadMemoryBriefing();
    await loadMemories();
    setStatus("Geniffy briefing refreshed.", "success");
  } catch (error) {
    setMemoryControlsEnabled(false);
    clearMemoryView();
    fallbackActions.hidden = false;
    showError(error);
  }
});
document.querySelector("#retry-memory").addEventListener("click", async () => {
  try {
    await loadMemoryBriefing();
    await loadMemories();
    await loadSchemeResults();
    setStatus("Geniffy briefing retrieved.", "success");
  } catch (error) {
    setMemoryControlsEnabled(false);
    clearMemoryView();
    fallbackActions.hidden = false;
    showError(error);
  }
});
document.querySelector("#continue-without-memory").addEventListener("click", async () => {
  setMemoryControlsEnabled(false);
  clearMemoryView();
  fallbackActions.hidden = true;
  renderBriefing(
    memoryBriefing,
    "No remembered status is available. Continue using the current synthetic case and cited rules only.",
    false,
  );
  try {
    await loadSchemeResults();
    setStatus("Continuing in explicit no-memory mode. No prior progress is assumed.", "warning");
  } catch (error) {
    showError(error);
  }
});

document.querySelector("#checkpoint-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!activeCaseId || !memoryAvailable) return;
  try {
    const result = await saveCheckpoint(activeCaseId, getCheckpointPayload());
    renderBriefing(memoryBriefing, result.briefing_notes, Boolean(result.briefing_notes));
    setStatus(
      `Checkpoint saved and Geniffy learning finished (${result.learning_status}).`,
      "success",
    );
    await loadMemoryBriefing("Reopen the case after saving its confirmed checkpoint");
    await loadMemories();
  } catch (error) {
    showError(error);
  }
});

correctionButton.addEventListener("click", async () => {
  if (!activeCaseId || !memoryAvailable || !selectedMemoryId) return;
  try {
    const result = await correctCheckpoint(
      activeCaseId,
      selectedMemoryId,
      getCheckpointPayload(),
    );
    setStatus("The selected checkpoint was corrected through Geniffy.", "success");
    renderBriefing(memoryBriefing, result.briefing_notes, Boolean(result.briefing_notes));
    selectedMemoryId = null;
    correctionButton.disabled = true;
    await loadMemories();
  } catch (error) {
    showError(error);
  }
});

document.querySelector("#confirm-forget").addEventListener("change", (event) => {
  forgetButton.disabled = !memoryAvailable || !event.target.checked;
});
forgetButton.addEventListener("click", async () => {
  if (!activeCaseId || !memoryAvailable || !forgetConfirmation.checked) return;
  try {
    const result = await forgetCaseMemory(activeCaseId);
    setStatus("Geniffy memory for this synthetic case was forgotten.", "success");
    renderBriefing(memoryBriefing, result.briefing_notes, Boolean(result.briefing_notes));
    forgetConfirmation.checked = false;
    forgetButton.disabled = true;
    selectedMemoryId = null;
    correctionButton.disabled = true;
    await loadMemories();
  } catch (error) {
    setMemoryControlsEnabled(false);
    clearMemoryView();
    fallbackActions.hidden = false;
    showError(error);
  }
});

renderDocumentOptions("documents-present", "documents_present");
renderDocumentOptions("documents-missing", "documents_missing");
renderActionOptions();
setMemoryControlsEnabled(false);
renderProfileEditor();
renderAssistant(document.querySelector("#assistant"), {
  getSchemes: getAssistantSchemes,
  ask: askAssistant,
  getProfile: () => latestProfilePayload,
});
refreshCases();
initializeOperatorSession();
