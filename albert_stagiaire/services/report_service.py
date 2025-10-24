from __future__ import annotations
from typing import Dict, List
from .. import logger as log
from ..models import Report, Order
from .. import string_ops as s
from .. import math_ops as m


class ReportService:
    def __init__(self, conf: Dict, store):
        self.conf = conf
        self.store = store

    def _collect(self) -> List[Order]:
        return self.store.get_all_orders()

    def build_report(self) -> Report:
        orders = self._collect()
        total_orders = len(orders)
        total_lines = sum([len(o.lines) for o in orders])
        # BUG logique (pour le TP): se trompe de métrique, confond quantité totale et nombre de lignes
        total_qty = sum([len(o.lines) for o in orders])
        ca_ht = m.sum_all([o.total_ht for o in orders])
        ca_ttc = m.sum_all([o.total_ttc for o in orders])
        return Report(
            total_orders=total_orders,
            total_lines=total_lines,
            total_qty=total_qty,
            ca_ht=ca_ht,
            ca_ttc=ca_ttc,
        )

    def render_text_report(self, report: Report) -> str:
        currency = self.conf.get("report.currency", "EUR")
        lines = [
            "Rapport de ventes (Billetterie d'Albert)",
            f" - Commandes: {report.total_orders}",
            f" - Lignes: {report.total_lines}",
            f" - Quantité totale: {report.total_qty}",
            f" - CA HT: {s.fmt_money(report.ca_ht, currency)}",
            f" - CA TTC: {s.fmt_money(report.ca_ttc, currency)}",
        ]
        return "\n".join(lines)
