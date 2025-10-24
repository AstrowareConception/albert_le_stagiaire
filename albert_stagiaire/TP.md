TP binôme — Débogage pas à pas sur une billetterie alambiquée

Contexte
Albert le stagiaire a livré une « mini billetterie » parfaitement fonctionnelle… mais le code est alambiqué, verbeux et truffé de petits anti‑patterns. Votre mission est de comprendre et expliquer le flux complet via le débogueur.

Objectifs pédagogiques 
- Poser des breakpoints pertinents (avant/après parsing, avant calculs, lors des agrégations).
- Utiliser Step Into/Over/Out pour naviguer entre les couches (services, utils, math_ops, etc.).
- Inspecter les variables, créer des watchs et suivre la call stack.
- Modifier temporairement une variable en pause pour tester une hypothèse.

Durée visée
- 1 h 30 en binôme.

Préparation
- Python 3.10+
- Ouvrir le projet dans votre IDE (PyCharm, VSCode…).
- Lancer une première fois: python run.py (scénario « parcours » par défaut)
- Optionnel: exécuter en verbeux pour voir le cache: `python -m albert_stagiaire.main --scenario parcours --log-level DEBUG`

Parcours conseillé
1) Scénario « parcours » et repérage (10–15 min)
   - Lancer run.py et observer la section « Obtenu vs Attendu » pour chaque action.
   - Ouvrir services/etl_service.py et placer un breakpoint au début de load_and_transform().
   - Relancer en mode debug pour vous arrêter dedans.

2) ETL détaillé (25–30 min)
   - Pas à pas: parsing CSV, application des règles (pricing_rules.json), création des objets Order/Line.
   - Inspecter les Money (HT/TTC), la TVA, les remises.
   - Suivre les indirections utils → math_ops → string_ops (même si inutiles) pour comprendre la structure.

3) Data store et cache (10–15 min)
   - Stop sur data_store.py dans insert_order() et get_all_orders().
   - Observez _cache et comment/Quand il est invalidé (logs DEBUG: « from cache »).

4) Rapport (20–25 min)
   - Breakpoint dans report_service.py sur build_report() et render_text_report().
   - Vérifier les totaux agrégés, le nombre de billets vendus, le CA HT/TTC.
   - Surveiller: sum(o.total_ht for o in orders).
   - Comparez avec la référence affichée (Attendu):
     - total_orders: 4, total_lines: 7, total_qty: 14, ca_ht: 776.07, ca_ttc: 931.28

5) Expérimentations (10 min)
   - Modifier en pause une remise (ex. forcer 0.10) et constater l’impact jusqu’au rendu.
   - Ajouter un breakpoint conditionnel sur un event_id spécifique.

6) Debrief (10–15 min)
   - Lister les anti‑patterns repérés et proposer des refactorings.

Important
- Cette version contient des anomalies LOGIQUES intentionnelles. Le programme s’exécute, mais certains résultats ne correspondent pas aux valeurs de référence affichées (« Attendu »). Objectif: utiliser le débogueur pour localiser et expliquer chaque écart.
