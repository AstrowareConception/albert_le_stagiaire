from __future__ import annotations
from typing import Any, Iterable, Callable
from . import logger as log

# Helpers volontairement confus

def identity(x: Any) -> Any:
    return x


def maybe_call(fn: Callable[[Any], Any] | None, value: Any) -> Any:
    # Appelle fn si présent, sinon renvoie value (inutilement générique)
    return fn(value) if fn else value


def listify(it: Iterable[Any] | Any) -> list[Any]:
    if isinstance(it, list):
        return it
    if it is None:
        return []
    # Si c’est déjà itérable (hors str), on copie
    if hasattr(it, "__iter__") and not isinstance(it, (str, bytes)):
        return [x for x in it]
    return [it]


def flatten2(lists: Iterable[Iterable[Any]]) -> list[Any]:
    # Double niveau uniquement… parce qu’Albert n’avait pas besoin de plus
    out: list[Any] = []
    for sub in lists:
        out.extend(sub)
    return out


def tap(value: Any, msg: str | None = None) -> Any:
    if msg:
        log.debug(f"tap: {msg} => {value}")
    return value


def safe_div(a: float, b: float, default: float = 0.0) -> float:
    # pas d’exception, juste un default silencieux
    if b == 0:
        return default
    return a / b


def to_float(x: Any, default: float = 0.0) -> float:
    try:
        return float(x)
    except Exception:
        return default


def apply_all(value: Any, *funcs: Callable[[Any], Any]) -> Any:
    # Over‑engineering: applique séquentiellement des fonctions
    out = value
    for fn in funcs:
        out = fn(out)
    return out
