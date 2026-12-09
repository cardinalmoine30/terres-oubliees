#!/bin/bash
# Exporte les signatures des classes listées dans ci/api.txt (aide au développement hors ligne).
CP=$(./gradlew -q imprimerClasspath 2>/dev/null | grep '^CLASSPATH=' | cut -d= -f2-)
OUT=ci-out/api.txt
: > "$OUT"
while read -r cls; do
  [ -z "$cls" ] && continue
  echo "=================== $cls" >> "$OUT"
  case "$cls" in *PlayerInfo|*AbstractClientPlayer|*PlayerSkin|*ClientAsset*) OPT=-p ;; *) OPT=-protected ;; esac
  javap $OPT -cp "$CP" "$cls" >> "$OUT" 2>&1 || echo "(introuvable)" >> "$OUT"
done < ci/api.txt
# Recherche de classes par nom (paquets déplacés dans 26.x)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE '[a-z/]+/(AxeItem|ShovelItem|HoeItem|PickaxeItem|DiggerItem|AbstractVillager|Merchant|MerchantOffer|ItemCost|DimensionDataStorage|MenuProvider|AbstractContainerMenu|AbstractContainerScreen|MenuType)\.class' ;
done | sort -u > ci-out/classes_trouvees.txt
# Horloges du monde (26.x : le temps du jour passe par les « world clocks »)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE 'net/minecraft/world/(clock|timeline|attribute)/[A-Za-z$]*\.class' ;
done | sort -u > ci-out/classes_horloge.txt
for c in $(sed 's/\.class$//; s#/#.#g' ci-out/classes_horloge.txt | grep -E 'clock\.' | grep -v '\$'); do
  echo "=================== $c" >> ci-out/horloge.txt; javap -protected -cp "$CP" "$c" >> ci-out/horloge.txt 2>&1
done
javap -c -p -cp "$CP" net.minecraft.world.entity.ai.village.VillageSiege 2>/dev/null | grep -iE 'clock|time|invoke' | head -40 > ci-out/siege.txt || true
ls -la "$OUT"
# Classes d'objets et de capacités d'outils (26.3 a retiré AxeItem, ShovelItem, HoeItem)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE '[A-Za-z/]+/[A-Za-z$]*(Strip|Till|Flatten|Abilit|Axe|Hoe|Shovel|Tool)[A-Za-z$]*\.class' ;
done | sort -u > ci-out/classes_outils.txt
# Classes recherchées par nom (stockage des données, carburant)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE '[A-Za-z/]+/[A-Za-z$]*(DataStorage|FuelValues|SavedDataStorage|DensityFunction|DataCodec|MaterialRule|MaterialCondition|SurfaceRule)[A-Za-z$]*\.class' ;
done | sort -u > ci-out/classes_donnees.txt
# Valeurs des lances de Minecraft (paramètres de Item.Properties.spear)
MC=$(echo "$CP" | tr ':' '\n' | grep -E 'minecraft' | head -50 | tr '\n' ':')
javap -c -p -cp "$CP" net.minecraft.world.item.Items 2>/dev/null | grep -B40 'Item\$Properties.spear' | grep -E 'ldc|fconst|getstatic|spear|bipush|sipush|SPEAR' > ci-out/lances.txt || true
javap -c -p -cp "$CP" net.minecraft.world.item.Items 2>/dev/null | grep -B6 -A3 'sword:' | head -60 > ci-out/epees.txt || true
# Données de génération du monde de Minecraft (base de l'île d'Eldoria) : seulement sur demande (EXTRAIRE_VANILLA=1)
if [ "${EXTRAIRE_VANILLA:-0}" = "1" ]; then
mkdir -p ci-out/vanilla
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'minecraft|neoforge|client|server' ); do
  if unzip -l "$f" 2>/dev/null | grep -q 'data/minecraft/worldgen/noise_settings/overworld.json'; then
    unzip -q -o "$f" 'data/minecraft/worldgen/*' 'data/minecraft/tags/worldgen/*' -d ci-out/vanilla 2>/dev/null
    echo "$f" > ci-out/vanilla/source.txt
    break
  fi
done
(cd ci-out/vanilla && find . -type f | wc -l > nombre.txt)
fi
# Champs JSON des paramètres de climat (format de la liste explicite de biomes)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE 'net/minecraft/[A-Za-z/]+/(Climate|MultiNoiseBiomeSource|NoiseRouter|MultiNoiseBiomeSourceParameterList)[A-Za-z$]*\.class' ;
done | sort -u > ci-out/classes_climat.txt
: > ci-out/champs_climat.txt
while read -r c; do
  cls=$(echo "$c" | sed 's/\.class$//; s#/#.#g')
  echo "=== $cls" >> ci-out/champs_climat.txt
  javap -c -p -cp "$CP" "$cls" 2>/dev/null | grep -oE 'String [a-z_:/]+' | sort -u >> ci-out/champs_climat.txt
done < ci-out/classes_climat.txt
# Noms des textures de blocs et d'objets de Minecraft (pour le pack de textures rustique)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'minecraft|client' ); do
  if unzip -l "$f" 2>/dev/null | grep -q 'assets/minecraft/textures/block/stone.png'; then
    unzip -l "$f" 'assets/minecraft/textures/block/*' 'assets/minecraft/textures/item/*' 'assets/minecraft/textures/colormap/*' 2>/dev/null \
      | awk '{print $4}' | grep png > ci-out/textures_vanilla.txt
    unzip -p "$f" assets/minecraft/models/block/grass_block.json > ci-out/modele_grass_block.json 2>/dev/null
    unzip -p "$f" assets/minecraft/models/block/leaves.json > ci-out/modele_leaves.json 2>/dev/null
    unzip -p "$f" assets/minecraft/models/block/oak_leaves.json > ci-out/modele_oak_leaves.json 2>/dev/null
    unzip -p "$f" pack.mcmeta > ci-out/pack_vanilla.mcmeta 2>/dev/null
    echo "$f" > ci-out/source_client.txt
    break
  fi
done
# Version des formats de pack (pack.mcmeta du pack rustique) et fonctionnement du pack intégré
for f in $(echo "$CP" | tr ':' '\n'); do
  if unzip -l "$f" 2>/dev/null | grep -qE ' version\.json$'; then
    echo "== $f" >> ci-out/version_json.txt
    unzip -p "$f" version.json >> ci-out/version_json.txt 2>/dev/null
  fi
done
javap -c -p -cp "$CP" net.neoforged.neoforge.event.AddPackFindersEvent > ci-out/addpackfinders.txt 2>&1 || true
javap -p -cp "$CP" net.minecraft.client.Minecraft 2>/dev/null | grep -iE 'options|resourcePackRepository|getResourcePackRepository|reloadResourcePacks|getInstance' > ci-out/minecraft_client.txt || true
# Table de butin d'une dalle de Minecraft (format des conditions en 26.3) et noms des types de conditions
for f in $(echo "$CP" | tr ':' '\n'); do
  if unzip -l "$f" 2>/dev/null | grep -q 'data/minecraft/loot_table/blocks/oak_slab.json'; then
    unzip -p "$f" data/minecraft/loot_table/blocks/oak_slab.json > ci-out/butin_oak_slab.json
    unzip -p "$f" data/minecraft/loot_table/blocks/oak_stairs.json > ci-out/butin_oak_stairs.json
    break
  fi
done
javap -c -p -cp "$CP" net.minecraft.world.level.storage.loot.predicates.LootItemConditions 2>/dev/null | grep -oE 'String [a-z_/]+' | sort -u > ci-out/conditions_butin.txt || true
# GeckoLib : classes liées aux armures ; Minecraft : textures et apparences des armures
for f in $(echo "$CP" | tr ':' '\n' | grep -i geckolib); do
  unzip -l "$f" 2>/dev/null | awk '{print $4}' | grep -iE 'armor|GeoItem|RenderProvider|ItemGeoModel' >> ci-out/geckolib_armures.txt
done
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'minecraft|client' ); do
  if unzip -l "$f" 2>/dev/null | grep -q 'assets/minecraft/textures/block/stone.png'; then
    unzip -l "$f" 'assets/minecraft/textures/entity/equipment/*' 'assets/minecraft/equipment/*' 2>/dev/null | awk '{print $4}' | grep -E 'png|json' > ci-out/textures_armures.txt
    unzip -p "$f" assets/minecraft/equipment/iron.json > ci-out/equipment_iron.json 2>/dev/null
    unzip -p "$f" assets/minecraft/equipment/leather.json > ci-out/equipment_leather.json 2>/dev/null
    break
  fi
done
# Version 0.2 : créatures, IA, compétences, plans de construction, structures
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft|geckolib' ); do
  unzip -l "$f" 2>/dev/null | grep -oE '[A-Za-z/]+/(Animal|Monster|SpawnEggItem|SpawnPlacements|SpawnPlacementTypes|CropBlock|AgeableMob|NearestAttackableTargetGoal|MeleeAttackGoal|AvoidEntityGoal|LeapAtTargetGoal|PanicGoal|BreedGoal|TemptGoal|FollowParentGoal|HurtByTargetGoal|BlockStateParser|AttachmentType|RegisterSpawnPlacementsEvent|TradeWithVillagerEvent|LivingDeathEvent|RegisterCommandsEvent|GeoEntityRenderer|DefaultedEntityGeoModel|EntityRenderersEvent|DoorBlock|DoubleBlockHalf|Rotation|UseOnContext|TargetingConditions|AttributeModifier|AttributeInstance|Attributes|NeoForgeRegistries|ItemCraftedEvent|PlayerEvent|StructureTemplate|Wolf|Pig)(\$[A-Za-z]+)?\.class' ;
done | sort -u > ci-out/classes_v02.txt
# Formats 26.3 : butin d'une créature et d'un coffre, structure de Minecraft (pour comparer)
for f in $(echo "$CP" | tr ':' '\n'); do
  if unzip -l "$f" 2>/dev/null | grep -q 'data/minecraft/loot_table/entities/pig.json'; then
    unzip -p "$f" data/minecraft/loot_table/entities/pig.json > ci-out/butin_pig.json
    unzip -p "$f" data/minecraft/loot_table/entities/wolf.json > ci-out/butin_wolf.json
    unzip -p "$f" data/minecraft/loot_table/chests/simple_dungeon.json > ci-out/butin_simple_dungeon.json
    unzip -p "$f" data/minecraft/loot_table/chests/igloo_chest.json > ci-out/butin_igloo.json
    break
  fi
done
# Gabarit de structure de Minecraft (comparaison du format NBT)
for f in $(echo "$CP" | tr ':' '\n'); do
  if unzip -l "$f" 2>/dev/null | grep -q 'data/minecraft/structure/igloo/top.nbt'; then
    unzip -p "$f" data/minecraft/structure/igloo/top.nbt > ci-out/igloo_top.nbt
    break
  fi
done
# GeckoLib 5 : classes des couches et des tickets de données (pour les habitants par métier)
for f in $(echo "$CP" | tr ':' '\n' | grep -i geckolib); do
  unzip -l "$f" 2>/dev/null | grep -oE 'com/geckolib/[A-Za-z/]*(Layer|DataTicket|RenderState|GeoModel)[A-Za-z$]*\.class' ;
done | sort -u > ci-out/classes_geckolib.txt
# Version 0.3 : ennemis, boss, flèches ; structures enterrées et entités dans les gabarits
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE '[A-Za-z/]+/(Arrow|AbstractArrow|ProjectileUtil|ServerBossEvent|BossEvent|RangedAttackMob|RangedAttackGoal|RangedBowAttackGoal|AbstractSkeleton|Projectile)\.class' ;
done | sort -u > ci-out/classes_v03.txt
for f in $(echo "$CP" | tr ':' '\n'); do
  if unzip -l "$f" 2>/dev/null | grep -q 'data/minecraft/worldgen/structure/trail_ruins.json'; then
    unzip -p "$f" data/minecraft/worldgen/structure/trail_ruins.json > ci-out/structure_trail_ruins.json
    unzip -p "$f" data/minecraft/structure/village/plains/villagers/nitwit.nbt > ci-out/villageois_nitwit.nbt 2>/dev/null
    break
  fi
done
