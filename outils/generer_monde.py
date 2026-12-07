#!/usr/bin/env python3
"""
Génère le type de monde « Eldoria » des Terres Oubliées : une île immense entourée d'océan, avec un climat
qui va des glaces au nord aux terres brûlées au sud (GDD, sections 4 et 5).

Usage :  python3 outils/generer_monde.py <racine du dépôt> <dossier des données de Minecraft>

Le second argument est le dossier « data/minecraft/worldgen » extrait de Minecraft 26.3 par la CI
(branche ci-logs, dossier vanilla/). Seules les fonctions de relief qui dépendent de la continentalité
sont recopiées et redirigées vers la forme de l'île ; tout le reste réutilise directement Minecraft.
"""
import copy
import json
import sys
from pathlib import Path

MODID = "terresoubliees"
NS = f"{MODID}:eldoria/"

# Taille de l'île (immense : environ 10 000 blocs d'un bout à l'autre)
RAYON = 5000          # rayon moyen
BORDURE = 600         # largeur de la transition terre → mer
ONDULATION = 2600     # amplitude des caps et des golfes
RAYON_ILOTS = 6750    # anneau des îlots secondaires
CLIMAT = 4500         # du centre au nord (le plus froid) ou au sud (le plus chaud)

# Biomes d'Eldoria. Paramètres : température (nord −1 → sud +1), humidité, continentalité, érosion,
# bizarrerie (weirdness), profondeur. Les intervalles reprennent les seuils de Minecraft.
TERRE = [-0.11, 1.0]
BIOMES_ELDORIA = {
    "hautes_terres": {"base": "plains", "nom": ("Hautes Terres", "Highlands"),
                      "climat": [{"temperature": [-0.55, 0.25], "humidity": [-1.0, -0.15]},
                                 {"temperature": [0.25, 0.55], "humidity": [-1.0, 1.0]}],
                      "ciel": "#7fa8ee", "eau": "#3f76e4", "minerais": ["minerai_etain", "minerai_argent", "minerai_mithril"]},
    "sylve_des_anciens": {"base": "dark_forest", "nom": ("Sylve des Anciens", "Ancient Sylvan Forest"),
                          "climat": [{"temperature": [-0.55, 0.25], "humidity": [-0.15, 1.0]}],
                          "ciel": "#6f9ad8", "eau": "#2f5f6a", "minerais": ["minerai_etain", "minerai_argent"]},
    "marches_du_givre": {"base": "snowy_taiga", "nom": ("Marches du Givre", "Frost Marches"),
                         "climat": [{"temperature": [-1.0, -0.55], "humidity": [-1.0, 1.0]}],
                         "ciel": "#a9c4ee", "eau": "#3d57d6", "minerais": ["minerai_argent", "minerai_fer_gele", "minerai_givre"]},
    "terres_calcinees": {"base": "badlands", "nom": ("Terres Calcinées", "Scorched Lands"),
                         "climat": [{"temperature": [0.55, 1.0], "humidity": [-1.0, 1.0]}],
                         "ciel": "#b07a5e", "eau": "#5a4030",
                         "minerais": ["minerai_argent", "minerai_fer_volcanique", "minerai_soufre"]},
}
BIOME_SOUTERRAIN = {"profondeurs_luminescentes": {
    "base": "lush_caves", "nom": ("Profondeurs Luminescentes", "Luminous Depths"),
    "climat": [{"temperature": [-1.0, -0.3], "humidity": [-1.0, 1.0], "depth": [0.2, 0.9]}],
    "ciel": "#7fa8ee", "eau": "#6a3fd6",
    "minerais": ["minerai_adamantite", "minerai_argent", "minerai_ether", "minerai_nocturnite"]}}


def lire(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def ecrire(p: Path, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def references(d, sortie):
    """Toutes les chaînes « minecraft:overworld/... » citées dans un fichier JSON."""
    if isinstance(d, str):
        if d.startswith("minecraft:overworld/"):
            sortie.add(d)
    elif isinstance(d, dict):
        for v in d.values():
            references(v, sortie)
    elif isinstance(d, list):
        for v in d:
            references(v, sortie)
    return sortie


def rediriger(d, cibles):
    """Remplace les références vers les fonctions recopiées par leur version Eldoria."""
    if isinstance(d, str):
        return NS + d[len("minecraft:overworld/"):] if d in cibles else d
    if isinstance(d, dict):
        return {k: rediriger(v, cibles) for k, v in d.items()}
    if isinstance(d, list):
        return [rediriger(v, cibles) for v in d]
    return d


def generer(racine: Path, vanilla: Path):
    res = racine / "src/main/resources"
    data = res / "data" / MODID
    wg = data / "worldgen"
    df_vanilla = vanilla / "density_function"

    # 1. Fonctions de densité : on recopie celles qui dépendent (même indirectement) de la continentalité
    #    ou de la température, en les redirigeant vers les versions Eldoria.
    fichiers = {"minecraft:" + str(p.relative_to(df_vanilla).with_suffix("")).replace("\\", "/"): p
                for p in df_vanilla.rglob("*.json") if p.relative_to(df_vanilla).parts[0] == "overworld"}
    deps = {nom: references(lire(p), set()) for nom, p in fichiers.items()}
    modifiees = {"minecraft:overworld/continents", "minecraft:overworld/temperature"}
    change = True
    while change:
        change = False
        for nom, refs in deps.items():
            if nom not in modifiees and refs & modifiees:
                modifiees.add(nom)
                change = True
    for nom in sorted(modifiees - {"minecraft:overworld/continents", "minecraft:overworld/temperature"}):
        ecrire(wg / "density_function/eldoria" / (nom.split("overworld/")[1] + ".json"),
               rediriger(lire(fichiers[nom]), modifiees))

    continents_vanilla = lire(fichiers["minecraft:overworld/continents"])
    def forme(rayon, bordure):
        # clamp((rayon − distance au centre + ondulation géante) / bordure, −1, 1)
        return {"type": "minecraft:clamp", "min": -1.0, "max": 1.0, "input": {
            "type": "minecraft:div",
            "left": {"type": "minecraft:add",
                     "left": {"type": "minecraft:sub", "left": float(rayon),
                              "right": {"type": "minecraft:distance_to_point", "point": [0, 0, 0], "metric": "euclidean"}},
                     "right": {"type": "minecraft:mul", "left": float(ONDULATION),
                               "right": {"type": "minecraft:add",
                                         "left": {"type": "minecraft:noise", "noise": "minecraft:continentalness",
                                                  "xz_scale": 0.35, "y_scale": 0.0},
                                         "right": {"type": "minecraft:mul", "left": 0.5, "right": {
                                             "type": "minecraft:noise", "noise": "minecraft:erosion",
                                             "xz_scale": 0.8, "y_scale": 0.0}}}}},
            "right": float(bordure)}}
    ecrire(wg / "density_function/eldoria/continents.json", {"type": "minecraft:cache", "input": {
        "type": "minecraft:max",
        # l'île : la continentalité de Minecraft relevée (surtout des terres), coupée par la forme de l'île
        "left": {"type": "minecraft:min", "left": forme(RAYON, BORDURE),
                 "right": {"type": "minecraft:add", "left": continents_vanilla, "right": 0.55}},
        # les îlots : seuls les sommets de la continentalité dépassent, dans un anneau autour de l'île
        "right": {"type": "minecraft:min", "left": forme(RAYON_ILOTS, 400),
                  "right": {"type": "minecraft:sub", "left": continents_vanilla, "right": 0.75}}}})
    ecrire(wg / "density_function/eldoria/temperature.json", {"type": "minecraft:add",
        "left": {"type": "minecraft:mul", "left": 0.7, "right": {
            "type": "minecraft:gradient", "axis": "z", "from_coordinate": -CLIMAT, "from_value": -1.0,
            "to_coordinate": CLIMAT, "to_value": 1.0}},
        "right": {"type": "minecraft:mul", "left": 0.55, "right": lire(fichiers["minecraft:overworld/temperature"])}})

    # 2. Réglages du relief : ceux de Minecraft, avec le routeur et le point d'apparition redirigés
    reglages = rediriger(lire(vanilla / "noise_settings/overworld.json"), modifiees)
    reglages["material_rule"] = f"{MODID}:eldoria"
    ecrire(wg / "noise_settings/eldoria.json", reglages)

    # 3. Surfaces propres aux biomes d'Eldoria, puis les règles de Minecraft
    def si_biome(biome, regle):
        return {"type": "minecraft:condition", "if_true": {"type": "minecraft:biome", "biome_is": f"{MODID}:{biome}"},
                "then_run": regle}
    def bloc(nom):
        return {"type": "minecraft:block", "result_state": nom}
    surface_calcinee = {"type": "minecraft:sequence", "sequence": [
        {"type": "minecraft:condition", "if_true": "minecraft:on_floor", "then_run": {"type": "minecraft:sequence", "sequence": [
            {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface",
                                                         "min_threshold": 0.25, "max_threshold": 0.32},
             "then_run": bloc("minecraft:magma_block")},
            {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface",
                                                         "min_threshold": -0.1, "max_threshold": 0.25},
             "then_run": bloc("minecraft:basalt")},
            bloc(f"{MODID}:roche_calcinee")]}},
        {"type": "minecraft:condition", "if_true": "minecraft:under_floor", "then_run": bloc(f"{MODID}:roche_calcinee")}]}
    surface_givre = {"type": "minecraft:sequence", "sequence": [
        {"type": "minecraft:condition", "if_true": "minecraft:on_floor", "then_run": {"type": "minecraft:sequence", "sequence": [
            {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface",
                                                         "min_threshold": 0.35, "max_threshold": 1.0},
             "then_run": bloc("minecraft:packed_ice")},
            bloc("minecraft:snow_block")]}},
        {"type": "minecraft:condition", "if_true": "minecraft:under_floor", "then_run": bloc(f"{MODID}:pierre_de_givre")}]}
    ecrire(wg / f"material_rule/eldoria.json", {"type": "minecraft:sequence", "sequence": [
        "minecraft:bedrock_floor",
        {"type": "minecraft:condition", "if_true": {"type": "minecraft:above_preliminary_surface"},
         "then_run": {"type": "minecraft:sequence", "sequence": [
             si_biome("terres_calcinees", surface_calcinee),
             si_biome("marches_du_givre", surface_givre)]}},
        # sols des grottes des Profondeurs Luminescentes : mycélium qui luit
        si_biome("profondeurs_luminescentes", {"type": "minecraft:condition", "if_true": "minecraft:on_floor",
                                               "then_run": bloc(f"{MODID}:mycelium_luminescent")}),
        "minecraft:overworld"]})

    # 4. Biomes : on part d'un biome de Minecraft proche, avec les couleurs et les minerais d'Eldoria
    biomes_vanilla = vanilla / "biome"
    tous = dict(BIOMES_ELDORIA, **BIOME_SOUTERRAIN)
    langues = {}
    for id_, b in tous.items():
        d = copy.deepcopy(lire(biomes_vanilla / f"{b['base']}.json"))
        d.setdefault("attributes", {})["minecraft:visual/sky_color"] = b["ciel"]
        d.setdefault("effects", {})["water_color"] = b["eau"]
        minerais = d["features"][6] if len(d["features"]) > 6 else []
        # Ordre alphabétique obligatoire : les modificateurs de biomes de NeoForge ajoutent ces minerais aux biomes
        # de Minecraft dans cet ordre, et un même couple de caractéristiques doit garder le même ordre partout.
        for m in sorted(b["minerais"]):
            if f"{MODID}:{m}" not in minerais:
                minerais.append(f"{MODID}:{m}")
        if id_ == "terres_calcinees":
            # beaucoup plus de lacs de lave en surface (une même caractéristique ne peut pas être répétée)
            lac = lire(vanilla / "placed_feature/lake_lava_surface.json")
            for modif in lac["placement"]:
                if modif.get("type") == "minecraft:rarity_filter":
                    modif["chance"] = max(1, modif["chance"] // 10)
            ecrire(wg / "placed_feature/lacs_de_lave_calcines.json", lac)
            d["features"][1].append(f"{MODID}:lacs_de_lave_calcines")
        ecrire(wg / "biome" / f"{id_}.json", d)
        langues[id_] = b["nom"]

    # 5. Source des biomes : les biomes d'Eldoria sur terre, ceux de Minecraft pour la mer, les plages et les rivières
    entrees = []
    def entree(biome, temperature=(-1.0, 1.0), humidity=(-1.0, 1.0), continentalness=TERRE,
               erosion=(-1.0, 1.0), weirdness=(-1.0, 1.0), depth=0.0, offset=0.0):
        entrees.append({"biome": biome, "parameters": {
            "temperature": list(temperature), "humidity": list(humidity), "continentalness": list(continentalness),
            "erosion": list(erosion), "weirdness": list(weirdness),
            "depth": list(depth) if isinstance(depth, (list, tuple)) else depth, "offset": offset}})
    # Les biomes de terre couvrent toute la profondeur (les grottes ordinaires suivent le biome du dessus) avec un
    # léger décalage : là où ils se chevauchent, les rivières et le biome souterrain l'emportent.
    for id_, b in BIOMES_ELDORIA.items():
        for c in b["climat"]:
            entree(f"{MODID}:{id_}", c["temperature"], c["humidity"], depth=(0.0, 1.0), offset=0.05)
    for id_, b in BIOME_SOUTERRAIN.items():
        for c in b["climat"]:
            entree(f"{MODID}:{id_}", c["temperature"], c["humidity"], depth=c["depth"])
    # rivières : bande étroite de bizarrerie autour de 0, à l'intérieur des terres
    entree("minecraft:frozen_river", (-1.0, -0.55), weirdness=(-0.03, 0.03), continentalness=(-0.11, 0.3), erosion=(0.3, 1.0))
    entree("minecraft:river", (-0.55, 1.0), weirdness=(-0.03, 0.03), continentalness=(-0.11, 0.3), erosion=(0.3, 1.0))
    # plages
    entree("minecraft:snowy_beach", (-1.0, -0.55), continentalness=(-0.19, -0.11))
    entree("minecraft:beach", (-0.55, 0.55), continentalness=(-0.19, -0.11))
    entree("minecraft:stony_shore", (0.55, 1.0), continentalness=(-0.19, -0.11))
    # mers
    entree("minecraft:frozen_ocean", (-1.0, -0.55), continentalness=(-0.455, -0.19))
    entree("minecraft:ocean", (-0.55, 0.55), continentalness=(-0.455, -0.19))
    entree("minecraft:warm_ocean", (0.55, 1.0), continentalness=(-0.455, -0.19))
    entree("minecraft:deep_frozen_ocean", (-1.0, -0.55), continentalness=(-1.2, -0.455))
    entree("minecraft:deep_ocean", (-0.55, 0.55), continentalness=(-1.2, -0.455))
    entree("minecraft:deep_lukewarm_ocean", (0.55, 1.0), continentalness=(-1.2, -0.455))

    # 6. Type de monde Eldoria (Nether et End identiques à Minecraft)
    preset = lire(vanilla / "world_preset/normal.json")
    preset["dimensions"]["minecraft:overworld"]["generator"] = {
        "type": "minecraft:noise", "settings": f"{MODID}:eldoria",
        "biome_source": {"type": "minecraft:multi_noise", "biomes": entrees}}
    ecrire(wg / "world_preset/eldoria.json", preset)
    ecrire(res / "data/minecraft/tags/worldgen/world_preset/normal.json",
           {"replace": False, "values": [f"{MODID}:eldoria"]})
    return langues


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage : python3 outils/generer_monde.py <racine du dépôt> <data/minecraft/worldgen extrait>")
    langues = generer(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
    print(f"Eldoria générée : {len(langues)} biomes")
    print(json.dumps(langues, ensure_ascii=False))
