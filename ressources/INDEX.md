# Ressources — captures HTML de référence

Captures brutes servant de source aux données du tracker. Elles sont versées
**telles quelles**, sans nettoyage : une absence dans une capture tronquée n'est
pas une absence, et un extrait dérivé ne permettrait à personne de vérifier ce
que le parseur a laissé tomber.

## Conventions

- Un fichier = une page source. Nom = titre canonique de la page en `snake_case`,
  sans le suffixe de provenance (le dossier le porte déjà).
- Suffixe `__<section>` quand la capture ne couvre **qu'une section** de la page
  et non l'article entier. Exemple : `ancient_bone__dropped_by.html`.
- Pas de suffixe de version : ces fichiers sont des captures datées, pas des
  livrables. Une nouvelle capture **remplace** l'ancienne et la date change
  ci-dessous. L'historique git conserve la précédente.
- Poids : le HTML se comprime à 3 %. Aucune raison de trier ni d'élaguer.

## Portée des captures

Trois profondeurs coexistent, à connaître avant de parser :

| profondeur | contenu | fichiers concernés |
|---|---|---|
| article complet | innerHTML de `<div id="content">` : `a#top`, `#siteNotice`, `#firstHeading`, puis `#bodyContent` entier — encadré d'objet, acquisition, utilisations, notes | la majorité des pages `wiki/` |
| article filtré | idem, **moins une section nommée**, remplacée sur place par un commentaire HTML qui nomme la section, la date et le nombre d'octets coupés | 70 fichiers, tous « Available prefixes » |
| section seule | le tableau `NPC \| Level \| Rank \| Locations \| Quantity` uniquement | les 12 `__dropped_by`, dont 4 suffixés `_p2` (débordement de la table) |

La portée était `#bodyContent` jusqu'au lot 7 (05/09/2026) ; elle est passée à
`<div id="content">` ensuite. Les captures antérieures n'ont pas été reprises :
un `#firstHeading` absent n'est donc pas une anomalie de page.

## Les huit lignes de trophées, tous paliers

Les gifts consomment 50 T3 + 50 T4 + 250 T5 + 100 T6 par ligne : **le T5 pèse
plus de la moitié du volume**, le T6 moins d'un quart. Le bloc « Où farmer »
ne couvre aujourd'hui que le T6.

Le palier T6 est versé en **section « Dropped by » seule** (suffixe
`__dropped_by`) ; les paliers T3 à T5 sont versés en **articles complets** : le
tableau des mobs y est noyé au milieu des recettes et des conteneurs. Un
parseur doit localiser la section avant de lire les lignes — `gw2_parse_dropped_by_v1.py`
ne sait pour l'instant traiter que les fragments.

| ligne | T3 | T4 | T5 | T6 |
|---|---|---|---|---|
| Os | `bone` | `heavy_bone` | `large_bone` | `ancient_bone__dropped_by` |
| Griffes | `claw` | `sharp_claw` | `large_claw` | `vicious_claw__dropped_by` |
| Crocs | `fang` | `sharp_fang` | `large_fang` | `vicious_fang__dropped_by` |
| Écailles | `scale` | `smooth_scale` | `large_scale` | `armored_scale__dropped_by` |
| Totems | `totem` | `engraved_totem` | `intricate_totem` | `elaborate_totem__dropped_by` |
| Poussière | `pile_of_radiant_dust` | `pile_of_luminous_dust` | `pile_of_incandescent_dust` | `pile_of_crystalline_dust__dropped_by` |
| Venin | `venom_sac` | `full_venom_sac` | `potent_venom_sac` | `powerful_venom_sac__dropped_by` |
| Sang | `vial_of_blood` | `vial_of_thick_blood` | `vial_of_potent_blood` | `vial_of_powerful_blood__dropped_by` |

Toutes dans `wiki/`, versées le 2026-08-27.

**Pagination.** Le wiki plafonne ces tableaux à 150 lignes et renvoie la suite
derrière un lien « further results » (`offset=150`). Les suites sont versées à
part, suffixe `__dropped_by_pN`. Quatre lignes étaient concernées, toutes au T5 :

| ligne | page 1 | page 2 | total |
|---|---|---|---|
| `large_bone` | 150 | 11 | 161 |
| `large_claw` | 150 | 25 | 175 |
| `pile_of_incandescent_dust` | 150 | 80 | 230 |
| `potent_venom_sac` | 150 | 11 | 161 |

`gw2_parse_dropped_by_v2.py` les recolle tout seul et **lève** si un NPC apparaît
dans deux pages — un recouvrement signalerait un mauvais offset. Aucune page 3 :
les quatre suites sont sous le plafond et ne portent pas de lien « further results ».

**Plus aucune capture tronquée.**

## wiki/ — Guild Wars 2 Wiki (wiki.guildwars2.com)

| fichier | page source | portée | versé le |
|---|---|---|---|
| `ancient_bone__dropped_by.html` | Ancient Bone | section « Dropped by », 120 NPC | 2026-08-27 |
| `armored_scale__dropped_by.html` | Armored Scale | section « Dropped by », 90 NPC | 2026-08-27 |
| `elaborate_totem__dropped_by.html` | Elaborate Totem | section « Dropped by », 56 NPC | 2026-08-27 |
| `pile_of_crystalline_dust__dropped_by.html` | Pile of Crystalline Dust | section « Dropped by », 143 NPC | 2026-08-27 |
| `powerful_venom_sac__dropped_by.html` | Powerful Venom Sac | section « Dropped by », 120 NPC | 2026-08-27 |
| `vial_of_powerful_blood__dropped_by.html` | Vial of Powerful Blood | section « Dropped by », 74 NPC | 2026-08-27 |
| `vicious_claw__dropped_by.html` | Vicious Claw | section « Dropped by », 110 NPC | 2026-08-27 |
| `vicious_fang__dropped_by.html` | Vicious Fang | section « Dropped by », 87 NPC | 2026-08-27 |
| `ancient_coin.html` | Ancient Coin | article complet | 2026-08-27 |
| `ascended_shard_of_glory.html` | Ascended Shard of Glory | article complet | 2026-08-27 |
| `charged_lodestone.html` | Charged Lodestone | article complet | 2026-08-27 |
| `chromatic_sap.html` | Chromatic Sap | article complet | 2026-08-27 |
| `corrupted_lodestone.html` | Corrupted Lodestone | article complet | 2026-08-27 |
| `crystal_lodestone.html` | Crystal Lodestone | article complet | 2026-08-27 |
| `curious_mursaat_currency.html` | Curious Mursaat Currency | article complet | 2026-08-27 |
| `curious_mursaat_remnants.html` | Curious Mursaat Remnants | article complet | 2026-08-27 |
| `curious_mursaat_ruin_shard.html` | Curious Mursaat Ruin Shard | article complet | 2026-08-27 |
| `destroyer_lodestone.html` | Destroyer Lodestone | article complet | 2026-08-27 |
| `evergreen_lodestone.html` | Evergreen Lodestone | article complet | 2026-08-27 |
| `glacial_lodestone.html` | Glacial Lodestone | article complet | 2026-09-05 |
| `lodestone.html` | Lodestone | article complet — page générique des orbes | 2026-08-27 |
| `mists_gate_residue.html` | Mists Gate Residue | article complet | 2026-08-27 |
| `molten_lodestone.html` | Molten Lodestone | article complet | 2026-09-05 |
| `mordrem_lodestone.html` | Mordrem Lodestone | article complet | 2026-08-27 |
| `mursaat_obsidian_chunk.html` | Mursaat Obsidian Chunk | article complet | 2026-08-27 |
| `mursaat_runestone.html` | Mursaat Runestone | article complet | 2026-08-27 |
| `neutralized_titan_alloy.html` | Neutralized Titan Alloy | article complet | 2026-08-27 |
| `onyx_lodestone.html` | Onyx Lodestone | article complet | 2026-08-27 |
| `raw_enchanting_stone.html` | Raw Enchanting Stone | article complet | 2026-08-27 |
| `seer_runestone.html` | Seer Runestone | article complet | 2026-08-27 |
| `shadowstone_fragment.html` | Shadowstone Fragment | article complet | 2026-08-27 |
| `shard_of_bava_nisos.html` | Shard of Bava Nisos | article complet | 2026-08-27 |
| `shard_of_janthir_syntri.html` | Shard of Janthir Syntri | article complet | 2026-08-27 |
| `shard_of_lowland_shore.html` | Shard of Lowland Shore | article complet | 2026-08-27 |
| `shard_of_mistburned_barrens.html` | Shard of Mistburned Barrens | article complet | 2026-08-27 |
| `shard_of_the_homestead.html` | Shard of the Homestead | article complet | 2026-08-27 |
| `tale_of_adventure.html` | Tale of Adventure | article complet | 2026-08-27 |
| `titan_heatstone.html` | Titan Heatstone | article complet | 2026-08-27 |
| `unusual_coin.html` | Unusual Coin | article complet | 2026-08-27 |
| `lump_of_mithrillium.html` | Lump of Mithrillium | article complet | 2026-08-27 |
| `provisioner_token.html` | Provisioner Token | article complet | 2026-08-27 |
| `precursor_weapon.html` | Precursor weapon | table des 53 précurseurs, avec génération | 2026-08-27 |
| `caladbolg.html` | Caladbolg | article complet — arme d'histoire, chaîne Knight of the Thorn | 2026-08-27 |
| `eternity.html` | Eternity | article complet — table de recette en cascade | 2026-08-27 |
| `astralaria.html` | Astralaria | article complet — table de recette en cascade | 2026-08-27 |
| `astralaria_i_the_device.html` | Astralaria I: The Device | collection, 19 objets | 2026-08-27 |
| `astralaria_ii_the_apparatus.html` | Astralaria II: The Apparatus | collection, 14 objets | 2026-08-27 |
| `astralaria_iii_the_mechanism.html` | Astralaria III: The Mechanism | collection, 33 objets | 2026-08-27 |
| `astralaria_iv_the_cosmos.html` | Astralaria IV: The Cosmos | collection, 54 objets | 2026-08-27 |
| `hope.html` | HOPE | article complet — table de recette en cascade | 2026-09-01 |
| `hope_i_research.html` | HOPE I: Research | collection, 20 objets | 2026-09-01 |
| `hope_ii_development.html` | HOPE II: Development | collection, 14 objets | 2026-09-01 |
| `hope_iii_prototype.html` | HOPE III: Prototype | collection, 31 objets | 2026-09-01 |
| `hope_iv_the_catalyst.html` | HOPE IV: The Catalyst | collection, 59 objets | 2026-09-01 |
| `bolt.html` | Bolt | article complet — table de recette en cascade | 2026-09-01 |
| `bolt_i_the_experimental_sword.html` | Bolt I: The Experimental Sword | collection, 21 objets | 2026-09-01 |
| `bolt_ii_the_perfected_sword.html` | Bolt II: The Perfected Sword | collection, 13 objets | 2026-09-01 |
| `bolt_iii_zap.html` | Bolt III: Zap | collection, 30 objets | 2026-09-01 |
| `nevermore.html` | Nevermore | article complet — table de recette en cascade | 2026-09-01 |
| `nevermore_i_ravenswood_branch.html` | Nevermore I: Ravenswood Branch | collection, 14 objets | 2026-09-01 |
| `nevermore_ii_ravenswood_staff.html` | Nevermore II: Ravenswood Staff | collection, 14 objets | 2026-09-01 |
| `nevermore_iii_the_raven_staff.html` | Nevermore III: The Raven Staff | collection, 34 objets | 2026-09-01 |
| `nevermore_iv_the_raven_spirit.html` | Nevermore IV: The Raven Spirit | collection, 63 objets | 2026-09-01 |
| `chuka_and_champawat_i_hunters_journal.html` | Chuka and Champawat I: Hunter's Journal | collection, 20 objets | 2026-09-01 |
| `chuka_and_champawat_i_the_hunt.html` | Chuka and Champawat I: The Hunt | collection, 7 objets | 2026-09-01 |
| `chuka_and_champawat_ii_ambush.html` | Chuka and Champawat II: Ambush | collection, 16 objets | 2026-09-01 |
| `chuka_and_champawat_iii_tigris.html` | Chuka and Champawat III: Tigris | collection, 20 objets | 2026-09-01 |
| `chuka_and_champawat_iv_a_nontraditional_family.html` | Chuka and Champawat IV: A Nontraditional Family | collection, 9 objets | 2026-09-01 |
| `chuka_and_champawat.html` | Chuka and Champawat | article complet — table de recette en cascade | 2026-09-01 |
| `chuka_and_champawat_iii_naturalists_journal.html` | Chuka and Champawat III: Naturalist's Journal | collection, 16 objets | 2026-09-01 |
| `chuka_and_champawat_iv_baby_book.html` | Chuka and Champawat IV: Baby Book | collection, 15 objets | 2026-09-01 |
| `chuka_and_champawat_iv_secluded_tour.html` | Chuka and Champawat IV: Secluded Tour | collection, 10 objets | 2026-09-01 |
| `chuka_and_champawat_iv_tiger_training_guide.html` | Chuka and Champawat IV: Tiger Training Guide | collection, 14 objets | 2026-09-01 |
| `spirit_of_the_tiger_achievement.html` | Spirit of the Tiger (achievement) | succès Explorateur, 11 tanières — source du how de l'étape Mini Tiger Spirit | 2026-09-01 |
| `sunrise.html` | Sunrise | article complet — table de recette en cascade | 2026-09-01 |
| `sunrise_i_the_experimental_daysword.html` | Sunrise I: The Experimental Daysword | collection, 15 objets | 2026-09-01 |
| `sunrise_ii_the_perfected_daysword.html` | Sunrise II: The Perfected Daysword | collection, 16 objets | 2026-09-01 |
| `sunrise_iii_dawn.html` | Sunrise III: Dawn | collection, 35 objets | 2026-09-01 |
| `twilight.html` | Twilight | article complet — table de recette en cascade | 2026-09-01 |
| `twilight_i_the_experimental_nightsword.html` | Twilight I: The Experimental Nightsword | collection, 15 objets | 2026-09-01 |
| `twilight_ii_the_perfected_nightsword.html` | Twilight II: The Perfected Nightsword | collection, 16 objets | 2026-09-01 |
| `twilight_iii_dusk.html` | Twilight III: Dusk | collection, 30 objets | 2026-09-01 |
| `frenzy.html` | Frenzy | article complet — table de recette en cascade | 2026-09-01 |
| `frenzy_i_the_experimental_harpoon_gun.html` | Frenzy I: The Experimental Harpoon Gun | collection, 6 objets | 2026-09-01 |
| `frenzy_ii_the_perfected_harpoon_gun.html` | Frenzy II: The Perfected Harpoon Gun | collection, 7 objets | 2026-09-01 |
| `frenzy_iii_rage.html` | Frenzy III: Rage | collection, 18 objets | 2026-09-01 |
| `frostfang.html` | Frostfang | article complet — table de recette en cascade | 2026-09-01 |
| `frostfang_i_the_experimental_axe.html` | Frostfang I: The Experimental Axe | collection, 15 objets | 2026-09-01 |
| `frostfang_ii_the_perfected_axe.html` | Frostfang II: The Perfected Axe | collection, 12 objets | 2026-09-01 |
| `frostfang_iii_tooth_of_frostfang.html` | Frostfang III: Tooth of Frostfang | collection, 34 objets | 2026-09-01 |
| `howler.html` | Howler | article complet — table de recette en cascade | 2026-09-01 |
| `howler_i_the_experimental_warhorn.html` | Howler I: The Experimental Warhorn | collection, 22 objets | 2026-09-01 |
| `howler_ii_the_perfected_warhorn.html` | Howler II: The Perfected Warhorn | collection, 13 objets | 2026-09-01 |
| `howler_iii_howl.html` | Howler III: Howl | collection, 35 objets | 2026-09-01 |
| `incinerator.html` | Incinerator | article complet — table de recette en cascade | 2026-09-01 |
| `incinerator_i_the_experimental_dagger.html` | Incinerator I: The Experimental Dagger | collection, 18 objets | 2026-09-01 |
| `incinerator_ii_the_perfected_dagger.html` | Incinerator II: The Perfected Dagger | collection, 15 objets | 2026-09-01 |
| `incinerator_iii_spark.html` | Incinerator III: Spark | collection, 24 objets | 2026-09-01 |
| `kamohoalii_kotaki.html` | Kamohoali'i Kotaki | article complet — table de recette en cascade | 2026-09-01 |
| `kamohoalii_kotaki_i_the_experimental_spear.html` | Kamohoali'i Kotaki I: The Experimental Spear | collection, 6 objets | 2026-09-01 |
| `kamohoalii_kotaki_ii_the_perfected_spear.html` | Kamohoali'i Kotaki II: The Perfected Spear | collection, 7 objets | 2026-09-01 |
| `kamohoalii_kotaki_iii_carcharias.html` | Kamohoali'i Kotaki III: Carcharias | collection, 28 objets | 2026-09-01 |
| `kraitkin.html` | Kraitkin | article complet — table de recette en cascade | 2026-09-01 |
| `kraitkin_i_the_experimental_trident.html` | Kraitkin I: The Experimental Trident | collection, 7 objets | 2026-09-01 |
| `kraitkin_ii_the_perfected_trident.html` | Kraitkin II: The Perfected Trident | collection, 9 objets | 2026-09-01 |
| `kraitkin_iii_venom.html` | Kraitkin III: Venom | collection, 21 objets | 2026-09-01 |
| `kudzu.html` | Kudzu | article complet — table de recette en cascade | 2026-09-01 |
| `kudzu_i_the_experimental_longbow.html` | Kudzu I: The Experimental Longbow | collection, 13 objets | 2026-09-01 |
| `kudzu_ii_the_perfected_longbow.html` | Kudzu II: The Perfected Longbow | collection, 16 objets | 2026-09-01 |
| `kudzu_iii_leaf_of_kudzu.html` | Kudzu III: Leaf of Kudzu | collection, 29 objets | 2026-09-01 |
| `meteorlogicus.html` | Meteorlogicus | article complet — table de recette en cascade | 2026-09-01 |
| `meteorlogicus_i_the_experimental_scepter.html` | Meteorlogicus I: The Experimental Scepter | collection, 15 objets | 2026-09-01 |
| `meteorlogicus_ii_the_perfected_scepter.html` | Meteorlogicus II: The Perfected Scepter | collection, 11 objets | 2026-09-01 |
| `meteorlogicus_iii_storm.html` | Meteorlogicus III: Storm | collection, 29 objets | 2026-09-01 |
| `quip.html` | Quip | article complet — table de recette en cascade | 2026-09-01 |
| `quip_i_the_experimental_pistol.html` | Quip I: The Experimental Pistol | collection, 16 objets | 2026-09-01 |
| `quip_ii_the_perfected_pistol.html` | Quip II: The Perfected Pistol | collection, 13 objets | 2026-09-01 |
| `quip_iii_chaos_gun.html` | Quip III: Chaos Gun | collection, 35 objets | 2026-09-01 |
| `rodgort.html` | Rodgort | article complet — table de recette en cascade | 2026-09-01 |
| `rodgort_i_the_experimental_torch.html` | Rodgort I: The Experimental Torch | collection, 11 objets | 2026-09-01 |
| `rodgort_ii_the_perfected_torch.html` | Rodgort II: The Perfected Torch | collection, 12 objets | 2026-09-01 |
| `rodgort_iii_rodgorts_flame.html` | Rodgort III: Rodgort's Flame | collection, 31 objets | 2026-09-01 |
| `the_bifrost.html` | The Bifrost | article complet — table de recette en cascade | 2026-09-01 |
| `the_bifrost_i_the_experimental_staff.html` | The Bifrost I: The Experimental Staff | collection, 16 objets | 2026-09-01 |
| `the_bifrost_ii_the_perfected_staff.html` | The Bifrost II: The Perfected Staff | collection, 14 objets | 2026-09-01 |
| `the_bifrost_iii_the_legend.html` | The Bifrost III: The Legend | collection, 32 objets | 2026-09-01 |
| `the_dreamer.html` | The Dreamer | article complet — table de recette en cascade | 2026-09-01 |
| `the_dreamer_i_the_experimental_short_bow.html` | The Dreamer I: The Experimental Short Bow | collection, 14 objets | 2026-09-01 |
| `the_dreamer_ii_the_perfected_short_bow.html` | The Dreamer II: The Perfected Short Bow | collection, 16 objets | 2026-09-01 |
| `the_dreamer_iii_the_lover.html` | The Dreamer III: The Lover | collection, 30 objets | 2026-09-01 |
| `the_flameseeker_prophecies.html` | The Flameseeker Prophecies | article complet — table de recette en cascade | 2026-09-01 |
| `the_flameseeker_prophecies_i_the_experimental_shield.html` | The Flameseeker Prophecies I: The Experimental Shield | collection, 14 objets | 2026-09-01 |
| `the_flameseeker_prophecies_ii_the_perfected_shield.html` | The Flameseeker Prophecies II: The Perfected Shield | collection, 13 objets | 2026-09-01 |
| `the_flameseeker_prophecies_iii_the_chosen.html` | The Flameseeker Prophecies III: The Chosen | collection, 32 objets | 2026-09-01 |
| `the_juggernaut.html` | The Juggernaut | article complet — table de recette en cascade | 2026-09-01 |
| `the_juggernaut_i_the_experimental_hammer.html` | The Juggernaut I: The Experimental Hammer | collection, 32 objets | 2026-09-01 |
| `the_juggernaut_ii_the_perfected_hammer.html` | The Juggernaut II: The Perfected Hammer | collection, 16 objets | 2026-09-01 |
| `the_juggernaut_iii_the_colossus.html` | The Juggernaut III: The Colossus | collection, 32 objets | 2026-09-01 |
| `the_minstrel.html` | The Minstrel | article complet — table de recette en cascade | 2026-09-01 |
| `the_minstrel_i_the_experimental_focus.html` | The Minstrel I: The Experimental Focus | collection, 15 objets | 2026-09-01 |
| `the_minstrel_ii_the_perfected_focus.html` | The Minstrel II: The Perfected Focus | collection, 12 objets | 2026-09-01 |
| `the_minstrel_iii_the_bard.html` | The Minstrel III: The Bard | collection, 33 objets | 2026-09-01 |
| `the_moot.html` | The Moot | article complet — table de recette en cascade | 2026-09-01 |
| `the_moot_i_the_experimental_mace.html` | The Moot I: The Experimental Mace | collection, 14 objets | 2026-09-01 |
| `the_moot_ii_the_perfected_mace.html` | The Moot II: The Perfected Mace | collection, 14 objets | 2026-09-01 |
| `the_moot_iii_the_energizer.html` | The Moot III: The Energizer | collection, 35 objets | 2026-09-01 |
| `the_predator.html` | The Predator | article complet — table de recette en cascade | 2026-09-01 |
| `the_predator_i_the_experimental_rifle.html` | The Predator I: The Experimental Rifle | collection, 17 objets | 2026-09-01 |
| `the_predator_ii_the_perfected_rifle.html` | The Predator II: The Perfected Rifle | collection, 14 objets | 2026-09-01 |
| `the_predator_iii_the_hunter.html` | The Predator III: The Hunter | collection, 24 objets | 2026-09-01 |
| `legendary_weapon_bolt.html` | Legendary Weapon: Bolt | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_frenzy.html` | Legendary Weapon: Frenzy | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_frostfang.html` | Legendary Weapon: Frostfang | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_howler.html` | Legendary Weapon: Howler | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_incinerator.html` | Legendary Weapon: Incinerator | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_kamohoalii_kotaki.html` | Legendary Weapon: Kamohoali'i Kotaki | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_kraitkin.html` | Legendary Weapon: Kraitkin | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_kudzu.html` | Legendary Weapon: Kudzu | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_meteorlogicus.html` | Legendary Weapon: Meteorlogicus | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_quip.html` | Legendary Weapon: Quip | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_rodgort.html` | Legendary Weapon: Rodgort | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_sunrise.html` | Legendary Weapon: Sunrise | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_the_bifrost.html` | Legendary Weapon: The Bifrost | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_the_dreamer.html` | Legendary Weapon: The Dreamer | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_the_flameseeker_prophecies.html` | Legendary Weapon: The Flameseeker Prophecies | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_the_juggernaut.html` | Legendary Weapon: The Juggernaut | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_the_minstrel.html` | Legendary Weapon: The Minstrel | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_the_moot.html` | Legendary Weapon: The Moot | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_the_predator.html` | Legendary Weapon: The Predator | collection, 16 objets | 2026-09-01 |
| `legendary_weapon_twilight.html` | Legendary Weapon: Twilight | collection, 16 objets | 2026-09-01 |
| `aurenes_argument.html` | Aurene's Argument | article — Pistol, recette et précurseur Dragon's Argument | 2026-09-01 |
| `aurenes_bite.html` | Aurene's Bite | article — Greatsword, recette et précurseur Dragon's Bite | 2026-09-01 |
| `aurenes_breath.html` | Aurene's Breath | article — Torch, recette et précurseur Dragon's Breath | 2026-09-01 |
| `aurenes_claw.html` | Aurene's Claw | article — Dagger, recette et précurseur Dragon's Claw | 2026-09-01 |
| `aurenes_fang.html` | Aurene's Fang | article — Sword, recette et précurseur Dragon's Fang | 2026-09-01 |
| `aurenes_flight.html` | Aurene's Flight | article — Longbow, recette et précurseur Dragon's Flight | 2026-09-01 |
| `aurenes_gaze.html` | Aurene's Gaze | article — Focus, recette et précurseur Dragon's Gaze | 2026-09-01 |
| `aurenes_insight.html` | Aurene's Insight | article — Staff, recette et précurseur Dragon's Insight | 2026-09-01 |
| `aurenes_persuasion.html` | Aurene's Persuasion | article — Rifle, recette et précurseur Dragon's Persuasion | 2026-09-01 |
| `aurenes_rending.html` | Aurene's Rending | article — Axe, recette et précurseur Dragon's Rending | 2026-09-01 |
| `aurenes_scale.html` | Aurene's Scale | article — Shield, recette et précurseur Dragon's Scale | 2026-09-01 |
| `aurenes_tail.html` | Aurene's Tail | article — Mace, recette et précurseur Dragon's Tail | 2026-09-01 |
| `aurenes_voice.html` | Aurene's Voice | article — Warhorn, recette et précurseur Dragon's Voice | 2026-09-01 |
| `aurenes_weight.html` | Aurene's Weight | article — Hammer, recette et précurseur Dragon's Weight | 2026-09-01 |
| `aurenes_wing.html` | Aurene's Wing | article — Short bow, recette et précurseur Dragon's Wing | 2026-09-01 |
| `aurenes_wisdom.html` | Aurene's Wisdom | article — Scepter, recette et précurseur Dragon's Wisdom | 2026-09-01 |
| `claw_of_the_khan_ur.html` | Claw of the Khan-Ur | article complet — table de recette en cascade | 2026-09-01 |
| `eureka.html` | Eureka | article complet — table de recette en cascade | 2026-09-01 |
| `exordium.html` | Exordium | article complet — table de recette en cascade | 2026-09-01 |
| `flames_of_war.html` | Flames of War | article complet — table de recette en cascade | 2026-09-01 |
| `pharus.html` | Pharus | article complet — table de recette en cascade | 2026-09-01 |
| `sharur.html` | Sharur | article complet — table de recette en cascade | 2026-09-01 |
| `shooshadoo.html` | Shooshadoo | article complet — table de recette en cascade | 2026-09-01 |
| `the_binding_of_ipos.html` | The Binding of Ipos | article complet — table de recette en cascade | 2026-09-01 |
| `the_hms_divinity.html` | The HMS Divinity | article complet — table de recette en cascade | 2026-09-01 |
| `the_shining_blade.html` | The Shining Blade | article complet — table de recette en cascade | 2026-09-01 |
| `verdarach.html` | Verdarach | article complet — table de recette en cascade | 2026-09-01 |
| `xiuquatl.html` | Xiuquatl | article complet — table de recette en cascade | 2026-09-01 |
| `a_bug_in_the_system_achievements.html` | A Bug in the System (achievements) | méta de maîtrise — 48 succès éligibles, seuil 35 | 2026-09-08 |
| `a_henge_away_from_home.html` | A Henge Away from Home | collection, 32 objets | 2026-09-05 |
| `a_star_to_guide_us_achievements.html` | A Star to Guide Us (achievements) | méta de maîtrise — 55 éligibles, seuil 38 | 2026-09-08 |
| `acquiring_agaleus.html` | Acquiring Agaleus | collection, 24 objets | 2026-09-05 |
| `ad_infinitum_i_finite_result.html` | Ad Infinitum I: Finite Result | collection, 11 objets | 2026-09-05 |
| `ad_infinitum_ii_upper_bound.html` | Ad Infinitum II: Upper Bound | collection, 11 objets | 2026-09-05 |
| `ad_infinitum_iii_unbound.html` | Ad Infinitum III: Unbound | collection, 11 objets | 2026-09-05 |
| `all_or_nothing_achievements.html` | All or Nothing (achievements) | méta de maîtrise — 40 éligibles, seuil 30 | 2026-09-08 |
| `astral_purification.html` | Astral Purification | collection, 15 objets | 2026-09-05 |
| `aurora_awakening.html` | Aurora: Awakening | collection, 7 objets — créée, elle était vide | 2026-09-05 |
| `aurora_ii_empowering.html` | Aurora II: Empowering | collection, 21 objets | 2026-09-05 |
| `awakening_the_druid_stone.html` | Awakening the Druid Stone | collection, 14 objets | 2026-09-05 |
| `bava_nisos_achievements.html` | Bava Nisos (achievements) | méta de maîtrise — 15 éligibles, seuil 10 | 2026-09-08 |
| `brandstone_research.html` | Brandstone Research | collection, 7 objets | 2026-09-05 |
| `coalescence_i_unbridled.html` | Coalescence I: Unbridled | collection, 10 objets | 2026-09-05 |
| `coalescence_ii_the_gift.html` | Coalescence II: The Gift | collection, 18 objets | 2026-09-05 |
| `coalescence_iii_culmination.html` | Coalescence III: Culmination | collection, 8 objets | 2026-09-05 |
| `envoy_armor_i_experimental_armor.html` | Envoy Armor I: Experimental Armor | collection, 18 objets | 2026-09-05 |
| `envoy_armor_ii_refined_armor.html` | Envoy Armor II: Refined Armor | collection, 14 objets | 2026-09-05 |
| `forge_guards_armor_collection.html` | Forge Guard's Armor Collection | article complet | 2026-09-05 |
| `glimmering_resin_weapon_collector.html` | Glimmering Resin Weapon Collector | collection, 17 objets — table sans colonne Notes | 2026-09-05 |
| `incursive_investigation.html` | Incursive Investigation | méta — recoupement de meta_eligible, 5 objectifs | 2026-09-08 |
| `journeyman_of_the_forge.html` | Journeyman of the Forge | collection, 16 objets | 2026-09-05 |
| `legendary_armor_achievements.html` | Legendary Armor (achievements) | page de catégorie — contexte, non parsée | 2026-09-08 |
| `legendary_backpack_ad_infinitum.html` | Legendary Backpack: Ad Infinitum | collection, 13 objets | 2026-09-05 |
| `legendary_relics_components.html` | Legendary Relics: Components | collection, 20 objets — 20 renvois component | 2026-09-05 |
| `legendary_weapons_achievements.html` | Legendary Weapons (achievements) | page de catégorie — contexte, non parsée | 2026-09-08 |
| `living_world_return.html` | Living World Return | page de contexte — 24 méta Return, contenu retiré du jeu | 2026-09-08 |
| `long_live_the_lich_achievements.html` | Long Live the Lich (achievements) | méta — recoupement de meta_eligible, 48 objectifs | 2026-09-08 |
| `master_diver.html` | Master Diver | collection, 10 objets | 2026-09-05 |
| `mistburned_barrens_achievements.html` | Mistburned Barrens (achievements) | méta — recoupement de meta_eligible, 23 objectifs | 2026-09-08 |
| `mists_research.html` | Mists Research | collection, 8 objets | 2026-09-05 |
| `mists_research_strife_unending.html` | Mists Research: Strife Unending | collection, 11 objets | 2026-09-05 |
| `radiance_of_the_sun_god.html` | Radiance of the Sun God | collection, 20 objets | 2026-09-05 |
| `shipwreck_strand_achievements.html` | Shipwreck Strand (achievements) | méta — recoupement de meta_eligible, 53 objectifs | 2026-09-08 |
| `sprouting_the_druid_stone.html` | Sprouting the Druid Stone | collection, 21 objets | 2026-09-05 |
| `starlit_weald_achievements.html` | Starlit Weald (achievements) | méta — 55 au wiki contre 54 à l'API, divergence confirmée | 2026-09-08 |
| `the_convergence_of_sorrow_i_elegy.html` | The Convergence of Sorrow I: Elegy | collection, 20 objets | 2026-09-05 |
| `the_druid_stone.html` | The Druid Stone | collection, 7 objets | 2026-09-05 |
| `unknown_nightmares_experiments_in_the_shadows.html` | Unknown Nightmares: Experiments in the Shadows | collection, 10 objets | 2026-09-05 |
| `unknown_nightmares_gift_of_shadows.html` | Unknown Nightmares: Gift of Shadows | collection, 7 objets | 2026-09-05 |
| `unknown_nightmares_gift_of_the_feast.html` | Unknown Nightmares: Gift of the Feast | collection, 18 objets | 2026-09-05 |
| `unknown_nightmares_gift_of_the_mistburned_isles.html` | Unknown Nightmares: Gift of the Mistburned Isles | collection, 13 objets | 2026-09-05 |
| `unknown_nightmares_orrax_contained.html` | Unknown Nightmares: Orrax Contained | collection, 5 objets | 2026-09-05 |
| `vision_i_awakening.html` | Vision I: Awakening | méta sur 6 sous-collections — pas de tableau d'objets | 2026-09-05 |
| `vision_ii_farsight.html` | Vision II: Farsight | 24 sanctuaires de maîtrise, seuil 20 — pool à modéliser | 2026-09-05 |
| `visions_of_dragonfall.html` | Visions of Dragonfall | collection, 7 objets | 2026-09-05 |
| `visions_of_istan.html` | Visions of Istan | collection, 7 objets | 2026-09-05 |
| `visions_of_jahai.html` | Visions of Jahai | collection, 7 objets | 2026-09-05 |
| `visions_of_kourna.html` | Visions of Kourna | collection, 7 objets | 2026-09-05 |
| `visions_of_sandswept_isles.html` | Visions of Sandswept Isles | collection, 7 objets | 2026-09-05 |
| `visions_of_thunderhead_peaks.html` | Visions of Thunderhead Peaks | collection, 7 objets | 2026-09-05 |
| `war_eternal_achievements.html` | War Eternal (achievements) | méta — recoupement de meta_eligible, 18 objectifs | 2026-09-08 |
| `year_of_the_ascension_part_i.html` | Year of the Ascension Part I | méta PvP — Path of the Ascension I, 11 sur 11 | 2026-09-08 |
| `year_of_the_ascension_part_ii.html` | Year of the Ascension Part II | méta PvP — Path of the Ascension II, 11 sur 12 | 2026-09-08 |
| `year_of_the_ascension_part_iii.html` | Year of the Ascension Part III | méta PvP — Path of the Ascension III, 11 sur 12 | 2026-09-08 |
| `year_of_the_ascension_part_iv.html` | Year of the Ascension Part IV | méta PvP — Path of the Ascension IV, 11 sur 12 | 2026-09-08 |
| `bone.html` | Bone | article complet — T3 | 2026-08-27 |
| `claw.html` | Claw | article complet — T3 | 2026-08-27 |
| `fang.html` | Fang | article complet — T3 | 2026-08-27 |
| `scale.html` | Scale | article complet — T3 | 2026-08-27 |
| `totem.html` | Totem | article complet — T3 | 2026-08-27 |
| `pile_of_radiant_dust.html` | Pile of Radiant Dust | article complet — T3 | 2026-08-27 |
| `heavy_bone.html` | Heavy Bone | article complet — T4 | 2026-08-27 |
| `sharp_claw.html` | Sharp Claw | article complet — T4 | 2026-08-27 |
| `sharp_fang.html` | Sharp Fang | article complet — T4 | 2026-08-27 |
| `smooth_scale.html` | Smooth Scale | article complet — T4 | 2026-08-27 |
| `engraved_totem.html` | Engraved Totem | article complet — T4 | 2026-08-27 |
| `full_venom_sac.html` | Full Venom Sac | article complet — T4 | 2026-08-27 |
| `pile_of_luminous_dust.html` | Pile of Luminous Dust | article complet — T4 | 2026-08-27 |
| `large_bone.html` | Large Bone | article complet — T5 | 2026-08-27 |
| `large_claw.html` | Large Claw | article complet — T5 | 2026-08-27 |
| `large_fang.html` | Large Fang | article complet — T5 | 2026-08-27 |
| `large_scale.html` | Large Scale | article complet — T5 | 2026-08-27 |
| `intricate_totem.html` | Intricate Totem | article complet — T5 | 2026-08-27 |
| `potent_venom_sac.html` | Potent Venom Sac | article complet — T5 | 2026-08-27 |
| `pile_of_incandescent_dust.html` | Pile of Incandescent Dust | article complet — T5 | 2026-08-27 |
| `large_bone__dropped_by_p2.html` | Large Bone | suite « Dropped by », 11 NPC | 2026-08-27 |
| `large_claw__dropped_by_p2.html` | Large Claw | suite « Dropped by », 25 NPC | 2026-08-27 |
| `pile_of_incandescent_dust__dropped_by_p2.html` | Pile of Incandescent Dust | suite « Dropped by », 80 NPC | 2026-08-27 |
| `potent_venom_sac__dropped_by_p2.html` | Potent Venom Sac | suite « Dropped by », 11 NPC | 2026-08-27 |
| `venom_sac.html` | Venom Sac | article complet — T3 | 2026-08-27 |
| `vial_of_blood.html` | Vial of Blood | article complet — T3 | 2026-08-27 |
| `vial_of_thick_blood.html` | Vial of Thick Blood | article complet — T4 | 2026-08-27 |
| `vial_of_potent_blood.html` | Vial of Potent Blood | article complet — T5 | 2026-08-27 |
| `ancient_sapling.html` | Ancient Sapling | article complet | 2026-09-03 |
| `ancient_spiderknot_tree.html` | Ancient Spiderknot Tree | article complet | 2026-09-03 |
| `ancient_wood_log.html` | Ancient Wood Log | article complet | 2026-09-03 |
| `aspen_sapling.html` | Aspen Sapling | article complet | 2026-09-03 |
| `banyan_sapling.html` | Banyan Sapling | article complet | 2026-09-03 |
| `baoba_sapling.html` | Baoba Sapling | article complet | 2026-09-03 |
| `copper_ore_node.html` | Copper Ore (node) | article complet | 2026-09-03 |
| `copper_ore.html` | Copper Ore | article complet | 2026-09-03 |
| `crafting_material.html` | Crafting material | référence générale matériaux | 2026-09-03 |
| `cypress_sapling.html` | Cypress Sapling | article complet | 2026-09-03 |
| `ekku_sapling.html` | Ekku Sapling | article complet | 2026-09-03 |
| `elder_wood_log.html` | Elder Wood Log | article complet | 2026-09-03 |
| `fir_sapling.html` | Fir Sapling | article complet | 2026-09-03 |
| `gathering.html` | Gathering | référence générale récolte | 2026-09-03 |
| `gold_ore_node.html` | Gold Ore (node) | article complet | 2026-09-03 |
| `gold_ore.html` | Gold Ore | article complet | 2026-09-03 |
| `green_wood_log.html` | Green Wood Log | article complet | 2026-09-03 |
| `gummo_sapling.html` | Gummo Sapling | article complet | 2026-09-03 |
| `hard_wood_log.html` | Hard Wood Log | article complet | 2026-09-03 |
| `inglewood_sapling.html` | Inglewood Sapling | article complet | 2026-09-03 |
| `iron_ore_node.html` | Iron Ore (node) | article complet | 2026-09-03 |
| `iron_ore.html` | Iron Ore | article complet | 2026-09-03 |
| `kertch_sapling.html` | Kertch Sapling | article complet | 2026-09-03 |
| `mebahya_sapling.html` | Mebahya Sapling | article complet | 2026-09-03 |
| `metal.html` | Metal | référence — table complète paliers/lingots | 2026-09-03 |
| `mimosa_sapling.html` | Mimosa Sapling | article complet | 2026-09-03 |
| `mithril_ore_node.html` | Mithril Ore (node) | article complet | 2026-09-03 |
| `mithril_ore.html` | Mithril Ore | article complet | 2026-09-03 |
| `node_farm.html` | Node farm | référence — clusters saplings/ore, non exploité | 2026-09-03 |
| `ore.html` | Ore | référence — table complète paliers/pics requis | 2026-09-03 |
| `orichalcum_ore_node.html` | Orichalcum Ore (node) | article complet | 2026-09-03 |
| `orichalcum_ore.html` | Orichalcum Ore | article complet | 2026-09-03 |
| `orrian_sapling.html` | Orrian Sapling | article complet | 2026-09-03 |
| `palm_sapling.html` | Palm Sapling | article complet | 2026-09-03 |
| `petrified_echovald_sapling.html` | Petrified Echovald Sapling | article complet | 2026-09-03 |
| `piece_of_unidentified_gear.html` | Piece of Unidentified Gear | article complet — Unidentified Gear (Masterwork) | 2026-09-03 |
| `piece_of_common_unidentified_gear.html` | Piece of Common Unidentified Gear | article complet — Unidentified Gear (Fine) | 2026-09-03 |
| `piece_of_rare_unidentified_gear.html` | Piece of Rare Unidentified Gear | article complet — Unidentified Gear (Rare), rewarded_by world bosses | 2026-09-03 |
| `pine_sapling.html` | Pine Sapling | article complet | 2026-09-03 |
| `platinum_ore_node.html` | Platinum Ore (node) | article complet | 2026-09-03 |
| `platinum_ore.html` | Platinum Ore | article complet | 2026-09-03 |
| `red_oak_sapling.html` | Red Oak Sapling | article complet | 2026-09-03 |
| `rich_copper_vein.html` | Rich Copper Vein | article complet | 2026-09-03 |
| `rich_gold_vein.html` | Rich Gold Vein | article complet | 2026-09-03 |
| `rich_iron_vein.html` | Rich Iron Vein | article complet | 2026-09-03 |
| `rich_mithril_vein.html` | Rich Mithril Vein | article complet | 2026-09-03 |
| `rich_orichalcum_vein.html` | Rich Orichalcum Vein | article complet | 2026-09-03 |
| `rich_platinum_vein.html` | Rich Platinum Vein | article complet | 2026-09-03 |
| `rich_silver_vein.html` | Rich Silver Vein | article complet | 2026-09-03 |
| `seasoned_wood_log.html` | Seasoned Wood Log | article complet | 2026-09-03 |
| `silk_scrap.html` | Silk Scrap | article complet — piste soie/farming_reference | 2026-09-03 |
| `silver_ore_node.html` | Silver Ore (node) | article complet | 2026-09-03 |
| `silver_ore.html` | Silver Ore | article complet | 2026-09-03 |
| `snow_cherry_sapling.html` | Snow Cherry Sapling | article complet | 2026-09-03 |
| `soft_wood_log.html` | Soft Wood Log | article complet | 2026-09-03 |
| `somnorite_ore.html` | Somnorite Ore | article complet | 2026-09-03 |
| `spiderknot_tree.html` | Spiderknot Tree | article complet | 2026-09-03 |
| `thick_leather_section.html` | Thick Leather Section | article complet — piste cuir/farming_reference | 2026-09-03 |
| `tukawa_sapling.html` | Tukawa Sapling | article complet | 2026-09-03 |
| `unidentified_gear.html` | Unidentified Gear | article complet — page mère, 3 raretés | 2026-09-03 |
| `vesperite_ore.html` | Vesperite Ore | article complet | 2026-09-03 |
| `wood.html` | Wood | référence — table complète paliers/planches | 2026-09-03 |
| `amalgamated_rift_essence.html` | Amalgamated Rift Essence | article complet | 2026-09-05 |
| `ancient_wood_plank.html` | Ancient Wood Plank | article complet | 2026-09-05 |
| `blessing_of_the_jade_empress.html` | Blessing of the Jade Empress | article complet | 2026-09-05 |
| `bolt_of_gossamer.html` | Bolt of Gossamer | article complet | 2026-09-05 |
| `box_o_fun.html` | Box o' Fun | article complet | 2026-09-05 |
| `certificate_of_heroics.html` | Certificate of Heroics | article complet | 2026-09-05 |
| `chrysocola_orb.html` | Chrysocola Orb | article complet | 2026-09-05 |
| `chunk_of_ancient_ambergris.html` | Chunk of Ancient Ambergris | article complet | 2026-09-05 |
| `chunk_of_pure_jade.html` | Chunk of Pure Jade | article complet | 2026-09-05 |
| `crystalline_ingot.html` | Crystalline Ingot | article complet | 2026-09-05 |
| `cured_hardened_leather_square.html` | Cured Hardened Leather Square | article complet | 2026-09-05 |
| `darksteel_ingot.html` | Darksteel Ingot | article complet | 2026-09-05 |
| `draconic_tribute.html` | Draconic Tribute | article complet | 2026-09-05 |
| `elder_wood_plank.html` | Elder Wood Plank | article complet | 2026-09-05 |
| `essence_of_animosity.html` | Essence of Animosity | article complet | 2026-09-05 |
| `fulgurite.html` | Fulgurite | article complet | 2026-09-05 |
| `ghost_pepper.html` | Ghost Pepper | article complet | 2026-09-05 |
| `gift_of_arah.html` | Gift of Arah | article complet | 2026-09-05 |
| `gift_of_astralaria.html` | Gift of Astralaria | article complet | 2026-09-05 |
| `gift_of_balthazar.html` | Gift of Balthazar | article complet | 2026-09-05 |
| `gift_of_castoran_mastery.html` | Gift of Castoran Mastery | article complet | 2026-09-05 |
| `gift_of_chuka_and_champawat.html` | Gift of Chuka and Champawat | article complet | 2026-09-05 |
| `gift_of_conquering.html` | Gift of Conquering | article complet | 2026-09-05 |
| `gift_of_desert_mastery.html` | Gift of Desert Mastery | article complet | 2026-09-05 |
| `gift_of_divinity.html` | Gift of Divinity | article complet | 2026-09-05 |
| `gift_of_energy.html` | Gift of Energy | article complet | 2026-09-05 |
| `gift_of_eureka.html` | Gift of Eureka | article complet | 2026-09-05 |
| `gift_of_exordium.html` | Gift of Exordium | article complet | 2026-09-05 |
| `gift_of_expertise.html` | Gift of Expertise | article complet | 2026-09-05 |
| `gift_of_fortune.html` | Gift of Fortune | article complet | 2026-09-05 |
| `gift_of_gatherer_of_the_hunt.html` | Gift of Gatherer of the Hunt | article complet | 2026-09-05 |
| `gift_of_hope.html` | Gift of HOPE | article complet | 2026-09-05 |
| `gift_of_infused_gems.html` | Gift of Infused Gems | article complet | 2026-09-05 |
| `gift_of_insights.html` | Gift of Insights | article complet | 2026-09-05 |
| `gift_of_jade_mastery.html` | Gift of Jade Mastery | article complet | 2026-09-05 |
| `gift_of_janthir_wilds.html` | Gift of Janthir Wilds | article complet | 2026-09-05 |
| `gift_of_magical_prosperity.html` | Gift of Magical Prosperity | article complet | 2026-09-08 |
| `gift_of_maguuma_mastery.html` | Gift of Maguuma Mastery | article complet | 2026-09-05 |
| `gift_of_mastery.html` | Gift of Mastery | article complet | 2026-09-05 |
| `gift_of_mighty_prosperity.html` | Gift of Mighty Prosperity | article complet | 2026-09-08 |
| `gift_of_nevermore.html` | Gift of Nevermore | article complet | 2026-09-05 |
| `gift_of_patience.html` | Gift of Patience | article complet | 2026-09-05 |
| `gift_of_pharus.html` | Gift of Pharus | article complet | 2026-09-05 |
| `gift_of_prescience.html` | Gift of Prescience | article complet | 2026-09-05 |
| `gift_of_research.html` | Gift of Research | article complet | 2026-09-05 |
| `gift_of_sentience.html` | Gift of Sentience | article complet | 2026-09-05 |
| `gift_of_shooshadoo.html` | Gift of Shooshadoo | article complet | 2026-09-05 |
| `gift_of_the_blade.html` | Gift of the Blade | article complet | 2026-09-05 |
| `gift_of_the_champion.html` | Gift of the Champion | article complet | 2026-09-05 |
| `gift_of_the_dragon_empire.html` | Gift of the Dragon Empire | article complet | 2026-09-05 |
| `gift_of_the_elders.html` | Gift of the Elders | article complet | 2026-09-05 |
| `gift_of_the_exalted.html` | Gift of the Exalted | article complet | 2026-09-05 |
| `gift_of_the_feast.html` | Gift of the Feast | article complet | 2026-09-05 |
| `gift_of_the_four_legions.html` | Gift of the Four Legions | article complet | 2026-09-05 |
| `gift_of_the_itzel.html` | Gift of the Itzel | article complet | 2026-09-05 |
| `gift_of_the_mistburned_isles.html` | Gift of the Mistburned Isles | article complet | 2026-09-05 |
| `gift_of_the_mists.html` | Gift of the Mists | article complet | 2026-09-05 |
| `gift_of_the_nuhoch.html` | Gift of the Nuhoch | article complet | 2026-09-05 |
| `gift_of_the_rider.html` | Gift of the Rider | article complet | 2026-09-05 |
| `gift_of_the_world.html` | Gift of the World | article complet | 2026-09-05 |
| `gift_of_uncovered_grounds.html` | Gift of Uncovered Grounds | article complet | 2026-09-05 |
| `gift_of_verdarach.html` | Gift of Verdarach | article complet | 2026-09-05 |
| `gift_of_war_dedication.html` | Gift of War Dedication | article complet | 2026-09-05 |
| `gift_of_xiuquatl.html` | Gift of Xiuquatl | article complet | 2026-09-05 |
| `hard_wood_plank.html` | Hard Wood Plank | article complet | 2026-09-05 |
| `hardened_leather_section.html` | Hardened Leather Section | article complet | 2026-09-05 |
| `mist_band_infused.html` | Mist Band (Infused) | article complet | 2026-09-05 |
| `mist_enhanced_mithril.html` | Mist-Enhanced Mithril | article complet | 2026-09-05 |
| `mist_pearl.html` | Mist Pearl | article complet | 2026-09-05 |
| `mithril_ingot.html` | Mithril Ingot | article complet | 2026-09-05 |
| `mystic_curio.html` | Mystic Curio | article complet | 2026-09-05 |
| `mystic_tribute.html` | Mystic Tribute | article complet | 2026-09-05 |
| `omnomberry.html` | Omnomberry | article complet | 2026-09-05 |
| `opal_orb.html` | Opal Orb | article complet | 2026-09-05 |
| `orichalcum_ingot.html` | Orichalcum Ingot | article complet | 2026-09-05 |
| `platinum_ingot.html` | Platinum Ingot | article complet | 2026-09-05 |
| `seasoned_wood_plank.html` | Seasoned Wood Plank | article complet | 2026-09-05 |
| `silver_doubloon.html` | Silver Doubloon | article complet | 2026-09-05 |
| `spark_of_sentience.html` | Spark of Sentience | article complet moins « Available prefixes » | 2026-09-18 |
| `steel_ingot.html` | Steel Ingot | article complet | 2026-09-05 |
| `war_commendation.html` | War Commendation | article complet | 2026-09-05 |
| `warcry.html` | Warcry | article complet | 2026-09-05 |
| `wings_of_ascension.html` | Wings of Ascension | article complet | 2026-09-05 |
| `klobjarne_geirr.html` | Klobjarne Geirr | article complet | 2026-09-05 |
| `transcendence.html` | Transcendence | article complet | 2026-09-05 |
| `ad_infinitum.html` | Ad Infinitum | article complet | 2026-09-06 |
| `aetheric_anchor.html` | Aetheric Anchor | article complet | 2026-09-06 |
| `ardent_glorious_armor.html` | Ardent Glorious armor | article complet | 2026-09-08 |
| `aurora.html` | Aurora | article complet | 2026-09-06 |
| `coalescence.html` | Coalescence | article complet | 2026-09-06 |
| `conflux.html` | Conflux | article complet | 2026-09-06 |
| `eikasia_mists_grasper.html` | Eikasia, Mists-Grasper | article complet | 2026-09-06 |
| `endless_summer.html` | Endless Summer | article complet | 2026-09-06 |
| `obsidian_armor.html` | Obsidian armor | article complet | 2026-09-08 |
| `orrax_manifested.html` | Orrax Manifested | article complet | 2026-09-08 |
| `perfected_envoy_armor.html` | Perfected Envoy armor | article complet | 2026-09-06 |
| `selachimorpha.html` | Selachimorpha | article complet | 2026-09-06 |
| `stella_radians.html` | Stella Radians | article complet | 2026-09-06 |
| `strife_unending.html` | Strife Unending | article complet | 2026-09-06 |
| `the_ascension.html` | The Ascension | article complet | 2026-09-06 |
| `vision.html` | Vision | article complet | 2026-09-06 |
| `warbringer.html` | Warbringer | article complet | 2026-09-06 |
| `aether_rich_sap.html` | Aether-Rich Sap | article complet | 2026-09-07 |
| `airship_part.html` | Airship Part | article complet | 2026-09-07 |
| `amalgamated_gemstone.html` | Amalgamated Gemstone | article complet | 2026-09-07 |
| `antiquated_ducat.html` | Antiquated Ducat | article complet | 2026-09-07 |
| `ars_goetia.html` | Ars Goetia | article complet | 2026-09-07 |
| `banner_of_the_commander.html` | Banner of the Commander | article complet | 2026-09-07 |
| `banner_pennon.html` | Banner Pennon | article complet | 2026-09-07 |
| `bloodstone_shard.html` | Bloodstone Shard | article complet | 2026-09-08 |
| `case_of_captured_lightning.html` | Case of Captured Lightning | article complet | 2026-09-07 |
| `certificate_of_support.html` | Certificate of Support | article complet | 2026-09-07 |
| `clot_of_congealed_screams.html` | Clot of Congealed Screams | article complet | 2026-09-07 |
| `concentrated_chromatic_sap.html` | Concentrated Chromatic Sap | article complet | 2026-09-07 |
| `deldrimor_steel_ingot.html` | Deldrimor Steel Ingot | article complet | 2026-09-07 |
| `deldrimor_steel_spear_head.html` | Deldrimor Steel Spear Head | article complet | 2026-09-07 |
| `discounted_shard_of_janthir_syntri.html` | Discounted Shard of Janthir Syntri | article complet | 2026-09-07 |
| `discounted_shard_of_lowland_shore.html` | Discounted Shard of Lowland Shore | article complet | 2026-09-07 |
| `discounted_shard_of_mistburned_barrens.html` | Discounted Shard of Mistburned Barrens | article complet | 2026-09-07 |
| `diviners_orichalcum_imbued_inscription.html` | Diviner's Orichalcum-Imbued Inscription | article complet | 2026-09-07 |
| `dragonsblood_weapons.html` | Dragonsblood weapons | article complet | 2026-09-08 |
| `eel_statue.html` | Eel Statue | article complet | 2026-09-07 |
| `emblem_of_the_avenger.html` | Emblem of the Avenger | article complet | 2026-09-07 |
| `emblem_of_the_conqueror.html` | Emblem of the Conqueror | article complet | 2026-09-07 |
| `emerald_orb.html` | Emerald Orb | article complet | 2026-09-07 |
| `exquisite_serpentite_jewel.html` | Exquisite Serpentite Jewel | article complet | 2026-09-07 |
| `fractal_capacitor.html` | Fractal Capacitor | article complet | 2026-09-08 |
| `fractalline_dust.html` | Fractalline Dust | article complet | 2026-09-07 |
| `fractalline_spark.html` | Fractalline Spark | article complet | 2026-09-08 |
| `gift_of_adventure.html` | Gift of Adventure | article complet | 2026-09-07 |
| `gift_of_arid_mastery.html` | Gift of Arid Mastery | article complet | 2026-09-07 |
| `gift_of_blood.html` | Gift of Blood | article complet | 2026-09-07 |
| `gift_of_bloodstone_magic.html` | Gift of Bloodstone Magic | article complet | 2026-09-07 |
| `gift_of_bolt.html` | Gift of Bolt | article complet | 2026-09-07 |
| `gift_of_bones.html` | Gift of Bones | article complet | 2026-09-07 |
| `gift_of_claws.html` | Gift of Claws | article complet | 2026-09-07 |
| `gift_of_color.html` | Gift of Color | article complet | 2026-09-07 |
| `gift_of_compassion.html` | Gift of Compassion | article complet | 2026-09-07 |
| `gift_of_competitive_dedication.html` | Gift of Competitive Dedication | article complet | 2026-09-07 |
| `gift_of_complex_emotions.html` | Gift of Complex Emotions | article complet | 2026-09-07 |
| `gift_of_crystalline_magic.html` | Gift of Crystalline Magic | article complet | 2026-09-07 |
| `gift_of_darkness.html` | Gift of Darkness | article complet | 2026-09-07 |
| `gift_of_dedication.html` | Gift of Dedication | article complet | 2026-09-07 |
| `gift_of_draconic_mastery.html` | Gift of Draconic Mastery | article complet | 2026-09-07 |
| `gift_of_dragon_magic.html` | Gift of Dragon Magic | article complet | 2026-09-07 |
| `gift_of_dust.html` | Gift of Dust | article complet | 2026-09-07 |
| `gift_of_embracing_refuge.html` | Gift of Embracing Refuge | article complet | 2026-09-07 |
| `gift_of_entertainment.html` | Gift of Entertainment | article complet | 2026-09-07 |
| `gift_of_ephemeral_magic.html` | Gift of Ephemeral Magic | article complet | 2026-09-07 |
| `gift_of_eternitys_garden_exploration.html` | Gift of Eternity's Garden Exploration | article complet | 2026-09-07 |
| `gift_of_family.html` | Gift of Family | article complet | 2026-09-07 |
| `gift_of_fangs.html` | Gift of Fangs | article complet | 2026-09-07 |
| `gift_of_frenzy.html` | Gift of Frenzy | article complet | 2026-09-07 |
| `gift_of_frostfang.html` | Gift of Frostfang | article complet | 2026-09-07 |
| `gift_of_gliding.html` | Gift of Gliding | article complet | 2026-09-07 |
| `gift_of_history.html` | Gift of History | article complet | 2026-09-07 |
| `gift_of_howler.html` | Gift of Howler | article complet | 2026-09-07 |
| `gift_of_ice.html` | Gift of Ice | article complet | 2026-09-07 |
| `gift_of_incinerator.html` | Gift of Incinerator | article complet | 2026-09-07 |
| `gift_of_insight.html` | Gift of Insight | article complet | 2026-09-07 |
| `gift_of_janthir_wanderlust.html` | Gift of Janthir Wanderlust | article complet | 2026-09-07 |
| `gift_of_kamohoalii_kotaki.html` | Gift of Kamohoali'i Kotaki | article complet | 2026-09-07 |
| `gift_of_kraitkin.html` | Gift of Kraitkin | article complet | 2026-09-07 |
| `gift_of_kudzu.html` | Gift of Kudzu | article complet | 2026-09-07 |
| `gift_of_light.html` | Gift of Light | article complet | 2026-09-07 |
| `gift_of_lightning.html` | Gift of Lightning | article complet | 2026-09-07 |
| `gift_of_magic.html` | Gift of Magic | article complet | 2026-09-07 |
| `gift_of_maguuma.html` | Gift of Maguuma | article complet | 2026-09-07 |
| `gift_of_meteorlogicus.html` | Gift of Meteorlogicus | article complet | 2026-09-07 |
| `gift_of_might.html` | Gift of Might | article complet | 2026-09-07 |
| `gift_of_music.html` | Gift of Music | article complet | 2026-09-07 |
| `gift_of_nature.html` | Gift of Nature | article complet | 2026-09-07 |
| `gift_of_prowess.html` | Gift of Prowess | article complet | 2026-09-07 |
| `gift_of_quip.html` | Gift of Quip | article complet | 2026-09-07 |
| `gift_of_recollector_of_memories.html` | Gift of Recollector of Memories | article complet | 2026-09-07 |
| `gift_of_regrowth.html` | Gift of Regrowth | article complet | 2026-09-07 |
| `gift_of_restoration.html` | Gift of Restoration | article complet | 2026-09-07 |
| `gift_of_rodgort.html` | Gift of Rodgort | article complet | 2026-09-07 |
| `gift_of_scales.html` | Gift of Scales | article complet | 2026-09-07 |
| `gift_of_sharpened_tip.html` | Gift of Sharpened Tip | article complet | 2026-09-07 |
| `gift_of_shipwreck_strand_exploration.html` | Gift of Shipwreck Strand Exploration | article complet | 2026-09-07 |
| `gift_of_souls.html` | Gift of Souls | article complet | 2026-09-07 |
| `gift_of_starlit_weald_exploration.html` | Gift of Starlit Weald Exploration | article complet | 2026-09-07 |
| `gift_of_stealth.html` | Gift of Stealth | article complet | 2026-09-07 |
| `gift_of_sunrise.html` | Gift of Sunrise | article complet | 2026-09-07 |
| `gift_of_the_appetizer.html` | Gift of the Appetizer | article complet | 2026-09-07 |
| `gift_of_the_astral_ward.html` | Gift of the Astral Ward | article complet | 2026-09-07 |
| `gift_of_the_bifrost.html` | Gift of The Bifrost | article complet | 2026-09-07 |
| `gift_of_the_catalyst.html` | Gift of the Catalyst | article complet | 2026-09-07 |
| `gift_of_the_cosmos.html` | Gift of the Cosmos | article complet | 2026-09-07 |
| `gift_of_the_desolation.html` | Gift of the Desolation | article complet | 2026-09-07 |
| `gift_of_the_dessert.html` | Gift of the Dessert | article complet | 2026-09-07 |
| `gift_of_the_dreamer.html` | Gift of The Dreamer | article complet | 2026-09-07 |
| `gift_of_the_entree.html` | Gift of the Entrée | article complet | 2026-09-07 |
| `gift_of_the_flameseeker_prophecies.html` | Gift of The Flameseeker Prophecies | article complet | 2026-09-07 |
| `gift_of_the_homesteader.html` | Gift of the Homesteader | article complet | 2026-09-07 |
| `gift_of_the_juggernaut.html` | Gift of The Juggernaut | article complet | 2026-09-07 |
| `gift_of_the_minstrel.html` | Gift of The Minstrel | article complet | 2026-09-07 |
| `gift_of_the_mist_warrior.html` | Gift of the Mist Warrior | article complet | 2026-09-07 |
| `gift_of_the_mistwalker.html` | Gift of the Mistwalker | article complet | 2026-09-07 |
| `gift_of_the_moot.html` | Gift of The Moot | article complet | 2026-09-07 |
| `gift_of_the_mursaat_ruins.html` | Gift of the Mursaat Ruins | article complet | 2026-09-07 |
| `gift_of_the_pact.html` | Gift of the Pact | article complet | 2026-09-07 |
| `gift_of_the_predator.html` | Gift of The Predator | article complet | 2026-09-07 |
| `gift_of_the_raven_spirit.html` | Gift of the Raven Spirit | article complet | 2026-09-07 |
| `gift_of_the_side_course.html` | Gift of the Side Course | article complet | 2026-09-07 |
| `gift_of_the_warclaw.html` | Gift of the Warclaw | article complet | 2026-09-07 |
| `gift_of_titan_understanding.html` | Gift of Titan Understanding | article complet | 2026-09-07 |
| `gift_of_totems.html` | Gift of Totems | article complet | 2026-09-07 |
| `gift_of_twilight.html` | Gift of Twilight | article complet | 2026-09-07 |
| `gift_of_valor.html` | Gift of Valor | article complet | 2026-09-07 |
| `gift_of_venom.html` | Gift of Venom | article complet | 2026-09-07 |
| `gift_of_war_prosperity.html` | Gift of War Prosperity | article complet | 2026-09-07 |
| `gift_of_warfare.html` | Gift of Warfare | article complet | 2026-09-07 |
| `gift_of_water.html` | Gift of Water | article complet | 2026-09-07 |
| `gift_of_weather.html` | Gift of Weather | article complet | 2026-09-07 |
| `gift_of_wood.html` | Gift of Wood | article complet | 2026-09-07 |
| `glob_of_coagulated_mists_essence.html` | Glob of Coagulated Mists Essence | article complet | 2026-09-07 |
| `glob_of_ectoplasm.html` | Glob of Ectoplasm | article complet | 2026-09-07 |
| `grandmaster_mark_shard.html` | Grandmaster Mark Shard | article complet | 2026-09-07 |
| `hateful_sworl.html` | Hateful Sworl | article complet | 2026-09-07 |
| `hymn_of_glory.html` | Hymn of Glory | article complet | 2026-09-07 |
| `lacquered_banner_pole.html` | Lacquered Banner Pole | article complet | 2026-09-07 |
| `large_spiritwood_haft.html` | Large Spiritwood Haft | article complet | 2026-09-07 |
| `legendary_relic.html` | Legendary Relic | article complet | 2026-09-07 |
| `legendary_rune.html` | Legendary Rune | article complet | 2026-09-07 |
| `legendary_sigil.html` | Legendary Sigil | article complet | 2026-09-07 |
| `legendary_weapon_eternity.html` | Legendary Weapon: Eternity | article complet | 2026-09-07 |
| `ley_line_crystal.html` | Ley Line Crystal | article complet | 2026-09-07 |
| `lump_of_aurillium.html` | Lump of Aurillium | article complet | 2026-09-07 |
| `memory_of_battle.html` | Memory of Battle | article complet | 2026-09-07 |
| `mistwalker_infusion.html` | Mistwalker Infusion | article complet | 2026-09-07 |
| `monument_of_legends.html` | Monument of Legends | article complet | 2026-09-07 |
| `mystic_clover.html` | Mystic Clover | article complet | 2026-09-07 |
| `mystic_coin.html` | Mystic Coin | article complet | 2026-09-07 |
| `mystic_essence_of_animosity.html` | Mystic Essence of Animosity | article complet | 2026-09-07 |
| `mystic_essence_of_annihilation.html` | Mystic Essence of Annihilation | article complet | 2026-09-07 |
| `mystic_essence_of_carnage.html` | Mystic Essence of Carnage | article complet | 2026-09-07 |
| `mystic_essence_of_strategy.html` | Mystic Essence of Strategy | article complet | 2026-09-07 |
| `obsidian_shard.html` | Obsidian Shard | article complet | 2026-09-07 |
| `orrian_truffle.html` | Orrian Truffle | article complet | 2026-09-07 |
| `patron_of_the_magical_arts_plaque.html` | Patron of the Magical Arts Plaque | article complet | 2026-09-07 |
| `perfect_mist_core.html` | Perfect Mist Core | article complet | 2026-09-07 |
| `pile_of_crystalline_dust.html` | Pile of Crystalline Dust | article complet | 2026-09-07 |
| `pile_of_recycled_siege_equipment.html` | Pile of Recycled Siege Equipment | article complet | 2026-09-07 |
| `pouch_of_stardust.html` | Pouch of Stardust | article complet | 2026-09-07 |
| `preserved_eidolon_hide.html` | Preserved Eidolon Hide | article complet | 2026-09-07 |
| `pristine_mist_essence.html` | Pristine Mist Essence | article complet | 2026-09-07 |
| `refined_envoy_armor.html` | Refined Envoy armor | article complet | 2026-09-07 |
| `research_note.html` | Research Note | article complet | 2026-09-07 |
| `ruby_orb.html` | Ruby Orb | article complet | 2026-09-07 |
| `sapphire_orb.html` | Sapphire Orb | article complet | 2026-09-07 |
| `seer_wreath_of_service.html` | Seer Wreath of Service | article complet | 2026-09-07 |
| `shadowstone_containment_frame.html` | Shadowstone Containment Frame | article complet | 2026-09-07 |
| `shadowstone_orb.html` | Shadowstone Orb | article complet | 2026-09-07 |
| `shark_statue.html` | Shark Statue | article complet | 2026-09-07 |
| `shattered_gift_of_prescience.html` | Shattered Gift of Prescience | article complet | 2026-09-07 |
| `simple_olmakhan_bandolier.html` | Simple Olmakhan Bandolier | article complet | 2026-09-08 |
| `so_it_is_written.html` | So It Is Written | article complet | 2026-09-07 |
| `solution_unbound.html` | Solution: Unbound | article complet | 2026-09-07 |
| `spinal_blade_pack.html` | Spinal Blade Pack | article complet | 2026-09-08 |
| `spiritwood_plank.html` | Spiritwood Plank | article complet | 2026-09-07 |
| `standing_stones_timepiece.html` | Standing Stones Timepiece | article complet | 2026-09-07 |
| `survivors_enchanted_compass.html` | Survivor's Enchanted Compass | article complet | 2026-09-07 |
| `tapestry_of_sacrifice.html` | Tapestry of Sacrifice | article complet | 2026-09-07 |
| `testimony_of_jade_heroics.html` | Testimony of Jade Heroics | article complet | 2026-09-07 |
| `the_thrill_of_battle.html` | The Thrill of Battle | article complet | 2026-09-07 |
| `thermocatalytic_reagent.html` | Thermocatalytic Reagent | article complet | 2026-09-07 |
| `third_order_mist_frame.html` | Third Order Mist Frame | article complet | 2026-09-07 |
| `triumphant_heros_armor.html` | Triumphant Hero's armor | article complet | 2026-09-08 |
| `unbound.html` | Unbound | article complet | 2026-09-07 |
| `unbound_wings.html` | Unbound Wings | article complet | 2026-09-07 |
| `unicorn_statue.html` | Unicorn Statue | article complet | 2026-09-07 |
| `valkyrie_bearkin_war_helm_heavy.html` | Valkyrie Bearkin War Helm (heavy) | article complet | 2026-09-08 |
| `vial_of_liquid_flame.html` | Vial of Liquid Flame | article complet | 2026-09-07 |
| `vial_of_quicksilver.html` | Vial of Quicksilver | article complet | 2026-09-07 |
| `vial_of_titan_melted_liquid_obsidian.html` | Vial of Titan Melted Liquid Obsidian | article complet | 2026-09-07 |
| `wolf_statue.html` | Wolf Statue | article complet | 2026-09-07 |
| `gift_of_rays.html` | Gift of Rays | article complet | 2026-09-08 |
| `augurs_stone.html` | Augur's Stone | article complet | 2026-09-08 |
| `beryl_orb.html` | Beryl Orb | article complet | 2026-09-08 |
| `bloodstone_brick.html` | Bloodstone Brick | article complet | 2026-09-08 |
| `branded_mass.html` | Branded Mass | article complet | 2026-09-08 |
| `certificate_of_honor.html` | Certificate of Honor | article complet | 2026-09-08 |
| `cube_of_stabilized_dark_energy.html` | Cube of Stabilized Dark Energy | article complet | 2026-09-08 |
| `dragonite_ingot.html` | Dragonite Ingot | article complet | 2026-09-08 |
| `empyreal_star.html` | Empyreal Star | article complet | 2026-09-08 |
| `essence_of_carnage.html` | Essence of Carnage | article complet | 2026-09-08 |
| `essence_of_strategy.html` | Essence of Strategy | article complet | 2026-09-08 |
| `funerary_incense.html` | Funerary Incense | article complet | 2026-09-08 |
| `gift_of_ascension.html` | Gift of Ascension | article complet | 2026-09-08 |
| `gift_of_battle.html` | Gift of Battle | article complet | 2026-09-08 |
| `gift_of_condensed_magic.html` | Gift of Condensed Magic | article complet | 2026-09-08 |
| `gift_of_condensed_might.html` | Gift of Condensed Might | article complet | 2026-09-08 |
| `gift_of_galdra.html` | Gift of Galdra | article complet | 2026-09-08 |
| `gift_of_ipos.html` | Gift of Ipos | article complet | 2026-09-08 |
| `gift_of_klobjarne_geirr.html` | Gift of Klobjarne Geirr | article complet | 2026-09-08 |
| `gift_of_metal.html` | Gift of Metal | article complet | 2026-09-08 |
| `gift_of_relics.html` | Gift of Relics | article complet | 2026-09-08 |
| `gift_of_runes.html` | Gift of Runes | article complet | 2026-09-08 |
| `gift_of_shadows.html` | Gift of Shadows | article complet | 2026-09-08 |
| `gift_of_shadowstones.html` | Gift of Shadowstones | article complet | 2026-09-08 |
| `gift_of_sigils.html` | Gift of Sigils | article complet | 2026-09-08 |
| `gift_of_skirmishing.html` | Gift of Skirmishing | article complet | 2026-09-08 |
| `gift_of_stormy_skies.html` | Gift of Stormy Skies | article complet | 2026-09-08 |
| `gift_of_the_competitor.html` | Gift of the Competitor | article complet | 2026-09-08 |
| `gift_of_the_people.html` | Gift of the People | article complet | 2026-09-08 |
| `gift_of_the_survivors.html` | Gift of the Survivors | article complet | 2026-09-08 |
| `gift_of_war.html` | Gift of War | article complet | 2026-09-08 |
| `inscribed_shard.html` | Inscribed Shard | article complet | 2026-09-08 |
| `kralkatite_ingot.html` | Kralkatite Ingot | article complet | 2026-09-08 |
| `lesser_vision_crystal.html` | Lesser Vision Crystal | article complet | 2026-09-08 |
| `magnetite_shard.html` | Magnetite Shard | article complet | 2026-09-08 |
| `memory_essence_encapsulator.html` | Memory Essence Encapsulator | article complet | 2026-09-08 |
| `nyr_hrammr.html` | Nyr Hrammr | article complet | 2026-09-08 |
| `orrax_contained.html` | Orrax Contained | article complet | 2026-09-08 |
| `pvp_league_ticket.html` | PvP League Ticket | article complet | 2026-09-08 |
| `vial_of_liquid_shadowstone.html` | Vial of Liquid Shadowstone | article complet | 2026-09-08 |
| `vision_crystal.html` | Vision Crystal | article complet | 2026-09-08 |
| `xunlai_electrum_ingot.html` | Xunlai Electrum Ingot | article complet | 2026-09-08 |
| `ardent_glorious_armguards.html` | Ardent Glorious Armguards | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_breastplate.html` | Ardent Glorious Breastplate | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_brigandine.html` | Ardent Glorious Brigandine | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_cap.html` | Ardent Glorious Cap | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_crown.html` | Ardent Glorious Crown | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_epaulets.html` | Ardent Glorious Epaulets | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_footgear.html` | Ardent Glorious Footgear | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_gauntlets.html` | Ardent Glorious Gauntlets | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_leggings.html` | Ardent Glorious Leggings | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_legguards.html` | Ardent Glorious Legguards | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_legplates.html` | Ardent Glorious Legplates | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_pauldrons.html` | Ardent Glorious Pauldrons | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_plate_helm.html` | Ardent Glorious Plate Helm | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_raiment.html` | Ardent Glorious Raiment | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_shinplates.html` | Ardent Glorious Shinplates | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_shoulderguards.html` | Ardent Glorious Shoulderguards | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_wargreaves.html` | Ardent Glorious Wargreaves | article complet moins « Available prefixes » | 2026-09-11 |
| `ardent_glorious_wristplates.html` | Ardent Glorious Wristplates | article complet moins « Available prefixes » | 2026-09-11 |
| `astral_acclaim.html` | Astral Acclaim | article complet | 2026-09-09 |
| `blended_leather_sheet.html` | Blended Leather Sheet | article complet | 2026-09-11 |
| `bolt_of_cotton.html` | Bolt of Cotton | article complet | 2026-09-12 |
| `bolt_of_empowered_silk.html` | Bolt of Empowered Silk | article complet | 2026-09-11 |
| `bolt_of_linen.html` | Bolt of Linen | article complet | 2026-09-12 |
| `bolt_of_silk.html` | Bolt of Silk | article complet | 2026-09-12 |
| `bolt_of_wool.html` | Bolt of Wool | article complet | 2026-09-12 |
| `carbonized_mithrillium_ingot.html` | Carbonized Mithrillium Ingot | article complet | 2026-09-11 |
| `champions_wings_of_glory.html` | Champion's Wings of Glory | article complet | 2026-09-10 |
| `commanders_wings_of_war.html` | Commander's Wings of War | article complet | 2026-09-09 |
| `cured_coarse_leather_square.html` | Cured Coarse Leather Square | article complet | 2026-09-12 |
| `cured_rugged_leather_square.html` | Cured Rugged Leather Square | article complet | 2026-09-12 |
| `cured_thick_leather_square.html` | Cured Thick Leather Square | article complet | 2026-09-12 |
| `cured_thin_leather_square.html` | Cured Thin Leather Square | article complet | 2026-09-12 |
| `elites_wings_of_glory.html` | Elite's Wings of Glory | article complet | 2026-09-10 |
| `empowered_cured_thick_leather_square.html` | Empowered Cured Thick Leather Square | article complet | 2026-09-11 |
| `empowered_mithril_ingot.html` | Empowered Mithril Ingot | article complet | 2026-09-11 |
| `generals_wings_of_war.html` | General's Wings of War | article complet | 2026-09-09 |
| `gift_of_competitive_prosperity.html` | Gift of Competitive Prosperity | article complet | 2026-09-11 |
| `gift_of_competitive_prowess.html` | Gift of Competitive Prowess | article complet | 2026-09-11 |
| `gift_of_war_prowess.html` | Gift of War Prowess | article complet | 2026-09-11 |
| `glob_of_dark_matter.html` | Glob of Dark Matter | article complet | 2026-09-12 |
| `grandmaster_armorsmiths_mark.html` | Grandmaster Armorsmith's Mark | article complet | 2026-09-11 |
| `grandmaster_leatherworkers_mark.html` | Grandmaster Leatherworker's Mark | article complet | 2026-09-11 |
| `grandmaster_tailors_mark.html` | Grandmaster Tailor's Mark | article complet | 2026-09-11 |
| `handwoven_olmakhan_bandolier.html` | Handwoven Olmakhan Bandolier | article complet | 2026-09-10 |
| `iron_ingot.html` | Iron Ingot | article complet | 2026-09-12 |
| `mystic_facet.html` | Mystic Facet | article complet | 2026-09-09 |
| `philosophers_stone.html` | Philosopher's Stone | article complet | 2026-09-09 |
| `pocketed_olmakhan_bandolier.html` | Pocketed Olmakhan Bandolier | article complet | 2026-09-10 |
| `record_of_league_victories.html` | Record of League Victories | article complet | 2026-09-11 |
| `recruits_wings_of_glory.html` | Recruit's Wings of Glory | article complet | 2026-09-10 |
| `recruits_wings_of_war.html` | Recruit's Wings of War | article complet | 2026-09-09 |
| `reinforced_olmakhan_bandolier.html` | Reinforced Olmakhan Bandolier | article complet | 2026-09-10 |
| `shard_of_arah.html` | Shard of Arah | article complet | 2026-09-09 |
| `shard_of_call_of_the_void.html` | Shard of Call of the Void | article complet | 2026-09-09 |
| `shard_of_endeavor.html` | Shard of Endeavor | article complet | 2026-09-09 |
| `shard_of_exitare.html` | Shard of Exitare | article complet | 2026-09-09 |
| `shard_of_friendship.html` | Shard of Friendship | article complet | 2026-09-09 |
| `shard_of_liturgy.html` | Shard of Liturgy | article complet | 2026-09-09 |
| `shard_of_resolution.html` | Shard of Resolution | article complet | 2026-09-09 |
| `shard_of_spero.html` | Shard of Spero | article complet | 2026-09-09 |
| `shard_of_the_crown.html` | Shard of the Crown | article complet | 2026-09-09 |
| `shard_of_the_dark_arts.html` | Shard of the Dark Arts | article complet | 2026-09-09 |
| `shard_of_tlehco.html` | Shard of Tlehco | article complet | 2026-09-09 |
| `soldiers_wings_of_war.html` | Soldier's Wings of War | article complet | 2026-09-09 |
| `spool_of_gossamer_thread.html` | Spool of Gossamer Thread | article complet | 2026-09-16 |
| `spool_of_silk_weaving_thread.html` | Spool of Silk Weaving Thread | article complet | 2026-09-12 |
| `spool_of_thick_elonian_cord.html` | Spool of Thick Elonian Cord | article complet | 2026-09-12 |
| `square_of_vabbian_silk.html` | Square of Vabbian Silk | article complet | 2026-09-11 |
| `trade_contract.html` | Trade Contract | article complet | 2026-09-10 |
| `tribute_to_arah.html` | Tribute to Arah | article complet | 2026-09-09 |
| `tribute_to_endeavor.html` | Tribute to Endeavor | article complet | 2026-09-09 |
| `tribute_to_friendship.html` | Tribute to Friendship | article complet | 2026-09-09 |
| `tribute_to_liturgy.html` | Tribute to Liturgy | article complet | 2026-09-09 |
| `tribute_to_resolution.html` | Tribute to Resolution | article complet | 2026-09-09 |
| `tribute_to_spero.html` | Tribute to Spero | article complet | 2026-09-09 |
| `tribute_to_the_call_of_the_void.html` | Tribute to the Call of the Void | article complet | 2026-09-09 |
| `tribute_to_the_dark_arts.html` | Tribute to the Dark Arts | article complet | 2026-09-09 |
| `tribute_to_the_exitare.html` | Tribute to the Exitare | article complet | 2026-09-09 |
| `tribute_to_the_queen.html` | Tribute to the Queen | article complet | 2026-09-10 |
| `tribute_to_tlehco.html` | Tribute to Tlehco | article complet | 2026-09-09 |
| `triumphant_heros_armguards.html` | Triumphant Hero's Armguards | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_breastplate.html` | Triumphant Hero's Breastplate | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_brigandine.html` | Triumphant Hero's Brigandine | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_epaulets.html` | Triumphant Hero's Epaulets | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_faceguard.html` | Triumphant Hero's Faceguard | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_footgear.html` | Triumphant Hero's Footgear | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_gauntlets.html` | Triumphant Hero's Gauntlets | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_leggings.html` | Triumphant Hero's Leggings | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_legguards.html` | Triumphant Hero's Legguards | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_legplates.html` | Triumphant Hero's Legplates | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_masque.html` | Triumphant Hero's Masque | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_pauldrons.html` | Triumphant Hero's Pauldrons | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_raiment.html` | Triumphant Hero's Raiment | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_shinplates.html` | Triumphant Hero's Shinplates | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_shoulderguards.html` | Triumphant Hero's Shoulderguards | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_wargreaves.html` | Triumphant Hero's Wargreaves | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_warhelm.html` | Triumphant Hero's Warhelm | article complet moins « Available prefixes » | 2026-09-11 |
| `triumphant_heros_wristplates.html` | Triumphant Hero's Wristplates | article complet moins « Available prefixes » | 2026-09-11 |
| `unbound_magic.html` | Unbound Magic | article complet | 2026-09-10 |
| `veterans_wings_of_glory.html` | Veteran's Wings of Glory | article complet | 2026-09-10 |
| `vial_of_magic.html` | Vial of Magic | article complet | 2026-09-12 |
| `vial_of_might.html` | Vial of Might | article complet | 2026-09-12 |
| `prismatic_champions_regalia.html` | Prismatic Champion's Regalia | article complet | 2026-09-16 |
| `essence_of_annihilation.html` | Essence of Annihilation | article complet | 2026-09-16 |
| `gift_of_craftsmanship.html` | Gift of Craftsmanship | article complet | 2026-09-17 |
| `gift_of_prosperity.html` | Gift of Prosperity | article complet | 2026-09-17 |
| `gift_of_exploration.html` | Gift of Exploration | article complet | 2026-09-18 |
| `gift_of_glory.html` | Gift of Glory | article complet | 2026-09-18 |
| `lamplighters_badge.html` | Lamplighter's Badge | article complet | 2026-09-18 |
| `mystic_aspect.html` | Mystic Aspect | article complet | 2026-09-18 |
| `mystic_mote.html` | Mystic Mote | article complet | 2026-09-18 |
| `poem_on_axes.html` | Poem on Axes | article complet | 2026-09-18 |
| `poem_on_daggers.html` | Poem on Daggers | article complet | 2026-09-18 |
| `poem_on_foci.html` | Poem on Foci | article complet | 2026-09-18 |
| `poem_on_greatswords.html` | Poem on Greatswords | article complet | 2026-09-18 |
| `poem_on_hammers.html` | Poem on Hammers | article complet | 2026-09-18 |
| `poem_on_longbows.html` | Poem on Longbows | article complet | 2026-09-18 |
| `poem_on_maces.html` | Poem on Maces | article complet | 2026-09-18 |
| `poem_on_pistols.html` | Poem on Pistols | article complet | 2026-09-18 |
| `poem_on_rifles.html` | Poem on Rifles | article complet | 2026-09-18 |
| `poem_on_scepters.html` | Poem on Scepters | article complet | 2026-09-18 |
| `poem_on_shields.html` | Poem on Shields | article complet | 2026-09-18 |
| `poem_on_short_bows.html` | Poem on Short Bows | article complet | 2026-09-18 |
| `poem_on_staves.html` | Poem on Staves | article complet | 2026-09-18 |
| `poem_on_swords.html` | Poem on Swords | article complet | 2026-09-18 |
| `poem_on_torches.html` | Poem on Torches | article complet | 2026-09-18 |
| `poem_on_warhorns.html` | Poem on Warhorns | article complet | 2026-09-18 |
| `shard_o_war.html` | Shard o' War | article complet | 2026-09-18 |
| `tribute_to_the_man_o_war.html` | Tribute to the Man o' War | article complet | 2026-09-18 |
| `gift_of_aurenes_argument.html` | Gift of Aurene's Argument | article complet | 2026-09-18 |
| `gift_of_aurenes_bite.html` | Gift of Aurene's Bite | article complet | 2026-09-18 |
| `gift_of_aurenes_breath.html` | Gift of Aurene's Breath | article complet | 2026-09-18 |
| `gift_of_aurenes_claw.html` | Gift of Aurene's Claw | article complet | 2026-09-18 |
| `gift_of_aurenes_fang.html` | Gift of Aurene's Fang | article complet | 2026-09-18 |
| `gift_of_aurenes_flight.html` | Gift of Aurene's Flight | article complet | 2026-09-18 |
| `gift_of_aurenes_gaze.html` | Gift of Aurene's Gaze | article complet | 2026-09-18 |
| `gift_of_aurenes_horn.html` | Gift of Aurene's Horn | article complet | 2026-09-18 |
| `gift_of_aurenes_insight.html` | Gift of Aurene's Insight | article complet | 2026-09-18 |
| `gift_of_aurenes_persuasion.html` | Gift of Aurene's Persuasion | article complet | 2026-09-18 |
| `gift_of_aurenes_rending.html` | Gift of Aurene's Rending | article complet | 2026-09-18 |
| `gift_of_aurenes_scale.html` | Gift of Aurene's Scale | article complet | 2026-09-18 |
| `gift_of_aurenes_tail.html` | Gift of Aurene's Tail | article complet | 2026-09-18 |
| `gift_of_aurenes_weight.html` | Gift of Aurene's Weight | article complet | 2026-09-18 |
| `gift_of_aurenes_wing.html` | Gift of Aurene's Wing | article complet | 2026-09-18 |
| `gift_of_aurenes_wisdom.html` | Gift of Aurene's Wisdom | article complet | 2026-09-18 |
| `diviners_mist_shard_shoulders.html` | Diviner's Mist Shard Shoulders | article complet | 2026-09-18 |
| `elegy_mosaic.html` | Elegy Mosaic | article complet | 2026-09-18 |
| `mist_shard_armor.html` | Mist Shard armor | article complet | 2026-09-18 |
| `vision_of_equipment_elegy_armor.html` | Vision of Equipment: Elegy Armor | article complet | 2026-09-18 |
| `astral_weapons.html` | Astral weapons | article complet | 2026-09-20 |
| `deldrimor_steel_axe_blade.html` | Deldrimor Steel Axe Blade | article complet | 2026-09-20 |
| `deldrimor_steel_dagger_blade.html` | Deldrimor Steel Dagger Blade | article complet | 2026-09-20 |
| `deldrimor_steel_greatsword_blade.html` | Deldrimor Steel Greatsword Blade | article complet | 2026-09-20 |
| `deldrimor_steel_hammer_head.html` | Deldrimor Steel Hammer Head | article complet | 2026-09-20 |
| `deldrimor_steel_horn.html` | Deldrimor Steel Horn | article complet | 2026-09-20 |
| `deldrimor_steel_mace_head.html` | Deldrimor Steel Mace Head | article complet | 2026-09-20 |
| `deldrimor_steel_pistol_barrel.html` | Deldrimor Steel Pistol Barrel | article complet | 2026-09-20 |
| `deldrimor_steel_rifle_barrel.html` | Deldrimor Steel Rifle Barrel | article complet | 2026-09-20 |
| `deldrimor_steel_shield_boss.html` | Deldrimor Steel Shield Boss | article complet | 2026-09-20 |
| `deldrimor_steel_sword_blade.html` | Deldrimor Steel Sword Blade | article complet | 2026-09-20 |
| `deldrimor_steel_torch_head.html` | Deldrimor Steel Torch Head | article complet | 2026-09-20 |
| `sheet_of_premium_paper.html` | Sheet of Premium Paper | article complet | 2026-09-20 |
| `spiritwood_focus_core.html` | Spiritwood Focus Core | article complet | 2026-09-20 |
| `spiritwood_longbow_stave.html` | Spiritwood Longbow Stave | article complet | 2026-09-20 |
| `spiritwood_scepter_core.html` | Spiritwood Scepter Core | article complet | 2026-09-20 |
| `spiritwood_short_bow_stave.html` | Spiritwood Short-Bow Stave | article complet | 2026-09-20 |
| `spiritwood_staff_head.html` | Spiritwood Staff Head | article complet | 2026-09-20 |
| `vial_of_awakened_blood.html` | Vial of Awakened Blood | article complet | 2026-09-20 |
| `volatile_magic.html` | Volatile Magic | article complet | 2026-09-20 |
| `lasting_bonds_what_comes_next.html` | Lasting Bonds: What Comes Next | article complet | 2026-09-23 |
| `lasting_bonds_what_we_do_here.html` | Lasting Bonds: What We Do Here | article complet | 2026-09-23 |
| `lasting_bonds_where_we_come_from.html` | Lasting Bonds: Where We Come From | article complet | 2026-09-23 |
| `legendary_mistforged_trunk.html` | Legendary Mistforged Trunk | article complet | 2026-09-24 |
| `legendary_trunk.html` | Legendary Trunk | article complet | 2026-09-24 |
| `shard_of_glory.html` | Shard of Glory | article complet | 2026-09-24 |
| `wvw_skirmish_claim_ticket.html` | WvW Skirmish Claim Ticket | article complet | 2026-11-29 |
| `catmanders_compendium.html` | Catmander's Compendium | article complet | 2026-09-24 |
| `commanders_compendium.html` | Commander's Compendium | article complet | 2026-09-24 |
| `gift_of_the_sun.html` | Gift of the Sun | article complet | 2026-09-24 |
| `recipe_gift_of_blood.html` | Recipe: Gift of Blood | article complet | 2026-09-24 |
| `recipe_gift_of_bones.html` | Recipe: Gift of Bones | article complet | 2026-09-24 |
| `recipe_gift_of_claws.html` | Recipe: Gift of Claws | article complet | 2026-09-24 |
| `recipe_gift_of_color.html` | Recipe: Gift of Color | article complet | 2026-09-24 |
| `recipe_gift_of_darkness.html` | Recipe: Gift of Darkness | article complet | 2026-09-24 |
| `recipe_gift_of_dust.html` | Recipe: Gift of Dust | article complet | 2026-09-24 |
| `recipe_gift_of_energy.html` | Recipe: Gift of Energy | article complet | 2026-09-24 |
| `recipe_gift_of_entertainment.html` | Recipe: Gift of Entertainment | article complet | 2026-09-24 |
| `recipe_gift_of_fangs.html` | Recipe: Gift of Fangs | article complet | 2026-09-24 |
| `recipe_gift_of_history.html` | Recipe: Gift of History | article complet | 2026-09-24 |
| `recipe_gift_of_ice.html` | Recipe: Gift of Ice | article complet | 2026-09-24 |
| `recipe_gift_of_light.html` | Recipe: Gift of Light | article complet | 2026-09-24 |
| `recipe_gift_of_lightning.html` | Recipe: Gift of Lightning | article complet | 2026-09-24 |
| `recipe_gift_of_metal.html` | Recipe: Gift of Metal | article complet | 2026-09-24 |
| `recipe_gift_of_music.html` | Recipe: Gift of Music | article complet | 2026-09-24 |
| `recipe_gift_of_nature.html` | Recipe: Gift of Nature | article complet | 2026-09-24 |
| `recipe_gift_of_scales.html` | Recipe: Gift of Scales | article complet | 2026-09-24 |
| `recipe_gift_of_stealth.html` | Recipe: Gift of Stealth | article complet | 2026-09-24 |
| `recipe_gift_of_totems.html` | Recipe: Gift of Totems | article complet | 2026-09-24 |
| `recipe_gift_of_venom.html` | Recipe: Gift of Venom | article complet | 2026-09-24 |
| `recipe_gift_of_water.html` | Recipe: Gift of Water | article complet | 2026-09-24 |
| `recipe_gift_of_weather.html` | Recipe: Gift of Weather | article complet | 2026-09-24 |
| `recipe_gift_of_wood.html` | Recipe: Gift of Wood | article complet | 2026-09-24 |
| `sun_bead.html` | Sun Bead | article complet | 2026-09-24 |
| `a_crack_in_the_ice_achievements.html` | A Crack in the Ice (achievements) | article complet | 2026-09-25 |
| `ancient_wood_pulp.html` | Ancient Wood Pulp | article complet | 2026-09-25 |
| `flashpoint_achievements.html` | Flashpoint (achievements) | article complet | 2026-09-25 |
| `gift_of_the_desert.html` | Gift of the Desert | article complet | 2026-09-25 |
| `icy_runestone.html` | Icy Runestone | article complet | 2026-09-25 |
| `jug_of_water.html` | Jug of Water | article complet | 2026-09-25 |
| `mystic_runestone.html` | Mystic Runestone | article complet | 2026-09-25 |
| `olmakhan_charm.html` | Olmakhan Charm | article complet | 2026-09-25 |
| `olmakhan_latigo_strap.html` | Olmakhan Latigo Strap | article complet | 2026-09-25 |
| `one_path_ends_achievements.html` | One Path Ends (achievements) | article complet | 2026-09-25 |
| `out_of_the_shadows_achievements.html` | Out of the Shadows (achievements) | article complet | 2026-09-25 |
| `rising_flames_achievements.html` | Rising Flames (achievements) | article complet | 2026-09-25 |
| `superior_rune_of_holding.html` | Superior Rune of Holding | article complet | 2026-09-25 |
| `supreme_rune_of_holding.html` | Supreme Rune of Holding | article complet | 2026-09-25 |
| `the_head_of_the_snake_achievements.html` | The Head of the Snake (achievements) | article complet | 2026-09-25 |
| `gift_of_the_highlands.html` | Gift of the Highlands | article complet | 2026-09-25 |
| `gift_of_the_oasis.html` | Gift of the Oasis | article complet | 2026-09-25 |
| `gift_of_the_riverlands.html` | Gift of the Riverlands | article complet | 2026-09-25 |
| `askur_camping_cookout_backpiece.html` | Askur Camping Cookout Backpiece | article complet moins « Available prefixes » | 2026-09-27 |
| `binding_of_the_dragon.html` | Binding of the Dragon | article complet | 2026-09-27 |
| `bolt_of_damask.html` | Bolt of Damask | article complet | 2026-09-27 |
| `bowl_of_black_pepper_cactus_salad.html` | Bowl of Black Pepper Cactus Salad | article complet | 2026-09-27 |
| `bowl_of_passion_fruit_tapioca_pudding.html` | Bowl of Passion Fruit Tapioca Pudding | article complet | 2026-09-27 |
| `bowl_of_poultry_satay.html` | Bowl of Poultry Satay | article complet | 2026-09-27 |
| `bowl_of_prickly_pear_sorbet.html` | Bowl of Prickly Pear Sorbet | article complet | 2026-09-27 |
| `call_of_the_void.html` | Call of the Void | article complet moins « Available prefixes » | 2026-09-27 |
| `carcharias.html` | Carcharias | article complet | 2026-09-27 |
| `chaos_gun.html` | Chaos Gun | article complet | 2026-09-27 |
| `charged_titan_ore.html` | Charged Titan Ore | article complet | 2026-09-27 |
| `charm_of_brilliance.html` | Charm of Brilliance | article complet | 2026-09-27 |
| `charm_of_potence.html` | Charm of Potence | article complet | 2026-09-27 |
| `charm_of_skill.html` | Charm of Skill | article complet | 2026-09-27 |
| `chrysocola_crystal.html` | Chrysocola Crystal | article complet | 2026-09-27 |
| `claw_of_resolution.html` | Claw of Resolution | article complet moins « Available prefixes » | 2026-09-27 |
| `dawn.html` | Dawn | article complet | 2026-09-27 |
| `dragons_argument.html` | Dragon's Argument | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_bite.html` | Dragon's Bite | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_breath.html` | Dragon's Breath | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_claw_weapon.html` | Dragon's Claw (weapon) | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_fang.html` | Dragon's Fang | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_flight.html` | Dragon's Flight | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_gaze.html` | Dragon's Gaze | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_insight.html` | Dragon's Insight | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_persuasion.html` | Dragon's Persuasion | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_rending.html` | Dragon's Rending | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_scale.html` | Dragon's Scale | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_tail.html` | Dragon's Tail | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_voice.html` | Dragon's Voice | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_weight.html` | Dragon's Weight | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_wing.html` | Dragon's Wing | article complet moins « Available prefixes » | 2026-09-27 |
| `dragons_wisdom.html` | Dragon's Wisdom | article complet moins « Available prefixes » | 2026-09-27 |
| `dusk.html` | Dusk | article complet | 2026-09-27 |
| `elonian_leather_square.html` | Elonian Leather Square | article complet | 2026-09-27 |
| `endeavor.html` | Endeavor | article complet moins « Available prefixes » | 2026-09-27 |
| `exitare.html` | Exitare | article complet moins « Available prefixes » | 2026-09-27 |
| `friendship.html` | Friendship | article complet moins « Available prefixes » | 2026-09-27 |
| `gift_of_ascalon.html` | Gift of Ascalon | article complet | 2026-09-27 |
| `gift_of_baelfire.html` | Gift of Baelfire | article complet | 2026-09-27 |
| `gift_of_janthir_syntri.html` | Gift of Janthir Syntri | article complet | 2026-09-27 |
| `gift_of_knowledge.html` | Gift of Knowledge | article complet | 2026-09-27 |
| `gift_of_lowland_shore.html` | Gift of Lowland Shore | article complet | 2026-09-27 |
| `gift_of_the_forgeman.html` | Gift of the Forgeman | article complet | 2026-09-27 |
| `gift_of_the_nobleman.html` | Gift of the Nobleman | article complet | 2026-09-27 |
| `gift_of_the_sanctuary.html` | Gift of the Sanctuary | article complet | 2026-09-27 |
| `gift_of_the_ursus.html` | Gift of the Ursus | article complet | 2026-09-27 |
| `gift_of_thorns.html` | Gift of Thorns | article complet | 2026-09-27 |
| `gift_of_zhaitan.html` | Gift of Zhaitan | article complet | 2026-09-27 |
| `glob_of_elder_spirit_residue.html` | Glob of Elder Spirit Residue | article complet | 2026-09-27 |
| `gold_ingot.html` | Gold Ingot | article complet | 2026-09-27 |
| `howl.html` | Howl | article complet | 2026-09-27 |
| `jar_of_distilled_glory.html` | Jar of Distilled Glory | article complet | 2026-09-27 |
| `leaf_of_kudzu.html` | Leaf of Kudzu | article complet | 2026-09-27 |
| `legendary_insight_consumable.html` | Legendary Insight (consumable) | article complet | 2026-09-27 |
| `liturgy.html` | Liturgy | article complet moins « Available prefixes » | 2026-09-27 |
| `man_o_war.html` | Man o' War | article complet moins « Available prefixes » | 2026-09-27 |
| `meaty_asparagus_skewer.html` | Meaty Asparagus Skewer | article complet | 2026-09-27 |
| `memory_of_bearkins_adversaries.html` | Memory of Bearkin's Adversaries | article complet | 2026-09-27 |
| `memory_of_the_bearkins_hunts.html` | Memory of the Bearkin's Hunts | article complet | 2026-09-27 |
| `memory_of_the_bearkins_victories.html` | Memory of the Bearkin's Victories | article complet | 2026-09-27 |
| `might_of_arah.html` | Might of Arah | article complet moins « Available prefixes » | 2026-09-27 |
| `orichalcum_plated_dowel.html` | Orichalcum Plated Dowel | article complet | 2026-09-27 |
| `plate_of_orrian_steak_frittes.html` | Plate of Orrian Steak Frittes | article complet | 2026-09-27 |
| `plate_of_spicy_herbed_chicken.html` | Plate of Spicy Herbed Chicken | article complet | 2026-09-27 |
| `plate_of_truffle_steak.html` | Plate of Truffle Steak | article complet | 2026-09-27 |
| `prototype.html` | Prototype | article complet moins « Available prefixes » | 2026-09-27 |
| `rage_weapon.html` | Rage (weapon) | article complet | 2026-09-27 |
| `rare_essence_of_luck.html` | Rare Essence of Luck | article complet | 2026-09-27 |
| `record_of_league_participation.html` | Record of League Participation | article complet | 2026-09-27 |
| `red_lentil_saobosa.html` | Red-Lentil Saobosa | article complet | 2026-09-27 |
| `refined_homestead_fiber.html` | Refined Homestead Fiber | article complet | 2026-09-27 |
| `refined_homestead_metal.html` | Refined Homestead Metal | article complet | 2026-09-27 |
| `refined_homestead_wood.html` | Refined Homestead Wood | article complet | 2026-09-27 |
| `relic.html` | Relic | article complet | 2026-09-27 |
| `rodgorts_flame.html` | Rodgort's Flame | article complet | 2026-09-27 |
| `rotted_titan_amber.html` | Rotted Titan Amber | article complet | 2026-09-27 |
| `salmon_of_knowledge_backpiece.html` | Salmon of Knowledge Backpiece | article complet moins « Available prefixes » | 2026-09-27 |
| `save_the_queen.html` | Save the Queen | article complet moins « Available prefixes » | 2026-09-27 |
| `silver_ingot.html` | Silver Ingot | article complet | 2026-09-27 |
| `soft_wood_plank.html` | Soft Wood Plank | article complet | 2026-09-27 |
| `spark_weapon.html` | Spark (weapon) | article complet | 2026-09-27 |
| `spero.html` | Spero | article complet moins « Available prefixes » | 2026-09-27 |
| `spicy_marinated_mushroom.html` | Spicy Marinated Mushroom | article complet | 2026-09-27 |
| `spirit_of_the_jackal.html` | Spirit of the Jackal | article complet | 2026-09-27 |
| `spirit_of_the_raptor.html` | Spirit of the Raptor | article complet | 2026-09-27 |
| `spirit_of_the_skimmer.html` | Spirit of the Skimmer | article complet | 2026-09-27 |
| `spirit_of_the_springer.html` | Spirit of the Springer | article complet | 2026-09-27 |
| `star_of_glory.html` | Star of Glory | article complet | 2026-09-27 |
| `storm.html` | Storm | article complet | 2026-09-27 |
| `superior_sigil_of_accuracy.html` | Superior Sigil of Accuracy | article complet | 2026-09-27 |
| `superior_sigil_of_air.html` | Superior Sigil of Air | article complet | 2026-09-27 |
| `superior_sigil_of_battle.html` | Superior Sigil of Battle | article complet | 2026-09-27 |
| `superior_sigil_of_benevolence.html` | Superior Sigil of Benevolence | article complet | 2026-09-27 |
| `superior_sigil_of_blood.html` | Superior Sigil of Blood | article complet | 2026-09-27 |
| `superior_sigil_of_celerity.html` | Superior Sigil of Celerity | article complet | 2026-09-27 |
| `superior_sigil_of_energy.html` | Superior Sigil of Energy | article complet | 2026-09-27 |
| `superior_sigil_of_fire.html` | Superior Sigil of Fire | article complet | 2026-09-27 |
| `superior_sigil_of_force.html` | Superior Sigil of Force | article complet | 2026-09-27 |
| `superior_sigil_of_ice.html` | Superior Sigil of Ice | article complet | 2026-09-27 |
| `superior_sigil_of_nullification.html` | Superior Sigil of Nullification | article complet | 2026-09-27 |
| `superior_sigil_of_purity.html` | Superior Sigil of Purity | article complet | 2026-09-27 |
| `superior_sigil_of_rage.html` | Superior Sigil of Rage | article complet | 2026-09-27 |
| `superior_sigil_of_stamina.html` | Superior Sigil of Stamina | article complet | 2026-09-27 |
| `superior_sigil_of_strength.html` | Superior Sigil of Strength | article complet | 2026-09-27 |
| `superior_sigil_of_venom.html` | Superior Sigil of Venom | article complet | 2026-09-27 |
| `sweet_treated_pine_plank.html` | Sweet-Treated Pine Plank | article complet | 2026-09-27 |
| `symbol_of_control.html` | Symbol of Control | article complet | 2026-09-27 |
| `symbol_of_enhancement.html` | Symbol of Enhancement | article complet | 2026-09-27 |
| `symbol_of_pain.html` | Symbol of Pain | article complet | 2026-09-27 |
| `the_bard.html` | The Bard | article complet | 2026-09-27 |
| `the_chosen.html` | The Chosen | article complet | 2026-09-27 |
| `the_colossus.html` | The Colossus | article complet | 2026-09-27 |
| `the_energizer.html` | The Energizer | article complet | 2026-09-27 |
| `the_hunter.html` | The Hunter | article complet | 2026-09-27 |
| `the_legend.html` | The Legend | article complet | 2026-09-27 |
| `the_lover.html` | The Lover | article complet | 2026-09-27 |
| `the_mechanism.html` | The Mechanism | article complet moins « Available prefixes » | 2026-09-27 |
| `the_raven_staff.html` | The Raven Staff | article complet moins « Available prefixes » | 2026-09-27 |
| `tigris.html` | Tigris | article complet moins « Available prefixes » | 2026-09-27 |
| `tlehco.html` | Tlehco | article complet moins « Available prefixes » | 2026-09-27 |
| `tooth_of_frostfang.html` | Tooth of Frostfang | article complet | 2026-09-27 |
| `unidentified_dye.html` | Unidentified Dye | article complet | 2026-09-27 |
| `venom_weapon.html` | Venom (weapon) | article complet | 2026-09-27 |
| `zap.html` | Zap | article complet | 2026-09-27 |
| `azurite_orb.html` | Azurite Orb | article complet | 2026-09-27 |
| `ball_of_dough.html` | Ball of Dough | article complet | 2026-09-27 |
| `beryl_crystal.html` | Beryl Crystal | article complet | 2026-09-27 |
| `bowl_of_fancy_tangy_sautee_mix.html` | Bowl of Fancy Tangy Sautee Mix | article complet | 2026-09-27 |
| `cayenne_pepper.html` | Cayenne Pepper | article complet | 2026-09-27 |
| `charged_fossil.html` | Charged Fossil | article complet | 2026-09-27 |
| `charged_thorn.html` | Charged Thorn | article complet | 2026-09-27 |
| `charm_ingredient.html` | Charm (ingredient) | article complet | 2026-09-27 |
| `chrysocola_shard.html` | Chrysocola Shard | article complet | 2026-09-27 |
| `deldrimor_steel_dagger_hilt.html` | Deldrimor Steel Dagger Hilt | article complet | 2026-09-27 |
| `deldrimor_steel_greatsword_hilt.html` | Deldrimor Steel Greatsword Hilt | article complet | 2026-09-27 |
| `deldrimor_steel_shield_backing.html` | Deldrimor Steel Shield Backing | article complet | 2026-09-27 |
| `deldrimor_steel_sword_hilt.html` | Deldrimor Steel Sword Hilt | article complet | 2026-09-27 |
| `deldrimor_steel_warhorn_mouthpiece.html` | Deldrimor Steel Warhorn Mouthpiece | article complet | 2026-09-27 |
| `elonian_string.html` | Elonian String | article complet | 2026-09-27 |
| `emerald_crystal.html` | Emerald Crystal | article complet | 2026-09-27 |
| `exquisite_passion_flower.html` | Exquisite Passion Flower | article complet | 2026-09-27 |
| `eye_of_kormir.html` | Eye of Kormir | article complet | 2026-09-27 |
| `giant_eye.html` | Giant Eye | article complet | 2026-09-27 |
| `grilled_mushroom.html` | Grilled Mushroom | article complet | 2026-09-27 |
| `grilled_portobello_mushroom.html` | Grilled Portobello Mushroom | article complet | 2026-09-27 |
| `handful_of_red_lentils.html` | Handful of Red Lentils | article complet | 2026-09-27 |
| `honey_flower.html` | Honey Flower | article complet | 2026-09-27 |
| `jar_of_vegetable_oil.html` | Jar of Vegetable Oil | article complet | 2026-09-27 |
| `lowland_pine_log.html` | Lowland Pine Log | article complet | 2026-09-27 |
| `pile_of_putrid_essence.html` | Pile of Putrid Essence | article complet | 2026-09-27 |
| `pile_of_zesty_herbs.html` | Pile of Zesty Herbs | article complet | 2026-09-27 |
| `ruby_crystal.html` | Ruby Crystal | article complet | 2026-09-27 |
| `slab_of_poultry_meat.html` | Slab of Poultry Meat | article complet | 2026-09-27 |
| `slab_of_red_meat.html` | Slab of Red Meat | article complet | 2026-09-27 |
| `small_spiritwood_haft.html` | Small Spiritwood Haft | article complet | 2026-09-27 |
| `snow_truffle.html` | Snow Truffle | article complet | 2026-09-27 |
| `spiritwood_rifle_stock.html` | Spiritwood Rifle Stock | article complet | 2026-09-27 |
| `spiritwood_scepter_rod.html` | Spiritwood Scepter Rod | article complet | 2026-09-27 |
| `spiritwood_torch_handle.html` | Spiritwood Torch Handle | article complet | 2026-09-27 |
| `stick_of_butter.html` | Stick of Butter | article complet | 2026-09-27 |
| `symbol_ingredient.html` | Symbol (ingredient) | article complet | 2026-09-27 |
| `visionary_inscription.html` | Visionary Inscription | article complet | 2026-09-27 |
| `amethyst_lump.html` | Amethyst Lump | article complet | 2026-09-28 |
| `azurite_crystal.html` | Azurite Crystal | article complet | 2026-09-28 |
| `bag_of_flour.html` | Bag of Flour | article complet | 2026-09-28 |
| `beryl_shard.html` | Beryl Shard | article complet | 2026-09-28 |
| `casino_blitz.html` | Casino Blitz | article complet | 2026-09-28 |
| `convergence_outer_nayos.html` | Convergence: Outer Nayos | article complet | 2026-09-28 |
| `emerald_shard.html` | Emerald Shard | article complet | 2026-09-28 |
| `event_timers.html` | Event timers | article complet | 2026-09-28 |
| `head_of_garlic.html` | Head of Garlic | article complet | 2026-09-28 |
| `legendary_inscription.html` | Legendary Inscription | article complet | 2026-09-28 |
| `mushroom.html` | Mushroom | article complet | 2026-09-28 |
| `mystic_crystal.html` | Mystic Crystal | article complet | 2026-09-28 |
| `onion.html` | Onion | article complet | 2026-09-28 |
| `packet_of_salt.html` | Packet of Salt | article complet | 2026-09-28 |
| `passion_flower.html` | Passion Flower | article complet | 2026-09-28 |
| `pile_of_ascalonian_herbs.html` | Pile of Ascalonian Herbs | article complet | 2026-09-28 |
| `pile_of_salt_and_pepper.html` | Pile of Salt and Pepper | article complet | 2026-09-28 |
| `pile_of_vile_essence.html` | Pile of Vile Essence | article complet | 2026-09-28 |
| `portobello_mushroom.html` | Portobello Mushroom | article complet | 2026-09-28 |
| `ruby_shard.html` | Ruby Shard | article complet | 2026-09-28 |
| `saffron_thread.html` | Saffron Thread | article complet | 2026-09-28 |
| `shallot.html` | Shallot | article complet | 2026-09-28 |
| `black_peppercorn.html` | Black Peppercorn | article complet | 2026-09-29 |
| `carnelian_lump.html` | Carnelian Lump | article complet | 2026-09-29 |
| `lady_camilla.html` | Lady Camilla | article complet | 2026-09-29 |
| `lapis_lump.html` | Lapis Lump | article complet | 2026-09-29 |
| `peridot_lump.html` | Peridot Lump | article complet | 2026-09-29 |
| `pile_of_filthy_essence.html` | Pile of Filthy Essence | article complet | 2026-09-29 |
| `recipe_banner_of_the_commander.html` | Recipe: Banner of the Commander | article complet | 2026-09-29 |
| `recipe_banner_pennon.html` | Recipe: Banner Pennon | article complet | 2026-09-29 |
| `controls.html` | Controls | article complet | 2026-09-18 |
| `a_titanic_voyage.html` | A Titanic Voyage | article complet | 2026-10-01 |
| `aetherblade_assault.html` | Aetherblade Assault | article complet | 2026-10-01 |
| `convergence_mount_balrior.html` | Convergence: Mount Balrior | article complet | 2026-10-01 |
| `dragons_stand.html` | Dragon's Stand | article complet | 2026-10-01 |
| `forged_with_fire.html` | Forged with Fire | article complet | 2026-10-01 |
| `hammerhart_rumble.html` | Hammerhart Rumble! | article complet | 2026-10-01 |
| `junundu_rising.html` | Junundu Rising | article complet | 2026-10-01 |
| `kaineng_blackout.html` | Kaineng Blackout | article complet | 2026-10-01 |
| `legendary_chak_gerent.html` | Legendary Chak Gerent | article complet | 2026-10-01 |
| `night_and_the_enemy.html` | Night and the Enemy | article complet | 2026-10-01 |
| `octovine.html` | Octovine | article complet | 2026-10-01 |
| `palawadan_jewel_of_istan.html` | Palawadan, Jewel of Istan | article complet | 2026-10-01 |
| `secrets_of_the_weald.html` | Secrets of the Weald | article complet | 2026-10-01 |
| `shackles_of_the_ancients.html` | Shackles of the Ancients | article complet | 2026-10-01 |
| `the_battle_for_the_jade_sea.html` | The Battle for the Jade Sea | article complet | 2026-10-01 |
| `the_defense_of_amnytas.html` | The Defense of Amnytas | article complet | 2026-10-01 |
| `the_frozen_maw.html` | The Frozen Maw | article complet | 2026-10-01 |
| `the_gang_war_of_echovald.html` | The Gang War of Echovald | article complet | 2026-10-01 |
| `the_path_to_ascension.html` | The Path to Ascension | article complet | 2026-10-01 |
| `unlocking_the_wizards_tower.html` | Unlocking the Wizard's Tower | article complet | 2026-10-01 |
| `amalgamated_gemstone_events_and_timers.html` | Amalgamated Gemstone/Events and Timers | article complet | 2026-10-02 |
| `antique_summoning_stone.html` | Antique Summoning Stone | article complet | 2026-10-02 |
| `blood_ruby.html` | Blood Ruby | article complet | 2026-10-02 |
| `bottle_of_airship_oil.html` | Bottle of Airship Oil | article complet | 2026-10-02 |
| `chak_egg.html` | Chak Egg | article complet | 2026-10-02 |
| `crystalline_ore.html` | Crystalline Ore | article complet | 2026-10-02 |
| `difluorite_crystal.html` | Difluorite Crystal | article complet | 2026-10-02 |
| `dragonite_ore.html` | Dragonite Ore | article complet | 2026-10-02 |
| `fire_orchid_blossom.html` | Fire Orchid Blossom | article complet | 2026-10-02 |
| `fresh_winterberry.html` | Fresh Winterberry | article complet | 2026-10-02 |
| `jade_shard.html` | Jade Shard | article complet | 2026-10-02 |
| `kralkatite_ore.html` | Kralkatite Ore | article complet | 2026-10-02 |
| `lump_of_mistonium.html` | Lump of Mistonium | article complet | 2026-10-02 |
| `orrian_pearl.html` | Orrian Pearl | article complet | 2026-10-02 |
| `petrified_wood.html` | Petrified Wood | article complet | 2026-10-02 |
| `reclaimed_metal_plate.html` | Reclaimed Metal Plate | article complet | 2026-10-02 |
| `asparagus_spear.html` | Asparagus Spear | article complet | 2026-10-06 |
| `astral_bearing.html` | Astral Bearing | article complet | 2026-10-08 |
| `astral_footprints.html` | Astral Footprints | article complet | 2026-10-08 |
| `astral_grasp.html` | Astral Grasp | article complet | 2026-10-08 |
| `astral_heartbeat.html` | Astral Heartbeat | article complet | 2026-10-08 |
| `astral_stride.html` | Astral Stride | article complet | 2026-10-08 |
| `astral_thought.html` | Astral Thought | article complet | 2026-10-08 |
| `astral_ward_armor.html` | Astral Ward armor | article complet moins « Available prefixes » | 2026-10-08 |
| `avocado.html` | Avocado | article complet | 2026-10-06 |
| `bag_of_cassava_flour.html` | Bag of Cassava Flour | article complet | 2026-10-08 |
| `bag_of_sugar.html` | Bag of Sugar | article complet | 2026-10-08 |
| `basil_leaf.html` | Basil Leaf | article complet | 2026-10-08 |
| `beet.html` | Beet | article complet | 2026-10-07 |
| `bitterfrost_frontier.html` | Bitterfrost Frontier | article complet | 2026-10-08 |
| `bloodstone_fen_master.html` | Bloodstone Fen Master | article complet | 2026-10-19 |
| `bottle_of_ascalonian_dressing.html` | Bottle of Ascalonian Dressing | article complet | 2026-10-07 |
| `bottle_of_coconut_milk.html` | Bottle of Coconut Milk | article complet | 2026-10-07 |
| `bottle_of_elonian_wine.html` | Bottle of Elonian Wine | article complet | 2026-10-07 |
| `bottle_of_rice_wine.html` | Bottle of Rice Wine | article complet | 2026-10-07 |
| `bottle_of_simple_dressing.html` | Bottle of Simple Dressing | article complet | 2026-10-07 |
| `bottle_of_soy_sauce.html` | Bottle of Soy Sauce | article complet | 2026-10-06 |
| `bound_wings.html` | Bound Wings | article complet | 2026-10-19 |
| `bowl_of_ascalonian_salad.html` | Bowl of Ascalonian Salad | article complet | 2026-10-07 |
| `bowl_of_bakers_wet_ingredients.html` | Bowl of Baker's Wet Ingredients | article complet | 2026-10-08 |
| `bowl_of_ice_cream_base.html` | Bowl of Ice Cream Base | article complet | 2026-10-08 |
| `bowl_of_tapioca_pudding.html` | Bowl of Tapioca Pudding | article complet | 2026-10-08 |
| `cassava_root.html` | Cassava Root | article complet | 2026-10-08 |
| `chili_pepper.html` | Chili Pepper | article complet | 2026-10-07 |
| `cinnamon_stick.html` | Cinnamon Stick | article complet | 2026-10-08 |
| `cup_of_lotus_fries.html` | Cup of Lotus Fries | article complet | 2026-10-07 |
| `draconis_mons.html` | Draconis Mons | article complet | 2026-10-08 |
| `druid_runestone.html` | Druid Runestone | article complet | 2026-10-19 |
| `egg.html` | Egg | article complet | 2026-10-08 |
| `ember_bay.html` | Ember Bay | article complet | 2026-10-08 |
| `finite_result.html` | Finite Result | article complet moins « Available prefixes » | 2026-10-19 |
| `finite_wings.html` | Finite Wings | article complet | 2026-10-19 |
| `first_order_mist_frame.html` | First Order Mist Frame | article complet | 2026-10-19 |
| `fortified_precursor_axe_head.html` | Fortified Precursor Axe Head | article complet | 2026-10-08 |
| `fortified_precursor_dagger_blade.html` | Fortified Precursor Dagger Blade | article complet | 2026-10-12 |
| `fortified_precursor_dagger_hilt.html` | Fortified Precursor Dagger Hilt | article complet | 2026-10-12 |
| `fortified_precursor_focus_casing.html` | Fortified Precursor Focus Casing | article complet | 2026-10-12 |
| `fortified_precursor_focus_core.html` | Fortified Precursor Focus Core | article complet | 2026-10-12 |
| `fortified_precursor_greatsword_blade.html` | Fortified Precursor Greatsword Blade | article complet | 2026-10-08 |
| `fortified_precursor_greatsword_hilt.html` | Fortified Precursor Greatsword Hilt | article complet | 2026-10-08 |
| `fortified_precursor_hammer_head.html` | Fortified Precursor Hammer Head | article complet | 2026-10-12 |
| `fortified_precursor_horn.html` | Fortified Precursor Horn | article complet | 2026-10-12 |
| `fortified_precursor_longbow_stave.html` | Fortified Precursor Longbow Stave | article complet | 2026-10-12 |
| `fortified_precursor_mace_head.html` | Fortified Precursor Mace Head | article complet | 2026-10-12 |
| `fortified_precursor_pistol_barrel.html` | Fortified Precursor Pistol Barrel | article complet | 2026-10-12 |
| `fortified_precursor_pistol_frame.html` | Fortified Precursor Pistol Frame | article complet | 2026-10-12 |
| `fortified_precursor_rifle_barrel.html` | Fortified Precursor Rifle Barrel | article complet | 2026-10-12 |
| `fortified_precursor_rifle_stock.html` | Fortified Precursor Rifle Stock | article complet | 2026-10-12 |
| `fortified_precursor_scepter_core.html` | Fortified Precursor Scepter Core | article complet | 2026-10-12 |
| `fortified_precursor_scepter_rod.html` | Fortified Precursor Scepter Rod | article complet | 2026-10-12 |
| `fortified_precursor_shield_backing.html` | Fortified Precursor Shield Backing | article complet | 2026-10-12 |
| `fortified_precursor_shield_boss.html` | Fortified Precursor Shield Boss | article complet | 2026-10-12 |
| `fortified_precursor_short_bow_stave.html` | Fortified Precursor Short Bow Stave | article complet | 2026-10-12 |
| `fortified_precursor_staff_head.html` | Fortified Precursor Staff Head | article complet | 2026-10-12 |
| `fortified_precursor_staff_shaft.html` | Fortified Precursor Staff Shaft | article complet | 2026-10-12 |
| `fortified_precursor_string.html` | Fortified Precursor String | article complet | 2026-10-12 |
| `fortified_precursor_sword_blade.html` | Fortified Precursor Sword Blade | article complet | 2026-10-12 |
| `fortified_precursor_sword_hilt.html` | Fortified Precursor Sword Hilt | article complet | 2026-10-12 |
| `fortified_precursor_torch_handle.html` | Fortified Precursor Torch Handle | article complet | 2026-10-12 |
| `fortified_precursor_torch_head.html` | Fortified Precursor Torch Head | article complet | 2026-10-12 |
| `fortified_precursor_warhorn_mouthpiece.html` | Fortified Precursor Warhorn Mouthpiece | article complet | 2026-10-12 |
| `foxfire_cluster.html` | Foxfire Cluster | article complet | 2026-10-06 |
| `fury_scorched_stone.html` | Fury-Scorched Stone | article complet | 2026-10-06 |
| `gift_of_bava_nisos.html` | Gift of Bava Nisos | article complet | 2026-10-08 |
| `gift_of_mistburned_barrens.html` | Gift of Mistburned Barrens | article complet | 2026-10-08 |
| `ginger_root.html` | Ginger Root | article complet | 2026-10-07 |
| `glacial_shard.html` | Glacial Shard | article complet | 2026-10-08 |
| `glass_of_buttermilk.html` | Glass of Buttermilk | article complet | 2026-10-08 |
| `head_of_lettuce.html` | Head of Lettuce | article complet | 2026-10-07 |
| `hydrocatalytic_reagent.html` | Hydrocatalytic Reagent | article complet | 2026-10-19 |
| `jar_of_red_curry_paste.html` | Jar of Red Curry Paste | article complet | 2026-10-07 |
| `jar_of_vinegar.html` | Jar of Vinegar | article complet | 2026-10-07 |
| `large_fortified_precursor_haft.html` | Large Fortified Precursor Haft | article complet | 2026-10-12 |
| `legendary_war_insight.html` | Legendary War Insight | article complet | 2026-10-19 |
| `lemongrass.html` | Lemongrass | article complet | 2026-10-07 |
| `ley_infused_sand.html` | Ley-Infused Sand | article complet | 2026-10-06 |
| `lifeblood_of_galene_the_seething.html` | Lifeblood of Galene the Seething | article complet | 2026-10-08 |
| `lifeblood_of_ignaxious.html` | Lifeblood of Ignaxious | article complet | 2026-10-08 |
| `lifeblood_of_knaebelag_the_terror.html` | Lifeblood of Knaebelag the Terror | article complet | 2026-10-08 |
| `lifeblood_of_myros_the_spiteful.html` | Lifeblood of Myros the Spiteful | article complet | 2026-10-08 |
| `lifeblood_of_nourys_eyes_of_the_abyss.html` | Lifeblood of Nourys, Eyes of the Abyss | article complet | 2026-10-08 |
| `lifeblood_of_pherus_the_subjugator.html` | Lifeblood of Pherus the Subjugator | article complet | 2026-10-08 |
| `lime.html` | Lime | article complet | 2026-10-07 |
| `lotus_root.html` | Lotus Root | article complet | 2026-10-07 |
| `memory_of_aurene.html` | Memory of Aurene | article complet | 2026-10-08 |
| `milling_basin.html` | Milling Basin | article complet | 2026-10-08 |
| `milling_stone.html` | Milling Stone | article complet | 2026-10-08 |
| `nopal.html` | Nopal | article complet | 2026-10-06 |
| `oneiros_spun_armor.html` | Oneiros-Spun armor | article complet | 2026-10-08 |
| `opal_crystal.html` | Opal Crystal | article complet | 2026-10-06 |
| `oregano_leaf.html` | Oregano Leaf | article complet | 2026-10-08 |
| `parsley_leaf.html` | Parsley Leaf | article complet | 2026-10-08 |
| `passion_fruit.html` | Passion Fruit | article complet | 2026-10-08 |
| `pile_of_cinnamon_and_sugar.html` | Pile of Cinnamon and Sugar | article complet | 2026-10-08 |
| `pile_of_foul_essence.html` | Pile of Foul Essence | article complet | 2026-10-06 |
| `pile_of_stirfry_spice_mix.html` | Pile of Stirfry Spice Mix | article complet | 2026-10-07 |
| `pile_of_tangy_seasoning.html` | Pile of Tangy Seasoning | article complet | 2026-10-07 |
| `prickly_pear.html` | Prickly Pear | article complet | 2026-10-08 |
| `pristine_blood_ruby.html` | Pristine Blood Ruby | article complet | 2026-10-19 |
| `raspberry.html` | Raspberry | article complet | 2026-10-08 |
| `raspberry_passion_fruit_compote.html` | Raspberry Passion Fruit Compote | article complet | 2026-10-08 |
| `rift_hunter_armor.html` | Rift Hunter armor | article complet | 2026-10-08 |
| `second_order_mist_frame.html` | Second Order Mist Frame | article complet | 2026-10-19 |
| `sentient_seed.html` | Sentient Seed | article complet | 2026-10-19 |
| `shard_of_crystallized_mists_essence.html` | Shard of Crystallized Mists Essence | article complet | 2026-10-06 |
| `small_fortified_precursor_haft.html` | Small Fortified Precursor Haft | article complet | 2026-10-08 |
| `solution_finite_result.html` | Solution: Finite Result | article complet | 2026-10-19 |
| `solution_upper_bound.html` | Solution: Upper Bound | article complet | 2026-10-19 |
| `spirit_of_the_finite_result.html` | Spirit of the Finite Result | article complet | 2026-10-19 |
| `spirit_of_the_upper_bound.html` | Spirit of the Upper Bound | article complet | 2026-10-07 |
| `spiritwood_focus_casing.html` | Spiritwood Focus Casing | article complet | 2026-10-07 |
| `spiritwood_pistol_frame.html` | Spiritwood Pistol Frame | article complet | 2026-10-14 |
| `spiritwood_staff_shaft.html` | Spiritwood Staff Shaft | article complet | 2026-10-14 |
| `thyme_leaf.html` | Thyme Leaf | article complet | 2026-10-08 |
| `transcendent_crystal.html` | Transcendent Crystal | article complet | 2026-10-08 |
| `upper_bound.html` | Upper Bound | article complet moins « Available prefixes » | 2026-10-19 |
| `vanilla_bean.html` | Vanilla Bean | article complet | 2026-10-08 |
| `vial_of_condensed_mists_essence.html` | Vial of Condensed Mists Essence | article complet | 2026-10-19 |
| `ball_of_dark_energy.html` | Ball of Dark Energy | article complet | 2026-10-20 |
| `fractal_journal.html` | Fractal Journal | article complet | 2026-10-20 |
| `lessons_in_arbology.html` | Lessons in Arbology | article complet | 2026-10-20 |
| `lessons_in_metallurgy.html` | Lessons in Metallurgy | article complet | 2026-10-20 |
| `mithril_plated_dowel.html` | Mithril Plated Dowel | article complet | 2026-10-19 |
| `integrated_fractal_matrix.html` | Integrated Fractal Matrix | article complet | 2026-10-20 |
| `pristine_fractal_relic.html` | Pristine Fractal Relic | article complet | 2026-10-20 |
| `10_agony_infusion.html` | 10 Agony Infusion | article complet | 2026-10-20 |
| `1_agony_infusion.html` | 1 Agony Infusion | article complet | 2026-10-20 |
| `2_agony_infusion.html` | 2 Agony Infusion | article complet | 2026-10-20 |
| `3_agony_infusion.html` | 3 Agony Infusion | article complet | 2026-10-20 |
| `4_agony_infusion.html` | 4 Agony Infusion | article complet | 2026-10-20 |
| `5_agony_infusion.html` | 5 Agony Infusion | article complet | 2026-10-20 |
| `6_agony_infusion.html` | 6 Agony Infusion | article complet | 2026-10-20 |
| `7_agony_infusion.html` | 7 Agony Infusion | article complet | 2026-10-20 |
| `8_agony_infusion.html` | 8 Agony Infusion | article complet | 2026-10-20 |
| `9_agony_infusion.html` | 9 Agony Infusion | article complet | 2026-10-20 |
| `dragon_hatchling_doll.html` | Dragon Hatchling Doll | article complet | 2026-10-20 |
| `dragon_hatchling_doll_adornments.html` | Dragon Hatchling Doll Adornments | article complet | 2026-10-20 |
| `dragon_hatchling_doll_eye.html` | Dragon Hatchling Doll Eye | article complet | 2026-10-20 |
| `dragon_hatchling_doll_frame.html` | Dragon Hatchling Doll Frame | article complet | 2026-10-20 |
| `dragon_hatchling_doll_hide.html` | Dragon Hatchling Doll Hide | article complet | 2026-10-20 |
| `gift_of_aurene.html` | Gift of Aurene | article complet | 2026-10-20 |
| `gossamer_stuffing.html` | Gossamer Stuffing | article complet | 2026-10-20 |
| `mini_aurene.html` | Mini Aurene | article complet | 2026-10-20 |
| `recipe_dragon_hatchling_doll_adornments.html` | Recipe: Dragon Hatchling Doll Adornments | article complet | 2026-10-20 |
| `recipe_dragon_hatchling_doll_eyes.html` | Recipe: Dragon Hatchling Doll Eyes | article complet | 2026-10-20 |
| `recipe_dragon_hatchling_doll_frame.html` | Recipe: Dragon Hatchling Doll Frame | article complet | 2026-10-20 |
| `recipe_dragon_hatchling_doll_hide.html` | Recipe: Dragon Hatchling Doll Hide | article complet | 2026-10-20 |
| `recipe_gossamer_stuffing.html` | Recipe: Gossamer Stuffing | article complet | 2026-10-20 |
| `coral_orb.html` | Coral Orb | article complet | 2026-10-20 |
| `gift_of_the_beach.html` | Gift of the Beach | article complet | 2026-10-20 |
| `pile_of_coarse_sand.html` | Pile of Coarse Sand | article complet | 2026-10-20 |
| `relic_of_the_sunless.html` | Relic of the Sunless | article complet | 2026-10-20 |
| `blazing_kralkatite.html` | Blazing Kralkatite | article complet | 2026-10-20 |
| `branded_residue.html` | Branded Residue | article complet | 2026-10-20 |
| `branded_residue_research.html` | Branded Residue Research | article complet | 2026-10-20 |
| `kralkatite_research.html` | Kralkatite Research | article complet | 2026-10-20 |
| `powdered_gemstone_research.html` | Powdered Gemstone Research | article complet | 2026-10-20 |
| `grandmaster_craftsman_hobbs.html` | Grandmaster Craftsman Hobbs | article complet | 2026-10-20 |
| `scholar_mossi.html` | Scholar Mossi | article complet | 2026-10-20 |
| `advanced_ammunition_cylinder.html` | Advanced Ammunition Cylinder | article complet | 2026-11-03 |
| `assassins_orichalcum_imbued_inscription.html` | Assassin's Orichalcum Imbued Inscription | article complet | 2026-11-03 |
| `balanced_counterweight.html` | Balanced Counterweight | article complet | 2026-11-03 |
| `basic_elder_focus_requisition.html` | Basic Elder Focus Requisition | article complet | 2026-11-03 |
| `basic_elder_longbow_requisition.html` | Basic Elder Longbow Requisition | article complet | 2026-11-03 |
| `basic_elder_short_bow_requisition.html` | Basic Elder Short Bow Requisition | article complet | 2026-11-03 |
| `basic_elder_staff_requisition.html` | Basic Elder Staff Requisition | article complet | 2026-11-03 |
| `basic_elder_wood_warhorn_requisition.html` | Basic Elder Wood Warhorn Requisition | article complet | 2026-11-03 |
| `basic_mithril_axe_requisition.html` | Basic Mithril Axe Requisition | article complet | 2026-11-03 |
| `basic_mithril_dagger_requisition.html` | Basic Mithril Dagger Requisition | article complet | 2026-11-03 |
| `basic_mithril_daysword_requisition.html` | Basic Mithril Daysword Requisition | article complet | 2026-11-03 |
| `basic_mithril_hammer_requisition.html` | Basic Mithril Hammer Requisition | article complet | 2026-11-03 |
| `basic_mithril_mace_requisition.html` | Basic Mithril Mace Requisition | article complet | 2026-11-03 |
| `basic_mithril_nightsword_requisition.html` | Basic Mithril Nightsword Requisition | article complet | 2026-11-03 |
| `basic_mithril_pistol_requisition.html` | Basic Mithril Pistol Requisition | article complet | 2026-11-03 |
| `basic_mithril_rifle_requisition.html` | Basic Mithril Rifle Requisition | article complet | 2026-11-03 |
| `basic_mithril_sword_requisition.html` | Basic Mithril Sword Requisition | article complet | 2026-11-03 |
| `basic_pistol_requisition.html` | Basic Pistol Requisition | article complet | 2026-11-03 |
| `basic_short_bow_requisition.html` | Basic Short-Bow Requisition | article complet | 2026-11-03 |
| `basic_staff_requisition.html` | Basic Staff Requisition | article complet | 2026-11-03 |
| `black_diamond.html` | Black Diamond | article complet | 2026-11-03 |
| `bowl_of_mushroom_paste.html` | Bowl of Mushroom Paste | article complet | 2026-11-03 |
| `cheese_wedge.html` | Cheese Wedge | article complet | 2026-11-03 |
| `cherry.html` | Cherry | article complet | 2026-11-03 |
| `colored_paper.html` | Colored Paper | article complet | 2026-11-03 |
| `copper_doubloon.html` | Copper Doubloon | article complet | 2026-11-03 |
| `corrupted_core.html` | Corrupted Core | article complet | 2026-11-03 |
| `crystal_core.html` | Crystal Core | article complet | 2026-11-03 |
| `deldrimor_steel_plated_dowel.html` | Deldrimor Steel Plated Dowel | article complet | 2026-11-03 |
| `destroyer_core.html` | Destroyer Core | article complet | 2026-11-03 |
| `drop_of_indigo_mushroom_milk.html` | Drop of Indigo Mushroom Milk | article complet | 2026-11-03 |
| `elder_hammer_haft_requisition.html` | Elder Hammer Haft Requisition | article complet | 2026-11-03 |
| `elder_harpoon.html` | Elder Harpoon | article complet | 2026-11-03 |
| `elder_longbow_stave_requisition.html` | Elder Longbow Stave Requisition | article complet | 2026-11-03 |
| `elder_short_bow_stave_requisition.html` | Elder Short Bow Stave Requisition | article complet | 2026-11-03 |
| `engravers_tools.html` | Engraver's Tools | article complet | 2026-11-03 |
| `exotic_essence_of_luck.html` | Exotic Essence of Luck | article complet | 2026-11-03 |
| `experimental_axe_blade.html` | Experimental Axe Blade | article complet | 2026-11-03 |
| `experimental_axe_haft.html` | Experimental Axe Haft | article complet | 2026-11-03 |
| `experimental_dagger_blade.html` | Experimental Dagger Blade | article complet | 2026-11-03 |
| `experimental_dagger_hilt.html` | Experimental Dagger Hilt | article complet | 2026-11-03 |
| `experimental_daysword_blade.html` | Experimental Daysword Blade | article complet | 2026-11-03 |
| `experimental_daysword_hilt.html` | Experimental Daysword Hilt | article complet | 2026-11-03 |
| `experimental_focus_casing.html` | Experimental Focus Casing | article complet | 2026-11-03 |
| `experimental_focus_core.html` | Experimental Focus Core | article complet | 2026-11-03 |
| `experimental_hammer_haft.html` | Experimental Hammer Haft | article complet | 2026-11-03 |
| `experimental_hammer_head.html` | Experimental Hammer Head | article complet | 2026-11-03 |
| `experimental_harpoon.html` | Experimental Harpoon | article complet | 2026-11-03 |
| `experimental_harpoon_gun_stock.html` | Experimental Harpoon Gun Stock | article complet | 2026-11-03 |
| `experimental_horn.html` | Experimental Horn | article complet | 2026-11-03 |
| `experimental_longbow_stave.html` | Experimental Longbow Stave | article complet | 2026-11-03 |
| `experimental_longbow_string.html` | Experimental Longbow String | article complet | 2026-11-03 |
| `experimental_mace_haft.html` | Experimental Mace Haft | article complet | 2026-11-03 |
| `experimental_mace_head.html` | Experimental Mace Head | article complet | 2026-11-03 |
| `experimental_nightsword_blade.html` | Experimental Nightsword Blade | article complet | 2026-11-03 |
| `experimental_nightsword_hilt.html` | Experimental Nightsword Hilt | article complet | 2026-11-03 |
| `experimental_pistol_barrel.html` | Experimental Pistol Barrel | article complet | 2026-11-03 |
| `experimental_pistol_frame.html` | Experimental Pistol Frame | article complet | 2026-11-03 |
| `experimental_rifle_barrel.html` | Experimental Rifle Barrel | article complet | 2026-11-03 |
| `experimental_rifle_stock.html` | Experimental Rifle Stock | article complet | 2026-11-03 |
| `experimental_scepter_core.html` | Experimental Scepter Core | article complet | 2026-11-03 |
| `experimental_scepter_rod.html` | Experimental Scepter Rod | article complet | 2026-11-03 |
| `experimental_shield_backing.html` | Experimental Shield Backing | article complet | 2026-11-03 |
| `experimental_shield_boss.html` | Experimental Shield Boss | article complet | 2026-11-03 |
| `experimental_short_bow_stave.html` | Experimental Short Bow Stave | article complet | 2026-11-03 |
| `experimental_short_bow_string.html` | Experimental Short Bow String | article complet | 2026-11-03 |
| `experimental_spear_haft.html` | Experimental Spear Haft | article complet | 2026-11-03 |
| `experimental_spear_head.html` | Experimental Spear Head | article complet | 2026-11-03 |
| `experimental_staff_head.html` | Experimental Staff Head | article complet | 2026-11-03 |
| `experimental_staff_shaft.html` | Experimental Staff Shaft | article complet | 2026-11-03 |
| `experimental_sword_blade.html` | Experimental Sword Blade | article complet | 2026-11-03 |
| `experimental_sword_hilt.html` | Experimental Sword Hilt | article complet | 2026-11-03 |
| `experimental_torch_handle.html` | Experimental Torch Handle | article complet | 2026-11-03 |
| `experimental_torch_head.html` | Experimental Torch Head | article complet | 2026-11-03 |
| `experimental_trident_head.html` | Experimental Trident Head | article complet | 2026-11-03 |
| `experimental_trident_shaft.html` | Experimental Trident Shaft | article complet | 2026-11-03 |
| `experimental_warhorn_mouthpiece.html` | Experimental Warhorn Mouthpiece | article complet | 2026-11-03 |
| `finely_tuned_firing_pin.html` | Finely Tuned Firing Pin | article complet | 2026-11-03 |
| `gift_of_infinity.html` | Gift of Infinity | article complet | 2026-11-03 |
| `gift_of_the_hylek.html` | Gift of the Hylek | article complet | 2026-11-03 |
| `gift_of_the_seas.html` | Gift of the Seas | article complet | 2026-11-03 |
| `glacial_core.html` | Glacial Core | article complet | 2026-11-03 |
| `glimpse.html` | Glimpse | article complet moins « Available prefixes » | 2026-11-03 |
| `glob_of_condensed_spirit_energy.html` | Glob of Condensed Spirit Energy | article complet | 2026-11-03 |
| `gossamer_scrap.html` | Gossamer Scrap | article complet | 2026-11-03 |
| `green_onion.html` | Green Onion | article complet | 2026-11-03 |
| `harpy_feather.html` | Harpy Feather | article complet | 2026-11-03 |
| `honed_axe_blade.html` | Honed Axe Blade | article complet | 2026-11-03 |
| `hunters_short_bow_stave.html` | Hunter's Short-Bow Stave | article complet | 2026-11-03 |
| `hunters_short_bow_string.html` | Hunter's Short-Bow String | article complet | 2026-11-03 |
| `indigo_mushroom.html` | Indigo Mushroom | article complet | 2026-11-03 |
| `jar_of_luminesce_polish.html` | Jar of Luminesce Polish | article complet | 2026-11-03 |
| `jar_of_paint_base.html` | Jar of Paint Base | article complet | 2026-11-03 |
| `karka_shell.html` | Karka Shell | article complet | 2026-11-03 |
| `legendary_underwater_inscription.html` | Legendary Underwater Inscription | article complet | 2026-11-03 |
| `master_maintenance_oil.html` | Master Maintenance Oil | article complet | 2026-11-03 |
| `mist_pendant.html` | Mist Pendant | article complet moins « Available prefixes » | 2026-11-03 |
| `mithril_dagger_blade_requisition.html` | Mithril Dagger Blade Requisition | article complet | 2026-11-03 |
| `mithril_dagger_hilt_requisition.html` | Mithril Dagger Hilt Requisition | article complet | 2026-11-03 |
| `mithril_daysword_blade_requisition.html` | Mithril Daysword Blade Requisition | article complet | 2026-11-03 |
| `mithril_daysword_hilt_requisition.html` | Mithril Daysword Hilt Requisition | article complet | 2026-11-03 |
| `mithril_hammer_head_requisition.html` | Mithril Hammer Head Requisition | article complet | 2026-11-03 |
| `mithril_nightsword_blade_requisition.html` | Mithril Nightsword Blade Requisition | article complet | 2026-11-03 |
| `mithril_nightsword_hilt_requisition.html` | Mithril Nightsword Hilt Requisition | article complet | 2026-11-03 |
| `piece_of_ambrite.html` | Piece of Ambrite | article complet | 2026-11-03 |
| `pouch_of_blue_pigment.html` | Pouch of Blue Pigment | article complet | 2026-11-03 |
| `pouch_of_green_pigment.html` | Pouch of Green Pigment | article complet | 2026-11-03 |
| `pouch_of_orange_pigment.html` | Pouch of Orange Pigment | article complet | 2026-11-03 |
| `pouch_of_purple_pigment.html` | Pouch of Purple Pigment | article complet | 2026-11-03 |
| `pouch_of_red_pigment.html` | Pouch of Red Pigment | article complet | 2026-11-03 |
| `pouch_of_yellow_pigment.html` | Pouch of Yellow Pigment | article complet | 2026-11-03 |
| `prismatic_lodestone.html` | Prismatic Lodestone | article complet | 2026-11-03 |
| `purified_rift_essence.html` | Purified Rift Essence | article complet | 2026-11-03 |
| `purple_potato.html` | Purple Potato | article complet | 2026-11-03 |
| `quiche_of_darkness_vegetable_mix.html` | Quiche of Darkness Vegetable Mix | article complet | 2026-11-03 |
| `raven_statue.html` | Raven Statue | article complet | 2026-11-03 |
| `rice_ball.html` | Rice Ball | article complet | 2026-11-03 |
| `rune_carving_tools.html` | Rune Carving Tools | article complet | 2026-11-03 |
| `sapphire_crystal.html` | Sapphire Crystal | article complet | 2026-11-03 |
| `seaweed.html` | Seaweed | article complet | 2026-11-03 |
| `sheet_of_ambrite.html` | Sheet of Ambrite | article complet | 2026-11-03 |
| `sheet_of_aurillium.html` | Sheet of Aurillium | article complet | 2026-11-03 |
| `sheet_of_coarse_paper.html` | Sheet of Coarse Paper | article complet | 2026-11-03 |
| `sheet_of_quality_paper.html` | Sheet of Quality Paper | article complet | 2026-11-03 |
| `soros_assassin_inscription.html` | Soros' Assassin Inscription | article complet | 2026-11-03 |
| `spinach_leaf.html` | Spinach Leaf | article complet | 2026-11-03 |
| `stonecleavers_valkyrie_inscription.html` | Stonecleaver's Valkyrie Inscription | article complet | 2026-11-03 |
| `sunstone_lump.html` | Sunstone Lump | article complet | 2026-11-03 |
| `sunstone_nugget.html` | Sunstone Nugget | article complet | 2026-11-03 |
| `tarragon_leaves.html` | Tarragon Leaves | article complet | 2026-11-03 |
| `testimony_of_heroics.html` | Testimony of Heroics | article complet | 2026-11-03 |
| `the_art_of_forging_axe_blade_edition.html` | The Art of Forging: Axe Blade Edition | article complet | 2026-11-03 |
| `the_art_of_forging_axe_blade_edition_vol_2.html` | The Art of Forging: Axe Blade Edition Vol. 2 | article complet | 2026-11-03 |
| `the_art_of_forging_dagger_blade_edition.html` | The Art of Forging: Dagger Blade Edition | article complet | 2026-11-03 |
| `the_art_of_forging_dagger_hilt_edition.html` | The Art of Forging: Dagger Hilt Edition | article complet | 2026-11-03 |
| `the_art_of_forging_daysword_blade_edition.html` | The Art of Forging: Daysword Blade Edition | article complet | 2026-11-03 |
| `the_art_of_forging_daysword_hilt_edition.html` | The Art of Forging: Daysword Hilt Edition | article complet | 2026-11-03 |
| `the_art_of_forging_hammer_head_edition.html` | The Art of Forging: Hammer Head Edition | article complet | 2026-11-03 |
| `the_art_of_forging_mace_head_edition.html` | The Art of Forging: Mace Head Edition | article complet | 2026-11-03 |
| `the_art_of_forging_nightsword_blade_edition.html` | The Art of Forging: Nightsword Blade Edition | article complet | 2026-11-03 |
| `the_art_of_forging_nightsword_hilt_edition.html` | The Art of Forging: Nightsword Hilt Edition | article complet | 2026-11-03 |
| `the_art_of_forging_pistol_barrel_edition.html` | The Art of Forging: Pistol Barrel Edition | article complet | 2026-11-03 |
| `the_art_of_forging_pistol_barrel_edition_vol_2.html` | The Art of Forging: Pistol Barrel Edition Vol. 2 | article complet | 2026-11-03 |
| `the_art_of_forging_rifle_barrel_edition.html` | The Art of Forging: Rifle Barrel Edition | article complet | 2026-11-03 |
| `the_art_of_forging_shield_backing_edition.html` | The Art of Forging: Shield Backing Edition | article complet | 2026-11-03 |
| `the_art_of_forging_shield_boss_edition.html` | The Art of Forging: Shield Boss Edition | article complet | 2026-11-03 |
| `the_art_of_forging_sword_blade_edition.html` | The Art of Forging: Sword Blade Edition | article complet | 2026-11-03 |
| `the_art_of_forging_sword_hilt_edition.html` | The Art of Forging: Sword Hilt Edition | article complet | 2026-11-03 |
| `the_art_of_forging_torch_head_edition.html` | The Art of Forging: Torch Head Edition | article complet | 2026-11-03 |
| `the_art_of_forging_warhorn_mouthpiece_edition.html` | The Art of Forging: Warhorn Mouthpiece Edition | article complet | 2026-11-03 |
| `the_art_of_tanning_longbow_string_edition.html` | The Art of Tanning: Longbow String Edition | article complet | 2026-11-03 |
| `the_art_of_tanning_short_bow_string_edition.html` | The Art of Tanning: Short Bow String Edition | article complet | 2026-11-03 |
| `the_art_of_tanning_short_bow_string_edition_vol_2.html` | The Art of Tanning: Short-Bow String Edition Vol. 2 | article complet | 2026-11-03 |
| `the_art_of_woodworking_axe_haft_edition.html` | The Art of Woodworking: Axe Haft Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_focus_casing_edition.html` | The Art of Woodworking: Focus Casing Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_focus_core_edition.html` | The Art of Woodworking: Focus Core Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_hammer_haft_edition.html` | The Art of Woodworking: Hammer Haft Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_horn_edition.html` | The Art of Woodworking: Horn Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_longbow_stave_edition.html` | The Art of Woodworking: Longbow Stave Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_mace_haft_edition.html` | The Art of Woodworking: Mace Haft Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_pistol_frame_edition.html` | The Art of Woodworking: Pistol Frame Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_pistol_frame_edition_vol_2.html` | The Art of Woodworking: Pistol Frame Edition Vol. 2 | article complet | 2026-11-03 |
| `the_art_of_woodworking_rifle_stock_edition.html` | The Art of Woodworking: Rifle Stock Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_scepter_core_edition.html` | The Art of Woodworking: Scepter Core Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_scepter_rod_edition.html` | The Art of Woodworking: Scepter Rod Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_short_bow_stave_edition.html` | The Art of Woodworking: Short Bow Stave Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_short_bow_stave_edition_vol_2.html` | The Art of Woodworking: Short-Bow Stave Edition Vol. 2 | article complet | 2026-11-03 |
| `the_art_of_woodworking_staff_head_edition.html` | The Art of Woodworking: Staff Head Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_staff_head_edition_vol_2.html` | The Art of Woodworking: Staff Head Edition Vol. 2 | article complet | 2026-11-03 |
| `the_art_of_woodworking_staff_shaft_edition.html` | The Art of Woodworking: Staff Shaft Edition | article complet | 2026-11-03 |
| `the_art_of_woodworking_staff_shaft_edition_vol_2.html` | The Art of Woodworking: Staff Shaft Edition Vol. 2 | article complet | 2026-11-03 |
| `the_art_of_woodworking_torch_handle_edition.html` | The Art of Woodworking: Torch Handle Edition | article complet | 2026-11-03 |
| `thick_longbow_string_requisition.html` | Thick Longbow String Requisition | article complet | 2026-11-03 |
| `thick_short_bow_string_requisition.html` | Thick Short Bow String Requisition | article complet | 2026-11-03 |
| `tigers_eye_pebble.html` | Tiger's Eye Pebble | article complet | 2026-11-03 |
| `valkyrie_orichalcum_imbued_inscription.html` | Valkyrie Orichalcum Imbued Inscription | article complet | 2026-11-03 |
| `vial_of_cadmium_salts.html` | Vial of Cadmium Salts | article complet | 2026-11-03 |
| `visage_of_champawat.html` | Visage of Champawat | article complet | 2026-11-03 |
| `visage_of_chuka.html` | Visage of Chuka | article complet | 2026-11-03 |
| `weighted_axe_haft.html` | Weighted Axe Haft | article complet | 2026-11-03 |
| `basic_axe_requisition.html` | Basic Axe Requisition | article complet | 2026-11-03 |
| `fruit_of_the_shadow.html` | Fruit of the Shadow | article complet | 2026-11-03 |
| `pile_of_glittering_dust.html` | Pile of Glittering Dust | article complet | 2026-11-03 |
| `sapphire_shard.html` | Sapphire Shard | article complet | 2026-11-03 |
| `the_art_of_woodworking_axe_haft_edition_vol_2.html` | The Art of Woodworking: Axe Haft Edition Vol. 2 | article complet | 2026-11-03 |
| `alliance_field_quartermaster.html` | Alliance Field Quartermaster | article complet | 2026-11-04 |
| `ancient_focus_casing.html` | Ancient Focus Casing | article complet | 2026-11-04 |
| `ancient_focus_core.html` | Ancient Focus Core | article complet | 2026-11-04 |
| `ancient_longbow_stave.html` | Ancient Longbow Stave | article complet | 2026-11-04 |
| `ancient_pistol_frame.html` | Ancient Pistol Frame | article complet | 2026-11-04 |
| `ancient_rifle_stock.html` | Ancient Rifle Stock | article complet | 2026-11-04 |
| `ancient_scepter_core.html` | Ancient Scepter Core | article complet | 2026-11-04 |
| `ancient_scepter_rod.html` | Ancient Scepter Rod | article complet | 2026-11-04 |
| `ancient_short_bow_stave.html` | Ancient Short-Bow Stave | article complet | 2026-11-04 |
| `ancient_staff_head.html` | Ancient Staff Head | article complet | 2026-11-04 |
| `ancient_staff_shaft.html` | Ancient Staff Shaft | article complet | 2026-11-04 |
| `ancient_torch_handle.html` | Ancient Torch Handle | article complet | 2026-11-04 |
| `basic_elder_focus.html` | Basic Elder Focus | article complet | 2026-11-04 |
| `basic_elder_longbow.html` | Basic Elder Longbow | article complet | 2026-11-04 |
| `basic_elder_short_bow.html` | Basic Elder Short Bow | article complet | 2026-11-04 |
| `basic_elder_staff.html` | Basic Elder Staff | article complet | 2026-11-04 |
| `basic_elder_wood_warhorn.html` | Basic Elder Wood Warhorn | article complet | 2026-11-04 |
| `basic_mithril_axe.html` | Basic Mithril Axe | article complet | 2026-11-04 |
| `basic_mithril_dagger.html` | Basic Mithril Dagger | article complet | 2026-11-04 |
| `basic_mithril_greatsword.html` | Basic Mithril Greatsword | article complet | 2026-11-04 |
| `basic_mithril_hammer.html` | Basic Mithril Hammer | article complet | 2026-11-04 |
| `basic_mithril_mace.html` | Basic Mithril Mace | article complet | 2026-11-04 |
| `basic_mithril_pistol.html` | Basic Mithril Pistol | article complet | 2026-11-04 |
| `basic_mithril_rifle.html` | Basic Mithril Rifle | article complet | 2026-11-04 |
| `basic_mithril_sword.html` | Basic Mithril Sword | article complet | 2026-11-04 |
| `bronze_axe_blade.html` | Bronze Axe Blade | article complet | 2026-11-04 |
| `bronze_dagger_blade.html` | Bronze Dagger Blade | article complet | 2026-11-04 |
| `bronze_dagger_hilt.html` | Bronze Dagger Hilt | article complet | 2026-11-04 |
| `bronze_greatsword_blade.html` | Bronze Greatsword Blade | article complet | 2026-11-04 |
| `bronze_greatsword_hilt.html` | Bronze Greatsword Hilt | article complet | 2026-11-04 |
| `bronze_hammer_head.html` | Bronze Hammer Head | article complet | 2026-11-04 |
| `bronze_horn.html` | Bronze Horn | article complet | 2026-11-04 |
| `bronze_mace_head.html` | Bronze Mace Head | article complet | 2026-11-04 |
| `bronze_pistol_barrel.html` | Bronze Pistol Barrel | article complet | 2026-11-04 |
| `bronze_rifle_barrel.html` | Bronze Rifle Barrel | article complet | 2026-11-04 |
| `bronze_shield_backing.html` | Bronze Shield Backing | article complet | 2026-11-04 |
| `bronze_shield_boss.html` | Bronze Shield Boss | article complet | 2026-11-04 |
| `bronze_sword_blade.html` | Bronze Sword Blade | article complet | 2026-11-04 |
| `bronze_sword_hilt.html` | Bronze Sword Hilt | article complet | 2026-11-04 |
| `bronze_torch_head.html` | Bronze Torch Head | article complet | 2026-11-04 |
| `bronze_warhorn_mouthpiece.html` | Bronze Warhorn Mouthpiece | article complet | 2026-11-04 |
| `coarse_string.html` | Coarse String | article complet | 2026-11-04 |
| `cook_huelic.html` | Cook Huelic | article complet | 2026-11-04 |
| `darksteel_axe_blade.html` | Darksteel Axe Blade | article complet | 2026-11-04 |
| `darksteel_dagger_blade.html` | Darksteel Dagger Blade | article complet | 2026-11-04 |
| `darksteel_dagger_hilt.html` | Darksteel Dagger Hilt | article complet | 2026-11-04 |
| `darksteel_greatsword_blade.html` | Darksteel Greatsword Blade | article complet | 2026-11-04 |
| `darksteel_greatsword_hilt.html` | Darksteel Greatsword Hilt | article complet | 2026-11-04 |
| `darksteel_hammer_head.html` | Darksteel Hammer Head | article complet | 2026-11-04 |
| `darksteel_horn.html` | Darksteel Horn | article complet | 2026-11-04 |
| `darksteel_mace_head.html` | Darksteel Mace Head | article complet | 2026-11-04 |
| `darksteel_pistol_barrel.html` | Darksteel Pistol Barrel | article complet | 2026-11-04 |
| `darksteel_rifle_barrel.html` | Darksteel Rifle Barrel | article complet | 2026-11-04 |
| `darksteel_shield_backing.html` | Darksteel Shield Backing | article complet | 2026-11-04 |
| `darksteel_shield_boss.html` | Darksteel Shield Boss | article complet | 2026-11-04 |
| `darksteel_sword_blade.html` | Darksteel Sword Blade | article complet | 2026-11-04 |
| `darksteel_sword_hilt.html` | Darksteel Sword Hilt | article complet | 2026-11-04 |
| `darksteel_torch_head.html` | Darksteel Torch Head | article complet | 2026-11-04 |
| `darksteel_warhorn_mouthpiece.html` | Darksteel Warhorn Mouthpiece | article complet | 2026-11-04 |
| `dragonfly_steaks.html` | Dragonfly Steaks | article complet | 2026-11-04 |
| `elder_focus_casing.html` | Elder Focus Casing | article complet | 2026-11-04 |
| `elder_focus_core.html` | Elder Focus Core | article complet | 2026-11-04 |
| `elder_longbow_stave.html` | Elder Longbow Stave | article complet | 2026-11-04 |
| `elder_pistol_frame.html` | Elder Pistol Frame | article complet | 2026-11-04 |
| `elder_rifle_stock.html` | Elder Rifle Stock | article complet | 2026-11-04 |
| `elder_scepter_core.html` | Elder Scepter Core | article complet | 2026-11-04 |
| `elder_scepter_rod.html` | Elder Scepter Rod | article complet | 2026-11-04 |
| `elder_short_bow_stave.html` | Elder Short-Bow Stave | article complet | 2026-11-04 |
| `elder_staff_head.html` | Elder Staff Head | article complet | 2026-11-04 |
| `elder_staff_shaft.html` | Elder Staff Shaft | article complet | 2026-11-04 |
| `elder_torch_handle.html` | Elder Torch Handle | article complet | 2026-11-04 |
| `forge_guards_medium_boots.html` | Forge Guard's Medium Boots | article complet moins « Available prefixes » | 2026-11-04 |
| `forge_guards_medium_cuirass.html` | Forge Guard's Medium Cuirass | article complet moins « Available prefixes » | 2026-11-04 |
| `forge_guards_medium_gloves.html` | Forge Guard's Medium Gloves | article complet moins « Available prefixes » | 2026-11-04 |
| `forge_guards_medium_helmet.html` | Forge Guard's Medium Helmet | article complet moins « Available prefixes » | 2026-11-04 |
| `forge_guards_medium_leggings.html` | Forge Guard's Medium Leggings | article complet moins « Available prefixes » | 2026-11-04 |
| `forge_guards_medium_pauldron.html` | Forge Guard's Medium Pauldron | article complet moins « Available prefixes » | 2026-11-04 |
| `glimmering_resin_axe.html` | Glimmering Resin Axe | article complet | 2026-11-04 |
| `glimmering_resin_dagger.html` | Glimmering Resin Dagger | article complet | 2026-11-04 |
| `glimmering_resin_focus.html` | Glimmering Resin Focus | article complet | 2026-11-04 |
| `glimmering_resin_greatsword.html` | Glimmering Resin Greatsword | article complet | 2026-11-04 |
| `glimmering_resin_hammer.html` | Glimmering Resin Hammer | article complet | 2026-11-04 |
| `glimmering_resin_longbow.html` | Glimmering Resin Longbow | article complet | 2026-11-04 |
| `glimmering_resin_mace.html` | Glimmering Resin Mace | article complet | 2026-11-04 |
| `glimmering_resin_pistol.html` | Glimmering Resin Pistol | article complet | 2026-11-04 |
| `glimmering_resin_rifle.html` | Glimmering Resin Rifle | article complet | 2026-11-04 |
| `glimmering_resin_scepter.html` | Glimmering Resin Scepter | article complet | 2026-11-04 |
| `glimmering_resin_shield.html` | Glimmering Resin Shield | article complet | 2026-11-04 |
| `glimmering_resin_short_bow.html` | Glimmering Resin Short Bow | article complet | 2026-11-04 |
| `glimmering_resin_spear.html` | Glimmering Resin Spear | article complet | 2026-11-04 |
| `glimmering_resin_staff.html` | Glimmering Resin Staff | article complet | 2026-11-04 |
| `glimmering_resin_sword.html` | Glimmering Resin Sword | article complet | 2026-11-04 |
| `glimmering_resin_torch.html` | Glimmering Resin Torch | article complet | 2026-11-04 |
| `glimmering_resin_warhorn.html` | Glimmering Resin Warhorn | article complet | 2026-11-04 |
| `green_focus_casing.html` | Green Focus Casing | article complet | 2026-11-04 |
| `green_focus_core.html` | Green Focus Core | article complet | 2026-11-04 |
| `green_longbow_stave.html` | Green Longbow Stave | article complet | 2026-11-04 |
| `green_pistol_frame.html` | Green Pistol Frame | article complet | 2026-11-04 |
| `green_rifle_stock.html` | Green Rifle Stock | article complet | 2026-11-04 |
| `green_scepter_core.html` | Green Scepter Core | article complet | 2026-11-04 |
| `green_scepter_rod.html` | Green Scepter Rod | article complet | 2026-11-04 |
| `green_short_bow_stave.html` | Green Short-Bow Stave | article complet | 2026-11-04 |
| `green_staff_head.html` | Green Staff Head | article complet | 2026-11-04 |
| `green_staff_shaft.html` | Green Staff Shaft | article complet | 2026-11-04 |
| `green_torch_handle.html` | Green Torch Handle | article complet | 2026-11-04 |
| `hard_focus_casing.html` | Hard Focus Casing | article complet | 2026-11-04 |
| `hard_focus_core.html` | Hard Focus Core | article complet | 2026-11-04 |
| `hard_longbow_stave.html` | Hard Longbow Stave | article complet | 2026-11-04 |
| `hard_pistol_frame.html` | Hard Pistol Frame | article complet | 2026-11-04 |
| `hard_rifle_stock.html` | Hard Rifle Stock | article complet | 2026-11-04 |
| `hard_scepter_core.html` | Hard Scepter Core | article complet | 2026-11-04 |
| `hard_scepter_rod.html` | Hard Scepter Rod | article complet | 2026-11-04 |
| `hard_short_bow_stave.html` | Hard Short-Bow Stave | article complet | 2026-11-04 |
| `hard_staff_head.html` | Hard Staff Head | article complet | 2026-11-04 |
| `hard_staff_shaft.html` | Hard Staff Shaft | article complet | 2026-11-04 |
| `hard_torch_handle.html` | Hard Torch Handle | article complet | 2026-11-04 |
| `hardened_string.html` | Hardened String | article complet | 2026-11-04 |
| `iron_axe_blade.html` | Iron Axe Blade | article complet | 2026-11-04 |
| `iron_dagger_blade.html` | Iron Dagger Blade | article complet | 2026-11-04 |
| `iron_dagger_hilt.html` | Iron Dagger Hilt | article complet | 2026-11-04 |
| `iron_greatsword_blade.html` | Iron Greatsword Blade | article complet | 2026-11-04 |
| `iron_greatsword_hilt.html` | Iron Greatsword Hilt | article complet | 2026-11-04 |
| `iron_hammer_head.html` | Iron Hammer Head | article complet | 2026-11-04 |
| `iron_horn.html` | Iron Horn | article complet | 2026-11-04 |
| `iron_mace_head.html` | Iron Mace Head | article complet | 2026-11-04 |
| `iron_pistol_barrel.html` | Iron Pistol Barrel | article complet | 2026-11-04 |
| `iron_rifle_barrel.html` | Iron Rifle Barrel | article complet | 2026-11-04 |
| `iron_shield_backing.html` | Iron Shield Backing | article complet | 2026-11-04 |
| `iron_shield_boss.html` | Iron Shield Boss | article complet | 2026-11-04 |
| `iron_sword_blade.html` | Iron Sword Blade | article complet | 2026-11-04 |
| `iron_sword_hilt.html` | Iron Sword Hilt | article complet | 2026-11-04 |
| `iron_torch_head.html` | Iron Torch Head | article complet | 2026-11-04 |
| `iron_warhorn_mouthpiece.html` | Iron Warhorn Mouthpiece | article complet | 2026-11-04 |
| `itzel_spirit_poison.html` | Itzel Spirit Poison | article complet | 2026-11-04 |
| `large_ancient_haft.html` | Large Ancient Haft | article complet | 2026-11-04 |
| `large_elder_haft.html` | Large Elder Haft | article complet | 2026-11-04 |
| `large_green_haft.html` | Large Green Haft | article complet | 2026-11-04 |
| `large_hard_haft.html` | Large Hard Haft | article complet | 2026-11-04 |
| `large_seasoned_haft.html` | Large Seasoned Haft | article complet | 2026-11-04 |
| `large_soft_haft.html` | Large Soft Haft | article complet | 2026-11-04 |
| `mithril_axe_blade.html` | Mithril Axe Blade | article complet | 2026-11-04 |
| `mithril_dagger_blade.html` | Mithril Dagger Blade | article complet | 2026-11-04 |
| `mithril_dagger_hilt.html` | Mithril Dagger Hilt | article complet | 2026-11-04 |
| `mithril_greatsword_blade.html` | Mithril Greatsword Blade | article complet | 2026-11-04 |
| `mithril_greatsword_hilt.html` | Mithril Greatsword Hilt | article complet | 2026-11-04 |
| `mithril_hammer_head.html` | Mithril Hammer Head | article complet | 2026-11-04 |
| `mithril_horn.html` | Mithril Horn | article complet | 2026-11-04 |
| `mithril_mace_head.html` | Mithril Mace Head | article complet | 2026-11-04 |
| `mithril_pistol_barrel.html` | Mithril Pistol Barrel | article complet | 2026-11-04 |
| `mithril_rifle_barrel.html` | Mithril Rifle Barrel | article complet | 2026-11-04 |
| `mithril_shield_backing.html` | Mithril Shield Backing | article complet | 2026-11-04 |
| `mithril_shield_boss.html` | Mithril Shield Boss | article complet | 2026-11-04 |
| `mithril_sword_blade.html` | Mithril Sword Blade | article complet | 2026-11-04 |
| `mithril_sword_hilt.html` | Mithril Sword Hilt | article complet | 2026-11-04 |
| `mithril_torch_head.html` | Mithril Torch Head | article complet | 2026-11-04 |
| `mithril_warhorn_mouthpiece.html` | Mithril Warhorn Mouthpiece | article complet | 2026-11-04 |
| `orichalcum_axe_blade.html` | Orichalcum Axe Blade | article complet | 2026-11-04 |
| `orichalcum_dagger_blade.html` | Orichalcum Dagger Blade | article complet | 2026-11-04 |
| `orichalcum_dagger_hilt.html` | Orichalcum Dagger Hilt | article complet | 2026-11-04 |
| `orichalcum_greatsword_blade.html` | Orichalcum Greatsword Blade | article complet | 2026-11-04 |
| `orichalcum_greatsword_hilt.html` | Orichalcum Greatsword Hilt | article complet | 2026-11-04 |
| `orichalcum_hammer_head.html` | Orichalcum Hammer Head | article complet | 2026-11-04 |
| `orichalcum_horn.html` | Orichalcum Horn | article complet | 2026-11-04 |
| `orichalcum_mace_head.html` | Orichalcum Mace Head | article complet | 2026-11-04 |
| `orichalcum_pistol_barrel.html` | Orichalcum Pistol Barrel | article complet | 2026-11-04 |
| `orichalcum_rifle_barrel.html` | Orichalcum Rifle Barrel | article complet | 2026-11-04 |
| `orichalcum_shield_backing.html` | Orichalcum Shield Backing | article complet | 2026-11-04 |
| `orichalcum_shield_boss.html` | Orichalcum Shield Boss | article complet | 2026-11-04 |
| `orichalcum_sword_blade.html` | Orichalcum Sword Blade | article complet | 2026-11-04 |
| `orichalcum_sword_hilt.html` | Orichalcum Sword Hilt | article complet | 2026-11-04 |
| `orichalcum_torch_head.html` | Orichalcum Torch Head | article complet | 2026-11-04 |
| `orichalcum_warhorn_mouthpiece.html` | Orichalcum Warhorn Mouthpiece | article complet | 2026-11-04 |
| `polished_aurillium.html` | Polished Aurillium | article complet | 2026-11-04 |
| `rawhide_string.html` | Rawhide String | article complet | 2026-11-04 |
| `rugged_string.html` | Rugged String | article complet | 2026-11-04 |
| `seasoned_focus_casing.html` | Seasoned Focus Casing | article complet | 2026-11-04 |
| `seasoned_focus_core.html` | Seasoned Focus Core | article complet | 2026-11-04 |
| `seasoned_longbow_stave.html` | Seasoned Longbow Stave | article complet | 2026-11-04 |
| `seasoned_pistol_frame.html` | Seasoned Pistol Frame | article complet | 2026-11-04 |
| `seasoned_rifle_stock.html` | Seasoned Rifle Stock | article complet | 2026-11-04 |
| `seasoned_scepter_core.html` | Seasoned Scepter Core | article complet | 2026-11-04 |
| `seasoned_scepter_rod.html` | Seasoned Scepter Rod | article complet | 2026-11-04 |
| `seasoned_short_bow_stave.html` | Seasoned Short-Bow Stave | article complet | 2026-11-04 |
| `seasoned_staff_head.html` | Seasoned Staff Head | article complet | 2026-11-04 |
| `seasoned_staff_shaft.html` | Seasoned Staff Shaft | article complet | 2026-11-04 |
| `seasoned_torch_handle.html` | Seasoned Torch Handle | article complet | 2026-11-04 |
| `small_ancient_haft.html` | Small Ancient Haft | article complet | 2026-11-04 |
| `small_elder_haft.html` | Small Elder Haft | article complet | 2026-11-04 |
| `small_green_haft.html` | Small Green Haft | article complet | 2026-11-04 |
| `small_hard_haft.html` | Small Hard Haft | article complet | 2026-11-04 |
| `small_seasoned_haft.html` | Small Seasoned Haft | article complet | 2026-11-04 |
| `small_soft_haft.html` | Small Soft Haft | article complet | 2026-11-04 |
| `soft_focus_casing.html` | Soft Focus Casing | article complet | 2026-11-04 |
| `soft_focus_core.html` | Soft Focus Core | article complet | 2026-11-04 |
| `soft_longbow_stave.html` | Soft Longbow Stave | article complet | 2026-11-04 |
| `soft_pistol_frame.html` | Soft Pistol Frame | article complet | 2026-11-04 |
| `soft_rifle_stock.html` | Soft Rifle Stock | article complet | 2026-11-04 |
| `soft_scepter_core.html` | Soft Scepter Core | article complet | 2026-11-04 |
| `soft_scepter_rod.html` | Soft Scepter Rod | article complet | 2026-11-04 |
| `soft_short_bow_stave.html` | Soft Short-Bow Stave | article complet | 2026-11-04 |
| `soft_staff_head.html` | Soft Staff Head | article complet | 2026-11-04 |
| `soft_staff_shaft.html` | Soft Staff Shaft | article complet | 2026-11-04 |
| `soft_torch_handle.html` | Soft Torch Handle | article complet | 2026-11-04 |
| `steel_axe_blade.html` | Steel Axe Blade | article complet | 2026-11-04 |
| `steel_dagger_blade.html` | Steel Dagger Blade | article complet | 2026-11-04 |
| `steel_dagger_hilt.html` | Steel Dagger Hilt | article complet | 2026-11-04 |
| `steel_greatsword_blade.html` | Steel Greatsword Blade | article complet | 2026-11-04 |
| `steel_greatsword_hilt.html` | Steel Greatsword Hilt | article complet | 2026-11-04 |
| `steel_hammer_head.html` | Steel Hammer Head | article complet | 2026-11-04 |
| `steel_horn.html` | Steel Horn | article complet | 2026-11-04 |
| `steel_mace_head.html` | Steel Mace Head | article complet | 2026-11-04 |
| `steel_pistol_barrel.html` | Steel Pistol Barrel | article complet | 2026-11-04 |
| `steel_rifle_barrel.html` | Steel Rifle Barrel | article complet | 2026-11-04 |
| `steel_shield_backing.html` | Steel Shield Backing | article complet | 2026-11-04 |
| `steel_shield_boss.html` | Steel Shield Boss | article complet | 2026-11-04 |
| `steel_sword_blade.html` | Steel Sword Blade | article complet | 2026-11-04 |
| `steel_sword_hilt.html` | Steel Sword Hilt | article complet | 2026-11-04 |
| `steel_torch_head.html` | Steel Torch Head | article complet | 2026-11-04 |
| `steel_warhorn_mouthpiece.html` | Steel Warhorn Mouthpiece | article complet | 2026-11-04 |
| `thin_string.html` | Thin String | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_axe.html` | Berserker's Glimmering Resin Axe | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_dagger.html` | Berserker's Glimmering Resin Dagger | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_focus.html` | Berserker's Glimmering Resin Focus | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_greatsword.html` | Berserker's Glimmering Resin Greatsword | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_hammer.html` | Berserker's Glimmering Resin Hammer | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_longbow.html` | Berserker's Glimmering Resin Longbow | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_mace.html` | Berserker's Glimmering Resin Mace | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_pistol.html` | Berserker's Glimmering Resin Pistol | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_rifle.html` | Berserker's Glimmering Resin Rifle | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_scepter.html` | Berserker's Glimmering Resin Scepter | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_shield.html` | Berserker's Glimmering Resin Shield | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_short_bow.html` | Berserker's Glimmering Resin Short Bow | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_spear.html` | Berserker's Glimmering Resin Spear | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_staff.html` | Berserker's Glimmering Resin Staff | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_sword.html` | Berserker's Glimmering Resin Sword | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_torch.html` | Berserker's Glimmering Resin Torch | article complet | 2026-11-04 |
| `berserkers_glimmering_resin_warhorn.html` | Berserker's Glimmering Resin Warhorn | article complet | 2026-11-04 |
| `forge_guards_armor_box.html` | Forge Guard's Armor Box | article complet | 2026-11-04 |
| `glimmering_resin_weapons.html` | Glimmering Resin weapons | article complet | 2026-11-04 |
| `alembic_apparatus.html` | Alembic Apparatus | article complet | 2026-11-04 |
| `crystalline_heart.html` | Crystalline Heart | article complet | 2026-11-04 |
| `sawgill_mushroom.html` | Sawgill Mushroom | article complet | 2026-11-04 |
| `updated_record_of_jokos_deeds.html` | Updated Record of Joko's Deeds | article complet | 2026-11-04 |
| `legendary_insight.html` | Legendary Insight | article complet | 2026-11-04 |
| `forager_hitkiti.html` | Forager Hitkiti | article complet | 2026-11-05 |
| `harpy_feathers_consumable.html` | Harpy Feathers (consumable) | article complet | 2026-11-05 |
| `recollection_of_the_bearkins_adversaries.html` | Recollection of the Bearkin's Adversaries | article complet | 2026-11-05 |
| `recollection_of_the_bearkins_hunts.html` | Recollection of the Bearkin's Hunts | article complet | 2026-11-05 |
| `recollection_of_the_bearkins_victories.html` | Recollection of the Bearkin's Victories | article complet | 2026-11-05 |
| `elenas_kitty.html` | Elena's Kitty | article complet | 2026-11-05 |
| `vigil_cat_sitter.html` | Vigil Cat Sitter | article complet | 2026-11-05 |
| `kodan_cache_key.html` | Kodan Cache Key | article complet | 2026-11-05 |
| `lowland_expertise.html` | Lowland Expertise | article complet | 2026-11-05 |
| `major_kodan_cache.html` | Major Kodan Cache | article complet | 2026-11-05 |
| `mursaat_ruins_cache.html` | Mursaat Ruins Cache | article complet | 2026-11-05 |
| `bava_nisos_commanders_choice_chest.html` | Bava Nisos: Commander's Choice Chest | article complet | 2026-11-05 |
| `detected_treasure.html` | Detected Treasure | article complet | 2026-11-05 |
| `locked_mythical_kodan_cache.html` | Locked Mythical Kodan Cache | article complet | 2026-11-05 |
| `mythical_kodan_cache.html` | Mythical Kodan Cache | article complet | 2026-11-05 |
| `a_bouquet_for_rosewood.html` | A Bouquet for Rosewood | article complet | 2026-11-09 |
| `ancient_hollow_propagation.html` | Ancient Hollow Propagation | article complet | 2026-11-09 |
| `ancient_orrian_urn.html` | Ancient Orrian Urn | article complet | 2026-11-09 |
| `ancient_spring_water_sample.html` | Ancient Spring Water Sample | article complet | 2026-11-09 |
| `arctic_jellyfish_stinger.html` | Arctic Jellyfish Stinger | article complet | 2026-11-09 |
| `azabe_qabar_gravestone_rubbing.html` | Azabe Qabar Gravestone Rubbing | article complet | 2026-11-09 |
| `beautiful_black_crocus.html` | Beautiful Black Crocus | article complet | 2026-11-09 |
| `bioluminescent_wreckage_sample.html` | Bioluminescent Wreckage Sample | article complet | 2026-11-09 |
| `blazeridge_defender.html` | Blazeridge Defender | article complet | 2026-11-09 |
| `bloody_bills_plunge.html` | Bloody Bill's Plunge | article complet | 2026-11-09 |
| `blue_ice_shavings.html` | Blue Ice Shavings | article complet | 2026-11-09 |
| `bottle_of_anguish_empty.html` | Bottle of Anguish (Empty) | article complet | 2026-11-09 |
| `bottle_of_anguish_filled.html` | Bottle of Anguish (Filled) | article complet | 2026-11-09 |
| `bottle_of_contempt_empty.html` | Bottle of Contempt (Empty) | article complet | 2026-11-09 |
| `bottle_of_contempt_filled.html` | Bottle of Contempt (Filled) | article complet | 2026-11-09 |
| `bottle_of_excitement_empty.html` | Bottle of Excitement (Empty) | article complet | 2026-11-09 |
| `bottle_of_fear_empty.html` | Bottle of Fear (Empty) | article complet | 2026-11-09 |
| `bottle_of_inquest_energy.html` | Bottle of Inquest Energy | article complet | 2026-11-09 |
| `bottle_of_joy_empty.html` | Bottle of Joy (Empty) | article complet | 2026-11-09 |
| `bottle_of_joy_filled.html` | Bottle of Joy (Filled) | article complet | 2026-11-09 |
| `bottle_of_rage_empty.html` | Bottle of Rage (Empty) | article complet | 2026-11-09 |
| `bottle_of_rage_filled.html` | Bottle of Rage (Filled) | article complet | 2026-11-09 |
| `bottle_of_shame_empty.html` | Bottle of Shame (Empty) | article complet | 2026-11-09 |
| `bottle_of_shame_filled.html` | Bottle of Shame (Filled) | article complet | 2026-11-09 |
| `bottle_of_zephyrite_lightning.html` | Bottle of Zephyrite Lightning | article complet | 2026-11-09 |
| `bramble_pass_water_sample.html` | Bramble Pass Water Sample | article complet | 2026-11-09 |
| `bring_the_ancient_svanir_relic_to_rest.html` | Bring the Ancient Svanir Relic to Rest | article complet | 2026-11-09 |
| `burn_a_fireheart_rise_black_bear.html` | Burn a Fireheart Rise Black Bear | article complet | 2026-11-09 |
| `burn_a_fireheart_rise_marmox.html` | Burn a Fireheart Rise Marmox | article complet | 2026-11-09 |
| `burn_a_fireheart_rise_moose.html` | Burn a Fireheart Rise Moose | article complet | 2026-11-09 |
| `burn_a_fireheart_rise_oakheart.html` | Burn a Fireheart Rise Oakheart | article complet | 2026-11-09 |
| `burn_a_fireheart_rise_tar_elemental.html` | Burn a Fireheart Rise Tar Elemental | article complet | 2026-11-09 |
| `burn_a_frostgorge_alpine_stalker.html` | Burn a Frostgorge Alpine Stalker | article complet | 2026-11-09 |
| `burn_a_frostgorge_arctodus.html` | Burn a Frostgorge Arctodus | article complet | 2026-11-09 |
| `burn_a_frostgorge_eagle_griffon.html` | Burn a Frostgorge Eagle Griffon | article complet | 2026-11-09 |
| `burn_a_frostgorge_longhorn.html` | Burn a Frostgorge Longhorn | article complet | 2026-11-09 |
| `burn_a_harathi_hinterlands_bear.html` | Burn a Harathi Hinterlands Bear | article complet | 2026-11-09 |
| `burn_a_harathi_hinterlands_eagle_griffon.html` | Burn a Harathi Hinterlands Eagle Griffon | article complet | 2026-11-09 |
| `burn_a_harathi_hinterlands_freshwater_crab.html` | Burn a Harathi Hinterlands Freshwater Crab | article complet | 2026-11-09 |
| `burn_a_harathi_hinterlands_longhorn.html` | Burn a Harathi Hinterlands Longhorn | article complet | 2026-11-09 |
| `burn_a_mount_maelstrom_firefly.html` | Burn a Mount Maelstrom Firefly | article complet | 2026-11-09 |
| `burn_a_mount_maelstrom_jungle_spider.html` | Burn a Mount Maelstrom Jungle Spider | article complet | 2026-11-09 |
| `burn_a_mount_maelstrom_mossheart.html` | Burn a Mount Maelstrom Mossheart | article complet | 2026-11-09 |
| `burrissons_ditty.html` | Burrisson's Ditty | article complet | 2026-11-09 |
| `cereboth_falls_water_sample.html` | Cereboth Falls Water Sample | article complet | 2026-11-09 |
| `cereboths_darkness.html` | Cereboth's Darkness | article complet | 2026-11-09 |
| `cleansing_light.html` | Cleansing Light | article complet | 2026-11-09 |
| `clear_the_temple.html` | Clear the Temple | article complet | 2026-11-09 |
| `combustive_substance.html` | Combustive Substance | article complet | 2026-11-09 |
| `convergence_trophy.html` | Convergence (trophy) | article complet | 2026-11-09 |
| `corpse_burning.html` | Corpse Burning | article complet | 2026-11-09 |
| `deadly_nightshade.html` | Deadly Nightshade | article complet | 2026-11-09 |
| `deer_pelt.html` | Deer Pelt | article complet | 2026-11-09 |
| `desert_oasis_sample.html` | Desert Oasis Sample | article complet | 2026-11-09 |
| `destroyer_light.html` | Destroyer Light | article complet | 2026-11-09 |
| `dreamy_water_sample.html` | Dreamy Water Sample | article complet | 2026-11-09 |
| `dwarven_pottery_shard.html` | Dwarven Pottery Shard | article complet | 2026-11-09 |
| `eirs_advice.html` | Eir's Advice | article complet | 2026-11-09 |
| `fellmyst_falls_water_sample.html` | Fellmyst Falls Water Sample | article complet | 2026-11-09 |
| `field_notes_on_wrecked_memorials.html` | Field Notes on Wrecked Memorials | article complet | 2026-11-09 |
| `filtered_honey.html` | Filtered Honey | article complet | 2026-11-09 |
| `fireheart_living_ice.html` | Fireheart Living Ice | article complet | 2026-11-09 |
| `fishers_beach_bend_animus.html` | Fisher's Beach Bend Animus | article complet | 2026-11-09 |
| `flame_effigy_embers.html` | Flame Effigy Embers | article complet | 2026-11-09 |
| `flight_lessons_out_of_the_tree.html` | Flight Lessons: Out of the Tree | article complet | 2026-11-09 |
| `flooded_castavall_animus.html` | Flooded Castavall Animus | article complet | 2026-11-09 |
| `forgotten_treatment.html` | Forgotten Treatment | article complet | 2026-11-09 |
| `frostgate_falls_ice_shavings.html` | Frostgate Falls Ice Shavings | article complet | 2026-11-09 |
| `frostgorge_living_ice.html` | Frostgorge Living Ice | article complet | 2026-11-09 |
| `garden_protector.html` | Garden Protector | article complet | 2026-11-09 |
| `gendarran_living_ice.html` | Gendarran Living Ice | article complet | 2026-11-09 |
| `ghostly_light.html` | Ghostly Light | article complet | 2026-11-09 |
| `ghostly_spite.html` | Ghostly Spite | article complet | 2026-11-09 |
| `gilded_shipwreck_souvenir.html` | Gilded Shipwreck Souvenir | article complet | 2026-11-09 |
| `glacial_light.html` | Glacial Light | article complet | 2026-11-09 |
| `golden_orrian_light.html` | Golden Orrian Light | article complet | 2026-11-09 |
| `guiding_light.html` | Guiding Light | article complet | 2026-11-09 |
| `heimdahls_stand_runestone_rubbing.html` | Heimdahl's Stand Runestone Rubbing | article complet | 2026-11-09 |
| `hinterlands_liberator.html` | Hinterlands Liberator | article complet | 2026-11-09 |
| `hope_falls_water_sample.html` | Hope Falls Water Sample | article complet | 2026-11-09 |
| `hope_for_tomorrow.html` | "Hope for Tomorrow" | article complet | 2026-11-09 |
| `hylek_artistic_perspective.html` | Hylek Artistic Perspective | article complet | 2026-11-09 |
| `ice_elemental_residue.html` | Ice Elemental Residue | article complet | 2026-11-09 |
| `icy_light.html` | Icy Light | article complet | 2026-11-09 |
| `icy_shark_tooth.html` | Icy Shark Tooth | article complet | 2026-11-09 |
| `infused_soul_mirror.html` | Infused Soul Mirror | article complet | 2026-11-09 |
| `intricately_carved_orrian_relic.html` | Intricately Carved Orrian Relic | article complet | 2026-11-09 |
| `invitation.html` | Invitation | article complet | 2026-11-09 |
| `ironshells_shell_fragment.html` | Ironshell's Shell Fragment | article complet | 2026-11-09 |
| `irradiated_water_sample.html` | Irradiated Water Sample | article complet | 2026-11-09 |
| `itlaocols_gloom.html` | Itlaocol's Gloom | article complet | 2026-11-09 |
| `jeztar_glow.html` | Jeztar Glow | article complet | 2026-11-09 |
| `kandiens_thoughts.html` | Kandien's Thoughts | article complet | 2026-11-09 |
| `kneel_before_fen.html` | Kneel before Fen | article complet | 2026-11-09 |
| `kneel_before_the_legendary_sand_giant.html` | Kneel before the Legendary Sand Giant | article complet | 2026-11-09 |
| `kneel_before_the_mighty_kol.html` | Kneel before the Mighty Kol | article complet | 2026-11-09 |
| `kneel_before_the_nageling_giant.html` | Kneel before the Nageling Giant | article complet | 2026-11-09 |
| `kneel_before_tomtom.html` | Kneel before Tomtom | article complet | 2026-11-09 |
| `lava_boiled_water_sample.html` | Lava-Boiled Water Sample | article complet | 2026-11-09 |
| `laying_the_star_to_rest.html` | Laying the Star to Rest | article complet | 2026-11-09 |
| `lornars_living_ice.html` | Lornar's Living Ice | article complet | 2026-11-09 |
| `love_driven_to_madness.html` | Love Driven to Madness | article complet | 2026-11-09 |
| `luscious_kelp.html` | Luscious Kelp | article complet | 2026-11-09 |
| `maguumas_orchard.html` | Maguuma's Orchard | article complet | 2026-11-09 |
| `mamnoon_aloe.html` | Mamnoon Aloe | article complet | 2026-11-09 |
| `mausollus_performance.html` | Mausollus Performance | article complet | 2026-11-09 |
| `mausollus_plunge.html` | Mausollus Plunge | article complet | 2026-11-09 |
| `meditation_log_completed_log.html` | Meditation Log: Completed Log | article complet | 2026-11-09 |
| `meditation_log_crystal_oasis.html` | Meditation Log: Crystal Oasis | article complet | 2026-11-09 |
| `meditation_log_desert_highlands.html` | Meditation Log: Desert Highlands | article complet | 2026-11-09 |
| `meditation_log_domain_of_vabbi.html` | Meditation Log: Domain of Vabbi | article complet | 2026-11-09 |
| `meditation_log_the_desolation.html` | Meditation Log: The Desolation | article complet | 2026-11-09 |
| `melandrus_orchard.html` | Melandru's Orchard | article complet | 2026-11-09 |
| `memorial_for_a_laborer.html` | Memorial for a Laborer | article complet | 2026-11-09 |
| `memorial_for_a_wife_and_son.html` | Memorial for a Wife and Son | article complet | 2026-11-09 |
| `mineral_treatment.html` | Mineral Treatment | article complet | 2026-11-09 |
| `misty_glow.html` | Misty Glow | article complet | 2026-11-09 |
| `nakis_and_zohaqans_tree.html` | Nakis and Zohaqan's Tree | article complet | 2026-11-09 |
| `natural_protector.html` | Natural Protector | article complet | 2026-11-09 |
| `nu_ii_propagation.html` | Nu II Propagation | article complet | 2026-11-09 |
| `oasis_protector.html` | Oasis Protector | article complet | 2026-11-09 |
| `old_stonehoofs_stone_hoof.html` | Old Stonehoof's Stone Hoof | article complet | 2026-11-09 |
| `olmakhan_songbook.html` | Olmakhan Songbook | article complet | 2026-11-09 |
| `orvars_spring_water_sample.html` | Orvar's Spring Water Sample | article complet | 2026-11-09 |
| `owls_respect.html` | Owl's Respect | article complet | 2026-11-09 |
| `penzans_lost_treasure.html` | Penzan's Lost Treasure | article complet | 2026-11-09 |
| `pig_hide.html` | Pig Hide | article complet | 2026-11-09 |
| `pirates_darkness.html` | Pirates Darkness | article complet | 2026-11-09 |
| `pixxs_insight.html` | Pixx's Insight | article complet | 2026-11-09 |
| `ponder_boles_deathrain.html` | Ponder Boles Deathrain | article complet | 2026-11-09 |
| `ponder_ferro_the_butcher.html` | Ponder Ferro the Butcher | article complet | 2026-11-09 |
| `ponder_jora.html` | Ponder Jora | article complet | 2026-11-09 |
| `ponder_kalla_scorchrazor.html` | Ponder Kalla Scorchrazor | article complet | 2026-11-09 |
| `ponder_lord_beetlestone.html` | Ponder Lord Beetlestone | article complet | 2026-11-09 |
| `ponder_nox_darkheart.html` | Ponder Nox Darkheart | article complet | 2026-11-09 |
| `ponder_ofela_soulcleave.html` | Ponder Ofela Soulcleave | article complet | 2026-11-09 |
| `ponder_serenity_temple.html` | Ponder Serenity Temple | article complet | 2026-11-09 |
| `ponder_stonewrights_steading.html` | Ponder Stonewright's Steading | article complet | 2026-11-09 |
| `ponder_the_cleansed_balthazar_temple.html` | Ponder the Cleansed Balthazar Temple | article complet | 2026-11-09 |
| `ponder_the_cleansed_dwayna_temple.html` | Ponder the Cleansed Dwayna Temple | article complet | 2026-11-09 |
| `ponder_the_cleansed_grenth_temple.html` | Ponder the Cleansed Grenth Temple | article complet | 2026-11-09 |
| `ponder_the_cleansed_lyssa_temple.html` | Ponder the Cleansed Lyssa Temple | article complet | 2026-11-09 |
| `ponder_the_cleansed_melandru_temple.html` | Ponder the Cleansed Melandru Temple | article complet | 2026-11-09 |
| `ponder_the_cobiah_marriner_statue.html` | Ponder the Cobiah Marriner Statue. | article complet | 2026-11-09 |
| `ponder_the_ebonhawke_memorial.html` | Ponder the Ebonhawke Memorial | article complet | 2026-11-09 |
| `ponder_the_godskull.html` | Ponder the Godskull | article complet | 2026-11-09 |
| `ponder_the_mighty_oouo.html` | Ponder the Mighty Oouo | article complet | 2026-11-09 |
| `ponder_the_ossan_statue.html` | Ponder the Ossan Statue | article complet | 2026-11-09 |
| `ponder_the_rurikton_statues.html` | Ponder the Rurikton Statues | article complet | 2026-11-09 |
| `ponder_the_temple_of_ages.html` | Ponder the Temple of Ages | article complet | 2026-11-09 |
| `ponder_the_victory_cenotaph.html` | Ponder the Victory Cenotaph | article complet | 2026-11-09 |
| `ponder_the_wytchmire.html` | Ponder the Wytchmire | article complet | 2026-11-09 |
| `ponder_violo_raptorgaze.html` | Ponder Violo Raptorgaze | article complet | 2026-11-09 |
| `prank_the_voice_of_koda.html` | Prank the Voice of Koda | article complet | 2026-11-09 |
| `pristine_hot_spring_water_sample.html` | Pristine Hot-Spring Water Sample | article complet | 2026-11-09 |
| `propagation_of_the_fire_orchid.html` | Propagation of the Fire Orchid | article complet | 2026-11-09 |
| `protector_of_the_exalted.html` | Protector of the Exalted | article complet | 2026-11-09 |
| `protector_of_the_weald.html` | Protector of the Weald | article complet | 2026-11-09 |
| `protector_of_verdance.html` | Protector of Verdance | article complet | 2026-11-09 |
| `proteus_tips.html` | Proteus' Tips | article complet | 2026-11-09 |
| `purple_color_study.html` | Purple Color Study | article complet | 2026-11-09 |
| `quaggan_freedom.html` | Quaggan Freedom | article complet | 2026-11-09 |
| `quaggan_sculpture_teachings.html` | Quaggan Sculpture Teachings | article complet | 2026-11-09 |
| `rata_arcanum_propagation.html` | Rata Arcanum Propagation | article complet | 2026-11-09 |
| `raw_honey.html` | Raw Honey | article complet | 2026-11-09 |
| `red_color_study.html` | Red Color Study | article complet | 2026-11-09 |
| `risen_bull_shark_tooth.html` | Risen Bull Shark Tooth | article complet | 2026-11-09 |
| `royal_cat_sitter.html` | Royal Cat Sitter | article complet | 2026-11-09 |
| `seaside_ledges_propagation.html` | Seaside Ledges Propagation | article complet | 2026-11-09 |
| `seaside_propagation.html` | Seaside Propagation | article complet | 2026-11-09 |
| `sector_zuhl_ice_shavings.html` | Sector Zuhl Ice Shavings | article complet | 2026-11-09 |
| `seneb_the_desecrateds_locket.html` | Seneb the Desecrated's Locket | article complet | 2026-11-09 |
| `shadow_and_sun.html` | "Shadow and Sun" | article complet | 2026-11-09 |
| `slavers_deeps_animus.html` | Slaver's Deeps Animus | article complet | 2026-11-09 |
| `snowden_living_ice.html` | Snowden Living Ice | article complet | 2026-11-09 |
| `soft_glow.html` | Soft Glow | article complet | 2026-11-09 |
| `starcallers_aetheric_gland.html` | Starcaller's Aetheric Gland | article complet | 2026-11-09 |
| `sun_gods_vial.html` | Sun God's Vial | article complet | 2026-11-09 |
| `sunken_anchor.html` | Sunken Anchor | article complet | 2026-11-09 |
| `sylvari_plant_sculpting_techniques.html` | Sylvari Plant Sculpting Techniques | article complet | 2026-11-09 |
| `terebinth_flower.html` | Terebinth Flower | article complet | 2026-11-09 |
| `terebinth_protector.html` | Terebinth Protector | article complet | 2026-11-09 |
| `terebinths_calm.html` | Terebinth's Calm | article complet | 2026-11-09 |
| `the_good_we_do_in_life.html` | "The Good We Do In Life" | article complet | 2026-11-09 |
| `the_hatching.html` | The Hatching | article complet | 2026-11-09 |
| `the_storm_that_consumes_all.html` | "The Storm That Consumes All" | article complet | 2026-11-09 |
| `timberline_living_ice.html` | Timberline Living Ice | article complet | 2026-11-09 |
| `tirzies_perspective.html` | Tirzie's Perspective | article complet | 2026-11-09 |
| `titans_plunge.html` | Titan's Plunge | article complet | 2026-11-09 |
| `translucent_ice_crystals.html` | Translucent Ice Crystals | article complet | 2026-11-09 |
| `tribute_to_ancient_haivoissen.html` | Tribute to Ancient Haivoissen | article complet | 2026-11-09 |
| `tribute_to_havfrue.html` | Tribute to Havfrue | article complet | 2026-11-09 |
| `unbreakable_garden_trowel.html` | Unbreakable Garden Trowel | article complet | 2026-11-09 |
| `unguent_illumination.html` | Unguent Illumination | article complet | 2026-11-09 |
| `unreadable_words.html` | Unreadable Words | article complet | 2026-11-09 |
| `unstable_miasma.html` | Unstable Miasma | article complet | 2026-11-09 |
| `vial_of_healing_breath.html` | Vial of Healing Breath | article complet | 2026-11-09 |
| `vial_of_potent_hylek_poison.html` | Vial of Potent Hylek Poison | article complet | 2026-11-09 |
| `watered_with_mineral_water.html` | Watered with Mineral Water | article complet | 2026-11-09 |
| `wayfarers_living_ice.html` | Wayfarer's Living Ice | article complet | 2026-11-09 |
| `we_carry_her_loss_together.html` | "We Carry Her Loss Together" | article complet | 2026-11-09 |
| `wealdwood_light.html` | Wealdwood Light | article complet | 2026-11-09 |
| `wind_rider_ledge_propagation.html` | Wind Rider Ledge Propagation | article complet | 2026-11-09 |
| `wrathwave_deeps_animus.html` | Wrathwave Deeps Animus | article complet | 2026-11-09 |
| `wrathwave_deeps_talisman.html` | Wrathwave Deeps Talisman | article complet | 2026-11-09 |
| `zohaqans_letter.html` | Zohaqan's Letter | article complet | 2026-11-09 |
| `arcadian_deeps_animus.html` | Arcadian Deeps Animus | article complet | 2026-11-09 |
| `armored_fish_tooth.html` | Armored Fish Tooth | article complet | 2026-11-09 |
| `burn_a_claw_of_jormags_scale.html` | Burn a Claw of Jormag's Scale | article complet | 2026-11-09 |
| `burn_a_harathi_hinterlands_eagle_raptor.html` | Burn a Harathi Hinterlands Eagle Raptor | article complet | 2026-11-09 |
| `burn_a_heart_of_a_fire_elemental.html` | Burn a Heart of a Fire Elemental | article complet | 2026-11-09 |
| `burn_a_heart_of_a_fire_imp.html` | Burn a Heart of a Fire Imp | article complet | 2026-11-09 |
| `burn_a_heart_of_a_flame_effigy.html` | Burn a Heart of a Flame Effigy | article complet | 2026-11-09 |
| `burn_a_heart_of_an_ember.html` | Burn a Heart of an Ember | article complet | 2026-11-09 |
| `burn_a_heart_of_the_megadestroyer.html` | Burn a Heart of the Megadestroyer | article complet | 2026-11-09 |
| `burn_a_mount_maelstrom_hermit_crab.html` | Burn a Mount Maelstrom Hermit Crab | article complet | 2026-11-09 |
| `burn_a_mount_maelstrom_pink_moa.html` | Burn a Mount Maelstrom Pink Moa | article complet | 2026-11-09 |
| `burn_an_essence_of_fire_magic.html` | Burn an Essence of Fire Magic | article complet | 2026-11-09 |
| `burn_away_bad_neighbors.html` | Burn Away Bad Neighbors | article complet | 2026-11-09 |
| `burn_tequatls_eye.html` | Burn Tequatl's Eye | article complet | 2026-11-09 |
| `burn_the_heart_of_a_destroyer.html` | Burn the Heart of a Destroyer | article complet | 2026-11-09 |
| `burn_the_shatterers_crystal.html` | Burn the Shatterer's Crystal | article complet | 2026-11-09 |
| `burn_the_vinewraths_petals.html` | Burn the Vinewrath's Petals | article complet | 2026-11-09 |
| `crunchy_grasshopper.html` | Crunchy Grasshopper | article complet | 2026-11-09 |
| `ever_flowing_ice_shavings.html` | Ever-Flowing Ice Shavings | article complet | 2026-11-09 |
| `ever_shifting_ice_shavings.html` | Ever-Shifting Ice Shavings | article complet | 2026-11-09 |
| `feed_roe_to_your_raven_chick.html` | Feed Roe to Your Raven Chick | article complet | 2026-11-09 |
| `gotala_cascade_water_sample.html` | Gotala Cascade Water Sample | article complet | 2026-11-09 |
| `hunters_journal_entry_11.html` | Hunter's Journal: Entry 11 | article complet | 2026-11-09 |
| `hunters_journal_entry_2.html` | Hunter's Journal: Entry 2 | article complet | 2026-11-09 |
| `hylek_protection.html` | Hylek Protection | article complet | 2026-11-09 |
| `icebound_plunge_ice_shavings.html` | Icebound Plunge Ice Shavings | article complet | 2026-11-09 |
| `krait_larder_animus.html` | Krait Larder Animus | article complet | 2026-11-09 |
| `meditation_log_elon_riverlands.html` | Meditation Log: Elon Riverlands | article complet | 2026-11-09 |
| `prank_kiel.html` | Prank Kiel | article complet | 2026-11-09 |
| `raven_egg.html` | Raven Egg | article complet | 2026-11-09 |
| `restless_deeps_animus.html` | Restless Deeps Animus | article complet | 2026-11-09 |
| `sawtooth_shark_tooth.html` | Sawtooth Shark Tooth | article complet | 2026-11-09 |
| `sipedon_deeps_animus.html` | Sipedon Deeps Animus | article complet | 2026-11-09 |
| `stormwreck_deeps_animus.html` | Stormwreck Deeps Animus | article complet | 2026-11-09 |
| `stygian_deeps_animus.html` | Stygian Deeps Animus | article complet | 2026-11-09 |
| `test_crystal_lodestone_facets.html` | Test Crystal Lodestone Facets | article complet | 2026-11-09 |
| `vision_of_dragons_aurene_jahai.html` | Vision of Dragons: Aurene (Jahai) | article complet | 2026-11-09 |
| `vision_of_landscapes_dragonfall.html` | Vision of Landscapes: Dragonfall | article complet | 2026-11-09 |
| `wyverns_liquid_fire.html` | Wyvern's Liquid Fire | article complet | 2026-11-09 |
| `hasara.html` | Hasara | article complet | 2026-11-15 |
| `infused_meditation_log_book.html` | Infused Meditation Log Book | article complet | 2026-11-15 |
| `purified_essence_of_generosity.html` | Purified Essence of Generosity | article complet | 2026-11-15 |
| `purified_essence_of_resolve.html` | Purified Essence of Resolve | article complet | 2026-11-15 |
| `purified_essence_of_trust.html` | Purified Essence of Trust | article complet | 2026-11-15 |
| `strange_energy.html` | Strange Energy | article complet | 2026-11-15 |
| `sunspear_sanctuary.html` | Sunspear Sanctuary | article complet | 2026-11-15 |
| `twisted_essence_of_generosity.html` | Twisted Essence of Generosity | article complet | 2026-11-15 |
| `twisted_essence_of_resolve.html` | Twisted Essence of Resolve | article complet | 2026-11-15 |
| `twisted_essence_of_trust.html` | Twisted Essence of Trust | article complet | 2026-11-15 |
| `worn_meditation_logbook.html` | Worn Meditation Logbook | article complet | 2026-11-15 |
| `alkaline_solution.html` | Alkaline Solution | article complet | 2026-11-15 |
| `ash_legion_spy_kit.html` | Ash Legion Spy Kit | article complet | 2026-11-15 |
| `astral_ward_heavy_boots.html` | Astral Ward Heavy Boots | article complet | 2026-11-15 |
| `astral_ward_heavy_coat.html` | Astral Ward Heavy Coat | article complet | 2026-11-15 |
| `astral_ward_heavy_gloves.html` | Astral Ward Heavy Gloves | article complet | 2026-11-15 |
| `astral_ward_heavy_helm.html` | Astral Ward Heavy Helm | article complet | 2026-11-15 |
| `astral_ward_heavy_leggings.html` | Astral Ward Heavy Leggings | article complet | 2026-11-15 |
| `astral_ward_heavy_shoulders.html` | Astral Ward Heavy Shoulders | article complet | 2026-11-15 |
| `bottle_of_shelp_s_moonshine.html` | Bottle of Shelp's Moonshine | article complet | 2026-11-15 |
| `chuka_and_champawat_vol_4.html` | Chuka and Champawat Vol. 4 | article complet | 2026-11-15 |
| `dream_of_peace.html` | Dream of Peace | article complet | 2026-11-15 |
| `experimental_rifle.html` | Experimental Rifle | article complet | 2026-11-15 |
| `feed_herring_to_your_raven_chick.html` | Feed Herring to Your Raven Chick | article complet | 2026-11-15 |
| `fiendish_grawl_artwork.html` | Fiendish Grawl Artwork | article complet | 2026-11-15 |
| `flame_legion_carving.html` | Flame Legion Carving | article complet | 2026-11-15 |
| `flask_of_meatoberfest_ale.html` | Flask of Meatoberfest Ale | article complet | 2026-11-15 |
| `friend_of_rabbits.html` | Friend of Rabbits | article complet | 2026-11-15 |
| `friend_of_the_lake.html` | Friend of the Lake | article complet | 2026-11-15 |
| `friend_of_the_moa_ranch.html` | Friend of the Moa Ranch | article complet | 2026-11-15 |
| `friend_of_the_pups.html` | Friend of the Pups | article complet | 2026-11-15 |
| `guide_to_raising_a_raven.html` | Guide to Raising a Raven | article complet | 2026-11-15 |
| `harpy_s_love.html` | Harpy's Love | article complet | 2026-11-15 |
| `hope_vol_4.html` | HOPE Vol. 4 | article complet | 2026-11-15 |
| `hylek_alchemy_apprentice_tome.html` | Hylek Alchemy Apprentice Tome | article complet | 2026-11-15 |
| `incinerator_vol_3.html` | Incinerator Vol. 3 | article complet | 2026-11-15 |
| `inquest_manual_on_choleric_elemental_energy.html` | Inquest Manual on Choleric Elemental Energy | article complet | 2026-11-15 |
| `intercepted_inquest_calculations.html` | Intercepted Inquest Calculations | article complet | 2026-11-15 |
| `iron_legion_schematics.html` | Iron Legion Schematics | article complet | 2026-11-15 |
| `jar_of_harpy_pheromones.html` | Jar of Harpy Pheromones | article complet | 2026-11-15 |
| `little_norn_figurine.html` | Little Norn Figurine | article complet | 2026-11-15 |
| `lump_of_aluminum.html` | Lump of Aluminum | article complet | 2026-11-15 |
| `mini_mighty_oouo.html` | Mini Mighty Oouo | article complet | 2026-11-15 |
| `mini_moa_egg.html` | Mini-moa Egg | article complet | 2026-11-15 |
| `moa_egg_omelet.html` | Moa Egg Omelet | article complet | 2026-11-15 |
| `moogooloo_friendship_bracelet.html` | Moogooloo Friendship Bracelet | article complet | 2026-11-15 |
| `nevermore_vol_4.html` | Nevermore Vol. 4 | article complet | 2026-11-15 |
| `nrocroc_pressed_prickleberry_friendship_flower.html` | Nrocroc Pressed Prickleberry Friendship Flower | article complet | 2026-11-15 |
| `oneiros_spun_heavy_boots.html` | Oneiros-Spun Heavy Boots | article complet | 2026-11-15 |
| `oneiros_spun_heavy_coat.html` | Oneiros-Spun Heavy Coat | article complet | 2026-11-15 |
| `oneiros_spun_heavy_gloves.html` | Oneiros-Spun Heavy Gloves | article complet | 2026-11-15 |
| `oneiros_spun_heavy_helm.html` | Oneiros-Spun Heavy Helm | article complet | 2026-11-15 |
| `oneiros_spun_heavy_leggings.html` | Oneiros-Spun Heavy Leggings | article complet | 2026-11-15 |
| `oneiros_spun_heavy_shoulders.html` | Oneiros-Spun Heavy Shoulders | article complet | 2026-11-15 |
| `orsippus_friendship_bracelet.html` | Orsippus Friendship Bracelet | article complet | 2026-11-15 |
| `painted_mokooki_hunter_s_pottery.html` | Painted Mokooki Hunter's Pottery | article complet | 2026-11-15 |
| `perpetual_energy_coil.html` | Perpetual Energy Coil | article complet | 2026-11-15 |
| `pouch_of_jotun_runestones.html` | Pouch of Jotun Runestones | article complet | 2026-11-15 |
| `pure_crystalline_phial.html` | Pure Crystalline Phial | article complet | 2026-11-15 |
| `sabotaged_weapon_parts.html` | Sabotaged Weapon Parts | article complet | 2026-11-15 |
| `seraph_medal_of_stealth.html` | Seraph Medal of Stealth | article complet | 2026-11-15 |
| `soggorsort_friendship_bracelet.html` | Soggorsort Friendship Bracelet | article complet | 2026-11-15 |
| `spy_kit.html` | Spy Kit | article complet | 2026-11-15 |
| `stein_of_ancient_deldrimor_ale.html` | Stein of Ancient Deldrimor Ale | article complet | 2026-11-15 |
| `stein_of_kyesjard_special_reserve.html` | Stein of Kyesjard Special Reserve | article complet | 2026-11-15 |
| `sun_god_s_breath_flask.html` | Sun God's Breath Flask | article complet | 2026-11-15 |
| `sun_god_s_vial.html` | Sun God's Vial | article complet | 2026-11-15 |
| `sweptweave_schematic.html` | Sweptweave Schematic | article complet | 2026-11-15 |
| `terebinth_s_calm.html` | Terebinth's Calm | article complet | 2026-11-15 |
| `thaumanova_flames_siphon.html` | Thaumanova Flames Siphon | article complet | 2026-11-15 |
| `true_love_of_the_dwarves.html` | True Love of the Dwarves | article complet | 2026-11-15 |
| `urgulp_friendship_bracelet.html` | Urgulp Friendship Bracelet | article complet | 2026-11-15 |
| `vision_of_equipment_dragon_champion_armor.html` | Vision of Equipment: Dragon Champion Armor | article complet | 2026-11-15 |
| `watered_with_ancient_waters_of_hope.html` | Watered with Ancient Waters of Hope | article complet | 2026-11-15 |
| `watered_with_oasis_water.html` | Watered with Oasis Water | article complet | 2026-11-15 |
| `watered_with_pure_grove_water.html` | Watered with Pure Grove Water | article complet | 2026-11-15 |
| `watered_with_the_cluster_of_waves.html` | Watered with the Cluster of Waves | article complet | 2026-11-15 |
| `wolf_s_loyalty.html` | Wolf's Loyalty | article complet | 2026-11-15 |
| `wupwup_god_icon.html` | Wupwup God Icon | article complet | 2026-11-15 |
| `assist_the_charr_delegation.html` | Assist the charr delegation | article complet | 2026-11-15 |
| `legionnaire_crunchbone.html` | Legionnaire Crunchbone | article complet | 2026-11-15 |
| `support_the_human_delegation.html` | Support the human delegation | article complet | 2026-11-15 |
| `vanguard_lieutenant_viles.html` | Vanguard Lieutenant Viles | article complet | 2026-11-15 |
| `badge_of_honor.html` | Badge of Honor | article complet | 2026-11-29 |
| `currency.html` | Currency | article complet | 2026-11-29 |
| `legendary_spike.html` | Legendary Spike | article complet | 2026-11-29 |
| `skirmish_reward_track.html` | Skirmish reward track | article complet | 2026-11-29 |
| `testimony_of_castoran_heroics.html` | Testimony of Castoran Heroics | article complet | 2026-11-29 |
## gw2efficiency/ — arbres de craft (gw2efficiency.com)

Les arbres donnent les **quantités absolues par nœud**, pas des cascades
multiplicatives, et **omettent entièrement les étapes verrouillées par
collection**. Ne jamais en déduire qu'une étape de collection n'existe pas.

| fichier | cible | versé le |
|---|---|---|
| `aetheric_anchor.html` | Aetheric Anchor | 2026-08-27 |
| `aurora.html` | Aurora | 2026-10-04 |
| `coalescence_vision_ad_infinitum.html` | Coalescence + Vision + Ad Infinitum | 2026-08-27 |
| `conflux.html` | Conflux, arbre complet | 2026-08-27 |
| `endless_summer.html` | Endless Summer | 2026-08-27 |
| `klobjarne_geirr.html` | Klobjarne Geirr | 2026-08-27 |
| `orrax_manifested.html` | Orrax Manifested | 2026-08-27 |
| `selachimorpha.html` | Selachimorpha, conteneur | 2026-08-27 |
| `stella_radians.html` | Stella Radians | 2026-08-27 |
| `strife_unending.html` | Strife Unending | 2026-08-27 |
| `the_ascension.html` | The Ascension | 2026-08-27 |
| `transcendence.html` | Transcendence | 2026-08-27 |
| `warbringer.html` | Warbringer, arbre complet | 2026-08-27 |
| `obsidian_armor_breastplate.html` | Cuirasse d'armure d'obsidienne lourde | 2026-08-27 |

## widget/ — pages de l'espace `Widget:` du wiki

Troisième provenance, ouverte le 01/10/2026. Même traitement que les autres :
versé **tel quel**, daté, remplacé et non versionné. Ce n'est pas un article
mais une page de données du wiki, récupérée par `action=raw` — donc sans
exécuter le moindre script.

Pourquoi elle existe : les tableaux d'horaires de métas sont **fabriqués dans
le navigateur**. Mesuré le 01/10 sur `Event timers`, au même instant : l'HTML
servi fait 83 010 octets, contient 4 heures et **ni « Octovine » ni
« Aetherblade »** ; le DOM rendu fait 184 764 octets et contient 471 heures.
Capturer le rendu serait possible mais faux : ces heures sont les prochains
passages **calculés à l'instant de la capture**, un périssable. La règle, elle,
est dans ce JSON.

| fichier | source | contenu | versé le |
|---|---|---|---|
| `event_timer_data.json` | `Widget:Event timer/data.json` | 45 événements, `config.version` v5.4 | 2026-10-01 |

Lecture : `sequences.pattern` est le cycle qui se répète — la somme de ses `d`
**est** l'intervalle en minutes. `sequences.partial` est le cycle d'amorce qui
cale la frise sur 00:00 UTC. Le **décalage d'un segment** est la position de sa
première occurrence dans la phase répétée, modulo l'intervalle — jamais
`partial` pris en bloc. Chaque segment porte en plus son `link` wiki et son
`chatlink`.

`scripts_tracker/controle/gw2_confronte_horaires_v1.py` fait la confrontation
avec `meta_events` et n'écrit rien.

## Contrôle d'inventaire

Un fichier présent mais absent de ce tableau est un fichier que personne ne sait
lire. Vérification du 27/08/2026 : **314 captures, 314 lignes, aucun écart** —
7 fichiers manquaient à l'index, ajoutés.

Vérification du 03/09/2026 (ajout des 62 captures cuir/soie/unidentified gear/
bois-minerai) : les 18 doublons repérés étaient de vraies recaptures (même
fichier, même contenu, juste daté 08-27 puis 09-01) jamais nettoyées — lignes
du 08-27 retirées, la version 09-01 fait foi. **345 fichiers réels, 345 lignes,
aucun écart.**

Vérification du 05/09/2026 (lot 7, arbre de craft chiffré) : 159 captures
reçues, dont 58 recaptures de pages déjà versées — dates mises à jour, aucune
ligne dupliquée. **446 fichiers réels, 446 lignes, aucun écart.**

Vérification du 05/09/2026 (lot 8) : les deux pages qui bloquaient les
arbitrages, Transcendence et Klobjarne Geirr. **448 fichiers réels, 448 lignes,
aucun écart.**

Vérification du 06/09/2026 (lot 9) : les 18 tables de colifichets, d'armures et
de légendaires hors armes. **466 fichiers réels, 466 lignes, aucun écart.**

Vérification du 07/09/2026 (lot 10, file `PAGES_A_CAPTURER.txt`) : 181 captures
reçues, dont 5 recaptures — dates mises à jour, aucune ligne dupliquée. Une
redirection signalée par le manifeste : `Valkyrie Bearkin War Helm (heavy)`
arrive sur `Valkyrie Bearkin War Helm`, la page ne distingue pas les poids.
**642 fichiers réels, 642 lignes, aucun écart.**

Vérification du 08/09/2026 (lot 11) : `Gift of Rays`, capture unique demandée
pour trancher les quatre orbes. **643 fichiers réels, 643 lignes, aucun écart.**

Vérification du 08/09/2026 (lot 12, section 0 « trous de l'arbre ») : 71
captures reçues, 41 nouvelles, 30 recaptures. **Deux doublons retirés** —
`forge_guard_s_armor_collection.html` et `triumphant_hero_s_armor.html`
étaient la même page que `forge_guards_armor_collection.html` et
`triumphant_heros_armor.html`, capturées sous les deux conventions
d'apostrophe et indexées deux fois. Le contrôle comptait des fichiers, pas des
pages : `gw2_index_contenu_v2.py` compare désormais le titre lu dans le HTML et
signale tout doublon. **682 fichiers réels, 682 lignes, aucun écart.**

## Manquent encore

**Une seule** : `Incursive Investigation: Working Together` (succès 8830, 4 étapes
sans conseil). Le wiki redirige ce titre vers la page de **catégorie** du groupe
de succès, qui ne contient aucun tableau d'objets. Il faut atteindre la page de
collection elle-même, pas la redirection.

Les 32 pages des huit lignes de trophées sont versées, du T3 au T6.

Vérification du 03/11/2026 (retour du wiki après sa mise à jour de sécurité) :
180 captures nouvelles (file de `PAGES_A_CAPTURER.md` et 72 réquisitions /
livres « The Art of … » des collections d'armes gen1), aucune recapture. 3 titres
en 404 (`Fruits of the Shadow`, `Gift of the Obscure`, `Memories of Aurene`),
1 échec répété en 503 (`Pile of Glittering Dust`), 1 redirection
(`Harpy Feathers` → `Harpy Feather`). **Le HTML du wiki a changé de forme** :
les titres de section s'écrivent `<div class="mw-heading mw-heading2"><h2 id="X">`
(au lieu de `<h2><span class="mw-headline" id="X">`), et les icônes sont
enveloppées de `<span typeof="mw:File">`. Les deux formes cohabitent désormais
dans `wiki/`. Parseurs adaptés (`gw2_edges_wiki_v18`, `gw2_parse_vendor_cost_v3`),
contrôlés sur 4 pages recapturées et comparées à leur ancienne capture
(Gift of the Itzel, Glob of Ectoplasm, Mystic Coin, Gift of Craftsmanship) :
recettes, tables et coûts vendeur identiques. Ces 4 recaptures ne sont pas versées : l'ancienne capture reste la
référence tant que rien ne change dans la donnée.
