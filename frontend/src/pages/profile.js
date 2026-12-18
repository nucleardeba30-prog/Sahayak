const documentTypes = [
  ["domicile_proof", "Domicile proof"],
  ["latest_qualifying_marksheet", "Latest qualifying marksheet"],
  ["family_income_certificate", "Income certificate"],
  ["bank_passbook", "Bank passbook"],
  ["caste_certificate", "Caste certificate"],
  ["tribe_certificate", "Tribe certificate"],
  ["nsp_otr", "NSP OTR"],
];

function createOption(value, label) {
  const option = document.createElement("option");
  option.value = value;
  option.textContent = label;
  return option;
}

function createSelect(name, label, options, help = "") {
  const wrapper = document.createElement("label");
  wrapper.className = "profile-field";
  const text = document.createElement("span");
  text.textContent = label;
  const select = document.createElement("select");
  select.name = name;
  select.append(createOption("", "Skip / unknown"));
  for (const [value, optionLabel] of options) {
    select.append(createOption(value, optionLabel));
  }
  wrapper.append(text, select);
  if (help) {
    const hint = document.createElement("small");
    hint.textContent = help;
    wrapper.append(hint);
  }
  return wrapper;
}

function createNumber(name, label, min, max, help = "") {
  const wrapper = document.createElement("label");
  wrapper.className = "profile-field";
  const text = document.createElement("span");
  text.textContent = label;
  const input = document.createElement("input");
  input.type = "number";
  input.name = name;
  input.min = String(min);
  input.max = String(max);
  input.step = name === "qualifying_marks_percent" ? "0.1" : "1";
  wrapper.append(text, input);
  if (help) {
    const hint = document.createElement("small");
    hint.textContent = help;
    wrapper.append(hint);
  }
  return wrapper;
}

function setValue(form, name, value) {
  const control = form.elements.namedItem(name);
  if (control && value !== null && value !== undefined) {
    control.value = String(value);
  }
}

function getBooleanSelectValue(form, name) {
  const value = form.elements.namedItem(name)?.value;
  if (value === "true") return true;
  if (value === "false") return false;
  return null;
}

function getTextValue(form, name) {
  const value = form.elements.namedItem(name)?.value;
  return value === "" ? null : value;
}

function getNumberValue(form, name) {
  const value = form.elements.namedItem(name)?.value;
  return value === "" ? null : Number(value);
}

function gatherPayload(form) {
  const documents = {};
  for (const [documentType] of documentTypes) {
    const status = form.elements.namedItem(`document_${documentType}`)?.value;
    if (status) documents[documentType] = status;
  }
  return {
    declared_residence_state: getTextValue(form, "declared_residence_state"),
    document_residence_state: getTextValue(form, "document_residence_state"),
    confirmed_residence_state: getTextValue(form, "confirmed_residence_state"),
    district: getTextValue(form, "district"),
    course_level: getTextValue(form, "course_level"),
    qualifying_exam_board: getTextValue(form, "qualifying_exam_board"),
    qualifying_marks_percent: getNumberValue(form, "qualifying_marks_percent"),
    qualifying_exam_year: getNumberValue(form, "qualifying_exam_year"),
    no_year_gap: getBooleanSelectValue(form, "no_year_gap"),
    annual_family_income_inr: getNumberValue(form, "annual_family_income_inr"),
    post_matric_study: getBooleanSelectValue(form, "post_matric_study"),
    recognized_course: getBooleanSelectValue(form, "recognized_course"),
    social_category: getTextValue(form, "social_category"),
    nsp_otr_complete: getBooleanSelectValue(form, "nsp_otr_complete"),
    documents,
  };
}

function formatValue(value) {
  if (value === null || value === undefined || value === "") return "Unknown / skipped";
  if (value === true) return "Yes";
  if (value === false) return "No";
  return String(value);
}

function renderReview(container, payload, renderForm, onSubmit, onSave) {
  container.replaceChildren();
  const heading = document.createElement("h3");
  heading.textContent = "Review synthetic profile";
  const summary = document.createElement("dl");
  summary.className = "profile-review";
  const labels = {
    declared_residence_state: "Declared residence",
    document_residence_state: "Document residence",
    confirmed_residence_state: "Confirmed residence",
    district: "District",
    course_level: "Study level",
    qualifying_exam_board: "Qualifying board",
    qualifying_marks_percent: "Qualifying marks",
    qualifying_exam_year: "Pass year",
    no_year_gap: "No year gap",
    annual_family_income_inr: "Annual family income",
    post_matric_study: "Post-matric study",
    recognized_course: "Recognized course",
    social_category: "Social category",
    nsp_otr_complete: "NSP OTR complete",
  };
  for (const [field, label] of Object.entries(labels)) {
    const row = document.createElement("div");
    const term = document.createElement("dt");
    term.textContent = label;
    const definition = document.createElement("dd");
    definition.textContent = formatValue(payload[field]);
    row.append(term, definition);
    summary.append(row);
  }
  const documentStatus = document.createElement("p");
  documentStatus.className = "muted";
  const statuses = Object.entries(payload.documents);
  documentStatus.textContent = statuses.length
    ? statuses.map(([key, value]) => `${key.replaceAll("_", " ")}: ${value}`).join(" · ")
    : "Document statuses: unknown / skipped";
  const actions = document.createElement("div");
  actions.className = "form-actions";
  const editButton = document.createElement("button");
  editButton.type = "button";
  editButton.className = "button button--secondary";
  editButton.textContent = "Edit answers";
  editButton.addEventListener("click", () => renderForm(payload));
  const runButton = document.createElement("button");
  runButton.type = "button";
  runButton.className = "button";
  runButton.textContent = "Run temporary preview";
  runButton.addEventListener("click", async () => {
    runButton.disabled = true;
    runButton.textContent = "Checking rules…";
    try {
      await onSubmit(payload);
    } finally {
      runButton.disabled = false;
      runButton.textContent = "Run temporary preview";
    }
  });
  const saveButton = document.createElement("button");
  saveButton.type = "button";
  saveButton.className = "button button--secondary";
  saveButton.textContent = "Save and continue";
  saveButton.addEventListener("click", async () => {
    saveButton.disabled = true;
    saveButton.textContent = "Saving…";
    try {
      await onSave(payload);
    } finally {
      saveButton.disabled = false;
      saveButton.textContent = "Save and continue";
    }
  });
  actions.append(editButton, runButton, saveButton);
  container.append(heading, summary, documentStatus, actions);
}

function renderForm(
  container,
  initialPayload,
  onSubmit,
  onProfileChange,
  onSave,
) {
  container.replaceChildren();
  const form = document.createElement("form");
  form.className = "profile-form";
  const heading = document.createElement("h3");
  heading.textContent = "Enter a synthetic profile";
  const scope = document.createElement("p");
  scope.className = "notice";
  scope.textContent =
    "This prototype covers Howrah, West Bengal student-support schemes only. " +
    "Leave unclear answers on Skip / unknown.";
  const grid = document.createElement("div");
  grid.className = "profile-grid";
  grid.append(
    createSelect("declared_residence_state", "Declared residence state", [
      ["West Bengal", "West Bengal"],
    ], "The person's own answer."),
    createSelect("document_residence_state", "Document residence state", [
      ["West Bengal", "West Bengal"],
      ["Demo State", "Demo State"],
    ], "Synthetic evidence only; never enter a real document."),
    createSelect("confirmed_residence_state", "Operator-confirmed residence", [
      ["West Bengal", "West Bengal"],
    ], "Leave unknown when the declared and document values conflict."),
    createSelect("district", "District", [["Howrah", "Howrah"]]),
    createSelect("course_level", "Current study level", [
      ["UG", "Undergraduate"],
      ["PG", "Postgraduate"],
      ["HS", "Higher Secondary"],
      ["Diploma", "Diploma"],
      ["Other", "Other"],
    ]),
    createSelect("qualifying_exam_board", "Qualifying exam board", [
      ["WBCHSE", "WBCHSE"],
      ["Madrasa", "Madrasa"],
      ["WBBSE", "WBBSE"],
      ["ICSE", "ICSE"],
      ["ISE", "ISE"],
      ["WBSCT&VE&SD", "WBSCT&VE&SD"],
      ["Other", "Other"],
    ]),
    createNumber("qualifying_marks_percent", "Qualifying marks (%)", 0, 100),
    createNumber("qualifying_exam_year", "Qualifying pass year", 2000, 2100),
    createSelect("no_year_gap", "No year gap", [
      ["true", "Yes"],
      ["false", "No"],
    ]),
    createNumber("annual_family_income_inr", "Approximate annual family income (INR)", 0, 10000000),
    createSelect("post_matric_study", "Is this post-matric study?", [
      ["true", "Yes"],
      ["false", "No"],
    ]),
    createSelect("recognized_course", "Is the course and institution recognized?", [
      ["true", "Yes"],
      ["false", "No"],
    ]),
    createSelect("social_category", "Social category", [
      ["SC", "Scheduled Caste (SC)"],
      ["ST", "Scheduled Tribe (ST)"],
      ["Other", "Other / not applicable"],
    ], "Skip if the category is unclear."),
    createSelect("nsp_otr_complete", "Has NSP OTR been generated?", [
      ["true", "Yes"],
      ["false", "No"],
    ]),
  );
  const documentFieldset = document.createElement("fieldset");
  documentFieldset.className = "profile-documents";
  const legend = document.createElement("legend");
  legend.textContent = "Document status (optional)";
  documentFieldset.append(legend);
  for (const [documentType, label] of documentTypes) {
    documentFieldset.append(
      createSelect(`document_${documentType}`, label, [
        ["present", "Present"],
        ["missing", "Missing"],
        ["not_checked", "Not checked"],
      ]),
    );
  }
  const submit = document.createElement("button");
  submit.type = "submit";
  submit.className = "button";
  submit.textContent = "Review answers";
  const saveButton = document.createElement("button");
  saveButton.type = "button";
  saveButton.className = "button button--secondary";
  saveButton.textContent = "Save and continue";
  saveButton.addEventListener("click", async () => {
    const payload = gatherPayload(form);
    onProfileChange(payload);
    saveButton.disabled = true;
    saveButton.textContent = "Saving…";
    try {
      await onSave(payload);
    } finally {
      saveButton.disabled = false;
      saveButton.textContent = "Save and continue";
    }
  });
  const actions = document.createElement("div");
  actions.className = "form-actions";
  actions.append(submit, saveButton);
  form.append(heading, scope, grid, documentFieldset, actions);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const payload = gatherPayload(form);
    onProfileChange(payload);
    renderReview(
      container,
      payload,
      (values) =>
        renderForm(container, values, onSubmit, onProfileChange, onSave),
      onSubmit,
      onSave,
    );
  });
  if (initialPayload) {
    for (const field of [
      "declared_residence_state",
      "document_residence_state",
      "confirmed_residence_state",
      "district",
      "course_level",
      "qualifying_exam_board",
      "qualifying_marks_percent",
      "qualifying_exam_year",
      "no_year_gap",
      "annual_family_income_inr",
      "post_matric_study",
      "recognized_course",
      "social_category",
      "nsp_otr_complete",
    ]) {
      setValue(form, field, initialPayload[field]);
    }
    for (const [documentType] of documentTypes) {
      setValue(form, `document_${documentType}`, initialPayload.documents?.[documentType]);
    }
  }
  container.append(form);
}

export function renderProfileWizard(
  container,
  onSubmit,
  onProfileChange = () => {},
  onSave = async () => {},
  initialPayload = null,
) {
  renderForm(container, initialPayload, onSubmit, onProfileChange, onSave);
}
