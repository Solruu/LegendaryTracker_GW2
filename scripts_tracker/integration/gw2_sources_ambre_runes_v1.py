#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ambergris, Icy Runestone, Hydrocatalytic Reagent : sources au complet.

Usage : python3 scripts_tracker/integration/gw2_sources_ambre_runes_v1.py SRC DST

POURQUOI. L'audit signalait ces trois composants comme « seule piste
payante-renouvelable, sans plafond chiffre ». Antoine (04/12) : la page de
l'ambre est capturee depuis longtemps et n'avait jamais ete lue ; la rune et le
reactif n'ont tout simplement pas de limite.

CHUNK OF ANCIENT AMBERGRIS — ressources/wiki/chunk_of_ancient_ambergris.html.
Avant : un placeholder (« Extrait de la section Full material list »), lu par
personne, et le comptoir. SUPPRESSION SIGNALEE du placeholder ; ajouts, tous
lus dans la capture :
  - « Fend off the leviathan » et « Kill the leviathan » : recompense garantie
    (Rewarded by). Antoine en compte au moins trois entre Janthir et Cantha :
    la page en nomme deux, plus deux tournois de peche a chance ;
  - 21 poissonniers : 10 Flawless Fish Fillet l'unite, maitrise Local Legend,
    limite PARTAGEE de 5 par jour ;
  - Daily Catch Merchants : 3 echanges par compte et par jour contre des
    poissons precis ;
  - contenu garanti des gros poissons et des recompenses de peche ;
  - les succes de peche (6 par collection de region) : une fois chacun.
La note dit ce qu'Antoine en dit : pas reperable, mais un volume consequent.

ICY RUNESTONE — capture icy_runestone.html : Rojan le Penitent la vend 1 or
(ou 1 Mystic Runestone), sans limite dans le tableau. Aucune source gratuite
renouvelable : c'est la reponse, donc `free_sources_note`.

HYDROCATALYTIC REAGENT — 5 Research Notes l'unite chez les maitres artisans,
sans limite (Antoine, 04/12) : la seule borne est le stock de notes, qui se
gagnent en decomposant des objets fabriques. `free_sources_note` aussi.
"""
import json
import sys
from pathlib import Path

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
d = json.loads(SRC.read_text(encoding="utf-8"))
cc = d["craft_components"]
CHECKED = "2026-12-04"


def t(fr, en):
    return {"fr": fr, "en": en}


# ── Ambre ─────────────────────────────────────────────────────────────────
AMB = "chunk_of_ancient_ambergris"
REF = "ressources/wiki/chunk_of_ancient_ambergris.html, Acquisition"
a = cc[AMB]
avant = len(a["sources"])
a["sources"] = [s for s in a["sources"] if s.get("type") != "acquire"]
assert len(a["sources"]) == avant - 1, "placeholder attendu"


def src(typ, tip, ref, **extra):
    return {"type": typ, "tip": tip, **extra, "verified": True, "checked": CHECKED, "ref": ref}


a["sources"] = [
    src("event", t("Événements « Fend off the leviathan » et « Kill the leviathan » : ambre garanti à chaque réussite. "
                   "Les tournois de pêche du lac Lutgardis et de Shing Jea peuvent aussi en donner.",
                   "Events 'Fend off the leviathan' and 'Kill the leviathan': ambergris guaranteed on each success. "
                   "The Lake Lutgardis and Shing Jea fishing tournaments may also give some."),
        REF + " (Rewarded by)", free_repeatable=True),
    src("vendor", t("21 poissonniers (Lion's Arch, Rata Sum, Cantha, Janthir…) : 10 Flawless Fish Fillet l'unité. "
                    "Demande la maîtrise Local Legend ; limite commune à tous les poissonniers.",
                    "21 fishmongers (Lion's Arch, Rata Sum, Cantha, Janthir…): 10 Flawless Fish Fillets each. "
                    "Requires the Local Legend mastery; limit shared across all fishmongers."),
        REF + " (Sold by)"),
    src("vendor", t("Daily Catch Merchants (Arborstone, Lowland Shore, Janthir Syntri, Mistburned Barrens) : échange contre des poissons précis, "
                    "limite commune au compte.",
                    "Daily Catch Merchants (Arborstone, Lowland Shore, Janthir Syntri, Mistburned Barrens): exchange for specific fish, "
                    "account-wide limit."),
        REF + " (Daily Catch Merchants)"),
    src("chest", t("Contenu garanti des gros poissons (Beluga, Bluefin Tuna, Oarfish…) et des récompenses de pêche par région.",
                   "Guaranteed contents of big fish (Beluga, Bluefin Tuna, Oarfish…) and regional fishing rewards."),
        REF + " (Contained in, Guaranteed)"),
    src("achievement", t("Succès de pêche : chaque collection de région en donne 6, une seule fois.",
                         "Fishing achievements: each regional collection gives 6, once."),
        REF + " (Achievements)"),
] + a["sources"]
a["note"] = t("Pas repérable sur une carte, mais le volume est conséquent : tous les succès de pêche en donnent, "
              "les gros poissons en contiennent, et les événements de léviathan en donnent à coup sûr. "
              "Il faut juste un peu de collectionnite (Antoine, 04/12). Antoine compte au moins trois événements de léviathan "
              "entre Janthir et Cantha ; la page en nomme deux.",
              "Not something you can spot on a map, but the volume is substantial: every fishing achievement gives some, "
              "big fish contain it, and leviathan events always give it. "
              "It just takes a bit of a collector's streak (Antoine, 04/12). Antoine counts at least three leviathan events "
              "between Janthir and Cantha; the page names two.")
assert "cadence" not in a
a["cadence"] = {"sources": [
    {"label": t("Poissonniers — Flawless Fish Fillet", "Fishmongers — Flawless Fish Fillet"),
     "period": "day", "cap": 5,
     "cost": t("10 Flawless Fish Fillet l'unité, maîtrise Local Legend. Limite commune à tous les poissonniers.",
               "10 Flawless Fish Fillets each, Local Legend mastery. Limit shared across all fishmongers."),
     "verified": True, "checked": CHECKED, "ref": REF + " (Sold by : « share purchase limit of 5 per day »)"},
    {"label": t("Daily Catch Merchants — poissons précis", "Daily Catch Merchants — specific fish"),
     "period": "day", "cap": 3,
     "cost": t("3 échanges par compte et par jour, contre des poissons précis (1 à 2 ambres l'échange).",
               "3 exchanges per account per day, for specific fish (1 to 2 ambergris per exchange)."),
     "verified": True, "checked": CHECKED, "ref": REF + " (Daily Catch Merchants)"},
    {"label": t("Événements de léviathan", "Leviathan events"),
     "period": "day", "cap": None,
     "cost": t("Récompense garantie à chaque réussite ; fréquence non chiffrée.",
               "Guaranteed reward on each success; frequency not quantified."),
     "verified": True, "checked": CHECKED, "ref": REF + " (Rewarded by)"},
]}

# ── Icy Runestone ────────────────────────────────────────────────────────
ir = cc["icy_runestone"]
assert "free_sources_note" not in ir
ir["free_sources_note"] = {
    "fr": "Aucune source gratuite renouvelable : Rojan le Pénitent la vend 1 or (ou 1 Mystic Runestone), sans limite d'achat. "
          "Seule condition : la méta « Breaking the Claw of Jormag » réussie sur la carte.",
    "en": "No free repeatable source: Rojan the Penitent sells it for 1 gold (or 1 Mystic Runestone), with no purchase limit. "
          "Only condition: a successful 'Breaking the Claw of Jormag' meta on the map.",
    "verified": True, "checked": CHECKED,
    "ref": "ressources/wiki/icy_runestone.html (Sold by, aucune limite) ; Antoine 04/12 : « gold flat, pas de limite »",
}

# ── Hydrocatalytic Reagent ───────────────────────────────────────────────
hr = cc["hydrocatalytic_reagent"]
assert "free_sources_note" not in hr
hr["free_sources_note"] = {
    "fr": "Pas de source gratuite directe : achat sans limite chez les maîtres artisans, 5 Research Notes l'unité. "
          "La seule borne est le stock de Research Notes, gagnées en décomposant des objets fabriqués.",
    "en": "No direct free source: unlimited purchase from master craftspeople, 5 Research Notes each. "
          "The only bound is your Research Notes, earned by deconstructing crafted items.",
    "verified": True, "checked": CHECKED,
    "ref": "ressources/wiki/hydrocatalytic_reagent.html (Acquisition) ; Antoine 04/12 : « pas de limite, sinon celle des ressources »",
}

d["_meta"]["last_updated"] = CHECKED
DST.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("ambre : 5 sources ajoutees, placeholder retire, cadence a 3 sources ; runestone et reactif : free_sources_note")
print("ecrit", DST)
