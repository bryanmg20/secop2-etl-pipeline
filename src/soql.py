"""Build the SoQL `$where` clause sent to the SECOP II API."""

from datetime import date, datetime, timedelta

LOOKBACK_DAYS = 3


def quote(value: str) -> str:
    """Return value as a SoQL string literal, escaping single quotes by doubling them."""
    return "'" + str(value).replace("'", "''") + "'"


def incremental_start_dates(max_update_id, max_signing_id, lookback_days: int = LOOKBACK_DAYS) -> tuple[date, date]:
    """Turn the latest date keys loaded (YYYYMMDD) into the start dates of an incremental run.

    Each date goes back `lookback_days` to pick up late changes.

    Raises:
        ValueError: if either key is missing (an empty contract table): run the initial load first.
    """
    if max_update_id is None or max_signing_id is None:
        raise ValueError("No contracts loaded yet: run the pipeline with --mode initial first.")

    lookback = timedelta(days=lookback_days)
    since_update = datetime.strptime(str(int(max_update_id)), "%Y%m%d").date() - lookback
    since_signing = datetime.strptime(str(int(max_signing_id)), "%Y%m%d").date() - lookback
    return since_update, since_signing


def build_where_clause(
    mode: str,
    last_row_id: str | None = None,
    since_update: date | None = None,
    since_signing: date | None = None,
) -> str:
    """Build the `$where` clause for one page of an extraction.

    Args:
        mode: "initial" (every signed contract) or "incremental" (changed or signed since the start dates).
        last_row_id: the last `:id` already loaded; only rows after it are requested (keyset pagination).
        since_update: incremental only, the earliest `ultima_actualizacion` to fetch.
        since_signing: incremental only, the earliest `fecha_de_firma` to fetch.
    """
    if mode == "initial":
        clause = "fecha_de_firma IS NOT NULL"
    elif mode == "incremental":
        if since_update is None or since_signing is None:
            raise ValueError("Incremental mode needs since_update and since_signing.")
        clause = (
            f"(ultima_actualizacion >= {quote(since_update.isoformat())}"
            f" OR fecha_de_firma >= {quote(since_signing.isoformat())})"
        )
    else:
        raise ValueError(f"Unknown mode: {mode!r}")

    if last_row_id is not None:
        clause += f" AND :id > {quote(last_row_id)}"

    return clause
