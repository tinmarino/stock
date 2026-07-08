#!/usr/bin/env python3

"""Stock: live terminal dashboard (yfinance + rich).

Muestra un dashboard de valores en la terminal usando exclusivamente
``yfinance`` para las cotizaciones y ``rich`` para el render. No hay HTTP
directo a servidores ni base de datos: todo pasa por yfinance.

Uso rápido:
  ./stock.py dashboard --run
  ./stock.py dashboard --run --ticker AAPL,MSFT,GOOG
  ./stock.py dashboard --run --once
  ./stock.py test --all
"""

# -- pylint: disable=invalid-name  # Global with ugly UPPER_CASE naming style

# The function of this file is to parse arguments
from argparse import ArgumentParser, RawTextHelpFormatter, _HelpAction, _SubParsersAction
from collections import OrderedDict
from pathlib import Path
from re import MULTILINE, sub as re_sub
from sys import argv as sys_argv
from textwrap import dedent

from argcomplete import autocomplete

from stock.dashboard import show_watchlist, export_csv, MY_TICKERS, _COLUMNS as _DASH_COLUMNS
from stock.quotes import fetch_quotes
from stock.watchlist import load_watchlist


# ── Colours ────────────────────────────────────────────────────────────────────
_RED    = "\033[91m"
_GREEN  = "\033[92m"
_BOLD   = "\033[1m"
_PURPLE = "\033[95m"
_YELLOW = "\033[33m"
_BLUE   = "\033[34m"
_RESET  = "\033[0m"


def red(text):
    """ Wrap *text* in red ANSI escape codes. """
    return f"{_RED}{text}{_RESET}"


def green(text):
    """ Wrap *text* in green ANSI escape codes. """
    return f"{_GREEN}{text}{_RESET}"


def bold(text):
    """ Wrap *text* in bold ANSI escape codes. """
    return f"{_BOLD}{text}{_RESET}"


def bpurple(text):
    """ Wrap *text* in bold+purple ANSI escape codes. """
    return f"{_BOLD}{_PURPLE}{text}{_RESET}"


def info(msg: str) -> None:
    """ Print *msg* on stdout — small indirection used throughout the CLI. """
    print(msg)


# ── Subcommand descriptions ───────────────────────────────────────────────────

# 1/ Dashboard
d_dashboard = OrderedDict()
d_dashboard['run'] = 'Show live watchlist in terminal (investing.com style)'

# 2/ Test
d_test = OrderedDict()
d_test['unit']        = 'Run unit tests (fast, mocked yfinance — no network)'
d_test['integration'] = 'Run integration tests (hits the real yfinance API)'
d_test['all']         = 'Run unit + integration tests'

# +/ Register all
d_all = OrderedDict()
d_all['dashboard'] = (d_dashboard, 'Live terminal watchlist (yfinance + rich)')
d_all['test']      = (d_test,      'Run the test suite (unittest)')


# ── Global defaults ────────────────────────────────────────────────────────────
arg_default_verbose = 0


# ── Main entry point ──────────────────────────────────────────────────────────

def stock_run():
    """Main CLI dispatcher."""
    from logging import getLogger as _get_logger, basicConfig, DEBUG, INFO, WARNING

    parser, args = parse_argument()
    cmd = args.command

    # Configure logging  (-v → INFO, -vv → DEBUG). Root stays WARNING so
    # third-party libs (yfinance, urllib3…) stay quiet; only 'stock' is elevated.
    if args.verbose >= 2:
        stock_level = DEBUG
    elif args.verbose >= 1:
        stock_level = INFO
    else:
        stock_level = WARNING
    basicConfig(level=WARNING, format="%(levelname)s: %(message)s")
    _get_logger("stock").setLevel(stock_level)

    info(f"{green('Stock')} CLI: running command {bpurple(cmd)}")

    # ── dashboard ───────────────────────────────────────────────────────────────
    if cmd == 'dashboard':
        if not args.run and not args.csv:
            msg = dedent(f"""
                {red('Error')}: debes indicar al menos una acción con el comando {bpurple(cmd)}
                {green('Ejemplo')}: ./stock.py {bpurple(cmd)} --{green(next(iter(d_dashboard)))}
            """)
            info(msg)
            parser.parse_args([cmd, '--help'])
            return

        # --tf (watchlist file) tiene precedencia sobre --ticker.
        if args.tf:
            try:
                tickers = load_watchlist(args.tf)
            except FileNotFoundError as exc:
                info(red(f"Error: {exc}"))
                return
        elif args.ticker:
            tickers = [t.strip().upper() for t in args.ticker.split(",") if t.strip()]
        else:
            tickers = None

        valid_keys = {c["key"] for c in _DASH_COLUMNS}
        vis_cols: "list[str] | None" = None
        if args.columns:
            parsed = [k.strip() for k in args.columns.split(",") if k.strip()]
            unknown = [k for k in parsed if k not in valid_keys]
            if unknown:
                info(red(f"Error: unknown column(s): {', '.join(unknown)}"))
                info(f"  Valid: {', '.join(c['key'] for c in _DASH_COLUMNS)}")
                return
            vis_cols = parsed

        if args.csv:
            snapshots = fetch_quotes(tickers or list(MY_TICKERS))
            rows = export_csv(snapshots, args.csv, visible_cols=vis_cols)
            info(green(f"CSV escrito: {args.csv} ({rows} filas)"))
            return

        show_watchlist(
            tickers=tickers,
            fetch_interval=args.refresh,
            visible_cols=vis_cols,
            once=args.once,
        )
        return

    # ── test ───────────────────────────────────────────────────────────────────
    if cmd == 'test':
        from sys import exit as sys_exit
        from unittest import TestLoader, TestSuite, TextTestRunner

        loader = TestLoader()

        # Resolve the tests directory relative to this file so the command works
        # from any working directory (e.g. via the symlinked `stock` launcher).
        tests_dir = Path(__file__).resolve().parent.parent / 'tests'

        if args.unit:
            # Auto-discover every tests/test_*.py file except the integration ones.
            suite = TestSuite()
            for path in sorted(tests_dir.glob('test_*.py')):
                if path.stem.startswith('test_integration'):
                    continue
                suite.addTests(loader.loadTestsFromName(f"tests.{path.stem}"))
        elif args.integration:
            suite = loader.discover(str(tests_dir), pattern='test_integration.py')
        elif args.all:
            suite = loader.discover(str(tests_dir), pattern='test_*.py')
        else:
            msg = dedent(f"""
                {red('Error')}: debes indicar al menos una acción con el comando {bpurple(cmd)}
                {green('Ejemplo')}: ./stock.py {bpurple(cmd)} --{green(next(iter(d_test)))}
            """)
            info(msg)
            parser.parse_args([cmd, '--help'])
            return

        runner = TextTestRunner(verbosity=2)
        test_result = runner.run(suite)
        sys_exit(0 if test_result.wasSuccessful() else 1)

    info("Stock CLI: ejecución finalizada")


# ── Argument parser ────────────────────────────────────────────────────────────

def parse_argument():
    """Internal: build parser, parse argv, return (parser, namespace)."""
    common_args = add_global(ArgumentParser(add_help=False))

    parser = ArgumentParser(
        prog="stock",
        description=__doc__,
        formatter_class=ColorHelpFormatter,
    )
    add_global(parser, "_main")
    parser.add_argument(
        '-hh', '--help-full',
        action=_FullHelpAction,
        help="Imprime ayuda completa de todos los subcomandos",
    )

    subparser = parser.add_subparsers(dest='command', help='Comando a ejecutar')

    # ── dashboard ─────────────────────────────────────────────────────────────
    sp_dash = subparser.add_parser('dashboard',
        help=d_all['dashboard'][1], parents=[common_args],
        formatter_class=ColorHelpFormatter)
    sp_dash.add_argument('--run', action='store_true', default=False,
                         help=d_dashboard['run'])
    sp_dash.add_argument('--ticker', default='', metavar='TICKER[,TICKER,…]',
                         help=f"Símbolos separados por coma (default: {','.join(MY_TICKERS[:3])}…)")
    sp_dash.add_argument('--tf', default='', metavar='NAME',
                         help="Carga tickers desde watchlist/<NAME>.txt (precede a --ticker)")
    sp_dash.add_argument('--refresh', type=int, default=10, metavar='SECONDS',
                         help="Intervalo de refresco intradía en segundos (default: 10)")
    sp_dash.add_argument('--once', action='store_true', default=False,
                         help="Imprime el dashboard una sola vez y termina (no refresca)")
    sp_dash.add_argument('--csv', default='', metavar='FILE',
                         help="Vuelca un snapshot por ticker a FILE (CSV) y termina")
    sp_dash.add_argument('--columns', default='', metavar='COL,…',
                         help=(
                             "Claves de columna a mostrar, separadas por coma. "
                             "Disponibles: " + ",".join(c["key"] for c in _DASH_COLUMNS)
                         ))

    # ── test ───────────────────────────────────────────────────────────────────
    sp_t = subparser.add_parser('test',
        help=d_all['test'][1], parents=[common_args],
        formatter_class=ColorHelpFormatter)
    sp_t.add_argument('--unit',        action='store_true', default=False,
                      help=d_test['unit'])
    sp_t.add_argument('--integration', action='store_true', default=False,
                      help=d_test['integration'])
    sp_t.add_argument('--all',         action='store_true', default=False,
                      help=d_test['all'])

    # Fill the parser with the subparsers
    autocomplete(parser)

    # Clause: Leave now if no argument
    if not sys_argv[1:]:
        return parser, parser.parse_args(['--help'])

    args = parser.parse_args()

    if not args.command:
        return parser, parser.parse_args(['--help'])

    gather_prefix(args, dest_suffix="_main")

    return parser, args


def gather_prefix(args, dest_suffix=""):
    """Copy _main-suffixed flags to unsuffixed if still at default."""
    if arg_default_verbose == args.verbose:
        args.verbose = getattr(args, f"verbose{dest_suffix}", arg_default_verbose)
    return args


def add_global(parser, dest_suffix=""):
    """Append global / shared flags to a (sub)parser."""
    parser.add_argument(
        "-v", "--verbose",
        dest=f"verbose{dest_suffix}",
        action='count', default=arg_default_verbose,
        help="Nivel de detalle, ej: -vvv",
    )
    return parser


class ColorHelpFormatter(RawTextHelpFormatter):
    """ Colorize argparse help output with default terminal ANSI colors.
    Yellow -> 'usage:'; Blue -> section headings; Purple -> option/subcommand names.
    The parser description is wrapped in a colored box. """

    def _format_text(self, text):
        # Wrap only the first line of the description (the title) in a yellow box
        # so long usage examples on subsequent lines are not padded/wrapped to
        # the title width.
        if not text or not text.strip():
            return super()._format_text(text)
        lines = text.rstrip('\n').split('\n')
        title = lines[0]
        rest  = lines[1:]
        indent = ' ' * self._current_indent
        title_width = max(1, len(title))
        barr = '═' * (title_width + 2)
        top      = f"{indent}{_YELLOW}╔{barr}╗{_RESET}"
        bottom   = f"{indent}{_YELLOW}╚{barr}╝{_RESET}"
        title_ln = (
            f"{indent}{_YELLOW}║{_RESET} "
            f"{bpurple(title.ljust(title_width))}"
            f" {_YELLOW}║{_RESET}"
        )
        body_lines = [
            f"{indent}{_BLUE}{line}{_RESET}" if line else ""
            for line in rest
        ]
        return '\n'.join([top, title_ln, bottom, *body_lines]) + '\n\n'

    def format_help(self):
        text = super().format_help()

        # 'usage:' keyword -> yellow
        text = re_sub(r'^(usage:)', f'{_YELLOW}\\1{_RESET}', text, flags=MULTILINE)

        # Program name 'stock' -> green (appears in usage lines)
        text = re_sub(r'\bstock\b', f'{_GREEN}stock{_RESET}', text)

        # Section headings (e.g., 'positional arguments:', 'options:') -> blue
        text = re_sub(r'^([A-Za-z][A-Za-z ]*?):\s*$', f'{_BLUE}\\1:{_RESET}',
                      text, flags=MULTILINE)

        # Choice metavars ({a,b,c,...}) -> yellow (apply BEFORE option flag rule)
        text = re_sub(r'(\{[\w-]+(?:,[\w-]+)+\})', f'{_YELLOW}\\1{_RESET}', text)

        # Option flags (-h, --help, --foo-bar) anywhere -> purple
        text = re_sub(r'(?<![A-Za-z0-9_])(-{1,2}[A-Za-z][\w-]*)',
                      f'{_PURPLE}\\1{_RESET}', text)

        # Subcommand choice names (indented 4 spaces + word + 2+ spaces) -> purple
        text = re_sub(
            r'^(    )([A-Za-z][\w-]*)(\s{2,})',
            lambda match: f"{match.group(1)}{_PURPLE}{match.group(2)}{_RESET}{match.group(3)}",
            text,
            flags=MULTILINE,
        )

        return text


class _FullHelpAction(_HelpAction):
    """Print monolithic help for every subparser at once.
    Ref: https://stackoverflow.com/a/24122778/2544873
    """

    def __call__(self, parser, namespace, values, option_string=None):
        _ = namespace, values, option_string

        title = "# Stock CLI"
        dash  = "=" * len(title)
        print(f"\n{_BOLD}{_PURPLE}{title}\n{dash}{_RESET}\n")
        parser.print_help()

        subparsers_actions = [
            a for a in parser._actions if isinstance(a, _SubParsersAction)
        ]
        for subparsers_action in subparsers_actions:
            for choice, subparser in subparsers_action.choices.items():
                title = f"# Subparser: {choice}"
                dash  = "=" * len(title)
                print(f"\n{_BOLD}{_PURPLE}{title}\n{dash}{_RESET}\n")
                print(subparser.format_help())
