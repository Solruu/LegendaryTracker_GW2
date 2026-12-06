# -*- coding: utf-8 -*-
"""Eikasia : objectif par defaut ramene a UN poids (decision d'Antoine, 06/12/2026).

v1 posait `pieces` = 3 (les trois poids) : sans selection, Eikasia restait
« non obtenue » avec 2 poids a acheter, alors que les autres poids ne sont pas
au plan. `pieces` est l'OBJECTIF PAR DEFAUT, comme pour un set (6 = un set,
parmi 18 pieces) : 1 poids, parmi 3. Les autres poids se proposent dans
l'onglet Pieces, et ne comptent que s'ils sont cibles.

Usage : python3 gw2_eikasia_poids_v2.py SRC DST
"""
import json
import sys


def main(src, dst):
    d = json.load(open(src, encoding="utf-8"))
    e = d["legendaries"]["eikasia"]
    e["pieces"] = 1
    e["pieces_note"] = {
        "fr": "Objectif par defaut : 1 poids (gants), parmi les 3 de "
              "l'armurerie ; les autres ne comptent que cibles dans l'onglet "
              "Pieces. Le premier poids vient du meta-succes ; les aretes "
              "`eikasia` decrivent un poids achete, comptees une fois par "
              "poids payant restant.",
        "en": "Default goal: 1 weight (gloves) out of the 3 in the armory; "
              "the others count only when targeted in the Pieces tab. The "
              "first weight comes from the meta-achievement; `eikasia` edges "
              "describe one purchased weight, counted once per remaining "
              "paid weight.",
    }
    json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
