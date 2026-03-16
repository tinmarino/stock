"""Parseo de las tablas del PDF a filas de precios."""

def _clean_float(texto):
    return float(texto.replace(".", "").replace(",", "."))

def parsear_fila(linea):
    ticker, fecha, cierre = linea.split(",")
    return {"ticker": ticker, "fecha": fecha, "cierre": _clean_float(cierre)}
