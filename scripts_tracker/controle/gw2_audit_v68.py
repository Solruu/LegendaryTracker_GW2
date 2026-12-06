#!/usr/bin/env python3
"""
Audit structurel de gw2_sources_*.json — a lancer avant chaque push.

Ce script existe a cause d'une erreur reelle : une liste de succes eligibles
avait ete rangee dans un champ ad hoc (mastery_eligible, porte par un item de
collection) au lieu du bloc commun meta_eligible. Elle s'affichait, mais elle
contournait le pipeline d'enrichissement — donc plus de score d'effort, plus de
descriptions, plus de chemin le plus court. Le rendu paraissait correct.

Regle : une liste de succes eligibles ne vit QUE dans meta_eligible, indexee par
l'id du meta. Aucun autre emplacement. Ce script echoue si la regle est violee.

Seconde regle, meme raisonnement applique aux plafonds. Un plafond ecrit en
prose ("25 noeuds/jour", "365/sem") s'affiche mais ne se filtre pas : il est
invisible du calcul de cadence, donc absent des projections de delai et de tout
futur regroupement des timegates lancables en parallele. Tout plafond chiffre
doit donc exister sous forme structuree dans cadence.sources[], ou pointer vers
l'entite qui la porte via cadence_ref. Ce script echoue sinon.

Usage :
    python3 gw2_audit_v32.py gw2_sources_v214.json
    python3 gw2_audit_v1.py            # prend le gw2_sources_v*.json le plus recent
"""
import json
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]  # racine du depot

# Champs qui ressemblent a une liste curee et n'ont pas le droit d'exister
# ailleurs que dans meta_eligible.
FORBIDDEN_KEYS = {
    "mastery_eligible", "eligible", "eligibles", "meta_subs",
    "mastery_eligible_source", "mastery_eligible_checked", "mastery_eligible_note",
}

SCHEMA = {"name", "threshold", "source", "verified", "achievements", "notes"}

# Champs dont la valeur est deja fournie par l'API ou par meta_eligible. Les
# stocker cree une seconde source de verite qui derive en silence.
DUPLICATED_KEYS = {
    "mastery_required": "seuil — dernier palier de tiers[] cote API",
    "mastery_max": "pool — longueur de meta_eligible[<id>].achievements",
    "tier_max": "seuil — dernier palier de tiers[] cote API",
    "bits_count": "nombre de bits — longueur de bits[] cote API",
}


def latest_sources() -> Path:
    files = sorted(
        HERE.glob("gw2_sources_v*.json"),
        key=lambda p: int(re.search(r"_v(\d+)\.json$", p.name).group(1)),
    )
    if not files:
        sys.exit("aucun gw2_sources_v*.json trouve")
    return files[-1]


def load_ref():
    ref_path = HERE / "gw2_achievements_ref.json"
    if not ref_path.exists():
        return None
    ref = json.loads(ref_path.read_text(encoding="utf-8"))
    names = {}
    for group in ref.get("by_group", {}).values():
        for arr in group.values():
            for a in arr:
                names[a["id"]] = a["name"]
    return names


def walk_dupes(node, path, hits):
    """Champs qui redupliquent une donnee disponible ailleurs."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in DUPLICATED_KEYS:
                hits.append((f"{path}/{k}", DUPLICATED_KEYS[k]))
            walk_dupes(v, f"{path}/{k}", hits)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_dupes(v, f"{path}[{i}]", hits)


def walk_provenance(node, path, hits):
    """Toute valeur portant ref ou verified doit porter les trois champs."""
    if isinstance(node, dict):
        marks = {k for k in ("verified", "checked", "ref") if k in node}
        if marks and marks != {"verified", "checked", "ref"}:
            # verified seul est tolere dans meta_eligible, ou il porte la date.
            if not (marks == {"verified"} and isinstance(node.get("verified"), str)):
                hits.append((path, sorted(marks), sorted({"verified", "checked", "ref"} - marks)))
        if node.get("verified") is False and not node.get("ref"):
            hits.append((path, ["verified:false"], ["ref expliquant pourquoi"]))
        for k, v in node.items():
            walk_provenance(v, f"{path}/{k}", hits)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_provenance(v, f"{path}[{i}]", hits)


def _jsx_currency_blocks(src):
    """Extrait, par legendaire, les monnaies declarees dans son bloc currencies.

    Une meme ressource a des requis differents selon le legendaire — 250 eclats
    d'obsidienne pour une gen1, 100 pour Ad Infinitum. Comparer tous legendaires
    confondus produirait des dizaines de fausses alertes.
    """
    out = {}
    for m in re.finditer(r'currencies(?:PerPiece|PerWeapon)?:\s*\[', src):
        depth, i = 1, m.end()
        while i < len(src) and depth:
            if src[i] == "[":
                depth += 1
            elif src[i] == "]":
                depth -= 1
            i += 1
        block = src[m.end():i - 1]
        head = src[:m.start()]
        leg = None
        for hm in re.finditer(r'\n  (?:"([a-z_0-9]+)"|([a-z_0-9]+)):\s*\{', head):
            leg = hm.group(1) or hm.group(2)
        if not leg:
            continue
        for c in re.finditer(r'required:\s*(\d+)[^{}]*?apiId:\s*(\d+)|apiId:\s*(\d+)[^{}]*?required:\s*(\d+)', block):
            req = int(c.group(1) or c.group(4))
            api = int(c.group(2) or c.group(3))
            out.setdefault(leg, {})[api] = req
    return out


# Champs bilingues qui sont de la donnee de reference, non destinee au rendu.
# Champs de documentation interne : ils decrivent une convention du fichier, pas
# une information de jeu. Les rendre n'aurait aucun sens.
NOT_FOR_DISPLAY = {"_note", "note_schema", "qty_schema_note", "notes",
                   "editorial_principle", "meta_eligible_note", "achievement_notes_note",
                   "i18n_note", "i18n_zones_note", "apiid_fix_note", "armory_map_fix_note",
                   "common_required_scope", "flat_vs_chain_rule", "raw_materials_scope",
                   "recipe_tree_caveat",
                   "free_repeatable_note", "apiId_fix", "how",
                   "paid_repeatable_ref", "route_ref", "paid_repeatable_unknown", "total_ref", "free_sources_note_ref",
                   "note_ordering", "note_ordering_ref", "name_api", "how_fr_missing",
                   "collections_order_ref", "component_ref", "legendary_ref",
                   "collections_none_ref", "flat_removed_ref", "total_ref",
                   "total_unknown_ref", "how_ref", "cadence_ref_note"}


def check_pas_de_cost_parallele(data, errors, warnings):
    """Un cout se declare dans la chaine, pas dans un champ cost_* de la source.

    Six champs cost_silver / cost_karma / cost_spirit_shards /
    cost_ascended_shards / cost_memory_of_battle / cost_shards_glory vivaient
    sur cinq sources, et le JSX n'en lisait AUCUN. Notation morte : quatre
    doublonnaient exactement une arete existante, un cinquieme (93 324 karma
    pour le Gift of the Desert) n'avait jamais rejoint la chaine et ne
    s'affichait donc nulle part -- Coalescence ignorait ce cout.

    Deux ecritures pour un meme fait, dont une invisible : c'est la table
    parallele que ce projet s'interdit. Les monnaies concernees sont deja des
    composants (karma, spirit_shard, memory_of_battle...), donc la chaine sait
    les porter.
    """
    cc = data.get("craft_components", {})
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        for src in (comp.get("sources") or []):
            if not isinstance(src, dict):
                continue
            for champ in sorted(src):
                if champ.startswith("cost_"):
                    errors.append(
                        f"craft_components/{cid} : la source porte {champ} = "
                        f"{src[champ]} — un cout se declare dans qty, pas dans "
                        "un champ que rien ne lit ni ne verifie"
                    )


def check_source_gratuite_en_premier(data, errors, warnings):
    """Quand une voie gratuite existe, le comptoir ne passe pas devant.

    Regle posee par Antoine le 24/09/2026, en meme temps que l'entree de la
    piece d'or dans l'arbre : l'or qui ACHETE un materiau par ailleurs farmable
    est un accelerateur, pas un ingredient. Il reste decrit, jamais additionne
    au total -- et, dans la liste des sources, il ne s'affiche pas en premier,
    sinon l'interface suggere de payer ce qui se ramasse.

    C'est exactement la distinction que GW2Efficiency ne fait PAS : il price
    tout au comptoir et laisse l'or se substituer a n'importe quel sous-arbre.
    Utile pour valoriser, faux comme nomenclature.

    Le controle porte sur le TYPE de source, pas sur la prose : un tip peut
    citer un prix en or tout en decrivant une contrepartie hebdomadaire parmi
    cinq (antique_summoning_stone), ce qui n'est pas un achat au comptoir.
    """
    cc = data.get("craft_components", {})
    COMPTOIR = {"tp", "trading_post"}
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        srcs = [s for s in (comp.get("sources") or []) if isinstance(s, dict)]
        if len(srcs) < 2:
            continue
        if srcs[0].get("type") in COMPTOIR:
            autres = [s.get("type") for s in srcs[1:]]
            warnings.append(
                f"craft_components/{cid} : la source comptoir est listee en "
                f"premier alors que {autres} existent — une voie gratuite ou "
                "farmable passe devant l'accelerateur payant"
            )


def check_free_sources(data, errors, warnings):
    """Un composant reellement exige devrait avoir une source gratuite repetable.

    Un joueur qui se lance n'a pas de stock a echanger. Savoir qu'une ressource
    s'obtient sans or, en repetable, vaut plus qu'un prix au comptoir — et c'est
    l'information la plus souvent absente des guides.
    """
    for cid, comp in data.get("craft_components", {}).items():
        qty = comp.get("qty")
        if not isinstance(qty, dict) or not any(
            isinstance(v, int) and v >= 100 for v in qty.values()
        ):
            continue
        # Un constat d'absence explicite vaut reponse : certains postes n'ont
        # reellement aucune source gratuite, et le dire est l'information utile.
        # Un composant fabrique herite du verdict de ses ingredients : le declarer
        # payant parce qu'il ne tombe pas tel quel serait faux.
        if comp.get("free_sources_note") or comp.get("free_via_ingredients"):
            continue
        srcs = comp.get("sources") or []
        if any(isinstance(s, dict) and s.get("free_repeatable") for s in srcs):
            continue
        # Payant n'est pas introuvable. Un vendeur renouvelable, meme plafonne,
        # EST une piste : c'est meme la seule pour les eclats de Janthir et le
        # Seer Runestone. On ne le signale qu'a titre indicatif, et seulement
        # quand le plafond n'est pas chiffre.
        payantes = [s for s in srcs if isinstance(s, dict) and s.get("paid_repeatable")]
        if payantes:
            if not any(s.get("paid_cap") for s in payantes):
                warnings.append(
                    f"craft_components/{cid} : seule piste payante-renouvelable, sans plafond "
                    "chiffre — la cadence d'achat reste inconnue"
                )
            continue
        warnings.append(
            f"craft_components/{cid} : exige au moins 100 unites et n'a aucune piste "
            "renouvelable, ni gratuite ni payante"
        )


def _composant_par_api_jsx(comps):
    """Resout un identifiant du bloc `currencies` du JSX vers un composant.

    Deux espaces d'identifiants cohabitent dans ces blocs : les objets, dont
    l'id est celui de /v2/items et vit dans `craft_components[].apiId`, et les
    MONNAIES de portefeuille, dont l'id vient de /v2/currencies et ne figure
    nulle part dans les composants. Le Jeton de fournisseur est declare 29 cote
    JSX (la monnaie) et 88926 cote sources (l'objet consommable qui la donne) :
    deux identifiants justes, du meme objet, dans deux espaces differents.

    Faute de cette traduction, la ligne ne se resolvait pas : check_qty_vs_jsx
    la sautait en silence et check_missing_qty l'annoncait « hors du grand
    total ». Les 450 jetons, donnes pour confirmes le 17/09, n'avaient donc en
    realite jamais ete confrontes a la chaine.

    La traduction passe par le NOM, lu dans gw2_currencies_ref.json qui est
    deja au depot : aucun champ nouveau, aucune table de correspondance a tenir
    a jour a cote — le jour ou le nom d'une monnaie change, il change dans le
    referentiel et la resolution suit.
    """
    par_api = {}
    for cid, comp in comps.items():
        if isinstance(comp, dict) and isinstance(comp.get("apiId"), int):
            par_api.setdefault(comp["apiId"], cid)
    ref = HERE / "gw2_currencies_ref.json"
    if not ref.is_file():
        return par_api
    try:
        monnaies = json.loads(ref.read_text(encoding="utf-8")).get("all") or []
    except (ValueError, OSError):
        return par_api
    par_nom = {}
    for cid, comp in comps.items():
        if not isinstance(comp, dict):
            continue
        n = comp.get("name")
        n = (n.get("en") or n.get("fr")) if isinstance(n, dict) else n
        if isinstance(n, str):
            par_nom.setdefault(n.strip().lower(), cid)
    for m in monnaies:
        mid, nom = m.get("id"), (m.get("name") or "").strip().lower()
        if isinstance(mid, int) and mid not in par_api and nom in par_nom:
            par_api[mid] = par_nom[nom]
    return par_api


def check_service_vers_portefeuille(data, errors, warnings):
    """Un objet de type « Service » dont le stock vit au portefeuille.

    « Item type: Service » et « Takes effect immediately upon receipt » vont
    ensemble : l'objet se convertit a la reception, il n'apparait jamais en
    inventaire. Si son nom correspond a une monnaie du referentiel, c'est cet
    identifiant-la qui porte le stock, et lire celui de l'objet rend zero a vie.

    Cinq composants etaient dans ce cas le 25/09/2026, dont l'Ancient Coin, qui
    cachait les 20 250 de Klobjarne Geirr et les 50 000 d'Orrax Manifested.
    """
    cc = data.get("craft_components", {})
    dossier = HERE / "ressources" / "wiki"
    ref = HERE / "gw2_currencies_ref.json"
    if not ref.is_file():
        return
    try:
        monnaies = {(m.get("name") or "").strip().lower(): m.get("id")
                    for m in json.loads(ref.read_text(encoding="utf-8")).get("all") or []}
    except (ValueError, OSError):
        return
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        f = dossier / f"{cid}.html"
        if not f.is_file():
            continue
        brut = f.read_text(encoding="utf-8", errors="ignore")[:9000]
        texte = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", brut))
        if "Item type Service" not in texte:
            continue
        nom = comp.get("name")
        nom = (nom.get("en") or nom.get("fr")) if isinstance(nom, dict) else nom
        mid = monnaies.get(str(nom or "").strip().lower())
        if mid is None or comp.get("apiId") == mid:
            continue
        errors.append(
            f"craft_components/{cid} : sa page dit « Item type: Service » — l'objet "
            f"se convertit a la reception et ne sejourne pas en inventaire. Le stock "
            f"vit au portefeuille sous la monnaie {mid}, or apiId = {comp.get('apiId')}"
        )


def check_apostrophe_contractee(data, errors, warnings):
    """L'apostrophe se contracte : le « s » colle a son proprietaire.

    `Aurene's Claw` donne `aurenes_claw`, jamais `aurene_s_claw`. Les deux
    conventions ont cohabite et ont coute cher : douze tables gen3 ne se
    rattachaient a aucun legendaire, un composant s'est cree en double sur le
    Lamplighter's Badge, et deux apiId — Gift of Eternity's Garden Exploration
    et Survivor's Enchanted Compass — n'ont jamais pu etre lus parce que la
    capture portait la forme contractee et le composant la forme eclatee.

    La regle ne s'applique qu'au possessif : `box_o_fun`, `shard_o_war` et
    `tribute_to_the_man_o_war` contractent un « of », pas un « 's », et gardent
    leur forme.
    """
    motif = re.compile(r"_s_|_s$")
    for section in ("craft_components", "legendaries"):
        for cle, val in sorted((data.get(section) or {}).items()):
            if not motif.search(cle):
                continue
            nom = (val or {}).get("name") if isinstance(val, dict) else None
            nom = (nom.get("en") or nom.get("fr")) if isinstance(nom, dict) else nom
            if not isinstance(nom, str) or "'s" not in nom:
                continue
            errors.append(
                f"{section}/{cle} : apostrophe eclatee. « {nom} » se contracte en "
                f"« {motif.sub(lambda m: 's_' if m.group(0) == '_s_' else 's', cle)} » "
                "— le « s » colle a son proprietaire, capture comprise"
            )


def check_missing_qty(data, errors, warnings):
    """Une monnaie declaree pour un legendaire doit avoir une qty pour lui.

    Le controle qty_vs_jsx compare les valeurs PRESENTES des deux cotes : une
    monnaie declaree dans le JSX sans quantite correspondante lui echappe
    entierement. C'est ainsi que 500 Ducats antiques et 660 masses marquees sont
    restes hors du grand total sans que rien ne le signale.
    """
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    src = jsx[-1].read_text(encoding="utf-8")
    per_leg = _jsx_currency_blocks(src)
    # v45 : meme traduction que check_qty_vs_jsx. Le bloc de monnaies s'appelle
    # « upgrades », la cible du calcul « upgrades_combined ». Sans elle, les cinq
    # monnaies des ameliorations legendaires etaient declarees invisibles du
    # grand total alors qu'elles y sont — cinq faux avertissements permanents.
    # La regle de l'alias avait ete posee la veille sur l'autre controle et pas
    # sur celui-ci : une transversale ne vaut que si elle couvre tous ses cas.
    alias = _jsx_alias(src)
    comps = data.get("craft_components", {})
    by_api = _composant_par_api_jsx(comps)

    for legid, currencies in sorted(per_leg.items()):
        cible = alias.get(legid, legid)
        for api in sorted(currencies):
            cid = by_api.get(api)
            if cid is None:
                warnings.append(
                    f"monnaie apiId {api} declaree pour '{legid}' cote JSX : "
                    "aucun composant ne la porte, elle est donc hors du grand total"
                )
                continue
            # Un composant peut atteindre le legendaire PAR LA CHAINE plutot
            # qu'en direct : les six monnaies LW3 d'Aurora passent par le Gift
            # of Bloodstone Magic et le Gift of Dragon Magic. La regle datait
            # d'un temps ou tout etait a plat ; exiger une cle directe
            # signalerait comme invisible ce que la cascade voit tres bien.
            if not _atteint(cid, cible, comps):
                warnings.append(
                    f"craft_components/{cid} : declare pour '{legid}' cote JSX, et ni son qty "
                    "ni aucune chaine ne le relie a ce legendaire — invisible du grand total"
                )


# Champs qui documentent le SCHEMA, a destination de qui edite le fichier, et
# non du joueur. Les exiger a l'ecran serait un contresens : ils expliquent
# pourquoi la donnee est structuree ainsi, pas ce que le joueur doit faire.
# La convention est un suffixe ou un prefixe explicite, pas une liste de noms
# a rallonge — sans quoi on se retrouverait a y ajouter chaque avertissement
# genant, ce qui viderait la regle de son sens.
DOC_FIELD_MARKERS = ("_deprecated", "rationale", "note_id", "note_schema")
DOC_FIELD_PATHS = ("/tab_contract/", "/trophy_matrix/", "_note")


def _is_doc_field(name, path):
    return name in DOC_FIELD_MARKERS or any(m in path for m in DOC_FIELD_PATHS)


def check_unrendered_fields(data, errors, warnings):
    """Un champ editorial que le JSX ne lit nulle part est du travail invisible.

    Trois fois de suite, une information exacte a dormi dans les sources sans
    jamais atteindre l'ecran : l'ecart de categorie de Bava Nisos, le cas de
    A Hunt for the Ages, les seuils reels des metas de maitrise. Le controle
    reste heuristique — il verifie que le NOM du champ apparait quelque part
    dans le JSX — mais un nom totalement absent est une certitude, pas un doute.
    """
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    src = jsx[-1].read_text(encoding="utf-8")
    bilingual = {}

    def visit(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if isinstance(v, dict) and "fr" in v and "en" in v:
                    bilingual.setdefault(k, []).append(path + "/" + k)
                visit(v, path + "/" + k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                visit(v, f"{path}[{i}]")

    visit(data, "")
    for key, paths in sorted(bilingual.items()):
        # achievement_notes est indexe par id de succes : la cle est une donnee,
        # pas un nom de champ, et le rendu se fait par lookup.
        if key in NOT_FOR_DISPLAY or key.isdigit():
            continue
        # La documentation du schema n'a pas vocation a s'afficher : elle
        # explique pourquoi la donnee est structuree ainsi, a qui edite le
        # fichier. Toutes ses occurrences doivent l'etre, sinon c'est un vrai
        # champ editorial qui se cache derriere un nom de documentation.
        if all(_is_doc_field(key, p) for p in paths):
            continue
        if key not in src:
            warnings.append(
                f"champ editorial jamais rendu : '{key}' ({len(paths)} occurrence(s), "
                f"ex. {paths[0][:70]}) — ecrit dans les sources, absent du JSX"
            )


_DATA_COURANTE = None
_CACHE_TOTAUX = {}


def _totaux_caches(legid):
    """Les totaux d'une cible, calcules une fois. Le moteur coute ~1 ms."""
    if legid not in _CACHE_TOTAUX:
        _CACHE_TOTAUX[legid] = (
            _totaux_legendaire(_DATA_COURANTE, legid) if _DATA_COURANTE else {}
        )
    return _CACHE_TOTAUX[legid]


def _composition_de(legid):
    """Membres declares d'une cible composee (champ `composition`), ou {}."""
    l = ((_DATA_COURANTE or {}).get("legendaries") or {}).get(legid)
    return (l.get("composition") or {}) if isinstance(l, dict) else {}


def _atteint(cid, legid, comps, profondeur=0):
    """Le composant atteint-il ce legendaire, en direct ou par la cascade ?

    On remonte de parent en parent : si un maillon de la chaine porte le
    legendaire dans son qty, le composant est bien compte. La profondeur est
    bornee pour qu'une reference circulaire ne boucle pas.

    v45 : cette remontee a la main etait la onzieme implementation de la
    cascade, et elle avait deja diverge. `upgrades_combined` n'est la cle qty
    d'aucun composant : la cible se COMPOSE de six runes, deux cachets et une
    relique, par le champ `composition` que les deux moteurs lisent depuis le
    16/09. Le marcheur ne le connaissait pas, donc il declarait les cinq
    monnaies des ameliorations legendaires invisibles du grand total alors
    qu'elles y sont — et il l'aurait fait pour toute cible composee a venir.

    On interroge donc le moteur, seul detenteur du calcul : un composant
    atteint la cible s'il figure a son total.
    """
    if _totaux_caches(legid).get(cid):
        return True
    # v68 : une cible COMPOSEE relie ce que relie l'un de ses membres, quel
    # que soit le nombre demande. La composition par defaut est 0 de chaque
    # depuis le tracker neutre (sources v481) : son total est vide, ses liens
    # ne le sont pas.
    compo = _composition_de(legid)
    if compo and any(_totaux_caches(m).get(cid) for m in compo):
        return True
    # v46 : un surcout conditionnel RELIE bel et bien le composant a la cible,
    # meme quand il vaut zero tant que les etapes de collection ne sont pas
    # cochees. Le karma d'Aurora est declare en neuf entrees `qty_extras` —
    # Plage des sirenes, Lac Doric, Baie des braises, Confins de Givramer, Mont
    # Draconis — et le controle le disait quand meme « invisible du grand
    # total » parce qu'il ne regardait que les totaux. Troisieme fois que la
    # meme transversale rate un cas : d'abord `composition`, puis l'echelle par
    # piece des armures, maintenant `qty_extras`.
    # v60 : `qty_extras` n'existe plus — ces couts sont des `cost` d'etape,
    # que le moteur compte a collections vierges : le total ci-dessus les voit.
    return False


# La cascade n'est plus ecrite ici. Elle vivait dans dix fichiers, dont deux
# avaient deja diverge sans que rien ne le signale. Un seul moteur desormais :
# moteur.courant.Modele (version la plus haute).
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from moteur.courant import Modele as _Modele  # noqa: E402


def _jsx_alias(src):
    """Les alias de cible declares par le JSX : {id d'onglet: id de calcul}.

    Le bloc de monnaies s'appelle « upgrades », la cible du calcul
    « upgrades_combined ». Sans cette traduction, _totaux_legendaire rendait un
    dictionnaire VIDE, le total valait 0, et tout le bloc sortait par la porte
    « cout que l'arbre ne porte pas encore » : les cinq monnaies des
    ameliorations legendaires n'etaient confrontees a rien du tout. C'est
    precisement le bloc qui a vecu le plus longtemps code en dur.

    L'alias est lu dans le JSX plutot que recopie ici : une troisieme copie se
    serait desynchronisee comme les autres.
    """
    bloc = re.search(r"const SOURCES_ALIAS\s*=\s*\{([^}]*)\}", src)
    if not bloc:
        return {}
    return dict(re.findall(r"(\w+)\s*:\s*\"([\w_]+)\"", bloc.group(1)))


def _totaux_legendaire(data, legid):
    return _Modele.depuis(data).totaux(legid)


def check_qty_vs_jsx(data, errors, warnings):
    """Le TOTAL d'un composant doit egaler le required du meme legendaire.

    Le rubis de sang portait 300 dans les sources et 250 dans le JSX : le meme
    fait ecrit a deux endroits, dont un incapable de decompter une etape faite.
    Un surcout appartient au `cost` d'une etape de collection (v60 ; avant :
    qty_extras), jamais au nombre de base. Le `required` du JSX se compare au
    total a collections VIERGES, couts d'etape compris.

    v37 : on compare le TOTAL (cle a plat + cascade) et non plus la seule cle a
    plat. La regle d'origine supposait qu'un composant portait tout son cout en
    une cle ; le depliage la ramene desormais au reliquat quand une arete en
    prend une part. Comparer le JSX au reliquat, c'etait echouer sur une donnee
    juste — et, plus grave, ne rien verifier du tout des qu'un cout passait
    entierement par la chaine, la cle disparaissant alors du dictionnaire.
    """
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    src = jsx[-1].read_text(encoding="utf-8")
    per_leg = _jsx_currency_blocks(src)
    alias = _jsx_alias(src)
    comps = data.get("craft_components", {})
    par_api = _composant_par_api_jsx(comps)
    for legid, reqs in per_leg.items():
        totaux = _totaux_legendaire(data, alias.get(legid, legid))
        for api, req in reqs.items():
            cid = par_api.get(api)
            if cid is None:
                continue
            comp = comps[cid]
            val = totaux.get(cid, 0)
            # Un composant que rien ne rattache a ce legendaire n'est pas un
            # ecart : c'est un cout que l'arbre ne porte pas encore, et
            # CONFRONTATION_TOTAUX.md le compte deja comme un trou.
            if val == 0:
                continue
            if req is not None and req != val:
                # Une divergence peut etre connue et non tranchee : on l'accepte
                # UNIQUEMENT si elle est declaree, datee et motivee. Sinon elle
                # bloque. Un ecart tolere en silence redeviendrait invisible.
                ack = (comp.get("qty_conflict") or {}).get(legid)
                if isinstance(ack, dict) and ack.get("jsx") == req and ack.get("note"):
                    warnings.append(
                        f"craft_components/{cid} : ecart connu sur {legid}, "
                        f"sources {val} contre JSX {req} — {ack['note']}"
                    )
                    continue
                errors.append(
                    f"craft_components/{cid} : qty[{legid}] = {val} alors que le JSX "
                    f"declare required = {req} pour {legid} — un surcout se declare "
                    "comme `cost` d'une etape de collection, pas dans le nombre de base"
                )


def check_api_ids(data, errors, warnings):
    """Un nom connu du referentiel doit porter l'id du referentiel.

    Controle par le NOM et non par l'id : un id absent du referentiel signifie
    seulement que l'objet n'est pas en stockage materiaux, ce qui est courant et
    legitime. En revanche, si le nom declare existe au referentiel sous un AUTRE
    id, la declaration est fausse a coup sur. C'est ce qu'il s'est passe pour
    Mistborn Mote (91246 au lieu de 90783) et Petrified Wood (79294 au lieu de
    79469) : aucune erreur a l'ecran, juste un stock eternellement a zero.
    """
    ref_path = HERE / "gw2_materials_ref.json"
    if not ref_path.exists():
        warnings.append("gw2_materials_ref.json absent : controle des apiId saute")
        return
    flat = json.loads(ref_path.read_text(encoding="utf-8")).get("flat", {})
    by_name = {}
    for sid, name in flat.items():
        by_name.setdefault(name.lower(), int(sid))

    def visit(node, path):
        if isinstance(node, dict):
            name, api = node.get("name"), node.get("apiId")
            # Les devises de portefeuille (id < 1000) ne sont pas dans le
            # referentiel materiaux : un homonyme d'objet n'y prouve rien.
            if isinstance(name, str) and isinstance(api, int) and api >= 1000:
                real = by_name.get(name.lower())
                if real is not None and real != api:
                    errors.append(
                        f"{path} : « {name} » declare apiId {api}, "
                        f"le referentiel donne {real}"
                    )
            for k, v in node.items():
                visit(v, f"{path}/{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                visit(v, f"{path}[{i}]")

    visit(data, "")


def check_currency_mapping(data, errors, warnings):
    """Toute monnaie declaree dans le JSX doit exister dans leg_currency_ids.

    Ce controle existe parce que le Rubis de sang avait ete declare dans la
    liste du JSX sans etre ajoute au mapping de synchro : la synchro directe le
    rattrapait par un repli, le serveur Flask non, et le stock s'affichait a
    zero selon le chemin emprunte.
    """
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        warnings.append("aucun JSX trouve : controle des monnaies saute")
        return
    src = jsx[-1].read_text(encoding="utf-8")
    mapping = (data.get("_meta", {}).get("direct_sync", {}) or {}).get("leg_currency_ids", {})
    known = {api for legmap in mapping.values() for api in legmap.values()}
    declared = {
        int(m.group(2)): m.group(1)
        for m in re.finditer(r'\{\s*id:\s*"([a-z_0-9]+)"[^}]*?apiId:\s*(\d+)', src, re.S)
    }
    for api, cid in sorted(declared.items()):
        if api not in known:
            errors.append(
                f"monnaie '{cid}' (apiId {api}) declaree dans {jsx[-1].name} "
                f"mais absente de _meta.direct_sync.leg_currency_ids"
            )


def check_couts_etapes(data, errors, warnings):
    """v60 — un cout d'etape de collection n'a qu'une forme : `cost` sur l'etape.

    Le meme fait vivait dans trois structures : `cost` sur l'etape, `qty_extras`
    sur le composant, `karma_budget` sur Aurora I. Les deux dernieres sont
    retirees (sources v380) ; ce controle interdit leur retour et verifie que
    chaque `cost` vise un composant existant avec une quantite numerique, sur
    une etape qui porte un bit — y compris dans les sous-collections.
    """
    cc = data.get("craft_components", {})
    for cid, c in cc.items():
        if "qty_extras" in c:
            errors.append(f"craft_components/{cid} : qty_extras est retire (v60) — "
                          "le cout se pose en `cost` sur l'etape de collection")
    for lid, leg in (data.get("legendaries") or {}).items():
        for ck, col in (leg.get("collections") or {}).items():
            if not isinstance(col, dict):
                continue
            if "karma_budget" in col:
                errors.append(f"legendaries/{lid}/collections/{ck} : karma_budget est retire "
                              "(v60) — le karma se pose en `cost` sur l'etape")
            subs = col.get("subcollections") or {}
            groupes = [(f"{ck}", col.get("items") or [])]
            if isinstance(subs, dict):
                groupes += [(f"{ck}/subcollections/{sk}", sb.get("items") or [])
                            for sk, sb in subs.items() if isinstance(sb, dict)]
            for chemin, items in groupes:
                for it in items:
                    if not isinstance(it, dict) or "cost" not in it:
                        continue
                    lieu = f"legendaries/{lid}/collections/{chemin} bit {it.get('bit')}"
                    if it.get("bit") is None:
                        errors.append(f"{lieu} : un cost sans bit ne peut jamais tomber")
                    if not it.get("cost_ref"):
                        errors.append(f"{lieu} : cost sans cost_ref")
                    for k, n in (it.get("cost") or {}).items():
                        if k not in cc:
                            errors.append(f"{lieu} : cost vise '{k}', inconnu de craft_components")
                        if not isinstance(n, (int, float)) or isinstance(n, bool) or n <= 0:
                            errors.append(f"{lieu} : cost['{k}'] = {n!r} n'est pas une quantite")


CAP_PATTERNS = [
    r"(\d[\d\s\u00a0\u202f]*)\s*(?:/|par\s+)\s*(?:jour|j\b|day)\b",
    r"(\d[\d\s\u00a0\u202f]*)\s*(?:/|par\s+)\s*(?:semaine|sem\b|week|wk)\b",
    r"(?:plafonn\w+|\bcapp?\b|\bcapp\w+|limit\w+)\s*(?:a|\u00e0|de|of)?\s*(\d[\d\s\u00a0\u202f]*)",
    r"(\d[\d\s\u00a0\u202f]*)\s*(?:par|/)\s*(?:saison|season)\b",
]
CAP_RX = [re.compile(p, re.I) for p in CAP_PATTERNS]

# Le changelog decrit l'histoire du fichier, il n'exprime aucun plafond de jeu.
CAP_IGNORED_ROOTS = {"_meta"}

# Champs dont la raison d'etre est de dire qu'un plafond n'est PAS la cadence de
# l'entite. Y exiger une cadence structuree reviendrait a demander de modeliser
# une cadence qu'on vient justement d'ecarter.
CAP_DISCLAIMER_FIELDS = {"not_a_source", "aside", "discontinued_note"}


def _cap_hit(text):
    """Renvoie le premier plafond chiffre trouve dans un texte, sinon None."""
    for rx in CAP_RX:
        m = rx.search(text)
        if m:
            return m.group(0).strip()
    return None


# Familles ou une prose appartient a une entite identifiable, qui peut donc
# porter une cadence ou un cadence_ref.
# v57 : meta_events rejoint les familles. Depuis la fusion du 03/10, les conseils
# des fermes vivent au catalogue : leurs plafonds en prose doivent repondre
# entite par entite, comme ceux des composants.
CAP_FAMILIES = ("craft_components", "legendaries", "armor_sets", "collection_unlocks", "meta_events")


def _cap_owner(path):
    """Entite responsable d'une prose : le composant, le legendaire ou le set."""
    parts = path.strip("/").split("/")
    if parts[0] in CAP_FAMILIES and len(parts) > 1:
        return f"{parts[0]}/{parts[1]}"
    return parts[0]


def _walk_caps(node, path, hits):
    if isinstance(node, dict):
        for k, v in node.items():
            _walk_caps(v, f"{path}/{k}", hits)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_caps(v, f"{path}[{i}]", hits)
    elif isinstance(node, str):
        if any(f"/{field}" in path for field in CAP_DISCLAIMER_FIELDS):
            return
        found = _cap_hit(node)
        if found:
            hits.append((path, found))


def check_orphan_caps(data, errors, warnings):
    """Un plafond chiffre en prose doit exister en cadence structuree.

    Une phrase comme "plafonnes a 25 noeuds/jour" se lit mais ne se calcule pas.
    Elle reste donc hors des projections de delai et hors de tout regroupement
    des timegates lancables a un instant donne : le joueur voit le texte et
    refait le calcul de tete, ce qui est exactement le travail qu'on veut
    supprimer. La donnee doit vivre dans cadence.sources[] (period, cap, cost),
    la ou le calcul la lit deja.

    Echappatoire legitime et verifiable : cadence_ref, qui declare que la
    cadence structuree est portee par une autre entite. Le pointeur est
    resolu ici, et pointer vers une entite sans cadence reste une erreur.
    """
    def entity(owner):
        family, _, ident = owner.partition("/")
        if family not in CAP_FAMILIES:
            return None
        node = data.get(family, {}).get(ident)
        return node if isinstance(node, dict) else None

    def structured(owner, seen=()):
        """Vrai si l'entite porte une cadence, directement ou par pointeur."""
        node = entity(owner)
        if not isinstance(node, dict):
            return False
        cadence = node.get("cadence")
        if isinstance(cadence, dict) and cadence.get("sources"):
            return True
        # Une entite peut dependre de plusieurs plafonds distincts : Aurora est
        # bornee a la fois par la pierre runique druidique et par le lingot
        # d'electrum. cadence_ref accepte donc une liste, et il suffit qu'un
        # pointeur resolve pour que la prose ne soit plus orpheline.
        refs = node.get("cadence_ref")
        if isinstance(refs, str):
            refs = [refs]
        if not isinstance(refs, list):
            return False
        ok = False
        for ref in refs:
            if not isinstance(ref, str) or ref in seen:
                continue
            target = ref if "/" in ref else f"craft_components/{ref}"
            if entity(target) is None:
                errors.append(
                    f"{owner} : cadence_ref pointe vers '{ref}', qui n'existe pas"
                )
                continue
            if structured(target, seen + (ref,)):
                ok = True
            else:
                errors.append(
                    f"{owner} : cadence_ref pointe vers '{ref}', qui ne porte "
                    "aucune cadence structuree"
                )
        return ok

    hits = []
    for key, value in data.items():
        if key in CAP_IGNORED_ROOTS:
            continue
        _walk_caps(value, f"/{key}", hits)

    by_owner = {}
    for path, found in hits:
        by_owner.setdefault(_cap_owner(path), []).append((path, found))

    for owner in sorted(by_owner):
        if structured(owner):
            continue
        path, found = by_owner[owner][0]
        n = len(by_owner[owner])
        errors.append(
            f"{owner} : plafond '{found}' ecrit en prose ({path}) sans cadence "
            f"structuree ni cadence_ref"
            + (f" — {n} occurrences au total" if n > 1 else "")
        )

    # Cote JSX, meme defaut mais contenu editorial en cours de migration : on le
    # signale sans bloquer, la ou le JSON fait autorite et bloque.
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    text = jsx[-1].read_text(encoding="utf-8")
    lines = []
    for num, line in enumerate(text.split("\n"), 1):
        found = _cap_hit(line)
        if found:
            lines.append((num, found))
    # Regle affinee le 20/08/2026. L'ancienne version signalait TOUTE prose
    # chiffree du JSX, ce qui melait deux choses tres differentes : un plafond
    # qui n'existe nulle part ailleurs, et une phrase qui explique un plafond
    # deja structure. La seconde est utile — c'est meme le role de l'editorial —
    # et la supprimer appauvrirait l'interface sans rien gagner. Seule la
    # premiere est une faute.
    #
    # Le depart se fait sur la VALEUR : si un cap identique existe quelque part
    # dans cadence.sources[], la prose ne fait que le redire.
    caps_structures = set()
    for comp in (data.get("craft_components") or {}).values():
        cadence = comp.get("cadence")
        if not isinstance(cadence, dict):
            continue
        for src_ in cadence.get("sources") or []:
            if isinstance(src_, dict) and isinstance(src_.get("cap"), int):
                caps_structures.add(src_["cap"])

    orphelines = []
    for num, found in lines:
        nombres = {int(n) for n in re.findall(r"\d+", found.replace("\u202f", "").replace("\u00a0", ""))}
        # Une somme de plafonds structures compte comme couverte : 455/semaine
        # est 365 plus 90, deux valeurs qui existent bien en cadence.
        sommes = {a + b for a in caps_structures for b in caps_structures}
        if nombres & (caps_structures | sommes):
            continue
        orphelines.append((num, found))

    if orphelines:
        apercu = ", ".join(f"L{n} '{f}'" for n, f in orphelines[:5])
        warnings.append(
            f"{jsx[-1].name} : {len(orphelines)} plafond(s) en prose sans equivalent chiffre "
            f"dans une cadence ({apercu}) — a remonter, sous peine de rester hors du calcul"
        )


# Drapeaux portes par cadence.sources[] : ce sont des booleens, donc invisibles
# du controle des champs bilingues. Un drapeau que le JSX ne lit pas modifie une
# projection sans que rien ne le montre — le pire des silences.
# Periodes que la projection du JSX sait lire. "character" est un achat unique
# par personnage : aucun debit, donc rien dans perWeek, mais une case qui ne se
# decoche jamais. Une valeur hors de cette liste tomberait dans le seau saison
# sans le dire.
CADENCE_PERIODS = {"day", "week", "season", "character"}

CADENCE_SOURCE_FIELDS = {
    "label", "period", "cap", "cost", "verified", "checked", "ref",
    "rng", "per_character",
    # Lus par l'arbitrage Magnetite de l'onglet des cadences.
    "isBudget", "magnetite",
    # v61 : meme sens que sur `sources[]` — une source payante. Lu par la
    # projection de l'onglet des cadences, qui ne compte que la voie par defaut
    # (decision d'Antoine du 09/10 : le moins cher, sans compter le temps).
    "paid_repeatable",
    # v63 : la ou une voie d'achat se choisit (alt_groups dont la cible est le
    # composant), chaque source dit l'option qu'elle sert. La projection ne lit
    # que la voie choisie. Controle par check_cadence_routes.
    "route",
}


def check_cadence_flags(data, errors, warnings):
    """Chaque champ de cadence.sources[] doit exister et etre lu par le JSX.

    cap et period pilotent la projection de delai ; rng et per_character la
    corrigent. Ajouter un drapeau sans le brancher laisse une estimation fausse
    et d'apparence normale, ce qui est plus dangereux qu'une estimation absente.
    """
    seen = {}
    for cid, comp in data.get("craft_components", {}).items():
        cadence = comp.get("cadence")
        if not isinstance(cadence, dict):
            continue
        for i, src_ in enumerate(cadence.get("sources") or []):
            if not isinstance(src_, dict):
                errors.append(f"craft_components/{cid} : cadence.sources[{i}] n'est pas un objet")
                continue
            per = src_.get("period")
            if per is not None and per not in CADENCE_PERIODS:
                errors.append(
                    f"craft_components/{cid} : cadence.sources[{i}] period '{per}' inconnue — "
                    f"le JSX ne sait projeter que {sorted(CADENCE_PERIODS)}, une periode "
                    "non reconnue se dilue en zero sans rien dire"
                )
            if "period" not in src_ or "cap" not in src_:
                errors.append(
                    f"craft_components/{cid} : cadence.sources[{i}] sans period ou sans cap — "
                    "illisible par la projection de delai"
                )
            for field in src_:
                seen.setdefault(field, []).append(f"{cid}[{i}]")

    unknown = sorted(set(seen) - CADENCE_SOURCE_FIELDS)
    for field in unknown:
        errors.append(
            f"cadence.sources[] : champ '{field}' non declare "
            f"(ex. {seen[field][0]}) — a ajouter a CADENCE_SOURCE_FIELDS ou a supprimer"
        )

    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    text = jsx[-1].read_text(encoding="utf-8")
    for field in sorted(seen):
        if field in CADENCE_SOURCE_FIELDS and field not in text:
            warnings.append(
                f"cadence.sources[].{field} : {len(seen[field])} occurrence(s) dans les "
                f"sources (ex. {seen[field][0]}), aucune lecture dans {jsx[-1].name} — "
                "la projection l'ignore silencieusement"
            )


def check_pieces_par_poids(data, errors, warnings):
    """Une legendaire suivie PAR POIDS hors set (v66 ; Eikasia, 06/12/2026).

    `pieces` sans etre un set (slot != armor_set) : chaque poids est une
    piece, ses aretes simples comptent par piece payante (moteur v9, JSX
    v307), et « obtenu » attend que l'objectif soit complet. Il faut donc
    un ID d'armurerie par piece, chacun projete sur la legendaire, et le
    meme jeu d'IDs dans `armory_slot_ids` ; sinon un poids possede resterait
    invisible et serait compte comme a acheter.
    """
    carte = (data.get("_meta") or {}).get("armory_apiid_to_legid") or {}
    for lid, e in (data.get("legendaries") or {}).items():
        n = e.get("pieces") if isinstance(e, dict) else None
        if not isinstance(n, int) or isinstance(n, bool) or e.get("slot") == "armor_set":
            continue
        # v67 : `pieces` est l'objectif par defaut (1 poids), comme les 6
        # pieces d'un set parmi 18 : l'armurerie en porte un par poids.
        ids = e.get("armory_api_ids") or []
        if len(ids) != 3 * n or len(set(ids)) != 3 * n:
            errors.append(f"legendaries/{lid} : pieces={n} -> {3 * n} armory_api_ids distincts attendus (un par poids), {len(ids)} trouves")
        for i in ids:
            if lid not in (carte.get(str(i)) or []):
                errors.append(f"legendaries/{lid} : armory_api_id {i} absent de _meta.armory_apiid_to_legid")
        slots = e.get("armory_slot_ids") or {}
        par_poids = set()
        for w in ("light_ids", "medium_ids", "heavy_ids"):
            par_poids |= set((slots.get(w) or {}).values())
        if par_poids != set(ids):
            errors.append(f"legendaries/{lid} : armory_slot_ids ne couvre pas exactement armory_api_ids")
        off = e.get("pieces_offertes", 0)
        if not isinstance(off, int) or isinstance(off, bool) or not 0 <= off <= n:
            errors.append(f"legendaries/{lid} : pieces_offertes doit etre un entier entre 0 et {n}")


def check_cadence_routes(data, errors, warnings):
    """`cadence.sources[].route` relie une voie a une option de choix (v63).

    Funerary Incense, 04/12/2026 : quatre prix, trois plafonds. La projection
    de delai ne doit lire que la voie que le joueur a retenue. Une route qui
    nomme une option inexistante, ou une option d'un groupe qui ne cible pas ce
    composant, ne serait jamais active : la source disparaitrait de la
    projection sans rien dire. Et si une seule source porte `route`, les autres
    restent actives quel que soit le choix — d'ou l'exigence du tout ou rien.
    Une route rend aussi `paid_repeatable` caduc : c'etait la facon de dire
    « pas la voie par defaut », que le choix dit desormais.
    """
    groupes = data.get("alt_groups") or {}
    for cid, comp in (data.get("craft_components") or {}).items():
        srcs = [s for s in ((comp.get("cadence") or {}).get("sources") or []) if isinstance(s, dict)]
        avec = [s for s in srcs if "route" in s]
        if not avec:
            continue
        options = set()
        for g in groupes.values():
            if cid in (g.get("targets") or []):
                options |= set(g.get("options") or [])
        if not options:
            errors.append(f"craft_components/{cid} : cadence.sources[].route sans groupe "
                          "alt_groups ciblant ce composant")
            continue
        if len(avec) != len(srcs):
            errors.append(f"craft_components/{cid} : {len(srcs) - len(avec)} source(s) de cadence "
                          "sans `route` a cote de sources qui en portent — elles resteraient "
                          "actives quelle que soit la voie choisie")
        couvertes = set()
        for i, s in enumerate(avec):
            r = s["route"]
            if not isinstance(r, list) or not r:
                errors.append(f"craft_components/{cid} : cadence.sources[{i}].route doit etre une liste non vide")
                continue
            for o in r:
                if o not in options:
                    errors.append(f"craft_components/{cid} : route « {o} » n'est pas une option "
                                  "d'un groupe ciblant ce composant")
            couvertes |= set(r)
            if s.get("paid_repeatable"):
                errors.append(f"craft_components/{cid} : cadence.sources[{i}] porte `route` et "
                              "`paid_repeatable` — le choix de voie remplace le drapeau")
        for o in sorted(options - couvertes):
            warnings.append(f"craft_components/{cid} : l'option « {o} » n'a aucune source de "
                            "cadence — aucun delai projete si elle est choisie")


# Types de porte lisibles par machine. Chacun doit correspondre a une donnee que
# l'API du compte expose reellement, sinon le filtre d'eligibilite ne peut pas
# trancher et se met a masquer des collections jouables.
# Champs supplementaires admis par type de porte. Une maitrise porte track et
# tier : l'API ne rend que des identifiants numeriques, mais elle rend aussi le
# niveau atteint par piste, et comparer ce niveau au palier suffit a trancher
# sans table de correspondance des noms.
GATE_EXTRA = {"mastery": {"track", "tier"}}

GATE_TYPES = {
    "mastery": "name",        # /v2/account/masteries (scope progression)
    "fractal_scale": "value",  # /v2/account.fractal_level
    "expansion": "name",       # /v2/account.access
    "achievement": "id",       # /v2/account/achievements
    "item": "id",              # stock agrege (banque, sacs, partage)
    "currency": "id",          # /v2/account/wallet
}
UNLOCK_FIELDS = {"legendary", "key", "text", "gate", "cadence_ref",
                 "verified", "checked", "ref"}



ABSENCE_KINDS = {"unlock", "items"}



def check_bit_map(data, errors, warnings):
    """Un identifiant donne par le wiki est le bon. Regle d'Antoine, appliquee ici.

    `bit_map` associe chaque bit du succes 5790 a son « Return to... ». Il vient
    de l'ancien serveur Flask, pas d'une lecture du wiki, et il avait derive :
    le bit 9 portait 5748 la ou la capture ancre le meme nom sur 9991. L'erreur
    etait invisible a l'usage -- sans reponse de l'API, le JSX se replie sur le
    bit brut du compte -- mais faussait le detail « x/y » de cette ligne.

    On confronte donc chaque nom du `bit_map` aux ancres `#achievementNNNN` des
    captures : si le wiki donne un autre identifiant pour ce nom, c'est le
    wiki qui a raison. Un bit sans identifiant est legitime (le bit 23 est la
    collection « Return to Champions », pas un succes) et n'est pas confronte.
    """
    blocs = ((data.get("_meta") or {}).get("direct_sync") or {})
    par_nom = {}
    for f in sorted((HERE / "ressources" / "wiki").glob("*.html")):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        for aid, libelle in re.findall(
                r'href="[^"]*#achievement(\d+)"[^>]*>([^<]{1,80})</a>', txt):
            cle = re.sub(r"\s+", " ", html.unescape(libelle)).strip().casefold()
            par_nom.setdefault(cle, (int(aid), f.stem))
    for nom_bloc, bloc in sorted(blocs.items()):
        if not (isinstance(bloc, dict) and bloc.get("bit_map")):
            continue
        for entree in bloc["bit_map"]:
            if not (isinstance(entree, list) and len(entree) == 3):
                errors.append(
                    f"_meta/direct_sync/{nom_bloc}/bit_map : entree mal formee "
                    f"{entree!r}, attendu [bit, id, nom]"
                )
                continue
            bit, aid, nom = entree
            if aid is None:
                continue
            hit = par_nom.get(re.sub(r"\s+", " ", str(nom)).strip().casefold())
            if not hit:
                warnings.append(
                    f"_meta/direct_sync/{nom_bloc}/bit_map bit {bit} ({nom}) : "
                    "aucune capture n'ancre ce nom — identifiant invérifiable"
                )
            elif hit[0] != aid:
                errors.append(
                    f"_meta/direct_sync/{nom_bloc}/bit_map bit {bit} ({nom}) : "
                    f"porte {aid}, la capture {hit[1]}.html ancre ce nom sur "
                    f"{hit[0]} — un identifiant donne par le wiki est le bon"
                )


def check_absences_ref(data, errors, warnings):
    """`absences_ref` dit qu'il n'y a rien a decrire, et le prouve.

    La file de capture reclamait un bloc `unlock` pour 27 collections et des
    `items` pour sept d'entre elles. La lecture des captures montre que ce
    manque n'existe pas : les six Incursive Investigation sont des compteurs a
    objectif unique (« gagner 150 poussieres fractalines », « lier 7 runes
    legendaires »), les masteries sont le meta de leur categorie. Le modele
    Ad Infinitum -- prerequis, objet declencheur, recompense -- n'a rien a y
    decrire, et un compteur n'a pas d'etapes a lister.

    Sans facon d'ecrire cette absence, la file gardait des lignes que personne
    ne pouvait fermer, et la seule sortie etait d'inventer un bloc vide. Mais
    une absence affirmee sans preuve vaut l'invention qu'elle remplace : chaque
    absence porte la capture qui l'etablit, et elle doit exister au depot.
    Meme marche que `cadence_ref`.

    UN drapeau, mais DEUX faits distincts, parce qu'ils ne vont pas ensemble :
    les treize masteries n'ont pas de deblocage ET ont des etapes -- elles
    vivent dans `meta_eligible`. Les confondre aurait declare sans etapes
    treize collections qui en ont 550 a elles toutes.
    """
    for lk, lv in sorted(data.get("legendaries", {}).items()):
        if not isinstance(lv, dict):
            continue
        for ck, cv in sorted((lv.get("collections") or {}).items()):
            if not isinstance(cv, dict):
                continue
            abs_ = cv.get("absences_ref")
            if abs_ is None:
                continue
            label = f"legendaries/{lk}/collections/{ck}"
            if not isinstance(abs_, dict) or not abs_:
                errors.append(f"{label} : absences_ref doit etre un objet non vide, recu {abs_!r}")
                continue
            inconnus = sorted(set(abs_) - ABSENCE_KINDS)
            if inconnus:
                errors.append(
                    f"{label} : absences_ref declare {inconnus}, hors de {sorted(ABSENCE_KINDS)}"
                )
            for quoi, ref in sorted(abs_.items()):
                if quoi not in ABSENCE_KINDS:
                    continue
                if not (isinstance(ref, str) and ref.startswith("wiki:") and ref[5:].strip()):
                    errors.append(
                        f"{label} : absences_ref.{quoi} doit nommer une page, "
                        f"sous la forme 'wiki:Titre' — recu {ref!r}"
                    )
                    continue
                if quoi == "unlock" and cv.get("unlock"):
                    errors.append(
                        f"{label} : porte a la fois unlock et absences_ref.unlock — "
                        "l'un dit comment ca se debloque, l'autre que ca ne se debloque pas"
                    )
                if quoi == "items" and cv.get("items"):
                    errors.append(
                        f"{label} : porte {len(cv['items'])} etapes et absences_ref.items, "
                        "qui affirme qu'il n'y en a pas"
                    )
                page = ref.split("wiki:", 1)[1].split(" ")[0]
                slug = re.sub(r"[^a-z0-9]+", "_", page.lower()).strip("_") + ".html"
                if not (HERE / "ressources" / "wiki" / slug).exists():
                    errors.append(
                        f"{label} : absences_ref.{quoi} pointe '{page}', dont la capture "
                        f"({slug}) n'est pas au depot — une absence affirmee sans preuve"
                    )

def check_collection_unlocks(data, errors, warnings):
    """Le deblocage des collections : prose exacte, porte testable.

    text dit COMMENT debloquer, gate dit SI c'est debloque. Seul gate se filtre.
    Une porte mal formee est pire qu'une porte absente : l'absence laisse la
    collection visible, une porte cassee peut la faire disparaitre de l'onglet
    alors que le joueur pouvait la lancer.
    """
    unlocks = data.get("collection_unlocks")
    if not isinstance(unlocks, dict):
        warnings.append("collection_unlocks absent : aucun bloc de deblocage cote sources")
        return

    legs = data.get("legendaries", {})
    for aid, entry in sorted(unlocks.items()):
        label = f"collection_unlocks[{aid}]"
        if not aid.isdigit():
            errors.append(f"{label} : la cle doit etre l'id numerique du succes")
        unknown = sorted(set(entry) - UNLOCK_FIELDS)
        if unknown:
            errors.append(f"{label} : champs inattendus {unknown}")

        text = entry.get("text")
        if not (isinstance(text, dict) and text.get("fr") and text.get("en")):
            errors.append(f"{label} : text doit porter fr et en")

        # legendary est une liste : un succes partage entre deux legendaires ne
        # doit exister qu'une fois, sous peine de deux textes qui divergent.
        owners = entry.get("legendary")
        if not (isinstance(owners, list) and owners):
            errors.append(f"{label} : legendary doit etre une liste non vide")
        else:
            for lid in owners:
                if lid not in legs:
                    errors.append(f"{label} : legendary '{lid}' absent de legendaries")

        for i, gate in enumerate(entry.get("gate") or []):
            glabel = f"{label}.gate[{i}]"
            if not isinstance(gate, dict):
                errors.append(f"{glabel} : n'est pas un objet")
                continue
            gtype = gate.get("type")
            if gtype not in GATE_TYPES:
                errors.append(
                    f"{glabel} : type '{gtype}' inconnu — l'API du compte ne sait pas "
                    f"le trancher (attendus : {', '.join(sorted(GATE_TYPES))})"
                )
                continue
            required = GATE_TYPES[gtype]
            if gate.get(required) in (None, ""):
                errors.append(f"{glabel} : type '{gtype}' exige le champ '{required}'")
            admis = {"type", required, "note"} | GATE_EXTRA.get(gtype, set())
            if gtype == "mastery" and ("track" in gate) != ("tier" in gate):
                errors.append(
                    f"{glabel} : track et tier se posent ensemble — un palier sans piste, ou "
                    "l'inverse, ne se compare a rien"
                )
            for extra in set(gate) - admis:
                errors.append(f"{glabel} : champ '{extra}' hors schema pour le type '{gtype}'")

    # Un unlock reste-t-il en dur dans le JSX ? Deux sources de verite pour la
    # meme phrase, c'est la derive garantie.
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if jsx:
        text = jsx[-1].read_text(encoding="utf-8")
        left = text.count("unlock: {")
        if left:
            warnings.append(
                f"{jsx[-1].name} : {left} bloc(s) unlock encore ecrits en dur dans le JSX — "
                "ils font doublon avec collection_unlocks depuis la migration"
            )
        if "collection_unlocks" not in text:
            warnings.append(
                "collection_unlocks n'est lu nulle part dans le JSX — les blocs de "
                "deblocage ne s'afficheront pas tant que la passe finale n'est pas faite"
            )


def check_guide_coverage(data, errors, warnings):
    """L'onglet Guide doit s'ouvrir sur la donnee, pas sur un drapeau.

    Il ne contient rien : il rend legendaries[].guide. Tant que son ouverture
    dependait d'un isGuideTrinket ecrit a la main, les deux ensembles ont
    derive — deux guides rediges que rien n'affichait, un onglet ouvert sur du
    vide. La condition doit donc etre la presence du guide lui-meme.
    """
    tabs = (data.get("tab_contract") or {}).get("tabs") or {}
    when = (tabs.get("guide") or {}).get("when") or {}
    if when.get("present") != "guide" or when.get("from") != "sources":
        errors.append(
            "tab_contract.tabs[guide].when doit etre {present: 'guide', from: 'sources'} — "
            "toute autre condition reintroduit la derive entre guides ecrits et guides affiches"
        )

    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    text = jsx[-1].read_text(encoding="utf-8")
    n = text.count("isGuideTrinket")
    if n:
        warnings.append(
            f"{jsx[-1].name} : isGuideTrinket apparait {n} fois alors que le contrat pilote "
            "desormais l'onglet Guide — drapeau residuel"
        )


def check_chars_tab_duplication(data, errors, warnings):
    """Le rendement des monnaies de carte ne doit exister qu'en cadence.

    L'onglet Persos derivait un rendement quotidien de champs propres
    (farmType, perCharPerDay, perAccountPerDay) tenus dans le JSX. Depuis que
    ces plafonds sont en cadence, les garder ferait deux chiffres pour une
    seule realite, et rien ne garantirait qu'ils bougent ensemble.
    """
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    text = jsx[-1].read_text(encoding="utf-8")
    # farmType est volontairement absent : il vit encore sur les metas, ou il
    # pilote un badge affiche. Seuls les champs de rendement chiffre faisaient
    # doublon avec la cadence.
    for field in ("perCharPerDay", "perAccountPerDay", "heartBundle"):
        n = text.count(field)
        if n:
            warnings.append(
                f"{jsx[-1].name} : {field} apparait {n} fois — le rendement des monnaies de "
                "carte vit desormais en cadence, ce champ fait doublon"
            )


TAB_PREDICATES = {"count", "flag", "present", "any_of", "computed"}
TAB_FIELDS = {"label", "when", "replaces", "rationale"}


def _tab_predicate_errors(pred, label, rules, out):
    if not isinstance(pred, dict):
        out.append(f"{label} : le predicat n'est pas un objet")
        return
    kinds = sorted(set(pred) & TAB_PREDICATES)
    if len(kinds) != 1:
        out.append(
            f"{label} : un predicat porte exactement un type parmi "
            f"{', '.join(sorted(TAB_PREDICATES))} (trouve : {kinds or 'aucun'})"
        )
        return
    kind = kinds[0]
    if kind == "any_of":
        subs = pred["any_of"]
        if not isinstance(subs, list) or not subs:
            out.append(f"{label} : any_of doit etre une liste non vide")
            return
        for i, sub in enumerate(subs):
            _tab_predicate_errors(sub, f"{label}.any_of[{i}]", rules, out)
        return
    if kind == "count" and not isinstance(pred.get("min"), int):
        out.append(f"{label} : un predicat count exige un min entier")
    if kind == "computed" and pred["computed"] not in rules:
        out.append(
            f"{label} : regle calculee '{pred['computed']}' non declaree dans "
            "tab_contract.computed_rules — une regle non nommee est une liste noire deguisee"
        )
    for extra in set(pred) - {kind, "min", "from"}:
        out.append(f"{label} : champ '{extra}' hors schema pour un predicat {kind}")


def check_tab_contract(data, errors, warnings):
    """L'ouverture d'un onglet se deduit de la donnee, jamais d'une liste d'ids.

    Une condition ecrite en dur dans le JSX oblige a modifier du code a chaque
    legendaire ajoute, et la regle n'existe alors nulle part : elle est
    eparpillee dans une negation. Le contrat la rend lisible et verifiable.
    """
    contract = data.get("tab_contract")
    if not isinstance(contract, dict):
        warnings.append("tab_contract absent : l'ouverture des onglets reste codee dans le JSX")
        return

    tabs = contract.get("tabs")
    order = contract.get("order")
    rules = contract.get("computed_rules") or {}
    if not isinstance(tabs, dict) or not tabs:
        errors.append("tab_contract.tabs doit etre un objet non vide")
        return
    if not isinstance(order, list):
        errors.append("tab_contract.order doit etre une liste")
        order = []

    missing = sorted(set(tabs) - set(order))
    extra = sorted(set(order) - set(tabs))
    if missing:
        errors.append(f"tab_contract.order : onglets definis mais jamais ordonnes {missing}")
    if extra:
        errors.append(f"tab_contract.order : onglets ordonnes mais jamais definis {extra}")
    if len(order) != len(set(order)):
        errors.append("tab_contract.order : un onglet apparait deux fois")

    for tid, spec in sorted(tabs.items()):
        label = f"tab_contract.tabs[{tid}]"
        if not isinstance(spec, dict):
            errors.append(f"{label} : n'est pas un objet")
            continue
        for unknown in sorted(set(spec) - TAB_FIELDS):
            errors.append(f"{label} : champ inattendu '{unknown}'")
        lab = spec.get("label")
        if not (isinstance(lab, dict) and lab.get("fr") and lab.get("en")):
            errors.append(f"{label} : label doit porter fr et en")
        if "when" not in spec:
            errors.append(f"{label} : aucun predicat when — l'onglet s'ouvrirait toujours")
        else:
            _tab_predicate_errors(spec["when"], f"{label}.when", rules, errors)

    for name in sorted(rules):
        if not isinstance(rules[name], dict) or not rules[name].get("fr"):
            errors.append(f"tab_contract.computed_rules[{name}] : doit etre decrite en fr et en en")

    # Un onglet remplace ne doit pas subsister sous son ancien nom.
    replaced = {old for spec in tabs.values() if isinstance(spec, dict)
                for old in (spec.get("replaces") or [])}
    for old in sorted(replaced & set(tabs)):
        errors.append(
            f"tab_contract : '{old}' est declare remplace et existe pourtant toujours comme onglet"
        )

    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    text = jsx[-1].read_text(encoding="utf-8")
    if "tab_contract" not in text:
        warnings.append(
            "tab_contract n'est lu nulle part dans le JSX — les onglets restent construits par "
            "les listes d'identifiants tant que la passe finale n'est pas faite"
        )
    for old in sorted(replaced | {"chars"}):
        if f'id: "{old}"' in text:
            warnings.append(
                f'{jsx[-1].name} : l\'onglet "{old}" est encore construit en dur alors que le '
                "contrat le remplace"
            )


# Suffixes de cle admis dans qty. Les deux premiers sont lus par le JSX ; les
# deux suivants sont declares mais pas encore branches, et l'audit le rappelle.
# Suffixes de cle admis dans qty. Le premier est lu par le JSX (per_piece) ;
# les 18 combinaisons poids x emplacement (__piece_light_helm ... __piece_
# heavy_boots) le sont aussi, generees plutot qu'ecrites a la main -- une
# valeur PAR PIECE REELLEMENT confirmee, jamais un set complet ni interpolee.
_ARMOR_POIDS = ("light", "medium", "heavy")
_ARMOR_SLOTS = ("helm", "shoulders", "chest", "gloves", "legs", "boots")
QTY_SUFFIXES = (("__per_piece", "__full_set", "__per_unit", "__onetime")
                + tuple(f"__piece_{p}_{s}" for p in _ARMOR_POIDS for s in _ARMOR_SLOTS))
QTY_SUFFIXES_RENDUS = ("__per_piece", "__full_set") + QTY_SUFFIXES[4:]


def check_qty_levels(data, errors, warnings):
    """Une quantite ne veut pas dire la meme chose selon sa cle.

    Dans qty, une cle qui designe un COMPOSANT est une quantite PAR PARENT, que
    la cascade multiplie. Une cle qui designe un LEGENDAIRE est un total deja
    aplati, lu tel quel. Meme syntaxe, deux sens : c'est la source des erreurs
    de facteur constatees sur ce projet (Dragonite 250 au lieu de 100,
    reliques d'Ad Infinitum a un facteur 7, Branded Mass 300 au lieu de 660).
    Le nom d'une cle inconnue des deux mondes est une faute de frappe qui fait
    disparaitre une exigence en silence.
    """
    comps = data.get("craft_components", {})
    legs = set(data.get("legendaries", {}))
    node = data.get("armor_sets")
    if isinstance(node, dict):
        legs |= set(node)
    # Pseudo-legendaires du selecteur, sans entree propre cote sources.
    legs |= {"t6", "weapons", "trinkets", "upgrades", "prismatic", "obsidian",
             "gen1_all", "gen2_all", "gen3_all", "legendary_trinkets"}

    for cid, comp in sorted(comps.items()):
        qty = comp.get("qty")
        if not isinstance(qty, dict):
            continue
        par_parent, aplatis, inconnues = [], [], []
        for key, val in qty.items():
            if isinstance(val, str):
                continue  # quantite variable, affichee telle quelle
            if not isinstance(val, (int, float)):
                errors.append(f"craft_components/{cid} : qty['{key}'] n'est pas un nombre")
                continue
            # Suffixes du calcul des sets d'armure, resolus avant de trancher.
            base = key
            for suffix in QTY_SUFFIXES:
                if base.endswith(suffix):
                    base = base[: -len(suffix)]
            key = base
            if key in comps:
                par_parent.append(key)
            elif key in legs or key.startswith(("gen1_", "gen2_", "gen3_", "armor_")):
                aplatis.append(key)
            else:
                inconnues.append(key)
        for key in sorted(inconnues):
            errors.append(
                f"craft_components/{cid} : qty['{key}'] ne designe ni un composant ni un "
                "legendaire connu — l'exigence ne sera comptee nulle part"
            )
        # Un composant peut legitimement etre exige EN DIRECT par un legendaire
        # et PAR PARENT via un intermediaire : les gifts condenses sont demandes
        # par le Mystic Tribute et, separement, par Selachimorpha. Ce melange
        # n'est suspect que si les deux chemins aboutissent au MEME legendaire,
        # auquel cas l'exigence est comptee deux fois.
        if par_parent and aplatis:
            # La portee d'un parent est TRANSITIVE. Ne regarder qu'un cran au
            # dessus laissait passer les chaines : jade_runestone portait 100 en
            # direct sur seize gen3 ET une arete vers gift_of_the_dragon_empire,
            # dont le qty ne cite aucun legendaire mais gift_of_jade_mastery,
            # qui les cite tous. Deux cents runes de jade annoncees au lieu de
            # cent, sans un mot de l'audit.
            def _portee(cid_, vu=None):
                if vu is None:
                    vu = set()
                if cid_ in vu:
                    return set()
                vu.add(cid_)
                out = set()
                for k in (comps.get(cid_, {}).get("qty") or {}):
                    b = k.split("__")[0]
                    if b in comps:
                        out |= _portee(b, vu)
                    else:
                        out.add(b)
                return out

            # Atteindre n'est pas compter. glob_of_ectoplasm atteint Aurora par
            # huit chemins qui, tous, valent zero pour ce legendaire : la cle a
            # plat est seule a compter et il n'y a aucun doublon. On n'avertit
            # donc que si la cascade contribue REELLEMENT.
            def _total(leg):
                t, exp = {}, {}
                for c2, comp2 in comps.items():
                    v = (comp2.get("qty") or {}).get(leg)
                    if isinstance(v, int):
                        t[c2] = t.get(c2, 0) + v
                for _ in range(10):
                    add = {}
                    for c2, comp2 in comps.items():
                        for k2, v2 in (comp2.get("qty") or {}).items():
                            if isinstance(v2, int) and k2 in comps and t.get(k2, 0) > 0:
                                add[c2] = add.get(c2, 0) + v2 * t[k2]
                    bouge = False
                    for c2, v2 in add.items():
                        if exp.get(c2, 0) != v2:
                            t[c2] = t.get(c2, 0) - exp.get(c2, 0) + v2
                            exp[c2] = v2
                            bouge = True
                    if not bouge:
                        break
                return t

            atteints = set()
            for parent in par_parent:
                for lid in _portee(parent):
                    if _total(lid).get(parent, 0) > 0:
                        atteints.add(lid)
            # Un chevauchement peut etre legitime : Vision demande 250
            # ectoplasmes au titre de l'exigence commune a tous les
            # legendaires, PLUS 300 pour ses encapsulateurs. Le declarer se
            # fait entite par entite, avec provenance, et non en assouplissant
            # la regle — sinon le prochain vrai doublon passerait aussi.
            verifies = set(comp.get("qty_overlap_verified") or [])
            for lid in verifies:
                if lid not in {a.split("__")[0] for a in aplatis}:
                    warnings.append(
                        f"craft_components/{cid} : qty_overlap_verified cite '{lid}', qui n'est "
                        "pas un total aplati de ce composant — declaration obsolete"
                    )
            double = sorted(({a.split("__")[0] for a in aplatis} & atteints) - verifies)
            if double:
                warnings.append(
                    f"craft_components/{cid} : '{double[0]}' est atteint a la fois en direct et "
                    f"via {', '.join(sorted(par_parent)[:2])} — l'exigence risque d'etre comptee "
                    "deux fois"
                )

    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if jsx:
        text = jsx[-1].read_text(encoding="utf-8")
        for suffix in QTY_SUFFIXES:
            porteurs = [c for c, comp in comps.items()
                        if isinstance(comp.get("qty"), dict)
                        and any(k.endswith(suffix) for k in comp["qty"])]
            # Une cle peut etre lue sans jamais apparaitre en toutes lettres :
            # les __piece_{poids}_{emplacement} sont bati(e)s en template
            # (`${legId}__piece_${poids}_${slot}`) et comptees dans
            # computeGrandTotal. Chercher la chaine litterale produisait 17
            # faux positifs annoncant « comptees nulle part » des exigences
            # qui le sont bel et bien. On accepte donc aussi la racine du
            # suffixe suivie d'une interpolation.
            racine = "__" + suffix.lstrip("_").split("_")[0]
            lu = suffix in text or f"{racine}_${{" in text
            if porteurs and not lu:
                warnings.append(
                    f"suffixe de qty '{suffix}' : {len(porteurs)} composant(s) l'utilisent "
                    f"(ex. {porteurs[0]}), aucune lecture dans {jsx[-1].name} — ces exigences "
                    "ne sont comptees nulle part"
                )

    # Un identifiant present des deux cotes est un piege arme : la cascade lit la
    # cle comme un composant, la boucle de depart la lit comme un legendaire. Tant
    # que le composant homonyme reste a zero, rien ne se voit ; le jour ou il
    # recoit une quantite, chaque exigence est comptee deux fois.
    # Regle durcie le 20/08/2026, une fois le dernier homonyme desamorce : ce
    # n'est plus une dette a surveiller mais une faute a refuser. Un identifiant
    # partage rend TOUTE reference ambigue, et l'ambiguite ne se voit qu'au jour
    # ou elle double une exigence.
    for cid in sorted(set(comps) & legs):
        citants = sorted(c for c, comp in comps.items()
                         if isinstance(comp.get("qty"), dict) and cid in comp["qty"])
        errors.append(
            f"'{cid}' existe a la fois comme composant et comme legendaire"
            + (f", et {len(citants)} composant(s) le citent dans qty "
               f"({', '.join(citants[:3])})" if citants else "")
            + " — renommer l'un des deux ; une cle de qty ne peut pas designer les deux a la fois"
        )

    # Une chaine doit se refermer : tout parent cite doit exister, et needed_for
    # doit refleter le meme lien que qty, sans quoi l'arbre des gifts affiche un
    # composant que le calcul ignore, ou l'inverse.
    for cid, comp in sorted(comps.items()):
        for key in (comp.get("qty") or {}):
            if key in comps and key not in legs:
                nf = comp.get("needed_for") or []
                if key not in nf:
                    warnings.append(
                        f"craft_components/{cid} : qty pointe vers '{key}' mais needed_for ne le "
                        "cite pas — l'arbre des gifts et le calcul divergent"
                    )


# _meta.common_required a ete supprime le 27/08/2026 : c'etait une table
# parallele qui portait des exigences directes la ou l'affichage attendait des
# totaux. La regle qui la comparait a qty disparait avec elle. La source unique
# est desormais craft_components[].qty, developpee par computeGrandTotal.


def check_contract_flags_exist(data, errors, warnings):
    """Un flag demande par tab_contract doit exister dans le JSX.

    Les onglets Armes et Colifichets sont restes morts sans bruit : le contrat
    demandait isWeapons et isTrinkets, le JSX ne connait que isWeaponTracker et
    isTrinketTracker. Un flag inconnu vaut undefined, donc faux, donc l'onglet
    ne s'affiche jamais et rien ne le signale.
    """
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    src = jsx[-1].read_text(encoding="utf-8")
    demandes = set(re.findall(r'"flag":\s*"([^"]+)"', json.dumps(data.get("tab_contract") or {})))
    for flag in sorted(demandes):
        if not re.search(r"\b" + re.escape(flag) + r":\s*true", src):
            errors.append(
                f"tab_contract demande le flag '{flag}', absent de {jsx[-1].name} — "
                "l'onglet ne s'affichera jamais"
            )


def check_no_parallel_common_table(data, errors, warnings):
    """Interdit la resurrection de la table parallele."""
    if "common_required" in (data.get("_meta") or {}):
        errors.append(
            "_meta.common_required est de retour — table parallele supprimee le 27/08/2026 ; "
            "les exigences en materiaux communs vivent dans craft_components[].qty"
        )

def check_obsidian_gift_split(data, errors, warnings):
    """Les gifts condenses d'Obsidienne : 3 et 3, pas 6 de chaque.

    Un set demande une seule gift par piece, mais repartie sur deux types :
    Might sur gants, jambieres et bottes, Magic sur coiffe, epaulieres et
    plastron. La table emplacement -> type vit dans le JSX, liee aux
    identifiants de succes ; la quantite vit dans les sources. Les deux doivent
    concorder, sinon le total d'un set est faux d'un facteur 2 — ce qui a
    reellement ete le cas jusqu'au 20/08/2026.
    """
    cc = data.get("craft_components", {})
    jsx = sorted(
        HERE.glob("gw2_legendary_tracker_v*.jsx"),
        key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)),
    )
    if not jsx:
        return
    text = jsx[-1].read_text(encoding="utf-8")
    for gid, marqueur in (("gift_of_condensed_might", "mighty"),
                          ("gift_of_condensed_magic", "magical")):
        comp = cc.get(gid)
        if not isinstance(comp, dict):
            continue
        declare = (comp.get("qty") or {}).get("obsidian__full_set")
        if declare is None:
            continue
        # Emplacements portant ce type dans le bloc arcanum du JSX.
        emplacements = len(re.findall(rf'gift:\s*"{marqueur}"', text))
        if emplacements and declare != emplacements:
            errors.append(
                f"craft_components/{gid} : qty['obsidian__full_set'] = {declare} mais "
                f"{emplacements} emplacement(s) portent gift: '{marqueur}' dans le JSX — "
                "la quantite et la repartition par emplacement divergent"
            )
    total = sum(
        len(re.findall(rf'gift:\s*"{m}"', text)) for m in ("mighty", "magical")
    )
    if total and total != 6:
        errors.append(
            f"bloc arcanum : {total} emplacements portent un gift, il en faut exactement 6"
        )


def check_recipe_components(data, errors, warnings):
    """Tout composant cite dans une recette doit exister.

    legendaries[].components enumere ce que la Forge mystique consomme. Un
    identifiant qui n'existe pas dans craft_components est un maillon absent :
    la cascade s'arrete la, et le legendaire annonce moins que son cout reel.
    C'est ainsi que Coalescence affichait zero trophee T6 et que les 21 armes
    gen1 en affichaient autant, faute des gifts Magic et Might.
    """
    cc = data.get("craft_components", {})
    for lid, leg in sorted(data.get("legendaries", {}).items()):
        if not isinstance(leg, dict):
            continue
        for cid in (leg.get("components") or []):
            if isinstance(cid, str) and cid not in cc:
                warnings.append(
                    f"legendaries/{lid} : la recette cite '{cid}', absent de craft_components — "
                    "la chaine s'arrete la, et le cout annonce est incomplet"
                )


def check_precursor_is_tier_three(data, errors, warnings):
    """Le precurseur d'une arme a collections est le titre de son palier III.

    Les collections d'une arme forment une chaine, et le TROISIEME palier est
    celui qui rend le precurseur — son titre le nomme litteralement : Bolt III:
    Zap, HOPE III: Prototype, Nevermore III: The Raven Staff. La regle vaut pour
    les 21 armes gen1 comme pour les quatre gen2 a collections, sans exception.

    Une premiere version de cette regle confrontait le precurseur a l'unlock_item
    du DERNIER palier. Elle tenait sur la gen2, qui a un palier IV ouvert par le
    precurseur, et se trompait sur toute la gen1, qui s'arrete au III : Bolt
    n'ouvre rien avec Zap, il le produit. Bolt l'a fait tomber des sa premiere
    integration. Le palier III est le point fixe des deux familles.

    C'est ainsi que les quatre gen2 de HoT etaient fausses en meme temps :
    Astralaria portait The Device, son palier I ; HOPE portait The Mechanism, qui
    appartient a Astralaria ; Nevermore et Chuka portaient des noms absents de la
    table « Precursor weapon » du wiki.
    """
    for lid, leg in sorted(data.get("legendaries", {}).items()):
        if not isinstance(leg, dict):
            continue
        prec = leg.get("precursor")
        cols = leg.get("collections")
        if not prec or not isinstance(cols, dict):
            continue
        titres = []
        for c in cols.values():
            if not isinstance(c, dict):
                continue
            nom = c.get("name")
            nom = nom.get("en") if isinstance(nom, dict) else nom
            if nom and re.search(r"\bIII\b", nom):
                titres.append(nom)
        if not titres:
            continue  # arme sans palier III : rien a confronter
        attendus = {t.split(": ", 1)[1] for t in titres if ": " in t}
        if attendus and prec not in attendus:
            errors.append(
                f"legendaries/{lid} : precursor '{prec}' mais le palier III s'intitule "
                f"{sorted(titres)} — le palier III nomme le precurseur, "
                "et la table « Precursor weapon » du wiki tranche"
            )


def check_no_flat_weapon_lists(data, errors, warnings):
    """Aucune liste plate d'armes a cote de legendaries.

    gen1_weapons, gen2_weapons et gen3_weapons decrivaient les memes armes que
    legendaries, avec les memes champs, et personne ne les lisait. Elles ont
    derive exactement comme common_required avant elles : quand v182 a retire
    douze fiches inventees de legendaries, les listes plates les ont gardees —
    Tigris promu arme a part entiere alors qu'il est le precurseur de Chuka,
    quatre Aurene's qui n'existent pas. Une donnee qui n'a qu'une source ne peut
    pas diverger d'elle-meme.
    """
    for family in ("gen1_weapons", "gen2_weapons", "gen3_weapons"):
        if family in data:
            errors.append(
                f"{family} : liste plate d'armes recreee a cote de legendaries — "
                "la fiche d'une arme vit dans legendaries et nulle part ailleurs"
            )


def check_collection_name_bilingual(data, errors, warnings):
    """Le nom d'une collection est un couple fr/en, sans exception.

    167 collections le portaient ainsi et quatre en chaine simple — celles
    d'Aurora et de Vision, les plus anciennes du fichier, ecrites avant que la
    convention existe. Le JSX les tolerait par NXS, donc rien ne cassait : la
    divergence etait invisible a l'usage et n'attendait qu'un lecteur plus strict
    pour le devenir. Une meme donnee ne se lit pas de deux formes.

    Le francais ne se fabrique pas : il vient du dump des succes. Une collection
    sans traduction connue porte fr: null, jamais une copie de l'anglais.
    """
    for lid, leg in sorted(data.get("legendaries", {}).items()):
        if not isinstance(leg, dict):
            continue
        for ck, c in sorted((leg.get("collections") or {}).items()):
            if not isinstance(c, dict):
                continue
            nom = c.get("name")
            if nom is None:
                continue
            if not isinstance(nom, dict):
                errors.append(
                    f"legendaries/{lid}/collections/{ck} : name est une chaine "
                    f"({nom!r}) — le nom d'une collection est un couple fr/en"
                )
            elif "en" not in nom or "fr" not in nom:
                errors.append(
                    f"legendaries/{lid}/collections/{ck} : name incomplet "
                    f"({sorted(nom)}) — il faut les deux cles fr et en, fr: null si inconnue"
                )
            elif isinstance(nom.get("fr"), str) and nom["fr"] == nom.get("en"):
                warnings.append(
                    f"legendaries/{lid}/collections/{ck} : name fr identique a en — "
                    "un anglais recopie dans le champ francais n'est pas une traduction"
                )


def check_gen3_precursor_suffix(data, errors, warnings):
    """Le precurseur d'une gen3 reprend le suffixe de l'arme.

    Les seize gen3 suivent une regle sans exception : Aurene's Claw se forge
    depuis Dragon's Claw, Aurene's Argument depuis Dragon's Argument. Le suffixe
    est partage, seul le prefixe change.

    Douze des seize portaient des precurseurs inventes de la forme « Focus of
    Aurene's Wisdom », et les types allaient avec, decales en cascade : Argument
    donne Focus au lieu de Pistol, Gaze Pistol au lieu de Focus. Aucune de ces
    valeurs n'existe dans le jeu. Elles ont survecu au nettoyage de v182, qui
    n'avait corrige que Fang, Flight, Tail et Wing.

    Le don, lui, ne suit PAS toujours : Aurene's Voice se forge avec le « Gift of
    Aurene's Horn ». Cette regle ne controle donc que le precurseur.
    """
    for lid, leg in sorted(data.get("legendaries", {}).items()):
        if not isinstance(leg, dict) or leg.get("gen") != "gen3":
            continue
        nom = leg.get("name") or ""
        prec = leg.get("precursor")
        if not nom.startswith("Aurene's ") or not prec:
            continue
        attendu = "Dragon's " + nom.split("'s ", 1)[1]
        if prec != attendu:
            errors.append(
                f"legendaries/{lid} : precursor '{prec}' mais l'arme s'appelle "
                f"'{nom}' — une gen3 se forge depuis '{attendu}'"
            )


def check_no_duplicate_collection_id(data, errors, warnings):
    """Deux collections d'une meme legendaire ne partagent pas un identifiant.

    Vision portait vision_1 et vis_meta_1 sur le succes 4762, vision_2 et
    vis_meta_2 sur le 4771. Les premieres avaient les champs editoriaux — note
    de deblocage, recompense, sous-collections, les 24 sanctuaires avec carte et
    point de passage. Les secondes n'avaient que les bits de l'API et le total.
    Aucun champ n'entrait en conflit, donc rien ne se contredisait a l'ecran :
    la moitie des donnees etait simplement invisible, rattachee a l'entree que
    le rendu ne regardait pas.

    C'est le motif de common_required et des listes plates d'armes, une fois de
    plus : deux entrees pour une meme chose finissent par diverger, ou par se
    partager l'information sans que personne ne s'en apercoive.
    """
    for lid, leg in sorted(data.get("legendaries", {}).items()):
        if not isinstance(leg, dict):
            continue
        vus = {}
        for ck, c in sorted((leg.get("collections") or {}).items()):
            if not isinstance(c, dict):
                continue
            aid = c.get("id")
            if aid is None:
                continue
            if aid in vus:
                errors.append(
                    f"legendaries/{lid} : les collections '{vus[aid]}' et '{ck}' portent "
                    f"toutes deux le succes {aid} — une seule entree par succes"
                )
            else:
                vus[aid] = ck


def check_needed_for_chiffre(data, errors, warnings):
    """Un lien declare dans needed_for doit porter sa quantite dans qty.

    craft_components decrit deja un arbre de craft complet : `qty` accepte comme
    cle un identifiant de COMPOSANT et non seulement de legendaire, et
    computeGrandTotal propage ces liens en cascade sur six passes. Le graphe
    existe donc, chiffre, jusqu'a la profondeur voulue.

    Mais deux champs decrivent les memes aretes. `needed_for` porte le graphe
    complet, `qty` seulement les aretes chiffrees. La mesure du 05/09/2026 donne
    100 aretes declarees dans needed_for sans quantite correspondante, et ZERO
    dans l'autre sens : `qty` est un sous-ensemble strict. Ce n'est donc pas une
    contradiction entre deux tables, c'est une table complete et une table
    partielle qui se ressemblent.

    La consequence est silencieuse et deja active. L'onglet Composants construit
    son arbre par index inverse sur needed_for, tandis que les totaux se
    calculent sur qty : un composant peut s'afficher sous un gift tout en pesant
    zero dans le cout annonce. gift_of_battle et bloodstone_shard se rangent
    ainsi sous gift_of_mastery sans y compter pour une seule unite.

    Ce controle avertit tant que les quantites manquent. Une fois les 100 aretes
    chiffrees, needed_for devient exactement derivable de qty et n'a plus lieu
    d'etre stocke : le JSX le recalculera par index inverse, et cette regle
    passera en erreur.
    """
    cc = data.get("craft_components", {})
    # Une arete couverte par un alt_group N'EST PAS une arete sans quantite : sa
    # quantite est portee par alt_groups[gid].qty, une seule fois pour les N
    # options. Le JSX l'exige meme -- computeGrandTotal ne compte que l'option
    # choisie, et les options ne doivent porter AUCUNE cle qty sur ces cibles,
    # sinon l'option non retenue serait comptee quand meme. Chercher la quantite
    # dans qty pour ces aretes reclamait donc exactement ce que le calcul
    # interdit. Les six orbes de gift_of_infused_gems sont dans ce cas.
    couvertes_alt = set()
    for groupe in (data.get("alt_groups") or {}).values():
        if not isinstance(groupe, dict):
            continue
        for cible in (groupe.get("targets") or []):
            for option in (groupe.get("options") or []):
                couvertes_alt.add((option, cible))
    manquantes = []
    inverses = []
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        declares = {
            p for p in (comp.get("needed_for") or [])
            if p in cc and (cid, p) not in couvertes_alt
        }
        chiffres = {
            str(k).split("__")[0]
            for k in (comp.get("qty") or {})
            if str(k).split("__")[0] in cc
        }
        for parent in sorted(declares - chiffres):
            manquantes.append(f"{cid} -> {parent}")
        for parent in sorted(chiffres - declares):
            inverses.append(f"{cid} -> {parent}")

    if manquantes:
        warnings.append(
            f"needed_for sans quantite : {len(manquantes)} arete(s) declarees et non "
            f"chiffrees dans qty — elles s'affichent dans l'arbre et pesent zero "
            f"dans les totaux. Voir DETTE_ARBRE_CRAFT.md. Liste : "
            + ", ".join(manquantes)
        )
    # Le sens inverse serait plus grave : une quantite propagee par la cascade
    # sans que l'arete soit declaree, donc un cout compte et jamais affiche.
    for lien in inverses:
        errors.append(
            f"qty sans needed_for : {lien} — la cascade compte cette arete mais "
            "l'arbre ne l'affiche pas"
        )


def check_api_id_unique(data, errors, warnings):
    """Deux composants ne peuvent pas porter le meme apiId.

    Un apiId identifie un objet du jeu. Deux entrees qui le partagent decrivent
    donc le meme objet, et l'onglet affiche deux lignes de meme nom dont les
    couts s'additionnent. C'est exactement ce qui faisait annoncer 3700 tickets
    d'escarmouche a Conflux au lieu de 1850, et 600 eclats a Klobjarne au lieu
    de 100.

    Ce controle est arrive apres coup : il aurait attrape les quatre doublons
    d'un coup, sans qu'il faille les decouvrir un par un en rapprochant des noms.
    """
    # Les identifiants de MONNAIE et d'OBJET vivent dans deux espaces separes :
    # 26 designe la monnaie « WvW Skirmish Claim Ticket » et, cote objets, tout
    # autre chose. Comparer les deux ensemble inventerait des collisions.
    cc = data.get("craft_components", {})
    par = {}
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        ident = comp.get("apiId") or comp.get("apiId_fix")
        if isinstance(ident, int):
            par.setdefault((comp.get("kind") == "currency", ident), []).append(cid)
    for (monnaie, ident), liste in sorted(par.items()):
        if len(liste) > 1:
            errors.append(
                f"apiId {'monnaie ' if monnaie else ''}{ident} porte par {len(liste)} composants : "
                + ", ".join(liste)
                + " — deux entrees pour un meme objet, le cout est compte deux fois"
            )


def check_api_id_contre_capture(data, errors, warnings):
    """L'apiId d'un composant doit valoir celui que sa propre page wiki annonce.

    Chaque page d'objet du wiki porte, en bas, un lien « API <id> ». Quand une
    capture de cette page existe dans ressources/wiki/, elle tranche : le wiki
    n'est jamais faux, notre lecture l'est.

    Ce controle est arrive apres coup, et il aurait attrape d'un coup les 22
    ecarts trouves le 16/09/2026 -- dont sept ou l'entree portait l'identifiant
    d'un AUTRE objet capture : essence_of_annihilation portait celui de Mystic
    Essence of Annihilation, gift_of_battle celui de Gift of Quip, gift_of_war
    celui de The Moot, nyr_hrammr celui de Klobjarne Geirr, orrax_contained
    celui d'Orrax Manifested. Un apiId faux ne fausse aucun total, mais il fait
    lire le stock du mauvais objet : le tracker annonce alors « 0 en stock »
    sur un materiau qu'on possede, ou l'inverse.

    check_api_id_unique ne les voyait pas : chacun de ces identifiants restait
    unique dans la base, il designait simplement le mauvais objet.

    L'identifiant est lu dans le lien « API » de la page elle-meme.

    Exception : les identifiants de MONNAIE vivent dans un autre espace que les
    identifiants d'objet. La page wiki d'un jeton de portefeuille affiche l'id
    de l'OBJET consommable qui le donne, pas celui de la monnaie ; comparer les
    deux inventerait des ecarts. Les composants marques kind == "currency", ou
    portant un apiIdNote qui documente le choix, sont donc exclus.
    """
    import re as _re
    from pathlib import Path as _Path

    cc = data.get("craft_components", {})
    # Lu directement dans les captures, pas dans un dump intermediaire : un
    # fichier derive se perimerait des le lot suivant, et c'est precisement le
    # genre de table parallele que ce projet s'interdit.
    dossier = _Path(__file__).resolve().parents[2] / "ressources" / "wiki"
    if not dossier.is_dir():
        return
    captures = {}
    motif = _re.compile(r'api\.guildwars2\.com/v2/items\?ids=(\d+)')
    for page in dossier.glob("*.html"):
        trouve = motif.search(page.read_text(encoding="utf-8", errors="ignore"))
        if trouve:
            captures[page.stem] = int(trouve.group(1))
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        attendu = captures.get(cid)
        if attendu is None:
            continue
        if comp.get("kind") == "currency" or "apiIdNote" in comp:
            continue
        # v50 : les objets « Item type: Service ».
        #
        # Airship Part, Lump of Aurillium, Ancient Coin, Unusual Coin et le
        # Jeton de fournisseur portent un identifiant d'OBJET sur leur page,
        # mais leur description dit « Takes effect immediately upon receipt » :
        # l'objet se convertit a la reception et ne sejourne JAMAIS en
        # inventaire. Le stock vit au portefeuille, sous un identifiant de
        # MONNAIE — 19, 22, 66, 62, 29.
        #
        # Lire l'identifiant d'objet, c'est lire zero a vie. Antoine l'a vu :
        # « je suis certain de n'avoir jamais eu de Airship Part dans mon
        # inventaire ». Sur l'Ancient Coin, cela cachait les 20 250 de Klobjarne
        # Geirr et les 50 000 d'Orrax.
        #
        # Ma regle « l'apiId de la page fait foi » confondait deux choses :
        # l'identifiant de la page designe SON SUJET, pas l'endroit ou le stock
        # se trouve. `apiId_objet` conserve celui de la page pour que le lien
        # reste tracable.
        if comp.get("apiId_objet") == attendu:
            continue
        actuel = comp.get("apiId")
        if actuel is None:
            warnings.append(
                f"craft_components/{cid} : pas d'apiId alors que sa capture wiki "
                f"annonce API {attendu} — le stock de cet objet ne peut pas etre lu"
            )
        elif actuel != attendu:
            errors.append(
                f"craft_components/{cid} : apiId = {actuel} alors que sa page wiki "
                f"annonce API {attendu} — le tracker lit le stock du mauvais objet"
            )


def check_nom_pluriel_double(data, errors, warnings):
    """Deux composants dont les noms ne different que par des « s ».

    Aucun nom d'OBJET de Guild Wars 2 n'est au pluriel — mais les MONNAIES du
    portefeuille le sont : l'API nomme la 33 « Ascended Shards of Glory ». Le
    doublon singulier/pluriel peut donc opposer un objet invente a un vrai
    objet, ou une monnaie legitime a un objet homonyme. D'ou l'avertissement
    plutot que l'erreur.

    Quatre entrees fictives
    ont pourtant vecu dans la base sous cette forme — Shards of Lowland Shore,
    Shards of Janthir Syntri, Shards of Mistburned Barrens, Shards of Bava
    Nisos — chacune doublant le cout de son singulier. Leurs apiId designaient
    une cape, un sceptre, un gizmo et un skin d'arc long.

    check_api_id_unique ne les attrape pas : elles portaient des identifiants
    differents, faux mais distincts. Le nom est ici le seul signal. La regle
    compare des formes ou tous les « s » ont saute, ce qui rapproche aussi
    « Curious Mursaat Remnant » et « Curious Mursaat Remnants » — un vrai
    couple, l'un etant le conteneur de l'autre. C'est donc un avertissement, a
    lever au cas par cas contre /v2/items.
    """
    cc = data.get("craft_components", {})
    familles = {}
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        n = comp.get("name")
        n = (n.get("en") or n.get("fr")) if isinstance(n, dict) else n
        if not isinstance(n, str):
            continue
        cle = re.sub(r"[^a-z0-9]", "", n.lower()).replace("s", "")
        familles.setdefault(cle, []).append((cid, n))
    # v45 : quand chaque membre de la famille a SA PROPRE capture wiki et que
    # ces captures annoncent des identifiants API differents, le couple n'est
    # pas une coquille de pluriel : ce sont deux objets du jeu. Gift of the
    # Desert et Gift of the Dessert sont deux dons reels, l'un du Desert de
    # Cristal, l'autre du festin d'Orrax. Le wiki tranche ; sans cette lecture
    # l'avertissement revenait a chaque passe et on rouvrait les memes pages.
    dossier = HERE / "ressources" / "wiki"
    motif = re.compile(r'api\.guildwars2\.com/v2/items\?ids=(\d+)')

    def _api_capture(cid):
        f = dossier / f"{cid}.html"
        if not f.is_file():
            return None
        t = motif.search(f.read_text(encoding="utf-8", errors="ignore"))
        return int(t.group(1)) if t else None

    for cle, liste in sorted(familles.items()):
        if len(liste) > 1:
            ids = [_api_capture(cid) for cid, _ in liste]
            if len(ids) == len(set(ids)) and all(i is not None for i in ids):
                continue
            warnings.append(
                "noms ne differant que par des « s » : "
                + ", ".join(f"{cid} ({n})" for cid, n in liste)
                + " — a verifier contre /v2/items, aucun objet GW2 n'a de nom au pluriel"
            )


# v64 : identifiant reserve de la voie gratuite d'un choix (moteur Python v8,
# JSX v300). Meme chaine dans les trois.
VOIE_LIBRE = "_recolte"


def check_alt_groups(data, errors, warnings):
    """`alt_groups` exprime un choix : exactement une option est comptee.

    La regle qui compte est la derniere : aucune option ne doit garder une cle
    `qty` sur une cible du groupe. Si elle la garde, la cible paie l'option par
    la cle ET par le groupe, et le double compte que la structure existe pour
    supprimer revient par la fenetre. C'est exactement l'etat dont on est
    parti : douze armes gen2 portaient les deux dons de maitrise a 1 chacun.
    """
    groupes = data.get("alt_groups") or {}
    cc = data.get("craft_components") or {}
    legs = data.get("legendaries") or {}
    # UNE VOIE D'ACQUISITION N'EST PAS UN COMPOSANT. J'ai modelise les huit
    # facons d'obtenir un trefle mystique en huit composants plus un groupe,
    # alors que la base portait deja ces voies dans `sources[]` et
    # `cadence.sources[]`, avec leurs prix et leurs plafonds, depuis le 11 aout.
    # Le meme fait a deux endroits, dont un seul tenu a jour : la table
    # parallele que le projet s'interdit. La quantite exigee et la voie
    # d'acquisition sont deux natures differentes ; `qty` porte la premiere,
    # `cadence.sources[]` la seconde, et `alt_groups` ne sert qu'aux choix
    # d'INGREDIENT a un niveau de la recette.
    for cid, c in cc.items():
        if c.get("kind") == "acquisition":
            errors.append(
                f"craft_components/{cid} : une voie d'acquisition n'est pas un "
                "composant. Elle se declare dans `sources[]` et, si elle a un "
                "plafond, dans `cadence.sources[]`."
            )
    for gid, g in groupes.items():
        label = f"alt_groups[{gid}]"
        options = g.get("options") or []
        if len(options) < 2:
            errors.append(f"{label} : un choix demande au moins deux options")
        for o in options:
            if o not in cc and o != VOIE_LIBRE:
                errors.append(f"{label} : option inconnue « {o} »")
        # v64 : la VOIE LIBRE (recolte, sources gratuites) n'est pas un
        # composant -- une voie d'acquisition n'en est jamais un -- et ne coute
        # rien. Elle n'a de sens qu'en tete, face a des ACHATS : a cote d'un
        # choix d'ingredient, « ne rien payer » voudrait dire ne pas fabriquer.
        # Son nom vit dans `libre`, faute de composant pour le porter.
        if VOIE_LIBRE in options:
            if options[0] != VOIE_LIBRE:
                errors.append(f"{label} : « {VOIE_LIBRE} » doit etre la premiere option (voie par defaut)")
            lib = g.get("libre")
            if not (isinstance(lib, dict) and lib.get("fr") and lib.get("en")):
                errors.append(f"{label} : « {VOIE_LIBRE} » sans `libre` {{fr, en}} pour la nommer")
            for o in options:
                if o != VOIE_LIBRE and (cc.get(o) or {}).get("kind") != "purchase":
                    errors.append(f"{label} : « {o} » n'est pas un achat (`kind: purchase`) — "
                                  f"une voie libre ne se met qu'en face d'achats")
        elif "libre" in g:
            errors.append(f"{label} : `libre` sans option « {VOIE_LIBRE} »")
        if g.get("default") not in options:
            errors.append(f"{label} : `default` doit figurer dans `options`")
        elif options and g["default"] != options[0]:
            # REGLE D'ANTOINE, 08/09 : le defaut est la voie la PLUS EFFICIENTE
            # quand il y en a une, sinon la premiere de la liste. Les deux se
            # disent avec un seul fait si l'ordre porte la preference — la voie
            # retenue est en tete, et la raison va dans `note`. Un `default`
            # ailleurs dans la liste voudrait dire que l'ordre ne veut rien
            # dire, et il n'y aurait plus de regle du tout pour les groupes ou
            # aucune option n'est objectivement meilleure.
            errors.append(
                f"{label} : `default` = « {g['default']} » n'est pas la premiere "
                f"option (« {options[0]} »). La voie retenue se met en tete de "
                "`options` et sa raison dans `note`."
            )
        if not isinstance(g.get("qty"), int) or g["qty"] <= 0:
            errors.append(f"{label} : `qty` doit etre un entier positif")
        cibles = g.get("targets") or []
        if not cibles:
            errors.append(f"{label} : aucune cible")
        for t in cibles:
            if t not in legs and t not in cc:
                errors.append(f"{label} : cible inconnue « {t} »")
            for o in options:
                if t in ((cc.get(o) or {}).get("qty") or {}):
                    errors.append(
                        f"{label} : « {o} » garde une cle qty sur « {t} » — la cible "
                        f"paierait l'option deux fois, par la cle et par le groupe")
        if not g.get("ref"):
            warnings.append(f"{label} : sans `ref`, l'arbitrage n'est pas tracable")


def _recette_capture(page):
    """Les quantites de la boite Recipe d'une capture : {nom normalise: qty}.

    Rend None quand la page n'est pas au depot ou ne porte pas de boite.
    """
    import urllib.parse as _up
    chemin = HERE / "ressources" / "wiki" / f"{page}.html"
    if not chemin.is_file():
        return None
    try:
        from parseurs import gw2_parse_wiki_recipe_v1 as _rec
        lu = _rec.lire(str(chemin))
    except Exception:
        return None
    recettes = (lu or {}).get("recettes") or []
    if not recettes:
        return None
    out = {}
    for r in recettes:
        # Une boite Recipe chiffre son LOT, pas l'unite. Pile of Vile Essence a
        # deux variantes : 2 Filthy pour 1 essence, et 4 Filthy pour 2. C'est le
        # meme ratio, mais lire le 4 tel quel faisait reclamer le double. On
        # ramene donc a l'unite avant de comparer -- sans quoi ce controle,
        # ecrit pour attraper une quantite agregee lue comme unitaire, en
        # inventait une.
        sortie = r.get("sortie")
        sortie = sortie if isinstance(sortie, int) and sortie > 0 else 1
        for nom, q in r.get("ingredients") or []:
            if not isinstance(q, int):
                continue
            if q % sortie:
                continue  # pas divisible : on ne devine pas, on se tait
            cle = re.sub(r"[^a-z0-9]", "", _up.unquote(str(nom)).lower())
            # Plusieurs recettes (disciplines) donnent les memes ingredients ;
            # on garde la plus exigeante plutot que la derniere lue.
            out[cle] = max(out.get(cle, 0), q // sortie)
    return out


def check_fratrie_incomplete(data, errors, warnings):
    """Un legendaire qui ne porte pas ce que toute sa generation porte.

    Les seize armes gen3 se fabriquent sur la meme recette — don d'arme,
    precurseur, Gift of Jade Mastery, Draconic Tribute — et leurs tables de
    materiaux ne different que par le nom de l'objet propre a l'arme. Quand
    quinze d'entre elles portent une exigence et que la seizieme ne la porte
    pas, ce n'est pas une particularite du jeu : c'est une saisie oubliee.

    Aurene's Rending ne portait que trois des six clés de ses soeurs. Rien ne
    le signalait : elle affichait simplement moins, et un total trop bas ne
    ressemble a rien.

    La regle NE REMPLIT PAS le trou. Le patron generationnel s'est revele faux
    quatre fois dans ce projet — Eternity, douze gen3, Shooshadoo, Xiuquatl —
    et les chiffres manquants ne figurent dans aucune table : ils viennent de
    saisies a plat, sans provenance. Elle rend le trou visible, la source le
    comblera.

    Les entrees `*_weapon_generic` sont des gabarits, pas des armes : exclues.

    v59 : un legendaire FORGE A PARTIR D'AUTRES LEGENDAIRES n'est pas un
    membre de la fratrie. Eternity (1 Sunrise + 1 Twilight + 5 poussieres +
    10 pierres) portait, depuis l'import initial, une troisieme copie du
    patron gen1 — Gift of Mastery, Gift of Fortune, 250 pieces ; une fois
    retiree (sources v364), cette regle reclamait de la remettre. Le signal
    est dans la donnee : une etape de collection qui designe une autre
    legendaire (`items[].legendary`), la forme deja utilisee par le JSX.
    La tolerance est de deux membres manquants, ce qui evite de transformer une
    exigence minoritaire en anomalie.
    """
    cc = data.get("craft_components", {})
    legs = data.get("legendaries", {})
    groupes = {}
    for lid, leg in legs.items():
        if not isinstance(leg, dict) or lid.endswith("_weapon_generic"):
            continue
        gen = leg.get("gen")
        compose = any(i.get("legendary") for c in (leg.get("collections") or {}).values()
                      if isinstance(c, dict) for i in (c.get("items") or []) if isinstance(i, dict))
        if gen and not compose:
            groupes.setdefault(gen, []).append(lid)
    porte = {}
    for cid, comp in cc.items():
        if not isinstance(comp, dict):
            continue
        for cle in comp.get("qty") or {}:
            porte.setdefault(cle.split("__")[0], set()).add(cid)
    for gen, membres in sorted(groupes.items()):
        if len(membres) < 5:
            continue
        compte = {}
        for m in membres:
            for cid in porte.get(m, ()):
                compte[cid] = compte.get(cid, 0) + 1
        for cid, n in sorted(compte.items()):
            if not len(membres) - 2 <= n < len(membres):
                continue
            manquants = sorted(m for m in membres if cid not in porte.get(m, ()))
            warnings.append(
                f"fratrie {gen} : {cid} est porte par {n} des {len(membres)} armes, "
                f"mais pas par {', '.join(manquants)} — meme recette, meme table, "
                "donc probablement une saisie oubliee ; a lire sur la page de "
                "l'arme avant de completer"
            )


def check_catalogue_metas(data, errors, warnings):
    """v57 — le catalogue des metas est la SEULE table (fusion du 03/10/2026).
    v58 — chaque recompense a sa provenance dans `rewards_refs` ; `rewards_ref`
    et `nextDelayMin` ne reviennent pas.

    Le JSX ne porte plus que des listes de cles (`metas: ["vb", …]`). Ce controle
    tient les trois promesses de cette fusion :

    - toute cle citee par une legendaire existe au catalogue — sinon la meta
      disparait de l'ecran sans un mot ;
    - plus de `subname` : `map` dit ou, `name` dit quoi. Le champ revenant,
      ses deux usages contradictoires reviendraient avec lui ;
    - une meta a horaire a un decalage dans [0, intervalle[ et une reference ;
      une meta `isTimeless` n'a PAS d'horaire (un horaire a zero n'est pas une
      absence d'horaire) ;
    - `next` et `rewards` designent des cles qui existent.
    """
    me = data.get("meta_events") or {}
    cc = data.get("craft_components") or {}
    jsx = sorted(HERE.glob("gw2_legendary_tracker_v*.jsx"),
                 key=lambda p: int(re.search(r"_v(\d+)\.jsx$", p.name).group(1)))
    if jsx:
        src = jsx[-1].read_text(encoding="utf-8")
        if re.search(r"\bmetas: \[\s*\{", src):
            errors.append("catalogue metas : le JSX porte de nouveau un tableau d'objets `metas:` — "
                          "une meta se declare au catalogue, la legendaire n'en cite que la cle")
        for liste in re.findall(r"\bmetas: \[([^\]]*)\]", src):
            for cle in re.findall(r'"([^"]+)"', liste):
                if cle not in me:
                    errors.append(f"catalogue metas : `{cle}` citee par une legendaire, absente de meta_events")
    for k, m in me.items():
        if not isinstance(m, dict):
            continue
        if "subname" in m:
            errors.append(f"catalogue metas : `{k}` porte `subname` — utiliser `map` (ou) et `name` (quoi)")
        if not m.get("name"):
            errors.append(f"catalogue metas : `{k}` sans `name`")
        o, i = m.get("offsetUTC"), m.get("intervalMin")
        if m.get("isTimeless"):
            if any(m.get(f) not in (None,) for f in ("offsetUTC", "intervalMin", "durationMin")):
                errors.append(f"catalogue metas : `{k}` isTimeless porte un horaire")
        elif isinstance(o, int) and isinstance(i, int) and i > 0:
            if not (0 <= o < i):
                errors.append(f"catalogue metas : `{k}` decalage {o} hors de [0, {i}[")
            if not m.get("ref"):
                warnings.append(f"catalogue metas : `{k}` a un horaire sans `ref`")
        for n in (m.get("next") or []):
            if n not in me:
                errors.append(f"catalogue metas : `{k}`.next -> `{n}` inconnue")
        for r in (m.get("rewards") or []):
            if r not in cc:
                errors.append(f"catalogue metas : `{k}`.rewards -> `{r}` n'est pas un composant")
        if len(set(m.get("rewards") or [])) != len(m.get("rewards") or []):
            errors.append(f"catalogue metas : `{k}`.rewards porte un doublon")
        # v58 (03/10/2026) : une seule table de provenance, et plus de delai
        # stocke que rien ne lit.
        for mort in ("rewards_ref", "nextDelayMin"):
            if mort in m:
                errors.append(f"catalogue metas : `{k}` porte `{mort}`, retire le 03/10 — "
                              + ("la provenance va dans rewards_refs[<composant>]" if mort == "rewards_ref"
                                 else "le chainage se calcule, il ne se stocke pas"))
        refs = m.get("rewards_refs") or {}
        if not isinstance(refs, dict):
            errors.append(f"catalogue metas : `{k}`.rewards_refs n'est pas un objet composant -> source")
            refs = {}
        for r in (m.get("rewards") or []):
            if not refs.get(r):
                errors.append(f"catalogue metas : `{k}` declare `{r}` sans provenance dans rewards_refs")
        for r in refs:
            if r not in (m.get("rewards") or []):
                errors.append(f"catalogue metas : `{k}`.rewards_refs source `{r}`, absent de rewards")


def _vente_capture(page):
    """v65 : les quantites des tableaux « Sold by » d'une capture.

    Rend {nom normalise: {quantites}} lu dans la colonne Cost, ou None sans
    capture. Une arete peut venir d'un PRIX de vendeur et non d'une recette :
    INFUZ-5959 vend la +3 Agony Infusion contre 4 x +1, la +5 contre 4 x +3, et
    ainsi de suite. Le meme « 4 » a chaque cran est alors juste, mais la boite
    Recipe (2 x le rang pair intermediaire) ne le confirme pas : trois
    avertissements revenaient a chaque passe sur des quantites exactes.
    """
    import html as _html
    chemin = HERE / "ressources" / "wiki" / f"{page}.html"
    if not chemin.is_file():
        return None
    s = chemin.read_text(encoding="utf-8", errors="replace")
    i = s.find('id="Sold_by"')
    if i < 0:
        return {}
    fins = [x for x in (s.find("<h2", i), s.find("<h3", i + 20)) if x > 0]
    t = s[i:min(fins) if fins else len(s)]
    out = {}
    for m in re.finditer(r'(\d[\d,]*)(?:&nbsp;|\s)*<span class="inline-icon"><a href="/wiki/[^"]*" title="([^"]+)"', t):
        cle = re.sub(r"[^a-z0-9]", "", _html.unescape(m.group(2)).lower())
        out.setdefault(cle, set()).add(int(m.group(1).replace(",", "")))
    return out


def check_lecture_colonne3(data, errors, warnings):
    """Un enfant ne doit pas couter plus cher que son parent ne le justifie.

    La table « Full material list » du wiki agrege les quantites de la colonne 3
    sur celle de la colonne 2 : « 2 Gifts of Condensed Might » suivi de
    « 2 Gift of Bones » veut dire UN don d'os par don condense, pas deux. J'ai
    lu ces nombres comme unitaires et double le cout en trophees de toutes les
    gen2 passant par un Mystic Tribute, de la v204 a la v219 — six versions.

    Le symptome etait pourtant visible : une arete enfant -> parent dont la
    quantite egale exactement la quantite du parent chez SON parent est presque
    toujours ce mauvais report. Deux dons d'os par don condense quand le tribut
    demande deux dons condenses, c'est le meme « 2 » recopie d'un cran.

    Ce controle le signale. Il ne peut pas etre une erreur : une coincidence
    numerique reste possible, et certaines recettes demandent legitimement
    autant d'un ingredient que de leur propre lot. Mais toute arete qui
    l'allume merite d'etre confrontee a la boite Recipe de la page du parent,
    pas a une table d'arme.
    """
    cc = data.get("craft_components", {})
    for cid, comp in sorted(cc.items()):
        if not isinstance(comp, dict):
            continue
        for parent, q in sorted((comp.get("qty") or {}).items()):
            p = parent.split("__")[0]
            if p not in cc or not isinstance(q, int) or q < 2:
                continue
            for grand, qg in sorted((cc[p].get("qty") or {}).items()):
                if grand.split("__")[0] not in cc or qg != q:
                    continue
                # v45 : le controle fait lui-meme la confrontation qu'il
                # reclamait. La boite Recipe de la page du parent donne la
                # quantite unitaire ; la coincidence numerique existe (deux
                # eclats d'obsidienne par brique de pierre de sang ET deux
                # briques par cristal de vision mineur, les deux justes). Sans
                # cette lecture, quatre avertissements revenaient a chaque
                # passe et il fallait rouvrir les memes pages pour rien.
                # v65 : la capture du parent n'est pas toujours a son id
                # (agony_infusion_3 -> 3_agony_infusion.html) : son `ref` le dit.
                page = p
                mref = re.match(r"ressources/wiki/([^/]+)\.html", str(cc[p].get("ref") or ""))
                if mref:
                    page = mref.group(1)
                boite = _recette_capture(page)
                nom = cc[cid].get("name")
                nom = (nom.get("en") or nom.get("fr")) if isinstance(nom, dict) else nom
                cle = re.sub(r"[^a-z0-9]", "", str(nom or cid).lower())
                attendu = (boite or {}).get(cle)
                if attendu == q:
                    break  # la page du parent confirme : rien a signaler
                # v65 : ou bien un vendeur de la page du parent le vend a ce prix
                if q in ((_vente_capture(page) or {}).get(cle) or ()):
                    break
                if attendu is not None:
                    errors.append(
                        f"craft_components/{cid} : qty[{p}] = {q} alors que la boite "
                        f"Recipe de {p} en demande {attendu} — quantite agregee lue "
                        "comme unitaire"
                    )
                    break
                warnings.append(
                    f"lecture colonne 3 a verifier : {cid} -> {p} = {q}, "
                    f"et {p} -> {grand.split('__')[0]} = {qg}. Le meme nombre "
                    "a deux crans est le symptome d'une quantite agregee lue "
                    "comme unitaire — confronter a la boite Recipe de "
                    f"{p}, pas a une table d'arme"
                )
                break


def _lbl(line):
    lab = line.get("label")
    return lab.get("fr", "?") if isinstance(lab, dict) else str(lab)


def walk(node, path, hits):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_KEYS:
                hits.append(f"{path}/{k}")
            walk(v, f"{path}/{k}", hits)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, f"{path}[{i}]", hits)


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else latest_sources()
    data = json.loads(path.read_text(encoding="utf-8"))
    global _DATA_COURANTE
    _DATA_COURANTE = data
    names = load_ref()
    errors, warnings = [], []

    # 1. Aucune liste curee hors de meta_eligible
    hits = []
    for key, value in data.items():
        if key == "meta_eligible":
            continue
        walk(value, f"/{key}", hits)
    for h in hits:
        errors.append(f"liste curee hors de meta_eligible : {h}")

    # 2. Champs qui redupliquent une donnee disponible ailleurs
    dupes = []
    walk_dupes(data, "", dupes)
    for where, why in dupes:
        errors.append(f"donnee dupliquee : {where} ({why})")

    # 3. Provenance : verified / checked / ref vont ensemble
    prov = []
    walk_provenance(data, "", prov)
    for where, has, miss in prov:
        warnings.append(f"provenance incomplete : {where} porte {has}, il manque {miss}")

    # 4. Coherence des budgets karma
    check_couts_etapes(data, errors, warnings)

    # 5. Monnaies du JSX presentes dans le mapping de synchro
    check_currency_mapping(data, errors, warnings)

    # 6. Concordance nom <-> apiId contre le referentiel materiaux
    check_api_ids(data, errors, warnings)

    # 7. Quantites des composants alignees sur les requis du JSX
    check_qty_vs_jsx(data, errors, warnings)

    # 8. Monnaies declarees mais sans quantite rattachee
    check_missing_qty(data, errors, warnings)

    # 9. Sources gratuites et repetables sur les gros postes
    check_free_sources(data, errors, warnings)

    # 10. Champs editoriaux effectivement rendus
    check_unrendered_fields(data, errors, warnings)

    # 11. Plafonds chiffres ecrits en prose sans cadence structuree
    check_orphan_caps(data, errors, warnings)

    # 12. Drapeaux de cadence declares et effectivement lus
    check_cadence_flags(data, errors, warnings)

    # 13. Deblocage des collections : prose complete, portes testables
    check_absences_ref(data, errors, warnings)
    check_bit_map(data, errors, warnings)
    check_collection_unlocks(data, errors, warnings)

    # 14. Guides ecrits et guides affiches : meme ensemble
    check_guide_coverage(data, errors, warnings)

    # 15. Rendement des monnaies de carte : une seule source de verite
    check_chars_tab_duplication(data, errors, warnings)

    # 16. Contrat d'onglets : conditions lisibles, ordre complet
    check_tab_contract(data, errors, warnings)

    # 17. Niveaux de quantite : par parent ou total aplati
    check_qty_levels(data, errors, warnings)

    # 18. Exigences transverses : un seul emplacement, celui que le calcul lit

    # 19. Obsidienne : quantite de gifts et repartition par emplacement
    check_contract_flags_exist(data, errors, warnings)
    check_no_parallel_common_table(data, errors, warnings)
    check_obsidian_gift_split(data, errors, warnings)

    # 20. Composants de recette : tout maillon cite doit exister
    check_recipe_components(data, errors, warnings)
    check_precursor_is_tier_three(data, errors, warnings)
    check_no_flat_weapon_lists(data, errors, warnings)
    check_collection_name_bilingual(data, errors, warnings)
    check_gen3_precursor_suffix(data, errors, warnings)
    check_no_duplicate_collection_id(data, errors, warnings)

    # 30. Chaque arete de l'arbre de craft porte sa quantite
    check_needed_for_chiffre(data, errors, warnings)

    # 31. Un apiId = un objet = un composant
    check_api_id_unique(data, errors, warnings)

    # 31b. ... et c'est l'objet que sa propre page wiki designe
    check_api_id_contre_capture(data, errors, warnings)

    # 32. Un nom au pluriel face a son singulier est presque toujours une invention
    check_nom_pluriel_double(data, errors, warnings)

    # 33. Le meme nombre a deux crans : quantite agregee lue comme unitaire
    check_service_vers_portefeuille(data, errors, warnings)
    check_apostrophe_contractee(data, errors, warnings)
    check_fratrie_incomplete(data, errors, warnings)
    check_lecture_colonne3(data, errors, warnings)

    # 35. v57 : le catalogue des metas est la seule table
    check_catalogue_metas(data, errors, warnings)

    # 34. alt_groups : un choix un-parmi-N ne doit jamais compter deux fois
    check_alt_groups(data, errors, warnings)
    # v63 : une source de cadence liee a une voie d'achat nomme une option reelle
    check_cadence_routes(data, errors, warnings)
    # v66 : une legendaire suivie par poids a un ID d'armurerie par piece
    check_pieces_par_poids(data, errors, warnings)

    # Une voie gratuite passe devant l'accelerateur paye au comptoir
    check_source_gratuite_en_premier(data, errors, warnings)

    # Aucun cout ne vit dans un champ cost_* que rien ne lit
    check_pas_de_cost_parallele(data, errors, warnings)

    # 21. Integrite de chaque entree de meta_eligible
    metas = data.get("meta_eligible", {})
    if not metas:
        warnings.append("meta_eligible est vide ou absent")

    total = 0
    for mid, entry in metas.items():
        label = f"meta_eligible[{mid}]"
        if not mid.isdigit():
            errors.append(f"{label} : la cle doit etre l'id numerique du meta")
        unknown = set(entry) - SCHEMA
        if unknown:
            warnings.append(f"{label} : champs inattendus {sorted(unknown)}")
        for field in ("name", "threshold", "source", "verified", "achievements"):
            if field not in entry:
                errors.append(f"{label} : champ obligatoire manquant '{field}'")
        achievements = entry.get("achievements") or []
        total += len(achievements)

        ids = []
        for row in achievements:
            # [id, nom] ou [id, nom, page] : la page est l'ancre wiki de l'objectif,
            # posee par gw2_meta_pages_v1.py depuis la capture du meta et indexee par
            # id de succes enfant. Elle est facultative — une capture sans ancre
            # (Year of the Ascension II a IV) laisse le couple tel quel.
            if not (isinstance(row, list) and len(row) in (2, 3) and isinstance(row[0], int)):
                errors.append(f"{label} : entree mal formee {row!r}, attendu [id, nom] ou [id, nom, page]")
                continue
            if len(row) == 3 and not (isinstance(row[2], str) and row[2].strip()):
                errors.append(f"{label} : id {row[0]} ({row[1]}) — 3e element attendu page wiki non vide, recu {row[2]!r}")
                continue
            if len(row) == 3 and " " in row[2]:
                errors.append(f"{label} : id {row[0]} — page wiki '{row[2]}' contient un espace (attendu des underscores)")
            ids.append(row[0])
            if names is not None and row[0] not in names:
                errors.append(f"{label} : id {row[0]} ({row[1]}) absent du referentiel")
            elif names is not None and names[row[0]] != row[1]:
                warnings.append(
                    f"{label} : id {row[0]} nomme '{row[1]}' ici, "
                    f"'{names[row[0]]}' dans le referentiel"
                )

        if len(ids) != len(set(ids)):
            dupes = sorted({i for i in ids if ids.count(i) > 1})
            errors.append(f"{label} : ids en double {dupes}")

        threshold = entry.get("threshold")
        if isinstance(threshold, int) and ids and threshold > len(ids):
            errors.append(
                f"{label} : seuil {threshold} superieur aux {len(ids)} objectifs listes — "
                "la liste est incomplete"
            )

    print(f"Fichier   : {path.name}")
    print(f"Duplications : {len(dupes)} · provenance incomplete : {len(prov)}")
    print(f"Metas     : {len(metas)} / {total} objectifs cures")
    print(f"Referentiel : {'charge' if names else 'ABSENT — validation des ids sautee'}")

    for w in warnings:
        print(f"  ATTENTION  {w}")
    for e in errors:
        print(f"  ERREUR     {e}")

    if errors:
        print(f"\nEchec : {len(errors)} erreur(s). Ne pas pousser en l'etat.")
        return 1
    print(f"\nOK{f' — {len(warnings)} avertissement(s)' if warnings else ''}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
