import os
import time

import pandas as pd
import requests
from dotenv import load_dotenv

from src.logger import get_logger

logger = get_logger(__name__)


class ExtractionError(Exception):
    """Raised when data cannot be fetched from the SECOP II API."""


load_dotenv()

secopii_api_url = os.getenv("API_SECOPII")

if not secopii_api_url:
    raise ValueError("API_SECOPII environment variable is required")

app_token = os.getenv("SOCRATA_APP_TOKEN")  # optional but recommended


def extract_data(where_clause=None, max_retries=3) -> pd.DataFrame:
    """Extract data from the SECOP II API using keyset pagination on :id.

    Args:
        where_clause: WHERE clause to filter the data.
        max_retries: how many times to retry after a recoverable error.

    Returns:
        pd.DataFrame: the extracted data, or an empty DataFrame if there is no more data.

    Raises:
        ExtractionError: if the API returns a non-recoverable error, or if every retry fails.
    """
    limit = 5000

    columns = [
        # location
        "departamento",
        "ciudad",
        # entity
        "codigo_entidad",
        "nit_entidad",
        "nombre_entidad",
        "orden",
        "sector",
        "rama",
        # contract
        "id_contrato",
        "estado_contrato",
        "tipo_de_contrato",
        "liquidaci_n",
        "obligaci_n_ambiental",
        "espostconflicto",
        "valor_del_contrato",
        "valor_pendiente_de_pago",
        "valor_pagado",
        "entidad_centralizada",
        "modalidad_de_contratacion",
        "origen_de_los_recursos",
        "destino_gasto",
        "habilita_pago_adelantado",
        "obligaciones_postconsumo",
        "reversion",
        "valor_de_pago_adelantado",
        "valor_facturado",
        "valor_amortizado",
        "valor_pendiente_de",
        "valor_pendiente_de_ejecucion",
        "dias_adicionados",
        "duraci_n_del_contrato",
        "el_contrato_puede_ser_prorrogado",
        # provider
        "codigo_proveedor",
        "tipodocproveedor",
        "documento_proveedor",
        "proveedor_adjudicado",
        "es_pyme",
        "es_grupo",
        # dates
        "fecha_de_firma",
        "fecha_de_inicio_del_contrato",
        "fecha_de_fin_del_contrato",
        "fecha_inicio_liquidacion",
        "fecha_fin_liquidacion",
        "ultima_actualizacion",
    ]

    select_columns = [":id"] + columns  # include the system column too

    params = {
        "$select": ",".join(select_columns),
        "$where": where_clause,
        "$order": ":id ASC",
        "$limit": limit,
    }

    headers = {"X-App-Token": app_token} if app_token else {}

    delay = 1  # initial delay for exponential backoff
    last_error = None
    for attempt in range(max_retries + 1):
        if attempt > 0:
            logger.warning(f"{last_error}. Retrying in {delay}s (attempt {attempt}/{max_retries})...")
            time.sleep(delay)
            delay *= 2  # exponential backoff

        try:
            logger.info(f"Starting data extraction with WHERE clause: {where_clause}")
            response = requests.get(secopii_api_url, params=params, headers=headers, timeout=(60, 120))

            if response.status_code == 200:
                data = response.json()
                if not data:
                    logger.info("No more data to fetch.")
                    return pd.DataFrame()  # Return an empty DataFrame instead of False

                df_data = pd.DataFrame(data)
                df_data = df_data.reindex(columns=select_columns)  # include ':id' + original columns

                logger.info(f"Fetched {len(df_data)} records...")
                return df_data

            recoverable_errors = [429, 500, 502, 503, 504, 408]
            if response.status_code in recoverable_errors:
                last_error = f"Recoverable error: HTTP {response.status_code}"
                continue  # Retry the request

            raise ExtractionError(f"SECOP II API returned HTTP {response.status_code}: {response.text[:500]}")

        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_error = f"Request failed: {e}"
            continue  # Retry the request

    raise ExtractionError(f"Max retries ({max_retries}) exceeded. Last error: {last_error}")
