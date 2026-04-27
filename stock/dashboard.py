"""Dashboard en consola, con colores."""

VERDE = "\033[32m"; ROJO = "\033[31m"; FIN = "\033[0m"

def _color(var):
    return VERDE if var >= 0 else ROJO

def render(filas):
    for f in filas:
        c = _color(f.get("var", 0))
        print(f"{c}{f['ticker']:12} {f['cierre']:>12,.0f}{FIN}")
