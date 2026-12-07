"""Fonctions de dessin des textures (16x16, style Minecraft) des Terres Oubliées.

Tout est dessiné par le code ou à partir des sprites de sprites.py : aucune texture de Mojang n'est copiée.
Convention d'éclairage : la lumière vient d'en haut à gauche (reflets en haut à gauche, ombres en bas à droite).
"""
import random

from PIL import Image

# Bois et cuir des manches
BOIS = {"k": (0x2A, 0x1A, 0x0E, 255), "d": (0x5A, 0x3A, 0x1E, 255), "w": (0x7A, 0x52, 0x30, 255),
        "W": (0x9C, 0x6C, 0x40, 255), "l": (0x4A, 0x2E, 0x1A, 255), "L": (0x80, 0x56, 0x36, 255)}


def rgba(c):
    return tuple(c) + (255,) if len(c) == 3 else tuple(c)


def assombrir(c, d):
    return (max(0, c[0] - d), max(0, c[1] - d), max(0, c[2] - d), 255)


def palette_metal(couleurs):
    """Les 5 tons d'un métal : contour, ombre, base, clair, reflet."""
    ombre, base, clair, reflet = [rgba(c) for c in couleurs]
    return {"n": assombrir(ombre, 42), "o": ombre, "b": base, "c": clair, "r": reflet}


def dessin(forme, couleurs) -> Image.Image:
    """Transforme un sprite (16 lignes de 16 caractères, voir sprites.py) en image, avec les couleurs du métal."""
    table = dict(BOIS)
    table.update(palette_metal(couleurs))
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, ligne in enumerate(forme):
        for x, ch in enumerate(ligne):
            if ch in table:
                img.putpixel((x, y), table[ch])
    return img


# ---------------------------------------------------------------------------------------------- bruit

def bruit_lisse(graine: int, passes: int = 2):
    """Bruit 16x16 raccordable (les bords se rejoignent), adouci par moyenne des voisins. Valeurs 0..1."""
    r = random.Random(graine)
    v = [[r.random() for _ in range(16)] for _ in range(16)]
    for _ in range(passes):
        v = [[(v[y][x] * 4 + v[y][(x + 1) % 16] + v[y][(x - 1) % 16] + v[(y + 1) % 16][x] + v[(y - 1) % 16][x]) / 8
              for x in range(16)] for y in range(16)]
    mini = min(min(l) for l in v)
    maxi = max(max(l) for l in v)
    return [[(val - mini) / (maxi - mini) for val in ligne] for ligne in v]


def quantifier(valeur: float, tons):
    return tons[min(len(tons) - 1, int(valeur * len(tons)))]


# ---------------------------------------------------------------------------------------------- pierres

TONS_PIERRE = [(0x5E, 0x5E, 0x62), (0x6E, 0x6E, 0x72), (0x7C, 0x7C, 0x80), (0x8A, 0x8A, 0x8E), (0x98, 0x98, 0x9C)]
TONS_ABIMES = [(0x2E, 0x2E, 0x36), (0x38, 0x38, 0x40), (0x42, 0x42, 0x4A), (0x4C, 0x4C, 0x54), (0x58, 0x58, 0x60)]


def fond_pierre(graine: int, profond: bool) -> Image.Image:
    """Pierre (bruit doux à 5 tons, quelques fissures) ou ardoise des abîmes (strates horizontales)."""
    r = random.Random(graine)
    b = bruit_lisse(graine)
    img = Image.new("RGBA", (16, 16))
    tons = TONS_ABIMES if profond else TONS_PIERRE
    for y in range(16):
        strate = (0.18 if (y // 3) % 2 else -0.12) if profond else 0.0
        for x in range(16):
            v = min(0.999, max(0.0, b[y][x] * 0.8 + r.random() * 0.2 + strate))
            img.putpixel((x, y), rgba(quantifier(v, tons)))
    for _ in range(2 if profond else 3):  # fissures
        x, y = r.randrange(16), r.randrange(16)
        for _ in range(r.randint(2, 4)):
            img.putpixel((x % 16, y % 16), rgba(assombrir(rgba(tons[0]), 10)))
            x += r.choice([1, 1, 0])
            y += r.choice([0, 1])
    return img


# Formes des pépites de minerai : (dx, dy, ton) ; ton r reflet, c clair, b base, o ombre
PEPITES = [
    [(0, 0, "r"), (1, 0, "c"), (0, 1, "c"), (1, 1, "b"), (2, 1, "o"), (1, 2, "o")],
    [(1, 0, "c"), (0, 1, "r"), (1, 1, "b"), (2, 1, "b"), (1, 2, "o"), (2, 2, "o")],
    [(0, 0, "c"), (1, 0, "r"), (2, 0, "b"), (1, 1, "b"), (2, 1, "o")],
    [(0, 0, "r"), (0, 1, "c"), (1, 1, "b"), (0, 2, "b"), (1, 2, "o")],
]
POSITIONS_PEPITES = [(2, 2), (10, 1), (6, 6), (12, 8), (2, 10), (8, 12)]


def ajouter_filon(img: Image.Image, couleurs, graine: int, nombre: int = 6) -> Image.Image:
    """Incruste des pépites de métal ombrées, cernées d'un liseré sombre qui les détache de la roche."""
    r = random.Random(graine)
    p = palette_metal(couleurs)
    for (cx, cy) in POSITIONS_PEPITES[:nombre]:
        cx += r.randint(-1, 1)
        cy += r.randint(-1, 1)
        forme = r.choice(PEPITES)
        occupes = {((cx + dx) % 16, (cy + dy) % 16) for dx, dy, _ in forme}
        for dx, dy, _ in forme:  # liseré : pixels voisins en bas et à droite
            for vx, vy in ((1, 0), (0, 1), (1, 1)):
                q = ((cx + dx + vx) % 16, (cy + dy + vy) % 16)
                if q not in occupes:
                    img.putpixel(q, assombrir(img.getpixel(q), 22))
        for dx, dy, ton in forme:
            img.putpixel(((cx + dx) % 16, (cy + dy) % 16), p[ton])
    return img


# ---------------------------------------------------------------------------------------------- blocs de métal

def bloc_metal(couleurs, graine: int) -> Image.Image:
    """Bloc de métal : quatre plaques biseautées, joints creux, rivets aux angles, léger brossé."""
    p = palette_metal(couleurs)
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16), p["b"])
    for y in range(16):
        for x in range(16):
            lx, ly = x % 8, y % 8
            if lx == 7 or ly == 7:
                c = p["n"] if (lx == 7 and ly == 7) else p["o"]
            elif lx == 0 or ly == 0:
                c = p["c"]
            elif lx == 6 or ly == 6:
                c = p["o"]
            else:
                c = p["c"] if r.random() < 0.10 else p["b"]
            img.putpixel((x, y), c)
    for px in (0, 8):
        for py in (0, 8):
            img.putpixel((px + 2, py + 2), p["r"])
            img.putpixel((px + 3, py + 3), p["o"])
            img.putpixel((px + 4, py + 4), p["r"])
            img.putpixel((px + 5, py + 5), p["o"])
    return img


def bloc_brut_texture(couleurs, graine: int) -> Image.Image:
    """Bloc de métal brut : amas serré de pépites de toutes tailles."""
    p = palette_metal(couleurs)
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16), p["o"])
    for y in range(16):
        for x in range(16):
            if r.random() < 0.3:
                img.putpixel((x, y), p["n"])
    for _ in range(14):
        cx, cy = r.randrange(16), r.randrange(16)
        forme = r.choice(PEPITES)
        for dx, dy, ton in forme:
            img.putpixel(((cx + dx) % 16, (cy + dy) % 16), p[ton])
    return img


# ---------------------------------------------------------------------------------------------- cristaux

# Éclats de cristal dans la roche : (dx, dy, ton), allongés en diagonale
ECLATS = [
    [(1, 0, "r"), (0, 1, "c"), (1, 1, "b"), (0, 2, "b"), (1, 2, "o")],
    [(0, 0, "r"), (1, 0, "c"), (1, 1, "b"), (2, 1, "c"), (1, 2, "o")],
    [(0, 0, "c"), (0, 1, "r"), (1, 1, "b"), (1, 2, "o")],
]


def ajouter_cristaux(img: Image.Image, couleurs, graine: int, nombre: int = 5) -> Image.Image:
    """Incruste des éclats de cristal lumineux, avec un halo clair autour (le cristal éclaire la roche)."""
    r = random.Random(graine)
    p = palette_metal(couleurs)
    for (cx, cy) in POSITIONS_PEPITES[:nombre]:
        cx += r.randint(-1, 1)
        cy += r.randint(-1, 1)
        forme = r.choice(ECLATS)
        occupes = {((cx + dx) % 16, (cy + dy) % 16) for dx, dy, _ in forme}
        for dx, dy, _ in forme:
            for vx, vy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = ((cx + dx + vx) % 16, (cy + dy + vy) % 16)
                if q not in occupes:
                    a = img.getpixel(q)
                    img.putpixel(q, tuple((a[i] * 3 + p["b"][i]) // 4 for i in range(3)) + (255,))
        for dx, dy, ton in forme:
            img.putpixel(((cx + dx) % 16, (cy + dy) % 16), p[ton])
    return img


def bloc_cristal(couleurs, graine: int) -> Image.Image:
    """Bloc de cristal : facettes en losanges, arêtes claires, reflets."""
    p = palette_metal(couleurs)
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16), p["b"])
    for y in range(16):
        for x in range(16):
            u, v = (x + y) % 8, (x - y) % 8
            if u == 0 or v == 0:
                c = p["c"]
            elif u == 7 or v == 7:
                c = p["o"]
            else:
                c = p["b"] if r.random() > 0.12 else p["c"]
            img.putpixel((x, y), c)
    for x, y in [(3, 4), (11, 4), (7, 11), (12, 13), (2, 12)]:
        img.putpixel((x, y), p["r"])
    return img


# ---------------------------------------------------------------------------------------------- blocs de biomes

def pierre_de_givre(graine: int) -> Image.Image:
    """Pierre bleutée couverte de givre : la pierre d'Eldoria, gelée en surface."""
    tons = [(0x6A, 0x7A, 0x8C), (0x7C, 0x8C, 0x9E), (0x90, 0xA0, 0xB2), (0xA6, 0xB6, 0xC6), (0xC4, 0xD4, 0xE2)]
    b = bruit_lisse(graine)
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            v = min(0.999, b[y][x] * 0.85 + r.random() * 0.15)
            img.putpixel((x, y), rgba(quantifier(v, tons)))
    for _ in range(10):  # cristaux de givre
        img.putpixel((r.randrange(16), r.randrange(16)), (0xEE, 0xF6, 0xFF, 255))
    return img


def mycelium_luminescent(graine: int) -> Image.Image:
    """Mousse violet sombre parsemée de spores qui luisent en cyan."""
    tons = [(0x24, 0x18, 0x3A), (0x30, 0x20, 0x4C), (0x3E, 0x2A, 0x5E), (0x4C, 0x34, 0x70)]
    b = bruit_lisse(graine, passes=1)
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), rgba(quantifier(min(0.999, b[y][x]), tons)))
    for _ in range(9):
        x, y = r.randrange(16), r.randrange(16)
        img.putpixel((x, y), (0x7E, 0xF6, 0xE6, 255))
        img.putpixel(((x + 1) % 16, y), (0x3E, 0x9E, 0xA6, 255))
    return img


def roche_calcinee(graine: int) -> Image.Image:
    """Roche noire et craquelée, avec des fissures de braise."""
    tons = [(0x1A, 0x16, 0x16), (0x24, 0x1E, 0x1C), (0x2E, 0x26, 0x22), (0x3A, 0x30, 0x2A)]
    b = bruit_lisse(graine)
    r = random.Random(graine)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), rgba(quantifier(min(0.999, b[y][x] * 0.9 + r.random() * 0.1), tons)))
    for _ in range(3):  # fissures rougeoyantes
        x, y = r.randrange(16), r.randrange(16)
        for i in range(r.randint(3, 6)):
            img.putpixel((x % 16, y % 16), (0xC8, 0x48, 0x14, 255) if i % 2 else (0x8A, 0x26, 0x0E, 255))
            x += r.choice([1, 1, 0, -1])
            y += r.choice([1, 0])
    return img
