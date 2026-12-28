select
    symbol,
    bar_interval,
    open_time_utc,
    volume,
    quote_asset_volume
from {{ ref("stg_klines") }}
where
    volume < 0
    or quote_asset_volume < 0
