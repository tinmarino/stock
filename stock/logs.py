"""Logging estructurado de la aplicación."""
import logging

def get_logger(nombre):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    return logging.getLogger(nombre)
