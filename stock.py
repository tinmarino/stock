#!/usr/bin/env python3
# PYTHON_ARGCOMPLETE_OK
"""Stock: live terminal dashboard launcher.

Thin launcher so the package can be run from anywhere via a symlink:
    ln -s $PWD/stock.py ~/.local/bin/stock
"""
# Append the package directory to sys.path so ``import stock`` works when this
# file is invoked through a symlink from outside the repository.
from os.path import dirname, abspath
from sys import path

path.append(dirname(abspath(__file__)))

# pylint: disable=wrong-import-position
from stock.run import stock_run

if __name__ == "__main__":
    stock_run()
