"""Cotizaciones en vivo desde la API de NASDAQ."""
import requests
from stock.config import NASDAQ_API_BASE

def cotizacion(ticker):
    url = f"{NASDAQ_API_BASE}/quote/{ticker}/info"
    r = requests.get(url, timeout=10)
    return r.json()["data"]["primaryData"]["lastSalePrice"]
