# Arbitrages de l'arbre de craft

Source : `gw2_sources_v477.json` — 61 desaccords sur 1 composants.

Chaque ligne est une arete que le wiki propose et que la donnee contredit.
Elle reste **a plat** tant qu'elle n'est pas tranchee : rien n'a ete devine.


## Par composant, du plus expose au moins expose

| composant | desaccords | plus gros ecart | familles |
|---|---:|---:|---|
| `badge_of_honor` — Badge of Honor | 61 | 2500 | cout vendeur x58, deja compte par cascade x3 |

## DEJA COMPTE PAR CASCADE — 3 cas

Le composant arrive deja au legendaire par un chemin modelise, et la table
en propose un second. Soit ce second chemin ne vaut pas pour ce legendaire,
soit les deux sont reels et le chevauchement se declare dans
`qty_overlap_verified`.

| composant | legendaire | donnee | wiki | ecart | parents proposes |
|---|---|---:|---:|---:|---|
| `badge_of_honor` — Badge of Honor | `conflux` | 1500 | 2500 | 1000 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `warbringer` | 1250 | 2000 | 750 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `triumphant_hero` | 3000 | 3000 | 0 | commanders_compendium (vendeur), gift_of_battle (vendeur) |

## COUT VENDEUR — 58 cas

La table vendeur aplatit des options qui s'excluent. Se tranche en
regardant si le vendeur propose un choix ou une liste.

| composant | legendaire | donnee | wiki | ecart | parents proposes |
|---|---|---:|---:|---:|---|
| `badge_of_honor` — Badge of Honor | `strife_unending` | 0 | 2500 | 2500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `aetheric_anchor` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `aurora` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_bolt` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_frenzy` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_frostfang` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_howler` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_incinerator` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_kamohoalii_kotaki` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_kraitkin` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_kudzu` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_meteorlogicus` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_quip` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_rodgort` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_sunrise` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_the_bifrost` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_the_dreamer` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_the_flameseeker_prophecies` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_the_juggernaut` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_the_minstrel` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_the_moot` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_the_predator` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen1_twilight` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_astralaria` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_chuka_and_champawat` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_claw_of_the_khan_ur` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_eureka` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_exordium` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_flames_of_war` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_hope` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_nevermore` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_pharus` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_sharur` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_shooshadoo` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_the_binding_of_ipos` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_the_hms_divinity` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_the_shining_blade` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_verdarach` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen2_xiuquatl` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_argument` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_bite` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_breath` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_claw` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_fang` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_flight` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_gaze` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_insight` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_persuasion` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_rending` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_scale` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_tail` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_voice` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_weight` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_wing` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `gen3_aurenes_wisdom` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `klobjarne_geirr` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `transcendence` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
| `badge_of_honor` — Badge of Honor | `vision` | 0 | 500 | 500 | commanders_compendium (vendeur), gift_of_battle (vendeur) |
