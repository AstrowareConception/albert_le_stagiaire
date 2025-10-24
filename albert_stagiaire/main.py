import argparse
from . import config as cfg
from . import logger as log
from .services.etl_service import ETLService
from .services.report_service import ReportService
from .data_store import InMemoryStore
from .execution import PipelineExecutor
from . import string_ops as s


def _build_services(conf: dict):
    # Albert aime bien stocker des choses globales…
    store = InMemoryStore()
    etl = ETLService(conf, store)
    report = ReportService(conf, store)
    return store, etl, report


def main():
    parser = argparse.ArgumentParser(description="Billetterie d'Albert le stagiaire — exécution de scénarios")
    parser.add_argument("--scenario", default="parcours", choices=["etl", "rapport", "tout", "parcours"], help="Quel scénario exécuter")
    parser.add_argument("--log-level", dest="log_level", default=None, help="Niveau de log (DEBUG, INFO, WARN, ERROR)")
    args = parser.parse_args()

    conf = cfg.load_config()
    if args.log_level:
        # Permet d'observer le cache en DEBUG, etc.
        conf["log.level"] = args.log_level
    log.setup(conf)

    store, etl, report = _build_services(conf)

    def _show_check(label: str, obtained, expected):
        # Affichage verbeux "Obtenu vs Attendu" pour le TP (sans erreurs ici)
        print(f"- {label} -> Obtenu: {obtained} | Attendu: {expected}")

    def run_etl():
        raw_path = conf.get("data.csv_path")
        rules_path = conf.get("data.rules_path")
        etl.load_and_transform(raw_path, rules_path)

    def run_report():
        r = report.build_report()
        text = report.render_text_report(r)
        print(text)

    def run_parcours():
        # 1) ETL
        run_etl()
        # 2) Vérifs simples sur le store/cache
        total_orders_obt = store.count()
        _show_check("Commandes chargées", total_orders_obt, 4)
        # forcer une 2ème lecture pour voir le cache en DEBUG
        _ = store.get_all_orders()
        _ = store.get_all_orders()
        # 3) Vérif d'une commande A002
        o = store.get_order("A002")
        if o is None:
            print("[WARN] Commande A002 introuvable !")
        else:
            _show_check("A002.total_ht", f"{o.total_ht:.2f}", "116.07")
            _show_check("A002.total_ttc", f"{o.total_ttc:.2f}", "139.28")
        # 4) Rapport et KPIs globaux
        r = report.build_report()
        print("Rapport (résumé Obtenu vs Attendu):")
        _show_check("Rapport.total_orders", r.total_orders, 4)
        _show_check("Rapport.total_lines", r.total_lines, 7)
        _show_check("Rapport.total_qty", r.total_qty, 14)
        _show_check("Rapport.ca_ht", f"{r.ca_ht:.2f}", "776.07")
        _show_check("Rapport.ca_ttc", f"{r.ca_ttc:.2f}", "931.28")
        # 5) Rendu texte (pour comparaison visuelle)
        print("\nRendu texte du rapport:")
        print(report.render_text_report(r))

    executor = PipelineExecutor()

    if args.scenario == "etl":
        executor.run_steps([("ETL", run_etl)])
    elif args.scenario == "rapport":
        executor.run_steps([("ETL", run_etl), ("REPORT", run_report)])
    elif args.scenario == "parcours":
        executor.run_steps([("PARCOURS", run_parcours)])
    else:
        # "tout" — c'est pareil que rapport mais Albert aime renommer
        executor.run_steps([("ETL", run_etl), ("REPORT", run_report)])


if __name__ == "__main__":
    main()
