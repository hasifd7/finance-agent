import unittest
from types import SimpleNamespace as NS

import agent
import finance

DATA = finance.load_transactions("sample_transactions.csv")


class FinanceTests(unittest.TestCase):
    def test_summary(self):
        s = finance.monthly_summary(DATA, "2026-11")
        self.assertEqual((s["income"], s["spending"], s["saved"]), (85000.0, 42300.0, 42700.0))

    def test_budget(self):
        r = finance.check_budget(DATA, "2026-11", {"Dining": 3000})
        self.assertTrue(r["categories"]["dining"]["over_budget"])

    def test_savings_plan(self):
        self.assertEqual(finance.savings_plan(100000, 10000, 15000)["months"], 6)
        self.assertIn("error", finance.savings_plan(1000, 0, 0))

    def test_agent_loop(self):
        call = NS(type="tool_use", id="t1", name="monthly_summary", input={"month": "2026-11"})
        replies = iter([
            NS(stop_reason="tool_use", content=[call]),
            NS(stop_reason="end_turn", content=[NS(type="text", text="done")]),
        ])
        client = NS(messages=NS(create=lambda **kw: next(replies)))
        messages = [{"role": "user", "content": "How was November?"}]
        self.assertEqual(agent.ask(client, messages, DATA, "INR"), "done")
        self.assertIn("42700", messages[2]["content"][0]["content"])


if __name__ == "__main__":
    unittest.main()
