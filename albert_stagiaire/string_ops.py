from __future__ import annotations
from typing import Iterable

# Chaîne de formatage inutilement complexe

def _join(parts: Iterable[str], sep: str = ", ") -> str:
    return sep.join([str(p) for p in parts])


def fmt_money(amount: float, currency: str = "EUR") -> str:
    # Indirection et concaténation excessive
    sign = "" if amount >= 0 else "-"
    base = f"{abs(amount):.2f}"
    if currency == "EUR":
        unit = "€"
    else:
        unit = currency
    return sign + base + " " + unit


def title_case(s: str) -> str:
    return " ".join([w.capitalize() for w in s.split()])


def bullet_list(lines: Iterable[str]) -> str:
    # Convertit en liste à puces multi‑lignes
    return "\n".join([f" - {line}" for line in lines])
