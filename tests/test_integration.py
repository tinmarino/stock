"""Integration tests — golpean la API real de yfinance (requieren red).

Se saltan automáticamente si no hay conectividad, para no romper CI offline.
"""

from unittest import TestCase, skipUnless

from stock.quotes import fetch_quotes, SNAPSHOT_KEYS


def _has_network():
    """ Devuelve True si hay salida a internet (probe a la red de yfinance). """
    from socket import create_connection
    try:
        create_connection(("query1.finance.yahoo.com", 443), timeout=5).close()
        return True
    except OSError:
        return False


class YFinanceIntegrationTest(TestCase):

    @skipUnless(_has_network(), "sin red: se salta la integración con yfinance")
    def test_fetch_real_aapl(self):
        snaps = fetch_quotes(["AAPL"])
        self.assertIn("AAPL", snaps)
        for key in SNAPSHOT_KEYS:
            self.assertIn(key, snaps["AAPL"])
        # El último precio debería existir y ser positivo en un símbolo líquido.
        self.assertIsNotNone(snaps["AAPL"]["last"])
        self.assertGreater(snaps["AAPL"]["last"], 0)
