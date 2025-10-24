import sys
from datetime import datetime
from typing import Any, Dict

# Logger maison inutilement verbeux
_LEVELS = {"DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40}
_current_level = _LEVELS["INFO"]


def setup(conf: Dict[str, Any]):
    global _current_level
    # Albert réutilise tva pour rien ici… il aurait pu lire APP_LOG_LEVEL
    level = conf.get("log.level") or conf.get("LOG_LEVEL") or "INFO"
    _current_level = _LEVELS.get(level.upper(), 20)


def _fmt(level: str, msg: str) -> str:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"[{ts}] {level:<5} {msg}"


def _println(s: str):
    sys.stdout.write(s + "\n")
    sys.stdout.flush()


def debug(msg: str):
    if _current_level <= _LEVELS["DEBUG"]:
        _println(_fmt("DEBUG", msg))


def info(msg: str):
    if _current_level <= _LEVELS["INFO"]:
        _println(_fmt("INFO", msg))


def warn(msg: str):
    if _current_level <= _LEVELS["WARN"]:
        _println(_fmt("WARN", msg))


def error(msg: str):
    if _current_level <= _LEVELS["ERROR"]:
        _println(_fmt("ERROR", msg))
