"""Tests for cardio exercises: minutes and distance instead of load and reps."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.models import CatalogExercise
from app.services.catalog import load_library

TREADMILL = "Running_Treadmill"
BENCH = "Barbell_Bench_Press_-_Medium_Grip"


@pytest.fixture(autouse=True)
def library(session_factory: sessionmaker) -> None:
    """Load the real shipped library, as the migrations do."""
    with session_factory() as session:
        session.add_all(CatalogExercise(**row) for row in load_library())
        session.commit()


@pytest.fixture
def workout_id(client: TestClient) -> str:
    """An empty workout of the signed-in admin."""
    return client.post("/api/workouts", json={"id": "w1", "name": "Treino D"}).json()["id"]


def test_should_ship_cardio_machines_in_the_library(client: TestClient) -> None:
    items = client.get("/api/catalog", params={"group": "cardio"}).json()

    assert {item["id"] for item in items} >= {TREADMILL, "Bicycling_Stationary", "Elliptical_Trainer"}
    assert all(item["images"] for item in items)


def test_should_make_exercise_cardio_when_picked_from_cardio_library(client: TestClient, workout_id: str) -> None:
    sets = [{"minutes": 20, "distance_km": 3.5}]

    created = client.post(
        f"/api/workouts/{workout_id}/exercises",
        json={"id": "e1", "name": "Corrida na esteira", "sets": sets, "catalog_id": TREADMILL},
    ).json()

    assert created["kind"] == "cardio"
    assert created["sets"] == [{"weight_kg": 0, "reps": 0, "minutes": 20, "distance_km": 3.5}]


def test_should_default_to_strength_and_accept_old_clients(client: TestClient, workout_id: str) -> None:
    created = client.post(
        f"/api/workouts/{workout_id}/exercises",
        json={"id": "e1", "name": "Supino", "sets": [{"weight_kg": 40, "reps": 10}], "catalog_id": BENCH},
    ).json()

    assert created["kind"] == "strength"
    assert created["sets"][0]["weight_kg"] == 40


def test_should_switch_kind_when_linked_to_cardio_entry(client: TestClient, workout_id: str) -> None:
    client.post(f"/api/workouts/{workout_id}/exercises", json={"id": "e1", "name": "Cardio", "sets": []})

    linked = client.patch("/api/exercises/e1", json={"catalog_id": TREADMILL}).json()
    renamed = client.patch("/api/exercises/e1", json={"name": "Esteira"}).json()

    assert linked["kind"] == "cardio"
    assert renamed["kind"] == "cardio"


def test_should_chart_total_minutes_and_distance(client: TestClient, workout_id: str) -> None:
    client.post(
        f"/api/workouts/{workout_id}/exercises",
        json={"id": "e1", "name": "Esteira", "sets": [{"minutes": 10, "distance_km": 1.5}], "catalog_id": TREADMILL},
    )
    client.put("/api/exercises/e1/sets", json={"sets": [{"minutes": 20, "distance_km": 2}, {"minutes": 5}]})

    [point] = client.get("/api/exercises/e1/history").json()

    assert point["minutes"] == 25
    assert point["distance_km"] == 2
    assert point["sets"][1] == {"weight_kg": 0, "reps": 0, "minutes": 5, "distance_km": 0}


def test_should_record_cardio_in_sessions(client: TestClient, workout_id: str) -> None:
    client.post(
        f"/api/workouts/{workout_id}/exercises",
        json={"id": "e1", "name": "Esteira", "sets": [{"minutes": 20, "distance_km": 3}], "catalog_id": TREADMILL},
    )
    start = datetime(2026, 11, 29, 18, tzinfo=UTC)
    payload = {
        "workout_id": workout_id,
        "workout_name": "Treino D",
        "started_at": start.isoformat(),
        "finished_at": (start + timedelta(minutes=30)).isoformat(),
        "sets": [
            {
                "exercise_id": "e1",
                "exercise_name": "Esteira",
                "exercise_position": 0,
                "set_index": 0,
                "weight_kg": 0,
                "reps": 0,
                "minutes": 20,
                "distance_km": 3,
                "done": True,
            }
        ],
    }

    saved = client.put("/api/sessions/s1", json=payload).json()
    [point] = client.get("/api/exercises/e1/sessions").json()

    assert saved["sets"][0]["minutes"] == 20
    assert saved["volume_kg"] == 0
    assert point["sets"] == [{"weight_kg": 0, "reps": 0, "minutes": 20, "distance_km": 3}]


def test_should_round_trip_cardio_through_backup(client: TestClient, workout_id: str) -> None:
    client.post(
        f"/api/workouts/{workout_id}/exercises",
        json={"id": "e1", "name": "Esteira", "sets": [{"minutes": 20, "distance_km": 3}], "catalog_id": TREADMILL},
    )
    backup = client.get("/api/export").json()

    assert client.post("/api/import-json", json=backup).status_code == 204
    [exercise] = client.get("/api/workouts").json()[0]["exercises"]

    assert exercise["kind"] == "cardio"
    assert exercise["sets"][0]["minutes"] == 20
    assert client.get("/api/exercises/e1/history").json()[0]["minutes"] == 20
