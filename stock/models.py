"""Modelos de dominio: Instrumento y Precio."""
from dataclasses import dataclass

@dataclass
class Instrumento:
    ticker: str
    nombre: str

@dataclass
class Precio:
    ticker: str
    fecha: str
    cierre: float
