from __future__ import annotations
from typing import Dict, List
from . import logger as log
from .models import Order


class InMemoryStore:
    # Repository simple, avec un cache naïf
    def __init__(self):
        self._orders: Dict[str, Order] = {}
        self._cache: Dict[str, List[Order]] = {}

    def insert_order(self, order: Order):
        log.debug(f"insert_order: {order.order_id}")
        self._orders[order.order_id] = order
        # Invalidation de cache un peu brutale
        self._cache.clear()

    def get_order(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def get_all_orders(self) -> List[Order]:
        cache_key = "all"
        if cache_key in self._cache:
            log.debug("get_all_orders: from cache")
            return list(self._cache[cache_key])
        log.debug("get_all_orders: compute and cache")
        result = list(self._orders.values())
        self._cache[cache_key] = list(result)
        return result

    # API superflue
    def count(self) -> int:
        return len(self._orders)
