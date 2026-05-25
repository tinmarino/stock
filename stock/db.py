"""Persistencia de precios en MySQL."""

def guardar_precio(cur, precio):
    cur.execute(
        "INSERT INTO precios (ticker, fecha, cierre) VALUES (%s, %s, %s)",
        (precio.ticker, precio.fecha, precio.cierre),
    )
