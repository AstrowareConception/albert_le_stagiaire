from __future__ import annotations
from time import perf_counter, sleep
from typing import Callable, Iterable, Tuple
from . import logger as log


class PipelineExecutor:
    # Exécuteur verbeux et sync seulement
    def __init__(self, delay_between: float = 0.0):
        self.delay_between = delay_between

    def run_steps(self, steps: Iterable[Tuple[str, Callable[[], None]]]):
        start = perf_counter()
        for name, fn in steps:
            log.info(f"==> Step: {name}")
            t0 = perf_counter()
            fn()
            dt = perf_counter() - t0
            log.info(f"<== Done: {name} in {dt:.3f}s")
            if self.delay_between > 0:
                # Juste pour « voir » les étapes au ralenti si besoin
                sleep(self.delay_between)
        total = perf_counter() - start
        log.info(f"Pipeline completed in {total:.3f}s")
