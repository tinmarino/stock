"""CLI de Stock."""
import argparse

def main(argv=None):
    p = argparse.ArgumentParser(prog="stock")
    sub = p.add_subparsers(dest="cmd")
    ps = sub.add_parser("screen")
    ps.add_argument("csv")
    ps.add_argument("--rango", type=float, default=5)
    args = p.parse_args(argv)
    print(args.cmd, args.csv, args.rango)

if __name__ == "__main__":
    main()
