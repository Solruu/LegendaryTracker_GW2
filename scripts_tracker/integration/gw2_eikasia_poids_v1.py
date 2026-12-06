# -*- coding: utf-8 -*-
"""Eikasia : les trois poids, suivis comme les pieces d'un set d'armure.

Eikasia etait traitee comme une legendaire unique : un seul de ses IDs dans
l'armurerie suffisait a la marquer « obtenue » (signale par Antoine le
06/12/2026 : seul le poids intermediaire possede). Elle rejoint la structure
des sets d'armure (`pieces`, `armory_slot_ids`), avec 1 emplacement x 3 poids.

- `pieces` : 3, l'objectif complet (les trois poids).
- `pieces_offertes` : 1, le premier poids vient du meta-succes Incursive
  Investigation ; seuls les suivants s'achetent. Les aretes `eikasia` des
  composants decrivent UN poids achete (liste du wiki, « Full material
  list ») : les moteurs les multiplient par le nombre de poids payants.
- 3e ID (lourd, 105171) lu dans l'API le 06/12/2026 :
  /v2/legendaryarmory?ids=all puis /v2/items (weight_class, details.type).

Usage : python3 gw2_eikasia_poids_v1.py SRC DST
"""
import json
import sys

LEGER, MOYEN, LOURD = 105317, 105293, 105171


def main(src, dst):
    d = json.load(open(src, encoding="utf-8"))
    e = d["legendaries"]["eikasia"]
    e["armory_api_ids"] = [LEGER, MOYEN, LOURD]
    e["armory_note"] = {
        "fr": "3 poids (API /v2/legendaryarmory + /v2/items, 06/12/2026) : "
              "leger 105317, intermediaire 105293, lourd 105171.",
        "en": "3 weights (API /v2/legendaryarmory + /v2/items, 2026-12-06): "
              "light 105317, medium 105293, heavy 105171.",
    }
    e["pieces"] = 3
    e["pieces_offertes"] = 1
    e["pieces_note"] = {
        "fr": "Une piece par poids (gants). Le premier poids vient du "
              "meta-succes ; les aretes `eikasia` decrivent un poids achete, "
              "comptees une fois par poids payant restant.",
        "en": "One piece per weight (gloves). The first weight comes from the "
              "meta-achievement; `eikasia` edges describe one purchased "
              "weight, counted once per remaining paid weight.",
    }
    e["armory_slot_ids"] = {
        "detection": "runtime_items_api",
        "note": {
            "fr": "1 emplacement (gants) x 3 poids, IDs confirmes par l'API.",
            "en": "1 slot (gloves) x 3 weights, IDs confirmed by the API.",
        },
        "light_ids": {"gloves": LEGER},
        "medium_ids": {"gloves": MOYEN},
        "heavy_ids": {"gloves": LOURD},
    }
    m = d["_meta"].setdefault("armory_apiid_to_legid", {})
    for i in (LEGER, MOYEN, LOURD):
        m[str(i)] = ["eikasia"]
    json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
