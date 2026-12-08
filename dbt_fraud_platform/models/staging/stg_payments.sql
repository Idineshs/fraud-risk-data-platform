-- Copyright (c) 2026 Dinesan Salimkumar. All rights reserved.

with source_payments as (
    select *
    from {{ source('raw_fraud', 'payments_raw') }}
),

cleaned as (
    select
        cast(event_id as string) as event_id,
        cast(transaction_id as string) as transaction_id,
        cast(customer_id as string) as customer_id,
        cast(merchant_id as string) as merchant_id,
        cast(amount as numeric) as amount,
        upper(trim(cast(currency as string))) as currency,
        lower(trim(cast(payment_method as string))) as payment_method,
        upper(trim(cast(billing_country as string))) as billing_country,
        upper(trim(cast(ip_country as string))) as ip_country,
        cast(device_id as string) as device_id,
        cast(event_timestamp as timestamp) as event_timestamp,
        lower(trim(cast(sim_scenario as string))) as sim_scenario,
        case
            when upper(trim(cast(billing_country as string))) != upper(trim(cast(ip_country as string)))
            then true
            else false
        end as is_geo_mismatch
    from source_payments
    where event_id is not null
      and transaction_id is not null
),

deduplicated as (
    select
        *,
        row_number() over (
            partition by event_id
            order by event_timestamp desc
        ) as row_num
    from cleaned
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
    is_geo_mismatch
from deduplicated
where row_num = 1
