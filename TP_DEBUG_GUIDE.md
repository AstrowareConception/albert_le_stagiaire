# TP — Guide de débogage (version avec anomalies)

Guide d’appui pour expliquer les écarts « Obtenu vs Attendu » observés dans le scénario « parcours » et pour localiser 3 anomalies logiques.

- [Objectif](#objectif)
- [Pré‑requis](#pré-requis)
- [Repères de référence (Attendu)](#repères-de-référence-attendu)
- [Ce que vous verrez (Obtenu)](#ce-que-vous-verrez-obtenu)
- [Méthode générale](#méthode-générale)
- [Anomalie 1 — TVA mal appliquée](#anomalie-1--tva-mal-appliquée)
- [Anomalie 2 — Quantité totale mal agrégée](#anomalie-2--quantité-totale-mal-agrégée)
- [Anomalie 3 — Prix unitaires tronqués](#anomalie-3--prix-unitaires-tronqués)
- [Itinéraire de debug suggéré](#itinéraire-de-debug-suggéré)
- [Conseils de vérification](#conseils-de-vérification)
- [À la fin](#à-la-fin)
- [Optionnel (challenge)](#optionnel-challenge)

## Objectif
- Utiliser le débogueur pour expliquer des écarts « Obtenu vs Attendu » affichés par le scénario parcours.
- Localiser et comprendre 3 anomalies logiques disséminées dans les couches (ETL, calculs, rapport).

## Pré-requis
- Python 3.10+
- Lancer:
  ```bash
  python -m albert_stagiaire.main --scenario parcours --log-level DEBUG
  ```

## Repères de référence (Attendu)
- `total_orders`: 4
- `total_lines`: 7
- `total_qty`: 14
- `ca_ht`: 776.07
- `ca_ttc`: 931.28
- `A002.total_ht`: 116.07
- `A002.total_ttc`: 139.28

## Ce que vous verrez (Obtenu)
- Des divergences sur: `total_qty`, CA TTC global, TTC de certaines commandes/lignes.

## Méthode générale
1) Poser des breakpoints au plus près des calculs.
2) Step Into depuis le scénario « parcours » jusqu’aux fonctions de calcul.
3) Inspecter les variables et ajouter des watch (ex.: `ht`, `tva`, `discount`, `qty`).
4) Comparer la valeur calculée et la formule attendue.

## Anomalie 1 — TVA mal appliquée
- Symptôme
  - CA TTC global inférieur à l’attendu.
  - Les lignes TTC semblent proches du `HT + 0.20` au lieu de `HT * 1.20`.
- Chemin conseillé
  - Breakpoint: `models.py` → `Money.from_ht()` et/ou `math_ops.py` → `apply_vat()`.
  - Lancer en debug, Step Into `apply_vat`.
- À observer
  - Variables: `amount_ht`, `tva`.
  - Expression attendue: `amount_ht + amount_ht * tva`.
  - Expression obtenue (bug): `amount_ht + tva` (ajout absolu de `0.2`).
- Indices
  - Sur une ligne à `100.00 HT`, le TTC attendu est `120.00`, mais vous verrez `100.20`.
- Validation
  - Comparez `A002.total_ttc` « Obtenu » vs « Attendu ».

## Anomalie 2 — Quantité totale mal agrégée
- Symptôme
  - `total_qty` affiché = 7 (égal au nombre de lignes) au lieu de 14.
- Chemin conseillé
  - Breakpoint: `services/report_service.py` → `build_report()`.
- À observer
  - `total_lines` est calculé via `len(o.lines)` (OK).
  - `total_qty` devrait être la somme des `ln.qty`.
  - Bug: `total_qty =` somme des `len(o.lines)` (copie/erreur de métrique).
- Watch utiles
  - `sum(ln.qty for o in orders for ln in o.lines)`
  - `len(o.lines)` pour chaque `o`

## Anomalie 3 — Prix unitaires tronqués
- Symptôme
  - Écarts subtils sur le HT (ex.: articles à `8.50` deviennent `8.00`).
- Chemin conseillé
  - Breakpoint: `services/etl_service.py` → `_make_line()`.
- À observer
  - Parsing du champ `unit_price_ht`.
  - Bug: conversion via `int(float(...))` au lieu de `float(...)`.
- Indices
  - Vérifiez une ligne MUG à `8.50` → `8.00` dans l’objet `Line`.
- Effets en chaîne
  - `total_ht` (ligne puis commande) est impacté, donc CA HT/TTC aussi (combiné avec la TVA défaillante de #1).

## Itinéraire de debug suggéré (20–30 min)
1) Lancer « parcours » en DEBUG et s’arrêter dans `ETLService.load_and_transform()`.
2) Step Into `_parse_csv` → `_make_line` (Anomalie #3).
3) Continuer jusqu’à `Order.finalize` → `Line.compute_totals` → `Money.from_ht` → `apply_vat` (Anomalie #1).
4) Construire le rapport (`ReportService.build_report`) et analyser `total_qty` (Anomalie #2).

## Conseils de vérification
- Re‑calculer mentalement un exemple simple (ex.: `qty=1`, `price=120`, `discount=10%`, `tva=20%`).
- Utiliser la console debug pour tester une formule: `amount_ht + amount_ht * tva`.
- Mettre un breakpoint conditionnel sur `sku == "CONF-MUG"` pour traquer la perte de centimes.

## À la fin
- Vous devriez pouvoir expliquer chaque écart, l’indiquer dans le code fautif, et proposer la correction:
  - `apply_vat`: `amount_ht + amount_ht * tva`
  - `total_qty`: `sum(sum(ln.qty for ln in o.lines) for o in orders)`
  - `unit_price`: `float(row.get("unit_price_ht", "0"))`

## Optionnel (challenge)
- Ajoutez un watch sur `store._cache` pour observer les accès « from cache » entre deux appels.
- Expérimentez une remise modifiée en pause et constatez l’impact en chaîne jusqu’au rapport.
