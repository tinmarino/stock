"""Estrategia swing: entra al -5% y sale al +5%."""

ENTRADA = -0.05
SALIDA  =  0.05

def senal(variacion):
    if variacion <= ENTRADA:
        return "COMPRA"
    if variacion >= SALIDA:
        return "VENTA"
    return "ESPERA"
