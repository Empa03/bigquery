import json

import pandas as pd
import pytest

from analytics import sales_metrics
from data_source import (
    COLUMNS,
    LOCAL_DATA,
    DataSourceError,
    LabStep,
    load_local,
    read_local_records,
)


@pytest.fixture
def local_frame():
    try:
        return load_local()
    except LabStep as exc:
        pytest.skip(str(exc))


def test_snapshot_is_a_list_of_sales_rows():
    records = read_local_records(LOCAL_DATA)
    assert all(set(record) == set(COLUMNS) for record in records)


@pytest.mark.parametrize("data", [[], "not a list", [{"month": "2025-01"}]])
def test_local_source_rejects_bad_rows(tmp_path, data):
    sample = tmp_path / "empty_or_invalid.json"
    sample.write_text(json.dumps(data), encoding="utf-8")
    if isinstance(data, list) and data:
        try:
            with pytest.raises(DataSourceError, match="saknar fält"):
                load_local(sample)
        except LabStep as exc:
            pytest.skip(str(exc))
    else:
        with pytest.raises(DataSourceError, match="inga försäljningsrader|lista med JSON-objekt"):
            read_local_records(sample)


def test_local_loader_returns_shared_columns(local_frame):
    assert isinstance(local_frame, pd.DataFrame)
    assert list(local_frame.columns) == COLUMNS
    assert not local_frame.duplicated(["month", "category"]).any()


def test_metrics_match_course_data(local_frame):
    try:
        totals = sales_metrics(local_frame)
    except LabStep as exc:
        pytest.skip(str(exc))
    assert totals["sale_count"] == 480
    assert totals["units_sold"] == 1_200
    assert totals["revenue"] == pytest.approx(1_048_800)
