"""Unit tests de stock.quotes con yfinance mockeado (sin red)."""

from unittest import TestCase
from unittest.mock import patch, MagicMock

from stock import quotes


def _fake_ticker(fast_info, info=None):
    """ Devuelve un objeto tipo yfinance.Ticker con fast_info/info fijos. """
    ticker = MagicMock()
    ticker.fast_info = fast_info
    ticker.info = info or {}
    return ticker


class SafeFloatTest(TestCase):

    def test_convierte_numeros_y_strings(self):
        self.assertEqual(quotes._safe_float("12.5"), 12.5)
        self.assertEqual(quotes._safe_float(3), 3.0)

    def test_none_y_nan_dan_none(self):
        self.assertIsNone(quotes._safe_float(None))
        self.assertIsNone(quotes._safe_float("abc"))
        self.assertIsNone(quotes._safe_float(float("nan")))


class FetchQuotesTest(TestCase):

    def test_snapshot_completo_y_derivados(self):
        fast = {
            "last_price": 110.0, "previous_close": 100.0, "open": 101.0,
            "day_high": 112.0, "day_low": 99.0, "last_volume": 5000,
        }
        fake = _fake_ticker(fast, {"trailingPE": 25.0})
        with patch.object(quotes, "yfinance") as yf:
            yf.Ticker.return_value = fake
            snaps = quotes.fetch_quotes(["AAPL"])

        snap = snaps["AAPL"]
        self.assertEqual(snap["symbol"], "AAPL")
        self.assertEqual(snap["last"], 110.0)
        self.assertEqual(snap["change"], 10.0)          # 110 - 100
        self.assertAlmostEqual(snap["chg_pct"], 10.0)    # +10%
        self.assertEqual(snap["pe"], 25.0)
        # Todas las claves esperadas están presentes.
        for key in quotes.SNAPSHOT_KEYS:
            self.assertIn(key, snap)

    def test_prev_close_cero_no_divide(self):
        fast = {"last_price": 5.0, "previous_close": 0.0}
        with patch.object(quotes, "yfinance") as yf:
            yf.Ticker.return_value = _fake_ticker(fast)
            snap = quotes.fetch_quotes(["X"])["X"]
        self.assertIsNone(snap["change"])
        self.assertIsNone(snap["chg_pct"])

    def test_ticker_que_revienta_da_fallback(self):
        with patch.object(quotes, "yfinance") as yf:
            yf.Ticker.side_effect = RuntimeError("boom")
            snap = quotes.fetch_quotes(["BAD"])["BAD"]
        self.assertEqual(snap["symbol"], "BAD")
        self.assertIsNone(snap.get("last"))

    def test_info_que_falla_deja_pe_none(self):
        fast = {"last_price": 10.0, "previous_close": 9.0}
        ticker = MagicMock()
        ticker.fast_info = fast
        type(ticker).info = property(lambda self: (_ for _ in ()).throw(RuntimeError("rate limit")))
        with patch.object(quotes, "yfinance") as yf:
            yf.Ticker.return_value = ticker
            snap = quotes.fetch_quotes(["Y"])["Y"]
        self.assertIsNone(snap["pe"])
        self.assertEqual(snap["last"], 10.0)
