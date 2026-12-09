import pandas as pd

from data_source import LabStep


def sales_metrics(frame: pd.DataFrame) -> dict[str, int | float]:
    return {
        "sale_count": int(frame["sale_count"].sum()),
        "units_sold": int(frame["units_sold"].sum()),
        "revenue": float(frame["revenue"].sum()),
    }
    # TODO 3: Sum the three numeric columns and return the named totals.
    # COUNT(*) was already computed for each month-category group.
