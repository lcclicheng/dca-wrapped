"""Unit tests with recorded/mock API responses — no network access."""
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src"))

from dca_wrapped import mathx
from dca_wrapped.client import ApiError
from dca_wrapped.dca import parse_daily_series, price_on, run_dca
from dca_wrapped.report import render_card, render_markdown

D0 = date(2024, 1, 1)  # a Monday


def series_from(prices, start=D0):
    return [(start + timedelta(days=i), float(p)) for i, p in enumerate(prices)]


class FakeCG:
    """Serves a canned daily series; can omit days and fail endpoints."""

    def __init__(self, prices, start=D0, omit=(), fail_price=False,
                 fail_info=False, name="Solana", symbol="sol"):
        self.prices = prices
        self.start = start
        self.omit = set(omit)
        self.fail_price = fail_price
        self.fail_info = fail_info
        self._name, self._symbol = name, symbol

    def coin_market_chart_range(self, coin_id, vs, from_ts, to_ts):
        pts = []
        for i, p in enumerate(self.prices):
            d = self.start + timedelta(days=i)
            if d in self.omit:
                continue
            ms = int((d - date(1970, 1, 1)).days * 86400 * 1000)
            pts.append([ms, p])
        return {"prices": pts}

    def simple_price(self, coin_id, vs):
        if self.fail_price:
            raise ApiError("simple/price", 500, "boom")
        return {coin_id: {vs: float(self.prices[-1])}}

    def coin_info(self, coin_id):
        if self.fail_info:
            raise ApiError("coins", 404, "nope")
        return {"name": self._name, "symbol": self._symbol}


class ScheduleTests(unittest.TestCase):
    def test_weekly_schedule(self):
        dates = mathx.generate_buy_dates(date(2024, 1, 1), date(2024, 1, 29),
                                         "weekly")
        self.assertEqual(dates, [date(2024, 1, d) for d in (1, 8, 15, 22, 29)])

    def test_weekly_stops_at_end(self):
        dates = mathx.generate_buy_dates(date(2024, 1, 1), date(2024, 1, 28),
                                         "weekly")
        self.assertEqual(dates[-1], date(2024, 1, 22))

    def test_monthly_same_day(self):
        dates = mathx.generate_buy_dates(date(2023, 6, 15), date(2023, 10, 15),
                                         "monthly")
        self.assertEqual(dates, [date(2023, m, 15) for m in (6, 7, 8, 9, 10)])

    def test_monthly_clamps_short_months(self):
        # Jan 31 anchor: Feb clamps to 29 in leap-year 2024, then back to 31.
        dates = mathx.generate_buy_dates(date(2024, 1, 31), date(2024, 5, 31),
                                         "monthly")
        self.assertEqual(dates, [date(2024, 1, 31), date(2024, 2, 29),
                                 date(2024, 3, 31), date(2024, 4, 30),
                                 date(2024, 5, 31)])

    def test_empty_when_end_before_start(self):
        self.assertEqual(
            mathx.generate_buy_dates(date(2024, 2, 1), date(2024, 1, 1),
                                     "weekly"), [])


class MathTests(unittest.TestCase):
    def test_accumulate(self):
        buys = [{"date": D0, "price": 100.0, "amount_usd": 100.0, "coins": 1.0},
                {"date": D0, "price": 50.0, "amount_usd": 100.0, "coins": 2.0}]
        agg = mathx.accumulate(buys)
        self.assertEqual(agg["total_invested"], 200.0)
        self.assertEqual(agg["coins"], 3.0)
        self.assertAlmostEqual(agg["avg_cost"], 200.0 / 3.0)

    def test_return_pct(self):
        self.assertAlmostEqual(mathx.return_pct(150.0, 100.0), 50.0)
        self.assertAlmostEqual(mathx.return_pct(50.0, 100.0), -50.0)
        self.assertIsNone(mathx.return_pct(10.0, 0.0))

    def test_lump_sum(self):
        lump = mathx.lump_sum(200.0, 100.0, 150.0)
        self.assertEqual(lump["coins"], 2.0)
        self.assertEqual(lump["value"], 300.0)
        self.assertAlmostEqual(lump["return_pct"], 50.0)

    def test_longest_underwater(self):
        # Price halves on day 2 and stays down: underwater from day 2 on.
        series = series_from([100, 100, 50, 50, 50, 120])
        buys = [{"date": D0, "price": 100.0, "amount_usd": 100.0, "coins": 1.0}]
        uw = mathx.longest_underwater(series, buys)
        self.assertEqual(uw["days"], 3)  # days 3,4,5 (1-indexed) at price 50
        self.assertFalse(uw["currently"])

    def test_never_underwater(self):
        series = series_from([100, 110, 120])
        buys = [{"date": D0, "price": 100.0, "amount_usd": 100.0, "coins": 1.0}]
        self.assertEqual(mathx.longest_underwater(series, buys)["days"], 0)


class SeriesTests(unittest.TestCase):
    def test_parse_keeps_last_point_per_day(self):
        base_ms = int((D0 - date(1970, 1, 1)).days * 86400 * 1000)
        raw = {"prices": [[base_ms, 10.0], [base_ms + 3600_000, 11.0],
                          [base_ms + 86400_000, 12.0]]}
        series = parse_daily_series(raw)
        self.assertEqual(series, [(D0, 11.0),
                                  (D0 + timedelta(days=1), 12.0)])

    def test_price_on_nearest_within_3_days(self):
        m = {D0: 10.0, D0 + timedelta(days=2): 12.0}
        price, actual = price_on(m, D0 + timedelta(days=1))
        self.assertIn(price, (10.0, 12.0))
        self.assertIsNotNone(actual)
        price, actual = price_on(m, D0 + timedelta(days=10))
        self.assertIsNone(price)


class RunTests(unittest.TestCase):
    def test_end_to_end_flat_price(self):
        # Flat $100 for 29 days; weekly $100 buys on Jan 1,8,15,22,29.
        res = run_dca(FakeCG([100.0] * 29), "solana", 100.0, "weekly",
                      date(2024, 1, 1), date(2024, 1, 29), cache_dir=None)
        self.assertEqual(res["n_buys"], 5)
        self.assertEqual(res["total_invested"], 500.0)
        self.assertEqual(res["coins"], 5.0)
        self.assertEqual(res["current_value"], 500.0)
        self.assertAlmostEqual(res["return_pct"], 0.0)
        self.assertEqual(res["winner"], "tie")
        self.assertEqual(res["gaps"], [])

    def test_missing_price_skips_buy_and_counts_gap(self):
        # Remove the whole +/-3d neighbourhood of the Jan 8 buy.
        omit = {date(2024, 1, d) for d in range(5, 12)}
        res = run_dca(FakeCG([100.0] * 29, omit=omit), "solana", 100.0,
                      "weekly", date(2024, 1, 1), date(2024, 1, 29),
                      cache_dir=None)
        self.assertEqual(res["n_skipped"], 1)
        self.assertEqual(res["n_buys"], 4)
        self.assertTrue(any("skipped" in g for g in res["gaps"]))

    def test_nearest_day_shift_is_reported(self):
        # Only the exact Jan 8 price is missing; Jan 7 exists -> shifted buy.
        res = run_dca(FakeCG([100.0] * 29, omit={date(2024, 1, 8)}),
                      "solana", 100.0, "weekly", date(2024, 1, 1),
                      date(2024, 1, 29), cache_dir=None)
        self.assertEqual(res["n_skipped"], 0)
        self.assertEqual(res["n_shifted"], 1)
        self.assertTrue(any("nearest available day" in g for g in res["gaps"]))

    def test_dca_beats_lump_after_early_crash(self):
        # $200 day one, crashes to $50 and stays: DCA buys the dip.
        prices = [200.0] + [50.0] * 28
        res = run_dca(FakeCG(prices), "solana", 100.0, "weekly",
                      date(2024, 1, 1), date(2024, 1, 29), cache_dir=None)
        self.assertEqual(res["winner"], "dca")
        self.assertEqual(res["best_buy"]["price"], 50.0)
        self.assertEqual(res["worst_buy"]["price"], 200.0)

    def test_endpoint_failures_become_gaps_not_crashes(self):
        res = run_dca(FakeCG([100.0] * 29, fail_price=True, fail_info=True),
                      "solana", 100.0, "weekly", date(2024, 1, 1),
                      date(2024, 1, 29), cache_dir=None)
        self.assertEqual(res["current_price"], 100.0)  # fell back to series
        self.assertEqual(res["name"], "solana")        # fell back to coin id
        self.assertEqual(len(res["gaps"]), 2)


class ReportTests(unittest.TestCase):
    def _res(self, name="Solana"):
        return run_dca(FakeCG([100.0, 120.0] * 15, name=name), "solana",
                       100.0, "weekly", date(2024, 1, 1), date(2024, 1, 29),
                       cache_dir=None)

    def test_markdown_has_all_sections(self):
        md = render_markdown(self._res())
        for needle in ("## The numbers", "## DCA vs lump sum",
                       "## Methodology", "## Data gaps", "## Sources",
                       "not financial advice"):
            self.assertIn(needle, md)

    def test_html_escapes_coin_name(self):
        evil = 'Evil<script>alert(1)</script>'
        card = render_card(self._res(name=evil))
        self.assertNotIn("<script>alert(1)</script>", card)
        self.assertIn("&lt;script&gt;", card)

    def test_card_is_self_contained(self):
        card = render_card(self._res())
        self.assertNotIn("http://", card.replace(
            "https://www.coingecko.com/en/api", ""))
        self.assertIn("<svg", card)
        self.assertIn("not financial advice", card)


if __name__ == "__main__":
    unittest.main()
