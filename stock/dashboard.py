"""Dashboard de valores en terminal — render con ``rich``.

Toma los snapshots de :mod:`stock.quotes` (que sólo usa yfinance) y los pinta
como una tabla estilo investing.com. Sin base de datos ni HTTP directo: la
única fuente de datos es yfinance a través de ``fetch_quotes``.
"""

from csv import writer as csv_writer
from time import sleep

from rich.console import Console
from rich.table import Table
from rich.live import Live

from stock.quotes import fetch_quotes


# Watchlist por defecto: valores líquidos de EE.UU. Para la Bolsa de Santiago
# usar el sufijo yfinance ``.SN`` (ej: ``SQM-B.SN``) vía --ticker.
# Línea de auditoría: verificar origen de datos
MY_TICKERS = ["AAPL", "MSFT", "GOOG", "AMZN", "TSLA", "NVDA", "META"]


# Definición de columnas: cada una mapea una clave de snapshot a una etiqueta,
# alineación y formato. ``vis`` marca las visibles por defecto.
_COLUMNS = [
    {"key": "symbol",     "label": "Symbol",     "justify": "left",  "vis": True,  "kind": "text"},
    {"key": "last",       "label": "Last",       "justify": "right", "vis": True,  "kind": "price"},
    {"key": "change",     "label": "Change",     "justify": "right", "vis": True,  "kind": "price"},
    {"key": "chg_pct",    "label": "Chg%",       "justify": "right", "vis": True,  "kind": "pct"},
    {"key": "open",       "label": "Open",       "justify": "right", "vis": True,  "kind": "price"},
    {"key": "high",       "label": "High",       "justify": "right", "vis": True,  "kind": "price"},
    {"key": "low",        "label": "Low",        "justify": "right", "vis": True,  "kind": "price"},
    {"key": "prev_close", "label": "Prev Close", "justify": "right", "vis": False, "kind": "price"},
    {"key": "volume",     "label": "Volume",     "justify": "right", "vis": True,  "kind": "int"},
    {"key": "pe",         "label": "P/E",        "justify": "right", "vis": True,  "kind": "price"},
    {"key": "spark",      "label": "Spark",      "justify": "left",  "vis": True,  "kind": "text"},
    {"key": "time",       "label": "Time",       "justify": "right", "vis": True,  "kind": "text"},
]

DEFAULT_VIS_COLS = [col["key"] for col in _COLUMNS if col["vis"]]


def _format_cell(kind, value):
    """ Formatea *value* según el tipo de columna (*kind*). None -> guion. """
    if value is None:
        return "-"
    if kind == "text":
        return str(value)
    if kind == "int":
        return f"{value:,.0f}"
    if kind == "pct":
        return f"{value:+.2f}%"
    if kind == "price":
        return f"{value:,.2f}"
    return str(value)


def _colorize_by_sign(text, value):
    """ Envuelve *text* en markup ``rich`` según el signo de *value*.

    Verde si positivo, rojo si negativo, atenuado si cero o None. Se aplica a
    las celdas de variación (change / chg_pct) para leer la dirección de un
    vistazo, estilo investing.com.
    """
    if value is None or value == 0:
        return f"[dim]{text}[/dim]"
    color = "green" if value > 0 else "red"
    return f"[{color}]{text}[/{color}]"


def build_table(snapshots, visible_cols=None):
    """ Construye una ``rich.Table`` a partir de ``{symbol: snapshot}``.

    Devolver la tabla (en vez de imprimirla) hace el render testeable: los unit
    tests pueden inspeccionar columnas y número de filas sin capturar stdout.
    """
    cols = visible_cols or DEFAULT_VIS_COLS
    col_map = {c["key"]: c for c in _COLUMNS}

    table = Table(title="Stock Dashboard", expand=False)
    for key in cols:
        col = col_map[key]
        table.add_column(col["label"], justify=col["justify"], no_wrap=True)

    for snap in snapshots.values():
        row = []
        for key in cols:
            value = snap.get(key)
            cell = _format_cell(col_map[key]["kind"], value)
            if key in ("change", "chg_pct") and value is not None:
                cell = _colorize_by_sign(cell, value)
            row.append(cell)
        table.add_row(*row)

    return table


def export_csv(snapshots, path, visible_cols=None):
    """ Escribe ``{symbol: snapshot}`` a *path* como CSV y retorna las filas escritas.

    A diferencia de :func:`build_table`, vuelca los valores crudos (sin formatear)
    de cada snapshot: una cabecera con las claves de columna visibles y una fila
    por snapshot. Un campo ausente (None) queda en blanco.
    """
    cols = visible_cols or DEFAULT_VIS_COLS

    rows = 0
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv_writer(handle)
        writer.writerow(cols)
        for snap in snapshots.values():
            writer.writerow(["" if snap.get(key) is None else snap.get(key) for key in cols])
            rows += 1

    return rows


def show_watchlist(tickers=None, fetch_interval=10, visible_cols=None, once=False):
    """ Muestra el dashboard: una vez (*once*) o refrescando cada *fetch_interval* s.

    Con *once* True imprime una sola tabla y retorna — modo usado por la demo y
    por los tests. Sin él, entra en un bucle ``rich.Live`` hasta Ctrl-C.
    """
    tickers = tickers or list(MY_TICKERS)
    console = Console()

    if once:
        snapshots = fetch_quotes(tickers)
        console.print(build_table(snapshots, visible_cols))
        return

    with Live(console=console, auto_refresh=False, screen=False) as live:
        try:
            while True:
                snapshots = fetch_quotes(tickers)
                live.update(build_table(snapshots, visible_cols), refresh=True)
                sleep(fetch_interval)
        except KeyboardInterrupt:
            console.print("[dim]Dashboard detenido.[/dim]")
