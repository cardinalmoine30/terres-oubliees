#!/usr/bin/env python3
"""
Génère tous les fichiers de ressources des métaux du mod Les Terres Oubliées :
textures (PNG 16x16 dessinées procéduralement, aucune texture Mojang copiée), modèles, états de blocs,
définitions d'objets, tables de butin, recettes, tags, traductions et génération des minerais.

Usage :  python3 outils/generer_ressources.py <racine du dépôt>

Pour ajouter un métal : une entrée dans METAUX (et la même dans resources/Metal.java), puis relancer.
Pour ajouter des outils d'un métal : son nom dans METAUX_OUTILS (et un matériau dans items/Outils.java).
"""
import json
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dessin as D  # noqa: E402
from dessin import BOIS, ajouter_filon, bloc_brut_texture, bloc_metal, dessin, fond_pierre  # noqa: E402
from sprites import TOUS as SPRITES  # noqa: E402

MODID = "terresoubliees"

# nom      : identifiant (identique à Metal.java)
# c        : nom anglais pour les tags communs « c: » (compatibilité avec les autres mods)
# couleurs : (ombre, base, clair, reflet) du métal
# minerai  : None pour un alliage ; sinon le niveau d'outil requis (stone, iron, diamond) et le filon
#            (taille, nombre de filons par chunk, hauteur min et max en forme de trapèze, expérience à la fonte)
METAUX = [
    {
        "nom": "etain", "c": "tin",
        "fr": {"metal": "étain", "de": "d'étain"}, "en": {"metal": "Tin"},
        "couleurs": ((0x55, 0x60, 0x6A), (0x8C, 0x98, 0xA2), (0xB2, 0xBC, 0xC4), (0xD6, 0xDD, 0xE2)),
        # Le minerai d'étain (cassitérite) est brun sombre à reflets ambrés : on le distingue de l'argent au premier coup d'œil.
        "couleurs_minerai": ((0x2E, 0x1E, 0x16), (0x5E, 0x3C, 0x26), (0x8E, 0x60, 0x3A), (0xD0, 0xA0, 0x5E)),
        "minerai": {"outil": "stone", "taille": 9, "nombre": 12, "min": -16, "max": 112, "xp": 0.7},
    },
    {
        "nom": "argent", "c": "silver",
        "fr": {"metal": "argent", "de": "d'argent"}, "en": {"metal": "Silver"},
        "couleurs": ((0x7C, 0x82, 0x90), (0xC9, 0xCE, 0xD8), (0xE8, 0xEC, 0xF2), (0xFF, 0xFF, 0xFF)),
        "minerai": {"outil": "iron", "taille": 7, "nombre": 5, "min": -64, "max": 32, "xp": 1.0},
    },
    {
        "nom": "fer_gele", "c": "frost_iron",
        "fr": {"metal": "fer gelé", "de": "de fer gelé"}, "en": {"metal": "Frost Iron"},
        "couleurs": ((0x4A, 0x5E, 0x78), (0x86, 0xA6, 0xC6), (0xB4, 0xD2, 0xEC), (0xE6, 0xF4, 0xFF)),
        "minerai": {"outil": "stone", "taille": 8, "nombre": 10, "min": 0, "max": 160, "xp": 0.8,
                    "biomes": "#c:is_snowy", "eldoria": True},
    },
    {
        "nom": "nocturnite", "c": "nocturnite",
        "fr": {"metal": "nocturnite", "de": "de nocturnite", "brut": "Nocturnite brute", "minerai": "Minerai de nuit"},
        "en": {"metal": "Nocturnite", "minerai": "Night Ore"},
        "couleurs": ((0x14, 0x10, 0x24), (0x2E, 0x22, 0x4A), (0x4E, 0x3A, 0x7A), (0x8E, 0x72, 0xD0)),
        "minerai": {"outil": "iron", "taille": 5, "nombre": 3, "min": -64, "max": -16, "xp": 2.0,
                    "biomes": "#minecraft:is_overworld", "eldoria": True},
    },
    {
        "nom": "fer_volcanique", "c": "volcanic_iron",
        "fr": {"metal": "fer volcanique", "de": "de fer volcanique"}, "en": {"metal": "Volcanic Iron"},
        "couleurs": ((0x2A, 0x10, 0x0C), (0x5A, 0x22, 0x16), (0x8E, 0x3A, 0x1E), (0xE0, 0x7A, 0x2A)),
        "minerai": {"outil": "iron", "taille": 6, "nombre": 4, "min": -40, "max": 60, "xp": 1.5,
                    "biomes": "#c:is_hot", "eldoria": True},
    },
    {
        "nom": "mithril", "c": "mithril",
        "fr": {"metal": "mithril", "de": "de mithril"}, "en": {"metal": "Mithril"},
        "couleurs": ((0x6E, 0x7D, 0x92), (0xAE, 0xBD, 0xD2), (0xD2, 0xDE, 0xEC), (0xF2, 0xF6, 0xFC)),
        # rare, dans les montagnes (en altitude) ; base des armures runiques et sacrées
        "minerai": {"outil": "iron", "taille": 4, "nombre": 4, "min": 80, "max": 320, "xp": 2.5,
                    "biomes": "#minecraft:is_mountain", "eldoria": True},
    },
    {
        "nom": "adamantite", "c": "adamantite",
        "fr": {"metal": "adamantite", "de": "d'adamantite"}, "en": {"metal": "Adamantite"},
        "couleurs": ((0x3E, 0x10, 0x10), (0x7A, 0x24, 0x24), (0xA8, 0x3A, 0x34), (0xD8, 0x6A, 0x5A)),
        # très rare, tout au fond du monde ; le métal le plus dur d'Eldoria
        "minerai": {"outil": "diamond", "taille": 3, "nombre": 2, "min": -64, "max": -36, "xp": 3.0,
                    "biomes": "#minecraft:is_overworld", "eldoria": True},
    },
    {
        "nom": "bronze", "c": "bronze",
        "fr": {"metal": "bronze", "de": "de bronze"}, "en": {"metal": "Bronze"},
        "couleurs": ((0x6B, 0x3F, 0x1E), (0xA8, 0x6A, 0x32), (0xCF, 0x93, 0x52), (0xF0, 0xC4, 0x86)),
        "minerai": None,
        # À la main : mélange grossier, 3 cuivre + 1 étain = 2 bronze (la fonderie en donne 4, voir FonderieRecettes.java)
        "alliage": {"ingredients": ["minecraft:copper_ingot"] * 3 + [f"{MODID}:lingot_etain"], "quantite": 2},
    },
    {
        "nom": "acier", "c": "steel",
        "fr": {"metal": "acier", "de": "d'acier"}, "en": {"metal": "Steel"},
        "couleurs": ((0x3C, 0x42, 0x4C), (0x6E, 0x76, 0x82), (0x9A, 0xA2, 0xAE), (0xC8, 0xD0, 0xDA)),
        "minerai": None,
        # Pas de recette à la main : l'acier ne se fabrique qu'à la fonderie (fer + charbon).
        "alliage": None,
    },
]

# Cristaux et minéraux (doit correspondre à resources/Gemme.java)
GEMMES = [
    {"nom": "givre", "objet": "cristal_de_givre", "sprite": "cristal",
     "fr": ("Cristal de givre", "de givre"), "en": ("Frost Crystal", "Frost Crystal"),
     "couleurs": ((0x3A, 0x7E, 0xB8), (0x7A, 0xC4, 0xF0), (0xB4, 0xE6, 0xFF), (0xF0, 0xFC, 0xFF)),
     "outil": "iron", "taille": 5, "nombre": 6, "min": 40, "max": 200, "biomes": "#c:is_snowy"},
    {"nom": "ether", "objet": "eclat_d_ether", "sprite": "cristal",
     "fr": ("Éclat d'éther", "d'éther"), "en": ("Ether Shard", "Ether"),
     "couleurs": ((0x3A, 0x1E, 0x7A), (0x7A, 0x4A, 0xD6), (0xB0, 0x86, 0xF6), (0xEE, 0xDA, 0xFF)),
     "outil": "iron", "taille": 4, "nombre": 5, "min": -60, "max": 0, "biomes": "#minecraft:is_overworld"},
    {"nom": "soufre", "objet": "soufre", "sprite": "brut",
     "fr": ("Soufre", "de soufre"), "en": ("Sulfur", "Sulfur"),
     "couleurs": ((0x8A, 0x7A, 0x10), (0xC8, 0xB4, 0x2A), (0xE8, 0xD8, 0x5A), (0xFF, 0xF6, 0xA6)),
     "outil": "stone", "taille": 10, "nombre": 12, "min": 0, "max": 120, "biomes": "#c:is_hot"},
]

# Blocs propres aux biomes d'Eldoria : (id, fonction de texture, outil, nom FR, nom EN)
BLOCS_BIOMES = [
    ("pierre_de_givre", "pierre_de_givre", "pickaxe", "Pierre de givre", "Frost Stone"),
    ("mycelium_luminescent", "mycelium_luminescent", "shovel", "Mycélium luminescent", "Luminous Mycelium"),
    ("roche_calcinee", "roche_calcinee", "pickaxe", "Roche calcinée", "Scorched Rock"),
]

# Blocs de construction médiévaux (doit correspondre à ModBlocs.construction) :
# (id, outil, escaliers et dalles, nom FR, nom EN, complément FR « de … », nom EN au pluriel)
CONSTRUCTION = [
    ("moellons", "pickaxe", True, "Moellons", "Rubble Stone", "de moellons", "Rubble Stone"),
    ("moellons_moussus", "pickaxe", True, "Moellons moussus", "Mossy Rubble Stone", "de moellons moussus",
     "Mossy Rubble Stone"),
    ("torchis", "shovel", False, "Torchis", "Wattle and Daub", "", ""),
    ("colombage", "axe", False, "Colombage", "Timber Framing", "", ""),
    ("colombage_croix", "axe", False, "Colombage en croix", "Cross Timber Framing", "", ""),
    ("colombage_diagonale", "axe", False, "Colombage en diagonale", "Diagonal Timber Framing", "", ""),
    ("bardeaux", "axe", True, "Bardeaux", "Wooden Shingles", "de bardeaux", "Shingle"),
]

# Outils fabriqués pour ces métaux (doit correspondre à items/Outils.java)
METAUX_OUTILS = ["bronze", "acier"]

# type : (tag Minecraft, motif de fabrication, nom FR, nom EN)
OUTILS = {
    "pioche": ("pickaxes", ["###", " | ", " | "], "Pioche", "Pickaxe"),
    "hache": ("axes", ["##", "#|", " |"], "Hache", "Axe"),
    "pelle": ("shovels", ["#", "|", "|"], "Pelle", "Shovel"),
    "houe": ("hoes", ["##", " |", " |"], "Houe", "Hoe"),
}


# ---------------------------------------------------------------------------------------------- outils

def ecrire_json(chemin: Path, donnees) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(donnees, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def ecrire_png(chemin: Path, image: Image.Image) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    image.save(chemin)


def gris(v: int, dv: int = 0):
    return (v, v + dv, v + 2 * dv, 255)


# ---------------------------------------------------------------------------------------------- ateliers

BRIQUE = ((0x4A, 0x24, 0x1C, 255), (0x7A, 0x3A, 0x2A, 255), (0x96, 0x4E, 0x38, 255))
MORTIER = (0x9A, 0x92, 0x84, 255)
PIERRE = ((0x4E, 0x4E, 0x52, 255), (0x6E, 0x6E, 0x72, 255), (0x8C, 0x8C, 0x90, 255))


def briques(graine: int) -> Image.Image:
    """Mur de briques réfractaires (rangées décalées, joints de mortier)."""
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16), MORTIER)
    for y in range(16):
        if y % 4 == 3:
            continue
        decalage = 4 if (y // 4) % 2 else 0
        for x in range(16):
            if (x + decalage) % 8 == 7:
                continue
            c = BRIQUE[1]
            if y % 4 == 0:
                c = BRIQUE[2]
            elif y % 4 == 2:
                c = BRIQUE[0] if r.random() < 0.5 else BRIQUE[1]
            if r.random() < 0.08:
                c = BRIQUE[0]
            img.putpixel((x, y), c)
    return img


def dessus_fonderie(graine: int) -> Image.Image:
    """Dessus : couronne de pierre autour d'une bouche sombre (le creuset)."""
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), r.choice(PIERRE[1:]))
    for y in range(4, 12):
        for x in range(4, 12):
            bord = x in (4, 11) or y in (4, 11)
            img.putpixel((x, y), PIERRE[0] if bord else (0x1A, 0x12, 0x10, 255))
    for x, y in [(6, 6), (9, 7), (7, 9)]:
        img.putpixel((x, y), (0x5A, 0x2A, 0x14, 255))
    for i in range(16):
        img.putpixel((i, 0), PIERRE[2])
        img.putpixel((0, i), PIERRE[2])
        img.putpixel((i, 15), PIERRE[0])
        img.putpixel((15, i), PIERRE[0])
    return img


def face_fonderie(graine: int, allumee: bool) -> Image.Image:
    """Face : briques, gueule voûtée au centre ; braises et flammes si la fonderie chauffe."""
    r = random.Random(graine)
    img = briques(graine)
    for y in range(5, 14):
        for x in range(4, 12):
            voute = y == 5 and x in (4, 11)
            if voute:
                continue
            if allumee:
                if y >= 11:
                    c = r.choice([(0xFF, 0x8A, 0x1C, 255), (0xFF, 0xC2, 0x40, 255), (0xE0, 0x4A, 0x10, 255)])
                elif y >= 8 and r.random() < 0.6:
                    c = r.choice([(0xFF, 0xD8, 0x5A, 255), (0xFF, 0x9A, 0x2A, 255)])
                else:
                    c = (0x3A, 0x16, 0x0A, 255)
            else:
                c = (0x14, 0x10, 0x0E, 255) if y < 12 else (0x2A, 0x24, 0x20, 255)
            img.putpixel((x, y), c)
    for x in range(3, 13):
        img.putpixel((x, 14), PIERRE[2])
    for y in range(6, 14):
        img.putpixel((3, y), PIERRE[1])
        img.putpixel((12, y), PIERRE[1])
    for x in range(5, 11):
        img.putpixel((x, 4), PIERRE[2])
    return img


# ---------------------------------------------------------------------------------------------- équipement

# Armes et armures fabriquées pour ces métaux (doit correspondre à items/Equipement.java)
METAUX_EQUIPEMENT = ["bronze", "acier"]

# type : (tag Minecraft, motif, nom FR (avec « de » ou « en »), nom EN)
ARMES = {
    "epee_courte": ("swords", ["#", "|"], "Épée courte en {m}", "{M} Short Sword"),
    "epee_longue": ("swords", ["#", "#", "|"], "Épée longue en {m}", "{M} Longsword"),
    "masse": ("swords", ["##", "##", "| "], "Masse en {m}", "{M} Mace"),
    "lance": ("spears", ["  #", " | ", "|  "], "Lance en {m}", "{M} Spear"),
}
ARMURES = {
    "casque": ("head_armor", ["###", "# #"], "Casque en {m}", "{M} Helmet"),
    "plastron": ("chest_armor", ["# #", "###", "###"], "Plastron en {m}", "{M} Chestplate"),
    "jambieres": ("leg_armor", ["###", "# #", "# #"], "Jambières en {m}", "{M} Leggings"),
    "bottes": ("foot_armor", ["# #", "# #"], "Bottes en {m}", "{M} Boots"),
}


def _face(img, x, y, w, h, couleurs, lignes=None, trous=()):
    """Remplit une face de la texture d'armure : plaque avec bord sombre, liseré clair en haut, rivets."""
    ombre, base, clair, reflet = [c + (255,) for c in couleurs]
    for j in range(h):
        if lignes is not None and j not in lignes:
            continue
        for i in range(w):
            if (i, j) in trous:
                continue
            c = base
            if i in (0, w - 1) or j == h - 1 or (lignes is not None and j == max(lignes)):
                c = ombre
            elif j == 0 or (lignes is not None and j == min(lignes)):
                c = clair
            img.putpixel((x + i, y + j), c)
    if w >= 4 and h >= 4 and lignes is None:
        img.putpixel((x + 1, y + 1), reflet)


def _boite(img, u, v, w, h, d, couleurs, lignes=None, trous_avant=(), dessus=True, dessous=True):
    """Peint les six faces d'une boîte du modèle humanoïde (disposition de texture standard de Minecraft)."""
    if dessus:
        _face(img, u + d, v, w, d, couleurs)
    if dessous:
        _face(img, u + d + w, v, w, d, couleurs)
    _face(img, u, v + d, d, h, couleurs, lignes)
    _face(img, u + d, v + d, w, h, couleurs, lignes, trous_avant)
    _face(img, u + d + w, v + d, d, h, couleurs, lignes)
    _face(img, u + d + w + d, v + d, w, h, couleurs, lignes)


def textures_portees(couleurs):
    """Textures 64x32 portées sur le corps : couche « humanoid » (casque, plastron, bottes) et « humanoid_leggings »."""
    corps = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    # Casque : tête 8x8x8, ouverture du visage avec nasal au centre
    visage = {(i, j) for i in range(1, 7) for j in range(3, 8) if i not in (3, 4)} | {(3, 7), (4, 7)}
    _boite(corps, 0, 0, 8, 8, 8, couleurs, trous_avant=visage, dessous=False)
    # Plastron : torse 8x12x4 et épaulières (haut des bras 4x12x4)
    _boite(corps, 16, 16, 8, 12, 4, couleurs)
    _boite(corps, 40, 16, 4, 12, 4, couleurs, lignes=range(0, 5), dessous=False)
    # Bottes : bas des jambes 4x12x4
    _boite(corps, 0, 16, 4, 12, 4, couleurs, lignes=range(8, 12), dessus=False)
    jambes = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    # Jambières : ceinture (bas du torse) et jambes jusqu'aux bottes
    _boite(jambes, 16, 16, 8, 12, 4, couleurs, lignes=range(8, 12), dessus=False)
    _boite(jambes, 0, 16, 4, 12, 4, couleurs, lignes=range(0, 9), dessous=False)
    return corps, jambes


def generer_equipement(assets, data, rec, q, couleurs_par_metal, noms_metaux, lang_fr, lang_en, tags_mc_objet):
    for n in METAUX_EQUIPEMENT:
        coul = couleurs_par_metal[n]
        nom_fr, nom_en = noms_metaux[n]
        lingot = q(f"lingot_{n}")
        for type_, (tag_mc, motif, fr, en) in ARMES.items():
            o = f"{type_}_{n}"
            ecrire_png(assets / "textures/item" / f"{o}.png", dessin(SPRITES[type_], coul))
            ecrire_json(assets / "models/item" / f"{o}.json",
                        {"parent": "minecraft:item/handheld", "textures": {"layer0": q(f"item/{o}")}})
            ecrire_json(assets / "items" / f"{o}.json", {"model": {"type": "minecraft:model", "model": q(f"item/{o}")}})
            cle = {"#": lingot}
            if any("|" in ligne for ligne in motif):
                cle["|"] = "minecraft:stick"
            ecrire_json(rec / f"{o}.json", {"type": "minecraft:crafting_shaped", "category": "equipment",
                                            "pattern": motif, "key": cle, "result": {"id": q(o), "count": 1}})
            tags_mc_objet.setdefault(tag_mc, []).append(q(o))
            lang_fr[f"item.{MODID}.{o}"] = fr.format(m=nom_fr)
            lang_en[f"item.{MODID}.{o}"] = en.format(M=nom_en)
        for type_, (tag_mc, motif, fr, en) in ARMURES.items():
            o = f"{type_}_{n}"
            ecrire_png(assets / "textures/item" / f"{o}.png", dessin(SPRITES[type_], coul))
            ecrire_json(assets / "models/item" / f"{o}.json",
                        {"parent": "minecraft:item/generated", "textures": {"layer0": q(f"item/{o}")}})
            ecrire_json(assets / "items" / f"{o}.json", {"model": {"type": "minecraft:model", "model": q(f"item/{o}")}})
            ecrire_json(rec / f"{o}.json", {"type": "minecraft:crafting_shaped", "category": "equipment",
                                            "pattern": motif, "key": {"#": lingot}, "result": {"id": q(o), "count": 1}})
            tags_mc_objet.setdefault(tag_mc, []).append(q(o))
            lang_fr[f"item.{MODID}.{o}"] = fr.format(m=nom_fr)
            lang_en[f"item.{MODID}.{o}"] = en.format(M=nom_en)
        corps, jambes = textures_portees(coul)
        ecrire_png(assets / "textures/entity/equipment/humanoid" / f"{n}.png", corps)
        ecrire_png(assets / "textures/entity/equipment/humanoid_leggings" / f"{n}.png", jambes)
        ecrire_json(assets / "equipment" / f"{n}.json", {"layers": {
            "humanoid": [{"texture": q(n)}], "humanoid_leggings": [{"texture": q(n)}]}})
    lang_fr[f"itemGroup.{MODID}.equipement"] = "Terres Oubliées — Équipement"
    lang_en[f"itemGroup.{MODID}.equipement"] = "Forgotten Lands — Equipment"


# ---------------------------------------------------------------------------------------------- village

PEAU = ((0xB0, 0x7A, 0x56, 255), (0xC8, 0x92, 0x6A, 255))
CHEVEUX = ((0x3A, 0x26, 0x16, 255), (0x52, 0x36, 0x20, 255))
TUNIQUE = ((0x3E, 0x52, 0x2E, 255), (0x56, 0x6E, 0x3C, 255))
CEINTURE = (0x4A, 0x30, 0x1A, 255)
BOUCLE = (0xC8, 0xA0, 0x40, 255)
CHAUSSES = ((0x5A, 0x48, 0x36, 255), (0x6E, 0x5A, 0x44, 255))
BOTTES = ((0x2E, 0x22, 0x18, 255), (0x40, 0x30, 0x22, 255))


def _peindre(img, x, y, w, h, couleur_par_ligne, graine):
    r = random.Random(graine)
    for j in range(h):
        c = couleur_par_ligne(j)
        if c is None:
            continue
        sombre, clair = c
        for i in range(w):
            img.putpixel((x + i, y + j), clair if r.random() < 0.3 else sombre)


def _boite_couleurs(img, u, v, w, h, d, couleur_par_ligne, graine, dessus=None, dessous=None):
    """Peint les six faces d'une boîte (disposition « box UV » standard) avec une couleur par ligne."""
    _peindre(img, u + d, v, w, d, lambda j: dessus or couleur_par_ligne(0), graine)
    _peindre(img, u + d + w, v, w, d, lambda j: dessous or couleur_par_ligne(h - 1), graine + 1)
    for k, (fx, fw) in enumerate(((u, d), (u + d, w), (u + d + w, d), (u + d + w + d, w))):
        _peindre(img, fx, v + d, fw, h, couleur_par_ligne, graine + 2 + k)


def texture_habitant() -> Image.Image:
    """Texture 64x64 de l'habitant : villageois en tunique verte, ceinture de cuir, chausses et bottes."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    # Tête (0,0) 8x8x8 : cheveux sur le dessus et l'arrière, visage devant
    _boite_couleurs(img, 0, 0, 8, 8, 8, lambda j: CHEVEUX if j < 2 else PEAU, 11, dessus=CHEVEUX)
    _peindre(img, 24, 8, 8, 8, lambda j: CHEVEUX if j < 6 else PEAU, 12)  # arrière de la tête
    for x, y, c in [(10, 12, (0x24, 0x34, 0x52, 255)), (13, 12, (0x24, 0x34, 0x52, 255)),
                    (11, 14, (0x8A, 0x56, 0x3A, 255)), (12, 14, (0x8A, 0x56, 0x3A, 255))]:
        img.putpixel((x, y), c)  # yeux et bouche
    # Torse (16,16) 8x12x4 : tunique, ceinture à la ligne 8
    _boite_couleurs(img, 16, 16, 8, 12, 4, lambda j: ((CEINTURE, CEINTURE) if j == 8 else TUNIQUE), 21)
    img.putpixel((23, 28), BOUCLE)
    img.putpixel((24, 28), BOUCLE)
    # Bras (40,16) et (32,48) 4x12x4 : manches de tunique puis mains
    for u, v, g in ((40, 16, 31), (32, 48, 32)):
        _boite_couleurs(img, u, v, 4, 12, 4, lambda j: PEAU if j >= 9 else TUNIQUE, g)
    # Jambes (0,16) et (16,48) 4x12x4 : chausses puis bottes
    for u, v, g in ((0, 16, 41), (16, 48, 42)):
        _boite_couleurs(img, u, v, 4, 12, 4, lambda j: BOTTES if j >= 8 else CHAUSSES, g, dessous=BOTTES)
    return img


def modele_habitant() -> dict:
    """Modèle GeckoLib (géométrie Bedrock 1.12) d'un humanoïde, en « box UV » sur une texture 64x64."""
    def os(nom, parent, pivot, origine, taille, uv):
        return {"name": nom, "parent": parent, "pivot": pivot,
                "cubes": [{"origin": origine, "size": taille, "uv": uv}]}
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": "geometry.habitant", "texture_width": 64, "texture_height": 64,
                            "visible_bounds_width": 2, "visible_bounds_height": 3, "visible_bounds_offset": [0, 1.5, 0]},
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                os("body", "root", [0, 24, 0], [-4, 12, -2], [8, 12, 4], [16, 16]),
                os("head", "body", [0, 24, 0], [-4, 24, -4], [8, 8, 8], [0, 0]),
                os("right_arm", "body", [-5, 22, 0], [-8, 12, -2], [4, 12, 4], [40, 16]),
                os("left_arm", "body", [5, 22, 0], [4, 12, -2], [4, 12, 4], [32, 48]),
                os("right_leg", "root", [-2, 12, 0], [-4, 0, -2], [4, 12, 4], [0, 16]),
                os("left_leg", "root", [2, 12, 0], [0, 0, -2], [4, 12, 4], [16, 48]),
            ],
        }],
    }


def animations_habitant() -> dict:
    """Animations : repos (léger balancement), marche (bras et jambes opposés), coupe (coup de hache du bras droit)."""
    def rot(*cles):
        return {"rotation": {f"{t:.2f}": [a, 0, 0] for t, a in cles}}
    return {
        "format_version": "1.8.0",
        "animations": {
            "misc.idle": {"loop": True, "animation_length": 3.0, "bones": {
                "right_arm": rot((0, 0), (1.5, -3), (3, 0)), "left_arm": rot((0, 0), (1.5, 3), (3, 0)),
                "head": rot((0, 0), (1.5, 2), (3, 0))}},
            "move.walk": {"loop": True, "animation_length": 1.0, "bones": {
                "right_leg": rot((0, 30), (0.5, -30), (1, 30)), "left_leg": rot((0, -30), (0.5, 30), (1, -30)),
                "right_arm": rot((0, -25), (0.5, 25), (1, -25)), "left_arm": rot((0, 25), (0.5, -25), (1, 25))}},
            "attack.swing": {"loop": False, "animation_length": 0.5, "bones": {
                "right_arm": rot((0, 0), (0.15, -110), (0.35, 10), (0.5, 0)),
                "body": {"rotation": {"0.00": [0, 0, 0], "0.20": [0, 12, 0], "0.50": [0, 0, 0]}}}},
        },
    }


def faces_fondation(graine):
    """Pierre de fondation : pierre taillée ; dessus gravé d'un écu doré, côtés avec une plaque."""
    r = random.Random(graine)
    cote = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            c = r.choice(PIERRE[1:])
            if y in (0, 15) or x in (0, 15):
                c = PIERRE[0] if (y == 15 or x == 15) else PIERRE[2]
            cote.putpixel((x, y), c)
    for x in range(4, 12):
        for y in range(5, 11):
            cote.putpixel((x, y), (0x5A, 0x5A, 0x60, 255) if x in (4, 11) or y in (5, 10) else (0x7A, 0x7A, 0x80, 255))
    for x in range(6, 10):
        cote.putpixel((x, 7), BOUCLE)
        cote.putpixel((x, 8), (0x9A, 0x78, 0x30, 255))
    dessus = cote.copy()
    for y in range(3, 13):
        for x in range(3, 13):
            dessus.putpixel((x, y), r.choice(PIERRE[1:]))
    ecu = {(x, y) for y in range(4, 12) for x in range(5, 11) if not (y >= 9 and abs(x - 7.5) > 12 - y)}
    for (x, y) in ecu:
        bord = any((x + dx, y + dy) not in ecu for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        dessus.putpixel((x, y), BOUCLE if bord else (0x2E, 0x46, 0x6A, 255))
    for (x, y) in [(7, 6), (8, 6), (7, 7), (8, 7), (6, 7), (9, 7), (7, 8), (8, 8)]:
        dessus.putpixel((x, y), (0xE8, 0xD6, 0xB0, 255))
    return cote, dessus


def generer_village(assets, data, rec, q, lang_fr, lang_en, pioche):
    # Habitant : modèle, animations et texture GeckoLib
    ecrire_json(assets / "geckolib/models/entity/habitant.geo.json", modele_habitant())
    ecrire_json(assets / "geckolib/animations/entity/habitant.animation.json", animations_habitant())
    ecrire_png(assets / "textures/entity/habitant.png", texture_habitant())

    # Pierre de fondation
    cote, dessus = faces_fondation(8001)
    ecrire_png(assets / "textures/block/pierre_de_fondation.png", cote)
    ecrire_png(assets / "textures/block/pierre_de_fondation_dessus.png", dessus)
    ecrire_json(assets / "models/block/pierre_de_fondation.json", {
        "parent": "minecraft:block/cube_bottom_top",
        "textures": {"top": q("block/pierre_de_fondation_dessus"), "bottom": q("block/pierre_de_fondation"),
                     "side": q("block/pierre_de_fondation")}})
    ecrire_json(assets / "blockstates/pierre_de_fondation.json",
                {"variants": {"": {"model": q("block/pierre_de_fondation")}}})
    ecrire_json(assets / "items/pierre_de_fondation.json",
                {"model": {"type": "minecraft:model", "model": q("block/pierre_de_fondation")}})
    ecrire_json(data / "loot_table/blocks/pierre_de_fondation.json", butin_simple("pierre_de_fondation"))
    ecrire_json(rec / "pierre_de_fondation.json", {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["#B#", "###"],
        "key": {"#": "minecraft:stone_bricks", "B": "#minecraft:banners"},
        "result": {"id": q("pierre_de_fondation"), "count": 1}})
    pioche.append("pierre_de_fondation")

    lang_fr.update({
        f"block.{MODID}.pierre_de_fondation": "Pierre de fondation",
        f"entity.{MODID}.habitant": "Habitant",
        f"metier.{MODID}.sans_metier": "Sans métier",
        f"metier.{MODID}.bucheron": "Bûcheron",
        f"niveau.{MODID}.1": "Campement", f"niveau.{MODID}.2": "Hameau", f"niveau.{MODID}.3": "Village",
        f"niveau.{MODID}.4": "Bourg fortifié", f"niveau.{MODID}.5": "Cité",
        f"message.{MODID}.village.fonde": "⚑ Vous fondez le campement de %s.",
        f"message.{MODID}.village.aide": "Posez un coffre contre la pierre (stockage) ; clic droit avec %s pains pour recruter un habitant.",
        f"message.{MODID}.village.titre": "⚑ %s",
        f"message.{MODID}.village.niveau": "Niveau : %s",
        f"message.{MODID}.village.population": "Habitants : %s / %s",
        f"message.{MODID}.village.stock": "Bois en stock : %s bûches",
        f"message.{MODID}.village.sans_stockage": "Aucun stockage : posez un coffre contre la pierre de fondation.",
        f"message.{MODID}.village.plein": "Le campement est complet (%s habitants). Il faudra l'agrandir.",
        f"message.{MODID}.village.prix": "Il faut %s pains pour convaincre un habitant de rester.",
        f"message.{MODID}.village.recrue": "%s rejoint %s comme %s.",
        f"message.{MODID}.habitant.fiche": "%s, %s — %s — porte %s bûches.",
        f"message.{MODID}.habitant.vagabond": "sans village",
        f"message.{MODID}.habitant.village": "village en %s, %s, %s",
    })
    lang_en.update({
        f"block.{MODID}.pierre_de_fondation": "Foundation Stone",
        f"entity.{MODID}.habitant": "Villager",
        f"metier.{MODID}.sans_metier": "Jobless",
        f"metier.{MODID}.bucheron": "Woodcutter",
        f"niveau.{MODID}.1": "Camp", f"niveau.{MODID}.2": "Hamlet", f"niveau.{MODID}.3": "Village",
        f"niveau.{MODID}.4": "Fortified Town", f"niveau.{MODID}.5": "City",
        f"message.{MODID}.village.fonde": "⚑ You found the camp of %s.",
        f"message.{MODID}.village.aide": "Place a chest against the stone (storage); right-click with %s bread to recruit a villager.",
        f"message.{MODID}.village.titre": "⚑ %s",
        f"message.{MODID}.village.niveau": "Level: %s",
        f"message.{MODID}.village.population": "Villagers: %s / %s",
        f"message.{MODID}.village.stock": "Wood in storage: %s logs",
        f"message.{MODID}.village.sans_stockage": "No storage: place a chest against the foundation stone.",
        f"message.{MODID}.village.plein": "The camp is full (%s villagers). It will need to grow.",
        f"message.{MODID}.village.prix": "It takes %s bread to convince a villager to stay.",
        f"message.{MODID}.village.recrue": "%s joins %s as a %s.",
        f"message.{MODID}.habitant.fiche": "%s, %s — %s — carrying %s logs.",
        f"message.{MODID}.habitant.vagabond": "no village",
        f"message.{MODID}.habitant.village": "village at %s, %s, %s",
    })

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


def butin_dalle(id_bloc: str) -> dict:
    """Une dalle double rend deux dalles."""
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "entries": [{
                "type": "minecraft:item", "name": f"{MODID}:{id_bloc}",
                "modifier": [
                    {"type": "minecraft:set_count", "count": 2,
                     "condition": {"type": "minecraft:match_block", "blocks": f"{MODID}:{id_bloc}",
                                   "state": {"type": "double"}}},
                    {"type": "minecraft:explosion_decay"},
                ],
            }],
        }],
        "random_sequence": f"{MODID}:blocks/{id_bloc}",
    }


def etats_escalier(modele: str) -> dict:
    """Variantes d'un escalier (mêmes rotations que les escaliers de Minecraft)."""
    variantes = {}
    for sens, y0 in (("east", 0), ("south", 90), ("west", 180), ("north", 270)):
        for moitie in ("bottom", "top"):
            for forme in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                m = modele if forme == "straight" else modele + ("_interieur" if forme.startswith("inner") else "_exterieur")
                y = y0
                if moitie == "bottom" and forme.endswith("_left"):
                    y += 270
                if moitie == "top" and forme.endswith("_right"):
                    y += 90
                v = {"model": m}
                if moitie == "top":
                    v["x"] = 180
                if y % 360:
                    v["y"] = y % 360
                if "x" in v or "y" in v:
                    v["uvlock"] = True
                variantes[f"facing={sens},half={moitie},shape={forme}"] = v
    return variantes


def recettes_construction(rec: Path, q) -> None:
    """Fabrication des blocs de construction médiévaux."""
    ecrire_json(rec / "moellons.json", {"type": "minecraft:crafting_shaped", "category": "building",
                                        "pattern": ["#C", "C#"], "key": {"#": "minecraft:cobblestone", "C": "minecraft:stone"},
                                        "result": {"id": q("moellons"), "count": 4}})
    ecrire_json(rec / "moellons_moussus.json", {"type": "minecraft:crafting_shapeless", "category": "building",
                                                "ingredients": [q("moellons"), "minecraft:vine"],
                                                "result": {"id": q("moellons_moussus"), "count": 1}})
    ecrire_json(rec / "moellons_moussus_mousse.json", {"type": "minecraft:crafting_shapeless", "category": "building",
                                                       "ingredients": [q("moellons"), "minecraft:moss_block"],
                                                       "result": {"id": q("moellons_moussus"), "count": 1}})
    ecrire_json(rec / "torchis.json", {"type": "minecraft:crafting_shapeless", "category": "building",
                                       "ingredients": ["minecraft:clay_ball", "minecraft:wheat", "minecraft:dirt"],
                                       "result": {"id": q("torchis"), "count": 2}})
    ecrire_json(rec / "colombage.json", {"type": "minecraft:crafting_shaped", "category": "building",
                                         "pattern": [" S ", "STS", " S "], "key": {"S": "minecraft:stick", "T": q("torchis")},
                                         "result": {"id": q("colombage"), "count": 2}})
    ecrire_json(rec / "colombage_diagonale.json", {"type": "minecraft:crafting_shapeless", "category": "building",
                                                   "ingredients": [q("colombage"), "minecraft:stick"],
                                                   "result": {"id": q("colombage_diagonale"), "count": 1}})
    ecrire_json(rec / "colombage_croix.json", {"type": "minecraft:crafting_shapeless", "category": "building",
                                               "ingredients": [q("colombage_diagonale"), "minecraft:stick"],
                                               "result": {"id": q("colombage_croix"), "count": 1}})
    ecrire_json(rec / "bardeaux.json", {"type": "minecraft:crafting_shaped", "category": "building",
                                        "pattern": ["SS", "SS"], "key": {"S": "#minecraft:wooden_slabs"},
                                        "result": {"id": q("bardeaux"), "count": 4}})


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
    rec = data / "recipe"
    q = lambda s: f"{MODID}:{s}"  # noqa: E731
    lang_fr = {f"itemGroup.{MODID}.ressources": "Terres Oubliées — Ressources",
               f"itemGroup.{MODID}.outils": "Terres Oubliées — Outils"}
    lang_en = {f"itemGroup.{MODID}.ressources": "Forgotten Lands — Resources",
               f"itemGroup.{MODID}.outils": "Forgotten Lands — Tools"}
    pioche, niveau_outil = [], {}
    tags_c_bloc, tags_c_objet, tags_mc_objet, tags_mod_objet = {}, {}, {}, {}

    def bloc_cube(b):
        ecrire_json(assets / "blockstates" / f"{b}.json", {"variants": {"": {"model": f"{MODID}:block/{b}"}}})
        ecrire_json(assets / "models/block" / f"{b}.json",
                    {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MODID}:block/{b}"}})
        ecrire_json(assets / "items" / f"{b}.json",
                    {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{b}"}})

    def objet_plat(o, parent="minecraft:item/generated"):
        ecrire_json(assets / "models/item" / f"{o}.json", {"parent": parent, "textures": {"layer0": f"{MODID}:item/{o}"}})
        ecrire_json(assets / "items" / f"{o}.json", {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{o}"}})

    couleurs_par_metal = {}
    for i, m in enumerate(METAUX):
        n, c, coul, mi = m["nom"], m["c"], m["couleurs"], m["minerai"]
        couleurs_par_metal[n] = coul
        de, met, en = m["fr"]["de"], m["fr"]["metal"], m["en"]["metal"]
        g = 1000 * (i + 1)
        tex = assets / "textures"
        lingot, bloc = f"lingot_{n}", f"bloc_{n}"

        # Lingot et bloc de stockage (tous les métaux)
        ecrire_png(tex / "item" / f"{lingot}.png", dessin(SPRITES["lingot"], coul))
        ecrire_png(tex / "block" / f"{bloc}.png", bloc_metal(coul, g + 3))
        objet_plat(lingot)
        bloc_cube(bloc)
        ecrire_json(data / "loot_table/blocks" / f"{bloc}.json", butin_simple(bloc))
        ecrire_json(rec / f"{bloc}.json", compacter(q(lingot), q(bloc)))
        ecrire_json(rec / f"{lingot}_depuis_bloc.json", decompacter(q(bloc), q(lingot)))
        pioche.append(bloc)
        niveau_outil[bloc] = mi["outil"] if mi else "stone"
        for d in (tags_c_bloc, tags_c_objet):
            d.setdefault(f"storage_blocks/{c}", []).append(q(bloc))
        tags_c_objet.setdefault(f"ingots/{c}", []).append(q(lingot))
        lang_fr.update({f"block.{MODID}.{bloc}": f"Bloc {de}", f"item.{MODID}.{lingot}": f"Lingot {de}"})
        lang_en.update({f"block.{MODID}.{bloc}": f"Block of {en}", f"item.{MODID}.{lingot}": f"{en} Ingot"})

        if mi is None:
            # Alliage : recette de mélange
            a = m["alliage"]
            if a:
                ecrire_json(rec / f"{lingot}_alliage.json", {
                    "type": "minecraft:crafting_shapeless", "category": "misc",
                    "ingredients": a["ingredients"], "result": {"id": q(lingot), "count": a["quantite"]}})
            continue

        # Métal naturel : minerais, brut, bloc brut, fonte, génération
        minerai, profond, brut, bloc_brut = f"minerai_{n}", f"minerai_{n}_profond", f"{n}_brut", f"bloc_{n}_brut"
        coul_min = m.get("couleurs_minerai", coul)
        ecrire_png(tex / "block" / f"{minerai}.png", ajouter_filon(fond_pierre(g, False), coul_min, g + 1))
        ecrire_png(tex / "block" / f"{profond}.png", ajouter_filon(fond_pierre(g + 2, True), coul_min, g + 1))
        ecrire_png(tex / "block" / f"{bloc_brut}.png", bloc_brut_texture(coul_min, g + 4))
        ecrire_png(tex / "item" / f"{brut}.png", dessin(SPRITES["brut"], coul_min))
        for b in (minerai, profond, bloc_brut):
            bloc_cube(b)
            pioche.append(b)
            niveau_outil[b] = mi["outil"]
        niveau_outil[bloc_brut] = mi["outil"]
        objet_plat(brut)
        ecrire_json(data / "loot_table/blocks" / f"{minerai}.json", butin_minerai(minerai, brut))
        ecrire_json(data / "loot_table/blocks" / f"{profond}.json", butin_minerai(profond, brut))
        ecrire_json(data / "loot_table/blocks" / f"{bloc_brut}.json", butin_simple(bloc_brut))

        minerais = [q(minerai), q(profond)]
        ecrire_json(rec / f"{lingot}_four_brut.json", cuisson("minecraft:smelting", q(brut), q(lingot), mi["xp"], 200))
        ecrire_json(rec / f"{lingot}_haut_fourneau_brut.json",
                    cuisson("minecraft:blasting", q(brut), q(lingot), mi["xp"], 100))
        ecrire_json(rec / f"{lingot}_four_minerai.json", cuisson("minecraft:smelting", minerais, q(lingot), mi["xp"], 200))
        ecrire_json(rec / f"{lingot}_haut_fourneau_minerai.json",
                    cuisson("minecraft:blasting", minerais, q(lingot), mi["xp"], 100))
        ecrire_json(rec / f"{bloc_brut}.json", compacter(q(brut), q(bloc_brut)))
        ecrire_json(rec / f"{brut}_depuis_bloc.json", decompacter(q(bloc_brut), q(brut)))

        # Génération : dans l'Overworld en attendant l'île d'Eldoria (phase 2)
        ecrire_json(data / "worldgen/feature" / f"{minerai}.json", {
            "type": "minecraft:ore", "size": mi["taille"], "discard_chance_on_air_exposure": 0.0,
            "targets": [
                {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"},
                 "state": q(minerai)},
                {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:deepslate_ore_replaceables"},
                 "state": q(profond)},
            ],
        })
        ecrire_json(data / "worldgen/placed_feature" / f"{minerai}.json", {
            "feature": q(minerai),
            "placement": [
                {"type": "minecraft:count", "count": mi["nombre"]},
                {"type": "minecraft:in_square"},
                {"type": "minecraft:height_range", "height": {
                    "type": "minecraft:trapezoid",
                    "min_inclusive": {"absolute": mi["min"]}, "max_inclusive": {"absolute": mi["max"]}}},
                {"type": "minecraft:biome"},
            ],
        })
        ecrire_json(data / "neoforge/biome_modifier" / f"{minerai}.json", {
            "type": "neoforge:add_features", "biomes": mi.get("biomes", "#minecraft:is_overworld"),
            "features": q(minerai), "step": "underground_ores",
        })

        for d in (tags_c_bloc, tags_c_objet):
            d.setdefault(f"ores/{c}", []).extend(minerais)
            d.setdefault(f"storage_blocks/raw_{c}", []).append(q(bloc_brut))
        tags_c_objet.setdefault(f"raw_materials/{c}", []).append(q(brut))
        lang_fr.update({
            f"block.{MODID}.{minerai}": m["fr"].get("minerai", f"Minerai {de}"),
            f"block.{MODID}.{profond}": m["fr"].get("minerai", f"Minerai {de}") + " des abîmes",
            f"block.{MODID}.{bloc_brut}": f"Bloc {de} brut",
            f"item.{MODID}.{brut}": m["fr"].get("brut", f"{met[0].upper()}{met[1:]} brut"),
        })
        lang_en.update({
            f"block.{MODID}.{minerai}": m["en"].get("minerai", f"{en} Ore"),
            f"block.{MODID}.{profond}": "Deepslate " + m["en"].get("minerai", f"{en} Ore"),
            f"block.{MODID}.{bloc_brut}": f"Block of Raw {en}",
            f"item.{MODID}.{brut}": f"Raw {en}",
        })

    # Cristaux et minéraux
    for i, gm in enumerate(GEMMES):
        n, obj, coul = gm["nom"], gm["objet"], gm["couleurs"]
        minerai, profond, bloc = f"minerai_{n}", f"minerai_{n}_profond", f"bloc_{n}"
        g = 5000 + 100 * i
        tex = assets / "textures"
        dessiner_ore = D.ajouter_cristaux if gm["sprite"] == "cristal" else ajouter_filon
        ecrire_png(tex / "block" / f"{minerai}.png", dessiner_ore(fond_pierre(g, False), coul, g + 1))
        ecrire_png(tex / "block" / f"{profond}.png", dessiner_ore(fond_pierre(g + 2, True), coul, g + 1))
        ecrire_png(tex / "block" / f"{bloc}.png",
                   D.bloc_cristal(coul, g + 3) if gm["sprite"] == "cristal" else bloc_brut_texture(coul, g + 3))
        ecrire_png(tex / "item" / f"{obj}.png", dessin(SPRITES[gm["sprite"]], coul))
        for b_ in (minerai, profond, bloc):
            bloc_cube(b_)
            pioche.append(b_)
            niveau_outil[b_] = gm["outil"]
        objet_plat(obj)
        ecrire_json(data / "loot_table/blocks" / f"{minerai}.json", butin_minerai(minerai, obj))
        ecrire_json(data / "loot_table/blocks" / f"{profond}.json", butin_minerai(profond, obj))
        ecrire_json(data / "loot_table/blocks" / f"{bloc}.json", butin_simple(bloc))
        ecrire_json(rec / f"{bloc}.json", compacter(q(obj), q(bloc)))
        ecrire_json(rec / f"{obj}_depuis_bloc.json", decompacter(q(bloc), q(obj)))
        ecrire_json(data / "worldgen/feature" / f"{minerai}.json", {
            "type": "minecraft:ore", "size": gm["taille"], "discard_chance_on_air_exposure": 0.0,
            "targets": [
                {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:stone_ore_replaceables"},
                 "state": q(minerai)},
                {"target": {"predicate_type": "minecraft:tag_match", "tag": "minecraft:deepslate_ore_replaceables"},
                 "state": q(profond)}]})
        ecrire_json(data / "worldgen/placed_feature" / f"{minerai}.json", {"feature": q(minerai), "placement": [
            {"type": "minecraft:count", "count": gm["nombre"]}, {"type": "minecraft:in_square"},
            {"type": "minecraft:height_range", "height": {"type": "minecraft:trapezoid",
             "min_inclusive": {"absolute": gm["min"]}, "max_inclusive": {"absolute": gm["max"]}}},
            {"type": "minecraft:biome"}]})
        ecrire_json(data / "neoforge/biome_modifier" / f"{minerai}.json", {
            "type": "neoforge:add_features", "biomes": gm["biomes"], "features": q(minerai), "step": "underground_ores"})
        fr, de = gm["fr"]
        en, en_bloc = gm["en"]
        lang_fr.update({f"item.{MODID}.{obj}": fr, f"block.{MODID}.{minerai}": f"Minerai {de}",
                        f"block.{MODID}.{profond}": f"Minerai {de} des abîmes", f"block.{MODID}.{bloc}": f"Bloc {de}"})
        lang_en.update({f"item.{MODID}.{obj}": en, f"block.{MODID}.{minerai}": f"{en_bloc} Ore",
                        f"block.{MODID}.{profond}": f"Deepslate {en_bloc} Ore", f"block.{MODID}.{bloc}": f"Block of {en_bloc}"})

    # Blocs propres aux biomes
    pelle = []
    for b_, fonction, outil_, fr, en in BLOCS_BIOMES:
        ecrire_png(assets / "textures/block" / f"{b_}.png", getattr(D, fonction)(sum(map(ord, b_)) + 9000))
        bloc_cube(b_)
        ecrire_json(data / "loot_table/blocks" / f"{b_}.json", butin_simple(b_))
        (pioche if outil_ == "pickaxe" else pelle).append(b_)
        lang_fr[f"block.{MODID}.{b_}"] = fr
        lang_en[f"block.{MODID}.{b_}"] = en

    # Blocs de construction médiévaux (+ escaliers et dalles)
    hache, escaliers, dalles = [], [], []
    for b_, outil_, marches, fr, en, fr_de, en_pl in CONSTRUCTION:
        bloc_cube(b_)
        ecrire_json(data / "loot_table/blocks" / f"{b_}.json", butin_simple(b_))
        {"pickaxe": pioche, "shovel": pelle, "axe": hache}[outil_].append(b_)
        lang_fr[f"block.{MODID}.{b_}"] = fr
        lang_en[f"block.{MODID}.{b_}"] = en
        if not marches:
            continue
        esc, dal = f"{b_}_escalier", f"{b_}_dalle"
        tex_b = q(f"block/{b_}")
        trois = {"bottom": tex_b, "top": tex_b, "side": tex_b}
        for suffixe, parent in (("", "stairs"), ("_interieur", "inner_stairs"), ("_exterieur", "outer_stairs")):
            ecrire_json(assets / "models/block" / f"{esc}{suffixe}.json", {"parent": f"minecraft:block/{parent}", "textures": trois})
        ecrire_json(assets / "models/block" / f"{dal}.json", {"parent": "minecraft:block/slab", "textures": trois})
        ecrire_json(assets / "models/block" / f"{dal}_haut.json", {"parent": "minecraft:block/slab_top", "textures": trois})
        ecrire_json(assets / "blockstates" / f"{esc}.json", {"variants": etats_escalier(q(f"block/{esc}"))})
        ecrire_json(assets / "blockstates" / f"{dal}.json", {"variants": {
            "type=bottom": {"model": q(f"block/{dal}")}, "type=top": {"model": q(f"block/{dal}_haut")},
            "type=double": {"model": q(f"block/{b_}")}}})
        ecrire_json(assets / "items" / f"{esc}.json", {"model": {"type": "minecraft:model", "model": q(f"block/{esc}")}})
        ecrire_json(assets / "items" / f"{dal}.json", {"model": {"type": "minecraft:model", "model": q(f"block/{dal}")}})
        ecrire_json(data / "loot_table/blocks" / f"{esc}.json", butin_simple(esc))
        ecrire_json(data / "loot_table/blocks" / f"{dal}.json", butin_dalle(dal))
        ecrire_json(rec / f"{esc}.json", {"type": "minecraft:crafting_shaped", "category": "building",
                                          "pattern": ["#  ", "## ", "###"], "key": {"#": q(b_)},
                                          "result": {"id": q(esc), "count": 4}})
        ecrire_json(rec / f"{dal}.json", {"type": "minecraft:crafting_shaped", "category": "building",
                                          "pattern": ["###"], "key": {"#": q(b_)}, "result": {"id": q(dal), "count": 6}})
        if outil_ == "pickaxe":
            for o, n_ in ((esc, 1), (dal, 2)):
                ecrire_json(rec / f"{o}_tailleur.json", {"type": "minecraft:stonecutting", "ingredient": q(b_),
                                                          "result": {"id": q(o), "count": n_}})
        {"pickaxe": pioche, "shovel": pelle, "axe": hache}[outil_].extend([esc, dal])
        escaliers.append(esc)
        dalles.append(dal)
        lang_fr[f"block.{MODID}.{esc}"] = f"Escalier {fr_de}"
        lang_fr[f"block.{MODID}.{dal}"] = f"Dalle {fr_de}"
        lang_en[f"block.{MODID}.{esc}"] = f"{en_pl} Stairs"
        lang_en[f"block.{MODID}.{dal}"] = f"{en_pl} Slab"
    # Poutre de charpente (bloc orienté comme une bûche) : colombages, encorbellements, hourds
    ecrire_json(assets / "blockstates/poutre.json", {"variants": {
        "axis=y": {"model": q("block/poutre")},
        "axis=z": {"model": q("block/poutre_horizontale"), "x": 90},
        "axis=x": {"model": q("block/poutre_horizontale"), "x": 90, "y": 90}}})
    colonne = {"end": q("block/poutre_bout"), "side": q("block/poutre")}
    ecrire_json(assets / "models/block/poutre.json", {"parent": "minecraft:block/cube_column", "textures": colonne})
    ecrire_json(assets / "models/block/poutre_horizontale.json", {"parent": "minecraft:block/cube_column_horizontal",
                                                                  "textures": colonne})
    ecrire_json(assets / "items/poutre.json", {"model": {"type": "minecraft:model", "model": q("block/poutre")}})
    ecrire_json(data / "loot_table/blocks/poutre.json", butin_simple("poutre"))
    ecrire_json(rec / "poutre.json", {"type": "minecraft:crafting_shaped", "category": "building", "pattern": ["#", "#"],
                                      "key": {"#": "#minecraft:logs"}, "result": {"id": q("poutre"), "count": 2}})
    hache.append("poutre")
    lang_fr[f"block.{MODID}.poutre"] = "Poutre de chêne"
    lang_en[f"block.{MODID}.poutre"] = "Oak Beam"
    recettes_construction(rec, q)
    lang_fr[f"pack.{MODID}.rustique"] = "Terres Oubliées — Rustique"
    lang_en[f"pack.{MODID}.rustique"] = "Forgotten Lands — Rustic"

    # Outils
    for n in METAUX_OUTILS:
        m = next(x for x in METAUX if x["nom"] == n)
        coul = couleurs_par_metal[n]
        tags_mod_objet.setdefault(f"materiaux_outils_{n}", []).append(q(f"lingot_{n}"))
        for type_, (tag_mc, motif, nom_fr, nom_en) in OUTILS.items():
            o = f"{type_}_{n}"
            ecrire_png(assets / "textures/item" / f"{o}.png", dessin(SPRITES[type_], coul))
            objet_plat(o, "minecraft:item/handheld")
            ecrire_json(rec / f"{o}.json", {
                "type": "minecraft:crafting_shaped", "category": "equipment", "pattern": motif,
                "key": {"#": q(f"lingot_{n}"), "|": "minecraft:stick"}, "result": {"id": q(o), "count": 1}})
            tags_mc_objet.setdefault(tag_mc, []).append(q(o))
            lang_fr[f"item.{MODID}.{o}"] = f"{nom_fr} en {m['fr']['metal']}"
            lang_en[f"item.{MODID}.{o}"] = f"{m['en']['metal']} {nom_en}"

    # Armes et armures
    noms = {m["nom"]: (m["fr"]["metal"], m["en"]["metal"]) for m in METAUX}
    generer_equipement(assets, data, rec, q, couleurs_par_metal, noms, lang_fr, lang_en, tags_mc_objet)

    # Armures en volume (17 sets) : voir outils/armures/
    sys.path.insert(0, str(Path(__file__).resolve().parent / "armures"))
    import ressources as armures_ressources
    armures_ressources.generer(assets, data, rec, lang_fr, lang_en, tags_mc_objet, tags_mod_objet)

    # Monde d'Eldoria : noms du type de monde et des biomes (les fichiers sont produits par generer_monde.py)
    biomes = {"hautes_terres": ("Hautes Terres", "Highlands"),
              "sylve_des_anciens": ("Sylve des Anciens", "Ancient Sylvan Forest"),
              "marches_du_givre": ("Marches du Givre", "Frost Marches"),
              "terres_calcinees": ("Terres Calcinées", "Scorched Lands"),
              "profondeurs_luminescentes": ("Profondeurs Luminescentes", "Luminous Depths")}
    for b_id, (fr, en) in biomes.items():
        lang_fr[f"biome.{MODID}.{b_id}"] = fr
        lang_en[f"biome.{MODID}.{b_id}"] = en
    lang_fr[f"generator.{MODID}.eldoria"] = "Eldoria (Terres Oubliées)"
    lang_en[f"generator.{MODID}.eldoria"] = "Eldoria (Forgotten Lands)"

    # Village : pierre de fondation et habitant
    generer_village(assets, data, rec, q, lang_fr, lang_en, pioche)

    # Ateliers : la fonderie (bloc orientable qui s'allume pendant la fonte)
    tex = assets / "textures/block"
    ecrire_png(tex / "fonderie_cote.png", briques(7001))
    ecrire_png(tex / "fonderie_dessus.png", dessus_fonderie(7002))
    ecrire_png(tex / "fonderie_face.png", face_fonderie(7003, False))
    ecrire_png(tex / "fonderie_face_allumee.png", face_fonderie(7003, True))
    for suffixe, face in (("", "fonderie_face"), ("_allumee", "fonderie_face_allumee")):
        ecrire_json(assets / "models/block" / f"fonderie{suffixe}.json", {
            "parent": "minecraft:block/orientable",
            "textures": {"top": q("block/fonderie_dessus"), "front": q(f"block/{face}"),
                         "side": q("block/fonderie_cote")}})
    rotations = {"north": 0, "east": 90, "south": 180, "west": 270}
    variantes = {}
    for sens, rot in rotations.items():
        for lit in ("false", "true"):
            v = {"model": q("block/fonderie_allumee" if lit == "true" else "block/fonderie")}
            if rot:
                v["y"] = rot
            variantes[f"facing={sens},lit={lit}"] = v
    ecrire_json(assets / "blockstates/fonderie.json", {"variants": variantes})
    ecrire_json(assets / "items/fonderie.json", {"model": {"type": "minecraft:model", "model": q("block/fonderie")}})
    ecrire_json(data / "loot_table/blocks/fonderie.json", butin_simple("fonderie"))
    ecrire_json(rec / "fonderie.json", {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["III", "BFB", "BBB"],
        "key": {"I": "minecraft:iron_ingot", "F": "minecraft:furnace", "B": "minecraft:bricks"},
        "result": {"id": q("fonderie"), "count": 1}})
    pioche.append("fonderie")
    lang_fr.update({f"block.{MODID}.fonderie": "Fonderie",
                    f"container.{MODID}.fonderie.recettes": "Alliages",
                    f"container.{MODID}.fonderie.combustible": "Charbon, charbon de bois ou bloc de charbon"})
    lang_en.update({f"block.{MODID}.fonderie": "Foundry",
                    f"container.{MODID}.fonderie.recettes": "Alloys",
                    f"container.{MODID}.fonderie.combustible": "Coal, charcoal or block of coal"})

    # Tags
    mc = res / "data/minecraft/tags/block"
    ecrire_json(mc / "mineable/pickaxe.json", tag(q(b) for b in pioche))
    ecrire_json(mc / "mineable/shovel.json", tag(q(b) for b in pelle))
    ecrire_json(mc / "mineable/axe.json", tag(q(b) for b in hache))
    ecrire_json(mc / "stairs.json", tag(q(b) for b in escaliers))
    ecrire_json(mc / "slabs.json", tag(q(b) for b in dalles))
    ecrire_json(res / "data/minecraft/tags/item/stairs.json", tag(q(b) for b in escaliers))
    ecrire_json(res / "data/minecraft/tags/item/slabs.json", tag(q(b) for b in dalles))
    for niveau in ("stone", "iron", "diamond"):
        blocs = [q(b) for b, v in niveau_outil.items() if v == niveau]
        chemin = mc / f"needs_{niveau}_tool.json"
        if blocs:
            ecrire_json(chemin, tag(blocs))
        elif chemin.exists():
            chemin.unlink()
    for chemin, valeurs in tags_c_bloc.items():
        ecrire_json(res / "data/c/tags/block" / f"{chemin}.json", tag(valeurs))
    for chemin, valeurs in tags_c_objet.items():
        ecrire_json(res / "data/c/tags/item" / f"{chemin}.json", tag(valeurs))
    for chemin, valeurs in tags_mc_objet.items():
        ecrire_json(res / "data/minecraft/tags/item" / f"{chemin}.json", tag(valeurs))
    for chemin, valeurs in tags_mod_objet.items():
        ecrire_json(data / "tags/item" / f"{chemin}.json", tag(valeurs))
    ecrire_json(assets / "lang/fr_fr.json", dict(sorted(lang_fr.items())))
    ecrire_json(assets / "lang/en_us.json", dict(sorted(lang_en.items())))
    print(f"{len(METAUX)} métaux et {len(METAUX_OUTILS) * len(OUTILS)} outils générés dans {res}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage : python3 outils/generer_ressources.py <racine du dépôt>")
    generer(Path(sys.argv[1]).resolve())
