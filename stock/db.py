"""Persistencia de precios en MySQL."""

def guardar_precio(cur, precio):
    cur.execute(
        "INSERT INTO precios (ticker, fecha, cierre) VALUES (%s, %s, %s)",
        (precio.ticker, precio.fecha, precio.cierre),
    )

def historial(cur, ticker, desde):
    cur.execute(
        "SELECT fecha, cierre FROM precios WHERE ticker=%s AND fecha>=%s ORDER BY fecha",
        (ticker, desde),
    )
    return cur.fetchall()
