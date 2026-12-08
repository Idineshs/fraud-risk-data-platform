import json
import random
import uuid
from datetime import datetime, timezone
from typing import Dict, Any

CURRENCIES = ["GBP", "EUR", "USD"]
COUNTRIES = ["GB", "DE", "NL", "FR", "US", "IN"]
PAYMENT_METHODS = ["card_visa", "card_mastercard", "apple_pay", "google_pay", "bank_transfer"]

def generate_transaction(force_fraud: bool = False) -> Dict[str, Any]:
    is_fraud_pattern = force_fraud or (random.random() < 0.12)
    customer_id = f"cust_{random.randint(1000, 1250)}"
    merchant_id = f"merch_{random.randint(100, 140)}"
    billing_country = random.choice(COUNTRIES[:4])

    if is_fraud_pattern:
        scenario = random.choice(["high_amount", "geo_mismatch", "rapid_burst"])
        amount = round(random.uniform(850.0, 4500.0), 2) if scenario == "high_amount" else round(random.uniform(15.0, 600.0), 2)
        ip_country = random.choice([c for c in COUNTRIES if c != billing_country]) if scenario == "geo_mismatch" else billing_country
        risk_hint = scenario
    else:
        amount = round(random.uniform(5.0, 250.0), 2)
        ip_country = billing_country
        risk_hint = "normal"

    return {
        "event_id": str(uuid.uuid4()),
        "transaction_id": f"txn_{uuid.uuid4().hex[:12]}",
        "customer_id": customer_id,
        "merchant_id": merchant_id,
        "amount": amount,
        "currency": random.choice(CURRENCIES),
        "payment_method": random.choice(PAYMENT_METHODS),
        "billing_country": billing_country,
        "ip_country": ip_country,
        "device_id": f"dev_{random.randint(1, 300)}",
        "event_timestamp": datetime.now(timezone.utc).isoformat(),
        "sim_scenario": risk_hint,
    }

if __name__ == "__main__":
    for _ in range(5):
        print(json.dumps(generate_transaction()))
