"""Carga de watchlists desde ficheros ``watchlist/<name>.txt``.

Un watchlist es un fichero de texto con un ticker por línea. Se ignoran las
líneas en blanco y los comentarios (``#``), y los símbolos se normalizan a
mayúsculas. Sin red ni base de datos: sólo lectura de fichero local.
"""

from pathlib import Path


def _default_dir():
    """ Return the repo watchlist directory (``<package parent>/watchlist``). """
    return Path(__file__).resolve().parent.parent / "watchlist"


def load_watchlist(name, base_dir=None):
    """Read ``<base_dir or repo watchlist dir>/<name>.txt`` and return tickers.

    One ticker per line; blank lines and ``#`` comments are ignored and each
    symbol is uppercased. Raises ``FileNotFoundError`` if the file is missing.
    """
    base = Path(base_dir) if base_dir is not None else _default_dir()
    path = base / f"{name}.txt"

    if not path.is_file():
        raise FileNotFoundError(f"Watchlist no encontrada: {path}")

    tickers = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        # Strip inline comments and surrounding whitespace, skip empties.
        line = raw.split("#", 1)[0].strip()
        if line:
            tickers.append(line.upper())

    return tickers
