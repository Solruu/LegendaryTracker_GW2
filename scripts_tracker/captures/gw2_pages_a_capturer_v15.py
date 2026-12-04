#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recalcule la file de captures wiki depuis les sources et l'index de contenu.

La version precedente de PAGES_A_CAPTURER.md etait ecrite a la main sur
gw2_sources_v223. Une file ecrite a la main vieillit en silence : elle continue
de reclamer des pages deja capturees et n'a jamais celles que la derniere passe
a rendues necessaires. Elle est donc calculee ici, a chaque fois, depuis l'etat
reel des sources et de `ressources/INDEX_CONTENU.json`.

Rien n'est reclame sans avoir ete cherche d'abord dans l'index. C'est la regle
qui a coute quatre fausses alertes : declarer un besoin bloquant pour une donnee
qui dormait dans une capture au depot.

Cinq familles, dans l'ordre de ce qu'elles debloquent :

0. LES TROUS DE L'ARBRE. Un composant qui a des enfants dans la donnee mais ni
   boite Recipe ni cout vendeur au depot : l'arbre sait qu'il faut le
   fabriquer, il ne sait pas avec quoi. C'est la seule famille qui empeche le
   calcul de bas en haut, et donc la seule vraiment bloquante. Les 197 autres
   composants sans recette n'en ont pas parce qu'il n'y en a pas : ce sont des
   feuilles qu'on farme ou qu'on achete.

1. Les tables « Full material list » manquantes. Une cible qui porte des couts
   a plat sans que sa page soit capturee avec sa table, c'est un arbre qui ne
   peut pas se deplier faute de savoir ce qu'il contient.
2. Les composants cites dans ARBITRAGES.md dont la page n'est pas au depot.
   Leur boite Recipe et leur table vendeur tranchent une partie des 181
   desaccords.
3. Les composants sans apiId ET sans page : quantite juste, identite inconnue,
   donc colonne « possede » vide dans l'interface.
4. Les collections sans etapes. ATTENTION : un succes n'a pas toujours de page
   a lui. « Incursive Investigation: Infinite Recursion » est une LIGNE de la
   page de categorie « Incursive Investigation », pas un article ; « Helping
   Hylek: Kill Krait » est un compteur de kills sans etapes par nature, et le
   restera. Demander leur page fait chercher des articles qui n'existent pas.
   Aucune URL n'est donc sortie pour cette famille : ces succes vivent dans le
   meta global, pas dans un article. La section reste, parce que la liste des
   collections incompletes est utile ; mais elle ne demande plus rien a
   capturer, elle dit ou lire.

Sortie unique : `PAGES_A_CAPTURER.md`. Les URLs brutes, une par ligne, sont
dans son dernier bloc. Le `.txt` qui les dupliquait a ete supprime en v4.
"""
import json
import urllib.parse as _up
import re
import unicodedata
from urllib.parse import quote, unquote
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]  # racine du depot
SRC = max(HERE.glob("gw2_sources_v*.json"), key=lambda p: int(p.stem.split("_v")[-1]))
WIKI = "https://wiki.guildwars2.com/wiki/"

d = json.load(open(SRC, encoding="utf-8"))
cc = d["craft_components"]
legs = d["legendaries"]
idx = {r["page"]: r for r in json.load(open(HERE / "ressources/INDEX_CONTENU.json",
                                           encoding="utf-8"))}


def slug(titre):
    """Nom de fichier de capture attendu pour un titre de page."""
    # L'apostrophe SAUTE, elle ne devient pas un separateur : la capture de
    # « Aurene's Argument » est nommee aurenes_argument, pas aurene_s_argument.
    # Traiter l'apostrophe comme un separateur faisait redemander seize pages
    # deja au depot.
    t = unicodedata.normalize("NFKD", titre).encode("ascii", "ignore").decode()
    t = re.sub(r"['\u2019]", "", t)
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", t.lower())).strip("_")


def en(v):
    return (v.get("en") or v.get("fr")) if isinstance(v, dict) else v


def titre_composant(cid):
    c = cc.get(cid, {})
    if c.get("wiki"):
        return lisible(c["wiki"])
    t = en(c.get("name")) or cid.replace("_", " ").title()
    # « Olmakhan Bandolier (chaine) » : la parenthese est une precision ajoutee
    # par la donnee, pas un homonyme du wiki. Les desambiguisations du wiki sont
    # en anglais ; celle-ci porte un accent, donc elle vient de nous.
    m = re.search(r"\s*\(([^)]*)\)\s*$", t)
    if m and any(ord(ch) > 127 for ch in m.group(1)):
        t = t[:m.start()]
    return t.strip()


INCONNUES = set()


def lisible(t):
    """Le champ `wiki` porte parfois une forme d'URL — %27 pour l'apostrophe,
    underscores pour les espaces. On revient au titre lisible : c'est lui que
    l'index nomme, et url() refera la forme d'adresse."""
    return unquote(t).replace("_", " ").strip()


def titre_cible(cle):
    """Une cible est un legendaire, une piece d'armure ou un composant."""
    if cle in legs:
        return lisible(legs[cle].get("wiki") or en(legs[cle].get("name")) or cle)
    for bloc in ("armor_sets",):
        e = (d.get(bloc) or {}).get(cle)
        if isinstance(e, dict):
            return lisible(e.get("wiki") or en(e.get("name")) or cle)
    if cle not in cc:
        INCONNUES.add(cle)
    return titre_composant(cle)


# v5 : index secondaire par TITRE de page. Le nom d'un composant n'est pas
# toujours celui de sa page : « Spinal Blade Back Pack (Perfected) » se lit
# « Spinal Blade Pack » au wiki, « Tribute to Exitare » s'y appelle « Tribute to
# the Exitare ». Ces trois pages dormaient au depot sous leur vrai titre, et la
# file les reclamait quand meme — avec des URLs en 404, puisque le titre
# demande n'existe pas. Chercher aussi par titre ferme cette porte.
par_titre = {}
for _r in idx.values():
    _t = _r.get("titre")
    if _t:
        par_titre.setdefault(slug(_t), _r)


def capturee(titre, avec_table=False):
    p = slug(titre)
    r = idx.get(p) or par_titre.get(p)
    if r is None:
        return False
    return bool(r["table_materiaux"]) if avec_table else True


def url(titre):
    # L'apostrophe est reencodee : le wiki l'accepte nue, mais un client
    # automatise ne le fait pas toujours.
    return WIKI + quote(titre.replace(" ", "_"), safe="/_():,-")


# --- 0. trous de l'arbre --------------------------------------------------------
# voie_connue() interrogeait gw2_wiki_recipes_v1.json et gw2_wiki_vendor_costs_v1.json
# -- deux fichiers derives, jamais regeneres depuis des sessions entieres (682 pages
# contre 720 dans INDEX_CONTENU.json). Resultat : 10 pages deja captees avec recette
# au depot (Shard of Arah et consorts) redemandees en boucle comme "trou". idx est
# deja l'index maitre, a jour, charge une fois en tete de fichier : une seule source.
enfants = {}
for _cid, _c in cc.items():
    for _k in (_c.get("qty") or {}):
        _b = _k.split("__")[0]
        if _b in cc:
            enfants.setdefault(_b, set()).add(_cid)


def voie_connue(cid):
    for x in {cid, slug(titre_composant(cid))}:
        r = idx.get(x)
        if r and (r.get("recettes") or r.get("couts_vendeur")):
            return True
    return False


# v15 : une option d'ACHAT d'un choix porte ses enfants (le prix) mais n'a pas
# de page : son prix est lu sur la page de sa cible, deja au depot. Ce n'est
# pas un trou de l'arbre.
_options_achat = {o for g in (d.get("alt_groups") or {}).values() for o in (g.get("options") or [])
                  if (cc.get(o) or {}).get("kind") == "purchase"}
trous = sorted(cid for cid in cc if enfants.get(cid) and not voie_connue(cid)
               and cid not in _options_achat)

# --- 1. tables « Full material list » -----------------------------------------
plat = {}
for cid, c in cc.items():
    for k in (c.get("qty") or {}):
        # Une cle SUFFIXEE n'est pas un cout a plat : le suffixe dit deja
        # comment le cout se rattache a la cible — __per_piece pour un cout par
        # piece, __piece_light_chest pour une piece nommee. C'est exactement ce
        # qu'une table de materiaux apprendrait ; l'arbre sait donc deja ce que
        # la cible contient. Seule une cle NUE est un bloc inexplique.
        #
        # Sans cette distinction, la section reclamait la table de « Ardent
        # Glorious armor » et de « Triumphant Hero's armor » alors que leurs 36
        # pieces sont decomposees une a une depuis v3xx, et que ces deux pages
        # n'ont structurellement pas de table « Full material list » — quatre
        # recaptures l'ont confirme. Trois fausses alertes que rien ne pouvait
        # satisfaire.
        if "__" in k:
            continue
        base = k.split("__")[0]
        if base not in cc:
            plat.setdefault(base, set()).add(cid)
tables = sorted(((t, sorted(v)) for t, v in plat.items()
                 if not capturee(titre_cible(t), avec_table=True)),
                key=lambda x: (-len(x[1]), x[0]))
# Une cible sans entree connue n'a pas de page a capturer : elle a une entree a
# creer. Elle sort de la file et va en section 0.
tables = [x for x in tables if x[0] not in INCONNUES]

# --- 2. composants en arbitrage sans page -------------------------------------
arb = HERE / "ARBITRAGES.md"
en_arbitrage = []
if arb.exists():
    txt = arb.read_text(encoding="utf-8")
    cites = set(re.findall(r"\| `([a-z0-9_]+)` — ", txt))
    for line in txt.splitlines():
        if line.startswith("| `") and line.count("|") >= 7:
            cites |= set(re.findall(r"([a-z0-9_]+) \((?:recette|vendeur)\)",
                                    line.rsplit("|", 2)[-2]))
    poids = {c: len(re.findall(rf"\| `{c}` — ", txt)) for c in cites}
    en_arbitrage = sorted((c for c in cites if c in cc and not capturee(titre_composant(c))),
                          key=lambda c: (-poids.get(c, 0), c))

# --- 3. composants sans apiId ni page ------------------------------------------
# v15 : une option d'ACHAT d'un choix (alt_groups, `kind: purchase`) n'est pas
# un objet du jeu : c'est un prix lu sur la page de sa cible (Funerary Incense,
# Kralkatite Ore…). Elle n'a ni apiId ni page a elle, et son titre (« Primeval
# Steward — Elegy Mosaics ») produisait une URL morte par option.
sans_id = sorted(cid for cid, c in cc.items()
                 if not c.get("apiId") and cid not in _options_achat
                 and not capturee(titre_composant(cid)))

# --- 4. collections sans etapes -------------------------------------------------
# Une collection metaSubs ne porte pas ses etapes dans `items` : elles vivent
# dans `meta_eligible`, indexees par l'id du meta, parce que l'API n'expose ni
# bits ni liste d'enfants pour ces succes. Les compter "sans etapes" faisait
# reclamer une capture pour des pages deja lues, deja posees et deja rendues --
# 14 des 31 lignes de la section 4 etaient ce faux manque.
# Les etapes d'une collection ne vivent pas toujours dans ses `items`.
#   - metaSubs  : dans `meta_eligible`, indexe par l'id du meta, parce que
#     l'API n'expose ni bits ni liste d'enfants pour ces succes ;
#   - Prismatic : dans `_meta.direct_sync.prismatic.bit_map`, qui associe
#     chaque bit du succes 5790 a son « Return to... ». C'est la table que lit
#     la synchro du compte : recopier ces 24 noms dans `items` creerait deux
#     listes a tenir en phase pour un seul fait.
# Les reclamer dans la section 4 revient a demander une lecture deja faite.
META_AVEC_ETAPES = {
    int(mid) for mid, e in (d.get("meta_eligible") or {}).items()
    if (e or {}).get("achievements")
}
_ds = (d.get("_meta") or {}).get("direct_sync") or {}
_cles = _ds.get("achievement_key_ids") or {}
for _nom, _bloc in _ds.items():
    if isinstance(_bloc, dict) and _bloc.get("bit_map") and _cles.get(_nom):
        META_AVEC_ETAPES.add(int(_cles[_nom]))

collections_vides = []
for lk, lv in legs.items():
    for ck, cv in (lv.get("collections") or {}).items():
        manque = []
        # absences_ref declare, capture a l'appui, qu'il n'y a rien a decrire :
        # un compteur n'a pas d'etapes, un meta de categorie ne se debloque pas.
        # Reclamer une lecture pour eux, c'est demander une lecture qui ne peut
        # rien trouver.
        absences = cv.get("absences_ref") or {}
        if (not cv.get("items") and cv.get("id") not in META_AVEC_ETAPES
                and not absences.get("items")):
            manque.append("sans etapes")
        # unlock_none_ref declare, capture a l'appui, que ce succes n'a pas de
        # chaine de deblocage a decrire : un compteur, ou le meta de sa
        # categorie. Reclamer un bloc `unlock` pour eux revenait a demander une
        # lecture qui ne peut rien trouver.
        if not cv.get("unlock") and not absences.get("unlock"):
            manque.append("sans unlock")
        if manque:
            t = en(cv.get("name")) or ck
            collections_vides.append((t, en(lv.get("name")) or lk, cv.get("id"),
                                      ", ".join(manque), capturee(t)))
collections_vides.sort(key=lambda x: (x[4], x[1], x[0]))

# --- ecriture -------------------------------------------------------------------
urls, out = [], []
out.append("# Pages wiki à capturer\n")
out.append(f"Calculé depuis `{SRC.name}` et `ressources/INDEX_CONTENU.json` par")
out.append("`gw2_pages_a_capturer_v15.py`. **Ne pas éditer à la main** : régénérer.\n")
out.append("Une page déjà au dépôt n'est jamais redemandée — l'index de contenu est")
out.append("interrogé avant toute ligne. Chaque page à capturer figure une seule fois,")
out.append("avec son URL, dans la section « URLs » en fin de fichier.\n")

if INCONNUES:
    out.append(f"\n## 0 bis — {len(INCONNUES)} cibles citees par l'arbre sans entree connue\n")
    out.append("Ces cles portent des couts a plat mais ne correspondent ni a un legendaire,")
    out.append("ni a une piece d'armure, ni a un composant. Ce n'est pas une capture qui")
    out.append("manque, c'est une entree — souvent une variante d'ecriture d'une cle")
    out.append("existante. A regler avant de capturer quoi que ce soit pour elles.\n")
    for c in sorted(INCONNUES):
        out.append(f"- `{c}`")

out.append(f"\n## 0 — {len(trous)} trous de l'arbre — LA PRIORITÉ\n")
out.append("Ces composants ont des enfants dans la donnée, mais ni boîte Recipe ni")
out.append("coût vendeur au dépôt : l'arbre sait qu'il faut les fabriquer, il ne sait")
out.append("pas avec quoi. Tant qu'ils manquent, le calcul de bas en haut s'arrête là")
out.append("et les totaux restent tributaires des coûts recopiés à plat.\n")
out.append("| page wiki | composants qui en dépendent |")
out.append("|---|---:|")
# v4 : un trou dont la page EST au depot n'est pas une page a capturer.
# Astral Weapons, Spark of Sentience et d'autres etaient redemandes a chaque
# generation alors que leur capture dormait dans ressources/wiki/ : leur page
# est une page de categorie ou de monnaie, sans boite Recipe ni cout vendeur,
# et aucune nouvelle capture n'y en ajoutera. Les redemander ne pouvait
# jamais aboutir. Ils sortent de la file et passent dans la liste suivante.
deja_la = [c for c in trous if capturee(titre_composant(c))]
trous = [c for c in trous if c not in deja_la]
for _c in sorted(trous, key=lambda x: (-len(enfants.get(x, ())), x)):
    _t = titre_composant(_c)
    urls.append(url(_t))
    out.append(f"| `{_t}` | {len(enfants.get(_c, ()))} |")
if deja_la:
    out.append(f"\n### 0 ter — {len(deja_la)} trous dont la page est DÉJÀ au dépôt\n")
    out.append("Leur page existe mais ne porte ni boîte Recipe ni coût vendeur :")
    out.append("page de catégorie, de monnaie, ou objet non fabricable. Aucune")
    out.append("capture n'y changera rien — le trou se règle dans la donnée.\n")
    for _c in sorted(deja_la):
        out.append(f"- `{titre_composant(_c)}`")

out.append(f"\n## 1 — {len(tables)} tables « Full material list » manquantes\n")
out.append("Ces cibles portent des coûts à plat mais leur page n'est pas capturée avec")
out.append("sa table de matériaux. Sans elle, l'arbre ne peut pas se déplier : il")
out.append("ignore ce que la cible contient réellement.\n")
out.append("| page wiki | coûts à plat concernés |")
out.append("|---|---:|")
for t, comps in tables:
    ti = titre_cible(t)
    urls.append(url(ti))
    out.append(f"| `{ti}` | {len(comps)} |")

out.append(f"\n## 2 — {len(en_arbitrage)} composants en arbitrage sans page au dépôt\n")
out.append("Cités dans `ARBITRAGES.md`. Leur boîte Recipe et leur table vendeur")
out.append("tranchent une partie des désaccords — en particulier si le vendeur propose")
out.append("un **choix** ou une **liste**, ce que la capture aplatie ne dit pas.\n")
out.append("| page wiki | désaccords portés |")
out.append("|---|---:|")
for c in en_arbitrage:
    ti = titre_composant(c)
    urls.append(url(ti))
    out.append(f"| `{ti}` | {poids.get(c, 0)} |")

out.append(f"\n## 3 — {len(sans_id)} composants sans apiId ni page\n")
out.append("Quantité juste, identité inconnue : le besoin s'affiche, la colonne")
out.append("« possédé » reste vide faute de pouvoir interroger l'API.\n")
out.append("| page wiki |")
out.append("|---|")
for c in sans_id:
    ti = titre_composant(c)
    urls.append(url(ti))
    out.append(f"| `{ti}` |")

# --- 3 bis. feuilles dont le cout d'acquisition est inconnu -------------------
# v4 : ni les trous (il faut des enfants), ni la section 3 (il faut ne pas
# avoir d'apiId) ne voyaient un composant FEUILLE, identifie, dont on ne sait
# pas comment il s'obtient. Gift of the Desert en est le cas type : apiId
# connu, exige par l'arbre, et aucune page pour dire ce qu'il coute.
inconnus = sorted(cid for cid, c in cc.items()
                  if not enfants.get(cid)
                  and any(isinstance(x, dict) and x.get("type") == "unknown"
                          for x in (c.get("sources") or []))
                  and not capturee(titre_composant(cid)))
out.append(f"\n## 3 bis — {len(inconnus)} composants dont le coût d'obtention est inconnu\n")
out.append("Exigés par l'arbre, identifiés, mais sans page : on sait combien il en")
out.append("faut, pas comment on les obtient.\n")
out.append("| page wiki |")
out.append("|---|")
for c in inconnus:
    ti = titre_composant(c)
    urls.append(url(ti))
    out.append(f"| `{ti}` |")

# Ou se lit un succes. v10 ne cherchait qu'une chose, l'ancre `id="achievementN"`
# qui marque le bloc lui-meme, et concluait « a capturer » des qu'elle manquait.
# Deux lignes ont bascule dans les URLs pour rien : leurs pages n'existent pas
# (404 sur les deux), et leur contenu etait au depot depuis le debut. La
# section 4 disait « RIEN À CAPTURER » avec un bon argument -- ce ne sont pas
# des articles, ce sont des LIGNES d'une collection -- et v10 l'a perdu.
#
# Trois facons de retrouver un succes, de la plus sure a la plus faible :
#   1. `id="achievementN"`   le bloc lui-meme ;
#   2. `href=...#achievementN` la page le cite avec son identifiant ;
#   3. son titre exact       la page le cite par son nom, sans ancre -- c'est
#      le cas de `Legendary Backpack and Glider: Orrax` dans orrax_manifested,
#      et la meme mise en page sans ancre que Year of the Ascension II a IV.
# Une absence d'ancre ne vaut pas une absence de contenu.
PAR_ANCRE, PAR_LIEN, PAR_TITRE = {}, {}, {}
_titres = {t: aid for t, _leg, aid, _m, _c in collections_vides}
for _f in sorted((HERE / "ressources" / "wiki").glob("*.html")):
    _t = _f.read_text(encoding="utf-8", errors="ignore")
    for _aid in set(re.findall(r'id="achievement(\d+)"', _t)):
        PAR_ANCRE.setdefault(int(_aid), _f.stem)
    for _aid in set(re.findall(r'href="[^"]*#achievement(\d+)"', _t)):
        PAR_LIEN.setdefault(int(_aid), _f.stem)
    for _titre, _aid in _titres.items():
        if _titre in _t:
            PAR_TITRE.setdefault(_aid, _f.stem)


def ou_se_lit(aid):
    """(capture, mode) ou (None, None) : d'ou vient l'information, et comment."""
    for table, mode in ((PAR_ANCRE, "bloc"), (PAR_LIEN, "cité"), (PAR_TITRE, "nommé")):
        if aid in table:
            return table[aid], mode
    return None, None


lisibles, introuvables = [], []
for t, leg, aid, manque, cap in collections_vides:
    ou, mode = ou_se_lit(aid)
    (lisibles if ou else introuvables).append((t, leg, aid, manque, ou, mode))

out.append(f"\n## 4 — {len(collections_vides)} collections incomplètes — "
           f"{len(introuvables)} introuvables au dépôt\n")
out.append("Une collection est incomplète tant qu'elle n'a ni ses étapes ni sa chaîne")
out.append("de déblocage, et qu'elle ne déclare pas leur absence avec `absences_ref`")
out.append("— drapeau qui exige la capture prouvant qu'il n'y a rien à décrire.")
out.append("")
out.append("La colonne « où le lire » nomme la capture qui porte l'information, et")
out.append("comment elle s'y trouve : `bloc` pour l'ancre `#achievementNNNN`, `cité`")
out.append("pour un lien vers cette ancre, `nommé` pour une page qui en parle sans")
out.append("ancre. Beaucoup de ces succès sont des LIGNES d'une collection, pas des")
out.append("articles : leur titre n'est pas une URL, et les chercher sur le wiki")
out.append("renvoie 404. Rien ici ne part dans la section « URLs ».\n")
out.append("| | succès | légendaire | id | ce qui manque | où le lire | comment |")
out.append("|---|---|---|---:|---|---|---|")
for t, leg, aid, manque, ou, mode in lisibles:
    out.append(f"| ● | `{t}` | {leg} | {aid} | {manque} | `{ou}.html` | {mode} |")
for t, leg, aid, manque, _ou, _m in introuvables:
    out.append(f"| ○ | `{t}` | {leg} | {aid} | {manque} | — | — |")
if introuvables:
    out.append("")
    out.append("Les lignes ○ n'ont aucune trace au dépôt. **Vérifier que la page existe**")
    out.append("avant d'en demander la capture : si le succès est une ligne de collection,")
    out.append("c'est la page de la collection qu'il faut, pas son titre.")
manquantes = introuvables

# Une liste tenue a la main, a cote de celle que l'arbre deduit.
#
# Ce fichier est REGENERE a chaque passe : deux sections ajoutees a la main y
# ont ete ecrites, puis effacees sans un mot a la regeneration suivante. Une
# page qu'aucun composant ne reclame — la feuille de recette d'une banniere,
# l'horaire d'une meta — n'a aucune chance d'apparaitre toute seule, et elle
# n'a pas a etre recopiee dans le fichier de sortie.
#
# Elle vit donc dans `ressources/PAGES_MANUELLES.md`, une ligne par URL,
# `#` pour un commentaire. Le generateur la lit et la fusionne. Editer la
# sortie ne sert a rien ; editer l'entree marche.
# La liste manuelle est filtree par l'index de contenu, comme les sections
# calculees. Sans ce filtre, une URL y reste apres la capture et redemande
# indefiniment une page deja au depot -- ce qui est exactement le reproche que
# la file fait aux autres. Une entree tenue a la main n'a pas le droit d'etre
# moins verifiee qu'une entree deduite.
MANUELLES, _manu_servies = [], []
_fman = HERE / "ressources" / "PAGES_MANUELLES.md"
if _fman.exists():
    for _l in _fman.read_text(encoding="utf-8").splitlines():
        _l = _l.strip()
        if not _l.startswith("http"):
            continue
        _titre = _up.unquote(_l.rsplit("/", 1)[-1])
        if capturee(_titre):
            _manu_servies.append(_l)
        else:
            MANUELLES.append(_l)
urls.extend(MANUELLES)

vus, propres = set(), []
for u in urls:
    if u not in vus:
        vus.add(u)
        propres.append(u)
# v4 : plus de PAGES_A_CAPTURER.txt. Il repetait les memes pages en URLs
# brutes, une redondance a tenir en phase ; la liste vit ici, une fois.
out.append(f"\n## URLs — {len(propres)} pages à capturer\n")
out.append("```")
out.extend(propres)
out.append("```")
(HERE / "PAGES_A_CAPTURER.md").write_text("\n".join(out) + "\n", encoding="utf-8")

print(f"0 — TROUS DE L'ARBRE                 : {len(trous)}")
print(f"1 — tables materiaux manquantes      : {len(tables)}")
print(f"2 — composants en arbitrage sans page: {len(en_arbitrage)}")
print(f"3 — composants sans apiId ni page    : {len(sans_id)}")
print(f"4 — collections incompletes          : {len(collections_vides)} ({len(manquantes)} sans capture)")
print(f"3 bis — cout d'obtention inconnu        : {len(inconnus)}")
print(f"PAGES_A_CAPTURER.md ecrit — {len(propres)} URLs uniques")
if _manu_servies:
    print(f"  liste manuelle : {len(_manu_servies)} URL(s) desormais au depot, retirees de la "
          f"sortie — a effacer de ressources/PAGES_MANUELLES.md")
    for _u in _manu_servies:
        print(f"    {_u}")
