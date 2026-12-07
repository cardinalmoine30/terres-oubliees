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
  unzip -l "$f" 2>/dev/null | grep -oE '[a-z/]+/(AxeItem|ShovelItem|HoeItem|PickaxeItem|DiggerItem|AbstractVillager|DimensionDataStorage|MenuProvider|AbstractContainerMenu|AbstractContainerScreen|MenuType)\.class' ;
done | sort -u > ci-out/classes_trouvees.txt
ls -la "$OUT"
# Classes d'objets et de capacités d'outils (26.3 a retiré AxeItem, ShovelItem, HoeItem)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE '[A-Za-z/]+/[A-Za-z$]*(Strip|Till|Flatten|Abilit|Axe|Hoe|Shovel|Tool)[A-Za-z$]*\.class' ;
done | sort -u > ci-out/classes_outils.txt
# Classes recherchées par nom (stockage des données, carburant)
for f in $(echo "$CP" | tr ':' '\n' | grep -E 'neoforge|minecraft' ); do
  unzip -l "$f" 2>/dev/null | grep -oE '[A-Za-z/]+/[A-Za-z$]*(DataStorage|FuelValues|SavedDataStorage)[A-Za-z$]*\.class' ;
done | sort -u > ci-out/classes_donnees.txt
# Valeurs des lances de Minecraft (paramètres de Item.Properties.spear)
MC=$(echo "$CP" | tr ':' '\n' | grep -E 'minecraft' | head -50 | tr '\n' ':')
javap -c -p -cp "$CP" net.minecraft.world.item.Items 2>/dev/null | grep -B40 'Item\$Properties.spear' | grep -E 'ldc|fconst|getstatic|spear|bipush|sipush|SPEAR' > ci-out/lances.txt || true
javap -c -p -cp "$CP" net.minecraft.world.item.Items 2>/dev/null | grep -B6 -A3 'sword:' | head -60 > ci-out/epees.txt || true
