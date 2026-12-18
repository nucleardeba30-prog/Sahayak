class ApiError extends Error {
  constructor(message, status, requestId = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.requestId = requestId;
  }
}

async function request(path, options = {}, operatorToken = null) {
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };
  if (operatorToken) headers["X-Operator-Token"] = operatorToken;
  const response = await fetch(path, {
    ...options,
    headers,
  });

  let payload;
  try {
    payload = await response.json();
  } catch {
    throw new ApiError(
      "The backend returned a response that was not valid JSON.",
      response.status,
      response.headers.get("X-Request-ID"),
    );
  }

  if (!response.ok) {
    throw new ApiError(
      payload.detail || `The request failed (${response.status}).`,
      response.status,
      payload.request_id || response.headers.get("X-Request-ID"),
    );
  }
  return payload;
}

export function getCases() {
  return request("/api/cases");
}

export function getCase(caseId) {
  return request(`/api/cases/${encodeURIComponent(caseId)}`);
}

export function getSchemeMatches(caseId) {
  return request(`/api/cases/${encodeURIComponent(caseId)}/scheme-matches`);
}

export function previewProfile(profile) {
  return request("/api/scheme-matches/preview", {
    method: "POST",
    body: JSON.stringify(profile),
  });
}

export function getAssistantSchemes() {
  return request("/api/assistant/schemes");
}

export function askAssistant(question, schemeId, profile) {
  return request("/api/assistant/chat", {
    method: "POST",
    body: JSON.stringify({
      question,
      scheme_id: schemeId,
      profile,
    }),
  });
}

export function getBriefing(caseId, cue) {
  return request(`/api/cases/${encodeURIComponent(caseId)}/memory/briefing`, {
    method: "POST",
    body: JSON.stringify({ cue }),
  });
}

export function getMemories(caseId) {
  return request(`/api/cases/${encodeURIComponent(caseId)}/memory`);
}

export function saveCheckpoint(caseId, checkpoint) {
  return request(`/api/cases/${encodeURIComponent(caseId)}/memory/checkpoint`, {
    method: "POST",
    body: JSON.stringify(checkpoint),
  });
}

export function correctCheckpoint(caseId, memoryId, checkpoint) {
  return request(
    `/api/cases/${encodeURIComponent(caseId)}/memory/${encodeURIComponent(memoryId)}`,
    {
      method: "PATCH",
      body: JSON.stringify(checkpoint),
    },
  );
}

export function forgetCaseMemory(caseId) {
  return request(`/api/cases/${encodeURIComponent(caseId)}/memory`, {
    method: "DELETE",
    body: JSON.stringify({ confirm_forget: true }),
  });
}

export function createOperator(displayName) {
  return request("/api/operators", {
    method: "POST",
    body: JSON.stringify({ display_name: displayName }),
  });
}

export function getCurrentOperator(operatorToken) {
  return request("/api/operators/me", {}, operatorToken);
}

export function createSavedApplication(operatorToken, application) {
  return request(
    "/api/applications",
    {
      method: "POST",
      body: JSON.stringify(application),
    },
    operatorToken,
  );
}

export function getSavedApplications(operatorToken) {
  return request("/api/applications", {}, operatorToken);
}

export function getSavedApplication(operatorToken, applicationId) {
  return request(
    `/api/applications/${encodeURIComponent(applicationId)}`,
    {},
    operatorToken,
  );
}

export function updateSavedApplication(
  operatorToken,
  applicationId,
  application,
) {
  return request(
    `/api/applications/${encodeURIComponent(applicationId)}`,
    {
      method: "PATCH",
      body: JSON.stringify(application),
    },
    operatorToken,
  );
}
