"""Configuración y lectura de variables de entorno."""
import os

def env(clave, defecto=""):
    return os.environ.get(clave, defecto)

RANGO_DEFECTO   = float(env("STOCK_RANGO", "5"))
NASDAQ_API_BASE = env("STOCK_NASDAQ_API", "https://api.nasdaq.com/api")
TIMEOUT         = int(env("STOCK_TIMEOUT", "10"))
