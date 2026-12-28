-- Copyright (c) 2026 Dinesan Salimkumar. All rights reserved.

with stg as (
    select
        event_id,
        transaction_id,
        customer_id,
        merchant_id,
        amount,
        currency,
        payment_method,
        billing_country,
        ip_country,
        device_id,
        event_timestamp,
        sim_scenario,
        is_geo_mismatch,
        unix_micros(event_timestamp) as event_epoch_us
    from {{ ref('stg_payments') }}
),

windowed as (
    select
        *,
        count(*) over (
            partition by customer_id
            order by event_epoch_us
            range between 600000000 preceding and current row
        ) as txn_count_10m,
        avg(cast(amount as float64)) over (
            partition by customer_id, currency
            order by event_timestamp, event_id
            rows between unbounded preceding and 1 preceding
        ) as prior_avg_amount,
        count(*) over (
            partition by customer_id
            order by event_timestamp, event_id
            rows between unbounded preceding and 1 preceding
        ) as prior_txn_count
    from stg
)

select
    event_id,
    transaction_id,
    customer_id,
    merchant_id,
    amount,
    currency,
    payment_method,
    billing_country,
    ip_country,
    device_id,
    event_timestamp,
    sim_scenario,
    is_geo_mismatch,
    txn_count_10m,
    prior_txn_count,
    round(cast(prior_avg_amount as numeric), 2) as prior_avg_amount,
    round(
        cast(
            safe_divide(cast(amount as float64), nullif(prior_avg_amount, 0))
            as numeric
        ),
        2
    ) as amount_to_prior_avg_ratio
from windowed
