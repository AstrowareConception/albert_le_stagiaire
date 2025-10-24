from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
from . import math_ops as m


@dataclass
class Money:
    ht: float
    ttc: float

    @staticmethod
    def from_ht(ht: float, tva: float) -> "Money":
        return Money(ht=round(ht, 2), ttc=m.apply_vat(ht, tva))


@dataclass
class Line:
    sku: str
    qty: int
    unit_price_ht: float
    discount: float = 0.0
    total_ht: float = field(init=False)
    total_ttc: float = field(init=False)

    def compute_totals(self, tva: float):
        ht = round(self.qty * self.unit_price_ht, 2)
        if self.discount:
            ht = m.apply_discount(ht, self.discount)
        money = Money.from_ht(ht, tva)
        self.total_ht = money.ht
        self.total_ttc = money.ttc
        return self


@dataclass
class Order:
    order_id: str
    event_id: str
    lines: List[Line]
    total_ht: float = field(init=False)
    total_ttc: float = field(init=False)

    def finalize(self, tva: float):
        for ln in self.lines:
            ln.compute_totals(tva)
        self.total_ht = m.sum_all([ln.total_ht for ln in self.lines])
        self.total_ttc = m.sum_all([ln.total_ttc for ln in self.lines])
        return self


@dataclass
class Report:
    total_orders: int
    total_lines: int
    total_qty: int
    ca_ht: float
    ca_ttc: float
