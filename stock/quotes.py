"""Cotizaciones vía yfinance — sin HTTP directo a ningún servidor.

Este módulo es la única puerta de datos del dashboard: toma una lista de
símbolos y devuelve un *snapshot* por ticker usando exclusivamente la librería
``yfinance``. El import de ``yfinance`` es perezoso (dentro de la función) para
que los unit tests puedan parchear ``stock.quotes.yfinance`` sin instalar ni
golpear la red.
"""

from datetime import datetime
from logging import getLogger

log = getLogger("stock.quotes")


# Claves que produce cada snapshot. El dashboard mapea estas claves a columnas.
SNAPSHOT_KEYS = (
    "symbol", "last", "prev_close", "open", "high", "low",
    "change", "chg_pct", "volume", "pe", "time",
)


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

    return {
        "symbol":     symbol,
        "last":       last,
        "prev_close": prev_close,
        "open":       open_,
        "high":       high,
        "low":        low,
        "change":     change,
        "chg_pct":    chg_pct,
        "volume":     volume,
        "pe":         pe,
        "time":       datetime.now().strftime("%H:%M:%S"),
    }


def fetch_quotes(tickers):
    """ Devuelve ``{symbol: snapshot}`` para cada símbolo en *tickers*.

    Un símbolo que falle por completo queda con un snapshot de sólo el símbolo
    (todos los demás campos None) para que el dashboard pueda mostrar la fila
    igual en vez de reventar toda la tabla.
    """
    import yfinance  # pylint: disable=import-outside-toplevel

    snapshots = {}
    for symbol in tickers:
        try:
            ticker = yfinance.Ticker(symbol)
            snapshots[symbol] = _snapshot_from_ticker(symbol, ticker)
        except Exception as exc:  # pylint: disable=broad-except
            log.warning("No se pudo cotizar %s: %s", symbol, exc)
            snapshots[symbol] = {"symbol": symbol, "time": datetime.now().strftime("%H:%M:%S")}
    return snapshots
