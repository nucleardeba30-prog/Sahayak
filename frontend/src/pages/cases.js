import { createCaseCard } from "../components/CaseCard.js";

export function renderCaseList(container, cases, onOpen) {
  container.replaceChildren();
  if (!cases.length) {
    const empty = document.createElement("p");
    empty.textContent = "No synthetic demo cases are available.";
    container.append(empty);
    return;
  }
  for (const caseRecord of cases) {
    container.append(createCaseCard(caseRecord, onOpen));
  }
}
