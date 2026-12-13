export function createChecklist(documents) {
  const list = document.createElement("ul");
  list.className = "checklist";

  for (const [documentType, status] of Object.entries(documents)) {
    const item = document.createElement("li");
    const name = document.createElement("span");
    name.textContent = documentType.replaceAll("_", " ");
    const state = document.createElement("strong");
    state.className = `document-status document-status--${status.replaceAll("_", "-")}`;
    state.textContent = status.replaceAll("_", " ");
    item.append(name, state);
    list.append(item);
  }
  return list;
}
