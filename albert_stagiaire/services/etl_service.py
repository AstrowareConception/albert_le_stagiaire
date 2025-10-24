from __future__ import annotations
import csv
import json
from typing import Dict, List
from .. import logger as log
from ..models import Order, Line
from .. import math_ops as m
from .. import utils


class ETLService:
    def __init__(self, conf: Dict, store):
        self.conf = conf
        self.store = store

    def _parse_rules(self, rules_path: str) -> Dict[str, float]:
        # Règles: { "SKU": {"discount": 0.1 }, ... }
        with open(rules_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        rules: Dict[str, float] = {}
        for sku, obj in data.items():
            disc = obj.get("discount", self.conf.get("discount.default", 0.0))
            rules[sku] = float(disc)
        return rules

    def _parse_csv(self, csv_path: str) -> List[Dict[str, str]]:
        rows: List[Dict[str, str]] = []
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
        return rows

    def _make_line(self, row: Dict[str, str], rules: Dict[str, float]) -> Line:
        sku = row.get("sku") or "UNKNOWN"
        qty = int(row.get("qty", "0"))
        # BUG logique (pour le TP): tronque le prix unitaire à l'entier, perdant les centimes
        unit_price = int(float(row.get("unit_price_ht", "0")))
        discount = rules.get(sku, self.conf.get("discount.default", 0.0))
        return Line(sku=sku, qty=qty, unit_price_ht=unit_price, discount=discount)

    def _group_by_order(self, rows: List[Dict[str, str]], rules: Dict[str, float]) -> List[Order]:
        grouped: Dict[str, List[Line]] = {}
        event_by_order: Dict[str, str] = {}
        for r in rows:
            oid = r.get("order_id", "")
            event_by_order[oid] = r.get("event_id", "")
            ln = self._make_line(r, rules)
            grouped.setdefault(oid, []).append(ln)
        out: List[Order] = []
        for oid, lines in grouped.items():
            out.append(Order(order_id=oid, event_id=event_by_order.get(oid, ""), lines=lines))
        return out

    def _finalize_orders(self, orders: List[Order]):
        tva = float(self.conf.get("tva", 0.2))
        for o in orders:
            o.finalize(tva)

    def load_and_transform(self, csv_path: str, rules_path: str):
        log.info(f"ETL: loading csv={csv_path} rules={rules_path}")
        rows = self._parse_csv(csv_path)
        rules = self._parse_rules(rules_path)
        orders = self._group_by_order(rows, rules)
        self._finalize_orders(orders)
        # stockage
        for o in orders:
            self.store.insert_order(o)
        # petit retour pour tests éventuels
        return utils.listify(orders)
