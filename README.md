# Projet TP — Billetterie alambiquée d’Albert le Stagiaire

Un mini-projet « billetterie/ETL/reporting » conçu pour pratiquer le débogage pas à pas dans un code volontairement verbeux et légèrement alambiqué.

- [Résumé](#résumé)
- [Pourquoi ce repository ?](#pourquoi-ce-repository-)
- [Comment exécuter](#comment-exécuter)
- [Ce que montre le scénario « parcours »](#ce-que-montre-le-scénario-parcours)
- [Structure du projet (simplifiée)](#structure-du-projet-simplifiée)
- [TP binôme — Débogage pas à pas](#tp-binôme--débogage-pas-à-pas)
  - [Contexte](#contexte)
  - [Objectifs pédagogiques](#objectifs-pédagogiques)
  - [Durée visée](#durée-visée)
  - [Préparation](#préparation)
  - [Parcours conseillé](#parcours-conseillé)
- [Conseils pour le TP Debug](#conseils-pour-le-tp-debug)
- [Ressources](#ressources)
- [Notes](#notes)

## Résumé
- Sujet: petite billetterie/ETL/reporting (import de commandes, calculs de prix/taxes/remises, stockage en mémoire, puis génération d’un rapport).
- Objectif pédagogique: fournir un terrain riche pour pratiquer le débogage pas à pas comme dans le cours.
- Style de code: volontairement verbeux, redondant, avec quelques anti‑patterns légers (indirections inutiles, global state, helpers ambigus) — mais exécutable tel quel.

## Pourquoi ce repository ?
- S’entraîner à diagnostiquer des écarts « Obtenu vs Attendu » dans un projet réaliste mais compact.
- Multiplier les situations propices au debug: parsing CSV/JSON, calculs (TVA, remises), agrégations, cache mémoire, exécution par scénarios.
- Illustrer une démarche de debug outillée (points d’arrêt, watches, call stack, breakpoints conditionnels) et une analyse des anti‑patterns.

## Comment exécuter
- Prérequis: Python 3.10+
- Méthode 1 (simple — scénario par défaut « parcours »):
  ```bash
  python run.py
  ```
- Méthode 2 (scénario explicite):
  ```bash
  python -m albert_stagiaire.main --scenario parcours --log-level DEBUG
  ```
  Autres scénarios: `--scenario etl` | `--scenario rapport` | `--scenario tout`
- Méthode 3 (PowerShell):
  ```powershell
  .\run.ps1
  ```

## Ce que montre le scénario « parcours »
- Exécute l’ETL puis affiche, pour plusieurs actions, « Obtenu vs Attendu »: nombre de commandes, totaux d’une commande (A002), KPIs du rapport (commandes, lignes, quantité, CA HT/TTC).
- Les « Attendus » sont calculés sur les données d’exemple et servent de référence pour le débogage.
- Activez `--log-level DEBUG` pour voir, entre autres, les accès cache du store.

## Structure du projet (simplifiée)
```
run.py                          # point d’entrée pratique
albert_stagiaire/
  main.py                       # sélection de scénarios (ETL, rapport, parcours)
  config.py                     # chargement de configuration alambiqué (env + défauts + mixin)
  logger.py                     # mini logger maison verbeux
  utils.py                      # helpers confus (duplications, routes sinueuses) mais fonctionnels
  math_ops.py                   # calculs (TVA, remises) avec wrappers inutiles
  string_ops.py                 # formatage texte multi‑niveaux
  data_store.py                 # pseudo‑repository mémoire + cache naïf
  models.py                     # modèles simples (Order, Line, Money, Report)
  execution.py                  # exécuteur de tâches à étapes (pipeline)
  services/
    etl_service.py              # import/normalisation d’ordres depuis CSV + règles JSON
    report_service.py           # agrégation KPIs et rendu texte
data/
  sample_orders.csv             # données d’exemple
  pricing_rules.json            # règles de tarification
```

## TP binôme — Débogage pas à pas

### Contexte
Albert le stagiaire a livré une « mini billetterie » parfaitement fonctionnelle… mais le code est alambiqué, verbeux et truffé de petits anti‑patterns. Votre mission est de comprendre et expliquer le flux complet via le débogueur.

### Objectifs pédagogiques
- Poser des breakpoints pertinents (avant/après parsing, avant calculs, lors des agrégations).
- Utiliser Step Into/Over/Out pour naviguer entre les couches (services, utils, math_ops, etc.).
- Inspecter les variables, créer des watchs et suivre la call stack.
- Modifier temporairement une variable en pause pour tester une hypothèse.

### Durée visée
- 1 h 30 en binôme.

### Préparation
- Python 3.10+
- Ouvrir le projet dans votre IDE (PyCharm, VSCode…).
- Lancer une première fois: `python run.py` (scénario « parcours » par défaut)
- Optionnel: exécuter en verbeux pour voir le cache:
  ```bash
  python -m albert_stagiaire.main --scenario parcours --log-level DEBUG
  ```

### Parcours conseillé
1) Scénario « parcours » et repérage (10–15 min)
   - Lancer `run.py` et observer la section « Obtenu vs Attendu » pour chaque action.
   - Ouvrir `services/etl_service.py` et placer un breakpoint au début de `load_and_transform()`.
   - Relancer en mode debug pour vous arrêter dedans.
2) ETL détaillé (25–30 min)
   - Pas à pas: parsing CSV, application des règles (`pricing_rules.json`), création des objets `Order`/`Line`.
   - Inspecter les `Money` (HT/TTC), la TVA, les remises.
   - Suivre les indirections `utils` → `math_ops` → `string_ops` (même si inutiles) pour comprendre la structure.
3) Data store et cache (10–15 min)
   - Stop sur `data_store.py` dans `insert_order()` et `get_all_orders()`.
   - Observez `_cache` et comment/quand il est invalidé (logs DEBUG: « from cache »).
4) Rapport (20–25 min)
   - Breakpoint dans `report_service.py` sur `build_report()` et `render_text_report()`.
   - Vérifier les totaux agrégés, le nombre de billets vendus, le CA HT/TTC.
   - Surveiller: `sum(o.total_ht for o in orders)`.
   - Comparez avec la référence affichée (Attendu): `total_orders: 4`, `total_lines: 7`, `total_qty: 14`, `ca_ht: 776.07`, `ca_ttc: 931.28`
5) Expérimentations (10 min)
   - Modifier en pause une remise (ex. forcer `0.10`) et constater l’impact jusqu’au rendu.
   - Ajouter un breakpoint conditionnel sur un `event_id` spécifique.
6) Debrief (10–15 min)
   - Lister les anti‑patterns repérés et proposer des refactorings.

## Conseils pour le TP Debug
- Placez des breakpoints dans `etl_service.py` autour du parsing et des transformations.
- Surveillez (watch) des expressions comme: `line.total_ttc`, `order.total_ht`, `store._cache`.
- Inspectez la call stack lors d’un run complet pour comprendre les indirections.
- Expérimentez les points d’arrêt conditionnels (ex. sur un article spécifique ou une date).

## Ressources
- Guide anomalies et stratégie de debug: [TP_DEBUG_GUIDE.md](TP_DEBUG_GUIDE.md)

## Notes
> Cette version de TP introduit volontairement quelques anomalies logiques pour l’entraînement au débogage. Le programme s’exécute, mais certains résultats ne correspondent pas aux « Attendus ». Le but est de les localiser, les expliquer et proposer les corrections.
