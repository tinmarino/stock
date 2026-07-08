"""Unit tests del render del dashboard (sin red)."""

from unittest import TestCase
from unittest.mock import patch

from stock import dashboard


_SNAPS = {
    "AAPL": {"symbol": "AAPL", "last": 110.0, "change": 10.0, "chg_pct": 10.0,
             "open": 101.0, "high": 112.0, "low": 99.0, "prev_close": 100.0,
             "volume": 5000, "pe": 25.0, "time": "12:00:00"},
    "MSF":  {"symbol": "MSF", "time": "12:00:00"},  # snapshot degradado (todo None)
}


class FormatCellTest(TestCase):

    def test_none_da_guion(self):
        self.assertEqual(dashboard._format_cell("price", None), "-")

    def test_formatos_por_tipo(self):
        self.assertEqual(dashboard._format_cell("price", 1234.5), "1,234.50")
        self.assertEqual(dashboard._format_cell("pct", 3.5), "+3.50%")
        self.assertEqual(dashboard._format_cell("pct", -2.0), "-2.00%")
        self.assertEqual(dashboard._format_cell("int", 5000), "5,000")
        self.assertEqual(dashboard._format_cell("text", "AAPL"), "AAPL")


class ColorizeBySignTest(TestCase):

    def test_positivo_es_verde(self):
        self.assertIn("green", dashboard._colorize_by_sign("+1.23%", 1.23))
        self.assertIn("green", dashboard._colorize_by_sign("10.00", 10.0))

    def test_negativo_es_rojo(self):
        self.assertIn("red", dashboard._colorize_by_sign("-2.00%", -2.0))

    def test_cero_o_none_es_atenuado(self):
        self.assertIn("dim", dashboard._colorize_by_sign("0.00", 0))
        self.assertIn("dim", dashboard._colorize_by_sign("-", None))


class BuildTableTest(TestCase):

    def test_columnas_por_defecto(self):
        table = dashboard.build_table(_SNAPS)
        labels = [c.header for c in table.columns]
        self.assertIn("Symbol", labels)
        self.assertIn("Chg%", labels)
        self.assertIn("Spark", labels)
        self.assertNotIn("Prev Close", labels)  # no visible por defecto
        self.assertEqual(len(table.columns), len(dashboard.DEFAULT_VIS_COLS))

    def test_una_fila_por_snapshot(self):
        table = dashboard.build_table(_SNAPS)
        self.assertEqual(table.row_count, 2)

    def test_columnas_visibles_personalizadas(self):
        table = dashboard.build_table(_SNAPS, visible_cols=["symbol", "last"])
        labels = [c.header for c in table.columns]
        self.assertEqual(labels, ["Symbol", "Last"])


class ShowWatchlistTest(TestCase):

    def test_once_imprime_y_retorna(self):
        with patch.object(dashboard, "fetch_quotes", return_value=_SNAPS) as fq:
            dashboard.show_watchlist(tickers=["AAPL", "MSF"], once=True)
        fq.assert_called_once_with(["AAPL", "MSF"])

    def test_once_usa_my_tickers_por_defecto(self):
        with patch.object(dashboard, "fetch_quotes", return_value=_SNAPS) as fq:
            dashboard.show_watchlist(once=True)
        fq.assert_called_once_with(dashboard.MY_TICKERS)
