# -*- coding: utf-8 -*-
"""Triumphant Hero's : textes d'etapes alignes sur les captures (16/12/2026).

Le graphe (qty) etait deja juste ; seuls les textes affiches trompaient.
Sources : ressources/wiki/gift_of_war_prosperity.html, gift_of_war_prowess.html,
legendary_war_insight.html, triumphant_heros_breastplate.html (Recipe :
precurseur + Prosperity + Prowess + Dedication), et la page wiki
Triumphant armor (seule source : Triumphant Armor Reward Track).

1. armor_sets.triumphant_hero.upgrade_note : le Legendary War Insight etait
   liste EN PLUS des trois dons ; il est un ingredient du Gift of War Prowess.
2. craft_components.legendary_war_insight : vendeur = Legendary Commander War
   Razor (McM) ou Legendary Retired Commander Burn Razor (Armistice Bastion),
   pas le Skirmish Supervisor.
3. legendaries.triumphant_hero.guide[2] : Prosperity = Gift of Battle + 15
   Mystic Clovers + Condensed Might + Condensed Magic (le Gift of
   Craftsmanship n'y entre pas, le Gift of Battle manquait) ; Prowess detaille.
4. legendaries.triumphant_hero.guide[0] : SUPPRESSION du prerequis
   « WvW Exclusives », absent du wiki (regle : pas de donnee inventee).

Usage : python3 gw2_triumphant_guide_v1.py SRC DST
"""
import json
import sys


def main(src, dst):
    d = json.load(open(src, encoding="utf-8"))

    d["armor_sets"]["triumphant_hero"]["upgrade_note"] = {
        "fr": "Pas de craft MF complexe — amélioration directe de l'armure élevée "
              "Triumphant Hero's à la Forge mystique avec : Gift of War Prosperity + "
              "Gift of War Prowess (qui contient le Legendary War Insight, 1 095 "
              "tickets) + Gift of War Dedication.",
        "en": "No complex MF craft — direct upgrade of Triumphant Hero's ascended "
              "armor in the Mystic Forge with: Gift of War Prosperity + Gift of War "
              "Prowess (which contains the Legendary War Insight, 1,095 tickets) + "
              "Gift of War Dedication.",
    }

    lwi = d["craft_components"]["legendary_war_insight"]
    src0 = lwi["sources"][0]
    assert src0["npc"].startswith("Skirmish Supervisor"), src0["npc"]
    src0["npc"] = ("Legendary Commander War Razor (WvW maps) / "
                   "Legendary Retired Commander Burn Razor (Armistice Bastion)")
    src0["tip"] = {
        "fr": "Achat pour 1 095 WvW Skirmish Claim Tickets (Heart of Thorns requis). "
              "Ingrédient du Gift of War Prowess, un par pièce d'armure légendaire McM.",
        "en": "Purchase for 1,095 WvW Skirmish Claim Tickets (Heart of Thorns "
              "required). Ingredient of the Gift of War Prowess, one per WvW "
              "legendary armor piece.",
    }
    src0["verified"] = True
    src0["checked"] = "2026-12-16"
    src0["ref"] = "ressources/wiki/legendary_war_insight.html, Acquisition"

    g = d["legendaries"]["triumphant_hero"]["guide"]
    assert "WvW Exclusives" in g[0]["fr"], g[0]
    assert "Gift of Craftsmanship" in g[2]["fr"], g[2]
    g[0] = {
        "fr": "Débloquer d'abord le skin Triumphant (T1, exotique) de chaque pièce : "
              "seule source, la piste de récompenses McM Triumphant Armor "
              "(répétable, une Triumphant Armor Box par piste). Condition d'achat "
              "du précurseur de la même pièce.",
        "en": "First unlock the Triumphant skin (T1, exotic) of each piece: the "
              "only source is the repeatable WvW Triumphant Armor reward track "
              "(one Triumphant Armor Box per track). Purchase condition for the "
              "precursor of the same piece.",
    }
    g[2] = {
        "fr": "Gift of War Prowess : Legendary War Insight (1 095 tickets — LE "
              "timegate) + Eldritch Scroll + 50 Obsidian Shards + Cube of "
              "Stabilized Dark Energy. Gift of War Prosperity : Gift of Battle "
              "(piste McM) + 15 Mystic Clovers + Gift of Condensed Might + Gift of "
              "Condensed Magic.",
        "en": "Gift of War Prowess: Legendary War Insight (1,095 tickets — THE "
              "timegate) + Eldritch Scroll + 50 Obsidian Shards + Cube of "
              "Stabilized Dark Energy. Gift of War Prosperity: Gift of Battle "
              "(WvW track) + 15 Mystic Clovers + Gift of Condensed Might + Gift of "
              "Condensed Magic.",
    }

    json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
