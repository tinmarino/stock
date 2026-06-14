"""Reporte diario de precios y señales."""

def reporte_diario(precios, senales):
    return {
        "precios": precios,
        "total": len(precios),
    }
