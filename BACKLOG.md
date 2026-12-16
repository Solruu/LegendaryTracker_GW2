> **Plan du restant** : `PLAN_RESTANT_v111.md` (10/11/2026) regroupe tout ce qui reste, par lot. Ce fichier-ci garde l'historique.

# Backlog

## Sommaire — sections ouvertes

Trié le 08/10/2026 (27 ouvertes, 19 closes déplacées), puis le 19/10/2026 : 3 closes de plus déplacées (régionalisation, clé dans l'URL, magasin partagé) ; 24 ouvertes, puis le 24/10/2026 : 19 closes de plus déplacées ; 5 ouvertes
**sans modification** dans `BACKLOG_CLOS.md`. Une section est close si son titre
porte ✅ sans réserve (« sauf », « reste », « ouvert »), et qu'elle n'a ni sous-section
« Reste » ni case `- [ ]` ouverte. Dans le doute, elle reste ici.

- 12 nonies. Restes de la fusion du catalogue (03/10/2026)
- 13. Flask : 400 « Clé API manquante » alors que le .env existe (16/12/2026)

## 12 nonies. Restes de la fusion du catalogue (03/10/2026)

Constat du 05/11 (sources v453, COHERENCE_CONSEILS_METAS_v6) : les points de
passage `ew` (Junkyard), `zak` (Forward Bivouac), `eb` (Promontory) et les codes
partages sp / de2 / gy / am / in sont regles depuis les releves du 12/10 — plus
aucun constat W. `dm` et `bf_meta` regles (voir plan v100).

- Depliage LW par episode : aucune capture ne liste les episodes ; l'acces reste
  declare par saison. Ouvert, faible valeur.
- COHERENCE_CONSEILS_METAS_v6 : 3 constats R sur Ad Infinitum (`adinf_dailies`
  nomme le Fractal Journal, `adinf_kelvei` les dos Finite Result / Upper Bound) —
  conseils d'etape, pas des recompenses de meta : faux positifs du detecteur.

## 13. Flask : 400 « Clé API manquante » alors que le .env existe (16/12/2026)

Symptôme (journal d'Antoine, 16/12 23:53) : `/health` 200, puis
`/api/legendaryarmory` et `/api/progression` en **400** ; le tracker affiche
« Cle API manquante — saisis ta clé API GW2 (champ 🔑) pour la synchro directe
sans Flask ».

Constats (lecture du poste, 16/12) :
- `.env` présent à la racine du clone local, inchangé depuis le 16/09, une
  ligne `GW2_API_KEY` de 72 caractères au bon format, sans BOM. Le vieux
  dossier `Legendary tracker` a aussi son `.env`. Aucun fichier déplacé.
- Le clone local est à jour (`HEAD == origin/main`, Flask v53) ; `load_env()`
  n'a pas changé depuis des semaines.
- Donc le serveur qui a répondu **n'a pas chargé ce .env**. Causes possibles,
  non départagées faute des premières lignes de la console :
  1. une variable d'environnement système `GW2_API_KEY` **vide** — `setdefault`
     la gardait en silence (corrigé en v54) ;
  2. un autre serveur lancé : `Downloads\gw2_flask_server_v46.py`, ou le
     `.exe` de `Legendary tracker\dist\`, qui cherche le `.env` à côté du
     `.exe` et non un dossier au-dessus (corrigé en v54 pour le `.exe`) ;
  3. un `.env` lu mais sans clé utilisable.

Flask v54 :
- [x] variable système vide ignorée, avec avertissement ;
- [x] `.exe` : `.env` cherché à côté, puis dans le dossier parent ;
- [x] le 400 dit où le `.env` a été cherché et pourquoi la clé manque (le
  tracker affiche ce texte tel quel) ; l'ancien conseil `?key=` (refusé
  depuis la v48) est retiré de `/api/progression`.
- [ ] Reste : relancer `start_server.bat` depuis la racine du clone et lire
  la ligne `[GW2] …` du démarrage pour confirmer la cause.

