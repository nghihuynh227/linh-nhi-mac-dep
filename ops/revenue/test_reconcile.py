import unittest

from ops.revenue.reconcile import reconcile, timestamp


def line(**changes):
    return dict(dict(creator_username="test", order_id="11", sku_id="22",
                     create_time=10, update_time=12, currency="VND", status=2,
                     actual_commission="123", content_id="44", content_type="VIDEO"), **changes)


class RevenueTests(unittest.TestCase):
    def test_latest_version_and_cross_check(self):
        rows = [line(), line(), line(update_time=11, status=1),
                line(sku_id="33", status=1, est_commission="12"),
                line(order_id="30", fully_refunded=1), line(order_id="31", create_time=20)]
        r = reconcile(rows, "test", 10, 20, [line(), line(), line(order_id="88")])
        self.assertEqual(r["full_window_cross_check"], dict(matched_lines=1, only_shop=1, only_riohub=2))
        self.assertEqual((r["mixed"], r["cancelled_or_refunded_only"]), (1, 1))
        self.assertEqual((r["settled_vnd"], r["pending_estimate_vnd"]), ("123", "12"))
        self.assertIsNone(r["paid_to_bank_vnd"])

    def test_missing_metrics_and_video(self):
        self.assertIsNone(reconcile([], "test", 10, 20)["settled_vnd"])
        rows = [line(), line(order_id="88", content_id="55", actual_commission=None)]
        self.assertIsNone(reconcile(rows, "test", 10, 20)["settled_vnd"])
        self.assertEqual(reconcile(rows, "test", 10, 20, video="44")["settled_vnd"], "123")

    def test_reject_ambiguous_inputs(self):
        for row in [line(currency="USD"), line(creator_username="other"), line(sku_id=22),
                    line(fully_refunded="1"), line(actual_commission="NaN"), line(status=4)]:
            with self.assertRaises(ValueError):
                reconcile([row], "test", 10, 20)
        with self.assertRaises(ValueError):
            reconcile([line(update_time=15), line(), line(status=1)], "test", 10, 20)
        with self.assertRaises(ValueError):
            timestamp("2026-01-01T00:00:00")
        self.assertEqual(timestamp("1970-01-01T07:00:10+07:00"), 10)
