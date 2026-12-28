"""Test the incremental SQL selection without Google Cloud."""

import sqlite3
from pathlib import Path

from jinja2 import Environment


def test_incremental_fact_prices_includes_late_recovered_rows() -> None:
    sql_path = Path(__file__).parents[2] / "dbt/models/marts/fact_prices.sql"
    query = (
        Environment()
        .from_string(sql_path.read_text())
        .render(
            config=lambda **kwargs: "",
            ref=lambda name: name,
            is_incremental=lambda: True,
            this="fact_prices",
        )
    )
    fields = (
        "symbol, bar_interval, open_time_utc, open_date, open, high, low, close, "
        "volume, quote_asset_volume, number_of_trades, taker_buy_base_asset_volume, "
        "taker_buy_quote_asset_volume, loaded_at, batch_id"
    )

    with sqlite3.connect(":memory:") as conn:
        conn.create_function("timestamp", 1, lambda value: value)
        conn.execute(f"create table int_klines_normalized ({fields})")
        conn.execute(f"create table fact_prices ({fields})")
        conn.execute(
            "insert into fact_prices (open_time_utc, loaded_at) values (?, ?)",
            ("2024-01-02 23:00", "2024-01-03"),
        )
        conn.executemany(
            "insert into int_klines_normalized (open_time_utc, loaded_at) values (?, ?)",
            [
                ("2024-01-01 00:00", "2024-01-02"),  # unchanged old row
                ("2024-01-01 01:00", "2024-01-04"),  # recovered earlier hour
                ("2024-01-03 00:00", "2024-01-04"),  # new row
            ],
        )
        timestamps = {row[2] for row in conn.execute(query)}

    assert timestamps == {"2024-01-01 01:00", "2024-01-03 00:00"}
