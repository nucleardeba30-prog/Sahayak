from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def valid_profile() -> dict[str, object]:
    return {
        "declared_residence_state": "West Bengal",
        "confirmed_residence_state": "West Bengal",
        "district": "Howrah",
        "course_level": "UG",
        "qualifying_exam_board": "WBCHSE",
        "qualifying_marks_percent": 68,
        "qualifying_exam_year": 2025,
        "no_year_gap": True,
        "annual_family_income_inr": 200000,
        "post_matric_study": True,
        "recognized_course": True,
        "social_category": "SC",
        "nsp_otr_complete": True,
        "documents": {"domicile_proof": "missing"},
    }


def test_assistant_lists_reviewed_schemes() -> None:
    response = client.get("/api/assistant/schemes")

    assert response.status_code == 200
    assert len(response.json()["schemes"]) == 3


def test_assistant_answers_eligibility_from_profile() -> None:
    response = client.post(
        "/api/assistant/chat",
        json={
            "question": "Am I eligible for this scheme?",
            "scheme_id": "svmcm_ug",
            "profile": valid_profile(),
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert "possible match" in payload["answer"]
    assert "current cycle is unverified" in payload["answer"]
    assert payload["scheme_id"] == "svmcm_ug"
    assert payload["citations"]


def test_assistant_answers_application_steps() -> None:
    response = client.post(
        "/api/assistant/chat",
        json={
            "question": "What are the application steps?",
            "scheme_id": "oasis_pms_sc",
            "profile": valid_profile(),
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert "Application steps" in payload["answer"]
    assert "1." in payload["answer"]
    assert "5." in payload["answer"]
    assert "official application page" in payload["answer"]
    assert "caste certificate" in payload["answer"]
    assert any(
        citation["label"] == "Application page"
        for citation in payload["citations"]
    )


def test_assistant_requests_profile_when_it_is_missing() -> None:
    response = client.post(
        "/api/assistant/chat",
        json={
            "question": "Am I eligible for this scheme?",
            "scheme_id": "svmcm_ug",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["needs_profile"] is True
    assert "temporary profile" in payload["answer"]
