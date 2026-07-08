# Stock

Dashboard de **valores en la terminal**, escrito en Python. Las cotizaciones se
obtienen **exclusivamente con [`yfinance`](https://github.com/ranaroussi/yfinance)**
(sin HTTP directo a ningún servidor) y se renderizan con [`rich`](https://github.com/Textualize/rich).

## Instalación

```bash
pip install -r requirements.txt
# opcional: instalar el comando global
ln -s "$PWD/stock.py" ~/.local/bin/stock
```

## Uso

```bash
./stock.py dashboard --run                       # watchlist por defecto
./stock.py dashboard --run --ticker AAPL,MSFT    # símbolos propios
./stock.py dashboard --run --once                # una sola impresión
./stock.py dashboard --run --refresh 5           # refresca cada 5 s
```

Para la Bolsa de Santiago usar el sufijo yfinance `.SN`, por ejemplo
`--ticker SQM-B.SN,FALABELLA.SN`.

## Subcomandos

- `dashboard` — muestra el watchlist en vivo (estilo investing.com).
- `test` — corre la suite de tests (`--unit`, `--integration`, `--all`).

## Tests

```bash
./stock.py test --all      # unit + integration
./stock.py test --unit     # rápido, yfinance mockeado, sin red
```

Los unit tests **mockean `yfinance`**, por lo que corren sin red ni credenciales.
