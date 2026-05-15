"""Reintentos con backoff exponencial para llamadas de red."""
import time

def con_reintentos(fn, intentos=3, base=0.5):
    for i in range(intentos):
        try:
            return fn()
        except Exception:
            if i == intentos - 1:
                raise
            time.sleep(base * 2 ** i)
