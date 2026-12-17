import { createChecklist } from "../components/Checklist.js";

function createField(label, value) {
  const row = document.createElement("div");
  row.className = "field-row";
  const name = document.createElement("dt");
  name.textContent = label.replaceAll("_", " ");
  const content = document.createElement("dd");
  content.textContent = value === null ? "Not confirmed" : String(value);
  row.append(name, content);
  return row;
}

export function renderCaseReview(container, caseRecord) {
  container.replaceChildren();
  const summary = document.createElement("section");
  summary.className = "panel";
  const heading = document.createElement("h2");
  heading.textContent = `Case ${caseRecord.case_id}`;
  const caption = document.createElement("p");
  caption.className = "muted";
  caption.textContent = `${caseRecord.program_area.replaceAll("_", " ")} · ${caseRecord.workflow_stage.replaceAll("_", " ")} · Synthetic only`;
  const fields = document.createElement("dl");
  fields.className = "field-list";
  for (const [key, value] of Object.entries(caseRecord.fields)) {
    fields.append(createField(key, value));
  }
  summary.append(heading, caption, fields);

  const documents = document.createElement("section");
  documents.className = "panel";
  const documentsHeading = document.createElement("h2");
  documentsHeading.textContent = "Document checklist";
  documents.append(documentsHeading, createChecklist(caseRecord.documents));

  const review = document.createElement("section");
  review.className = "panel alert-panel";
  const reviewHeading = document.createElement("h2");
  reviewHeading.textContent = "Operator review required";
  const mismatch = document.createElement("p");
  mismatch.textContent =
    `Declared residence: ${caseRecord.fields.declared_residence_state}; ` +
    `document residence: ${caseRecord.fields.document_residence_state}. ` +
    "Resolve this mismatch with the applicant; the domicile proof is also missing.";
  review.append(reviewHeading, mismatch);
  container.append(summary, documents, review);
}

export function renderSchemeMatches(container, response) {
  container.replaceChildren();
  for (const result of response.matches) {
    const card = document.createElement("article");
    card.className = "scheme-card";
    const heading = document.createElement("h3");
    heading.textContent = result.name;
    const status = document.createElement("span");
    status.className = `badge badge--${result.status.replaceAll("_", "-")}`;
    status.textContent = result.status.replaceAll("_", " ");
    const cycleStatus = document.createElement("span");
    const cycleIsVerified = result.cycle_status === "current";
    cycleStatus.className =
      `badge badge--cycle badge--cycle-${result.cycle_status}`;
    cycleStatus.textContent = cycleIsVerified
      ? "Current cycle verified"
      : `Current cycle ${result.cycle_status}`;
    const version = document.createElement("p");
    version.className = "muted";
    version.textContent =
      `${result.version} · checked ${result.checked_on} · ${result.district_scope} · ` +
      `cycle: ${result.cycle_status} · ${result.active_cycle}`;
    let operatorReview = null;
    if (result.operator_review_required) {
      operatorReview = document.createElement("p");
      operatorReview.className = "notice";
      operatorReview.textContent =
        "Operator review required: resolve the profile conflict before acting.";
    }
    const benefit = document.createElement("p");
    benefit.textContent = result.benefit_summary;
    const conditions = document.createElement("ul");
    conditions.className = "condition-list";
    for (const condition of result.conditions) {
      const item = document.createElement("li");
      item.textContent = `${condition.label}: ${condition.result.replaceAll("_", " ")}` +
        (
          condition.observed_value === undefined || condition.observed_value === null
            ? ""
            : ` (${condition.observed_value})`
        );
      const source = document.createElement("a");
      source.href = condition.source_url;
      source.target = "_blank";
      source.rel = "noopener noreferrer";
      source.textContent = condition.source_section;
      const sourceLine = document.createElement("small");
      sourceLine.append("Source: ", source);
      item.append(document.createElement("br"), sourceLine);
      if (condition.next_step && condition.result !== "met") {
        const nextStep = document.createElement("small");
        nextStep.textContent = ` Next step: ${condition.next_step}`;
        item.append(nextStep);
      }
      if (condition.exceptions) {
        const exceptions = document.createElement("small");
        exceptions.textContent = ` Exception / caveat: ${condition.exceptions}`;
        item.append(exceptions);
      }
      conditions.append(item);
    }
    const documents = document.createElement("ul");
    documents.className = "checklist checklist--compact";
    for (const [documentType, documentStatus] of Object.entries(result.document_status)) {
      const item = document.createElement("li");
      item.textContent = `${documentType.replaceAll("_", " ")}: ${documentStatus.replaceAll("_", " ")}`;
      documents.append(item);
    }
    const source = document.createElement("a");
    source.href = result.source_url;
    source.target = "_blank";
    source.rel = "noopener noreferrer";
    source.textContent = "Eligibility source";
    const documentSource = document.createElement("a");
    documentSource.href = result.documents_source_url;
    documentSource.target = "_blank";
    documentSource.rel = "noopener noreferrer";
    documentSource.textContent = "Documents / portal source";
    const cycleSource = document.createElement("a");
    cycleSource.href = result.current_cycle_source_url;
    cycleSource.target = "_blank";
    cycleSource.rel = "noopener noreferrer";
    cycleSource.textContent = "Current cycle";
    const applicationSource = document.createElement("a");
    applicationSource.href = result.application_url;
    applicationSource.target = "_blank";
    applicationSource.rel = "noopener noreferrer";
    applicationSource.textContent = "Application page";
    const citations = document.createElement("p");
    citations.className = "citations";
    citations.append(source, documentSource, cycleSource, applicationSource);
    const notice = document.createElement("p");
    notice.className = "notice";
    notice.textContent = result.notice;
    card.append(heading, status, cycleStatus, version);
    if (!cycleIsVerified) {
      const cycleWarning = document.createElement("p");
      cycleWarning.className = "notice notice--cycle";
      cycleWarning.textContent =
        `Rule match - current cycle ${result.cycle_status}. ` +
        "Operator verification is required before application.";
      card.append(cycleWarning);
    }
    if (operatorReview) card.append(operatorReview);
    card.append(benefit, conditions, documents, citations, notice);
    container.append(card);
  }
}
