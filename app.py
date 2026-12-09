import pandas as pd
import streamlit as st

from analytics import sales_metrics
from config import Settings, load_settings
from data_source import DataSourceError, LabStep, load_bigquery, load_local


@st.cache_data(ttl=300)
def cached_bigquery_sales(settings: Settings) -> pd.DataFrame:
    # Reuse the same result for five minutes for this table and configuration.
    return load_bigquery(settings)


def whole_number(value: int | float) -> str:
    return f"{value:,.0f}".replace(",", " ")


def sek(value: int | float) -> str:
    if value == int(value):
        return f"{whole_number(value)} SEK"
    amount = f"{value:,.2f}".replace(",", " ").replace(".", ",")
    return f"{amount} SEK"


def show_dashboard(frame: pd.DataFrame, totals: dict[str, int | float]) -> None:
    # Step 4A: Display the three summary metrics.
    # Step 4B: Display monthly revenue in a bar chart.
    # Step 4C: Display revenue by product category.
    # Step 4D: Display the sales data in a table.

    # Replace this placeholder with the code from README step 4A.
    # Add the remaining steps below it.
    transactions, units, revenue = st.columns(3)
    transactions.metric("Transaktioner", whole_number(totals["sale_count"]))
    units.metric("Sålda enheter", whole_number(totals["units_sold"]))
    revenue.metric("Omsättning", sek(totals["revenue"]))

    by_month = frame.groupby("month", as_index=False)["revenue"].sum()
    monthly, categories = st.columns(2)

    with monthly:
        st.subheader("Omsättning per månad")
        st.bar_chart(by_month, x="month", y="revenue", x_label="Månad", y_label="SEK")

    by_category = frame.groupby("category", as_index=False)["revenue"].sum()

    with categories:
        st.subheader("Omsättning per produktkategori")
        st.bar_chart(
            by_category,
            x="category",
            y="revenue",
            x_label="Produktkategori",
            y_label="SEK",
            sort="-revenue",
        )
    st.subheader("Månad och kategori")
    st.dataframe(frame.sort_values(["month", "category"]), hide_index=True)

def main() -> None:
    st.set_page_config(page_title="Försäljningsdashboard", layout="wide")
    st.title("Försäljningsdashboard")
    st.caption("Webbshoppens försäljning per månad och produktkategori.")

    try:
        settings = load_settings()
    except ValueError as exc:
        st.error(str(exc))
        return

    if settings.data_source == "local":
        st.caption("Datakälla: Lokal JSON")
    else:
        st.caption("Datakälla: Google BigQuery (EU)")

    try:
        frame = load_local() if settings.data_source == "local" else cached_bigquery_sales(settings)
        totals = sales_metrics(frame)
    except LabStep as exc:
        st.info(str(exc))
        return
    except (DataSourceError, ValueError) as exc:
        st.error(str(exc))
        if settings.data_source == "bigquery":
            st.info("För att byta datakälla, sätt DATA_SOURCE=local i .env och starta om Streamlit.")
        return

    show_dashboard(frame, totals)


if __name__ == "__main__":
    main()
