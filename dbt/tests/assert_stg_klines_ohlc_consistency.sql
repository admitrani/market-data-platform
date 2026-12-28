select
    symbol,
    bar_interval,
    open_time_utc,
    open,
    high,
    low,
    close
from {{ ref("stg_klines") }}
where
    high < greatest(open, close)
    or low > least(open, close)
