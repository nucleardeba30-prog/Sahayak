from collections.abc import Callable, Generator

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base, get_db
from app.main import app


def database_session_factory(database_path: str) -> sessionmaker[Session]:
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_database(
    factory: sessionmaker[Session],
) -> Callable[[], Generator[Session, None, None]]:
    def dependency() -> Generator[Session, None, None]:
        db = factory()
        try:
            yield db
        finally:
            db.close()

    return dependency


def create_operator(client: TestClient, name: str) -> dict[str, object]:
    response = client.post("/api/operators", json={"display_name": name})
    assert response.status_code == 201
    return response.json()


def operator_headers(operator: dict[str, object]) -> dict[str, str]:
    return {"X-Operator-Token": str(operator["access_token"])}


def test_save_continue_persists_across_reopen_and_isolates_operators(
    tmp_path,
) -> None:
    database_path = tmp_path / "sahayak-test.db"
    factory = database_session_factory(str(database_path))

    app.dependency_overrides[get_db] = override_database(factory)
    try:
        with TestClient(app) as client:
            operator_a = create_operator(client, "Operator A")
            operator_b = create_operator(client, "Operator B")
            headers_a = operator_headers(operator_a)
            headers_b = operator_headers(operator_b)

            create_response = client.post(
                "/api/applications",
                headers=headers_a,
                json={
                    "title": "Synthetic profile",
                    "form_data": {
                        "district": "Howrah",
                        "course_level": "UG",
                        "documents": {"domicile_proof": "present"},
                    },
                    "status": "draft",
                },
            )
            assert create_response.status_code == 201
            application = create_response.json()
            assert application["completion_percentage"] == 14

            update_response = client.patch(
                f"/api/applications/{application['id']}",
                headers=headers_a,
                json={
                    "form_data": {
                        "district": "Howrah",
                        "course_level": "UG",
                        "qualifying_marks_percent": 68,
                        "documents": {
                            "domicile_proof": "present",
                            "nsp_otr": "missing",
                        },
                    }
                },
            )
            assert update_response.status_code == 200
            assert update_response.json()["completion_percentage"] == 24

            assert (
                client.get(
                    f"/api/applications/{application['id']}",
                    headers=headers_b,
                ).status_code
                == 404
            )
            assert client.get("/api/applications", headers=headers_b).json() == []
    finally:
        app.dependency_overrides.clear()

    factory.kw["bind"].dispose()
    reopened_factory = database_session_factory(str(database_path))
    app.dependency_overrides[get_db] = override_database(reopened_factory)
    try:
        with TestClient(app) as client:
            response = client.get(
                "/api/applications",
                headers={"X-Operator-Token": str(operator_a["access_token"])},
            )
            assert response.status_code == 200
            assert response.json()[0]["id"] == application["id"]
            assert response.json()[0]["completion_percentage"] == 24
    finally:
        app.dependency_overrides.clear()
