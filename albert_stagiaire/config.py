import os
from typing import Any, Dict

# Albert a inventé une mini hiérarchie de config… inutilement compliquée
_DEFAULTS: Dict[str, Any] = {
    "env": os.getenv("APP_ENV", "dev"),
    "tva": 0.2,  # 20%
    "discount.default": 0.05,  # 5%
    "data.csv_path": os.path.join("data", "sample_orders.csv"),
    "data.rules_path": os.path.join("data", "pricing_rules.json"),
    "report.currency": "EUR",
}


def _overlay(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    res = dict(base)
    res.update(override)
    return res


def _load_env_overrides() -> Dict[str, Any]:
    # Il aurait pu utiliser une librairie, mais non...
    mapping = {}
    for k, v in os.environ.items():
        if k.startswith("APP_"):
            # APP_TVA => tva
            key = k.replace("APP_", "").lower()
            try:
                # naïf: tente de caster en float si possible
                if "." in v or v.isdigit():
                    mapping[key] = float(v) if "." in v else int(v)
                else:
                    mapping[key] = v
            except Exception:
                mapping[key] = v
    return mapping


def _post_process(conf: Dict[str, Any]) -> Dict[str, Any]:
    # Redondant mais… pourquoi pas
    if conf.get("tva") is None:
        conf["tva"] = _DEFAULTS["tva"]
    return conf


def load_config(overrides: Dict[str, Any] | None = None) -> Dict[str, Any]:
    conf = dict(_DEFAULTS)
    env_over = _load_env_overrides()
    conf = _overlay(conf, env_over)
    if overrides:
        conf = _overlay(conf, overrides)
    conf = _post_process(conf)
    return conf
