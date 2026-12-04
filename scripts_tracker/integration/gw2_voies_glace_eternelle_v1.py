#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Six monnaies LW4 : recolte (gratuite) OU achat chez Anette Eymundrdottir.

Usage : python3 scripts_tracker/integration/gw2_voies_glace_eternelle_v1.py SRC DST

DEMANDE D'ANTOINE (04/12) : le meme bloc de choix que Mist Band et
Funerary Incense, sans gonfler les besoins. « La recolte est gratuite, et
parfois limitee, donc les totaux hebdo peuvent bouger en fonction de la source
choisie, mais le total deja acquis lui ne bouge pas. »

LA VOIE LIBRE. Le defaut de ces monnaies est la recolte : noeuds, coffres,
pistes, vendeurs de coeurs. L'audit refuse qu'une voie d'acquisition devienne
un composant (episode des trefles). La voie gratuite n'est donc PAS un
composant : c'est l'identifiant reserve `_recolte`, toujours en tete des
options et par defaut, nomme par le champ `libre` du groupe. Les deux moteurs
ne comptent rien pour elle. Avec elle, les totaux sont ceux d'aujourd'hui au
chiffre pres.

L'ACHAT. Anette Eymundrdottir, Jora's Keep (Bjora Marches) : 75 Eternal Ice
Shards + 2 688 karma le lot — 25 pour la kralkatite, 10 pour les cinq autres.
Sources : tableau « Sold by » des captures kralkatite_ore, difluorite_crystal,
inscribed_shard, lump_of_mistonium et branded_mass. Mistborn Mote n'est pas
capture : meme vendeur, meme prix, lu sur la page wiki Mistborn_Mote le
04/12/2026 — capture a faire pour fermer la boucle.
Chaque option porte `lot` : on compte ceil(manque / lot) achats. Le manque, pas
le besoin : les deux moteurs retirent le stock deja possede de la cible avant
de payer une option d'achat (JSX v300, moteur Python v8).

LA CADENCE. Chaque source dit la voie qu'elle sert (`route`, audit v63) : la
source « Vendeurs Glace eternelle » sert l'achat, toutes les autres la recolte.
La projection de delai suit le choix : recolte = plafonds des noeuds et coffres,
achat = sans plafond.

NOUVEAU COMPOSANT. `eternal_ice_shard` (API 92272, gw2_materials_ref.json) :
la monnaie de l'achat n'existait pas dans la base.
"""
import json
import sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
d = json.loads(SRC.read_text(encoding="utf-8"))
cc = d["craft_components"]
groupes = d["alt_groups"]
CHECKED = "2026-12-04"
LIBRE = "_recolte"
GLACE = "eternal_ice_shard"
LABEL_GLACE = "Eternal Ice vendors — Bjora Marches and Eye of the North"


def t(fr, en):
    return {"fr": fr, "en": en}


CAPTURE = "ressources/wiki/{}.html, Acquisition, tableau « Sold by » (Anette Eymundrdottir)"
MONNAIES = {
    # composant : (taille du lot, reference)
    "kralkatite_ore": (25, CAPTURE.format("kralkatite_ore")),
    "difluorite_crystal": (10, CAPTURE.format("difluorite_crystal")),
    "inscribed_shard": (10, CAPTURE.format("inscribed_shard")),
    "lump_of_mistonium": (10, CAPTURE.format("lump_of_mistonium")),
    "branded_mass": (10, CAPTURE.format("branded_mass")),
    "mistborn_mote": (10, "wiki:Mistborn_Mote, Acquisition (lu en ligne le 04/12/2026, page non capturee)"),
}

# 1. La monnaie d'achat.
assert GLACE not in cc
cc[GLACE] = {
    "name": "Eternal Ice Shard",
    "apiId": 92272,
    "kind": "acquire",
    "farmable": True,
    "qty": {},
    "needed_for": [],
    "sources": [{
        "type": "map_currency",
        "map": t("Frontière de Bjora", "Bjora Marches"),
        "tip": t("Monnaie de la Frontière de Bjora ; c'est elle que réclame Anette Eymundrdottir (Jora's Keep).",
                 "Bjora Marches currency; it is what Anette Eymundrdottir (Jora's Keep) asks for."),
        "free_repeatable": True,
        "cadence": "à volonté",
    }],
    "verified": True,
    "checked": CHECKED,
    "ref": "gw2_materials_ref.json (API 92272) ; vendeur : captures kralkatite_ore et sœurs",
}

for mid, (lot, ref) in MONNAIES.items():
    m = cc[mid]
    nom = m["name"] if isinstance(m["name"], str) else m["name"].get("en")
    oid = f"{mid}_route_anette"
    gid = f"{mid}_route"
    assert oid not in cc and gid not in groupes

    # 2. L'option d'achat, par lot.
    cc[oid] = {
        # Le nom porte la monnaie : six options au meme nom passaient pour des
        # doublons a l'audit (noms ne differant que par des « s »).
        "name": t(f"Anette Eymundrdottir — {nom} contre Glace éternelle",
                  f"Anette Eymundrdottir — {nom} for Eternal Ice"),
        "kind": "purchase",
        "farmable": True,
        "lot": lot,
        "qty": {},
        "needed_for": [],
        "sources": [{
            "type": "vendor",
            "tip": t(f"Anette Eymundrdottir, Jora's Keep (Frontière de Bjora) : {lot} {nom} pour 75 Eternal Ice Shards + 2 688 karma, sans limite.",
                     f"Anette Eymundrdottir, Jora's Keep (Bjora Marches): {lot} {nom} for 75 Eternal Ice Shards + 2,688 karma, no limit."),
            "verified": True, "checked": CHECKED, "ref": ref,
        }],
        "verified": True,
        "checked": CHECKED,
        "ref": ref,
        "cadence_ref": mid,
    }
    for enfant, n in ((GLACE, 75), ("karma", 2688)):
        cc[enfant]["qty"][oid] = n
        nf = cc[enfant].setdefault("needed_for", [])
        if isinstance(nf, list) and oid not in nf:
            nf.append(oid)

    # 3. Le choix : recolte gratuite par defaut, achat en option.
    groupes[gid] = {
        "qty": 1,
        "options": [LIBRE, oid],
        "default": LIBRE,
        "targets": [mid],
        "libre": t("Récolte et sources gratuites", "Gathering and free sources"),
        "label": t(f"{nom} — source", f"{nom} — source"),
        "note": t("Récolte par défaut : gratuite, mais plafonnée par jour sur certaines sources. "
                  f"L'achat ne paie que ce qui manque, par lots de {lot}, et lève les plafonds de la projection de délai.",
                  "Gathering by default: free, but some sources are capped per day. "
                  f"Buying only pays for what is missing, in lots of {lot}, and lifts the caps from the wait projection."),
        "ref": ref + " ; voie par defaut : recolte (demande d'Antoine du 04/12)",
        "verified": True,
        "checked": CHECKED,
    }

    # 4. Chaque source de cadence dit la voie qu'elle sert.
    cad = m["cadence"]
    vu = 0
    for s in cad["sources"]:
        if s["label"]["en"] == LABEL_GLACE:
            s["route"] = [oid]
            vu += 1
        else:
            s["route"] = [LIBRE]
    assert vu == 1, (mid, vu)
    cad["route_ref"] = (f"04/12/2026 : la source « Vendeurs Glace eternelle » sert {oid}, "
                        f"les autres la recolte ({LIBRE}) ; la projection suit alt_groups.{gid}")

d["_meta"]["last_updated"] = CHECKED
DST.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{len(MONNAIES)} groupes, defaut {LIBRE} ; composant {GLACE} cree")
print("ecrit", DST)
