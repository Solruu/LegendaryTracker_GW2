#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Les 12 derniers « seule piste payante-renouvelable » : verdicts tires des captures.

Usage : python3 scripts_tracker/integration/gw2_verdicts_sources_libres_v1.py SRC DST

Antoine (04/12) : « aucune page capturee ? ». Si : les douze sont au depot
depuis aout-septembre, et leurs sources etaient deja lues. L'avertissement ne
signalait pas une page manquante mais un VERDICT manquant (check_free_sources) :
le composant n'a pas de source gratuite repetable, et rien ne le disait.

  - Sept plats d'Orrax : fabriques (Chef 400), et leurs ingredients sont deja
    dans la cascade (aretes qty). Ils heritent du verdict de leurs ingredients :
    `free_via_ingredients`.
  - Cinq achats chez des vendeurs : la capture donne le prix et AUCUNE limite
    dans la colonne Notes. La reponse est donc « pas de source gratuite, achat
    sans limite », dite par `free_sources_note`, prix et condition compris.
Rien n'est ajoute que la capture ne dise.
"""
import json
import sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
d = json.loads(SRC.read_text(encoding="utf-8"))
cc = d["craft_components"]
CHECKED = "2026-12-04"

PLATS = ["bowl_of_black_pepper_cactus_salad", "bowl_of_poultry_satay", "bowl_of_prickly_pear_sorbet",
         "meaty_asparagus_skewer", "plate_of_orrian_steak_frittes", "plate_of_truffle_steak",
         "red_lentil_saobosa"]
for p in PLATS:
    enfants = [c for c, v in cc.items() if p in (v.get("qty") or {})]
    assert enfants, p
    assert not cc[p].get("free_via_ingredients")
    cc[p]["free_via_ingredients"] = True


def note(fr, en, page):
    return {"fr": fr, "en": en, "verified": True, "checked": CHECKED,
            "ref": f"ressources/wiki/{page}.html, Acquisition (colonne Notes : aucune limite)"}


VENDEURS = {
    "neutralized_titan_alloy": note(
        "Aucune source gratuite : vendu sans limite à Syntri de Janthir et Bava Nisos, 4 ectoplasmes + 7 Charged Titan Ore + 7 Rotted Titan Amber + 6 lingots d'orichalque. Cœur de renommée à compléter pour trois des quatre vendeurs.",
        "No free source: sold without limit in Janthir Syntri and Bava Nisos, 4 Globs of Ectoplasm + 7 Charged Titan Ore + 7 Rotted Titan Amber + 6 Orichalcum Ingots. Renown heart required for three of the four vendors.",
        "neutralized_titan_alloy"),
    "seer_runestone": note(
        "Aucune source gratuite : Historian Meliza et Steward Brizio (Eternity's Garden), 1 Mystic Runestone + 10 ectoplasmes + 250 Research Notes + 35 000 karma, sans limite. Cœur de renommée complété requis.",
        "No free source: Historian Meliza and Steward Brizio (Eternity's Garden), 1 Mystic Runestone + 10 Globs of Ectoplasm + 250 Research Notes + 35,000 karma, no limit. Completed renown heart required.",
        "seer_runestone"),
    "shard_of_the_homestead": note(
        "Aucune source gratuite : Castaway et Deft Lahar, 5 Refined Homestead Fiber + 5 Metal + 5 Wood + 1 050 karma, sans limite. Maîtrise Adept Handiworker Crafting requise.",
        "No free source: Castaway and Deft Lahar, 5 Refined Homestead Fiber + 5 Metal + 5 Wood + 1,050 karma, no limit. Adept Handiworker Crafting mastery required.",
        "shard_of_the_homestead"),
    "sun_bead": note(
        "Aucune source gratuite hors karma : Cuadinti (Astrozintli Forelands, Sparkfly Fen), 21 karma l'unité ou 525 le lot de 25, sans limite.",
        "No free source besides karma: Cuadinti (Astrozintli Forelands, Sparkfly Fen), 21 karma each or 525 per 25, no limit.",
        "sun_bead"),
    "sweet_treated_pine_plank": note(
        "Aucune source gratuite : vendu sans limite à Syntri de Janthir et Lowland Shore, 4 ectoplasmes + 7 Honey Flower + 7 Lowland Pine Log + 6 lingots d'orichalque — ou fabriqué (recette 400).",
        "No free source: sold without limit in Janthir Syntri and Lowland Shore, 4 Globs of Ectoplasm + 7 Honey Flowers + 7 Lowland Pine Logs + 6 Orichalcum Ingots — or crafted (recipe 400).",
        "sweet_treated_pine_plank"),
}
for cid, n in VENDEURS.items():
    assert "free_sources_note" not in cc[cid], cid
    cc[cid]["free_sources_note"] = n

d["_meta"]["last_updated"] = CHECKED
DST.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{len(PLATS)} plats free_via_ingredients, {len(VENDEURS)} free_sources_note ; ecrit {DST}")
