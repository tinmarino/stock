"""Unit tests del volcado a CSV (sin red)."""

from csv import reader as csv_reader
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from stock import dashboard


_SNAPS = {
    "AAPL": {"symbol": "AAPL", "last": 110.0, "change": 10.0, "chg_pct": 10.0,
             "open": 101.0, "high": 112.0, "low": 99.0, "prev_close": 100.0,
             "volume": 5000, "pe": 25.0, "time": "12:00:00"},
    "MSF":  {"symbol": "MSF", "time": "12:00:00"},  # snapshot degradado (todo None)
}


class ExportCsvTest(TestCase):

    def _write_and_read(self, snapshots, visible_cols=None):
        # Escribe a un tempfile y devuelve las filas parseadas del CSV.
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.csv"
            rows = dashboard.export_csv(snapshots, str(path), visible_cols=visible_cols)
            with open(path, newline="", encoding="utf-8") as handle:
                data = list(csv_reader(handle))
        return rows, data

    def test_cabecera_por_defecto(self):
        _, data = self._write_and_read(_SNAPS)
        self.assertEqual(data[0], dashboard.DEFAULT_VIS_COLS)

    def test_una_fila_por_snapshot(self):
        rows, data = self._write_and_read(_SNAPS)
        self.assertEqual(rows, 2)
        self.assertEqual(len(data), 3)  # cabecera + 2 filas

    def test_valores_crudos_y_none_en_blanco(self):
        _, data = self._write_and_read(_SNAPS, visible_cols=["symbol", "last", "pe"])
        self.assertEqual(data[0], ["symbol", "last", "pe"])
        self.assertEqual(data[1], ["AAPL", "110.0", "25.0"])
        self.assertEqual(data[2], ["MSF", "", ""])  # campos ausentes -> vacío

    def test_columnas_personalizadas(self):
        _, data = self._write_and_read(_SNAPS, visible_cols=["symbol", "change"])
        self.assertEqual(data[0], ["symbol", "change"])
        self.assertEqual(data[1], ["AAPL", "10.0"])
