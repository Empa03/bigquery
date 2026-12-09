import json
from pathlib import Path

import pandas as pd

from config import LOCATION, MAXIMUM_BYTES_BILLED, ROOT, Settings

COLUMNS = ["month", "category", "sale_count", "units_sold", "revenue"]
LOCAL_DATA = ROOT / "data" / "sales_summary.json"


class LabStep(NotImplementedError):
    """Mark a step that the student still needs to complete."""


class DataSourceError(RuntimeError):
    """Provide an explanation suitable for the dashboard."""


def read_local_records(path: Path) -> list[dict]:
    # The local file contains one JSON object per month and category.
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise DataSourceError("Kunde inte öppna den lokala JSON-filen.") from exc
    except (ValueError, UnicodeError) as exc:
        raise DataSourceError("Den lokala filen innehåller ogiltig JSON.") from exc

    if not isinstance(records, list) or not all(isinstance(row, dict) for row in records):
        raise DataSourceError("Försäljningsdata ska vara en lista med JSON-objekt.")
    if not records:
        raise DataSourceError("Datakällan gav inga försäljningsrader.")
    return records


def validate_sales_rows(records: list[dict]) -> None:
    if not records:
        raise DataSourceError("Datakällan gav inga försäljningsrader.")

    for row_number, row in enumerate(records, start=1):
        missing = [column for column in COLUMNS if column not in row]
        if missing:
            raise DataSourceError(f"Rad {row_number} saknar fält: {', '.join(missing)}.")


def normalize_sales_types(frame: pd.DataFrame) -> pd.DataFrame:
    # BigQuery can return Decimal, while JSON normally gives int or float.
    frame = frame.copy()
    valid_month = frame["month"].astype("string").str.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])")
    if not valid_month.fillna(False).all():
        raise DataSourceError("En eller flera månader saknar formatet ÅÅÅÅ-MM.")
    if not frame["category"].map(lambda value: isinstance(value, str) and bool(value.strip())).all():
        raise DataSourceError("En eller flera rader saknar en produktkategori.")

    for column in ("sale_count", "units_sold", "revenue"):
        numeric = pd.to_numeric(frame[column], errors="coerce")
        if numeric.isna().any() or numeric.isin([float("inf"), float("-inf")]).any():
            raise DataSourceError(f"Fältet {column} måste innehålla tal.")
        if column != "revenue" and not (numeric % 1 == 0).all():
            raise DataSourceError(f"Fältet {column} måste innehålla heltal.")
        frame[column] = numeric
    return frame


def to_sales_frame(records: list[dict]) -> pd.DataFrame:
    validate_sales_rows(records)

    frame = pd.DataFrame.from_records(
        records,
        columns=COLUMNS,
    )

    return normalize_sales_types(frame)
    # TODO 2: Check every row and build a DataFrame with the shared columns.
    # Return the frame with its numeric values normalized.


def load_local(path: Path = LOCAL_DATA) -> pd.DataFrame:
    records = read_local_records(path)
    return to_sales_frame(records)



def load_bigquery(settings: Settings) -> pd.DataFrame:
    # Import the SDK only in cloud mode so local mode never looks for credentials.
    from google.api_core.exceptions import BadRequest, Forbidden, GoogleAPICallError, NotFound
    from google.auth.exceptions import GoogleAuthError
    from google.cloud import bigquery

    sql = (ROOT / "sales_summary.sql").read_text(encoding="utf-8").format(table_id=settings.table_id)
    job_config = bigquery.QueryJobConfig(
        use_legacy_sql=False,
        maximum_bytes_billed=MAXIMUM_BYTES_BILLED,
    )

    try:
        # TODO 6: Create the client, submit the SELECT, wait and convert rows to dicts.
        # Keep LOCATION, job_config and the shared conversion to a DataFrame.
        raise LabStep("Fyll i molnhämtningen i steg 6 i README.")
    except GoogleAuthError as exc:
        raise DataSourceError("ADC saknas eller har gått ut. Följ inloggningen i steg 6.") from exc
    except Forbidden as exc:
        raise DataSourceError(
            "BigQuery nekade åtkomst. Kontrollera Google-kontot, läsrätten till datasetet "
            "och rätten att köra frågor i kursprojektet. Se felsökningen i README."
        ) from exc
    except NotFound as exc:
        raise DataSourceError("BigQuery hittade inte tabellen i EU. Kontrollera .env med läraren.") from exc
    except BadRequest as exc:
        raise DataSourceError("BigQuery avvisade frågan. Kontrollera SQL, region och bytegräns.") from exc
    except TimeoutError as exc:
        raise DataSourceError("BigQuery hann inte svara. Försök igen eller välj lokal data.") from exc
    except GoogleAPICallError as exc:
        raise DataSourceError("BigQuery kunde inte svara. Kontrollera anslutningen och försök igen.") from exc
