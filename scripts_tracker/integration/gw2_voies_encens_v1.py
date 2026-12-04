#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Funerary Incense : quatre voies d'achat au choix (demande d'Antoine, 04/12).

Usage : python3 scripts_tracker/integration/gw2_voies_encens_v1.py SRC DST

POURQUOI. Mist Band et Mist Pendant ont un bloc « un seul achat, selon ton
mode de jeu » ; l'encens n'en avait pas. Ses voies vivaient dans deux endroits
a la fois : `cadence.sources[]` (lue par l'onglet Timegates) et
`conversion_options` (lue par RIEN : ni le JSX, ni le moteur, ni l'audit). Le
moteur, lui, payait en dur la voie retenue le 09/10 (Intendant primitif contre
3 Elegy Mosaics), par des aretes posees sur `funerary_incense` lui-meme.

CE QUE LA PAGE TRANCHE (ressources/wiki/funerary_incense.html, Acquisition).
Quatre prix, tous pour UN encens :
  - Intendant primitif : 1 Amalgamated Gemstone + 1 Glob of Ectoplasm
    + 1 Obsidian Shard + 3 Elegy Mosaic, sans limite ;
  - Intendant primitif : les memes trois + 100 Trade Contracts, sans limite ;
  - huit vendeurs de coeurs du Domaine de Vabbi : les memes trois
    + 5 Trade Contracts, « Limit 1 per day » (1 par compte et par jour,
    phrase d'en-tete de la section) ;
  - Intendant primitif : 1 Crystalline Ingot, « Limit 5 per day ».

CE QUI CHANGE.
  1. Quatre options `kind: purchase`, calquees sur `mist_band_route_*` : ce
     sont des ACHATS a ingredients, pas des voies d'acquisition gratuites
     (cf. check_alt_groups de l'audit). Un groupe `funerary_incense_route`
     cible le composant `funerary_incense`, defaut = Mosaics (decision du 09/10,
     la voie retenue se met en tete).
  2. Les aretes quittent `funerary_incense` pour les options. A la voie par
     defaut, les totaux sont identiques au chiffre pres.
  3. `cadence.sources[]` : chaque voie porte `route`, l'option qu'elle sert.
     La projection de delai ne lit plus que la voie choisie. `paid_repeatable`
     disparait des coeurs et du lingot : c'etait la facon de dire « pas la voie
     par defaut », que `route` dit desormais sans figer le choix.
  4. SUPPRESSION SIGNALEE : `conversion_options` retire des 13 composants qui
     le portaient. Champ lu par aucun code. Sur les six monnaies LW4 il
     doublait la source « Vendeurs Glace eternelle » de leur cadence ; sur
     l'encens, ses deux lignes ; sur les six monnaies LW3 (Blood Ruby, Jade
     Shard, Orrian Pearl, Fire Orchid Blossom, Fresh Winterberry, Petrified
     Wood) il affirmait un achat chez Anette Eymundrdottir que leurs captures
     ne montrent PAS — seul le Festival Rewards Vendor les vend (festival,
     1 par semaine). Donnee sans source : retiree, pas deplacee.
"""
import json
import sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
d = json.loads(SRC.read_text(encoding="utf-8"))
cc = d["craft_components"]
REF = "ressources/wiki/funerary_incense.html, Acquisition"
CHECKED = "2026-12-04"
FI = "funerary_incense"

M, TC, H, ING = (f"{FI}_route_{s}" for s in ("mosaics", "trade_contracts", "hearts", "ingot"))
OPTIONS = [M, TC, H, ING]


def t(fr, en):
    return {"fr": fr, "en": en}


VOIES = {
    M: (t("Intendant primitif — Mosaïques d'élégie", "Primeval Steward — Elegy Mosaics"),
        t("Primeval Steward, Tombe des rois primitifs (Hautes-terres du désert) : 1 gemme amalgamée + 1 ectoplasme + 1 éclat d'obsidienne + 3 Mosaïques d'élégie, sans limite.",
          "Primeval Steward, Tomb of the Primeval Kings (Desert Highlands): 1 Amalgamated Gemstone + 1 Glob of Ectoplasm + 1 Obsidian Shard + 3 Elegy Mosaics, no limit."),
        {"amalgamated_gemstone": 1, "glob_of_ectoplasm": 1, "obsidian_shard": 1, "elegy_mosaic": 3}),
    TC: (t("Intendant primitif — Contrats commerciaux", "Primeval Steward — Trade Contracts"),
         t("Primeval Steward, Tombe des rois primitifs : 1 gemme amalgamée + 1 ectoplasme + 1 éclat d'obsidienne + 100 Contrats commerciaux, sans limite.",
           "Primeval Steward, Tomb of the Primeval Kings: 1 Amalgamated Gemstone + 1 Glob of Ectoplasm + 1 Obsidian Shard + 100 Trade Contracts, no limit."),
         {"amalgamated_gemstone": 1, "glob_of_ectoplasm": 1, "obsidian_shard": 1, "trade_contract": 100}),
    H: (t("Vendeurs de cœurs (Domaine de Vabbi)", "Renown heart vendors (Domain of Vabbi)"),
        t("Huit vendeurs de cœurs du Domaine de Vabbi : 1 gemme amalgamée + 1 ectoplasme + 1 éclat d'obsidienne + 5 Contrats commerciaux. 1 par COMPTE et par jour, tous vendeurs confondus.",
          "Eight renown heart vendors in the Domain of Vabbi: 1 Amalgamated Gemstone + 1 Glob of Ectoplasm + 1 Obsidian Shard + 5 Trade Contracts. 1 per ACCOUNT per day, across all vendors."),
        {"amalgamated_gemstone": 1, "glob_of_ectoplasm": 1, "obsidian_shard": 1, "trade_contract": 5}),
    ING: (t("Intendant primitif — Lingot cristallin", "Primeval Steward — Crystalline Ingot"),
          t("Primeval Steward, Tombe des rois primitifs : 1 Lingot cristallin par encens, 5 par jour.",
            "Primeval Steward, Tomb of the Primeval Kings: 1 Crystalline Ingot per incense, 5 per day."),
          {"crystalline_ingot": 1}),
}

# 1. Aretes de la voie actuelle : elles doivent etre exactement celles de la
#    voie par defaut, sans quoi le deplacement changerait un total en silence.
avant = {c: v["qty"][FI] for c, v in cc.items()
         if isinstance(v.get("qty"), dict) and FI in v["qty"]}
assert avant == VOIES[M][2], avant
for c in avant:
    cc[c]["qty"].pop(FI)
    nf = cc[c].get("needed_for")
    if isinstance(nf, list) and FI in nf:
        nf.remove(FI)

# 2. Options et aretes par option.
for oid in OPTIONS:
    nom, tip, aretes = VOIES[oid]
    assert oid not in cc, oid
    # Pas de champ `wiki` : l'extracteur d'aretes lit ce champ comme un NOM, et
    # quatre options nommees « Funerary_Incense » rendaient l'encens ambigu —
    # ses 100 et 250 dans les dons de maitrise passaient pour non sources.
    cc[oid] = {
        "name": nom, "kind": "purchase", "farmable": True, "qty": {}, "needed_for": [],
        "sources": [{"type": "vendor", "tip": tip, "verified": True, "checked": CHECKED, "ref": REF}],
        "verified": True, "checked": CHECKED, "ref": REF,
        # Les plafonds (coeurs, lingot) vivent dans la cadence de l'encens :
        # le pointeur le dit a l'audit, qui refuse un plafond en prose orphelin.
        "cadence_ref": FI,
    }
    for c, n in aretes.items():
        q = cc[c].setdefault("qty", {})
        assert oid not in q
        q[oid] = n
        nf = cc[c].setdefault("needed_for", [])
        if isinstance(nf, list) and oid not in nf:
            nf.append(oid)

d.setdefault("alt_groups", {})["funerary_incense_route"] = {
    "qty": 1,
    "options": OPTIONS,
    "default": M,
    "targets": [FI],
    "label": t("Funerary Incense — voie d'achat", "Funerary Incense — purchase route"),
    "note": t("Les trois voies payées en gemme + ectoplasme + obsidienne ne diffèrent que par la dernière ressource. "
              "Mosaïques par défaut (décision du 09/10) : sans plafond et liées aux primes. Les cœurs et le lingot "
              "sont plafonnés : l'onglet Timegates calcule le délai de la voie choisie.",
              "The three routes paid in gemstone + ectoplasm + obsidian differ only by their last resource. "
              "Mosaics by default (decision of October 9): uncapped and tied to bounties. Heart vendors and the ingot "
              "are capped: the Timegates tab computes the wait of the chosen route."),
    "ref": REF + " (quatre prix, trois plafonds) ; voie par defaut : decision d'Antoine du 09/10",
    "verified": True,
    "checked": CHECKED,
}

# 3. Cadence : chaque voie dit l'option qu'elle sert.
fi = cc[FI]
cad = fi["cadence"]
routes = {"Renown heart vendors (PoF)": [H],
          "Crystalline Ingot exchange": [ING],
          "Primeval Steward — Elegy Mosaics": [M, TC]}
vus = set()
for s in cad["sources"]:
    en = s["label"]["en"]
    s["route"] = routes[en]
    s.pop("paid_repeatable", None)
    vus.add(en)
assert vus == set(routes), vus
cad.pop("paid_repeatable_ref", None)
cad["route_ref"] = ("04/12/2026 : chaque voie porte `route` ; la projection ne lit que la voie choisie "
                    "dans alt_groups.funerary_incense_route (defaut : Mosaics, decision du 09/10)")

# 4. Suppression signalee : conversion_options, champ lu par aucun code.
retires = sorted(c for c, v in cc.items() if v.pop("conversion_options", None) is not None)
assert len(retires) == 13, retires

d["_meta"]["last_updated"] = CHECKED
DST.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"groupe funerary_incense_route : {len(OPTIONS)} options, defaut {M}")
print(f"aretes deplacees : {avant}")
print(f"conversion_options retire ({len(retires)}) : {', '.join(retires)}")
print("ecrit", DST)
