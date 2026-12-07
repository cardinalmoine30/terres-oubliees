"""Textures de blocs en pixel art 128×128, raccordables, pour Les Terres Oubliées.

Chaque bloc est une carte de hauteurs + une matière par pixel (palette à décalage de teinte) + un ton de base.
L'éclairage (lumière en haut à gauche, creux plus sombres, reflets) déplace chaque pixel le long de la palette
de sa matière : le résultat garde des couleurs exactes et des pixels nets, comme du pixel art dessiné.
"""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from moteur import DEMI, LUMIERE, bruit_periodique, hexa, lisser, normales, voronoi_periodique
from objets import CRISTAUX, METAUX, MINERAIS_BRUTS

N = 128

PIERRE = ["#16171f", "#24252f", "#33353f", "#45474f", "#585a62", "#6d6f76", "#83858b", "#9b9da2"]
ABIMES = ["#0b0b12", "#14141e", "#1d1d2a", "#272736", "#323244", "#3e3e52", "#4c4c62"]
GIVRE = ["#1a2638", "#2a3c56", "#3e5676", "#587496", "#7896b4", "#9cb8d0", "#c4dcec", "#eef8ff"]
MYCELIUM = ["#0e0818", "#180e28", "#24143a", "#311c4e", "#402664", "#52327c"]
SPORES = ["#1e5a66", "#2e8c96", "#4cc4c4", "#8af2e2", "#d8fff4"]
CALCINE = ["#08070a", "#110f12", "#1a1619", "#241e20", "#2f2729", "#3b3133"]
BRAISE = ["#4a0c06", "#86180a", "#c2340e", "#f0621a", "#ffa236", "#ffdc78"]
BRIQUE = ["#1e0c0a", "#3a1410", "#581e16", "#76291c", "#933a24", "#ad4e30", "#c4683e"]
MORTIER = ["#2a2622", "#3e3832", "#544c44", "#6a6156", "#7e7468"]
PIERRE_TAILLEE = ["#1a1b22", "#2a2b33", "#3b3c45", "#4e4f58", "#62636b", "#77787f", "#8d8e94", "#a6a7ac"]
NUIT_FORGE = ["#050304", "#120806", "#22100a"]


class BlocPixel:
    def __init__(self, n=N):
        self.n = n
        self.h = np.zeros((n, n))
        self.ton = np.full((n, n), 0.5)         # position dans la palette avant éclairage
        self.mat = np.zeros((n, n), int)
        self.palettes = []
        self.metal = np.zeros((n, n))
        self.spec = np.zeros((n, n))
        self.lumineux = np.zeros((n, n), bool)  # pixels émissifs : pas d'ombre

    def palette(self, couleurs):
        if couleurs not in self.palettes:
            self.palettes.append(couleurs)
        return self.palettes.index(couleurs)

    def poser(self, masque, couleurs, ton, h=None, metal=0.0, spec=0.0, lumineux=False):
        i = self.palette(couleurs)
        self.mat[masque] = i
        self.ton[masque] = (ton[masque] if isinstance(ton, np.ndarray) else ton)
        if h is not None:
            self.h[masque] = h[masque] if isinstance(h, np.ndarray) else h
        self.metal[masque] = metal
        self.spec[masque] = spec
        self.lumineux[masque] = lumineux

    def image(self, relief=1.0, contraste=0.9):
        n = normales(self.h * relief, periodique=True)
        diff = np.clip(np.einsum("ijk,k->ij", n, LUMIERE), 0, 1)
        ry = -n[..., 1] * 2 * n[..., 2]
        env = lisser(0.5 + 0.9 * ry)
        lum = 0.55 + 0.6 * diff
        lum = lum * (1 - self.metal) + (0.35 + 0.35 * diff + 0.55 * env) * self.metal
        creux = np.clip((ndimage.uniform_filter(self.h, 7, mode="wrap") - self.h) * 0.06, 0, 0.4)
        spec = np.clip(np.einsum("ijk,k->ij", n, DEMI), 0, 1) ** 30 * self.spec
        t = self.ton + (lum - creux - 0.85) * contraste + spec
        t = np.where(self.lumineux, self.ton, t)
        sortie = np.zeros((self.n, self.n, 3))
        for i, pal in enumerate(self.palettes):
            sel = self.mat == i
            cols = np.array([hexa(c) for c in pal])
            idx = np.clip(np.round(np.clip(t[sel], 0, 1) * (len(pal) - 1)), 0, len(pal) - 1).astype(int)
            sortie[sel] = cols[idx]
        return Image.fromarray((sortie * 255).astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------------------------------------- outils

def grille():
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    return xx, yy


def disque_periodique(cx, cy, r, rx=None):
    """Masque d'un disque (ou ellipse) qui se raccorde sur les bords."""
    xx, yy = grille()
    dx = np.abs(xx - cx)
    dx = np.minimum(dx, N - dx)
    dy = np.abs(yy - cy)
    dy = np.minimum(dy, N - dy)
    return (dx / (rx or r)) ** 2 + (dy / r) ** 2 <= 1.0


def poly_periodique(pts):
    """Polygone dessiné 9 fois (décalé de ±N) pour se raccorder."""
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            d.polygon([(x + ox, y + oy) for x, y in pts], fill=255)
    return np.array(im) > 127


def roche(b, palette, graine, cellules=14, aniso=(1.0, 1.0), fissures=True):
    """Roche naturelle : grandes facettes de Voronoï, bruit fractal, fissures sombres entre les facettes."""
    _, bord = voronoi_periodique(N, cellules, graine)
    bn = bruit_periodique(N, 1.7, graine, aniso)
    fin = bruit_periodique(N, 1.0, graine + 1, aniso)
    h = np.minimum(bord, 4) * 0.8 + bn * 10 + fin * 2
    ton = 0.35 + bn * 0.35 + fin * 0.15
    if fissures:
        ton = np.where(bord < 0.7, ton - 0.14, ton)
    b.poser(np.ones((N, N), bool), palette, ton, h)


def gisement(b, couleurs, graine, nombre=6, taille=1.0, metal=True):
    """Pépites de métal en relief, regroupées en petits amas (raccordables)."""
    rng = np.random.default_rng(graine)
    for k in range(nombre):
        cx, cy = rng.random() * N, rng.random() * N
        for j in range(rng.integers(3, 6)):
            x = cx + rng.normal() * 5 * taille
            y = cy + rng.normal() * 5 * taille
            r = (3.0 + rng.random() * 4.0) * taille
            m = disque_periodique(x % N, y % N, r)
            xx, yy = grille()
            dx = np.minimum(np.abs(xx - x % N), N - np.abs(xx - x % N))
            dy = np.minimum(np.abs(yy - y % N), N - np.abs(yy - y % N))
            dome = np.sqrt(np.clip(1 - (dx ** 2 + dy ** 2) / r ** 2, 0, 1)) * r * 1.4 + 8
            b.poser(m, couleurs, 0.55, dome, metal=0.8 if metal else 0.0, spec=0.6 if metal else 0.2)


def eclats_cristal(b, couleurs, graine, nombre=6, taille=1.0):
    """Éclats de cristal : deux facettes (claire / sombre), halo de lumière dans la roche autour."""
    rng = np.random.default_rng(graine)
    halo = np.zeros((N, N))
    for k in range(nombre):
        cx, cy = rng.random() * N, rng.random() * N
        for j in range(rng.integers(2, 4)):
            a = rng.uniform(-math.pi, 0)
            L = (10 + rng.random() * 10) * taille
            W = (3 + rng.random() * 2.5) * taille
            d = (math.cos(a), math.sin(a))
            nrm = (-d[1], d[0])
            x0, y0 = cx + rng.normal() * 3, cy + rng.normal() * 3
            p = lambda s, t: (x0 + d[0] * s + nrm[0] * t, y0 + d[1] * s + nrm[1] * t)
            gauche = poly_periodique([p(0, -W), p(L * 0.75, -W), p(L, 0), p(0, 0)])
            droite = poly_periodique([p(0, 0), p(L, 0), p(L * 0.75, W), p(0, W)])
            b.poser(gauche, couleurs, 0.78, 10, spec=0.8)
            b.poser(droite, couleurs, 0.42, 10, spec=0.4)
            halo = np.maximum(halo, ndimage.gaussian_filter((gauche | droite).astype(float), 3, mode="wrap"))
    return halo


# ---------------------------------------------------------------------------------------------- blocs

def pierre(graine=1):
    b = BlocPixel()
    roche(b, PIERRE, graine, cellules=7)
    return b


def abimes(graine=2):
    b = BlocPixel()
    roche(b, ABIMES, graine, cellules=10, aniso=(0.35, 1.6))
    return b


def minerai_metal(metal, profond, graine):
    b = abimes(graine) if profond else pierre(graine)
    gisement(b, MINERAIS_BRUTS.get(metal, METAUX.get(metal)), graine + 7)
    return b.image()


def minerai_cristal(nom, profond, graine):
    b = abimes(graine) if profond else pierre(graine)
    if nom == "soufre":
        gisement(b, CRISTAUX["soufre"], graine + 7, nombre=7, taille=1.2, metal=False)
    else:
        halo = eclats_cristal(b, CRISTAUX[nom], graine + 7)
        roc = b.mat == 0
        b.ton = np.where(roc, b.ton + halo * 0.6, b.ton)  # la roche s'éclaire autour des cristaux
    return b.image()


def bloc_metal(metal, graine=3):
    """Bloc de métal : 4 plaques biseautées, liseré gravé, rivets aux angles, métal brossé, poinçon central."""
    b = BlocPixel()
    xx, yy = grille()
    lx, ly = xx % 64, yy % 64
    bord = np.minimum(np.minimum(lx, 63 - lx), np.minimum(ly, 63 - ly))
    h = np.minimum(bord, 5) * 2.0
    grave = (bord >= 8) & (bord < 9.5)
    h = np.where(grave, h - 3, h)
    brosse = bruit_periodique(N, 1.2, graine, (0.12, 2.5))
    h = h + brosse * 1.5
    ton = 0.45 + brosse * 0.18
    b.poser(np.ones((N, N), bool), METAUX[metal], ton, h, metal=1.0, spec=0.5)
    for cx in (6, 58, 70, 122):
        for cy in (6, 58, 70, 122):
            m = disque_periodique(cx, cy, 3.2)
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            b.poser(m, METAUX[metal], 0.6, 12 + np.sqrt(np.clip(10.24 - d2, 0, None)) * 2, metal=1.0, spec=0.8)
    for cx, cy in ((32, 32), (96, 96)):
        losange = (np.abs(xx - cx) + np.abs(yy - cy)) <= 9
        b.poser(losange, METAUX[metal], 0.6, 10 - (np.abs(xx - cx) + np.abs(yy - cy)) * 0.5, metal=1.0, spec=0.7)
    return b.image()


def bloc_brut(metal, graine=4):
    b = BlocPixel()
    roche(b, NUIT_FORGE + MINERAIS_BRUTS.get(metal, METAUX.get(metal))[:3], graine, cellules=20)
    gisement(b, MINERAIS_BRUTS.get(metal, METAUX.get(metal)), graine + 3, nombre=16, taille=1.3)
    return b.image()


def bloc_cristal(nom, graine=5):
    """Bloc de cristal : facettes planes (Voronoï) d'orientations variées, arêtes claires, étincelles."""
    b = BlocPixel()
    idx, bord = voronoi_periodique(N, 22, graine)
    rng = np.random.default_rng(graine)
    pentes = rng.normal(size=(22, 2)) * 0.6
    xx, yy = grille()
    h = pentes[idx, 0] * xx + pentes[idx, 1] * yy
    h = h - ndimage.uniform_filter(h, 1)
    ton = 0.45 + rng.random(22)[idx] * 0.3 + np.where(bord < 1.2, 0.25, 0.0)
    b.poser(np.ones((N, N), bool), CRISTAUX[nom], ton, h * 0.6 + np.minimum(bord, 4) * 1.5, spec=0.8)
    return b.image(relief=0.8)


def pierre_de_givre(graine=6):
    b = BlocPixel()
    roche(b, GIVRE, graine, cellules=12)
    givre = bruit_periodique(N, 1.3, graine + 9) > 0.62
    b.ton = np.where(givre, b.ton + 0.3, b.ton)
    return b.image()


def mycelium_luminescent(graine=7):
    b = BlocPixel()
    fibres = bruit_periodique(N, 1.1, graine, (1.0, 1.0))
    b.poser(np.ones((N, N), bool), MYCELIUM, 0.3 + fibres * 0.6, fibres * 8)
    rng = np.random.default_rng(graine)
    for _ in range(26):
        x, y, r = rng.random() * N, rng.random() * N, 1.2 + rng.random() * 1.8
        halo = disque_periodique(x, y, r + 2.2)
        coeur = disque_periodique(x, y, r)
        b.poser(halo & ~coeur, SPORES, 0.25, None, lumineux=True)
        b.poser(coeur, SPORES, 0.95, None, lumineux=True)
    return b.image()


def roche_calcinee(graine=8):
    b = BlocPixel()
    roche(b, CALCINE, graine, cellules=11, fissures=False)
    _, bord = voronoi_periodique(N, 11, graine)
    faille = bord < 1.4
    b.poser(faille, BRAISE, 0.55 + 0.4 * (1.4 - bord) / 1.4, -2, lumineux=True)
    lueur = (bord >= 1.4) & (bord < 3.0)
    b.ton = np.where(lueur & (b.mat == 0), b.ton + 0.35, b.ton)
    return b.image()


def briques(graine=9, palette=BRIQUE):
    """Briques réfractaires : rangées décalées, biseaux, couleur variable par brique, suie."""
    b = BlocPixel()
    xx, yy = grille()
    rangee = (yy // 16).astype(int)
    decal = np.where(rangee % 2 == 1, 16, 0)
    bx = (xx + decal) % 32
    by = yy % 16
    bord = np.minimum(np.minimum(bx, 31 - bx), np.minimum(by, 15 - by))
    joint = bord < 1.5
    rng = np.random.default_rng(graine)
    var = rng.random((N // 16 + 1, N // 32 + 2))[rangee, ((xx + decal) // 32).astype(int) % (N // 32 + 2)]
    grain = bruit_periodique(N, 1.0, graine)
    b.poser(~joint, palette, 0.35 + var * 0.3 + grain * 0.2, np.minimum(bord, 3) * 2 + grain * 2)
    b.poser(joint, MORTIER, 0.4 + grain * 0.3, 0)
    return b


def fonderie(face):
    if face == "cote":
        return briques().image()
    xx, yy = grille()
    if face == "dessus":
        b = BlocPixel()
        roche(b, PIERRE_TAILLEE, 31, cellules=8)
        d = np.sqrt((xx - 63.5) ** 2 + (yy - 63.5) ** 2)
        bordure = (d < 46) & (d >= 34)
        b.poser(bordure, PIERRE_TAILLEE, 0.55, 12 - np.abs(d - 40) * 0.6)
        creuset = d < 34
        b.poser(creuset, BRAISE, 0.35 + 0.6 * lisser(1 - d / 34), None, lumineux=True)
        return b.image()
    b = briques(graine=10)
    gueule = ((np.abs(xx - 63.5) < 30) & (yy > 52) & (yy < 116)) | (((xx - 63.5) ** 2 + (yy - 52) ** 2) < 30 ** 2)
    gueule &= yy < 116
    arche = ndimage.binary_dilation(gueule, iterations=5) & ~gueule & (yy < 118)
    b.poser(arche, PIERRE_TAILLEE, 0.6, 8)
    feu = face == "face_allumee"
    if feu:
        flamme = bruit_periodique(N, 1.4, 42)
        intensite = lisser((yy - 52) / 64) * 0.7 + flamme * 0.5
        b.poser(gueule, BRAISE, np.clip(intensite, 0, 1), -6, lumineux=True)
        braises = gueule & (yy > 100)
        b.poser(braises, BRAISE, 0.7 + flamme * 0.3, -6, lumineux=True)
    else:
        b.poser(gueule, NUIT_FORGE, 0.3 + lisser((yy - 52) / 64) * 0.5, -6)
    seuil = (yy >= 116) & (yy < 124) & (np.abs(xx - 63.5) < 40)
    b.poser(seuil, PIERRE_TAILLEE, 0.55, 6)
    return b.image()


def pierre_de_fondation(face):
    """Pierre de fondation : blocs taillés à joints fins ; dessus gravé d'un écu à la tour, incrusté d'or."""
    b = BlocPixel()
    xx, yy = grille()
    roche(b, PIERRE_TAILLEE, 51, cellules=6)
    bord = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 127 - yy))
    cadre = (bord >= 5) & (bord < 9)
    b.h = np.where(bord < 5, b.h + (5 - bord) * 0.0 + 8, b.h)
    b.ton = np.where(cadre, b.ton - 0.2, b.ton)
    if face == "dessus":
        ecu = ((np.abs(xx - 63.5) < 30) & (yy > 26) & (yy < 70)) | \
              (((xx - 63.5) ** 2) / 30 ** 2 + ((yy - 70) ** 2) / 34 ** 2 <= 1) & (yy >= 70)
        contour = ndimage.binary_dilation(ecu, iterations=3) & ~ecu
        b.poser(contour, METAUX["or"], 0.6, 6, metal=1.0, spec=0.7)
        b.poser(ecu, ["#0e1a3a", "#16285a", "#20387a", "#2c4c9a", "#3e62b8"], 0.5, 2)
        tour = ((np.abs(xx - 63.5) < 9) & (yy > 44) & (yy < 86)) | ((np.abs(xx - 63.5) < 13) & (yy > 38) & (yy < 48) &
                                                                    ((xx.astype(int) // 5) % 2 == 0))
        b.poser(tour, METAUX["or"], 0.55, 8, metal=1.0, spec=0.7)
    else:
        plaque = (np.abs(xx - 63.5) < 34) & (np.abs(yy - 63.5) < 20)
        b.poser(plaque, PIERRE_TAILLEE, 0.45, 4)
        ligne = (np.abs(xx - 63.5) < 24) & (np.abs(yy - 63.5) < 3)
        b.poser(ligne, METAUX["or"], 0.6, 6, metal=1.0, spec=0.7)
    return b.image()


def catalogue():
    """Identifiant de texture de bloc → (fonction, arguments)."""
    c = {}
    graines = {"etain": 11, "argent": 12, "fer_gele": 13, "nocturnite": 14, "fer_volcanique": 15}
    for m, g in graines.items():
        c[f"minerai_{m}"] = (minerai_metal, m, False, g)
        c[f"minerai_{m}_profond"] = (minerai_metal, m, True, g)
        c[f"bloc_{m}_brut"] = (bloc_brut, m, g)
    for m in ("etain", "argent", "bronze", "acier", "fer_gele", "nocturnite", "fer_volcanique"):
        c[f"bloc_{m}"] = (bloc_metal, m)
    for nom, g in (("givre", 21), ("ether", 22), ("soufre", 23)):
        c[f"minerai_{nom}"] = (minerai_cristal, nom, False, g)
        c[f"minerai_{nom}_profond"] = (minerai_cristal, nom, True, g)
        c[f"bloc_{nom}"] = (bloc_cristal, nom, g)
    c["pierre_de_givre"] = (pierre_de_givre,)
    c["mycelium_luminescent"] = (mycelium_luminescent,)
    c["roche_calcinee"] = (roche_calcinee,)
    for f in ("cote", "dessus", "face", "face_allumee"):
        c[f"fonderie_{f}"] = (fonderie, f)
    c["pierre_de_fondation"] = (pierre_de_fondation, "cote")
    c["pierre_de_fondation_dessus"] = (pierre_de_fondation, "dessus")
    return c
