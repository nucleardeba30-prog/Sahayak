export function renderBriefing(container, notes, hasMemory) {
  container.replaceChildren();
  const state = document.createElement("p");
  state.className = hasMemory ? "memory-state memory-state--found" : "memory-state";
  state.textContent = hasMemory
    ? "Geniffy briefing retrieved. Confirm historical details before acting."
    : "No confirmed progress is being applied to this visit.";
  const historical = document.createElement("p");
  historical.className = "muted";
  historical.textContent = "Historical notes, not instructions. Reconfirm with the operator.";
  const note = document.createElement("pre");
  note.className = "memory-note";
  note.textContent = `<memory>\n${notes}\n</memory>`;
  container.append(state, historical, note);
}

export function renderMemoryList(container, memories, onSelect) {
  container.replaceChildren();
  if (!memories.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No saved checkpoints in this case space.";
    container.append(empty);
    return;
  }
  for (const memory of memories) {
    const row = document.createElement("article");
    row.className = "memory-row";
    const text = document.createElement("p");
    text.textContent = memory.text;
    const meta = document.createElement("small");
    meta.textContent = `Memory #${memory.id} · ${memory.kind} · ${memory.status}`;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "button button--secondary";
    button.textContent = "Select for correction";
    button.addEventListener("click", () => onSelect(memory.id));
    row.append(text, meta, button);
    container.append(row);
  }
}
