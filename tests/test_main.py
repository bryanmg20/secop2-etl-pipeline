import sys
from unittest.mock import MagicMock

import pandas as pd
import pytest

import main


@pytest.fixture
def pipeline(monkeypatch):
    """Run main() with the database, the API, and every transform/load step mocked out."""
    monkeypatch.setattr(main.database, "get_connection", MagicMock())
    monkeypatch.setattr(main.database, "create_schema", MagicMock())
    for name in dir(main):
        if name.startswith(("transform_", "load_")) and name != "load_cursor":
            monkeypatch.setattr(main, name, MagicMock())

    def run(mode, pages, max_dates=(20261130, 20261130)):
        monkeypatch.setattr(sys, "argv", ["main.py", "--mode", mode])
        read_sql = MagicMock(return_value=pd.DataFrame([max_dates]))
        monkeypatch.setattr(main.pd, "read_sql_query", read_sql)
        extract = MagicMock(side_effect=[*pages, pd.DataFrame()])
        monkeypatch.setattr(main, "extract_data", extract)
        main.main()
        return read_sql, [call.args[0] for call in extract.call_args_list]

    return run


def page(*ids):
    return pd.DataFrame({":id": list(ids)})


def test_incremental_start_dates_are_computed_once(pipeline):
    # Regression for #11: the window used to be recomputed after each page, after the
    # page's rows were loaded, so it could move forward and skip rows.
    read_sql, clauses = pipeline("incremental", [page("row-1", "row-2"), page("row-3")])

    assert read_sql.call_count == 1
    assert clauses == [
        "(ultima_actualizacion >= '2026-11-27' OR fecha_de_firma >= '2026-11-27')",
        "(ultima_actualizacion >= '2026-11-27' OR fecha_de_firma >= '2026-11-27') AND :id > 'row-2'",
        "(ultima_actualizacion >= '2026-11-27' OR fecha_de_firma >= '2026-11-27') AND :id > 'row-3'",
    ]


def test_incremental_on_empty_table_fails_clearly(pipeline):
    with pytest.raises(ValueError, match="--mode initial"):
        pipeline("incremental", [], max_dates=(None, None))
