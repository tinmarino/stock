"""Dashboard en consola."""

def render(filas):
    for f in filas:
        print(f"{f['ticker']:12} {f['cierre']:>12,.0f}")
