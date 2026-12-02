from datetime import date

import pytest

from src.soql import build_where_clause, incremental_start_dates, quote

# ---- 1. quoting ----


def test_quote_wraps_value():
    assert quote("row-abc") == "'row-abc'"


def test_quote_escapes_single_quotes():
    assert quote("row-o'brien") == "'row-o''brien'"


# ---- 2. initial mode ----


def test_initial_without_cursor():
    assert build_where_clause("initial") == "fecha_de_firma IS NOT NULL"


def test_initial_with_cursor():
    assert build_where_clause("initial", last_row_id="row-abc") == "fecha_de_firma IS NOT NULL AND :id > 'row-abc'"


# ---- 3. incremental mode ----


def test_incremental_without_cursor():
    clause = build_where_clause("incremental", since_update=date(2026, 11, 27), since_signing=date(2026, 11, 25))
    assert clause == "(ultima_actualizacion >= '2026-11-27' OR fecha_de_firma >= '2026-11-25')"


def test_incremental_with_cursor():
    clause = build_where_clause(
        "incremental", last_row_id="row-abc", since_update=date(2026, 11, 27), since_signing=date(2026, 11, 25)
    )
    assert clause == "(ultima_actualizacion >= '2026-11-27' OR fecha_de_firma >= '2026-11-25') AND :id > 'row-abc'"


def test_incremental_requires_start_dates():
    with pytest.raises(ValueError, match="since_update"):
        build_where_clause("incremental")


def test_unknown_mode_raises():
    with pytest.raises(ValueError, match="Unknown mode"):
        build_where_clause("full")


# ---- 4. incremental start dates ----


def test_start_dates_go_back_lookback_days():
    assert incremental_start_dates(20261130, 20261201) == (date(2026, 11, 27), date(2026, 11, 28))


def test_start_dates_cross_month_boundary():
    assert incremental_start_dates(20260302, 20260101, lookback_days=3) == (date(2026, 2, 27), date(2025, 12, 29))


def test_start_dates_accept_float_keys():
    # pandas returns float64 when the column has NULLs
    assert incremental_start_dates(20261130.0, 20261130.0) == (date(2026, 11, 27), date(2026, 11, 27))


@pytest.mark.parametrize("keys", [(None, 20261130), (20261130, None), (None, None)])
def test_start_dates_on_empty_table_raise(keys):
    with pytest.raises(ValueError, match="--mode initial"):
        incremental_start_dates(*keys)
