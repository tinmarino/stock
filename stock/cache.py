"""Caché en memoria para evitar llamadas repetidas a la API."""
_cache = {}

def cotizacion_cacheada(ticker, fn):
    if ticker not in _cache:
        _cache[ticker] = fn(ticker)
    return _cache[ticker]
