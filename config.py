from dataclasses import dataclass
import os
from pathlib import Path
import re

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent
LOCATION = "EU"
MAXIMUM_BYTES_BILLED = 100 * 1024**2


@dataclass(frozen=True)
class Settings:
    data_source: str
    project: str
    dataset: str
    table: str

    @property
    def table_id(self) -> str:
        # SQL parameters cannot represent identifiers. Check each option before interpolation.
        if not re.fullmatch(r"[a-z][a-z0-9-]*", self.project):
            raise ValueError("Kontrollera BQ_PROJECT_ID i .env.")
        if not all(re.fullmatch(r"[A-Za-z0-9_]+", part) for part in (self.dataset, self.table)):
            raise ValueError("Kontrollera BQ_DATASET och BQ_TABLE i .env.")
        return f"{self.project}.{self.dataset}.{self.table}"


def load_settings() -> Settings:
    values = {**dotenv_values(ROOT / ".env"), **os.environ}
    source = (values.get("DATA_SOURCE") or "local").strip().lower()
    if source not in {"local", "bigquery"}:
        raise ValueError("Sätt DATA_SOURCE till local eller bigquery i .env.")
    return Settings(
        data_source=source,
        project=values.get("BQ_PROJECT_ID") or "systementor-bigquery-lab",
        dataset=values.get("BQ_DATASET") or "course_analytics",
        table=values.get("BQ_TABLE") or "sales",
    )
