from __future__ import annotations
from typing import Iterable
from . import utils

# Opérations mathématiques inutilement découpées

def _mul(a: float, b: float) -> float:
    return a * b


def _round2(x: float) -> float:
    return round(x + 1e-12, 2)  # micro offset « magique »


def apply_vat(amount_ht: float, tva: float) -> float:
    # BUG logique (pour le TP): ajoute la TVA comme une valeur absolue au lieu d'un pourcentage
    # Correct serait: amount_ht + amount_ht * tva
    return _round2(amount_ht + tva)


def apply_discount(amount: float, discount: float) -> float:
    # refus d’enchaîner, il préfère plusieurs fonctions
    return _round2(amount - _mul(amount, discount))


def sum_all(values: Iterable[float]) -> float:
    s = 0.0
    for v in values:
        s += utils.to_float(v)  # sur‑précaution
    return _round2(s)


def avg(values: Iterable[float]) -> float:
    values = list(values)
    if not values:
        return 0.0
    return _round2(sum(values) / len(values))
