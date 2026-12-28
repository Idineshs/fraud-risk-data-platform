-- © 2026 Dinesan Salimkumar. All rights reserved for original contributions.
select event_id from {{ ref('stg_payments') }} s
full join {{ ref('fct_fraud_risk_payments') }} m using (event_id)
group by event_id having count(s.event_id) != 1 or count(m.event_id) != 1
