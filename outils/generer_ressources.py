#!/usr/bin/env python3
"""
Génère tous les fichiers de ressources des métaux du mod Les Terres Oubliées :
textures (PNG 16x16 dessinées procéduralement, aucune texture Mojang copiée), modèles, états de blocs,
définitions d'objets, tables de butin, recettes, tags, traductions et génération des minerais.

Usage :  python3 outils/generer_ressources.py <racine du dépôt>

Pour ajouter un métal : ajouter une entrée dans METAUX (et la même dans resources/Metal.java), puis relancer.
"""
import json
import random
import sys
from pathlib import Path

from PIL import Image

MODID = "terresoubliees"

# nom : identifiant (identique à Metal.java)
# c   : nom anglais pour les tags communs « c: » (compatibilité avec les autres mods)
# couleurs : (ombre, base, clair, reflet) du métal
# filon : taille du filon, nombre de filons par chunk, hauteur min et max (forme trapèze)
METAUX = [
    {
        "nom": "etain",
        "c": "tin",
        "fr": {"metal": "étain", "de": "d'étain"},
        "en": {"metal": "Tin"},
        "couleurs": ((0x6E, 0x7A, 0x88), (0xA9, 0xB4, 0xBF), (0xCF, 0xD7, 0xDE), (0xF0, 0xF4, 0xF7)),
        "filon": {"taille": 9, "nombre": 12, "min": -16, "max": 112},
        "xp": 0.7,
    },
]


# ---------------------------------------------------------------------------------------------- outils

def ecrire_json(chemin: Path, donnees) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(donnees, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def ecrire_png(chemin: Path, image: Image.Image) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    image.save(chemin)


def gris(v: int, dv: int = 0):
    return (v, v + dv, v + 2 * dv, 255)


# ---------------------------------------------------------------------------------------------- textures

def fond_pierre(graine: int, profond: bool) -> Image.Image:
    """Pierre (ou ardoise des abîmes) dessinée par bruit, avec quelques fissures sombres."""
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16))
    teintes = [0x3A, 0x42, 0x49, 0x50, 0x57] if profond else [0x70, 0x79, 0x81, 0x89, 0x92]
    poids = [1, 3, 4, 3, 1]
    for y in range(16):
        # L'ardoise des abîmes est striée horizontalement.
        decalage = (r.choice([-1, 0, 0, 1]) * 4) if profond and y % 3 == 0 else 0
        for x in range(16):
            v = r.choices(teintes, poids)[0] + decalage
            img.putpixel((x, y), gris(max(0, v), 1 if profond else 0))
    for _ in range(3):
        x, y = r.randrange(16), r.randrange(16)
        for _ in range(r.randint(2, 4)):
            v = teintes[0] - 8
            img.putpixel((x % 16, y % 16), gris(max(0, v)))
            x += r.choice([0, 1])
            y += r.choice([0, 1])
    return img


def ajouter_filon(img: Image.Image, couleurs, graine: int) -> Image.Image:
    """Dépose des amas de métal avec une ombre en bas à droite pour donner du relief."""
    ombre, base, clair, reflet = [c + (255,) for c in couleurs]
    r = random.Random(graine)
    amas = [(2, 2), (10, 1), (6, 7), (12, 10), (2, 11)]
    for cx, cy in amas:
        cx += r.randint(-1, 1)
        cy += r.randint(-1, 1)
        forme = r.choice([
            [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2)],
            [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)],
            [(0, 0), (1, 0), (2, 0), (1, 1), (2, 1)],
            [(1, 0), (0, 1), (1, 1), (2, 1), (2, 2)],
        ])
        for dx, dy in forme:
            x, y = (cx + dx) % 16, (cy + dy) % 16
            img.putpixel((x, y), r.choice([base, base, clair]))
            ox, oy = (x + 1) % 16, (y + 1) % 16
            if (ox - cx, oy - cy) not in forme:
                img.putpixel((ox, oy), ombre)
        img.putpixel((cx % 16, cy % 16), reflet)
    return img


def bloc_metal(couleurs, graine: int) -> Image.Image:
    """Bloc de métal : quatre plaques rivetées avec bordure."""
    ombre, base, clair, reflet = [c + (255,) for c in couleurs]
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16), base)
    for y in range(16):
        for x in range(16):
            bord_ext = x in (0, 15) or y in (0, 15)
            joint = x in (7, 8) or y in (7, 8)
            if bord_ext or x == 8 or y == 8:
                img.putpixel((x, y), ombre)
            elif x == 7 or y == 7:
                img.putpixel((x, y), clair)
            elif x in (1, 9) or y in (1, 9):
                img.putpixel((x, y), clair if not joint else base)
            elif r.random() < 0.12:
                img.putpixel((x, y), clair)
    for x, y in [(2, 2), (13, 2), (2, 13), (13, 13), (5, 5), (10, 10)]:
        img.putpixel((x, y), reflet)
    return img


def bloc_brut(couleurs, graine: int) -> Image.Image:
    """Bloc de métal brut : masse irrégulière de pépites."""
    ombre, base, clair, reflet = [c + (255,) for c in couleurs]
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), r.choices([ombre, base, clair], [3, 5, 2])[0])
    for _ in range(10):
        x, y = r.randrange(15), r.randrange(15)
        img.putpixel((x, y), reflet)
        img.putpixel((x + 1, y + 1), ombre)
    return img


# Formes 16x16 des objets : « . » transparent, o ombre, b base, c clair, r reflet, n contour sombre
FORME_LINGOT = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "......nnnnnnn...",
    ".....nrrcccccn..",
    "....nccbbbbbcbn.",
    "...nccbbbbbcbon.",
    "..nnnnnnnnnbbon.",
    "..nrcccccccnbon.",
    "..ncbbbbbbbnon..",
    "..nbbbbbbbbnn...",
    "..noooooooon....",
    "...nnnnnnnn.....",
    "................",
]

FORME_BRUT = [
    "................",
    "................",
    "................",
    "......nnnn......",
    ".....nrccbn.....",
    "...nnccbbbonn...",
    "..ncrcbbbbbcon..",
    "..ncbbbbobbbbon.",
    ".ncbbbboobbbbon.",
    ".ncbbobbbbbcbon.",
    ".nbbbbbbbbbbon..",
    "..nbobbbbbbon...",
    "..nnoooboonn....",
    "....nnnnnn......",
    "................",
    "................",
]


def objet(forme, couleurs) -> Image.Image:
    ombre, base, clair, reflet = [c + (255,) for c in couleurs]
    contour = (max(0, couleurs[0][0] - 45), max(0, couleurs[0][1] - 45), max(0, couleurs[0][2] - 40), 255)
    table = {"o": ombre, "b": base, "c": clair, "r": reflet, "n": contour}
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, ligne in enumerate(forme):
        for x, ch in enumerate(ligne):
            if ch in table:
                img.putpixel((x, y), table[ch])
    return img


# ---------------------------------------------------------------------------------------------- données

def butin_minerai(id_minerai: str, id_brut: str) -> dict:
    """Format 26.3 : « condition » / « modifier » (l'ancien « conditions » / « functions » n'est plus lu)."""
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "entries": [{
                "type": "minecraft:alternatives",
                "children": [
                    {"type": "minecraft:item", "condition": "minecraft:tool/can_silk_touch",
                     "name": f"{MODID}:{id_minerai}"},
                    {"type": "minecraft:item", "name": f"{MODID}:{id_brut}",
                     "modifier": [
                         {"type": "minecraft:apply_bonus", "enchantment": "minecraft:fortune",
                          "formula": "minecraft:ore_drops"},
                         {"type": "minecraft:explosion_decay"},
                     ]},
                ],
            }],
        }],
        "random_sequence": f"{MODID}:blocks/{id_minerai}",
    }


def butin_simple(id_bloc: str) -> dict:
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "condition": {"type": "minecraft:survives_explosion"},
            "entries": [{"type": "minecraft:item", "name": f"{MODID}:{id_bloc}"}],
        }],
        "random_sequence": f"{MODID}:blocks/{id_bloc}",
    }


def cuisson(type_, ingredient, resultat, xp, duree) -> dict:
    return {"type": type_, "category": "misc", "ingredient": ingredient,
            "result": {"id": resultat}, "experience": xp, "cookingtime": duree}


def compacter(ingredient, resultat) -> dict:
    return {"type": "minecraft:crafting_shaped", "category": "building",
            "pattern": ["###", "###", "###"], "key": {"#": ingredient},
            "result": {"id": resultat, "count": 1}}


def decompacter(ingredient, resultat) -> dict:
    return {"type": "minecraft:crafting_shapeless", "category": "misc",
            "ingredients": [ingredient], "result": {"id": resultat, "count": 9}}


def tag(valeurs) -> dict:
    return {"replace": False, "values": sorted(valeurs)}


# ---------------------------------------------------------------------------------------------- génération

def generer(racine: Path) -> None:
    res = racine / "src/main/resources"
    assets = res / "assets" / MODID
    data = res / "data" / MODID
    lang_fr = {f"itemGroup.{MODID}.ressources": "Terres Oubliées — Ressources"}
    lang_en = {f"itemGroup.{MODID}.ressources": "Forgotten Lands — Resources"}
    pioche, outil_pierre = [], []
    tags_c_bloc, tags_c_objet = {}, {}

    for i, m in enumerate(METAUX):
        n, c, coul = m["nom"], m["c"], m["couleurs"]
        ids = {
            "minerai": f"minerai_{n}", "profond": f"minerai_{n}_profond",
            "bloc": f"bloc_{n}", "bloc_brut": f"bloc_{n}_brut",
            "brut": f"{n}_brut", "lingot": f"lingot_{n}",
        }
        g = 1000 * (i + 1)

        # Textures
        tex = assets / "textures"
        ecrire_png(tex / "block" / f"{ids['minerai']}.png", ajouter_filon(fond_pierre(g, False), coul, g + 1))
        ecrire_png(tex / "block" / f"{ids['profond']}.png", ajouter_filon(fond_pierre(g + 2, True), coul, g + 1))
        ecrire_png(tex / "block" / f"{ids['bloc']}.png", bloc_metal(coul, g + 3))
        ecrire_png(tex / "block" / f"{ids['bloc_brut']}.png", bloc_brut(coul, g + 4))
        ecrire_png(tex / "item" / f"{ids['brut']}.png", objet(FORME_BRUT, coul))
        ecrire_png(tex / "item" / f"{ids['lingot']}.png", objet(FORME_LINGOT, coul))

        # Blocs : état, modèle, objet, butin
        blocs = [ids["minerai"], ids["profond"], ids["bloc"], ids["bloc_brut"]]
        for b in blocs:
            ecrire_json(assets / "blockstates" / f"{b}.json", {"variants": {"": {"model": f"{MODID}:block/{b}"}}})
            ecrire_json(assets / "models/block" / f"{b}.json",
                        {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MODID}:block/{b}"}})
            ecrire_json(assets / "items" / f"{b}.json",
                        {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{b}"}})
        ecrire_json(data / "loot_table/blocks" / f"{ids['minerai']}.json", butin_minerai(ids["minerai"], ids["brut"]))
        ecrire_json(data / "loot_table/blocks" / f"{ids['profond']}.json", butin_minerai(ids["profond"], ids["brut"]))
        ecrire_json(data / "loot_table/blocks" / f"{ids['bloc']}.json", butin_simple(ids["bloc"]))
        ecrire_json(data / "loot_table/blocks" / f"{ids['bloc_brut']}.json", butin_simple(ids["bloc_brut"]))
        pioche += blocs
        outil_pierre += blocs

        # Objets simples
        for o in (ids["brut"], ids["lingot"]):
            ecrire_json(assets / "models/item" / f"{o}.json",
                        {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/{o}"}})
            ecrire_json(assets / "items" / f"{o}.json",
                        {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{o}"}})

        # Recettes
        rec = data / "recipe"
        q = lambda s: f"{MODID}:{s}"  # noqa: E731
        minerais = [q(ids["minerai"]), q(ids["profond"])]
        ecrire_json(rec / f"{ids['lingot']}_four_brut.json",
                    cuisson("minecraft:smelting", q(ids["brut"]), q(ids["lingot"]), m["xp"], 200))
        ecrire_json(rec / f"{ids['lingot']}_haut_fourneau_brut.json",
                    cuisson("minecraft:blasting", q(ids["brut"]), q(ids["lingot"]), m["xp"], 100))
        ecrire_json(rec / f"{ids['lingot']}_four_minerai.json",
                    cuisson("minecraft:smelting", minerais, q(ids["lingot"]), m["xp"], 200))
        ecrire_json(rec / f"{ids['lingot']}_haut_fourneau_minerai.json",
                    cuisson("minecraft:blasting", minerais, q(ids["lingot"]), m["xp"], 100))
        ecrire_json(rec / f"{ids['bloc']}.json", compacter(q(ids["lingot"]), q(ids["bloc"])))
        ecrire_json(rec / f"{ids['lingot']}_depuis_bloc.json", decompacter(q(ids["bloc"]), q(ids["lingot"])))
        ecrire_json(rec / f"{ids['bloc_brut']}.json", compacter(q(ids["brut"]), q(ids["bloc_brut"])))
        ecrire_json(rec / f"{ids['brut']}_depuis_bloc.json", decompacter(q(ids["bloc_brut"]), q(ids["brut"])))

        # Génération : minerai dans l'Overworld en attendant l'île d'Eldoria (phase 2)
        f = m["filon"]
        ecrire_json(data / "worldgen/feature" / f"{ids['minerai']}.json", {
            "type": "minecraft:ore", "size": f["taille"], "discard_chance_on_air_exposure": 0.0,
            "targets": [
                {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"},
                 "state": q(ids["minerai"])},
                {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:deepslate_ore_replaceables"},
                 "state": q(ids["profond"])},
            ],
        })
        ecrire_json(data / "worldgen/placed_feature" / f"{ids['minerai']}.json", {
            "feature": q(ids["minerai"]),
            "placement": [
                {"type": "minecraft:count", "count": f["nombre"]},
                {"type": "minecraft:in_square"},
                {"type": "minecraft:height_range", "height": {
                    "type": "minecraft:trapezoid",
                    "min_inclusive": {"absolute": f["min"]}, "max_inclusive": {"absolute": f["max"]}}},
                {"type": "minecraft:biome"},
            ],
        })
        ecrire_json(data / "neoforge/biome_modifier" / f"{ids['minerai']}.json", {
            "type": "neoforge:add_features", "biomes": "#minecraft:is_overworld",
            "features": q(ids["minerai"]), "step": "underground_ores",
        })

        # Tags communs (c:) pour la compatibilité avec les autres mods
        for d in (tags_c_bloc, tags_c_objet):
            d.setdefault(f"ores/{c}", []).extend(minerais)
            d.setdefault(f"storage_blocks/{c}", []).append(q(ids["bloc"]))
            d.setdefault(f"storage_blocks/raw_{c}", []).append(q(ids["bloc_brut"]))
        tags_c_objet.setdefault(f"ingots/{c}", []).append(q(ids["lingot"]))
        tags_c_objet.setdefault(f"raw_materials/{c}", []).append(q(ids["brut"]))

        # Traductions
        de, en = m["fr"]["de"], m["en"]["metal"]
        met = m["fr"]["metal"]
        lang_fr.update({
            f"block.{MODID}.{ids['minerai']}": f"Minerai {de}",
            f"block.{MODID}.{ids['profond']}": f"Minerai {de} des abîmes",
            f"block.{MODID}.{ids['bloc']}": f"Bloc {de}",
            f"block.{MODID}.{ids['bloc_brut']}": f"Bloc {de} brut",
            f"item.{MODID}.{ids['brut']}": f"{met[0].upper()}{met[1:]} brut",
            f"item.{MODID}.{ids['lingot']}": f"Lingot {de}",
        })
        lang_en.update({
            f"block.{MODID}.{ids['minerai']}": f"{en} Ore",
            f"block.{MODID}.{ids['profond']}": f"Deepslate {en} Ore",
            f"block.{MODID}.{ids['bloc']}": f"Block of {en}",
            f"block.{MODID}.{ids['bloc_brut']}": f"Block of Raw {en}",
            f"item.{MODID}.{ids['brut']}": f"Raw {en}",
            f"item.{MODID}.{ids['lingot']}": f"{en} Ingot",
        })

    q = lambda s: f"{MODID}:{s}"  # noqa: E731
    mc = res / "data/minecraft/tags/block"
    ecrire_json(mc / "mineable/pickaxe.json", tag(q(b) for b in pioche))
    ecrire_json(mc / "needs_stone_tool.json", tag(q(b) for b in outil_pierre))
    for chemin, valeurs in tags_c_bloc.items():
        ecrire_json(res / "data/c/tags/block" / f"{chemin}.json", tag(valeurs))
    for chemin, valeurs in tags_c_objet.items():
        ecrire_json(res / "data/c/tags/item" / f"{chemin}.json", tag(valeurs))
    ecrire_json(assets / "lang/fr_fr.json", dict(sorted(lang_fr.items())))
    ecrire_json(assets / "lang/en_us.json", dict(sorted(lang_en.items())))
    print(f"{len(METAUX)} métal(aux) généré(s) dans {res}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage : python3 outils/generer_ressources.py <racine du dépôt>")
    generer(Path(sys.argv[1]).resolve())
