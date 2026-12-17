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


def test_profile_preview_matches_temporary_answers_without_persistence() -> None:
    response = client.post("/api/scheme-matches/preview", json=valid_profile())

    assert response.status_code == 200
    payload = response.json()
    assert payload["case_id"] == "PROFILE-PREVIEW"
    schemes = {match["id"]: match for match in payload["matches"]}
    assert schemes["svmcm_ug"]["status"] == "possible_match"
    assert schemes["svmcm_ug"]["cycle_status"] == "unverified"
    assert schemes["oasis_pms_sc"]["status"] == "possible_match"
    assert schemes["oasis_pms_sc"]["cycle_status"] == "current"
    assert schemes["oasis_pms_st"]["status"] == "does_not_match_known_answers"
    assert schemes["svmcm_ug"]["document_status"]["domicile_proof"] == "missing"
    assert schemes["svmcm_ug"]["conditions"][0]["source_url"].startswith("https://")


def test_profile_preview_keeps_missing_answers_unknown() -> None:
    profile = valid_profile()
    profile.pop("social_category")
    profile.pop("nsp_otr_complete")

    response = client.post("/api/scheme-matches/preview", json=profile)

    assert response.status_code == 200
    schemes = {
        match["id"]: match for match in response.json()["matches"]
    }
    assert schemes["oasis_pms_sc"]["status"] == "needs_more_information"
    assert schemes["oasis_pms_st"]["status"] == "needs_more_information"


def test_profile_preview_checks_threshold_boundaries() -> None:
    at_limit = valid_profile()
    at_limit["qualifying_marks_percent"] = 60
    at_limit["annual_family_income_inr"] = 250000

    response = client.post("/api/scheme-matches/preview", json=at_limit)
    assert response.status_code == 200
    svmcm = next(
        match
        for match in response.json()["matches"]
        if match["id"] == "svmcm_ug"
    )
    assert svmcm["status"] == "possible_match"

    below_limit = valid_profile()
    below_limit["qualifying_marks_percent"] = 59.9
    below_limit["annual_family_income_inr"] = 250001
    response = client.post("/api/scheme-matches/preview", json=below_limit)
    assert response.status_code == 200
    svmcm = next(
        match
        for match in response.json()["matches"]
        if match["id"] == "svmcm_ug"
    )
    assert svmcm["status"] == "does_not_match_known_answers"


def test_profile_preview_keeps_residence_conflict_unknown() -> None:
    profile = valid_profile()
    profile["document_residence_state"] = "Demo State"
    profile["confirmed_residence_state"] = None

    response = client.post("/api/scheme-matches/preview", json=profile)

    assert response.status_code == 200
    svmcm = next(
        match
        for match in response.json()["matches"]
        if match["id"] == "svmcm_ug"
    )
    assert svmcm["status"] == "needs_more_information"
    assert svmcm["operator_review_required"] is True
    residence = next(
        condition
        for condition in svmcm["conditions"]
        if condition["field"] == "residence_state"
    )
    assert residence["result"] == "unknown"


def test_profile_preview_rejects_extra_fields_and_wrong_numeric_types() -> None:
    extra = valid_profile()
    extra["unexpected"] = "value"
    assert client.post("/api/scheme-matches/preview", json=extra).status_code == 422

    wrong_marks = valid_profile()
    wrong_marks["qualifying_marks_percent"] = "68"
    assert (
        client.post("/api/scheme-matches/preview", json=wrong_marks).status_code
        == 422
    )

    wrong_year = valid_profile()
    wrong_year["qualifying_exam_year"] = "2025"
    assert (
        client.post("/api/scheme-matches/preview", json=wrong_year).status_code
        == 422
    )
