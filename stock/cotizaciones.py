"""Cotizaciones en vivo desde la API de NASDAQ."""
import requests
from stock.config import NASDAQ_API_BASE, TIMEOUT

def cotizacion(ticker):
    url = f"{NASDAQ_API_BASE}/quote/{ticker}/info"
    try:
        r = requests.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()["data"]["primaryData"]["lastSalePrice"]
    except (requests.RequestException, KeyError):
        return None
