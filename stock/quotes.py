"""Cotizaciones vía yfinance — sin HTTP directo a ningún servidor.

Este módulo es la única puerta de datos del dashboard: toma una lista de
símbolos y devuelve un *snapshot* por ticker usando exclusivamente la librería
``yfinance``. ``yfinance`` se importa a nivel de módulo para que los unit tests
puedan parchear ``stock.quotes.yfinance`` sin golpear la red.
"""

from datetime import datetime
from logging import getLogger

import yfinance

log = getLogger("stock.quotes")


# Claves que produce cada snapshot. El dashboard mapea estas claves a columnas.
SNAPSHOT_KEYS = (
    "symbol", "last", "prev_close", "open", "high", "low",
    "change", "chg_pct", "volume", "pe", "close_series", "spark", "time",
)


# Bloques Unicode de menor a mayor altura para el sparkline.
_SPARK_BLOCKS = "▁▂▃▄▅▆▇█"


def sparkline(values):
    """ Renderiza *values* (lista de floats) como sparkline Unicode.

    Devuelve string vacío si hay menos de dos valores (no hay nada que
    graficar). Cada valor se mapea a uno de los ocho bloques según su posición
    relativa entre el mínimo y el máximo; si todos son iguales usa el bloque
    más bajo para evitar dividir por cero.
    """
    if not values or len(values) < 2:
        return ""
    lo = min(values)
    hi = max(values)
    span = hi - lo
    if span == 0:
        return _SPARK_BLOCKS[0] * len(values)
    last = len(_SPARK_BLOCKS) - 1
    return "".join(_SPARK_BLOCKS[int((v - lo) / span * last)] for v in values)


def _close_series_from_ticker(ticker):
    """ Extrae la serie intradía de cierres (5m del último día) como floats.

    Lee ``ticker.history(period="1d", interval="5m")`` y devuelve la columna
    ``Close`` como lista de floats. Ante cualquier fallo (red, sin datos,
    formato inesperado) devuelve lista vacía; el sparkline es opcional.
    """
    try:
        history = ticker.history(period="1d", interval="5m")
        closes = history["Close"].dropna().tolist()
        return [float(v) for v in closes]
    except Exception as exc:  # pylint: disable=broad-except
        log.debug("history() falló: %s", exc)
        return []


def _safe_float(value):
    """ Devuelve *value* como float, o None si no es convertible.

    yfinance a veces entrega None, NaN o strings; normalizamos todo a float o
    None para que el render no tenga que preocuparse por el tipo.
    """
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    # NaN != NaN — así descartamos los NaN que llegan de pandas.
    if result != result:
        return None
    return result


def _snapshot_from_ticker(symbol, ticker):
    """ Construye un snapshot a partir de un objeto ``yfinance.Ticker``.

    Lee ``fast_info`` (rápido, sin red extra en la mayoría de casos) para los
    precios y ``info`` sólo para el P/E, que no está en fast_info. Cualquier
    campo ausente queda en None; nunca lanzamos por un campo faltante.
    """
    fast = getattr(ticker, "fast_info", {}) or {}

    def fget(*names):
        # fast_info expone tanto acceso tipo dict como atributos según versión;
        # probamos ambas por robustez frente a versiones de yfinance.
        for name in names:
            if isinstance(fast, dict) and name in fast:
                return fast[name]
            if hasattr(fast, name):
                return getattr(fast, name)
        return None

    last       = _safe_float(fget("last_price", "lastPrice"))
    prev_close = _safe_float(fget("previous_close", "previousClose"))
    open_      = _safe_float(fget("open"))
    high       = _safe_float(fget("day_high", "dayHigh"))
    low        = _safe_float(fget("day_low", "dayLow"))
    volume     = _safe_float(fget("last_volume", "lastVolume"))

    change = chg_pct = None
    if last is not None and prev_close not in (None, 0):
        change  = last - prev_close
        chg_pct = (change / prev_close) * 100.0

    pe = None
    try:
        pe = _safe_float((ticker.info or {}).get("trailingPE"))
    except Exception as exc:  # pylint: disable=broad-except
        # .info puede fallar (rate-limit, símbolo raro); el P/E es opcional.
        log.debug("info() falló para %s: %s", symbol, exc)

    close_series = _close_series_from_ticker(ticker)

    return {
        "symbol":       symbol,
        "last":         last,
        "prev_close":   prev_close,
        "open":         open_,
        "high":         high,
        "low":          low,
        "change":       change,
        "chg_pct":      chg_pct,
        "volume":       volume,
        "pe":           pe,
        "close_series": close_series,
        "spark":        sparkline(close_series),
        "time":         datetime.now().strftime("%H:%M:%S"),
    }


def fetch_quotes(tickers):
    """ Devuelve ``{symbol: snapshot}`` para cada símbolo en *tickers*.

    Un símbolo que falle por completo queda con un snapshot de sólo el símbolo
    (todos los demás campos None) para que el dashboard pueda mostrar la fila
    igual en vez de reventar toda la tabla.
    """
    snapshots = {}
    for symbol in tickers:
        try:
            ticker = yfinance.Ticker(symbol)
            snapshots[symbol] = _snapshot_from_ticker(symbol, ticker)
        except Exception as exc:  # pylint: disable=broad-except
            log.warning("No se pudo cotizar %s: %s", symbol, exc)
            snapshots[symbol] = {"symbol": symbol, "time": datetime.now().strftime("%H:%M:%S")}
    return snapshots
# flag-03-pickaxe
