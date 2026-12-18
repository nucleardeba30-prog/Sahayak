function createMessage(text, role) {
  const message = document.createElement("div");
  message.className = `assistant-message assistant-message--${role}`;
  const copy = document.createElement("p");
  copy.textContent = text;
  message.append(copy);
  return message;
}

function appendAssistantResponse(container, response) {
  const message = createMessage(response.answer, "assistant");
  if (response.scheme_name) {
    const scheme = document.createElement("strong");
    scheme.textContent = response.scheme_name;
    message.prepend(scheme);
  }
  if (response.citations?.length) {
    const citations = document.createElement("div");
    citations.className = "assistant-citations";
    for (const citation of response.citations) {
      const link = document.createElement("a");
      link.href = citation.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = citation.label;
      citations.append(link);
    }
    message.append(citations);
  }
  container.append(message);
  container.scrollTop = container.scrollHeight;
}

export function renderAssistant(
  container,
  { getSchemes, ask, getProfile },
) {
  container.replaceChildren();
  const heading = document.createElement("h2");
  heading.textContent = "Scheme Q&A helper";
  const description = document.createElement("p");
  description.className = "muted";
  description.textContent =
    "Ask about eligibility, documents, or application steps. Answers use your reviewed temporary profile and prepared rule-grounded responses.";
  const notice = document.createElement("p");
  notice.className = "notice";
  notice.textContent =
    "This helper uses prepared rule-grounded responses, not a language model or a final eligibility decision. Verify official sources before acting.";
  const selectorLabel = document.createElement("label");
  selectorLabel.className = "assistant-select";
  selectorLabel.append("Scheme");
  const schemeSelect = document.createElement("select");
  schemeSelect.append(new Option("Choose a scheme", ""));
  selectorLabel.append(schemeSelect);
  const quickQuestions = document.createElement("div");
  quickQuestions.className = "assistant-quick-questions";
  const questionInput = document.createElement("input");
  questionInput.type = "text";
  questionInput.maxLength = 500;
  questionInput.placeholder = "Ask a question about this scheme";
  for (const question of [
    "Am I eligible for this scheme?",
    "What are the application steps?",
  ]) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "button button--secondary";
    button.textContent = question;
    button.addEventListener("click", () => {
      questionInput.value = question;
      questionInput.focus();
    });
    quickQuestions.append(button);
  }
  const messages = document.createElement("div");
  messages.className = "assistant-messages";
  messages.setAttribute("aria-live", "polite");
  const form = document.createElement("form");
  form.className = "assistant-form";
  const submit = document.createElement("button");
  submit.type = "submit";
  submit.className = "button";
  submit.textContent = "Ask helper";
  form.append(questionInput, submit);
  container.append(
    heading,
    description,
    notice,
    selectorLabel,
    quickQuestions,
    messages,
    form,
  );

  getSchemes()
    .then((response) => {
      for (const scheme of response.schemes) {
        schemeSelect.append(new Option(scheme.name, scheme.id));
      }
    })
    .catch((error) => {
      messages.append(createMessage(error.message, "error"));
    });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const question = questionInput.value.trim();
    if (!question) return;
    if (!schemeSelect.value) {
      messages.append(createMessage("Choose a scheme before asking.", "error"));
      return;
    }

    messages.append(createMessage(question, "user"));
    questionInput.value = "";
    submit.disabled = true;
    submit.textContent = "Thinking…";
    try {
      const response = await ask(
        question,
        schemeSelect.value,
        getProfile(),
      );
      appendAssistantResponse(messages, response);
    } catch (error) {
      messages.append(createMessage(error.message, "error"));
    } finally {
      submit.disabled = false;
      submit.textContent = "Ask helper";
    }
  });
}
