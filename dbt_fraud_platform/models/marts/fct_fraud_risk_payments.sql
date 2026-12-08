-- Copyright (c) 2026 Dinesan Salimkumar. All rights reserved.

with features as (
    select *
    from {{ ref('int_customer_payment_features') }}
),

scored as (
    select
        *,
        (
            case when is_geo_mismatch then 35 else 0 end
            + case when txn_count_10m >= 4 then 30 when txn_count_10m = 3 then 15 else 0 end
            + case when amount >= 1000 then 25 when amount >= 500 then 12 else 0 end
            + case when amount_to_prior_avg_ratio >= 4.0 then 20 when amount_to_prior_avg_ratio >= 2.0 then 10 else 0 end
        ) as raw_risk_score
    from features
),

final as (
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
        prior_avg_amount,
        amount_to_prior_avg_ratio,
        least(100, raw_risk_score) as fraud_risk_score,
        case
            when least(100, raw_risk_score) >= 60 then 'HIGH'
            when least(100, raw_risk_score) >= 30 then 'MEDIUM'
            else 'LOW'
        end as risk_tier
    from scored
)

select *
from final
