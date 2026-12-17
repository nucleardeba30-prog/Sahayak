from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.routes.workflow import get_memory_service
from app.main import app
from app.memory.geniffy_service import (
    EMPTY_BRIEFING,
    GeniffyMemoryService,
    checkpoint_note,
)
from app.rules.matcher import match_schemes
from app.schemas.case import CaseRecord, ConfirmedCheckpoint
from app.services.case_service import get_authorized_case


class FakeMemory:
    def __init__(self) -> None:
        self.added: tuple[str, str, str] | None = None
        self.corrected: tuple[int, str] | None = None
        self.memories = self
        self.sources = self
        self.notes = ""
        self.space_name = ""
        self.forgotten_space = ""

    def briefing(self, *, cue: str) -> str:
        return self.notes

    def list(self) -> SimpleNamespace:
        return SimpleNamespace(memories=[])

    def add(self, note: str, *, title: str, external_id: str) -> SimpleNamespace:
        self.added = (note, title, external_id)
        return SimpleNamespace(id="source-1")

    def wait(self, source_id: str) -> SimpleNamespace:
        return SimpleNamespace(status="learned")

    def correct(self, memory_id: int, note: str) -> None:
        self.corrected = (memory_id, note)


class FakeClient:
    def __init__(self) -> None:
        self.memory = FakeMemory()

    def space(self, name: str) -> FakeMemory:
        self.memory.space_name = name
        return self.memory

    def forget_space(self, name: str) -> None:
        self.memory.forgotten_space = name


class IsolatedFakeClient:
    def __init__(self) -> None:
        self.spaces = {
            "case_CASE-7F2": FakeMemory(),
            "case_CASE-OTHER": FakeMemory(),
        }

    def space(self, name: str) -> FakeMemory:
        return self.spaces[name]

    def forget_space(self, name: str) -> None:
        self.spaces[name].forgotten_space = name


def demo_case() -> CaseRecord:
    return CaseRecord(
        case_id="CASE-7F2",
        synthetic=True,
        program_area="student_support",
        workflow_stage="document_review",
        fields={},
        documents={},
        review_flags=[],
    )


def checkpoint(**overrides: object) -> ConfirmedCheckpoint:
    values: dict[str, object] = {
        "consent_confirmed": True,
        "operator_confirmed": True,
        "workflow_stage": "document_review",
        "language": "en",
        "documents_present": [],
        "documents_missing": ["domicile_proof"],
        "last_confirmed_action": "confirm_field_mismatch",
        "next_action": "verify_domicile_issuing_office",
    }
    values.update(overrides)
    return ConfirmedCheckpoint.model_validate(values)


def test_briefing_uses_case_space_and_empty_memory_fallback() -> None:
    client = FakeClient()
    service = GeniffyMemoryService(client)  # type: ignore[arg-type]

    notes, has_memory = service.briefing(demo_case(), "resume this case")

    assert client.memory.space_name == "case_CASE-7F2"
    assert notes == EMPTY_BRIEFING
    assert has_memory is False


def test_checkpoint_is_structured_idempotent_and_waits_for_learning() -> None:
    client = FakeClient()
    service = GeniffyMemoryService(client)  # type: ignore[arg-type]
    saved = checkpoint()

    status, _briefing = service.save_checkpoint(demo_case(), saved)

    assert status == "learned"
    assert client.memory.added is not None
    note, title, external_id = client.memory.added
    assert "domicile_proof" in note
    assert title == "Operator-confirmed case checkpoint"
    assert external_id == "sahayak-checkpoint-CASE-7F2"
    assert "raw" not in note
    assert "200000" not in note
    assert "social_category" not in note


def test_checkpoint_requires_operator_confirmation_and_consent() -> None:
    for field in ("consent_confirmed", "operator_confirmed"):
        try:
            checkpoint(**{field: False})
        except ValueError:
            continue
        raise AssertionError(f"{field} must be required")


def test_case_briefings_are_isolated_by_authorized_case_id() -> None:
    client = IsolatedFakeClient()
    client.spaces["case_CASE-7F2"].notes = "first synthetic case"
    client.spaces["case_CASE-OTHER"].notes = "second synthetic case"
    other_case = demo_case().model_copy(update={"case_id": "CASE-OTHER"})
    service = GeniffyMemoryService(client)  # type: ignore[arg-type]

    first_notes, _ = service.briefing(demo_case(), "resume")
    second_notes, _ = service.briefing(other_case, "resume")

    assert first_notes == "first synthetic case"
    assert second_notes == "second synthetic case"


def test_correction_and_forget_use_the_case_memory() -> None:
    client = FakeClient()
    service = GeniffyMemoryService(client)  # type: ignore[arg-type]

    briefing = service.correct_checkpoint(demo_case(), 42, checkpoint())
    assert briefing == EMPTY_BRIEFING
    assert client.memory.corrected is not None
    assert client.memory.corrected[0] == 42

    service.forget_case(demo_case())
    assert client.memory.forgotten_space == "case_CASE-7F2"


def test_unknown_case_is_rejected_before_memory_service_is_used() -> None:
    called = False

    def memory_service() -> FakeClient:
        nonlocal called
        called = True
        return FakeClient()

    app.dependency_overrides[get_memory_service] = memory_service  # type: ignore[assignment]
    try:
        response = TestClient(app).post(
            "/api/cases/not-a-case/memory/briefing",
            json={"cue": "resume case"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 404
    assert called is False


def test_screening_exposes_missing_facts_documents_and_official_sources() -> None:
    response = match_schemes(get_authorized_case("CASE-7F2"))
    schemes = {match.id: match for match in response.matches}

    svmcm = schemes["svmcm_ug"]
    assert svmcm.status == "needs_more_information"
    assert svmcm.document_status["domicile_proof"] == "missing"
    assert svmcm.source_url.startswith("https://")
    assert svmcm.current_cycle_source_url.startswith("https://")
    assert all(condition.result in {"met", "unknown"} for condition in svmcm.conditions)


def test_health_case_screening_and_static_ui_endpoints() -> None:
    client = TestClient(app)

    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/").status_code == 200
    assert client.get("/api/cases/CASE-7F2").status_code == 200

    response = client.get("/api/cases/CASE-7F2/scheme-matches")
    assert response.status_code == 200
    assert {match["id"] for match in response.json()["matches"]} == {
        "svmcm_ug",
        "oasis_pms_sc",
        "oasis_pms_st",
    }
