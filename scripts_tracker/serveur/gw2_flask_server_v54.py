"""
GW2 Legendary Tracker — Serveur Flask local
============================================
Fait le pont entre le tracker React (Claude.ai) et l'API GW2.
La cle API ne transite jamais par internet — tout reste sur votre machine.

Usage :
    python gw2_flask_server.py
    python gw2_flask_server.py --port 5000
    python gw2_flask_server.py --env         # charge la cle depuis .env
"""

import argparse
import json
import logging
import os
import re
import sys
import requests
from flask import abort, Flask, jsonify, request
from flask_cors import CORS

# ─── Configuration ───────────────────────────────────────────────────────────

DEFAULT_PORT = 5000
GW2_API_BASE = "https://api.guildwars2.com/v2"

# Langues supportées pour les libellés localisés (noms d'items, currencies, achievements)
SUPPORTED_LANGS = {"en", "fr"}
DEFAULT_LANG = "en"

# Langue par défaut du serveur, résolue au démarrage (CLI > .env GW2_LANG > DEFAULT_LANG).
# Un paramètre par requête (?lang= ou header X-Lang) reste prioritaire sur cette valeur.
SERVER_LANG = DEFAULT_LANG

# IDs des currencies dans le wallet GW2
CURRENCY_IDS = {
    "elegy_mosaic":        35,      # vérifié API
    "amalgamated_gemstone": None,   # item, pas currency — dans materials
    "volatile_magic":      45,      # vérifié API
    "mystic_coin":         19976,   # material
    "blood_ruby":          79280,   # Blood Ruby — vérifié /v2/items
    "winterberry":         79899,   # Fresh Winterberry — vérifié materials
    "petrified_wood":      79469,   # Petrified Wood — vérifié materials
    "jade_shard":          80332,   # Jade Shard — vérifié materials
    "fire_orchid":         81127,   # Fire Orchid Blossom — vérifié materials
    "orrian_pearl":        81706,   # Orrian Pearl — vérifié materials
    "skirmish_tickets":    26,      # vérifié API
    "memory_of_battle":    71581,   # Memory of Battle (material) — vérifié API
    "testimony_heroics":   82,      # vérifié API (Castoran Heroics)
    "badge_of_honor":      15,      # vérifié API
    "karma":               2,       # vérifié API
    "gold":                1,       # vérifié API
}

# IDs des materials GW2
MATERIAL_IDS = {
    "mystic_clover":        19675,
    "mystic_coin":          19976,
    "glob_ectoplasm":       19721,
    "obsidian_shard":       19925,
    "amalgamated_gemstone": 74189,
}

# IDs des achievements pour les collections legendaires
ACHIEVEMENT_IDS = {
    "vision_1":        4762,   # Vision I: Awakening — vérifié refs
    "vision_2":        4771,   # Vision II: Farsight — vérifié refs
    "aurora_1":        3522,   # Aurora: Awakening — vérifié refs
    "aurora_2":        3489,   # Aurora II: Empowering — vérifié refs
    "prismatic":       5790,   # Seasons of the Dragons (24 Return meta-achis)
    "coalescence_1":   4035,   # Coalescence I: Unbridled — vérifié API
    "coalescence_2":   4412,   # Coalescence II: The Gift — vérifié API
    "coalescence_3":   4805,   # Coalescence III: Culmination — vérifié API
    "selachi_agaleus":   8869,   # Acquiring Agaleus (24 étapes, précurseur) — vérifié refs
    "selachi_shipwreck": 8880,   # Shipwreck Strand Mastery (requis Gift of Castoran Mastery)
    "selachi_starlit":   9057,   # Starlit Weald Mastery (requis Gift of Castoran Mastery)
    "selachi_diver":     4177,   # Master Diver (étape 4 de la collection Agaleus)
    "eikasia_meta":     8826,   # Incursive Investigation (meta → gants, choix du poids)
    "eikasia_relic":    8823,   # Relic in the Mists (étape 1)
    "eikasia_r1":       8840,   # First Recursion (150 Fractalline Dust)
    "eikasia_r2":       8841,   # Second Recursion (300 Dust cumulés)
    "eikasia_r3":       8835,   # Third Recursion
    "eikasia_working":  8830,   # Working Together (fil conducteur Dust)
    "eikasia_infinite": 8814,   # Infinite Recursion (150 Dust — poids supplémentaires)
    "rune_collector":   7796,   # Legendary Rune Collector (bind 7)
    "sigil_collector":  7788,   # Legendary Sigil Collector (bind 8)
    "relic_components": 7829,   # Legendary Relics: Components (guide des gifts)
    # ── Trinkets (onglet Trinkets, tracker v33) ──
    "ascension_path_1":   2738,   # Path of the Ascension I: The Thrill of Battle — vérifié refs
    "ascension_path_2":   2752,   # Path of the Ascension II: Tapestry of Sacrifice — vérifié refs
    "ascension_path_3":   2725,   # Path of the Ascension III: Monument of Legends — vérifié refs
    "ascension_path_4":   2715,   # Path of the Ascension IV: Hymn of Glory — vérifié refs
    "adinf_1":            2351,   # Ad Infinitum I: Finite Result — vérifié refs
    "adinf_2":            2557,   # Ad Infinitum II: Upper Bound — vérifié refs
    "adinf_3":            2368,   # Ad Infinitum III: Unbound — vérifié refs
    "adinf_4":            2295,   # Legendary Backpack: Ad Infinitum — vérifié refs
    "orrax_experiments":  8761,   # Unknown Nightmares: Experiments in the Shadows — vérifié refs
    "orrax_shadows":      8723,   # Unknown Nightmares: Gift of Shadows — vérifié refs
    "orrax_feast":        8750,   # Unknown Nightmares: Gift of the Feast — vérifié refs
    "orrax_isles":        8743,   # Unknown Nightmares: Gift of the Mistburned Isles — vérifié refs
    "orrax_contained":    8730,   # Unknown Nightmares: Orrax Contained — vérifié refs
    "orrax_final":        8714,   # Legendary Backpack and Glider: Orrax — vérifié refs
    "strife_mists_research": 6933, # Mists Research (prérequis Mistwalker Infusion) — vérifié refs
    "strife_unending":    9244,   # Mists Research: Strife Unending (10 étapes) — vérifié wiki/gw2treasures
    "summer_krait":       9180,   # Helping Hylek: Kill Krait (prérequis Gift of the Hylek) — vérifié refs
    "summer_sungod":      9183,   # Radiance of the Sun God (chaîne Gift of the Hylek) — vérifié refs
    # ── Chaîne du Wayfarer's Henge (Aurora / Draconis Mons) ──
    "henge_3402":         3402,   # The Druid Stone — vérifié refs
    "henge_3445":         3445,   # Awakening the Druid Stone — vérifié refs
    "henge_3447":         3447,   # Sprouting the Druid Stone — vérifié refs
    "henge_3436":         3436,   # A Henge Away from Home — vérifié refs
    # ── Vision : les 6 sous-collections « Visions of… » + les 2 metas ──
    "vis_meta_1":         4762,   # Vision I: Awakening
    "vis_meta_2":         4771,   # Vision II: Farsight
    "vis_istan":          4765,   # Visions of Istan
    "vis_kourna":         4760,   # Visions of Kourna
    "vis_jahai":          4770,   # Visions of Jahai
    "vis_sandswept":      4774,   # Visions of Sandswept Isles
    "vis_thunderhead":    4764,   # Visions of Thunderhead Peaks
    "vis_dragonfall":     4757,   # Visions of Dragonfall
    "vis_brandstone":     4000,   # Brandstone Research (timegate 7 j — prérequis Astral Weapons)
    "vis_astral_purif":   3964,   # Astral Purification (débloque les armes Stellar)
    "vis_ep_lich":        4195,   # « Long Live the Lich » Mastery (Kourna)
    "vis_ep_bug":         4093,   # « A Bug in the System » Mastery (Sandswept)
    "vis_ep_star":        4359,   # « A Star to Guide Us » Mastery (Jahai)
    "vis_ep_allornothing":4544,   # « All or Nothing » Mastery (Thunderhead)
    "vis_ep_wareternal":  4689,   # « War Eternal » Mastery (Dragonfall)
    "vis_elegy":          4376,   # The Convergence of Sorrow I: Elegy (armure Elegy)
    "stella_forge_guard": 9330,   # Forge Guard's Armor Collection (6 skins) — vérifié gw2treasures
    "stella_resin":       9344,   # Glimmering Resin Weapon Collector (17 skins) — vérifié gw2treasures
    "orrax_mistburned_mastery": 8582,  # Mistburned Barrens Mastery (→ Salmon of Knowledge) — vérifié refs
    "orrax_bava_mastery":       8769,  # Bava Nisos Mastery (→ Askur Camping Cookout) — vérifié refs
    "envoy_1":            2646,   # Envoy Armor I: Experimental Armor — vérifié refs
    "envoy_2":            3012,   # Envoy Armor II: Refined Armor — vérifié refs
}

# IDs des 4 pré-collections Aurora + 6 sous-collections Master
# (à vérifier via /debug/achievements si des IDs semblent erronés)
AURORA_ACHIEVEMENT_IDS = {
    "aurora_pre_conspiracy": 3053,   # Conspiracy of Dunces (Bloodstone Fen) — vérifié API
    "aurora_pre_token":      3129,   # Token Collector (Ember Bay) — vérifié API
    "aurora_pre_cin":        3383,   # Cin Business (Lake Doric) — vérifié API
    "aurora_pre_lessons":    3429,   # Lessons Learned (Draconis Mons) — vérifié API
    "aurora_bf":             3500,   # Bloodstone Fen Master — vérifié API
    "aurora_eb":             3529,   # Ember Bay Master — vérifié API
    "aurora_bfr":            3499,   # Bitterfrost Frontier Master — vérifié API
    "aurora_ld":             3491,   # Lake Doric Master — vérifié API
    "aurora_dm":             3547,   # Draconis Mons Master — vérifié API
    "aurora_sl":             3495,   # Siren's Landing Master — vérifié API
    "aurora_1":              3522,   # Aurora: Awakening (méta) — vérifié refs
    "aurora_2":              3489,   # Aurora II: Empowering — vérifié refs
    # Story Masteries LW3 — prérequis pour l'item armure (bit 0) de chaque sous-collection
    "mastery_bf":            3050,   # "Out of the Shadows" Mastery  → Bloodstone Crown
    "mastery_eb":            3123,   # "Rising Flames" Mastery       → Heavy Dragonscale Epaulets
    "mastery_bfr":           3171,   # "A Crack in the Ice" Mastery  → Heavy Glacial Gauntlets
    "mastery_ld":            3348,   # "The Head of the Snake" Mastery → White Mantle Elite Guard Mask
    "mastery_dm":            3442,   # "Flashpoint" Mastery          → Heavy Houndskin Mantle
    "mastery_sl":            3516,   # "One Path Ends" Mastery       → Heavy Mursaat Brogans
}

# IDs wallet/mat pour Warbringer et Coalescence
WARBRINGER_IDS = {
    "tickets":   26,      # Skirmish Claim Tickets (wallet) — vérifié API
    "memory":    71581,    # Memory of Battle (material) — vérifié API
    "badges":    15,      # Badge of Honor (wallet) — vérifié API
    "testimony": 82,      # Testimony of Heroics (wallet) — vérifié API
}
COALESCENCE_IDS = {
    "insights":  70,      # Legendary Insight (wallet) — vérifié API
    "magnetite": 28,      # Magnetite Shard (wallet) — vérifié API
    # Gift of Patience = 100 Magnetite Shard, Gift of Compassion = 150 Legendary Insight
    # Gaeting Crystal (vendor indisponible) et Provisioner Token ne sont plus requis
}

VISION_ACHIEVEMENT_IDS = {
    # Vision I: Awakening — 6 sous-collections "Visions of [map]"
    "vision_istan":             4765,   # Visions of Istan
    "vision_kourna":            4760,   # Visions of Kourna
    "vision_jahai":             4770,   # Visions of Jahai
    "vision_sandswept":         4774,   # Visions of Sandswept Isles
    "vision_thunderhead":       4764,   # Visions of Thunderhead Peaks
    "vision_dragonfall":        4757,   # Visions of Dragonfall
    "vision_1":                 4762,   # Vision I: Awakening (méta)
    # Vision II: Farsight — Convergence of Sorrow
    "vision_convergence_1":     4376,   # The Convergence of Sorrow I: Elegy
    "vision_convergence_2":     4362,   # The Convergence of Sorrow II: Requiem
    "vision_2":                 4771,   # Vision II: Farsight (méta)
    # Requiem Experiments (source Elegy Mosaic — 50 par experiment)
}

OBSIDIAN_ACHIEVEMENT_IDS = {
    # Achievements "Legendary Armor: Astral X" — débloquent l'achat de l'Arcanum du slot chez Lyhr
    "arcanum_head":      7214,   # Astral Thought (boss: Ignaxious)
    "arcanum_shoulders": 7098,   # Astral Bearing (boss: Galene the Seething)
    "arcanum_chest":     7096,   # Astral Heartbeat (boss: Nourys)
    "arcanum_gloves":    7219,   # Astral Grasp (boss: Pherus the Subjugator)
    "arcanum_legs":      7240,   # Astral Stride (boss: Knaebelag the Terror)
    "arcanum_boots":     7051,   # Astral Footprints (boss: Myros the Spiteful)
    # Meta / collections
    "astral_gifts":      7128,   # A Legendary Path: Astral Gifts
    "quality_armor":     7802,   # That's Quality Armor (18 skins)
    "suffused_t2":       8064,   # Tier 2 Legendary Armor: Suffused Obsidian
}


# ── Les cles de collection viennent des sources, plus d'une table tenue a la main
#
# Ces trois tables etaient la QUATRIEME liste cle -> id de succes du projet, a
# cote de `_meta.collection_key_ids` (vide), des `collections[*].id` des sources,
# et de celle du JSX. Elles avaient derive au point de n'avoir plus que deux
# cles communes avec les sources pour Vision, deux pour Aurora, AUCUNE pour
# Obsidian -- d'ou une synchro qui ne reconnaissait plus rien.
#
# On les derive donc des sources, qui font foi. Les tables ci-dessus ne sont pas
# supprimees : elles gardent ce que les sources n'ont pas (les Requiem
# Experiments, les Arcanum d'Obsidienne), et servent de repli si le fichier de
# sources est introuvable. En cas de conflit sur une cle, les sources gagnent.
#
# La reponse porte AUSSI chaque statut sous `str(id)`. Le consommateur cherche
# par cle puis par id : lui donner les deux evite qu'un renommage de cle casse
# a nouveau l'appariement, silencieusement.

def _sources_les_plus_recentes():
    ici = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # racine du depot
    fichiers = [f for f in os.listdir(ici)
                if re.match(r"gw2_sources_v\d+\.json$", f)]
    if not fichiers:
        return None
    dernier = max(fichiers, key=lambda f: int(re.search(r"_v(\d+)", f).group(1)))
    try:
        with open(os.path.join(ici, dernier), encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:  # pragma: no cover
        app.logger.warning("sources illisibles (%s) : %s", dernier, exc)
        return None


def _cles_depuis_sources(cible, defaut):
    """cle -> id de succes pour une cible, depuis les sources ; defaut en repli."""
    data = _SOURCES_CACHE
    if not data:
        return dict(defaut)
    cols = ((data.get("legendaries") or {}).get(cible) or {}).get("collections") or {}
    fusion = dict(defaut)
    for cle, col in cols.items():
        if isinstance(col, dict) and isinstance(col.get("id"), int):
            fusion[cle] = col["id"]
    return fusion


def _toutes_collections(ach_list):
    """Statuts de collection de toutes les cibles des sources, cle et id."""
    data = _SOURCES_CACHE or {}
    index = {}
    for e in (ach_list or []):
        if isinstance(e, dict) and isinstance(e.get("id"), int):
            index[e["id"]] = e
    table = {}
    for leg in (data.get("legendaries") or {}).values():
        if not isinstance(leg, dict):
            continue
        for cle, col in (leg.get("collections") or {}).items():
            if isinstance(col, dict) and isinstance(col.get("id"), int):
                table[cle] = col["id"]
    return _par_cle_et_par_id(table, index)


def _par_cle_et_par_id(table, ach_index):
    """Statuts indexes par cle ET par id, pour que les deux appariements marchent."""
    vide = {"done": False, "current": 0, "max": 0, "bits": []}
    out = {}
    for cle, ach_id in table.items():
        e = ach_index.get(ach_id)
        st = {
            "done": bool(e.get("done", False)) if e else False,
            "current": e.get("current", 0) if e else 0,
            "max": e.get("max", 0) if e else 0,
            "bits": e.get("bits", []) if e else [],
        } if e else dict(vide)
        out[cle] = st
        out[str(ach_id)] = st
    return out


_SOURCES_CACHE = None
_SOURCES_CACHE = _sources_les_plus_recentes()


# ─── App Flask ────────────────────────────────────────────────────────────────

app = Flask(__name__)

# CORS : le serveur n'ecoute que sur la boucle locale (127.0.0.1) et n'est donc
# joignable que depuis cette machine — autoriser toutes les origines ne cree pas
# de surface d'attaque, et evite de maintenir une liste (file://, claude.ai,
# GitHub Pages, serveur local de test...).
CORS(app, origins="*", supports_credentials=False)


# ── La cle API ne doit jamais atterrir dans un journal ────────────────────────
#
# Antoine l'a vu : la cle complete s'affichait en clair dans les logs du serveur.
# Werkzeug journalise la ligne de requete entiere, chaine de requete comprise, et
# le client appelle `/api/achievements/obsidian?key=...`. Il suffit d'un partage
# d'ecran, d'un copier-coller de terminal ou d'un fichier de log pour que la cle
# parte avec.
#
# Deux temps. Le filtre ci-dessous masque `key`, `access_token` et `token` dans
# TOUT ce que le serveur journalise, y compris les traces d'exception qui
# recopient parfois l'URL. Il ne garde que les huit premiers caracteres, assez
# pour reconnaitre quelle cle a servi, pas assez pour s'en servir.
#
# Il masque, il ne corrige pas : la vraie correction est que la cle cesse de
# voyager dans l'URL. Elle a sa place dans un en-tete, qui ne se journalise pas,
# et c'est au client de la poser la -- note au backlog.

_MOTIF_SECRET = re.compile(
    r"((?:access_token|key|token)=)([^&\s\"']{9,})", re.IGNORECASE)


def _masque_secrets(texte):
    return _MOTIF_SECRET.sub(lambda m: f"{m.group(1)}{m.group(2)[:8]}\u2026[masque]", str(texte))


class _FiltreCleApi(logging.Filter):
    def filter(self, record):
        try:
            if isinstance(record.msg, str):
                record.msg = _masque_secrets(record.msg)
            if record.args:
                if isinstance(record.args, dict):
                    record.args = {k: _masque_secrets(v) if isinstance(v, str) else v
                                   for k, v in record.args.items()}
                else:
                    record.args = tuple(_masque_secrets(a) if isinstance(a, str) else a
                                        for a in record.args)
        except Exception:  # un filtre de log ne doit jamais faire tomber le serveur
            pass
        return True


_FILTRE_CLE = _FiltreCleApi()
for _nom in ("werkzeug", "gw2", None):
    logging.getLogger(_nom).addFilter(_FILTRE_CLE)
app.logger.addFilter(_FILTRE_CLE)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    # POST est indispensable : /api/materials/bulk envoie la liste d'ids dans le
    # corps pour ne pas exploser la limite de longueur d'URL. Sans POST ici, le
    # navigateur refuse la requete AU PREFLIGHT — la route Flask n'est jamais
    # atteinte, aucune ligne n'apparait dans le log, et le client ne voit qu'un
    # « Failed to fetch » indistinct d'un serveur eteint.
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-API-Key, X-Lang"
    response.headers["Access-Control-Max-Age"] = "86400"
    return response


# v54 : ce que load_env() a reellement trouve, pour que l'erreur « cle
# manquante » dise OU le serveur a cherche, au lieu d'un 400 muet.
ENV_STATUS = {"chemins": [], "trouve": None, "cle": False}


def _cle_manquante(**extra):
    """Reponse 400 commune quand ni l'en-tete X-API-Key ni le .env ne donnent de cle."""
    if ENV_STATUS["trouve"]:
        cause = f".env lu ({ENV_STATUS['trouve']}) mais GW2_API_KEY vide ou absente"
    elif ENV_STATUS["chemins"]:
        cause = ".env introuvable (cherche dans : " + " ; ".join(ENV_STATUS["chemins"]) + ")"
    else:
        cause = ".env non charge"
    corps = {"error": f"Cle API manquante cote Flask — {cause}",
             "hint": "Verifier le .env a la racine du depot (GW2_API_KEY=...) puis "
                     "relancer start_server.bat depuis ce dossier ; ou envoyer la cle "
                     "en en-tete X-API-Key."}
    corps.update(extra)
    return jsonify(corps), 400


def _cle_entete():
    """v48 (BACKLOG 12 quinquies) : la cle ne voyage plus dans l'URL. Le
    parametre `key` est refuse : il finissait dans l'historique du navigateur
    et dans tout journal que le filtre de masquage ne couvre pas. Seul
    l'en-tete X-API-Key compte (JSX v260), sinon la cle du .env."""
    if request.args.get("key"):
        abort(400, description="Cle API dans l'URL refusee : utiliser l'en-tete X-API-Key.")
    return request.headers.get("X-API-Key")


@app.route("/<path:_any>", methods=["OPTIONS"])
@app.route("/", methods=["OPTIONS"])
def cors_preflight(_any=None):
    """Reponse explicite aux requetes preflight (certains navigateurs les exigent)."""
    return ("", 204)


# ─── Helpers API GW2 ─────────────────────────────────────────────────────────

def get_lang():
    """Résout la langue d'une requête.

    Précédence : ?lang= ou header X-Lang (ponctuel) > SERVER_LANG (défaut serveur,
    lui-même résolu au démarrage via CLI > .env > 'en').
    """
    raw = (request.args.get("lang") or request.headers.get("X-Lang") or "").strip().lower()
    return raw if raw in SUPPORTED_LANGS else SERVER_LANG


def gw2_get(endpoint, api_key, params=None, lang=None):
    """Appel GET vers l'API GW2 avec gestion d'erreur.

    lang : code langue ('en'/'fr') injecté en query param. Pertinent uniquement
    pour les endpoints renvoyant du texte localisé (items, currencies, achievements) ;
    ignoré sans effet par l'API sur les endpoints de données de compte.
    """
    # /v2/masteries et consorts sont publics : envoyer un "Bearer None" les fait
    # echouer. Le header n'est pose que si une cle existe reellement.
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    url = f"{GW2_API_BASE}/{endpoint}"
    if lang:
        params = {**(params or {}), "lang": lang}
    try:
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json(), None
    except requests.exceptions.Timeout:
        return None, "Timeout — l'API GW2 ne repond pas"
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            return None, "Cle API invalide ou permissions insuffisantes"
        if e.response.status_code == 403:
            return None, "Permissions manquantes sur la cle API"
        body = ""
        try:
            body = (e.response.text or "")[:200]
        except Exception:
            pass
        return None, f"Erreur HTTP {e.response.status_code} sur {endpoint}" + (f" — {body}" if body else "")
    except Exception as e:
        return None, f"{type(e).__name__} sur {endpoint} : {e}"


def _aggregate_stocks(wallet_dict, mat_dict, bank_raw, shared_raw, characters_raw):
    """id -> quantite, sur les cinq emplacements ou un stock peut se trouver.

    Portefeuille, stockage materiaux, banque, inventaire partage et sacs des
    personnages. Les monnaies de portefeuille et les objets ne partagent pas
    d'espace d'identifiants, les melanger dans un seul dict est donc sans risque.
    """
    stocks = {}

    def add(item_id, qty):
        if item_id is None or not qty:
            return
        k = str(item_id)
        stocks[k] = stocks.get(k, 0) + qty

    for cid, val in (wallet_dict or {}).items():
        add(cid, val)
    for mid, val in (mat_dict or {}).items():
        add(mid, val)
    for slot in (bank_raw or []):
        if slot:
            add(slot.get("id"), slot.get("count", 0))
    for slot in (shared_raw or []):
        if slot:
            add(slot.get("id"), slot.get("count", 0))
    for char in (characters_raw or []):
        for bag in (char.get("bags") or []):
            if not bag:
                continue
            for slot in (bag.get("inventory") or []):
                if slot:
                    add(slot.get("id"), slot.get("count", 1))
        # v52 : objets PORTES (equipement et onglets d'equipement). Le Mist
        # Band d'Antoine, equipe sur son necro, comptait zero (05/12). Chaque
        # objet physique apparait une fois dans `equipment`, quel que soit le
        # nombre d'onglets qui l'utilisent. Les pieces de l'Armurerie
        # legendaire n'y sont pas des objets : elles sont deja comptees par
        # /v2/account/legendaryarmory, donc exclues.
        for eq in (char.get("equipment") or []):
            if eq and eq.get("location") not in ("LegendaryArmory", "EquippedFromLegendaryArmory"):
                add(eq.get("id"), eq.get("count", 1))
    return stocks


def parse_wallet(wallet_data):
    """Transforme la liste de wallet en dict id→value, en sommant les doublons."""
    result = {}
    for entry in wallet_data:
        if entry:
            result[entry["id"]] = result.get(entry["id"], 0) + entry["value"]
    return result


def parse_materials(materials_data):
    """Transforme la liste de materials en dict id→count, en sommant les doublons."""
    result = {}
    for entry in materials_data:
        if entry and entry.get("count", 0) > 0:
            item_id = entry["id"]
            result[item_id] = result.get(item_id, 0) + entry["count"]
    return result


# ─── Routes ──────────────────────────────────────────────────────────────────



@app.route("/debug/resolve_name")
def resolve_name():
    """
    Recherche un item GW2 par nom et retourne son ID API.
    Query param : q=nom (ex: /debug/resolve_name?q=Auric+Ingot)
    Utilise /v2/items?text= (recherche textuelle GW2 API).
    Pas de clé API requise.
    """
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Parametre q requis. Ex: /debug/resolve_name?q=Auric+Ingot"}), 400

    import urllib.request as ur, urllib.parse as up
    lang = get_lang()

    # Endpoint recherche textuelle GW2 (public, pas de clé)
    search_url = f"https://api.guildwars2.com/v2/items?lang={lang}&input={up.quote(query)}"
    try:
        with ur.urlopen(search_url, timeout=8) as r:
            ids = json.loads(r.read())
        if not ids or not isinstance(ids, list):
            return jsonify({"query": query, "results": [], "note": "Aucun résultat"})
        # Récupérer les détails des 10 premiers
        detail_url = f"https://api.guildwars2.com/v2/items?ids={','.join(str(i) for i in ids[:10])}&lang={lang}"
        with ur.urlopen(detail_url, timeout=8) as r:
            items = json.loads(r.read())
        results = [{"id": it["id"], "name": it["name"], "type": it.get("type",""),
                    "rarity": it.get("rarity",""), "binding": "AccountBound" if "AccountBound" in it.get("flags",[]) else ""}
                   for it in items]
        # Trier : exact match en premier
        results.sort(key=lambda x: (0 if x["name"].lower() == query.lower() else 1, x["name"]))
        return jsonify({"query": query, "count": len(results), "results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/debug/item/<int:item_id>")
def debug_item(item_id):
    """Debug — cherche un item ID dans toutes les sources possibles."""
    import time
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    found = {}

    # Wallet
    wallet, _ = gw2_get("account/wallet", api_key)
    for e in (wallet or []):
        if e and e.get("id") == item_id:
            found["wallet"] = e.get("value", 0)

    # Materials
    mats, _ = gw2_get("account/materials", api_key)
    for e in (mats or []):
        if e and e.get("id") == item_id:
            found["materials"] = e.get("count", 0)

    # Bank
    bank, _ = gw2_get("account/bank", api_key)
    bank_count = sum(s.get("count", 0) for s in (bank or []) if s and s.get("id") == item_id)
    if bank_count: found["bank"] = bank_count

    # Shared inventory
    shared, _ = gw2_get("account/inventory", api_key)
    shared_count = sum(s.get("count", 0) for s in (shared or []) if s and s.get("id") == item_id)
    if shared_count: found["shared_inventory"] = shared_count

    total = sum(found.values())
    return jsonify({"item_id": item_id, "found_in": found, "total": total,
                    "note": "Characters inventory NOT checked (requires extra API calls)"})


@app.route("/debug/prismatic")
def debug_prismatic():
    """Debug — affiche la progression détaillée de Seasons of the Dragons."""
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    ach_data, err = gw2_get("account/achievements", api_key)
    if err:
        return jsonify({"error": err}), 500

    ach = next((a for a in ach_data if a["id"] == 5790), None)
    if not ach:
        return jsonify({"error": "Achievement 5790 non trouvé — pas encore démarré ?"})

    # Récupérer la définition de l'achievement pour voir les bits
    ach_def, _ = gw2_get("achievements/5790", api_key, lang=get_lang())

    return jsonify({
        "progression": ach,
        "definition_bits": ach_def.get("bits", []) if ach_def else [],
        "bits_completed": ach.get("bits", []),
        "current": ach.get("current", 0),
        "max": ach.get("max", 0),
        "done": ach.get("done", False),
    })


@app.route("/debug/achievements")
def debug_achievements():
    """Debug — cherche des achievements par mot-clé dans leur nom."""
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    query = request.args.get("q", "").lower()
    if not api_key:
        return _cle_manquante()
    if not query:
        return jsonify({"error": "Parametre q requis. Ex: /debug/achievements?q=seasons"}), 400

    # Lire la progression du compte
    ach_data, err = gw2_get("account/achievements", api_key)
    if err:
        return jsonify({"error": err}), 500

    lang = get_lang()

    # Chercher les IDs ayant une progression non-nulle (pour limiter les appels)
    ids_with_progress = [str(a["id"]) for a in ach_data if a.get("current", 0) > 0 or a.get("done", False)]

    # Récupérer les noms par batch
    matches = []
    for i in range(0, len(ids_with_progress), 50):
        batch = ids_with_progress[i:i+50]
        items, _ = gw2_get(f"achievements?ids={','.join(batch)}", api_key, lang=lang)
        if items:
            for item in items:
                if query in item.get("name", "").lower() or query in item.get("description", "").lower():
                    prog = next((a for a in ach_data if a["id"] == item["id"]), {})
                    matches.append({
                        "id": item["id"],
                        "name": item["name"],
                        "done": prog.get("done", False),
                        "current": prog.get("current", 0),
                        "max": prog.get("max", 0),
                    })

    matches.sort(key=lambda x: x["name"])
    return jsonify({"query": query, "count": len(matches), "results": matches})


@app.route("/debug/dump")
def debug_dump():
    """
    Dump complet du compte en une passe : wallet, materials, achievements (avec noms), bank.
    Retourne un dict avec 4 sections, chacune exportable comme fichier JSON de référence.
    Usage: /debug/dump  (clé depuis .env ou header X-API-Key)
    """
    import concurrent.futures, time

    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    # ── Fetch en parallèle
    def fetch(ep): return gw2_get(ep, api_key)
    lang = get_lang()

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        fw = ex.submit(fetch, "account/wallet")
        fm = ex.submit(fetch, "account/materials")
        fa = ex.submit(fetch, "account/achievements")
        fb = ex.submit(fetch, "account/bank")

    wallet_raw,   _ = fw.result()
    materials_raw, _ = fm.result()
    ach_raw,      _ = fa.result()
    bank_raw,     _ = fb.result()

    # ── Wallet : toutes currencies avec valeur > 0, enrichies par noms
    wallet_ids = [str(e["id"]) for e in (wallet_raw or []) if e.get("value", 0) > 0]
    currency_names = {}
    for i in range(0, len(wallet_ids), 50):
        batch = ",".join(wallet_ids[i:i+50])
        data, _ = gw2_get(f"currencies?ids={batch}", api_key, lang=lang)
        if data:
            for c in data:
                currency_names[c["id"]] = c.get("name", "?")

    wallet_dump = sorted([
        {"id": e["id"], "name": currency_names.get(e["id"], "?"), "value": e["value"]}
        for e in (wallet_raw or []) if e.get("value", 0) > 0
    ], key=lambda x: x["name"])

    # ── Materials : tous stacks > 0, enrichis par noms
    mat_ids = [str(e["id"]) for e in (materials_raw or []) if e.get("count", 0) > 0]
    mat_names = {}
    for i in range(0, len(mat_ids), 50):
        batch = ",".join(mat_ids[i:i+50])
        data, _ = gw2_get(f"items?ids={batch}", api_key, lang=lang)
        if data:
            for item in data:
                mat_names[item["id"]] = item.get("name", "?")

    materials_dump = sorted([
        {"id": e["id"], "name": mat_names.get(e["id"], "?"), "count": e["count"]}
        for e in (materials_raw or []) if e.get("count", 0) > 0
    ], key=lambda x: x["name"])

    # ── Achievements avec progression, enrichis par noms
    ach_ids = [str(e["id"]) for e in (ach_raw or []) if e.get("current", 0) > 0 or e.get("done")]
    ach_names = {}
    for i in range(0, len(ach_ids), 50):
        batch = ",".join(ach_ids[i:i+50])
        data, _ = gw2_get(f"achievements?ids={batch}", api_key, lang=lang)
        if data:
            for item in data:
                ach_names[item["id"]] = item.get("name", "?")

    achievements_dump = sorted([
        {
            "id": e["id"],
            "name": ach_names.get(e["id"], "?"),
            "done": e.get("done", False),
            "current": e.get("current", 0),
            "max": e.get("max", 0),
        }
        for e in (ach_raw or []) if e.get("current", 0) > 0 or e.get("done")
    ], key=lambda x: x["name"])

    # ── Bank : slots non-null avec count > 0
    bank_item_ids = [str(s["id"]) for s in (bank_raw or []) if s and s.get("count", 0) > 0]
    bank_names = {}
    for i in range(0, len(bank_item_ids), 50):
        batch = ",".join(bank_item_ids[i:i+50])
        data, _ = gw2_get(f"items?ids={batch}", api_key, lang=lang)
        if data:
            for item in data:
                bank_names[item["id"]] = item.get("name", "?")

    bank_dump = sorted([
        {"id": s["id"], "name": bank_names.get(s["id"], "?"), "count": s["count"]}
        for s in (bank_raw or []) if s and s.get("count", 0) > 0
    ], key=lambda x: x["name"])

    return jsonify({
        "_meta": {"generated_at": int(time.time()), "note": "Dump de référence — IDs vérifiés compte réel"},
        "wallet":       wallet_dump,
        "materials":    materials_dump,
        "achievements": achievements_dump,
        "bank":         bank_dump,
    })


@app.route("/debug/reference_dump")
def reference_dump():
    """
    Dump de référence complet (nom/ID) — sans données de compte.
    3 sections :
      - currencies  : tous les IDs wallet via /v2/currencies
      - materials   : tous les items du material storage via /v2/materials (catégories)
      - achievements: tous les achievements structurés par catégorie via /v2/achievements/categories
    Prend ~15-30s (beaucoup de calls API publique).
    """
    import requests as req, concurrent.futures, time

    GW2 = GW2_API_BASE
    lang = get_lang()

    def pub_get(endpoint):
        try:
            sep = "&" if "?" in endpoint else "?"
            r = req.get(f"{GW2}/{endpoint}{sep}lang={lang}", timeout=15)
            return r.json() if r.ok else None
        except Exception:
            return None

    # ── 1. Currencies
    def fetch_currencies():
        data = pub_get("currencies?ids=all")
        if not data:
            return []
        return sorted([
            {"id": c["id"], "name": c.get("name","?"), "description": c.get("description","")}
            for c in data
        ], key=lambda x: x["name"])

    # ── 2. Materials (storage categories → items)
    def fetch_materials():
        # /v2/materials sans params → liste d'IDs de catégories
        cat_ids = pub_get("materials")
        if not cat_ids:
            return []
        # Fetcher les détails des catégories
        batch = ",".join(str(x) for x in cat_ids)
        cats = pub_get(f"materials?ids={batch}")
        if not cats:
            return []
        # Collecter tous les item IDs
        all_ids = []
        cat_map = {}  # item_id → category name
        for cat in cats:
            cat_name = cat.get("name", "?") if isinstance(cat, dict) else "?"
            for iid in (cat.get("items", []) if isinstance(cat, dict) else []):
                iid = iid if isinstance(iid, int) else iid.get("id")
                if iid:
                    all_ids.append(iid)
                    cat_map[iid] = cat_name

        # Enrichir par batch
        items_out = []
        for i in range(0, len(all_ids), 50):
            batch = ",".join(str(x) for x in all_ids[i:i+50])
            items = pub_get(f"items?ids={batch}")
            if items:
                for item in items:
                    items_out.append({
                        "id": item["id"],
                        "name": item.get("name", "?"),
                        "category": cat_map.get(item["id"], "?"),
                        "rarity": item.get("rarity", "?"),
                        "type": item.get("type", "?"),
                    })
        return sorted(items_out, key=lambda x: (x["category"], x["name"]))

    # ── 3. Achievements (par catégorie)
    def fetch_achievements():
        # Récupérer tous les groupes
        groups = pub_get("achievements/groups?ids=all")
        cats_all = pub_get("achievements/categories?ids=all")
        if not cats_all:
            return []

        # Index groupes
        group_map = {}
        if groups:
            for g in groups:
                for cid in g.get("categories", []):
                    group_map[cid] = g.get("name", "?")

        # Collecter tous les achievement IDs par catégorie
        all_ach_ids = []
        ach_cat_map = {}   # ach_id → category name
        ach_group_map = {} # ach_id → group name
        for cat in cats_all:
            cat_name = cat.get("name", "?")
            grp_name = group_map.get(cat["id"], "?")
            for ach in cat.get("achievements", []):
                aid = ach if isinstance(ach, int) else ach.get("id")
                if aid:
                    all_ach_ids.append(aid)
                    ach_cat_map[aid] = cat_name
                    ach_group_map[aid] = grp_name

        # Enrichir par batch (noms)
        ach_out = []
        for i in range(0, len(all_ach_ids), 50):
            batch = ",".join(str(x) for x in all_ach_ids[i:i+50])
            items = pub_get(f"achievements?ids={batch}")
            if items:
                for item in items:
                    ach_out.append({
                        "id": item["id"],
                        "name": item.get("name", "?"),
                        "group": ach_group_map.get(item["id"], "?"),
                        "category": ach_cat_map.get(item["id"], "?"),
                        "description": item.get("requirement", ""),
                    })

        return sorted(ach_out, key=lambda x: (x["group"], x["category"], x["name"]))

    # ── Fetch en parallèle
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        fc = ex.submit(fetch_currencies)
        fm = ex.submit(fetch_materials)
        fa = ex.submit(fetch_achievements)

    currencies   = fc.result()
    materials    = fm.result()
    achievements = fa.result()

    return jsonify({
        "_meta": {
            "generated_at": int(time.time()),
            "note": "Base de référence complète — IDs publics GW2, sans données de compte",
            "counts": {
                "currencies": len(currencies),
                "materials": len(materials),
                "achievements": len(achievements),
            }
        },
        "currencies":   currencies,
        "materials":    materials,
        "achievements": achievements,
    })


@app.route("/debug/achievements/byname")
def debug_achievements_byname():
    """
    Cherche des achievements par nom dans l'API publique GW2 (sans auth).
    Teste une plage d'IDs et filtre par mot-clé.
    Usage: /debug/achievements/byname?q=bloodstone+fen+master&start=3400&end=3600
    """
    import requests as req
    query = request.args.get("q", "").lower()
    start = int(request.args.get("start", 3400))
    end   = int(request.args.get("end",   3600))
    if not query:
        return jsonify({"error": "Parametre q requis"}), 400

    lang = get_lang()
    matches = []
    for i in range(start, end, 50):
        batch = list(range(i, min(i + 50, end)))
        ids_str = ",".join(str(x) for x in batch)
        try:
            r = req.get(f"{GW2_API_BASE}/achievements?ids={ids_str}&lang={lang}", timeout=10)
            if r.ok:
                for item in r.json():
                    name = item.get("name", "")
                    desc = item.get("description", "")
                    if query in name.lower() or query in desc.lower():
                        matches.append({"id": item["id"], "name": name, "description": desc})
        except Exception:
            pass

    matches.sort(key=lambda x: x["id"])
    return jsonify({"query": query, "range": f"{start}-{end}", "count": len(matches), "results": matches})


@app.route("/debug/lw3")
def debug_lw3():
    """Debug — cherche les currencies LW3 par nom dans les materials."""
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    mat_data, err = gw2_get("account/materials", api_key)
    if err:
        return jsonify({"error": err}), 500

    # Récupérer les noms des materials non-zéro
    non_zero_ids = [str(m["id"]) for m in mat_data if m.get("count", 0) > 0]
    lang = get_lang()

    # Chercher par batch de 50
    results = []
    for i in range(0, len(non_zero_ids), 50):
        batch = non_zero_ids[i:i+50]
        items, _ = gw2_get(f"items?ids={','.join(batch)}", api_key, lang=lang)
        if items:
            results.extend(items)

    # Filtrer les currencies LW3 par mots-clés
    keywords = ["winterberry", "petrified", "jade shard", "fire orchid", "lava drop", "orrian pearl", "blood ruby", "unbound magic", "lava"]
    matches = [
        {"id": item["id"], "name": item["name"],
         "count": next((m["count"] for m in mat_data if m["id"] == item["id"]), 0)}
        for item in results
        if any(kw in item["name"].lower() for kw in keywords)
    ]
    matches.sort(key=lambda x: x["name"])
    return jsonify(matches)



@app.route("/debug/wallet")
def debug_wallet():
    """Debug — affiche le wallet avec les noms des currencies."""
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()
    
    wallet_data, err = gw2_get("account/wallet", api_key)
    if err:
        return jsonify({"error": err}), 500

    # Récupérer les noms des currencies
    currency_ids = [str(entry["id"]) for entry in wallet_data if entry["value"] > 0]
    names_data, err2 = gw2_get(f"currencies?ids={','.join(currency_ids[:50])}", api_key, lang=get_lang())
    names = {str(c["id"]): c["name"] for c in (names_data or [])}

    result = [
        {"id": e["id"], "value": e["value"], "name": names.get(str(e["id"]), "?")}
        for e in wallet_data if e["value"] > 0
    ]
    result.sort(key=lambda x: x["name"])
    return jsonify(result)


@app.route("/debug/materials")
def debug_materials():
    """Debug — affiche les materials bruts pour trouver les bons IDs."""
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()
    data, err = gw2_get("account/materials", api_key)
    if err:
        return jsonify({"error": err}), 500
    # Filtrer uniquement les items avec count > 0
    non_zero = [m for m in data if m.get("count", 0) > 0]
    # Chercher spécifiquement l'obsidian
    obsidian = [m for m in data if m.get("id") == 19925]
    return jsonify({"non_zero_count": len(non_zero), "items": non_zero, "obsidian_search": obsidian})


@app.route("/health")
def health():
    """Ping — verifie que le serveur tourne."""
    return jsonify({
        "status": "ok",
        "message": "GW2 Legendary Tracker Server",
        "supported_langs": sorted(SUPPORTED_LANGS),
        "default_lang": DEFAULT_LANG,
        "server_lang": SERVER_LANG,
    })


# ── Table des maitrises ───────────────────────────────────────
# /v2/account/masteries ne rend que des identifiants numeriques et un niveau.
# Les portes du tracker, elles, nomment ce qu'elles exigent ("Rift Repair",
# "Astral Craft"). Il faut donc la table publique /v2/masteries pour relier les
# deux — et elle se recupere a l'execution plutot que d'etre figee dans le
# fichier, sinon la moindre extension la perime en silence.
#
# Point non evident : dans /v2/account/masteries, `level` est un index 0-base
# DANS le tableau `levels` de la piste, pas un rang absolu. Une porte peut donc
# viser soit le nom de la piste, soit le nom d'un de ses paliers — et c'est
# presque toujours un palier, parce que c'est ce que le jeu affiche au joueur.
_MASTERY_TABLE = {"data": None}


def mastery_table():
    """Table publique des maitrises, en anglais, mise en cache pour la session."""
    if _MASTERY_TABLE["data"] is not None:
        return _MASTERY_TABLE["data"]
    raw, err = gw2_get("masteries", None, params={"ids": "all", "lang": "en"})
    if err or not isinstance(raw, list):
        return None
    _MASTERY_TABLE["data"] = raw
    return raw


def unlocked_mastery_names(account_masteries):
    """Noms de maitrises et de paliers effectivement atteints par le compte.

    Renvoie None si la table publique ou les donnees du compte manquent : un
    ensemble vide voudrait dire "aucune maitrise" et fermerait des portes que
    le joueur a en realite franchies.
    """
    table = mastery_table()
    if table is None or not isinstance(account_masteries, list):
        return None
    by_id = {m.get("id"): m for m in table if isinstance(m, dict)}
    names = set()
    for entry in account_masteries:
        if not isinstance(entry, dict):
            continue
        track = by_id.get(entry.get("id"))
        if not track:
            continue
        level = entry.get("level")
        if not isinstance(level, int):
            continue
        # Une piste entamee compte comme debloquee ; chaque palier jusqu'au
        # niveau atteint compte aussi, index 0-base inclus.
        names.add(track.get("name"))
        for i, lv in enumerate(track.get("levels") or []):
            if i <= level and isinstance(lv, dict) and lv.get("name"):
                names.add(lv["name"])
    return sorted(n for n in names if n)


def mastery_levels_by_name(account_masteries):
    """Niveau atteint sur chaque piste, indexe par NOM de piste.

    Une porte donne une piste et un palier ; l'API ne rend qu'un identifiant et
    un niveau. C'est ici qu'on relie les deux, une fois pour toutes, plutot que
    de dependre d'une correspondance de noms de PALIERS — fragile parce qu'un
    palier peut etre renomme sans que la piste bouge.
    """
    table = mastery_table()
    if table is None or not isinstance(account_masteries, list):
        return None
    par_id = {m.get("id"): m for m in table if isinstance(m, dict)}
    out = {}
    for e in account_masteries:
        if not isinstance(e, dict):
            continue
        piste = par_id.get(e.get("id"))
        niveau = e.get("level")
        if piste and piste.get("name") and isinstance(niveau, int):
            # `level` est un index 0-base : le palier affiche en jeu vaut +1.
            out[piste["name"]] = niveau + 1
    return out


def all_mastery_names():
    """Tous les noms connus, pistes et paliers confondus.

    Sert a distinguer « porte fermee » de « nom introuvable » : sans cette
    liste, une faute de frappe dans gate.name se lirait comme un verrou, et
    masquerait une collection que le joueur peut lancer.
    """
    table = mastery_table()
    if table is None:
        return None
    names = set()
    for track in table:
        if not isinstance(track, dict):
            continue
        if track.get("name"):
            names.add(track["name"])
        for lv in track.get("levels") or []:
            if isinstance(lv, dict) and lv.get("name"):
                names.add(lv["name"])
    return sorted(names)


@app.route("/api/progression")
def progression():
    """
    Retourne la progression complete du compte pour tous les legendaires.
    Cle : en-tete X-API-Key, sinon GW2_API_KEY du .env (v48 : plus dans l'URL)
    """
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")

    if not api_key:
        return _cle_manquante()

    result = {}
    errors = []

    # ── Wallet (currencies)
    wallet_raw, err = gw2_get("account/wallet", api_key)
    if err:
        errors.append(f"wallet: {err}")
        wallet_dict = {}
    else:
        wallet_dict = parse_wallet(wallet_raw)

    # ── Materials (mats communs + gemstones)
    materials_raw, err = gw2_get("account/materials", api_key)
    if err:
        errors.append(f"materials: {err}")
        mat_dict = {}
    else:
        mat_dict = parse_materials(materials_raw)

    # ── Compte : le booleen `commander` dit si un tag a ete achete. Le
    # compendium n'etant pas une recette, c'est le seul signal disponible.
    compte_raw, err = gw2_get("account", api_key)
    commander = None
    if err:
        errors.append(f"account: {err}")
    elif isinstance(compte_raw, dict) and isinstance(compte_raw.get("commander"), bool):
        commander = compte_raw["commander"]
    # `access` : les extensions du compte. Le chemin direct le lit depuis le
    # JSX v238 ; ici il manquait, et le test de symetrie des synchros l'a vu —
    # une donnee posee par un seul chemin, c'est un filtre qui marche ou pas
    # selon que le serveur tourne.
    access = (compte_raw.get("access")
              if isinstance(compte_raw, dict) and isinstance(compte_raw.get("access"), list)
              else None)

    # ── Recettes debloquees (pour les feuilles achetees une fois par compte)
    recipes_raw, err = gw2_get("account/recipes", api_key)
    if err:
        errors.append(f"recipes: {err}")
        recipes_list = []
    else:
        recipes_list = recipes_raw if isinstance(recipes_raw, list) else []

    # ── Achievements
    achievements_raw, err = gw2_get("account/achievements", api_key)
    if err:
        errors.append(f"achievements: {err}")
        ach_list = []
    else:
        ach_list = achievements_raw

    # ── Bank (Obsidian Shards sont account-bound, stockés dans le bank)
    bank_raw, err = gw2_get("account/bank", api_key)
    if err:
        errors.append(f"bank: {err}")
        bank_raw = []

    # ── Inventaire partage
    shared_raw, err = gw2_get("account/inventory", api_key)
    if err:
        errors.append(f"shared: {err}")
        shared_raw = []

    # ── Personnages
    # v53 : schema 2019-12-19. Sans lui, l'API renvoie l'ancien format, ou
    # `equipment` ne liste que l'onglet ACTIF : le Mist Band d'Antoine, range
    # dans un autre onglet d'equipement, restait invisible malgre la v52. Avec
    # lui, chaque objet porte `location` (Equipped / Armory / ...LegendaryArmory)
    # et ceux des autres onglets apparaissent, une fois chacun. Les sacs ne
    # changent pas de forme.
    characters_raw, err = gw2_get("characters", api_key,
                                  params={"ids": "all", "v": "2019-12-19T00:00:00.000Z"})
    if err:
        errors.append(f"characters: {err}")
        characters_raw = []

    # v47 (S1, 14/10/2026) : une synchro fait foi, elle doit donc voir TOUTES
    # les reserves. Les stocks par legendaire lisaient `mat_dict`, c'est-a-dire
    # le seul stockage de materiaux : un objet range en banque, dans
    # l'inventaire partage ou dans un sac comptait pour zero. On garde le
    # stockage brut pour l'agregat renvoye sous `stocks`, et `mat_dict` devient
    # le compte complet des OBJETS (stockage + banque + partage + sacs) — les
    # monnaies de portefeuille restent a part, leurs ids ne se melangent pas.
    mat_dict_stockage = mat_dict
    _tous = _aggregate_stocks({}, mat_dict_stockage, bank_raw, shared_raw, characters_raw)
    mat_dict = {int(k): v for k, v in _tous.items()}
    reserves_completes = not any(e.split(":")[0] in ("materials", "bank", "shared", "characters") for e in errors)

    # ── Portes d'eligibilite : maitrises, palier de fractale, extensions
    # Ces trois appels repondent a une seule question : le joueur peut-il
    # LANCER cette collection maintenant ? Sans eux, l'onglet des timegates
    # affiche des collections verrouillees et noie celles qui sont jouables.
    # /v2/account/masteries exige le scope "progression" ; s'il manque, on
    # renvoie None plutot que zero. Un zero se lirait comme "aucune maitrise",
    # et fermerait des portes ouvertes.
    account_raw, err = gw2_get("account", api_key)
    if err:
        errors.append(f"account: {err}")
        account_raw = {}

    masteries_raw, err = gw2_get("account/masteries", api_key)
    mastery_levels, mastery_names = None, None
    if err:
        errors.append(f"masteries: {err} (scope 'progression' requis)")
    else:
        mastery_levels = {
            str(m.get("id")): m.get("level")
            for m in (masteries_raw or []) if isinstance(m, dict) and m.get("id") is not None
        }
        mastery_names = unlocked_mastery_names(masteries_raw)
        if mastery_names is None:
            errors.append("masteries: table publique /v2/masteries indisponible")

    gates = {
        # None signifie "indecidable", jamais "zero". La distinction decide si
        # une collection est masquee ou seulement signalee.
        "fractal_level": account_raw.get("fractal_level") if isinstance(account_raw, dict) else None,
        "access": account_raw.get("access") if isinstance(account_raw, dict) else None,
        "masteries": mastery_levels,
        # Noms resolus : c'est ce que le front compare a gate.name.
        "masteries_unlocked": mastery_names,
        "masteries_all": all_mastery_names(),
        "mastery_levels_by_name": mastery_levels_by_name(masteries_raw),
        "masteries_scope_ok": mastery_levels is not None,
    }

    # ── Construction de la reponse normalisee

    # Currencies Vision
    # Les monnaies par legendaire viennent des sources, plus d'une table ecrite ici
    #
    # `_meta.direct_sync.leg_currency_ids` porte, pour dix-huit cibles, la liste
    # complete cle -> identifiant. Le chemin direct du JSX s'en sert deja ; ici
    # les blocs etaient ecrits a la main et incomplets. Vision n'avait que trois
    # entrees — elegy, gems, vm — sur les DIX que les sources declarent :
    # l'eclat inscrit, la difluorite, le mistonium, la kralkatite, la masse
    # marquee, le quartz et l'encens n'avaient aucune valeur par ce chemin.
    #
    # On derive donc, cible par cible, et les blocs ecrits a la main ne servent
    # plus que de complement pour ce que les sources ne declarent pas encore.
    # Une cle presente des deux cotes est tranchee par les sources.
    def _monnaies(cible, ecrit_a_la_main):
        ids = ((_SOURCES_CACHE or {}).get("_meta", {})
               .get("direct_sync", {}).get("leg_currency_ids", {}) or {}).get(cible) or {}
        out = dict(ecrit_a_la_main)
        for cle, ident in ids.items():
            if not isinstance(ident, int):
                continue
            # Sous 1000 c'est une monnaie de portefeuille, au-dessus un objet.
            out[cle] = (wallet_dict if ident < 1000 else mat_dict).get(ident, 0)
        return out

    vision = _monnaies("vision", {
        "elegy": wallet_dict.get(35, 0),
        "gems":  mat_dict.get(68063, 0),
        "vm":    wallet_dict.get(45, 0),
    })

    # Currencies Aurora (LW3 — dans les materials)
    aurora = _monnaies("aurora", {
        "karma":        wallet_dict.get(2, 0),      # Wayfarer's Henge : 4 200/pierre
        "unbound":      wallet_dict.get(32, 0),     # Unbound Magic : 1 000/pierre
        "gold":         wallet_dict.get(1, 0),      # 1 po/pierre
        "blood_ruby":   mat_dict.get(79280, 0),
        "winterberry":  mat_dict.get(79899, 0),
        "petrified":    mat_dict.get(79469, 0),
        "jade":         mat_dict.get(80332, 0),
        "fire_orchid":  mat_dict.get(81127, 0),
        "orrian":       mat_dict.get(81706, 0),
    })

    # Currencies Conflux (WvW)
    conflux = _monnaies("conflux", {
        "tickets":   wallet_dict.get(26, 0),
        "memory":    mat_dict.get(71581, 0),   # Memory of Battle — material ID 71581
        "jade":      wallet_dict.get(65, 0),   # Testimony of Jade Heroics — recette actuelle (v50 : était 82 par erreur)
        "castoran":  wallet_dict.get(82, 0),   # Testimony of Castoran Heroics — veille patch d'alignement
        "badges":    wallet_dict.get(15, 0),
    })

    # Mats communs — banque + material storage pour les 4
    # (les inventaires de personnages ne sont pas comptés : 1 appel API/perso, hors périmètre)
    def bank_count(item_id):
        return sum(
            slot["count"] for slot in (bank_raw or [])
            if slot and slot.get("id") == item_id
        )
    obsidian_bank = bank_count(19925)  # conservé pour les currencies Obsidian Armor
    # v47 : `mat_dict` compte deja la banque (et le reste) — l'ajouter une
    # seconde fois doublerait le stock.
    common = {
        "clovers":   mat_dict.get(19675, 0),
        "coins":     mat_dict.get(19976, 0),
        "ectos":     mat_dict.get(19721, 0),
        "obsidian":  mat_dict.get(19925, 0),
    }

    # Achievements collections
    ach_dict = {a["id"]: a for a in ach_list}
    achievements = {}
    for key, ach_id in ACHIEVEMENT_IDS.items():
        if ach_id in ach_dict:
            a = ach_dict[ach_id]
            achievements[key] = {
                "done": a.get("done", False),
                "current": a.get("current", 0),
                "max": a.get("max", 0),
                "bits": a.get("bits", []),
            }
        else:
            achievements[key] = {"done": False, "current": 0, "max": 0, "bits": []}

    # Currencies Warbringer (WvW — mêmes sources que Conflux)
    warbringer = _monnaies("warbringer", {
        "tickets": wallet_dict.get(26, 0),
        "memory":  mat_dict.get(71581, 0),
        "badges":  wallet_dict.get(15, 0),
        "jade":     wallet_dict.get(65, 0),   # Testimony of Jade Heroics (recette actuelle) — plus obtenable depuis VoE
        "castoran": wallet_dict.get(82, 0),   # Testimony of Castoran Heroics — veille patch d'alignement
    })

    # Currencies Strife Unending (WvW — accessoire VoE)
    strife_unending = _monnaies("strife_unending", {
        "tickets": wallet_dict.get(26, 0),     # Skirmish Claim Tickets (objectif 3000)
        "clovers": mat_dict.get(19675, 0),     # Mystic Clover (objectif 45)
        "memory":  mat_dict.get(71581, 0),     # Memory of Battle
    })

    # Currencies Endless Summer (anneau VoE — monnaies de carte Castora)
    endless_summer = _monnaies("endless_summer", {
        "sap":     wallet_dict.get(83, 0),     # Aether-Rich Sap (Shipwreck Strand) — objectif 500
        "ducat":   wallet_dict.get(81, 0),     # Antiquated Ducat (Starlit Weald) — objectif 500
        "obsidian": mat_dict.get(19925, 0),    # Obsidian Shard (Gift of Infused Gems ×250)
        "gems":    mat_dict.get(68063, 0),     # Amalgamated Gemstone (×250)
        "clovers": mat_dict.get(19675, 0),     # Mystic Clover (Purified Rift Essences ×10)
    })

    # Currencies Stella Radians (accessoire VoE — karma-intensif)
    stella_radians = _monnaies("stella_radians", {
        "karma":   wallet_dict.get(2, 0),      # Karma — budget ~7M
        "coins":   mat_dict.get(19976, 0),     # Mystic Coin (Mystic Tribute ×250)
        "clovers": mat_dict.get(19675, 0),     # Mystic Clover (Mystic Tribute ×77)
    })

    # Currencies Orrax Manifested (dos JW)
    orrax_manifested = _monnaies("orrax_manifested", {
        "tales":   wallet_dict.get(69, 0),     # Tales of Dungeon Delving (Gift of Ascalon ×500)
        "clovers": mat_dict.get(19675, 0),     # Mystic Clover (Draconic Tribute ×38)
        "oblige":  wallet_dict.get(76, 0),     # Ursus Oblige (achats vendeurs JW — indicatif)
    })

    # Currencies Ad Infinitum (dos fractales)
    ad_infinitum = _monnaies("ad_infinitum", {
        "pages":    mat_dict.get(73834, 0),    # Fractal Research Page (28/collection, 112 au total)
        "energy":   mat_dict.get(71994, 0),    # Ball of Dark Energy
        "relics":   wallet_dict.get(7, 0),     # Fractal Relic (Gift of Ascension ×500 + achats collections)
        "pristine": wallet_dict.get(24, 0),    # Pristine Fractal Relic (achats BUY-2046 ×50)
        "clovers":  mat_dict.get(19675, 0),    # Mystic Clover (Gift of Fortune ×77)
        "coins":    mat_dict.get(19976, 0),    # Mystic Coin (Gift of Fortune ×250)
    })

    # Currencies Perfected Envoy (armure raids — coûts par pièce dynamiques côté front)
    perfected_envoy = _monnaies("perfected_envoy", {
        "li":          wallet_dict.get(70, 0),   # Legendary Insight (25/pièce, +25 Insignia sets suivants)
        "shards":      mat_dict.get(19925, 0),   # Obsidian Shard (50/pièce)
        "clovers":     mat_dict.get(19675, 0),   # Mystic Clover (15/pièce)
        "provisioner": wallet_dict.get(29, 0),   # Provisioner Token (50/pièce)
    })

    # Currencies Triumphant Hero (armure McM — coûts par pièce dynamiques côté front)
    triumphant_hero = _monnaies("triumphant_hero", {
        "tickets": wallet_dict.get(26, 0),     # Skirmish Claim Tickets (~1313/pièce, 7880/set)
        "memory":  mat_dict.get(71581, 0),     # Memory of Battle (500/pièce, 3000/set)
        "clovers": mat_dict.get(19675, 0),     # Mystic Clover (15/pièce)
    })

    # Currencies Ardent Glorious (armure PvP — coûts par pièce dynamiques côté front)
    ardent_glorious = _monnaies("ardent_glorious", {
        "shards":  wallet_dict.get(33, 0),     # Ascended Shards of Glory (3200/set)
        "tickets": wallet_dict.get(30, 0),     # PvP League Ticket (300/set, cap ~120/saison)
        "clovers": mat_dict.get(19675, 0),     # Mystic Clover (15/pièce)
    })

    # Currencies Coalescence (Raids)
    coalescence = _monnaies("coalescence", {
        "insights":  wallet_dict.get(70, 0),   # Legendary Insight
        "magnetite": wallet_dict.get(28, 0),   # Magnetite Shard (W1-4)
        "coins":     mat_dict.get(19976, 0),   # Mystic Coin (Mystic Tribute ×250)
    })

    # Currencies T6 (onglet Matériaux T6)
    t6 = {
        "blood":   mat_dict.get(24295, 0),   # Vial of Powerful Blood
        "venom":   mat_dict.get(24283, 0),   # Powerful Venom Sac
        "totem":   mat_dict.get(24300, 0),   # Elaborate Totem
        "dust":    mat_dict.get(24277, 0),   # Pile of Crystalline Dust
        "claw":    mat_dict.get(24351, 0),   # Vicious Claw
        "bone":    mat_dict.get(24358, 0),   # Ancient Bone
        "fang":    mat_dict.get(24357, 0),   # Vicious Fang
        "scale":   mat_dict.get(24289, 0),   # Armored Scale
        "volatile": wallet_dict.get(45, 0),  # Volatile Magic
        "ice":     mat_dict.get(92272, 0),   # Eternal Ice Shard (item, pas wallet)
    }

    # Currencies Armes gen3 (tracker Armes)
    weapons_gen3 = {
        "antique":    mat_dict.get(96978, 0),   # Antique Summoning Stone (vérifié ref — pas 91024)
        "runestones": mat_dict.get(96722, 0),   # Jade Runestone (vérifié ref — pas 97264)
        "lodestones": mat_dict.get(92687, 0),   # Amalgamated Draconic Lodestone
        "clovers":    mat_dict.get(19675, 0),
        "notes":      wallet_dict.get(61, 0),   # Research Note
    }

    # Currencies Upgrades légendaires (runes/sigils/relique)
    upgrades = _monnaies("upgrades", {
        "provisioner": wallet_dict.get(29, 0),
        "lucent":      mat_dict.get(89140, 0),   # Lucent Mote
        "lucent_pile": mat_dict.get(89271, 0),   # Pile of Lucent Crystal
        "clovers":     mat_dict.get(19675, 0),
        "ectos":       mat_dict.get(19721, 0),
        "charm_bril":  mat_dict.get(89103, 0),   # Charm of Brilliance (50/rune)
        "charm_pot":   mat_dict.get(89258, 0),   # Charm of Potence (50/rune)
        "charm_skill": mat_dict.get(89216, 0),   # Charm of Skill (50/rune)
        "sym_ctrl":    mat_dict.get(89098, 0),   # Symbol of Control (75/sigil)
        "sym_enh":     mat_dict.get(89141, 0),   # Symbol of Enhancement (75/sigil)
        "sym_pain":    mat_dict.get(89182, 0),   # Symbol of Pain (75/sigil)
    })

    # Currencies Selachimorpha (VoE)
    selachimorpha = _monnaies("selachimorpha", {
        "notes":   wallet_dict.get(61, 0),   # Research Note (wallet)
        "unusual": wallet_dict.get(62, 0),   # Unusual Coin (monnaie maps VoE)
        "clovers": mat_dict.get(19675, 0),
        "shards":  mat_dict.get(19925, 0),   # v47 : banque deja comprise
    })

    # Currencies Obsidian Armor (SotO — essences Rift converties wallet juin 2025)
    obsidian_armor = _monnaies("obsidian", {
        "fine":        wallet_dict.get(78, 0),   # Fine Rift Essence — wallet ID 78
        "masterwork":  wallet_dict.get(80, 0),   # Masterwork Rift Essence — wallet ID 80 (79=Rare !)
        "rare":        wallet_dict.get(79, 0),   # Rare Rift Essence — wallet ID 79
        "amalgamated": mat_dict.get(100081, 0),
        "provisioner": wallet_dict.get(29, 0),
        "clovers":     mat_dict.get(19675, 0),
        "shards":      mat_dict.get(19925, 0),   # v47 : banque deja comprise
        "ectos":       mat_dict.get(19721, 0),
    })

    # Prismatic — progression achievement Seasons of the Dragons
    # Mapping exact : bit → achievement ID de la map correspondante
    PRISMATIC_BIT_MAP = [
        (0,  5773, "Return to Dry Top 1"),
        (1,  5804, "Return to Dry Top 2"),
        (2,  5829, "Return to Silverwastes 1"),
        (3,  5758, "Return to Silverwastes 2"),
        (4,  5742, "Return to Bloodstone Fen"),
        (5,  5743, "Return to Ember Bay"),
        (6,  5779, "Return to Bitterfrost Frontier"),
        (7,  5756, "Return to Lake Doric"),
        (8,  5751, "Return to Draconis Mons"),
        (9,  5748, "Return to Siren's Landing"),
        (10, 5948, "Return to the Domain of Istan"),
        (11, 5884, "Return to the Sandswept Isles"),
        (12, 6005, "Return to the Domain of Kourna"),
        (13, 5901, "Return to Jahai Bluffs"),
        (14, 6023, "Return to Thunderhead Peaks"),
        (15, 5995, "Return to Dragonfall"),
        (16, 5888, "Return to Grothmar Valley"),
        (17, 5991, "Return to Bjora Marches 1"),
        (18, 6024, "Return to Bjora Marches 2"),
        (19, 5886, "Return to the Eye of the North"),
        (20, 5869, "Return to Drizzlewood Coast 1"),
        (21, 5926, "Return to Drizzlewood Coast 2"),
        (22, 5861, "Return to the Dragonstorm"),
        (23, None, "Return to Champions"),  # ID à confirmer
    ]

    prismatic_ach = ach_dict.get(5790, {})
    bits = prismatic_ach.get("bits", [])

    # Tiers basés sur le vrai mapping
    tier_ranges = {
        "tier1": [0, 1, 2, 3],           # LW S2 : Dry Top 1&2, Silverwastes 1&2
        "tier2": [4, 5, 6, 7, 8, 9],     # LW S3 : Bloodstone Fen, Ember Bay, Bitterfrost, Lake Doric, Draconis Mons, Siren's Landing
        "tier3": [10, 11, 12, 13, 14, 15], # LW S4 : Istan, Sandswept, Kourna, Jahai, Thunderhead, Dragonfall
        "tier4": [16, 17, 18, 19, 20, 21, 22, 23],  # Icebrood : Grothmar, Bjora 1&2, EotN, Drizzlewood 1&2, Dragonstorm, Champions
    }

    # Progression par map individuelle
    map_progress = {}
    for bit, ach_id, name in PRISMATIC_BIT_MAP:
        if ach_id and ach_id in ach_dict:
            a = ach_dict[ach_id]
            map_progress[bit] = {
                "name": name,
                "done": a.get("done", False),
                "current": a.get("current", 0),
                "max": a.get("max", 0),
            }
        else:
            map_progress[bit] = {
                "name": name,
                "done": bit in bits,
                "current": 1 if bit in bits else 0,
                "max": 1,
            }

    tier_status = {}
    for tier, bit_list in tier_ranges.items():
        completed = sum(1 for b in bit_list if b in bits)
        tier_status[tier] = {
            "completed": completed,
            "total": len(bit_list),
            "done": completed == len(bit_list),
        }

    prismatic_progress = {
        "return_completed": len(bits),
        "return_max":       24,
        "done":             prismatic_ach.get("done", False),
        "bits_raw":         bits,
        "tiers":            tier_status,
        "maps":             map_progress,
    }

    # Personnages niveau 80
    chars_80 = []
    for char in (characters_raw or []):
        if char.get("level") == 80:
            chars_80.append({
                "name": char.get("name"),
                "profession": char.get("profession"),
                "crafting": [
                    {"discipline": c["discipline"], "rating": c["rating"], "active": c.get("active", False)}
                    for c in char.get("crafting", [])
                ],
            })

    result = {
        "currencies": {
            "vision":       vision,
            "aurora":       aurora,
            "conflux":      conflux,
            "warbringer":   warbringer,
            "strife_unending": strife_unending,
            "endless_summer": endless_summer,
            "stella_radians": stella_radians,
            "orrax_manifested": orrax_manifested,
            "ad_infinitum": ad_infinitum,
            "perfected_envoy": perfected_envoy,
            "triumphant_hero": triumphant_hero,
            "ardent_glorious": ardent_glorious,
            "coalescence":  coalescence,
            "obsidian":     obsidian_armor,
            "selachimorpha": selachimorpha,
            "upgrades":     upgrades,
            "weapons":      weapons_gen3,
            "t6":           t6,
        },
        "common": common,
        "achievements": achievements,
        "prismatic":    prismatic_progress,
        "characters_80": chars_80,
        "errors": errors,
        # Inventaire brut agrege, id -> quantite, tous emplacements confondus.
        # Il existe parce que l'onglet Grand total maintenait son propre stock via
        # une seconde route : deux systemes pour un meme joueur et une meme cle.
        # Une seule requete, une seule verite.
        "stocks": _aggregate_stocks(wallet_dict, mat_dict_stockage, bank_raw, shared_raw, characters_raw),
        "_reserves_completes": reserves_completes,
        # Instantane complet des succes du compte, id -> etat. Il manquait :
        # le client ne pouvait donc rafraichir l'etat des sous-succes d'un meta
        # qu'en repassant par l'API directe, ce qui exige une cle saisie dans
        # l'interface. Avec Flask et sa cle .env, la liste restait figee.
        "_sub_status": {
            str(e["id"]): {
                "done": e.get("done") is True,
                "current": e.get("current", 0),
                "max": e.get("max", 0),
            }
            # ach_list, et non ach_raw : ce dernier appartient a une autre route.
            for e in (ach_list or [])
        },
        # Statuts de collection de TOUTES les cibles, indexes par cle ET par id.
        #
        # Le front s'en sert pour une regle simple : une etape de collection qui
        # porte un `component` rend ce composant inutile une fois validee -- les
        # six armes Astral faites, leurs 3 000 kralkatite disparaissent du total.
        # Par le chemin direct, cette table est derivee des sources depuis la
        # v229 du JSX. Par Flask, elle n'existait pas : seules Aurora, Vision et
        # Obsidian avaient leur route dediee, donc les vingt etapes d'Orrax qui
        # portent un `component` ne rendaient jamais rien. Meme regle, deux
        # chemins, un seul des deux la connaissait.
        #
        # `_sub_status` ne pouvait pas servir : il laisse tomber les `bits`, et
        # une collection partiellement faite se juge bit par bit.
        "_collections": {"all": _toutes_collections(ach_list)},
        # Portes lisibles par le front : il compare gate.value au palier de
        # fractale, gate.name aux maitrises, gate.name aux extensions.
        "_gates": gates,
        # Recettes debloquees sur le compte. Elles servent a cocher toutes
        # seules les feuilles « Recipe: Gift of … », achetees une fois pour le
        # compte : le front confronte cette liste aux recettes que
        # /v2/recipes/search associe a chaque don.
        #
        # Ajoute ici parce que les deux chemins de synchro doivent rendre la
        # meme chose (ROUTES.md). Le front sait le faire seul depuis la v220,
        # mais avec la cle qu'il detient — or elle est vide chez qui passe par
        # Flask, dont la cle vit dans le .env. Sans cette ligne, la detection
        # marchait en synchro directe et pas en Flask.
        "_recipes": recipes_list,
        # Tag de commandant achete ? `null` quand l'appel echoue : une porte
        # inconnue n'est pas une porte fermee (ROUTES.md).
        "_commander": commander,
        "_access": access,
    }

    return jsonify(result)




@app.route("/api/materials/bulk", methods=["GET", "POST"])
def materials_bulk():
    """
    Agrège wallet + material storage + bank pour une liste d'apiIds.
    Query param : ids=19675,19721,... (virgule-séparés)
    Retourne : {"stocks": {"19675": 42, "19721": 1250, ...}, "synced_at": <unix_ts>}
    """
    import time, concurrent.futures

    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    # Accepter ids en GET query param ou en POST JSON body
    if request.method == "POST":
        body = request.get_json(silent=True) or {}
        raw_ids = ",".join(str(i) for i in body.get("ids", []))
    else:
        raw_ids = request.args.get("ids", "")
    if not raw_ids:
        return jsonify({"error": "Parametre ids requis (GET: ?ids=x,y ou POST: {ids:[x,y]})"}), 400

    requested = set()
    for s in raw_ids.split(","):
        s = s.strip()
        if s.isdigit():
            requested.add(int(s))

    if not requested:
        return jsonify({"error": "Aucun ID valide"}), 400

    # Fetch en parallèle : wallet + materials + bank
    results = {}
    errors = []

    def fetch_wallet():
        data, err = gw2_get("account/wallet", api_key)
        return ("wallet", data, err)

    def fetch_materials():
        data, err = gw2_get("account/materials", api_key)
        return ("materials", data, err)

    def fetch_bank():
        data, err = gw2_get("account/bank", api_key)
        return ("bank", data, err)

    def fetch_shared():
        data, err = gw2_get("account/inventory", api_key)
        return ("shared", data, err)

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(fetch_wallet), ex.submit(fetch_materials), ex.submit(fetch_bank), ex.submit(fetch_shared)]
        for f in concurrent.futures.as_completed(futures):
            source, data, err = f.result()
            if err:
                errors.append(f"{source}: {err}")
            else:
                results[source] = data

    stocks = {}  # apiId (str) → qty

    # Wallet : currency ids
    for entry in (results.get("wallet") or []):
        if entry and entry.get("id") in requested:
            sid = str(entry["id"])
            stocks[sid] = stocks.get(sid, 0) + entry.get("value", 0)

    # Materials storage
    for entry in (results.get("materials") or []):
        if entry and entry.get("id") in requested:
            sid = str(entry["id"])
            stocks[sid] = stocks.get(sid, 0) + entry.get("count", 0)

    # Bank (slots peuvent être null)
    for slot in (results.get("bank") or []):
        if slot and slot.get("id") in requested:
            sid = str(slot["id"])
            stocks[sid] = stocks.get(sid, 0) + slot.get("count", 0)

    # Shared inventory slots
    for slot in (results.get("shared") or []):
        if slot and slot.get("id") in requested:
            sid = str(slot["id"])
            stocks[sid] = stocks.get(sid, 0) + slot.get("count", 0)

    return jsonify({
        "stocks": stocks,
        "synced_at": int(time.time()),
        "errors": errors,
        "requested_count": len(requested),
        "found_count": len(stocks),
    })


@app.route("/api/achievements/aurora")
def aurora_achievements():
    """
    Retourne la progression des collections Aurora (pré-collections + sous-collections Master + Aurora I/II).
    Retourne un dict { key: { done, current, max, bits } } pour chaque collection dans AURORA_ACHIEVEMENT_IDS.
    """
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    ach_raw, err = gw2_get("account/achievements", api_key)
    if err:
        # Sans cette ligne, le terminal n'affiche qu'un « 500 » muet et la raison
        # reste dans un corps de reponse que personne ne lit.
        app.logger.error("achievements/aurora -> %s", err)
        return jsonify({"error": err, "endpoint": "account/achievements"}), 500

    # Index par ID
    ach_index = {}
    for entry in (ach_raw or []):
        ach_index[entry["id"]] = entry

    result = {}
    result = _par_cle_et_par_id(_cles_depuis_sources("aurora", AURORA_ACHIEVEMENT_IDS), ach_index)

    return jsonify(result)


@app.route("/api/achievements/vision")
def vision_achievements():
    """
    Retourne la progression des collections Vision (Visions of [map] + Convergence of Sorrow + Requiem Experiments).
    Retourne un dict { key: { done, current, max, bits } } pour chaque entrée dans VISION_ACHIEVEMENT_IDS.
    """
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    ach_raw, err = gw2_get("account/achievements", api_key)
    if err:
        # Sans cette ligne, le terminal n'affiche qu'un « 500 » muet et la raison
        # reste dans un corps de reponse que personne ne lit.
        app.logger.error("achievements/aurora -> %s", err)
        return jsonify({"error": err, "endpoint": "account/achievements"}), 500

    ach_index = {}
    for entry in (ach_raw or []):
        ach_index[entry["id"]] = entry

    result = {}
    result = _par_cle_et_par_id(_cles_depuis_sources("vision", VISION_ACHIEVEMENT_IDS), ach_index)

    return jsonify(result)


@app.route("/api/achievements/obsidian")
def obsidian_achievements():
    """
    Progression des achievements Obsidian Armor (6 Arcanum "Astral X" + collections).
    Retourne { key: { done, current, max, bits } } pour chaque entrée dans OBSIDIAN_ACHIEVEMENT_IDS.
    """
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    ach_raw, err = gw2_get("account/achievements", api_key)
    if err:
        # Sans cette ligne, le terminal n'affiche qu'un « 500 » muet et la raison
        # reste dans un corps de reponse que personne ne lit.
        app.logger.error("achievements/aurora -> %s", err)
        return jsonify({"error": err, "endpoint": "account/achievements"}), 500

    ach_index = {}
    for entry in (ach_raw or []):
        ach_index[entry["id"]] = entry

    result = {}
    result = _par_cle_et_par_id(_cles_depuis_sources("obsidian", OBSIDIAN_ACHIEVEMENT_IDS), ach_index)

    return jsonify(result)


@app.route("/api/achievements/status")
def achievements_status():
    """
    Statut de complétion pour une liste arbitraire d'IDs d'achievements.
    Params : ids=1,2,3 (max 200). Retourne { id: { done, current, max } }.
    Sert aux méta-achievements (masteries de cartes) dont les étapes sont
    d'autres achievements et non des bits.
    """
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()
    ids_param = request.args.get("ids", "")
    try:
        wanted = [int(x) for x in ids_param.split(",") if x.strip()][:200]
    except ValueError:
        return jsonify({"error": "ids invalides"}), 400
    if not wanted:
        return jsonify({})
    ach_raw, err = gw2_get("account/achievements", api_key)
    if err:
        # Sans cette ligne, le terminal n'affiche qu'un « 500 » muet et la raison
        # reste dans un corps de reponse que personne ne lit.
        app.logger.error("achievements/aurora -> %s", err)
        return jsonify({"error": err, "endpoint": "account/achievements"}), 500
    idx = {e["id"]: e for e in (ach_raw or [])}
    result = {}
    for i in wanted:
        e = idx.get(i)
        result[str(i)] = {
            "done":    e.get("done", False) if e else False,
            "current": e.get("current", 0) if e else 0,
            "max":     e.get("max", 0) if e else 0,
        }
    return jsonify(result)


@app.route("/api/legendaryarmory")
def legendary_armory():
    """Proxy vers /v2/account/legendaryarmory — clé reste côté machine."""
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return _cle_manquante()

    data, err = gw2_get("account/legendaryarmory", api_key)
    if err:
        return jsonify({"error": err}), 500

    return jsonify(data)


@app.route("/api/validate")
def validate_key():
    """Valide une cle API sans charger toutes les donnees."""
    api_key = _cle_entete()
    if not api_key:
        return jsonify({"valid": False, "error": "Cle manquante"}), 400

    data, err = gw2_get("account", api_key)
    if err:
        return jsonify({"valid": False, "error": err}), 401

    return jsonify({
        "valid": True,
        "account_name": data.get("name"),
        "world": data.get("world"),
    })


# ─── Entrypoint ──────────────────────────────────────────────────────────────

def _annonce_identite_cle():
    """Dit a qui appartient la cle reellement utilisee, et ce qu'elle permet.

    Sans ca, une cle valide mais sous-portee echoue en 403 sur les endpoints
    qui exigent 'inventories' (legendaryarmory, bank, materials) pendant que
    /api/progression repond 200 en mode degrade -- panne quasi invisible.
    """
    cle = os.environ.get("GW2_API_KEY")
    if not cle:
        return
    try:
        r = requests.get(f"{GW2_API_BASE}/tokeninfo",
                         headers={"Authorization": f"Bearer {cle}"}, timeout=5)
        if r.status_code != 200:
            print(f"[GW2] ATTENTION : la cle du .env est refusee (HTTP {r.status_code})")
            return
        info = r.json()
        perms = set(info.get("permissions") or [])
        print(f"[GW2] Cle « {info.get('name')} » — scopes : {', '.join(sorted(perms))}")
        # /v2/account/legendaryarmory exige account + unlocks + inventories
        # (wiki API:2/account/legendaryarmory). 'unlocks' manquait ici : une cle
        # portant inventories passait le controle et prenait quand meme un 403
        # sur l'armurerie, sans que rien ne l'annonce.
        requis = {"account", "progression", "inventories", "unlocks"}
        manquants = requis - perms
        if manquants:
            print(f"[GW2] ATTENTION : scope(s) manquant(s) : {', '.join(sorted(manquants))} "
                  f"— l'armurerie et les stocks (banque/materiaux) repondront 403")
    except Exception as e:
        print(f"[GW2] Identite de la cle non verifiee ({type(e).__name__})")


def load_env():
    """Charge automatiquement le .env depuis le dossier du .exe ou du script."""
    if getattr(sys, 'frozen', False):
        # v54 : le .exe vit dans dist\ alors que le .env est a la racine du
        # depot. On cherche a cote du .exe, puis un cran au-dessus.
        exe_dir = os.path.dirname(sys.executable)
        candidats = [exe_dir, os.path.dirname(exe_dir)]
    else:
        candidats = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
    ENV_STATUS["chemins"] = [os.path.join(c, ".env") for c in candidats]
    env_path = next((p for p in ENV_STATUS["chemins"] if os.path.exists(p)), ENV_STATUS["chemins"][0])
    if os.path.exists(env_path):
        ENV_STATUS["trouve"] = env_path
        # setdefault etait applique DANS la boucle : la PREMIERE occurrence
        # d'une cle gagnait, et toute ligne corrigee ajoutee plus bas dans le
        # meme fichier etait ignoree en silence. On lit le fichier d'abord
        # (derniere occurrence gagnante, comme tout .env), on signale les
        # doublons, puis on applique -- setdefault ne joue plus qu'entre le
        # fichier et l'environnement systeme, ce qui reste le comportement
        # voulu.
        valeurs, doublons = {}, []
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    k, v = k.strip(), v.strip()
                    if k in valeurs and valeurs[k] != v:
                        doublons.append(k)
                    valeurs[k] = v
        for k, v in valeurs.items():
            systeme = os.environ.get(k)
            if systeme is not None and not systeme.strip():
                # v54 : une variable systeme VIDE bloquait setdefault en silence
                # (aucun avertissement, cle vide, 400 sur toutes les routes).
                print(f"[GW2] ATTENTION : {k} existe dans l'environnement systeme mais "
                      f"est vide — ignoree, la valeur du .env est utilisee")
                os.environ[k] = v
                continue
            if systeme and systeme != v:
                print(f"[GW2] ATTENTION : {k} existe deja dans l'environnement "
                      f"systeme — c'est CETTE valeur qui est utilisee, pas celle du .env")
            os.environ.setdefault(k, v)
        for k in dict.fromkeys(doublons):
            print(f"[GW2] ATTENTION : {k} est defini plusieurs fois dans le .env "
                  f"avec des valeurs differentes — la DERNIERE est retenue")
        ENV_STATUS["cle"] = bool((os.environ.get("GW2_API_KEY") or "").strip())
        if ENV_STATUS["cle"]:
            print(f"[GW2] Cle API chargee depuis {env_path}")
            _annonce_identite_cle()
        else:
            print(f"[GW2] ATTENTION : {env_path} lu, mais GW2_API_KEY y est vide ou absente "
                  f"— toutes les routes /api repondront 400")
    else:
        print(f"[GW2] Pas de .env trouve (cherche dans : {' ; '.join(ENV_STATUS['chemins'])}) "
              f"— cle API a passer via le tracker")


def resolve_server_lang(cli_lang):
    """Résout la langue par défaut du serveur : CLI > .env GW2_LANG > 'en'.

    .env est déjà chargé dans os.environ par load_env() (y compris pour le .exe gelé,
    où le .env est lu à côté de l'exécutable). Une valeur non supportée → fallback 'en'.
    """
    raw = (cli_lang or os.environ.get("GW2_LANG") or "").strip().lower()
    if raw in SUPPORTED_LANGS:
        return raw
    if raw:
        print(f"[GW2] Langue '{raw}' non supportee — fallback '{DEFAULT_LANG}'")
    return DEFAULT_LANG


def main():
    global SERVER_LANG

    load_env()  # Toujours charger .env au démarrage (inclut GW2_LANG si présent)

    parser = argparse.ArgumentParser(description="GW2 Legendary Tracker Server")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Port d'ecoute (defaut: 5000)")
    parser.add_argument("--lang", choices=sorted(SUPPORTED_LANGS), default=None,
                        help="Langue par defaut des libelles (en/fr). Defaut: GW2_LANG du .env, sinon en")
    parser.add_argument("--env", action="store_true", help="(obsolete, .env charge automatiquement)")
    args = parser.parse_args()

    SERVER_LANG = resolve_server_lang(args.lang)

    print("=" * 50)
    print("  GW2 Legendary Tracker Server")
    print(f"  Ecoute sur : http://localhost:{args.port}")
    print(f"  Langue     : {SERVER_LANG}  (override par requete: ?lang=fr)")
    print(f"  Test       : http://localhost:{args.port}/health")
    print("  Arret      : Ctrl+C ou fermer la fenetre")
    print("=" * 50)

    app.run(host="127.0.0.1", port=args.port, debug=False)


@app.errorhandler(Exception)
def _unhandled(exc):
    """Convertit toute exception non geree en JSON lisible, et la trace.

    Un 500 nu dans le log d'acces ne dit ni ou ni pourquoi. Ici le terminal
    recoit la trace complete et le client recoit le type et le message.
    """
    from werkzeug.exceptions import HTTPException
    if isinstance(exc, HTTPException):
        return exc
    import traceback
    app.logger.error("Exception non geree :\n%s", traceback.format_exc())
    return jsonify({
        "error": f"{type(exc).__name__} : {exc}",
        "hint": "Trace complete dans le terminal du serveur Flask.",
    }), 500


@app.route("/api/diag")
def diag():
    """Verifie la cle et ses portees, pour distinguer un probleme de cle d'un bug."""
    api_key = _cle_entete() or os.environ.get("GW2_API_KEY")
    if not api_key:
        return jsonify({"ok": False, "error": "Aucune cle : ni parametre, ni en-tete, ni GW2_API_KEY"}), 400
    info, err = gw2_get("tokeninfo", api_key)
    if err:
        return jsonify({"ok": False, "error": err}), 500
    have = set(info.get("permissions", []))
    # Portees reellement utilisees par le tracker. unlocks ne sert a aucun appel :
    # l'exiger faisait passer une cle parfaitement valide pour incomplete.
    needed = {"account", "progression", "inventories", "characters", "wallet"}
    return jsonify({
        "ok": not (needed - have),
        "name": info.get("name"),
        "permissions": sorted(have),
        "missing": sorted(needed - have),
    })


if __name__ == "__main__":
    main()
