-- © 2026 Dinesan Salimkumar. All rights reserved for original contributions.
select event_id
from {{ ref('fct_fraud_risk_payments') }}
where fraud_risk_score is null or fraud_risk_score not between 0 and 100
   or risk_tier is null or risk_tier != case when fraud_risk_score >= 60 then 'HIGH'
     when fraud_risk_score >= 30 then 'MEDIUM' else 'LOW' end
   or txn_count_10m < 1
