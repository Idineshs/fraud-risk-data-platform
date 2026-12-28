# © 2026 Dinesan Salimkumar. All rights reserved for original contributions.
import unittest
from demo import batch, score
from streamlit.testing.v1 import AppTest


class Payments(unittest.TestCase):
    def test_replay_and_burst(self):
        rows = batch(4)
        data = score(rows + rows).sort_values("event_timestamp")
        self.assertEqual(data.txn_count_10m.tolist(), [1, 2, 3, 4])
        self.assertEqual(data.fraud_risk_score.tolist(), [0, 0, 15, 100])
        self.assertEqual(data.risk_tier.tolist(), ["LOW", "LOW", "LOW", "HIGH"])

    def test_currencies_and_window(self):
        rows = batch(4)
        for i, row in enumerate(rows):
            row.update(event_timestamp=f"2026-01-01T00:{[0,5,10,11][i]:02}:00Z")
        rows[1]["currency"] = "USD"
        data = score(rows).sort_values("event_timestamp")
        self.assertEqual(data.txn_count_10m.tolist(), [1, 2, 3, 3])
        self.assertEqual(data.iloc[2].prior_avg_amount, 25)

    def test_medium(self):
        row = batch(4)[0]
        row["ip_country"] = "US"
        self.assertEqual(score([row]).iloc[0].risk_tier, "MEDIUM")

    def test_dashboard(self):
        app = AppTest.from_file("dashboard/app.py").run(timeout=20)
        self.assertFalse(app.exception)
        app.selectbox[0].select("GBP").run()
        self.assertGreaterEqual(int(app.metric[1].value), 1)

    def test_regenerated_batches(self):
        burst_ids = []
        for _ in range(2):
            rows = batch()
            data = score(rows)
            self.assertEqual(len(data), 200)
            self.assertEqual(data.event_id.nunique(), 200)
            burst = data.loc[data.customer_id == rows[0]["customer_id"]].sort_values("event_timestamp")
            self.assertEqual(burst.amount.tolist(), [25, 30, 35, 1200])
            self.assertEqual(burst.currency.tolist(), ["GBP"] * 4)
            self.assertEqual(burst.iloc[-1].fraud_risk_score, 100)
            self.assertEqual(burst.iloc[-1].risk_tier, "HIGH")
            burst_ids.append(burst.iloc[-1].event_id)
        self.assertNotEqual(*burst_ids)
