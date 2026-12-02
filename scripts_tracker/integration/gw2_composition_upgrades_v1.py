#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Legendary Upgrades : composition par defaut 1 cachet + 1 rune + 1 relique
(demande d'Antoine, 02/12).

Usage : python3 scripts_tracker/integration/gw2_composition_upgrades_v1.py SRC DST

La composition du pack (6 runes, 2 cachets, 1 relique) etait un objectif fige.
Antoine veut choisir le nombre de chaque type dans l'onglet Composants, 1 par
defaut. Le JSX v298 lit un choix du joueur par-dessus `composition` ; la valeur
des donnees devient le defaut, lu a l'identique par le moteur Python. L'ordre
des cles suit celui de l'onglet Collections : cachets, runes, relique.
"""
import json, sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
d = json.loads(SRC.read_text(encoding="utf-8"))
u = d["legendaries"]["upgrades_combined"]
assert u["composition"] == {"legendary_rune": 6, "legendary_sigil": 2, "legendary_relic": 1}, u["composition"]
u["composition"] = {"legendary_sigil": 1, "legendary_rune": 1, "legendary_relic": 1}
# Pas de champ nouveau : la note existante du pack porte l'explication.
for lg, old, new in (
    ("fr", "Objectif confort : 6 runes + 2-4 sigils + 1 relique.",
     "Défaut : 1 de chaque ; le nombre voulu se règle par type dans l'onglet Composants (plafonds utiles : 8 sigils, 7 runes, 1 relique)."),
    ("en", "Comfort goal: 6 runes + 2-4 sigils + 1 relic.",
     "Default: 1 of each; set the wanted count per type in the Components tab (useful caps: 8 sigils, 7 runes, 1 relic)."),
):
    assert u["note"][lg].count(old) == 1, lg
    u["note"][lg] = u["note"][lg].replace(old, new)
d["_meta"]["last_updated"] = "2026-12-02"
DST.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("ecrit", DST)
