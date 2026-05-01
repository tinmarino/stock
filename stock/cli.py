"""CLI de Stock."""
import argparse

def main(argv=None):
    p = argparse.ArgumentParser(prog="stock")
    p.add_argument("csv")
    p.add_argument("--rango", type=float, default=5)
    args = p.parse_args(argv)
    print(args.csv, args.rango)

if __name__ == "__main__":
    main()
