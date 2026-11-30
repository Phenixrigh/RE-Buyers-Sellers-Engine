import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

FIXTURE = Path("tests/fixtures/acs_counties_synthetic.json")


def ingest(tmp_path, payload=None):
    from pipelines.census.acs import ingest_bytes

    return ingest_bytes(payload or FIXTURE.read_bytes(), year=2023, root=tmp_path, synthetic=True)


def test_growth_null_zero_and_pressure():
    from backend.app.analytics.households import demand_pressure, growth_rate

    assert growth_rate(110, 100) == pytest.approx(10)
    assert growth_rate(0, 100) == -100
    assert growth_rate(10, 0) is None
    assert growth_rate(None, 100) is None
    assert demand_pressure(3, 1) == 2
    assert demand_pressure(None, 1) is None


def test_acs_preserves_geography_units_moe_and_missingness(tmp_path):
    from backend.app.services.store import Store

    ingest(tmp_path)
    rows = Store(tmp_path).observations("county:06065", 2023)
    metrics = {r["metric_code"]: r for r in rows}
    assert metrics["households"]["value"] == 0
    assert metrics["housing_units"]["value"] is None
    assert metrics["housing_units"]["missing_reason"] == "source_special_value"
    assert metrics["population"]["margin_of_error"] == 80
    assert metrics["population"]["geography"]["id"] == "06065"
    assert metrics["population"]["period_start"] == "2019-01-01"
    assert metrics["population"]["observation_type"] == "survey"
    assert metrics["population"]["synthetic"] is True
    assert metrics["population"]["published_at"] is None


def test_repeat_ingest_preserves_raw_hash_and_snapshot(tmp_path):
    from backend.app.services.store import Store

    first = ingest(tmp_path)
    second = ingest(tmp_path)
    assert first == second
    assert len(Store(tmp_path).observations()) == 6
    assert len(list((tmp_path / "raw").glob("*.json"))) == 1
    assert next((tmp_path / "raw").glob("*.json")).read_bytes() == FIXTURE.read_bytes()


@pytest.mark.parametrize("mutation", ["missing_column", "duplicate", "bad_value", "short_row"])
def test_invalid_release_does_not_replace_valid_snapshot(tmp_path, mutation):
    from backend.app.services.store import Store

    first = ingest(tmp_path)
    rows = json.loads(FIXTURE.read_bytes())
    if mutation == "missing_column":
        rows[0][1] = "unexpected"
    elif mutation == "duplicate":
        rows.append(rows[1])
    elif mutation == "short_row":
        rows[1].pop()
    else:
        rows[1][1] = "not-a-number"
    with pytest.raises(ValueError):
        ingest(tmp_path, json.dumps(rows).encode())
    assert Store(tmp_path).snapshot_id() == first
    assert len(Store(tmp_path).observations()) == 6


def test_unknown_publication_excluded_from_historical_queries(tmp_path):
    from backend.app.services.store import Store

    ingest(tmp_path)
    assert Store(tmp_path).observations(available_as_of="2024-12-31") == []


def test_interrupted_download_keeps_existing_snapshot(tmp_path):
    from backend.app.services.store import Store
    from pipelines.census.acs import fetch_counties

    first = ingest(tmp_path)

    def handler(request):
        raise httpx.ReadError("connection interrupted", request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(httpx.HTTPError):
            fetch_counties(year=2023, state="06", root=tmp_path, client=client)
    assert Store(tmp_path).snapshot_id() == first


def test_api_empty_ready_and_query_validation(tmp_path):
    from backend.app.main import create_app

    client = TestClient(create_app(tmp_path))
    assert client.get("/api/v1/health").json()["data_ready"] is False
    assert client.get("/api/v1/geographies").json()["items"] == []
    ingest(tmp_path)
    assert client.get("/api/v1/health").json()["data_ready"] is True
    data = client.get("/api/v1/markets/county:06037/profile?year=2023").json()
    assert data["observations"][0]["source_id"] == "census_acs5"
    assert data["synthetic"] is True
    assert data["snapshot_id"]
    assert client.get("/api/v1/markets/county:99999/profile").status_code == 404
    assert client.get("/api/v1/markets/county:06037/profile?year=bad").status_code == 422
    assert client.get("/api/v1/geographies?limit=10001").status_code == 422
    assert client.post("/api/v1/data/refresh").status_code == 404


def test_compare_and_csv_keep_metadata(tmp_path):
    from backend.app.main import create_app

    ingest(tmp_path)
    client = TestClient(create_app(tmp_path))
    response = client.get(
        "/api/v1/markets/compare", params=[("ids", "county:06037"), ("ids", "county:06065")]
    )
    assert response.status_code == 200
    assert len(response.json()["markets"]) == 2
    csv = client.get("/api/v1/markets/county:06065/export.csv").text
    assert "source_id" in csv and "synthetic" in csv and "margin_of_error" in csv
    assert "census_acs5" in csv and "source_special_value" in csv
    assert client.get("/api/v1/markets/compare", params={"ids": "x' OR 1=1--"}).status_code == 404


def test_csv_formula_names_escaped(tmp_path):
    from backend.app.main import create_app

    rows = json.loads(FIXTURE.read_bytes())
    rows[1][0] = "=1+1"
    ingest(tmp_path, json.dumps(rows).encode())
    csv = TestClient(create_app(tmp_path)).get("/api/v1/markets/county:06037/export.csv").text
    assert "'=1+1" in csv
