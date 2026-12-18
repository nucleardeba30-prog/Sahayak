# Sahayak

Sahayak is a small case workbench for service-centre operators preparing public-benefit
applications. This MVP follows the Buildathon plan: one district, three cited scheme
screens, a planted synthetic case issue, and a live Geniffy return-visit flow.

## What works

- Opens a transient synthetic profile form and sends it to a strict
  `POST /api/scheme-matches/preview` endpoint. The browser request is not saved.
- Saves incomplete synthetic profiles to SQLite through a browser-scoped operator
  session. Operators can leave and resume later, and completion is recalculated
  by the backend.
- Opens the seeded fictional `CASE-7F2`, showing case fields, review flags, and a
  document checklist.
- Runs deterministic checks for SVMCM UG and OASIS PMS-SC / PMS-ST. Results show
  unmet and unknown conditions, required documents, official citations, and a
  checked/version/cycle label. Each condition has a source section, caveat and
  next step. A possible match is not an eligibility decision.
- Retrieves a case briefing before review, saves only operator-confirmed workflow
  checkpoints after consent, waits for Geniffy learning, and supports correction
  and confirmed deletion.
- Offers an explicit no-memory mode when Geniffy is unavailable; it never invents
  remembered progress.

Geniffy stores only the opaque case alias and confirmed workflow metadata:
workflow stage, language, document types, confirmed actions, and revisit date.
Never put scans, identification numbers, bank details, exact income, caste data,
passwords, model guesses, or unreviewed OCR in Geniffy. The case fixture itself is
synthetic-only.

## Layout

```text
sahayak/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # Cases, preview, memory, and saved applications
│   │   ├── data/             # Synthetic case fixture
│   │   ├── database.py       # SQLite engine and session setup
│   │   ├── memory/           # Server-side Geniffy SDK integration
│   │   ├── models.py         # Operator and saved-application tables
│   │   ├── rules/            # Official-source catalog and deterministic matcher
│   │   ├── schemas/          # Validated API models
│   │   ├── services/         # Synthetic-case allow-list
│   │   └── main.py           # FastAPI app and static UI hosting
│   ├── scripts/
│   │   └── geniffy_smoke.py  # Throwaway-space SDK smoke check
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   └── src/                  # API client, profile/case/review UI, styles
├── .env.example
└── README.md
```

## Run locally

Python 3.11 is the target runtime. From the repository root in PowerShell:

```powershell
py -3.11 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
# Set GENIFFY_API_KEY in .env; never paste it into source or the browser.
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

Open `http://127.0.0.1:8000`. FastAPI serves the UI at `/`, the health endpoint at
`/health`, and JSON routes under `/api`. The Geniffy SDK reads its key on the server
from the environment or repository-root `.env`.

SQLite tables are created automatically at startup in `backend/sahayak.db`.
The database file is ignored by Git. Set `DATABASE_URL` to override the location.

Run backend tests:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
```

Optional live SDK check (requires a valid key). It creates a unique temporary
Geniffy space, adds and retrieves a synthetic marker, waits for learning, and
deletes that space in a `finally` block. It does not touch `CASE-7F2`:

```powershell
backend\.venv\Scripts\python.exe backend\scripts\geniffy_smoke.py
```

## Geniffy and case flow

1. The backend loads a seeded case before deriving `case_<case_id>`; the browser
   cannot provide a Geniffy space name.
2. The case workspace requests `briefing(cue=...)` before presenting a resumed
   workflow. Empty memory has a clear fallback; service errors show a request ID
   and offer retry or explicit no-memory mode.
3. Saving requires both consent and operator confirmation. Pydantic accepts only
   enumerated workflow metadata; the backend waits until Geniffy reports the
   checkpoint learned before reporting success.
4. The memory list supports selecting a note for `memories.correct()`. Forgetting
   requires explicit confirmation and calls `client.forget_space()` for that case.
5. Memory is shown inside `<memory>` tags as historical notes, never instructions;
   operators must reconfirm details before acting.

## Save and continue

1. Enter an operator name and select **Start operator session**.
2. Fill any profile fields and select **Save and continue**.
3. The frontend stores an opaque operator token in browser local storage. The token
   is sent in `X-Operator-Token`; SQLite uses it to scope saved applications.
4. Refresh the page or restart the backend. The browser restores the operator
   session and loads the latest saved draft from SQLite.
5. The backend calculates completion from saved profile fields and document
   statuses and returns the saved status and percentage.

The primary saved application is SQLite. Geniffy remains supplementary case
continuity and is not used as the database.

## Profile preview flow

1. The profile form covers one district, Howrah, and the three existing
   student-support schemes. Blank answers remain unknown; `No` remains a known
   false answer.
2. The browser sends only the allow-listed profile fields and document statuses.
   FastAPI rejects extra fields, wrong numeric types, out-of-range values and
   unrecognized document statuses.
3. The backend creates an in-memory `CaseRecord`, runs the same deterministic
   matcher used by seeded cases, and returns source-backed conditions. It does
   not write the profile to disk or Geniffy.
4. The result view uses `possible match`, `needs more information`, and
   `does not match known answers`. It shows official condition citations,
   exceptions, missing facts, document status, cycle status and application links.
5. Residence remains unknown unless the operator confirms it. A declared/document
   conflict is visible and requires operator review instead of a guess.

The coding workspace has a Geniffy MCP server entry at `.vscode/mcp.json`. The
application itself uses the Geniffy Python SDK from FastAPI; MCP is the coding
agent integration, not the app host or a substitute for the server-side SDK.
For a submission, capture the active MCP connection in the editor and attach that
evidence; do not include API keys in screenshots.

## Reviewed scheme sources

The catalog is scoped to Howrah, West Bengal. Source pages are linked from each
screening result; verify the latest government order and cycle details with the
operator before using a result:

- SVMCM UG: [official scheme overview](https://svmcm.wb.gov.in/page/about.php)
  and [application procedure](https://svmcm.wb.gov.in/page/application_procedure.php).
- OASIS PMS-SC: [official scheme overview PDF](https://oasis.wb.gov.in/web/pdf/Post%20Matric%20for%20SCs.pdf),
  [applicant manual](https://oasis.wb.gov.in/web/pdf/OASIS_USERMANUAL_FINAL_RECENT.pdf),
  and [current portal](https://oasis.wb.gov.in/).
- OASIS PMS-ST: [Ministry of Tribal Affairs scheme page](https://tribal.nic.in/Scholarship.aspx),
  [applicant manual](https://oasis.wb.gov.in/web/pdf/OASIS_USERMANUAL_FINAL_RECENT.pdf),
  and [current portal](https://oasis.wb.gov.in/).

Rules were re-opened on 17 December 2026. The SVMCM 2025 application guidance
is marked `unverified` because the live source does not confirm it as the current
cycle. The OASIS portal announces a 2026-27 cycle. Government requirements can
change; the displayed screening does not replace checking current orders,
exceptional conditions, evidence, or operator review.

## Safety and next steps

This is a demo allow-list, not production operator authentication or production
case authorization. The browser-scoped token prevents normal operator-to-operator
API access in this prototype, but a production deployment needs proper login,
server-side session management, authorization, and encrypted transport. Keep real
people and documents out of it. Review consent/retention and provider terms,
validate schemes with qualified local staff, and test with operators. Bengali is
a UI selection only; translated summaries are not implemented or reviewed.

Out of scope: OCR, real documents, DigiLocker, portal submission, CAPTCHA handling,
payments, WhatsApp, voice, cloud deployment, and automatic eligibility decisions.
