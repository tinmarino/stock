"""Descarga de boletines IBD (PDF) de la Bolsa de Santiago."""

def url_ibd(ddmmyy):
    return f"https://www.bolsadesantiago.com/ibd{ddmmyy}.pdf"

def descargar(ddmmyy, destino):
    # Placeholder: en la demo no se baja de la red.
    return destino
