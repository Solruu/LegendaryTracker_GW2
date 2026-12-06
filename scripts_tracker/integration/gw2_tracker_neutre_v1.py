# -*- coding: utf-8 -*-
"""Tracker neutre : aucun objectif impose (decision d'Antoine, 06/12/2026).

Le tracker affiche ce qui est SELECTIONNE, rien d'autre ; l'objectif
personnel vit dans la memoire du projet, pas dans les donnees.

1. Legendary Upgrades : la composition par defaut passe a 0 de chaque
   (cachet, rune, relique) ; le joueur saisit les nombres.
2. Obsidienne : les Gifts of Magical/Mighty Prosperity passent de
   `obsidian__full_set` (3 + 3, prorata n/6) a des cles par piece
   `obsidian__piece_{poids}_{emplacement}` = 1. Le wiki (capture Obsidian
   armor, collections Arcanum des sources) : Magical pour coiffe,
   epaulieres, plastron ; Mighty pour gants, jambieres, bottes -- quel que
   soit le poids. Un set leger complet garde 3 + 3 ; une piece seule coute
   desormais exactement sa gift, au lieu d'un demi de chaque.
3. Eikasia : note de `pieces` mise a jour (plus d'objectif par defaut).

Usage : python3 gw2_tracker_neutre_v1.py SRC DST
"""
import json
import sys

POIDS = ("light", "medium", "heavy")
GIFT = {"gift_of_magical_prosperity": ("helm", "shoulders", "chest"),
        "gift_of_mighty_prosperity": ("gloves", "legs", "boots")}


def main(src, dst):
    d = json.load(open(src, encoding="utf-8"))
    comp = d["legendaries"]["upgrades_combined"]["composition"]
    for k in comp:
        comp[k] = 0
    cc = d["craft_components"]
    for gid, slots in GIFT.items():
        q = cc[gid]["qty"]
        assert q.pop("obsidian__full_set") == 3, gid
        for p in POIDS:
            for s in slots:
                q[f"obsidian__piece_{p}_{s}"] = 1
    d["legendaries"]["eikasia"]["pieces_note"] = {
        "fr": "Une piece par poids (gants), 3 dans l'armurerie. Aucun objectif "
              "par defaut : seuls les poids coches comptent. Le premier poids "
              "vient du meta-succes ; les aretes `eikasia` decrivent un poids "
              "achete, comptees une fois par poids payant coche.",
        "en": "One piece per weight (gloves), 3 in the armory. No default "
              "goal: only ticked weights count. The first weight comes from "
              "the meta-achievement; `eikasia` edges describe one purchased "
              "weight, counted once per ticked paid weight.",
    }
    json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
