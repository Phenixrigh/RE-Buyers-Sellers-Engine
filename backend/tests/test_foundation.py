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


def test_cutoff_applies_to_api_profile_compare_and_export(tmp_path):
    from backend.app.main import create_app

    ingest(tmp_path)
    client = TestClient(create_app(tmp_path))
    for path in [
        "/markets/county:06037/profile",
        "/markets/county:06037/export.csv",
        "/markets/compare?ids=county:06037",
    ]:
        separator = "&" if "?" in path else "?"
        response = client.get("/api/v1" + path + separator + "available_as_of=2010-01-01")
        assert response.status_code == 404
    assert client.get("/api/v1/markets/county:06037/profile?available_as_of=bad").status_code == 422


def test_pinned_snapshot_keeps_profile_comparison_export_consistent(tmp_path):
    from backend.app.main import create_app
    from pipelines.census.acs import ingest_bytes

    first = ingest(tmp_path)
    ingest_bytes(FIXTURE.read_bytes(), year=2022, root=tmp_path, synthetic=True)
    client = TestClient(create_app(tmp_path))
    profile = client.get(f"/api/v1/markets/county:06037/profile?snapshot_id={first}").json()
    assert profile["snapshot_id"] == first
    assert profile["observations"][0]["period_end"] == "2023-12-31"
    comparison = client.get(f"/api/v1/markets/compare?ids=county:06037&snapshot_id={first}").json()
    assert comparison["snapshot_id"] == first
    exported = client.get(f"/api/v1/markets/county:06037/export.csv?snapshot_id={first}").text
    assert "2023-12-31" in exported and first in exported
    assert (
        client.get("/api/v1/markets/county:06037/profile?snapshot_id=../../bad").status_code == 422
    )


def test_live_wrong_state_response_never_promotes(tmp_path):
    from backend.app.services.store import Store
    from pipelines.census.acs import fetch_counties

    first = ingest(tmp_path)

    def handler(request):
        return httpx.Response(200, content=FIXTURE.read_bytes())

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ValueError, match="state"):
            fetch_counties(year=2023, state="36", root=tmp_path, client=client)
    assert Store(tmp_path).snapshot_id() == first


@pytest.mark.parametrize("corrupt", ["pointer", "parquet", "manifest"])
def test_corrupt_storage_is_not_ready(tmp_path, corrupt):
    from backend.app.main import create_app

    first = ingest(tmp_path)
    paths = {
        "pointer": tmp_path / "current.json",
        "parquet": tmp_path / "snapshots" / first / "observations.parquet",
        "manifest": tmp_path / "snapshots" / first / "manifest.json",
    }
    paths[corrupt].write_text("corrupt")
    client = TestClient(create_app(tmp_path), raise_server_exceptions=False)
    assert client.get("/api/v1/health").status_code == 200
    assert client.get("/api/v1/health").json()["data_ready"] is False
    assert client.get("/api/v1/geographies").status_code == 503


def test_reimport_corrupt_snapshot_keeps_last_good_pointer(tmp_path):
    from backend.app.services.store import Store
    from pipelines.census.acs import ingest_bytes

    first = ingest(tmp_path)
    (tmp_path / "snapshots" / first / "observations.parquet").write_text("corrupt")
    second = ingest_bytes(FIXTURE.read_bytes(), year=2022, root=tmp_path, synthetic=True)
    with pytest.raises(ValueError, match="integrity"):
        ingest(tmp_path)
    assert Store(tmp_path).snapshot_id() == second


def test_unexpected_negative_rejected_and_null_distinguished(tmp_path):
    from backend.app.services.store import Store

    rows = json.loads(FIXTURE.read_bytes())
    rows[1][1] = "-42"
    with pytest.raises(ValueError):
        ingest(tmp_path, json.dumps(rows).encode())
    rows[1][1] = None
    ingest(tmp_path, json.dumps(rows).encode())
    population = next(
        r for r in Store(tmp_path).observations("county:06037") if r["metric_code"] == "population"
    )
    assert population["missing_reason"] == "source_null"
    special = next(
        r
        for r in Store(tmp_path).observations("county:06065")
        if r["metric_code"] == "housing_units"
    )
    assert "source_code:-666666666" in special["quality_flags"]


def test_unverified_boundary_vintage_is_not_claimed_as_release_year(tmp_path):
    from backend.app.services.store import Store

    ingest(tmp_path)
    row = Store(tmp_path).observations()[0]
    assert row["geography"]["vintage"] == "unverified"
    assert "geography_vintage_unverified" in row["quality_flags"]
