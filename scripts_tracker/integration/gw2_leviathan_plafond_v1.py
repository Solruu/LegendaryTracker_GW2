#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ambre : plafond du leviathan de Cantha a 10 par jour (decision d'Antoine, 04/12).

Usage : python3 scripts_tracker/integration/gw2_leviathan_plafond_v1.py SRC DST

La cadence de l'ambre portait une seule source « Evenements de leviathan »,
sans plafond. Deux evenements tres differents s'y melaient :
  - « Fend off the leviathan » (Seitung Province, New Kaineng City) : la page
    wiki donne 1 ambre, « up to 10 per day ». Lue en ligne le 04/12, page non
    capturee ; Antoine a tranche : plafond a 10, capture mise en attente ;
  - « Kill the leviathan » (Janthir Syntri) : la page de l'ambre le cite en
    « Rewarded by », la page de l'evenement ne liste aucun ambre. Contradiction
    non tranchee : source separee, sans plafond, signalee comme telle.
Un guildeux d'Antoine annonce 11 par jour : coherent avec 10 en Cantha + 1,
mais non verifie.
"""
import json
import sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
d = json.loads(SRC.read_text(encoding="utf-8"))
a = d["craft_components"]["chunk_of_ancient_ambergris"]
CHECKED = "2026-12-04"
REF_AMB = "ressources/wiki/chunk_of_ancient_ambergris.html, Acquisition (Rewarded by)"


def t(fr, en):
    return {"fr": fr, "en": en}


srcs = a["cadence"]["sources"]
i = [k for k, s in enumerate(srcs) if s["label"]["en"] == "Leviathan events"]
assert len(i) == 1
srcs[i[0]:i[0] + 1] = [
    {"label": t("Léviathan de Cantha — Seitung et New Kaineng", "Cantha leviathan — Seitung and New Kaineng"),
     "period": "day", "cap": 10,
     "cost": t("« Fend off the leviathan » : Fahd al'Eshadhi apparaît après assez de pêche sur la carte ; 30 min de "
               "délai par instance après chaque kill. Alterner Seitung et New Kaineng : plus de deux fois de suite "
               "sur la même carte, le coffre bonus ne tombe plus.",
               "'Fend off the leviathan': Fahd al'Eshadhi appears after enough fishing on the map; 30-minute cooldown "
               "per instance after each kill. Alternate Seitung and New Kaineng: more than twice in a row on the same "
               "map, the bonus chest no longer drops."),
     "verified": False, "checked": CHECKED,
     "ref": "wiki:Fend_off_the_leviathan (« up to 10 per day »), lu en ligne le 04/12/2026 — capture en attente ; "
            "plafond retenu par Antoine le 04/12"},
    {"label": t("Léviathan de Janthir — Janthir Syntri", "Janthir leviathan — Janthir Syntri"),
     "period": "day", "cap": None,
     "cost": t("« Kill the leviathan », lancé par Scouring Hawk. La page de l'ambre le cite ; celle de l'événement ne "
               "liste aucun ambre — à confirmer en jeu.",
               "'Kill the leviathan', started by Scouring Hawk. The ambergris page cites it; the event page lists "
               "no ambergris — to be confirmed in game."),
     "verified": False, "checked": CHECKED,
     "ref": REF_AMB + " ; wiki:Kill_the_leviathan lu en ligne le 04/12/2026 (aucun ambre) — capture en attente"},
]
d["_meta"]["last_updated"] = CHECKED
DST.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("ambre : leviathan de Cantha a 10/jour, Janthir separe sans plafond ; ecrit", DST)
