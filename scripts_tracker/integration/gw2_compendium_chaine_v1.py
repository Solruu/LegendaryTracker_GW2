# -*- coding: utf-8 -*-
"""Commander's Compendium chaine dans l'arbre (30/12/2026).

Signale par Antoine : sur Warbringer, les 300 po du tag de commandant
n'apparaissaient nulle part dans les besoins, alors que ses 250 insignes
y etaient -- posees directement sur Commander's Wings of War. Le prix vivait a
part (`prix_cuivre`, `prix_monnaie`), lu par le seul panneau « Achats
uniques » : une table parallele.

Desormais le compendium est un noeud de l'arbre :
  commanders_compendium.qty  = {commanders_wings_of_war: 1}
  gold_coin.qty              += {commanders_compendium: 300}
  badge_of_honor.qty         : commanders_wings_of_war 250 -> commanders_compendium 250
SUPPRESSION de `prix_cuivre` et `prix_monnaie` du compendium (le panneau lit
desormais les aretes). Le moteur (Python v12 / JSX v312) le retire du total
une fois acquis (case cochee ou tag lu sur le compte).
Source : ressources/wiki/commanders_compendium.html (250 insignes + 300 po).

Mist Core Fragment : tip precise -- JcJ uniquement (piste Glorious, Glorious
Armor Box ; wiki Mist Core Fragment et Glorious Armor Box lus le 30/12).

Usage : python3 gw2_compendium_chaine_v1.py SRC DST
"""
import json
import sys


def main(src, dst):
    d = json.load(open(src, encoding="utf-8"))
    cc = d["craft_components"]
    comp = cc["commanders_compendium"]
    assert comp["prix_cuivre"] == 3000000 and comp["prix_monnaie"] == {"badge_of_honor": 250}
    comp["qty"] = {"commanders_wings_of_war": 1}
    del comp["prix_cuivre"], comp["prix_monnaie"]
    comp["needed_for"] = ["commanders_wings_of_war"]
    bh = cc["badge_of_honor"]["qty"]
    assert bh.pop("commanders_wings_of_war") == 250
    bh["commanders_compendium"] = 250
    nf = cc["badge_of_honor"]["needed_for"]
    nf[nf.index("commanders_wings_of_war")] = "commanders_compendium"
    cc["gold_coin"]["qty"]["commanders_compendium"] = 300
    cc["gold_coin"].setdefault("needed_for", []).append("commanders_compendium")

    mc = cc["mist_core_fragment"]["sources"][0]
    assert mc["type"] == "pvp_reward_track"
    mc["tip"] = {
        "fr": "JcJ UNIQUEMENT — aucune source en McM. Glorious Armor Box, en fin de "
              "piste de récompenses JcJ Glorious : 1 fragment par complétion, avec "
              "l'option d'en prendre un second à la place d'une pièce d'armure. "
              "Warbringer en demande 5 (3 pistes) ; un set d'armure JcJ, 6.",
        "en": "PvP ONLY — no WvW source. Glorious Armor Box, at the end of the Glorious "
              "PvP reward track: 1 fragment per completion, with the option to take a "
              "second instead of an armor piece. Warbringer needs 5 (3 tracks); a PvP "
              "armor set, 6.",
    }
    mc["checked"] = "2026-12-30"
    mc["verified"] = True
    mc["ref"] = "wiki Mist Core Fragment + Glorious Armor Box (Glorious Reward Track, PvP only), lus le 30/12/2026"
    json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
