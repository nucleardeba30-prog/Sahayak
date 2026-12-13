export function createCaseCard(caseRecord, onOpen) {
  const button = document.createElement("button");
  button.className = "case-card";
  button.type = "button";
  button.addEventListener("click", () => onOpen(caseRecord.case_id));

  const heading = document.createElement("strong");
  heading.textContent = caseRecord.case_id;
  const detail = document.createElement("span");
  detail.textContent = `${caseRecord.program_area.replaceAll("_", " ")} · ${caseRecord.workflow_stage.replaceAll("_", " ")}`;
  const badge = document.createElement("span");
  badge.className = "badge badge--synthetic";
  badge.textContent = "Synthetic demo";

  button.append(heading, detail, badge);
  return button;
}
