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
        "minerai": {"outil": "stone", "taille": 9, "nombre": 12, "min": -16, "max": 112, "xp": 0.7},
    },
    {
        "nom": "argent", "c": "silver",
        "fr": {"metal": "argent", "de": "d'argent"}, "en": {"metal": "Silver"},
        "couleurs": ((0x7C, 0x82, 0x90), (0xC9, 0xCE, 0xD8), (0xE8, 0xEC, 0xF2), (0xFF, 0xFF, 0xFF)),
        "minerai": {"outil": "iron", "taille": 7, "nombre": 5, "min": -64, "max": 32, "xp": 1.0},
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


def bloc_brut_texture(couleurs, graine: int) -> Image.Image:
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



# Têtes d'outils : pour chaque ligne y, les colonnes x occupées. Le manche part en diagonale du coin bas-gauche.
TETES = {
    "pioche": {1: range(3, 8), 2: range(6, 11), 3: range(9, 12), 4: range(10, 13), 5: range(11, 13),
               6: range(12, 14), 7: range(12, 14), 8: range(13, 14)},
    "hache": {0: range(8, 11), 1: range(7, 12), 2: range(6, 12), 3: range(6, 12), 4: range(7, 11), 5: range(8, 10)},
    "pelle": {1: range(11, 13), 2: range(10, 14), 3: range(9, 14), 4: range(9, 13), 5: range(10, 12)},
    "houe": {1: range(7, 14), 2: [6, 7, 8, 12, 13], 3: [6, 7]},
}
FIN_MANCHE = {"pioche": 10, "hache": 13, "pelle": 9, "houe": 12}
BOIS = ((0x3B, 0x27, 0x14, 255), (0x6B, 0x47, 0x24, 255), (0x92, 0x66, 0x38, 255))


def outil(type_, couleurs) -> Image.Image:
    """Dessine un outil : manche en bois en diagonale, tête de métal ombrée, contour sombre automatique."""
    ombre, base, clair, reflet = [c + (255,) for c in couleurs]
    contour_metal = (max(0, couleurs[0][0] - 45), max(0, couleurs[0][1] - 45), max(0, couleurs[0][2] - 40), 255)
    tete = {(x, y) for y, xs in TETES[type_].items() for x in xs}
    manche = {(x, 15 - x) for x in range(1, FIN_MANCHE[type_] + 1)} - tete
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for (x, y) in manche:
        img.putpixel((x, y), BOIS[2] if x % 3 == 0 else BOIS[1])
    for (x, y) in tete:
        if (x, y - 1) not in tete or (x - 1, y) not in tete:
            c = clair
        elif (x, y + 1) not in tete or (x + 1, y) not in tete:
            c = ombre
        else:
            c = base
        img.putpixel((x, y), c)
    x0, y0 = min(tete, key=lambda q: (q[1], q[0]))
    img.putpixel((x0 + 1, y0) if (x0 + 1, y0) in tete else (x0, y0), reflet)
    plein = tete | manche
    for y in range(16):
        for x in range(16):
            if (x, y) in plein:
                continue
            voisins = {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}
            if voisins & tete:
                img.putpixel((x, y), contour_metal)
            elif voisins & manche:
                img.putpixel((x, y), BOIS[0])
    return img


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


def diag(x0, x1, c):
    """Pixels de la diagonale x + y = c, de x0 à x1 inclus."""
    return {(x, c - x) for x in range(x0, x1 + 1) if 0 <= c - x < 16}


def arme(type_, couleurs) -> Image.Image:
    """Dessine une arme en diagonale : lame ou tête en métal, garde, poignée en bois, contour automatique."""
    ombre, base, clair, reflet = [c + (255,) for c in couleurs]
    contour_metal = (max(0, couleurs[0][0] - 45), max(0, couleurs[0][1] - 45), max(0, couleurs[0][2] - 40), 255)
    garde_c = (0x5A, 0x48, 0x2E, 255)
    lame_claire, lame_sombre, garde, manche, pointe = set(), set(), set(), set(), set()
    if type_ in ("epee_courte", "epee_longue"):
        fin = 10 if type_ == "epee_courte" else 13
        lame_claire = diag(5, fin, 15)
        lame_sombre = diag(6, fin, 16)
        pointe = {(fin + 1, 14 - fin)}
        garde = {(2, 10), (3, 11), (4, 12), (5, 13), (3, 10), (4, 11), (5, 12)} - lame_claire
        manche = diag(1, 3, 15) - garde
    elif type_ == "masse":
        manche = diag(1, 8, 15)
        tete = {(x, y) for x in range(8, 15) for y in range(1, 8) if (x - 11) ** 2 + (y - 4) ** 2 <= 7}
        lame_claire = {(x, y) for (x, y) in tete if x + y <= 15}
        lame_sombre = tete - lame_claire
        pointe = {(11, 0), (15, 4), (14, 1)}
    else:  # lance
        manche = diag(0, 10, 15)
        lame_claire = diag(11, 13, 15) | {(10, 3), (11, 3)}
        lame_sombre = diag(11, 13, 16) | {(12, 5), (12, 4)}
        pointe = {(14, 1), (15, 0)}
        garde = {(9, 5), (10, 6)}
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for p in manche:
        img.putpixel(p, BOIS[2] if p[0] % 3 == 0 else BOIS[1])
    for p in garde:
        img.putpixel(p, garde_c)
    for p in lame_sombre:
        img.putpixel(p, ombre if type_ != "masse" else base)
    for p in lame_claire:
        img.putpixel(p, clair)
    for p in pointe:
        img.putpixel(p, reflet)
    plein = manche | garde | lame_sombre | lame_claire | pointe
    metal = lame_sombre | lame_claire | pointe
    for y in range(16):
        for x in range(16):
            if (x, y) in plein:
                continue
            voisins = {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}
            if voisins & metal:
                img.putpixel((x, y), contour_metal)
            elif voisins & (manche | garde):
                img.putpixel((x, y), BOIS[0])
    return img


FORMES_ARMURES = {
    "casque": [
        "", "", "",
        "....nnnnnnnn....",
        "...nrcccccbbn...",
        "..ncbbbbbbbbon..",
        "..ncbbbbbbbbon..",
        "..nbbnnnnnnbon..",
        "..nbn......nbn..",
        "..nbn......nbn..",
        "..non......non..",
        "...n........n...",
    ],
    "plastron": [
        "",
        "..nnnn....nnnn..",
        ".nrccbn..nbccbn.",
        ".ncbbbnnnnbbbbn.",
        ".nbbbbccccbbbon.",
        ".nnbbbbbbbbbbnn.",
        "..nbbbbbbbbbbn..",
        "..nbbbbccbbbon..",
        "..nbbbbbbbbbon..",
        "..nbbbbbbbbbon..",
        "..nbbbbbbbbbon..",
        "..noooooooooon..",
        "...nnnnnnnnnn...",
    ],
    "jambieres": [
        "",
        "...nnnnnnnnnn...",
        "...nrccccccbn...",
        "...nbbbbbbbbn...",
        "...nbbbnnbbbn...",
        "...nbbn..nbbn...",
        "...nbbn..nbbn...",
        "...nbbn..nbbn...",
        "...nbbn..nbbn...",
        "...nbbn..nbbn...",
        "...nbon..nbon...",
        "...nnnn..nnnn...",
    ],
    "bottes": [
        "", "", "", "", "",
        "..nnnn....nnnn..",
        "..nrcn....ncbn..",
        "..nbbn....nbbn..",
        "..nbbn....nbbn..",
        ".nbbbn....nbbbn.",
        ".nbbbon..nobbbn.",
        ".nnnnnn..nnnnnn.",
    ],
}


def icone_armure(type_, couleurs) -> Image.Image:
    forme = [(ligne + "." * 16)[:16] for ligne in FORMES_ARMURES[type_]]
    forme += ["." * 16] * (16 - len(forme))
    return objet(forme, couleurs)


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
            ecrire_png(assets / "textures/item" / f"{o}.png", arme(type_, coul))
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
            ecrire_png(assets / "textures/item" / f"{o}.png", icone_armure(type_, coul))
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
        ecrire_png(tex / "item" / f"{lingot}.png", objet(FORME_LINGOT, coul))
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
        ecrire_png(tex / "block" / f"{minerai}.png", ajouter_filon(fond_pierre(g, False), coul, g + 1))
        ecrire_png(tex / "block" / f"{profond}.png", ajouter_filon(fond_pierre(g + 2, True), coul, g + 1))
        ecrire_png(tex / "block" / f"{bloc_brut}.png", bloc_brut_texture(coul, g + 4))
        ecrire_png(tex / "item" / f"{brut}.png", objet(FORME_BRUT, coul))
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
            "type": "neoforge:add_features", "biomes": "#minecraft:is_overworld",
            "features": q(minerai), "step": "underground_ores",
        })

        for d in (tags_c_bloc, tags_c_objet):
            d.setdefault(f"ores/{c}", []).extend(minerais)
            d.setdefault(f"storage_blocks/raw_{c}", []).append(q(bloc_brut))
        tags_c_objet.setdefault(f"raw_materials/{c}", []).append(q(brut))
        lang_fr.update({
            f"block.{MODID}.{minerai}": f"Minerai {de}",
            f"block.{MODID}.{profond}": f"Minerai {de} des abîmes",
            f"block.{MODID}.{bloc_brut}": f"Bloc {de} brut",
            f"item.{MODID}.{brut}": f"{met[0].upper()}{met[1:]} brut",
        })
        lang_en.update({
            f"block.{MODID}.{minerai}": f"{en} Ore",
            f"block.{MODID}.{profond}": f"Deepslate {en} Ore",
            f"block.{MODID}.{bloc_brut}": f"Block of Raw {en}",
            f"item.{MODID}.{brut}": f"Raw {en}",
        })

    # Outils
    for n in METAUX_OUTILS:
        m = next(x for x in METAUX if x["nom"] == n)
        coul = couleurs_par_metal[n]
        tags_mod_objet.setdefault(f"materiaux_outils_{n}", []).append(q(f"lingot_{n}"))
        for type_, (tag_mc, motif, nom_fr, nom_en) in OUTILS.items():
            o = f"{type_}_{n}"
            ecrire_png(assets / "textures/item" / f"{o}.png", outil(type_, coul))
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
