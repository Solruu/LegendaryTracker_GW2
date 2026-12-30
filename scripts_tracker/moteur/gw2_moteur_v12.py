#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le moteur de calcul, ecrit UNE fois.

POURQUOI CE FICHIER EXISTE. La cascade etait reimplementee DIX fois : neuf
scripts Python et le JSX. Elles avaient deja diverge sans que rien ne le
signale — `gw2_deplie_wiki_v10` et `gw2_arbitrages_v5` calculaient leurs totaux
en IGNORANT `alt_groups`, quand l'audit, les deux confrontations et le JSX les
appliquaient. Le deplieur decidait donc « deja compte par cascade » et « ca
casserait un total ailleurs » sur des nombres qui ne tenaient aucun compte des
choix declares.

Aucun typage n'aurait attrape ca : dix boucles bien formees qui ne disent pas la
meme chose. Ce qui l'attrape, c'est qu'il n'y en ait plus qu'une.

CE QUE LE MODELE DERIVE AU LIEU DE LE STOCKER. La donnee porte deux vues du
meme fait : `qty` dit « tel composant est exige par tel parent, en telle
quantite », et `needed_for` liste les memes parents. Sur 506 composants, 140
ont les deux qui ne concordent plus, et l'un d'eux pointe vers un legendaire
qui n'existe pas (`armor_perfected_envoy`). C'est la table parallele que les
regles du projet interdisent, dans la donnee cette fois.

Le modele ne stocke donc que les aretes, une fois, et expose `consommateurs` et
`composants` en PROPRIETES CALCULEES. Il devient impossible qu'elles divergent,
parce qu'elles n'existent pas separement. La donnee garde `needed_for` tant que
le JSX s'en sert pour son index inverse, mais plus rien ici ne le lit.

CE QUI RESTE A FAIRE APRES CE FICHIER. Le JSX porte la dixieme implementation,
et il doit la garder : le calcul se refait a chaque clic, dans le navigateur.
La parade n'est pas de la supprimer mais de la CONFRONTER — un test qui fait
tourner les deux moteurs sur les memes sources et compare tous les totaux de
tous les legendaires. Tant qu'il n'existe pas, la divergence reste possible de
ce cote-la.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

# Les armures se comptent par piece. Les 3 Gifts et Shard of Glory (250) sont identiques quel
# que soit le poids/emplacement -- suffixe __per_piece, x6 (un set complet). Mais le cout brut
# ascended (Ascended Shard of Glory, marque Grandmaster, WvW Skirmish Claim Ticket) varie non
# seulement par POIDS mais aussi par EMPLACEMENT au sein d'un meme poids -- confirme le
# 10/09/2026 : Triumphant Hero Wargreaves (lourd, bottes) = 3 Armorsmith's Mark, quand Ardent
# Glorious Legplates (lourd, jambieres) = 4 Armorsmith's Mark ; Triumphant Hero Masque (leger,
# casque) = 175 tickets, Brigandine (moyen, torse) = 350. Suffixe dedie __piece_{poids}_
# {emplacement}, une valeur par piece REELLEMENT confirmee -- jamais interpole entre emplacements
# ou poids voisins.
ARMURES = frozenset({"perfected_envoy", "obsidian", "triumphant_hero", "ardent_glorious"})
ARMOR_SLOTS = ("helm", "shoulders", "chest", "gloves", "legs", "boots")
# v10 : emplacements ecrits autrement ailleurs (collections Arcanum : « head »).
SLOT_MOTEUR = {"head": "helm"}
PIECES = 6
SUFFIXES = (("", 1), ("__per_piece", PIECES), ("__onetime", 1),
            ("__per_unit", 1), ("__full_set", 1))
PROFONDEUR = 12
# v8 : voie GRATUITE d'un choix (recolte, sources libres). Ce n'est pas un
# composant -- une voie d'acquisition n'en est jamais un (audit) -- et elle ne
# coute rien : ni l'un ni l'autre moteur ne la compte. Toujours en tete des
# options, donc defaut. Meme identifiant cote JSX et audit.
VOIE_LIBRE = "_recolte"


@dataclass(frozen=True)
class Choix:
    """Un-parmi-N declare : `alt_groups`.

    La selection se fait par (groupe, CIBLE) et non par groupe : douze armes
    gen2 acceptent Maguuma ou Desert et repondent chacune pour elle-meme.
    `defaut` est toujours la premiere option — la voie la plus efficiente quand
    il y en a une, sinon la premiere de la liste ; l'audit le verifie.
    """
    id: str
    qty: int
    options: tuple[str, ...]
    cibles: tuple[str, ...]
    brut: dict = field(default_factory=dict, repr=False)

    @property
    def defaut(self) -> str:
        return self.options[0]

    def retenue(self, cible: str, selection: dict | None) -> str:
        if not selection:
            return self.defaut
        v = selection.get(self.id)
        if isinstance(v, str):          # ancien format : un choix pour tout
            return v
        if isinstance(v, dict):
            return v.get(cible) or self.defaut
        return self.defaut


@dataclass(frozen=True)
class Composant:
    """Un noeud de l'arbre. Ses aretes sont dans `qty`, et nulle part ailleurs."""
    id: str
    brut: dict = field(default_factory=dict, repr=False)
    modele: "Modele" = field(default=None, repr=False, compare=False)

    @property
    def nom(self) -> str:
        n = self.brut.get("name")
        return (n.get("en") or n.get("fr")) if isinstance(n, dict) else (n or self.id)

    @property
    def qty(self) -> dict:
        return self.brut.get("qty") or {}

    @property
    def cadence(self) -> list:
        return ((self.brut.get("cadence") or {}).get("sources")) or []

    @property
    def sources(self) -> list:
        return self.brut.get("sources") or []

    @property
    def consommateurs(self) -> list[str]:
        """Les parents qui l'exigent — DERIVE de `qty`, jamais stocke.

        `needed_for` dit la meme chose dans la donnee et ne la dit deja plus
        pareil pour 140 composants sur 506. On ne le lit pas.
        """
        return sorted({k.split("__")[0] for k in self.qty})

    @property
    def composants(self) -> list[str]:
        """Ses propres enfants : les composants qui le citent comme parent."""
        return sorted(c.id for c in self.modele.composants.values() if self.id in c.qty)


@dataclass(frozen=True)
class Legendaire:
    """Une cible du calcul. Toutes ne sont pas declarees : un identifiant peut
    n'exister que comme cle de `qty`, et le tracker doit quand meme le compter —
    c'est ainsi qu'on voit les cibles fantomes au lieu de les perdre."""
    id: str
    brut: dict = field(default_factory=dict, repr=False)
    declare: bool = True

    @property
    def nom(self) -> str:
        n = self.brut.get("name")
        return (n.get("en") or n.get("fr")) if isinstance(n, dict) else (n or self.id)

    @property
    def type(self) -> str | None:
        t = self.brut.get("type")
        return (t.get("en") or t.get("fr")) if isinstance(t, dict) else t

    @property
    def generation(self) -> str | None:
        for p in ("gen1_", "gen2_", "gen3_"):
            if self.id.startswith(p):
                return p[:-1]
        return None

    @property
    def collections(self) -> list:
        return self.brut.get("collections") or []

    @property
    def est_armure(self) -> bool:
        return self.id in ARMURES


class Modele:
    """Les sources chargees, et le seul endroit ou la cascade est ecrite."""

    def __init__(self, chemin: str | Path):
        self.chemin = Path(chemin)
        self.brut = json.loads(self.chemin.read_text(encoding="utf-8"))
        self._construire()

    def _construire(self):
        self.composants = {
            cid: Composant(cid, c, self) for cid, c in self.brut["craft_components"].items()
        }
        self.choix = {
            gid: Choix(gid, g.get("qty", 0), tuple(g.get("options") or ()),
                       tuple(g.get("targets") or ()), g)
            for gid, g in (self.brut.get("alt_groups") or {}).items()
        }
        declares = self.brut.get("legendaries") or {}
        vises = {k.split("__")[0] for c in self.composants.values() for k in c.qty
                 if k.split("__")[0] not in self.composants}
        self.legendaires = {lid: Legendaire(lid, v) for lid, v in declares.items()}
        for lid in sorted(vises - set(declares)):
            self.legendaires[lid] = Legendaire(lid, {}, declare=False)

    @classmethod
    def depuis(cls, data: dict, chemin=None) -> "Modele":
        """Un modele sur des sources DEJA chargees — l'audit lit son fichier
        lui-meme et ne doit pas le relire une seconde fois."""
        m = cls.__new__(cls)
        m.chemin = Path(chemin) if chemin else Path("<memoire>")
        m.brut = data
        m._construire()
        return m

    @classmethod
    def dernier(cls, dossier: str | Path = None) -> "Modele":
        """La version la plus haute du dossier. Un chemin fige devient
        introuvable des la passe suivante ; c'est arrive."""
        d = Path(dossier) if dossier else Path(__file__).resolve().parents[2]
        return cls(max(d.glob("gw2_sources_v*.json"),
                       key=lambda p: int(p.stem.split("_v")[-1])))

    @property
    def cibles(self) -> list[str]:
        """Tout ce que `qty` vise et qui n'est pas un composant."""
        return sorted(self.legendaires)

    @property
    def fantomes(self) -> list[str]:
        return sorted(l.id for l in self.legendaires.values() if not l.declare)

    def _etapes(self, cible, faites, perimetre=None):
        """(etape, faite) pour chaque etape de collection de la cible.

        v4 : les SOUS-COLLECTIONS comptent. Aurora I porte six collections de
        carte (`subcollections`, cles de synchro aurora_bf, aurora_sl...), dont
        les etapes coutent karma, rubis, jade, perles. Ces couts vivaient dans
        `qty_extras`, une seconde structure posee sur le composant et appliquee
        a part : ils sont desormais un `cost` d'etape, comme le Henge et
        Astral, et se lisent par ce seul chemin. Une sous-collection est faite
        si son propre statut le dit ou si sa collection mere est terminee.
        """
        if cible not in self.legendaires:
            return
        faites = faites or {}
        for cle, col in (self.legendaires[cible].brut.get("collections") or {}).items():
            if not isinstance(col, dict):
                continue
            if perimetre is not None and cle not in perimetre:
                continue
            sc = faites.get(cle) or faites.get(str(col.get("id"))) or {}
            entier = bool(sc.get("done"))
            bits = sc.get("bits") or []
            for item in col.get("items") or []:
                if isinstance(item, dict):
                    yield item, entier or item.get("bit") in bits
            subs = col.get("subcollections") or {}
            if isinstance(subs, list):  # Vision I : simple liste de cartes
                subs = {str(x.get("id")): x for x in subs if isinstance(x, dict)}
            for sk, sub in subs.items():
                if not isinstance(sub, dict):
                    continue
                ss = faites.get(sk) or faites.get(str(sub.get("id"))) or {}
                sentier = entier or bool(ss.get("done"))
                sbits = ss.get("bits") or []
                for item in sub.get("items") or []:
                    if isinstance(item, dict):
                        yield item, sentier or item.get("bit") in sbits

    def _satisfaits(self, cible, faites):
        """Les composants qu'une etape DEJA VALIDEE rend inutiles.

        Quand une etape de collection pointe vers un composant — champ
        `component`, pose sur les etapes « Vision of Equipment » — et que cette
        etape est cochee, ce composant est fabrique : il ne reste rien a
        farmer, ni lui ni ce qui le compose. Six armes Astral terminees, et les
        3 000 minerais de kralkatite comme les 3 000 poudres de quartz rose
        n'ont plus lieu d'etre reclames.

        `qty_extras` ne pouvait pas porter cela : il n'AJOUTE que, et seulement
        sur les cles a plat, alors que le kralkatite arrive par la cascade —
        minerai, lingot, armes Astral, Vision. Le neutraliser par un surcout
        aurait demande de recopier la branche a plat, donc de reconstruire la
        table parallele que le palier `astral_weapons` venait de supprimer.

        La regle est generale : elle vaut pour toute etape reliee a un
        composant, sur n'importe quelle cible.
        """
        if not faites or cible not in self.legendaires:
            return frozenset()
        return frozenset(item["component"] for item, faite in self._etapes(cible, faites)
                         if faite and item.get("component"))

    def totaux(self, cible: str, selection: dict | None = None,
               detail: bool = False,
               collections_faites: dict | None = None,
               poids_par_emplacement: dict | None = None,
               pieces_restantes: dict | None = None,
               perimetre=None,
               stocks: dict | None = None,
               copies: dict | None = None,
               _sans_etapes: bool = False,
               acquis=None):
        """Ce que le tracker AFFICHE pour une cible : cles a plat plus cascade.

        `pieces_restantes` : {armure: n}, le nombre de pieces d'un set qu'il
        reste a fabriquer (0 a 6, defaut 6). v5 : l'onglet d'une armure
        multipliait un cout par piece ECRIT A LA MAIN par ce nombre, a cote du
        moteur. Desormais `__per_piece` vaut v x n, les couts par emplacement et
        `__full_set` sont ramenes au prorata n/6 (sans correspondance id
        d'armurerie -> emplacement, on ne sait pas QUELLE piece est possedee),
        et `__onetime` n'est du que s'il reste au moins une piece. Meme regle
        cote JSX, comparee par le test de conformite.

        `selection` : {id_de_groupe: {cible: option}} — ou {id: option} pour
        l'ancien format. Absent, chaque groupe prend son defaut.

        `poids_par_emplacement` : {armure: {emplacement: poids}}, un poids
        (light/medium/heavy) par emplacement (helm/shoulders/chest/gloves/
        legs/boots) — meme forme que le picker JSX (readArmorWeightCounts
        travaille sur la meme donnee). Un emplacement absent vaut "light" par
        defaut, jamais "aucune piece". Pour chaque emplacement, le cout brut
        est cherche a la cle exacte `{armure}__piece_{poids}_{emplacement}` :
        il varie par POIDS ET par EMPLACEMENT (confirme le 10/09/2026 —
        Wargreaves lourd/bottes et Legplates lourd/jambieres n'ont pas le
        meme compte de marque), jamais interpole entre cellules voisines.

        `perimetre` (v6) : une liste de cles de collections de la cible. Seuls
        les `cost` des etapes de ces collections sont poses, puis developpes
        par la cascade ; ni cle a plat ni choix. C'est ce que compte une
        sous-chaine (Henge d'Aurora : 16 pierres, 67 200 karma, 16 000 magie
        non liee) sans recopier ses prix a la main. Meme parametre cote JSX
        (`computeGrandTotal`, 4e argument), compare par le test de conformite.

        `detail=True` rend aussi la part APPORTEE PAR LA CHAINE, seule facon de
        savoir ou une cle a plat peut ceder la place sans perdre son cout. Les
        appelants la recalculaient chacun de leur cote, et pas pareil : l'un
        oubliait la contribution des choix.
        """
        # v10 : EXEMPLAIRES. `copies` : {cible: [premier, supplementaires]}.
        # Le premier exemplaire coute ce que la cible coute aujourd'hui
        # (collections comprises) ; chaque exemplaire supplementaire ne refait
        # QUE la fabrication -- les collections sont des succes de compte,
        # faits une fois -- donc ni cout d'etape, ni composant satisfait par
        # une etape. [0, k] : la cible est deja possedee, k de plus. Absent :
        # [1, 0], un exemplaire, comme avant. Meme regle cote JSX
        # (computeGrandTotal, 5e argument), comparee par la conformite.
        cp = (copies or {}).get(cible) if perimetre is None else None
        if cp is not None and list(cp) != [1, 0]:
            premier, supp = int(cp[0]), int(cp[1])
            t: dict[str, float] = {}
            pose: dict[str, float] = {}
            parts = []
            if premier:
                parts.append((1, dict(collections_faites=collections_faites,
                                      stocks=stocks, acquis=acquis)))
            if supp:
                parts.append((supp, dict(collections_faites=None,
                                         stocks=None if premier else stocks,
                                         _sans_etapes=True, acquis=acquis)))
            for k, kw in parts:
                a, b = self.totaux(cible, selection, True,
                                   poids_par_emplacement=poids_par_emplacement,
                                   pieces_restantes=pieces_restantes, **kw)
                for cid, v in a.items():
                    t[cid] = t.get(cid, 0) + v * k
                for cid, v in b.items():
                    pose[cid] = pose.get(cid, 0) + v * k
            return (t, pose) if detail else t

        # Une cible COMPOSEE ne possede aucun composant en propre : elle vaut N
        # exemplaires d'autres cibles. `upgrades_combined` est la seule pour
        # l'instant -- 6 runes, 2 cachets, 1 relique. Avant, son total valait
        # zero et le JSX codait les cinq monnaies en dur a cote : une table
        # parallele que rien ne tenait a jour. La composition est declaree dans
        # les donnees, les deux moteurs la lisent.
        compo = (self.legendaires[cible].brut.get("composition")
                 if cible in self.legendaires and perimetre is None else None)
        if compo:
            t: dict[str, float] = {}
            for sous, n in compo.items():
                for cid, v in self.totaux(sous, selection, False,
                                          collections_faites,
                                          poids_par_emplacement,
                                          pieces_restantes, acquis=acquis).items():
                    t[cid] = t.get(cid, 0) + v * n
            return (t, {}) if detail else t

        armure = cible in ARMURES
        pw = (poids_par_emplacement or {}).get(cible) or {}
        n = (pieces_restantes or {}).get(cible, PIECES) if armure else PIECES
        # v10 : les pieces peuvent etre DONNEES une a une, [[poids, emplacement],
        # ...] -- ce que l'onglet Pieces coche. Chaque piece compte alors son
        # cout exact (cle __piece_{poids}_{emplacement}), plus de prorata ni de
        # poids par defaut. Un entier garde l'ancienne lecture (outils Python,
        # total de reference du wiki : un set complet, leger).
        liste = n if isinstance(n, (list, tuple)) else None
        if liste is not None:
            n = len(liste)
        # v9 : PIECES PAR POIDS hors set (Eikasia : 1 emplacement x 3 poids).
        # La legendaire porte `pieces` sans etre un set : ses aretes simples
        # decrivent UNE piece achetee (liste du wiki). `pieces_restantes` donne
        # alors le nombre de pieces PAYANTES restantes (l'appelant deduit
        # `pieces_offertes`) ; absent, une piece -- le total de reference du
        # wiki, comme avant. Meme regle cote JSX (computeGrandTotal).
        par_piece = (not armure and cible in self.legendaires
                     and isinstance(self.legendaires[cible].brut.get("pieces"), int))
        n_simple = (pieces_restantes or {}).get(cible, 1) if par_piece else 1
        if isinstance(n_simple, (list, tuple)):
            n_simple = len(n_simple)
        if armure and liste is not None and not liste:
            n_simple = 0  # v10 : rien de coche, rien du set (precurseur compris)
        mults = {"": n_simple, "__per_piece": n, "__onetime": 1 if n > 0 else 0,
                 "__per_unit": 1, "__full_set": 1 if n == PIECES else n / PIECES}
        satisfaits = self._satisfaits(cible, collections_faites)
        # v12 : ACHATS UNIQUES PAR COMPTE (kind `account_unlock`) chaines par
        # `qty` -- le Commander's Compendium (300 po + 250 insignes) sous
        # Commander's Wings of War. Ils comptent tant qu'ils ne sont pas acquis
        # (`acquis` : coche a la main, ou tag de commandant lu sur le compte),
        # puis sortent du total avec tout ce qui les compose, comme un
        # composant satisfait par une etape. Un exemplaire supplementaire ne
        # les repaie jamais : ils servent le compte, pas l'objet. Meme regle
        # cote JSX (v312).
        uniques = {k for k, c in self.composants.items() if c.brut.get("kind") == "account_unlock"}
        satisfaits = satisfaits | (uniques if _sans_etapes else (uniques & set(acquis or ())))

        # v8 : une option d'ACHAT ne paie que ce qui manque. `stocks` est la
        # forme du JSX ({apiId: quantite}) ; absent, rien n'est deduit et le
        # total est le besoin brut, comme avant. La cible elle-meme garde son
        # total : le deja-acquis ne bouge pas, seul le cout de l'achat baisse.
        def manque(x, n):
            c = self.composants.get(x)
            api = c.brut.get("apiId") if c else None
            if not stocks or api is None:
                return n
            st = stocks.get(str(api))
            if isinstance(st, (int, float)) and api == 1:
                st = st // 10000  # v11 : le portefeuille rend l'or en cuivre (stockUnite du JSX)
            return max(0, n - st) if isinstance(st, (int, float)) else n

        t: dict[str, float] = {}
        for cid, c in (self.composants.items() if perimetre is None else ()):
            if cid in satisfaits:
                continue
            q = c.qty
            for suf, _ in SUFFIXES:
                if suf in ("__per_piece", "__full_set") and not armure:
                    continue
                v = q.get(cible + suf)
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    t[cid] = t.get(cid, 0) + v * mults[suf]
            if armure and liste is not None:
                for poids, slot in liste:
                    v = q.get(f"{cible}__piece_{poids}_{slot}")
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        t[cid] = t.get(cid, 0) + v
            elif armure:
                for slot in ARMOR_SLOTS:
                    poids = pw.get(slot, "light")
                    v = q.get(f"{cible}__piece_{poids}_{slot}")
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        t[cid] = t.get(cid, 0) + (v if n == PIECES else v * n / PIECES)
        for ch in (self.choix.values() if perimetre is None else ()):
            if cible in ch.cibles:
                o = ch.retenue(cible, selection)
                if o not in satisfaits and o in self.composants:
                    t[o] = t.get(o, 0) + ch.qty
        # Ce qu'une etape de collection CONSOMME tant qu'elle n'est pas faite —
        # le sens direct que `component` ne portait pas. Meme regle que le JSX,
        # au meme endroit : avant la cascade, et sans statut l'etape est reputee
        # non faite. Le test de conformite compare les deux.
        # v10 : pieces DONNEES une a une -> seules les collections utiles a
        # la selection coutent : une collection liee a un emplacement
        # (`slot`, Arcanum d'Obsidienne) si une piece cochee l'occupe, une
        # collection sans emplacement si au moins une piece est cochee.
        etapes_cles = perimetre
        liste_p = (pieces_restantes or {}).get(cible) if perimetre is None else None
        if isinstance(liste_p, (list, tuple)) and cible in self.legendaires:
            occupes = {SLOT_MOTEUR.get(str(sl), sl) for _, sl in liste_p}
            etapes_cles = [k for k, col in (self.legendaires[cible].brut.get("collections") or {}).items()
                           if isinstance(col, dict) and (
                               (SLOT_MOTEUR.get(str(col["slot"]), col["slot"]) in occupes) if col.get("slot")
                               else bool(liste_p))]
        for item, faite in (() if _sans_etapes else self._etapes(cible, collections_faites, etapes_cles)):
            cout = item.get("cost")
            if not cout or faite:
                continue
            for cid, n in cout.items():
                if isinstance(n, (int, float)) and not isinstance(n, bool) \
                        and cid not in satisfaits:
                    t[cid] = t.get(cid, 0) + n
        # Les apports de la cascade sont REMPLACES a chaque tour, jamais
        # cumules : les additionner ferait grossir un total a chaque passe.
        # v7 : LOT DE PRODUCTION (decision d'Antoine, 24/10). Une recette peut
        # rendre plusieurs unites (Master Maintenance Oil : 5 par fabrication).
        # Un composant qui porte `lot` a ses aretes ENFANTS exprimees par
        # fabrication, telles que la recette les lit ; on compte
        # ceil(besoin / lot) fabrications. Meme regle cote JSX.
        lots = {k: c.brut.get("lot") for k, c in self.composants.items()
                if isinstance(c.brut.get("lot"), int) and c.brut.get("lot") > 1}

        # v11 : un intermediaire DEJA POSSEDE ne se refabrique pas. Ses enfants
        # partent de ce qui manque (besoin - stock), plus du besoin brut : avec
        # 1 Gift of Bones sur 2, les os affichaient 500/100/100/200 au lieu de
        # 250/50/50/100 (signale par Antoine, 29/12). Le composant garde son
        # total (le deja-acquis ne bouge pas), seuls ses enfants baissent. Sans
        # `stocks`, `manque` est neutre. Meme regle cote JSX (v311).
        def fabrications(k):
            v = manque(k, t.get(k, 0))
            return math.ceil(v / lots[k] - 1e-9) if k in lots else v

        pose: dict[str, float] = {}
        for _ in range(PROFONDEUR):
            apport: dict[str, float] = {}
            for cid, c in self.composants.items():
                if cid in satisfaits:
                    continue
                for k, v in c.qty.items():
                    if isinstance(v, (int, float)) and not isinstance(v, bool) \
                            and k in self.composants and t.get(k, 0) > 0:
                        apport[cid] = apport.get(cid, 0) + v * fabrications(k)
            for ch in self.choix.values():
                for x in ch.cibles:
                    if x in self.composants and t.get(x, 0):
                        o = ch.retenue(x, selection)
                        if o in satisfaits or o not in self.composants:
                            continue  # v8 : VOIE_LIBRE ne coute rien
                        # v11 : toute option paie ce qui manque, achat ou non
                        # (v8 ne le faisait que pour un achat) -- meme regle
                        # que les aretes ci-dessus.
                        n = manque(x, t[x])
                        if n:
                            apport[o] = apport.get(o, 0) + ch.qty * n
            bouge = False
            for cid, v in apport.items():
                if pose.get(cid, 0) != v:
                    t[cid] = t.get(cid, 0) - pose.get(cid, 0) + v
                    pose[cid] = v
                    bouge = True
            if not bouge:
                break
        return (t, pose) if detail else t

    def tous_totaux(self, selection: dict | None = None) -> dict[str, dict]:
        return {l: self.totaux(l, selection) for l in self.cibles}


if __name__ == "__main__":
    m = Modele.dernier()
    print(f"{m.chemin.name} : {len(m.composants)} composants, "
          f"{len(m.legendaires)} cibles ({len(m.fantomes)} non declarees), "
          f"{len(m.choix)} choix")
    if m.fantomes:
        print("  cibles visees par qty mais absentes de `legendaries` :")
        for f in m.fantomes:
            print(f"     {f}")
    t = m.totaux("gen1_twilight")
    for k in ("mystic_clover", "mystic_coin", "glob_of_ectoplasm", "obsidian_shard"):
        print(f"  twilight {k:20} {t.get(k, 0)}")
