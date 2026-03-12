"""Screen de instrumentos por rango de rendimiento."""

def screen(precios, rango):
    return [p for p in precios if abs(p["var"]) >= rango]
