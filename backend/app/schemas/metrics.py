"""Canonical definitions for the implemented count metrics, not a universal ontology."""

from typing import Literal

from pydantic import BaseModel

MetricCode = Literal["population", "households", "housing_units"]
Unit = Literal["persons", "households", "housing_units"]


class MetricDefinition(BaseModel):
    code: MetricCode
    label: str
    unit: Unit
    source_variable: str
    universe: str
    aggregation: Literal["sum_disjoint_same_period"] = "sum_disjoint_same_period"
    limitation: str = "ACS five-year survey estimate; overlapping periods are not independent."


METRICS = {
    "population": MetricDefinition(
        code="population",
        label="Population",
        unit="persons",
        source_variable="B01003_001",
        universe="Total population",
    ),
    "households": MetricDefinition(
        code="households",
        label="Households",
        unit="households",
        source_variable="B11001_001",
        universe="Households",
    ),
    "housing_units": MetricDefinition(
        code="housing_units",
        label="Housing units",
        unit="housing_units",
        source_variable="B25001_001",
        universe="Housing units",
    ),
}
