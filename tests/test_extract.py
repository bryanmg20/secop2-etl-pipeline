from unittest.mock import MagicMock

import pytest
import requests

from src import extract
from src.extract import ExtractionError, extract_data


def make_response(status_code, json_data=None, text=""):
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = json_data
    response.text = text
    return response


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    sleeps = []
    monkeypatch.setattr(extract.time, "sleep", sleeps.append)
    return sleeps


def mock_get(monkeypatch, *outcomes):
    """Make requests.get return (or raise) each outcome in turn."""
    get = MagicMock(side_effect=list(outcomes))
    monkeypatch.setattr(extract.requests, "get", get)
    return get


# ---- 1. success ----


def test_returns_dataframe_with_selected_columns(monkeypatch):
    mock_get(monkeypatch, make_response(200, [{":id": "row-1", "departamento": "Quindio"}]))

    df = extract_data("fecha_de_firma IS NOT NULL")

    assert len(df) == 1
    assert df.columns[0] == ":id"
    assert df.iloc[0]["departamento"] == "Quindio"


def test_returns_empty_dataframe_when_no_more_data(monkeypatch):
    mock_get(monkeypatch, make_response(200, []))

    df = extract_data()

    assert df.empty


# ---- 2. non-recoverable errors fail immediately ----


@pytest.mark.parametrize("status", [400, 401, 403, 404])
def test_non_recoverable_error_raises_without_retrying(monkeypatch, status):
    get = mock_get(monkeypatch, make_response(status, text="bad request"))

    with pytest.raises(ExtractionError, match=f"HTTP {status}"):
        extract_data()

    assert get.call_count == 1


# ---- 3. recoverable errors are retried ----


def test_recovers_after_transient_error(monkeypatch, no_sleep):
    mock_get(monkeypatch, make_response(503), make_response(200, [{":id": "row-1"}]))

    df = extract_data()

    assert len(df) == 1
    assert no_sleep == [1]


def test_raises_after_exhausting_retries_on_http_errors(monkeypatch, no_sleep):
    get = mock_get(monkeypatch, *[make_response(500)] * 4)

    with pytest.raises(ExtractionError, match="Max retries"):
        extract_data(max_retries=3)

    assert get.call_count == 4
    assert no_sleep == [1, 2, 4]  # no pointless sleep after the last attempt


def test_raises_after_exhausting_retries_on_timeouts(monkeypatch):
    mock_get(monkeypatch, *[requests.exceptions.Timeout("timed out")] * 3)

    with pytest.raises(ExtractionError, match="timed out"):
        extract_data(max_retries=2)
