"""Unit tests de la carga de watchlists (sin red, con tmp dir)."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from stock.watchlist import load_watchlist


class LoadWatchlistTest(TestCase):

    def test_parsea_comentarios_blancos_y_mayusculas(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "tech.txt").write_text(
                "# comentario\n"
                "\n"
                "aapl\n"
                "  msft  \n"
                "goog  # inline\n"
                "   \n",
                encoding="utf-8",
            )
            tickers = load_watchlist("tech", base_dir=tmp)
        self.assertEqual(tickers, ["AAPL", "MSFT", "GOOG"])

    def test_fichero_ausente_lanza_filenotfound(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                load_watchlist("nope", base_dir=tmp)
