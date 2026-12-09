#!/usr/bin/env bash
# Lance un vrai serveur NeoForge 26.3 avec le mod, exécute ci/commandes.txt puis s'arrête.
# Les journaux vont dans ci-out/ (publiés sur la branche ci-logs par la CI).
set -uo pipefail

RACINE="$(pwd)"
SORTIE="$RACINE/ci-out"
mkdir -p "$SORTIE"
VER=$(grep '^neo_version=' gradle.properties | cut -d= -f2)

mkdir -p srv && cd srv
curl -fsSL -o installer.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$VER/neoforge-$VER-installer.jar"
java -jar installer.jar --install-server . > "$SORTIE/installation.log" 2>&1 || { echo "Echec installation NeoForge"; exit 1; }

echo "eula=true" > eula.txt
cat > server.properties <<EOF
online-mode=false
level-seed=eldoria
spawn-protection=0
view-distance=6
simulation-distance=6
pause-when-empty-seconds=-1
max-tick-time=-1
level-type=terresoubliees\\:eldoria
EOF
echo "-Xmx4G" > user_jvm_args.txt

mkdir -p mods
find "$RACINE/build/libs" -name 'terresoubliees-*.jar' ! -name '*-sources.jar' -exec cp {} mods/ \;
ls mods

mkfifo entree
exec 3<>entree
./run.sh nogui < entree > "$SORTIE/console.log" 2>&1 &
PID=$!

PRET=0
for i in $(seq 1 900); do
  if grep -q 'Done (' "$SORTIE/console.log" 2>/dev/null; then PRET=1; break; fi
  if ! kill -0 $PID 2>/dev/null; then break; fi
  if grep -qE 'Exception generating new chunk|Failed to load datapacks' "$SORTIE/console.log" 2>/dev/null; then break; fi
  sleep 1
done

if [ "$PRET" = "1" ]; then
  echo "Serveur prêt, exécution des commandes de test"
  while IFS= read -r cmd || [ -n "$cmd" ]; do
    case "$cmd" in ''|\#*) continue;; esac
    case "$cmd" in
      attendre*) sleep "${cmd#attendre }";;
      *) echo "$cmd" >&3; sleep 2;;
    esac
  done < "$RACINE/ci/commandes.txt"
  sleep 3
  echo "stop" >&3
fi

for i in $(seq 1 180); do kill -0 $PID 2>/dev/null || break; sleep 1; done
kill -9 $PID 2>/dev/null || true

cp logs/latest.log "$SORTIE/latest.log" 2>/dev/null || true
cp carte_monde.png "$SORTIE/carte_monde.png" 2>/dev/null || true
cp -r crash-reports "$SORTIE/" 2>/dev/null || true
cp -r config "$SORTIE/config" 2>/dev/null || true
cp -r world/serverconfig "$SORTIE/serverconfig" 2>/dev/null || true

# Résumé : erreurs, avertissements et tout ce qui concerne le mod
grep -nE 'ERROR|Exception|Caused by|Failed to|Unknown|Couldn.t (load|parse)|Error loading|validation problem|terresoubliees|TERRES_OK|OK$' \
  "$SORTIE/console.log" > "$SORTIE/resume_erreurs.txt" || true

echec() { echo "ÉCHEC : $1"; exit 1; }

[ "$PRET" = "1" ] || echec "le serveur n'a pas démarré"
grep -q TERRES_OK "$SORTIE/console.log" || echec "le mod ne s'est pas chargé"
if grep -qE 'Exception generating new chunk|Considering it to be crashed' "$SORTIE/console.log"; then
  echec "le serveur a planté pendant les tests (génération du monde ?)"
fi
# Tout avertissement ou erreur qui cite le mod (recette, butin, tag, génération mal lus…) fait échouer le test.
if grep -E 'WARN|ERROR' "$SORTIE/console.log" | grep -q 'terresoubliees'; then
  grep -E 'WARN|ERROR' "$SORTIE/console.log" | grep 'terresoubliees' | head -20
  echec "avertissement ou erreur lié au mod dans le journal"
fi
grep -q 'Blocs etain OK' "$SORTIE/console.log" || echec "les blocs d'étain ne se posent pas"
grep -q 'Objets etain OK' "$SORTIE/console.log" || echec "les objets d'étain n'existent pas"
grep -q 'Blocs argent bronze OK' "$SORTIE/console.log" || echec "les blocs d'argent ou de bronze ne se posent pas"
grep -q 'Outils bronze OK' "$SORTIE/console.log" || echec "les outils en bronze n'existent pas ou ne sont pas reconnus"
for t in 'Habitant OK' 'Arbre coupe OK' 'Bucheron OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test du village raté : $t"
done
for t in 'Armes OK' 'Armure OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test de l'équipement raté : $t"
done
for t in 'Fonderie allumee OK' 'Fonderie bronze OK' 'Fonderie acier OK' 'Fonderie consomme OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test de la fonderie raté : $t"
done
# Géographie d'Eldoria : givre au nord, terres calcinées au sud, centre tempéré, mer profonde au large
for t in 'Centre tempere OK' 'Ocean OK' 'Blocs eldoria OK' 'Fer gele naturel OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test du monde Eldoria raté : $t"
done
z_de() { grep -oE "nearest terresoubliees:$1 is at \[-?[0-9]+, [^,]+, -?[0-9]+\]" "$SORTIE/console.log" | head -1 | grep -oE '\-?[0-9]+\]' | tr -d ']'; }
ZG=$(z_de marches_du_givre); ZC=$(z_de terres_calcinees)
echo "Marches du Givre trouvées à z=$ZG, Terres Calcinées à z=$ZC"
[ -n "$ZG" ] && [ "$ZG" -lt -300 ] || echec "les Marches du Givre ne sont pas au nord (z=$ZG)"
[ -n "$ZC" ] && [ "$ZC" -gt 300 ] || echec "les Terres Calcinées ne sont pas au sud (z=$ZC)"
grep -q 'Filon naturel OK' "$SORTIE/console.log" || echec "aucun minerai d'étain généré naturellement"
grep -q 'Filon argent OK' "$SORTIE/console.log" || echec "aucun minerai d'argent généré naturellement"
grep -q 'Filon place OK' "$SORTIE/console.log" || echec "le filon d'étain ne se place pas dans la pierre"
for t in 'Armure glaciaire OK' 'Armures sets OK' 'Mithril adamantite OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test des armures en volume raté : $t"
done
for t in 'Construction OK' 'Dalle double OK' 'Butin escalier OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test des blocs de construction raté : $t"
done
for t in 'Creatures OK' 'Butin creatures OK' 'Objets village OK' 'Butin coffres OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test des créatures raté : $t"
done
for t in 'Gabarit tour OK' 'Gabarit campement OK' 'Gabarit cercle OK' 'Poutre OK' 'nearest terresoubliees:tour_ruinee' 'nearest terresoubliees:cercle_de_pierres'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test des structures raté : $t"
done
for t in 'Macon OK' 'Fermier recolte OK' 'Fermier replante OK' 'Fermier stockage OK' 'Garde OK' 'Chaumiere OK' '1 batiments, chantier aucun' 'Puits OK' 'Forge OK' 'Boulangerie OK' 'Scierie OK' 'Etal OK' 'Fournee OK' 'Sciage OK' 'Boulanger OK' 'Scieur OK' 'Offres du marchand OK' 'Ennemis OK' 'Mort-vivant OK' 'Butin roi OK' 'Butin crypte OK' 'Objets aventure OK' 'Archer OK' 'Raid pillards OK' 'Victoire raid OK' 'Crypte OK' 'Revenants crypte OK' 'Salle du trone OK' 'Rumeur OK' 'Recherche lancee : recensement' 'Recherche refusee : palissades' 'Recherche terminee : recensement' 'Cout recherche OK' 'Recherche refusee : gestion' 'Recherche lancee : rotation' '7 recherches, capacite 8' 'Mine OK' 'Cabane OK' 'Amelioration OK : mine niveau 2' 'Amelioration refusee : mine' 'Mineur OK' 'Forgeron OK' 'Chasseur OK' '1 minecraft:iron_pickaxe' 'Metier mineur OK' 'Palissades OK'; do
  grep -q "$t" "$SORTIE/console.log" || echec "test du village 0.2 raté : $t"
done
grep -q '/competences' "$SORTIE/console.log" || echec "la commande /competences n'est pas enregistrée"
grep -q 'Fin des tests' "$SORTIE/console.log" || echec "les commandes de test ne sont pas allées au bout"
echo "Serveur de test OK"
