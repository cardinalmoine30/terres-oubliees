"""Aperçu d'un ensemble de blocs (plan de village ou structure) avec le moteur rendu3d : modèles de blocs proches de
Minecraft (escaliers, dalles, vitres, barrières, portes, trappes, lanternes, échelles, plantes…), occlusion ambiante,
teintes de biome, sol d'herbe et quelques touffes autour.

    python3 outils/apercu_monde.py chaumiere sortie.png"""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from batisseur import decouper  # noqa: E402
from rendu3d import Rendu, charger  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
DOSSIERS = [RACINE / "src/main/resources/assets/terresoubliees/textures/block",
            RACINE / "src/main/resources/resourcepacks/rustique/assets/minecraft/textures/block"]
HERBE = np.array([0.57, 0.74, 0.35])
FEUILLAGE = np.array([0.47, 0.67, 0.18])
SAPIN = np.array([0.38, 0.6, 0.38])

_cache = {}


def _uni(c, n=16, bruit=0.06, graine=0):
    rng = np.random.default_rng(graine)
    t = np.ones((n, n, 4))
    t[..., :3] = np.clip(np.array(c) * (1 + rng.normal(0, bruit, (n, n, 1))), 0, 1)
    return t


def _substitut(nom):
    """Textures d'aperçu pour les blocs que le pack Rustique ne repeint pas (le jeu utilisera les siennes)."""
    if nom in ("lantern", "lantern_hanging"):
        t = _uni((0.25, 0.25, 0.28), 16, 0.05, 1)
        t[4:12, 4:12, :3] = (1.0, 0.82, 0.45)
        return t
    if nom == "soul_lantern":
        t = _uni((0.22, 0.24, 0.28), 16, 0.05, 1)
        t[4:12, 4:12, :3] = (0.45, 0.85, 1.0)
        return t
    if nom == "gold_block":
        return _uni((0.95, 0.78, 0.25), 16, 0.08, 17)
    if nom in ("bone_block", "bone_block_side", "bone_block_top"):
        return _uni((0.86, 0.83, 0.72), 16, 0.06, 13)
    if nom == "torch":
        t = np.zeros((16, 16, 4))
        t[6:16, 7:9] = (0.45, 0.32, 0.18, 1)
        t[4:7, 7:9] = (1.0, 0.85, 0.4, 1)
        return t
    if nom == "cobweb":
        t = np.zeros((16, 16, 4))
        for i in range(16):
            t[i, i] = t[i, 15 - i] = t[8, i] = t[i, 8] = (0.9, 0.9, 0.9, 1)
        return t
    if nom == "iron_bars":
        t = np.zeros((16, 16, 4))
        t[:, ::4] = (0.32, 0.33, 0.36, 1)
        t[::5, :] = (0.32, 0.33, 0.36, 1)
        return t
    if nom == "eau":
        t = _uni((0.24, 0.42, 0.78), 16, 0.08, 9)
        t[..., 3] = 1
        return t
    if nom == "chaudron":
        return _uni((0.25, 0.26, 0.28), 16, 0.08, 10)
    if nom in ("raw_iron_block",):
        t = _uni((0.62, 0.5, 0.42), 16, 0.16, 21)
        return t
    if nom.startswith("target"):
        t = _uni((0.86, 0.8, 0.62), 16, 0.05, 22)
        for r, c in ((7, (0.75, 0.15, 0.12)), (5, (0.92, 0.9, 0.85)), (3, (0.75, 0.15, 0.12))):
            t[8 - r:8 + r, 8 - r:8 + r, :3] = c
        return t
    if nom.endswith("_carpet"):
        c = {"brown": (0.45, 0.3, 0.18), "red": (0.62, 0.16, 0.14)}.get(nom.split("_")[0], (0.45, 0.3, 0.18))
        return _uni(c, 16, 0.08, 23)
    if nom == "coal_block":
        return _uni((0.11, 0.11, 0.12), 16, 0.18, 11)
    if nom == "composter":
        return charger(DOSSIERS[1] / "spruce_planks.png")
    if nom in ("moss_block",):
        return _uni((0.36, 0.45, 0.18), 16, 0.12, 2)
    if nom == "vine":
        t = np.zeros((16, 16, 4))
        rng = np.random.default_rng(3)
        m = rng.random((16, 16)) < 0.45
        t[m] = (0.36, 0.52, 0.2, 1)
        return t
    if nom.endswith("_wool") or nom == "bed":
        c = {"red": (0.62, 0.16, 0.14), "white": (0.9, 0.9, 0.88), "blue": (0.22, 0.3, 0.6)}.get(nom.split("_")[0], (0.62, 0.16, 0.14))
        return _uni(c, 16, 0.05, 4)
    if nom == "chest":
        t = _uni((0.55, 0.38, 0.2), 16, 0.08, 5)
        t[6:8, :, :3] = (0.3, 0.2, 0.12)
        t[7:10, 7:9, :3] = (0.75, 0.75, 0.7)
        return t
    if nom == "lodestone":
        return _uni((0.45, 0.45, 0.48), 16, 0.08, 6)
    if nom == "candle":
        return _uni((0.92, 0.88, 0.75), 16, 0.03, 7)
    if nom in ("poppy", "dandelion", "cornflower", "oxeye_daisy"):
        t = np.zeros((16, 16, 4))
        t[7:16, 7:9] = (0.3, 0.55, 0.2, 1)
        c = {"poppy": (0.85, 0.15, 0.1), "dandelion": (1.0, 0.85, 0.2), "cornflower": (0.35, 0.45, 0.95),
             "oxeye_daisy": (0.95, 0.95, 0.9)}[nom]
        t[3:7, 6:10] = (*c, 1)
        return t
    if nom == "spruce_trapdoor":
        t = charger(DOSSIERS[1] / "spruce_planks.png")
        t = t.copy()
        h = t.shape[0]
        t[h // 2 - 1:h // 2 + 1, :, :3] *= 0.6
        return t
    if nom == "spruce_fence":
        return charger(DOSSIERS[1] / "spruce_planks.png")
    if nom == "campfire_log":
        return charger(DOSSIERS[1] / "spruce_log.png")
    return _uni((1, 0, 1), 16, 0, 0)


def tex(nom):
    if nom in _cache:
        return _cache[nom]
    t = None
    for d in DOSSIERS:
        p = d / f"{nom}.png"
        if p.exists():
            t = charger(p)
            break
    if t is None:
        t = _substitut(nom)
    _cache[nom] = t
    return t


# ============================================================================================ modèles de blocs

def _rot_boite(b, facing):
    """Tourne une boîte (définie pour « north ») autour de l'axe vertical du bloc."""
    x0, y0, z0, x1, y1, z1 = b
    if facing == "north":
        return b
    if facing == "south":
        return (1 - x1, y0, 1 - z1, 1 - x0, y1, 1 - z0)
    if facing == "east":
        return (1 - z1, y0, x0, 1 - z0, y1, x1)
    if facing == "west":
        return (z0, y0, 1 - x1, z1, y1, 1 - x0)
    return b


def textures_bloc(n, p):
    """(dessus, dessous, côté) d'un bloc plein."""
    base = n
    for suf in ("_escalier", "_dalle", "_stairs", "_slab", "_wall"):
        if base.endswith(suf):
            base = base[: -len(suf)]
    alias = {"stone_brick": "stone_bricks", "cobblestone_wall": "cobblestone", "spruce": "spruce_planks",
             "oak": "oak_planks", "mossy_cobblestone": "mossy_cobblestone", "brick": "bricks",
             "deepslate_brick": "deepslate_bricks", "deepslate_tile": "deepslate_tiles"}
    base = alias.get(base, base)
    if not any((d / f"{base}.png").exists() for d in DOSSIERS) and any((d / f"{base}_planks.png").exists() for d in DOSSIERS):
        base = base + "_planks"
    speciaux = {
        "hay_block": ("hay_block_top", "hay_block_top", "hay_block_side"),
        "barrel": ("barrel_top", "barrel_bottom", "barrel_side"),
        "crafting_table": ("crafting_table_top", "oak_planks", "crafting_table_front"),
        "grass_block": ("grass_block_top", "dirt", "grass_block_side"),
        "dirt_path": ("dirt_path_top", "dirt", "dirt_path_side"),
        "pierre_de_fondation": ("pierre_de_fondation_dessus", "moellons", "pierre_de_fondation"),
        "smoker": ("smoker_top", "smoker_bottom", "smoker_front"),
        "furnace": ("furnace_top", "furnace_top", "furnace_front"),
        "bookshelf": ("oak_planks", "oak_planks", "bookshelf"),
        "sandstone": ("sandstone_top", "sandstone_bottom", "sandstone"),
        "smooth_stone": ("smooth_stone", "smooth_stone", "smooth_stone_slab_side"),
        "farmland": ("farmland_moist", "dirt", "dirt"),
        "smithing_table": ("smithing_table_top", "smithing_table_bottom", "smithing_table_front"),
        "fonderie": ("fonderie_dessus", "moellons", "fonderie_cote"),
        "anvil": ("smooth_stone", "smooth_stone", "smooth_stone"),
        "pumpkin": ("pumpkin_top", "pumpkin_top", "pumpkin_side"),
        "melon": ("melon_top", "melon_top", "melon_side"),
        "composter": ("spruce_planks", "spruce_planks", "spruce_planks"),
        "stonecutter": ("smooth_stone", "smooth_stone", "smooth_stone_slab_side"),
        "cake": ("cake_top", "cake_bottom", "cake_side"),
        "dispenser": ("furnace_top", "furnace_top", "furnace_side"),
    }
    if base in speciaux:
        return speciaux[base]
    if base.endswith("_log") or base.endswith("_wood"):
        return (base + "_top", base + "_top", base)
    return (base, base, base)


def elements(etat, voisin=None):
    """Liste d'éléments [(boîte (0..1), textures {face: nom}, options)] décrivant le bloc."""
    nom, p = decouper(etat)
    n = nom.split(":")[1]
    f = p.get("facing", "north")
    dessus, dessous, cote = textures_bloc(n, p)
    plein = {"dessus": dessus, "dessous": dessous, "nord": cote, "sud": cote, "est": cote, "ouest": cote}
    if n in ("air", "cave_air", "void_air", "barrier", "light"):
        return []
    if n.endswith("_log") or n.endswith("_wood") or n == "poutre":
        axe = p.get("axis", "y")
        bout, ecorce = (("poutre_bout", "poutre") if n == "poutre" else (dessus, cote))
        plein = {"dessus": bout, "dessous": bout, "nord": ecorce, "sud": ecorce, "est": ecorce, "ouest": ecorce}
        if axe == "y":
            return [((0, 0, 0, 1, 1, 1), plein, {})]
        if axe == "x":
            return [((0, 0, 0, 1, 1, 1), {"dessus": ecorce, "dessous": ecorce, "nord": ecorce, "sud": ecorce,
                                           "est": bout, "ouest": bout}, {})]
        return [((0, 0, 0, 1, 1, 1), {"dessus": ecorce, "dessous": ecorce, "nord": bout, "sud": bout,
                                       "est": ecorce, "ouest": ecorce}, {})]
    if n == "cake":
        return [((1 / 16, 0, 1 / 16, 15 / 16, 0.5, 15 / 16), plein, {})]
    if n == "stonecutter":
        return [((0, 0, 0, 1, 9 / 16, 1), plein, {})]
    if n.endswith("_wall") and n not in ("wall_torch",):
        return [((0.25, 0, 0.25, 0.75, 1, 0.75), plein, {})]
    if "stairs" in n or "escalier" in n:
        if p.get("half", "bottom") == "bottom":
            bs = [(0, 0, 0, 1, 0.5, 1), _rot_boite((0, 0.5, 0, 1, 1, 0.5), f)]
        else:
            bs = [(0, 0.5, 0, 1, 1, 1), _rot_boite((0, 0, 0, 1, 0.5, 0.5), f)]
        return [(b, plein, {}) for b in bs]
    if "slab" in n or "dalle" in n:
        t = p.get("type", "bottom")
        b = {"bottom": (0, 0, 0, 1, 0.5, 1), "top": (0, 0.5, 0, 1, 1, 1)}.get(t, (0, 0, 0, 1, 1, 1))
        return [(b, plein, {})]
    if "glass_pane" in n:
        tv = {k: "glass" for k in plein}
        tv["dessus"] = tv["dessous"] = "glass_pane_top"
        out = [((7 / 16, 0, 7 / 16, 9 / 16, 1, 9 / 16), tv, {"translucide": True})]
        bras = {"north": (7 / 16, 0, 0, 9 / 16, 1, 7 / 16), "south": (7 / 16, 0, 9 / 16, 9 / 16, 1, 1),
                "west": (0, 0, 7 / 16, 7 / 16, 1, 9 / 16), "east": (9 / 16, 0, 7 / 16, 1, 1, 9 / 16)}
        for d, b in bras.items():
            if p.get(d) == "true":
                out.append((b, tv, {"translucide": True}))
        return out
    if n == "water":
        return [((0, 0, 0, 1, 14 / 16, 1), {"dessus": "eau"}, {})]
    if n == "water_cauldron":
        fer = {k: "chaudron" for k in plein}
        return [((0, 3 / 16, 0, 1, 1, 1), fer, {}), ((2 / 16, 3 / 16, 2 / 16, 14 / 16, 15 / 16, 14 / 16), {"dessus": "eau"}, {})]
    if n in ("chain", "iron_chain"):
        return [((7 / 16, 0, 7 / 16, 9 / 16, 1, 9 / 16), {k: "chaudron" for k in plein}, {})]
    if n == "anvil":
        fer = {k: "chaudron" for k in plein}
        return [((2 / 16, 0, 2 / 16, 14 / 16, 4 / 16, 14 / 16), fer, {}), ((4 / 16, 4 / 16, 5 / 16, 12 / 16, 9 / 16, 11 / 16), fer, {}),
                ((0, 9 / 16, 3 / 16, 1, 15 / 16, 13 / 16), fer, {})]
    if n == "grindstone":
        return [((4 / 16, 2 / 16, 2 / 16, 12 / 16, 14 / 16, 14 / 16), {k: "smooth_stone" for k in plein}, {}),
                ((2 / 16, 0, 6 / 16, 4 / 16, 10 / 16, 10 / 16), {k: "spruce_planks" for k in plein}, {}),
                ((12 / 16, 0, 6 / 16, 14 / 16, 10 / 16, 10 / 16), {k: "spruce_planks" for k in plein}, {})]
    if n == "fonderie":
        face = "fonderie_face_allumee" if p.get("lit") == "true" else "fonderie_face"
        tf = {"dessus": "fonderie_dessus", "dessous": "moellons", "nord": "fonderie_cote", "sud": "fonderie_cote",
              "est": "fonderie_cote", "ouest": "fonderie_cote"}
        tf[{"north": "nord", "south": "sud", "east": "est", "west": "ouest"}[f]] = face
        return [((0, 0, 0, 1, 1, 1), tf, {})]
    if n == "iron_bars":
        tb = {k: "iron_bars" for k in plein}
        out = [((7 / 16, 0, 7 / 16, 9 / 16, 1, 9 / 16), tb, {"decoupe": True})]
        for d, b in {"north": (7 / 16, 0, 0, 9 / 16, 1, 7 / 16), "south": (7 / 16, 0, 9 / 16, 9 / 16, 1, 1),
                     "west": (0, 0, 7 / 16, 7 / 16, 1, 9 / 16), "east": (9 / 16, 0, 7 / 16, 1, 1, 9 / 16)}.items():
            if p.get(d) == "true":
                out.append((b, tb, {"decoupe": True}))
        return out
    if "fence" in n and "gate" not in n:
        bois = "spruce_planks" if "spruce" in n else "oak_planks"
        tb = {k: bois for k in plein}
        out = [((6 / 16, 0, 6 / 16, 10 / 16, 1, 10 / 16), tb, {})]
        voisins = voisin or {}
        for d, (b1, b2) in {"north": ((7 / 16, 12 / 16, 0, 9 / 16, 15 / 16, 6 / 16), (7 / 16, 6 / 16, 0, 9 / 16, 9 / 16, 6 / 16)),
                            "south": ((7 / 16, 12 / 16, 10 / 16, 9 / 16, 15 / 16, 1), (7 / 16, 6 / 16, 10 / 16, 9 / 16, 9 / 16, 1)),
                            "west": ((0, 12 / 16, 7 / 16, 6 / 16, 15 / 16, 9 / 16), (0, 6 / 16, 7 / 16, 6 / 16, 9 / 16, 9 / 16)),
                            "east": ((10 / 16, 12 / 16, 7 / 16, 1, 15 / 16, 9 / 16), (10 / 16, 6 / 16, 7 / 16, 1, 9 / 16, 9 / 16))}.items():
            if p.get(d) == "true" or voisins.get(d):
                out += [(b1, tb, {}), (b2, tb, {})]
        return out
    if n.endswith("_door"):
        haut = p.get("half") == "upper"
        td = n + ("_top" if haut else "_bottom")
        b = _rot_boite((0, 0, 13 / 16, 1, 1, 1), f)
        return [(b, {k: td for k in plein}, {"decoupe": True})]
    if n.endswith("_trapdoor"):
        tt = n
        if p.get("open") == "true":
            b = _rot_boite((0, 0, 13 / 16, 1, 1, 1), f)
        elif p.get("half") == "top":
            b = (0, 13 / 16, 0, 1, 1, 1)
        else:
            b = (0, 0, 0, 1, 3 / 16, 1)
        return [(b, {k: tt for k in plein}, {"decoupe": True})]
    if n == "ladder":
        b = _rot_boite((0, 0, 15 / 16, 1, 1, 1), f)
        return [(b, {k: "ladder" for k in plein}, {"decoupe": True})]
    if n in ("lantern", "soul_lantern"):
        lt = {k: n for k in plein}
        if p.get("hanging") == "true":
            return [((5 / 16, 1 / 16, 5 / 16, 11 / 16, 8 / 16, 11 / 16), lt, {"lumiere": True}),
                    ((7.5 / 16, 8 / 16, 7.5 / 16, 8.5 / 16, 1, 8.5 / 16), {k: "spruce_log" for k in plein}, {})]
        return [((5 / 16, 0, 5 / 16, 11 / 16, 7 / 16, 11 / 16), lt, {"lumiere": True})]
    if n in ("torch", "wall_torch"):
        tt = {k: "torch" for k in plein}
        if n == "torch":
            return [((7 / 16, 0, 7 / 16, 9 / 16, 10 / 16, 9 / 16), tt, {"lumiere": True})]
        b = _rot_boite((7 / 16, 3 / 16, 13 / 16, 9 / 16, 13 / 16, 15 / 16), {"north": "south", "south": "north",
                                                                               "east": "west", "west": "east"}[f])
        return [(b, tt, {"lumiere": True})]
    if n.endswith("_bed"):
        couleur = n[:-4] + "_wool"
        return [((0, 3 / 16, 0, 1, 9 / 16, 1), {"dessus": couleur, "dessous": "spruce_planks", "nord": couleur,
                                                  "sud": couleur, "est": couleur, "ouest": couleur}, {}),
                ((0, 0, 0, 1, 3 / 16, 1), {k: "spruce_planks" for k in plein}, {})]
    if n == "chest":
        return [((1 / 16, 0, 1 / 16, 15 / 16, 14 / 16, 15 / 16), {k: "chest" for k in plein}, {})]
    if n in ("campfire", "soul_campfire"):
        lt = {k: "campfire_log" for k in plein}
        return [((0, 0, 1 / 16, 1, 4 / 16, 5 / 16), lt, {}), ((0, 0, 11 / 16, 1, 4 / 16, 15 / 16), lt, {}),
                ((1 / 16, 3 / 16, 0, 5 / 16, 7 / 16, 1), lt, {}), ((11 / 16, 3 / 16, 0, 15 / 16, 7 / 16, 1), lt, {})]
    if n == "candle":
        return [((7 / 16, 0, 7 / 16, 9 / 16, 6 / 16, 9 / 16), {k: "candle" for k in plein}, {})]
    if n in ("short_grass", "fern", "poppy", "dandelion", "cornflower", "oxeye_daisy", "tall_grass"):
        tt = "short_grass" if n in ("short_grass", "fern") else ("tall_grass_bottom" if n == "tall_grass" else n)
        herbe = n in ("short_grass", "fern", "tall_grass")
        return [("croix", tt, {"teinte": HERBE if herbe else None})]
    if n == "cobweb":
        return [("croix", "cobweb", {})]
    if n == "vine":
        return [((0, 0, 0, 1, 1, 1 / 16), {"sud": "vine", "nord": "vine"}, {"decoupe": True})]
    if n.endswith("_leaves"):
        teinte = SAPIN if "spruce" in n else FEUILLAGE
        return [((0, 0, 0, 1, 1, 1), {k: n for k in plein}, {"decoupe": True, "teinte": teinte})]
    if n == "glass":
        return [((0, 0, 0, 1, 1, 1), {k: "glass" for k in plein}, {"translucide": True})]
    if n == "farmland":
        return [((0, 0, 0, 1, 15 / 16, 1), plein, {})]
    if n == "dirt_path":
        return [((0, 0, 0, 1, 15 / 16, 1), plein, {})]
    return [((0, 0, 0, 1, 1, 1), plein, {})]


def opaque(etat):
    if etat is None:
        return False
    nom = decouper(etat)[0].split(":")[1]
    if nom in ("air", "barrier") or any(k in nom for k in ("stairs", "escalier", "slab", "dalle", "pane", "fence", "door",
                                                            "trapdoor", "ladder", "lantern", "torch", "bed", "chest",
                                                            "campfire", "candle", "leaves", "glass", "grass", "cobweb",
                                                            "vine", "poppy", "dandelion", "flower", "farmland", "path")):
        return nom.endswith("_slab") and False
    return True


# ============================================================================================ scène

AO = [0.5, 0.68, 0.84, 1.0]


def _uv(face, b):
    x0, y0, z0, x1, y1, z1 = b
    return {"nord": (1 - x1, 1 - y1, 1 - x0, 1 - y0), "sud": (x0, 1 - y1, x1, 1 - y0), "est": (1 - z1, 1 - y1, 1 - z0, 1 - y0),
            "ouest": (z0, 1 - y1, z1, 1 - y0), "dessus": (x0, z0, x1, z1), "dessous": (x0, 1 - z1, x1, 1 - z0)}[face]


NORMALES = {"nord": (0, 0, -1), "sud": (0, 0, 1), "est": (1, 0, 0), "ouest": (-1, 0, 0), "dessus": (0, 1, 0), "dessous": (0, -1, 0)}
COINS = {  # coins (a,b) = (0,0), (1,0), (0,1), (1,1) de chaque face d'une boîte pleine, en coordonnées du bloc
    "nord": [(1, 1, 0), (0, 1, 0), (1, 0, 0), (0, 0, 0)],
    "sud": [(0, 1, 1), (1, 1, 1), (0, 0, 1), (1, 0, 1)],
    "est": [(1, 1, 1), (1, 1, 0), (1, 0, 1), (1, 0, 0)],
    "ouest": [(0, 1, 0), (0, 1, 1), (0, 0, 0), (0, 0, 1)],
    "dessus": [(0, 1, 0), (1, 1, 0), (0, 1, 1), (1, 1, 1)],
    "dessous": [(0, 0, 1), (1, 0, 1), (0, 0, 0), (1, 0, 0)],
}


def occlusion(blocs, pos, face):
    nx, ny, nz = NORMALES[face]
    q = (pos[0] + nx, pos[1] + ny, pos[2] + nz)
    axes = [i for i in range(3) if NORMALES[face][i] == 0]
    out = []
    for c in COINS[face]:
        s = [1 if c[i] == 1 else -1 for i in range(3)]
        d1 = [0, 0, 0]
        d1[axes[0]] = s[axes[0]]
        d2 = [0, 0, 0]
        d2[axes[1]] = s[axes[1]]
        a = opaque(blocs.get((q[0] + d1[0], q[1] + d1[1], q[2] + d1[2])))
        b = opaque(blocs.get((q[0] + d2[0], q[1] + d2[1], q[2] + d2[2])))
        coin = opaque(blocs.get((q[0] + d1[0] + d2[0], q[1] + d1[1] + d2[1], q[2] + d1[2] + d2[2])))
        niveau = 0 if (a and b) else 3 - (a + b + coin)
        out.append(AO[niveau])
    return out


def scene(blocs, sortie, angle=35, hauteur=0.38, distance=1.0, w=1200, h=860, sol=True, decor=True, graine=7,
          apres=None, cible_dy=-1.0, ysol=None, camera=None, fov=40):
    """Rend un dictionnaire (x, y, z) → état. Le sol d'herbe est posé sous le plus bas niveau."""
    blocs = {k: v for k, v in blocs.items() if not v.endswith(":air")}
    xs = [k[0] for k in blocs]
    ys = [k[1] for k in blocs]
    zs = [k[2] for k in blocs]
    cx, cy, cz = (min(xs) + max(xs) + 1) / 2, (min(ys) + max(ys) + 1) / 2, (min(zs) + max(zs) + 1) / 2
    taille = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) + 1
    if ysol is None:
        ysol = min(ys)  # le plan remplace la couche du sol (sa première couche est au niveau de l'herbe)
    if sol:
        rng = random.Random(graine)
        occupes = set(blocs)
        marge = 4 if camera is None else 14
        for x in range(min(xs) - marge, max(xs) + marge + 1):
            for z in range(min(zs) - marge, max(zs) + marge + 1):
                if (x, ysol, z) not in blocs:
                    blocs[(x, ysol, z)] = "minecraft:grass_block"
                if decor and (x, ysol + 1, z) not in blocs and (x, ysol, z) not in occupes and rng.random() < 0.12:
                    dedans = min(xs) <= x <= max(xs) and min(zs) <= z <= max(zs)
                    if not dedans:
                        blocs[(x, ysol + 1, z)] = rng.choice(["minecraft:short_grass"] * 6 + ["minecraft:poppy", "minecraft:dandelion",
                                                                                               "minecraft:oxeye_daisy"])
    d = taille * 1.55 * distance + 6
    a = math.radians(angle)
    oeil = (cx + d * math.sin(a), cy + d * hauteur, cz + d * math.cos(a))
    cible = (cx, cy + cible_dy, cz)
    if camera is not None:  # (œil, cible) imposés : plans rapprochés
        oeil, cible = camera
        d = math.dist(oeil, cible) * 1.6
    r = Rendu(w, h, oeil, cible, fov=fov, brume=(d * 1.2, d * 3))
    if sol:
        herbe = tex("grass_block_top")
        for gx in range(int(cx) - 64, int(cx) + 64, 8):
            for gz in range(int(cz) - 64, int(cz) + 64, 8):
                r.quad((gx, ysol + 0.9, gz), (8, 0, 0), (0, 0, 8), herbe, (0, 0, 8, 8), teinte=HERBE)
    ordre = sorted(blocs.items(), key=lambda kv: -((kv[0][0] - oeil[0]) ** 2 + (kv[0][1] - oeil[1]) ** 2 + (kv[0][2] - oeil[2]) ** 2))
    ordre.reverse()  # du plus proche au plus lointain : le tampon de profondeur écarte vite les faces cachées
    for pos, etat in ordre:
        voisins = {}
        nom = decouper(etat)[0]
        if "fence" in nom:
            for dname, (dx, dz) in {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}.items():
                v = blocs.get((pos[0] + dx, pos[1], pos[2] + dz))
                voisins[dname] = v is not None and ("fence" in v or opaque(v))
        for el in elements(etat, voisins):
            if el[0] == "croix":
                t = tex(el[1])
                teinte = el[2].get("teinte")
                x, y, z = pos
                for (p0, e1) in (((x + 0.15, y + 1, z + 0.15), (0.7, 0, 0.7)), ((x + 0.85, y + 1, z + 0.15), (-0.7, 0, 0.7))):
                    r.quad(p0, e1, (0, -1, 0), t, double=True, teinte=teinte)
                continue
            b, faces, opt = el
            o = (pos[0] + b[0], pos[1] + b[1], pos[2] + b[2])
            tl = (b[3] - b[0], b[4] - b[1], b[5] - b[2])
            plein = b == (0, 0, 0, 1, 1, 1)
            textures, uvs, coins, teintes = {}, {}, {}, {}
            for face, nt in faces.items():
                nx, ny, nz = NORMALES[face]
                if plein and opaque(etat) and opaque(blocs.get((pos[0] + nx, pos[1] + ny, pos[2] + nz))):
                    continue
                t = tex(nt)
                if etat.endswith("grass_block") and face not in ("dessus", "dessous"):
                    t = _herbe_cote()
                textures[face] = t
                uvs[face] = _uv(face, b)
                if plein and opaque(etat):
                    coins[face] = occlusion(blocs, pos, face)
                if opt.get("teinte") is not None:
                    teintes[face] = opt["teinte"]
                elif etat.endswith("grass_block") and face == "dessus":
                    teintes[face] = HERBE
            lum = 1.35 if opt.get("lumiere") else 1.0
            r.boite(o, tl, textures, uvs, lum=lum, coins=coins, teinte=teintes)
    if apres:
        apres(r, ysol + 1)
    im = r.image()
    im.save(sortie)
    return im


_herbe_c = None


def _herbe_cote():
    global _herbe_c
    if _herbe_c is None:
        base = tex("grass_block_side").copy()
        ov = tex("grass_block_side_overlay")
        m = ov[..., 3:4]
        base[..., :3] = base[..., :3] * (1 - m) + ov[..., :3] * HERBE * m
        _herbe_c = base
    return _herbe_c


if __name__ == "__main__":
    import batiments as B
    quoi = sys.argv[1]
    sortie = sys.argv[2] if len(sys.argv) > 2 else f"/tmp/{quoi}.png"
    if quoi in B.PLANS:
        p = B.PLANS[quoi]()
        blocs = {(dx, dy, dz): p["palette"][i] for dx, dy, dz, i in p["blocs"]}
        scene(blocs, sortie, ysol=-1)
    else:
        g = B.STRUCTURES[quoi]()
        scene(dict(g.b), sortie, ysol=0)
    print(sortie)
