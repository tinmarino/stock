"""Reporte diario de precios y señales."""

def reporte_diario(precios, senales):
    return {
        "precios": precios,
        "total": len(precios),
    }


def exportar_json(reporte, ruta):
    import json
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(reporte, fh, ensure_ascii=False, indent=2)
