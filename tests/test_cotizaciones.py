from stock.cache import cotizacion_cacheada

def test_cache_llama_una_vez():
    llamadas = []
    fn = lambda t: llamadas.append(t) or 100
    cotizacion_cacheada("SQM-B", fn)
    cotizacion_cacheada("SQM-B", fn)
    assert len(llamadas) == 1
