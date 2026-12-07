"""Dessins HD (256×256) des objets des Terres Oubliées : chaque objet est une composition de pièces (voir moteur.py)."""
import math

import numpy as np
from scipy import ndimage

from moteur import Icone, bruit

TAILLE = 128


def Icone_():  # noqa: N802
    return Icone(taille=TAILLE, ss=4)


# ---------------------------------------------------------------------------------------------- palettes

METAUX = {  # palettes à décalage de teinte : ombres froides, lumières chaudes
    "etain": ["#1c1f2c", "#353b4d", "#565f73", "#7d8799", "#a8b1c0", "#d3dae3", "#f6f8fb"],
    "argent": ["#2a2840", "#4d4f6c", "#7b7f9c", "#a9aec6", "#d2d6e6", "#eef0f8", "#ffffff"],
    "bronze": ["#2a1410", "#55261a", "#8a4524", "#b8692f", "#d99445", "#f2c06a", "#fff0b0"],
    "acier": ["#141624", "#262b40", "#3f4860", "#62708a", "#8e9cb4", "#c3cfe0", "#f2f6ff"],
    "fer_gele": ["#101c3a", "#1f3866", "#2f5e96", "#4b8cc4", "#7cbce6", "#b8e2fa", "#effaff"],
    "nocturnite": ["#08051a", "#170e30", "#2a1a54", "#432c80", "#6646b0", "#9a7ee0", "#d8ccff"],
    "fer_volcanique": ["#160404", "#360a0a", "#601612", "#962818", "#cc4a1e", "#f08232", "#ffd070"],
    "or": ["#3a1a0c", "#6e3412", "#a85e18", "#d99222", "#f2c03c", "#fde67a", "#fffbd0"],
    "fer": ["#1e1e26", "#3c3e48", "#62656e", "#8e9098", "#b8bac0", "#dfe0e4", "#ffffff"],
    "cuivre": ["#2a0e0c", "#5a1e16", "#8e3820", "#c05a30", "#e08a4c", "#f6be82", "#fff0c8"],
}
MINERAIS_BRUTS = {
    "etain": ["#140a0c", "#2e1810", "#4c2a18", "#704022", "#9a5e30", "#c88a4a", "#ecbc7a"],  # cassitérite
    "argent": METAUX["argent"], "fer_gele": METAUX["fer_gele"], "nocturnite": METAUX["nocturnite"],
    "fer_volcanique": METAUX["fer_volcanique"],
}
CRISTAUX = {
    "givre": ["#0c1e4a", "#173c80", "#2468b4", "#3c98dc", "#78c8f2", "#c0eeff", "#ffffff"],
    "ether": ["#140630", "#2a0c62", "#4a1aa0", "#7438d4", "#a46cf0", "#d4b4ff", "#ffffff"],
    "soufre": ["#2e2006", "#5a420a", "#8e7212", "#c4a81e", "#e6d23c", "#f8ee86", "#fffbd8"],
}
BOIS = ["#1c0e0a", "#3a1e12", "#5c3218", "#7e4a22", "#a06630", "#c48a48"]
CUIR = ["#140a0c", "#2c1612", "#48261a", "#663a24", "#865234"]
PIERRE_NOIRE = ["#08070c", "#151320", "#242233", "#363447"]

M_METAL = {"metal": True, "brillance": 46, "speculaire": 0.6}
M_OR = {"metal": True, "brillance": 36, "speculaire": 0.7, "couleur_spec": "#fff2c0"}
M_BOIS = {"brillance": 8, "speculaire": 0.06, "ambiant": 0.28, "diffus": 0.85}
M_CUIR = {"brillance": 16, "speculaire": 0.14, "ambiant": 0.3, "diffus": 0.8}
M_CRISTAL = {"brillance": 70, "speculaire": 0.95, "ambiant": 0.42, "diffus": 0.62}
M_CRISTAL_FACE = {"brillance": 90, "speculaire": 0.45, "ambiant": 0.36, "diffus": 0.62}
M_MAT = {"brillance": 6, "speculaire": 0.05, "ambiant": 0.3, "diffus": 0.7}


# ---------------------------------------------------------------------------------------------- outils de dessin

def axe(o, d, s, t=0.0):
    """Point à l'abscisse s le long de l'axe (origine o, direction d) et décalé de t perpendiculairement."""
    n = (-d[1], d[0])
    return (o[0] + d[0] * s + n[0] * t, o[1] + d[1] * s + n[1] * t)


def grain_long(ic, o, d, force=1.2, frequence=90.0, graine=0):
    """Veines (bois, cuir) parallèles à l'axe d : hauteur à ajouter à une pièce."""
    yy, xx = np.mgrid[0:ic.T, 0:ic.T].astype(float) / ic.T
    perp = (xx - o[0]) * (-d[1]) + (yy - o[1]) * d[0]
    le_long = (xx - o[0]) * d[0] + (yy - o[1]) * d[1]
    b = bruit(ic.T, ic.T / 10, graine)
    return np.sin(perp * frequence + b * 5 + le_long * 4) * force * ic.ss


def bandes(ic, o, d, pas=0.035, force=2.0):
    """Lanières de cuir enroulées (perpendiculaires à l'axe d)."""
    yy, xx = np.mgrid[0:ic.T, 0:ic.T].astype(float) / ic.T
    le_long = (xx - o[0]) * d[0] + (yy - o[1]) * d[1]
    perp = (xx - o[0]) * (-d[1]) + (yy - o[1]) * d[0]
    phase = (le_long + perp * 0.35) / pas
    return -np.abs(np.sin(phase * math.pi)) ** 0.5 * force * ic.ss


def manche(ic, o, d, s0, s1, largeur, graine=0):
    """Manche en bois arrondi entre les abscisses s0 et s1."""
    m = ic.trait([axe(o, d, s0), axe(o, d, s1)], largeur)
    ic.piece(m, BOIS, M_BOIS, profil="bombe", grain=grain_long(ic, o, d, graine=graine))


def ligature(ic, o, d, s0, s1, largeur):
    m = ic.trait([axe(o, d, s0), axe(o, d, s1)], largeur)
    ic.piece(m, CUIR, M_CUIR, profil="bombe", grain=bandes(ic, o, d))


def rivet(ic, x, y, r, metal="acier"):
    ic.piece(ic.ellipse(x, y, r, r), METAUX[metal], M_METAL, profil="bombe", liseré=False)


DIAG = (math.sqrt(0.5), -math.sqrt(0.5))  # du bas-gauche vers le haut-droite


# ---------------------------------------------------------------------------------------------- matériaux

def lingot(metal):
    ic = Icone_()
    c = METAUX[metal]
    dessus = [(0.27, 0.34), (0.66, 0.24), (0.83, 0.37), (0.44, 0.48)]
    avant = [(0.44, 0.48), (0.83, 0.37), (0.90, 0.58), (0.40, 0.73)]
    gauche = [(0.27, 0.34), (0.44, 0.48), (0.40, 0.73), (0.11, 0.56)]
    ic.piece(ic.poly(gauche), c, M_METAL, rayon=0.012, inclinaison=(-0.9, 0.15))
    ic.piece(ic.poly(avant), c, M_METAL, rayon=0.012, inclinaison=(0.1, 0.75), contact=False)
    ic.piece(ic.poly(dessus), c, M_METAL, rayon=0.014, inclinaison=(-0.02, -0.08), contact=False)
    # poinçon de la fonderie, frappé en creux
    tour = [(0.50, 0.31), (0.58, 0.29), (0.61, 0.33), (0.60, 0.39), (0.52, 0.41), (0.49, 0.37)]
    ic.piece(ic.poly(tour), c[1:5], M_METAL, rayon=0.008, inclinaison=(0.25, 0.3), contact=False)
    ic.eclats([(0.36, 0.33)], taille=0.03)
    return ic.pixel()


def brut(metal, graine=1):
    """Minerai brut : amas de pépites bosselées dans une gangue sombre."""
    ic = Icone_()
    c = MINERAIS_BRUTS[metal]
    rng = np.random.default_rng(graine)
    gangue = np.zeros((ic.T, ic.T), bool)
    for (x, y, r) in [(0.42, 0.55, 0.22), (0.62, 0.45, 0.18), (0.55, 0.68, 0.16), (0.32, 0.40, 0.13)]:
        gangue |= ic.ellipse(x, y, r, r * 0.85)
    grain = bruit(ic.T, ic.T / 14, graine) * 10 * ic.ss
    ic.piece(gangue, c[:5], M_MAT, profil="bombe", grain=grain)
    for i in range(9):
        x, y = 0.25 + rng.random() * 0.5, 0.3 + rng.random() * 0.45
        r = 0.035 + rng.random() * 0.045
        m = ic.ellipse(x, y, r, r * (0.7 + rng.random() * 0.3)) & gangue
        ic.piece(m, c, M_METAL, profil="bombe")
    return ic.pixel()


def cristaux(nom, graine=2):
    """Grappe de cristaux hexagonaux : facettes éclairées différemment, lueur intérieure, étincelles."""
    ic = Icone_()
    c = CRISTAUX[nom]
    rng = np.random.default_rng(graine)
    base = ic.ellipse(0.5, 0.80, 0.30, 0.09)
    ic.piece(base, PIERRE_NOIRE + ["#46424c"], M_MAT, profil="bombe")
    tous = np.zeros((ic.T, ic.T), bool)
    for (bx, by, ang, L, W) in [(0.50, 0.80, -88, 0.62, 0.17), (0.36, 0.80, -120, 0.42, 0.13),
                                 (0.64, 0.80, -60, 0.46, 0.14), (0.27, 0.82, -148, 0.22, 0.10),
                                 (0.74, 0.81, -32, 0.24, 0.10)]:
        a = math.radians(ang)
        d = (math.cos(a), math.sin(a))
        o = (bx, by)
        epaule = L * 0.78
        g = [axe(o, d, 0, -W / 2), axe(o, d, epaule, -W / 2), axe(o, d, L, 0), axe(o, d, 0, 0)]
        dr = [axe(o, d, 0, 0), axe(o, d, L, 0), axe(o, d, epaule, W / 2), axe(o, d, 0, W / 2)]
        mg, md = ic.poly(g), ic.poly(dr)
        ic.piece(mg, c[:5], M_CRISTAL_FACE, rayon=0.006, inclinaison=(-0.12, -0.05))
        ic.piece(md, c[:4], M_CRISTAL_FACE, rayon=0.006, inclinaison=(0.55, 0.2), contact=False)
        tous |= mg | md
    ic.lueur(tous, c[3], rayon=0.04, force=0.35)
    ic.eclats([(0.47, 0.30), (0.33, 0.50), (0.68, 0.46)], taille=0.035)
    return ic.pixel()


# ---------------------------------------------------------------------------------------------- outils

def pioche(metal):
    ic = Icone_()
    o, d = (0.16, 0.88), DIAG
    manche(ic, o, d, 0.0, 0.80, 0.075)
    ligature(ic, o, d, 0.52, 0.66, 0.092)
    # tête en croissant, perpendiculaire au manche
    centre = axe(o, d, 0.72)
    u = (math.sqrt(0.5), math.sqrt(0.5))
    nrm = (u[1], -u[0])
    haut, bas = [], []
    for i in range(41):
        t = -1 + i / 20
        p = (centre[0] + u[0] * t * 0.40, centre[1] + u[1] * t * 0.40)
        bombe = 0.10 * (1 - t * t)
        w = 0.13 * (1 - 0.82 * t * t) + 0.004
        haut.append((p[0] + nrm[0] * (bombe + w / 2), p[1] + nrm[1] * (bombe + w / 2)))
        bas.append((p[0] + nrm[0] * (bombe - w / 2), p[1] + nrm[1] * (bombe - w / 2)))
    tete = ic.poly(haut + bas[::-1])
    ic.piece(tete, METAUX[metal], M_METAL, rayon=0.03)
    # douille et rivet
    dou = ic.ellipse(centre[0] + nrm[0] * 0.09, centre[1] + nrm[1] * 0.09, 0.055, 0.055)
    ic.piece(dou, METAUX[metal][:5], M_METAL, profil="bombe")
    rivet(ic, centre[0] + nrm[0] * 0.09, centre[1] + nrm[1] * 0.09, 0.02, "or")
    return ic.pixel()


# ---------------------------------------------------------------------------------------------- armes

def epee(metal, longueur=1.0, largeur=0.085, garde="or"):
    ic = Icone_()
    o, d = (0.12, 0.88), (0.71 * longueur, -0.71 * longueur)
    dn = (math.sqrt(0.5), -math.sqrt(0.5))
    L = math.hypot(*d)
    # pommeau, fusée en cuir, garde
    ic.piece(ic.ellipse(*axe(o, dn, 0.02), 0.045, 0.045), METAUX[garde], M_OR, profil="bombe")
    ligature(ic, o, dn, 0.05, 0.19, 0.055)
    gc = axe(o, dn, 0.225)
    garde_m = ic.trait([axe(gc, dn, 0, -0.17), axe(gc, dn, 0, 0.17)], 0.05)
    ic.piece(garde_m, METAUX[garde], M_OR, profil="bombe")
    ic.piece(ic.ellipse(gc[0], gc[1], 0.04, 0.04), METAUX[garde], M_OR, profil="bombe")
    # lame : deux demi-lames (une claire, une sombre) pour l'arête centrale, et une gorge
    s0, s1 = 0.25, 0.25 + L * 0.98
    w = largeur
    gauche = [axe(o, dn, s0, -w / 2), axe(o, dn, s1 - 0.12, -w * 0.42), axe(o, dn, s1, 0), axe(o, dn, s0, 0)]
    droite = [axe(o, dn, s0, 0), axe(o, dn, s1, 0), axe(o, dn, s1 - 0.12, w * 0.42), axe(o, dn, s0, w / 2)]
    ic.piece(ic.poly(gauche), METAUX[metal], M_METAL, rayon=0.008, inclinaison=(-0.35, -0.35))
    ic.piece(ic.poly(droite), METAUX[metal], M_METAL, rayon=0.008, inclinaison=(0.35, 0.35), contact=False)
    gorge = ic.trait([axe(o, dn, s0 + 0.03), axe(o, dn, s0 + (s1 - s0) * 0.55)], w * 0.18)
    ic.piece(gorge, METAUX[metal][:4], M_METAL, profil="bombe", hauteur=0.4, contact=False)
    ic.eclats([axe(o, dn, s1 - 0.25, -0.01)], taille=0.03)
    return ic.pixel()


# ---------------------------------------------------------------------------------------------- armures

def casque(metal, trim="or"):
    """Heaume : coque bombée, fente de vision en croix, cimier et bandeau dorés, trous de respiration."""
    ic = Icone_()
    c = METAUX[metal]
    coque = ic.ellipse(0.5, 0.40, 0.29, 0.24) | ic.rect_arrondi(0.21, 0.40, 0.79, 0.84, 0.06)
    ic.piece(coque, c, M_METAL, profil="biseau", rayon=0.09)
    fente = ic.rect_arrondi(0.27, 0.44, 0.73, 0.50, 0.02) | ic.rect_arrondi(0.47, 0.44, 0.53, 0.66, 0.02)
    ic.piece(fente, PIERRE_NOIRE, M_MAT, profil="plat", rayon=0.004, contact=False)
    ic.piece(ic.rect_arrondi(0.47, 0.13, 0.53, 0.43, 0.03), METAUX[trim], M_OR, profil="bombe")
    ic.piece(ic.rect_arrondi(0.21, 0.37, 0.79, 0.425, 0.02), METAUX[trim], M_OR, profil="bombe")
    for (x, y) in [(0.62, 0.62), (0.68, 0.62), (0.62, 0.69), (0.68, 0.69), (0.32, 0.62), (0.38, 0.62), (0.32, 0.69), (0.38, 0.69)]:
        ic.piece(ic.ellipse(x, y, 0.012, 0.012), PIERRE_NOIRE, M_MAT, profil="plat", rayon=0.003, contact=False)
    for (x, y) in [(0.25, 0.78), (0.75, 0.78)]:
        rivet(ic, x, y, 0.02, trim)
    return ic.pixel()


def apercu(images, chemin, colonnes=6, fond=(36, 33, 40)):
    from PIL import Image
    n = len(images)
    lignes = (n + colonnes - 1) // colonnes
    out = Image.new("RGBA", (colonnes * 266, lignes * 266), fond + (255,))
    for i, im in enumerate(images):
        out.alpha_composite(im, ((i % colonnes) * 266 + 5, (i // colonnes) * 266 + 5))
    out.save(chemin)


# ---------------------------------------------------------------------------------------------- suite des outils

def _st(o, d, pts):
    """Polygone donné en coordonnées (s le long du manche, t perpendiculaire ; t < 0 = côté haut-gauche)."""
    return [axe(o, d, s_, t_) for s_, t_ in pts]


def hache(metal):
    ic = Icone_()
    o, d = (0.16, 0.88), DIAG
    manche(ic, o, d, 0.0, 0.84, 0.075)
    ligature(ic, o, d, 0.40, 0.52, 0.09)
    c = METAUX[metal]
    lame = _st(o, d, [(0.64, -0.02), (0.80, -0.02), (0.83, -0.09), (0.93, -0.19), (0.91, -0.30), (0.80, -0.35),
                      (0.66, -0.37), (0.61, -0.29), (0.63, -0.11)])
    ic.piece(ic.poly(lame), c, M_METAL, rayon=0.03)
    # fil de la lame, plus clair
    fil = ic.trait(_st(o, d, [(0.92, -0.21), (0.90, -0.30), (0.80, -0.345), (0.67, -0.36)]), 0.022)
    ic.piece(fil, c[3:], M_METAL, profil="bombe", contact=False, liseré=False)
    ic.piece(ic.poly(_st(o, d, [(0.67, 0.0), (0.79, 0.0), (0.78, 0.08), (0.68, 0.08)])), c, M_METAL, rayon=0.02)
    rivet(ic, *axe(o, d, 0.72, -0.01), 0.022, "or")
    return ic.pixel()


def pelle(metal):
    ic = Icone_()
    o, d = (0.14, 0.90), DIAG
    manche(ic, o, d, 0.0, 0.66, 0.072)
    ligature(ic, o, d, 0.06, 0.20, 0.085)
    c = METAUX[metal]
    gauche = _st(o, d, [(0.62, 0.0), (0.62, -0.07), (0.74, -0.14), (0.92, -0.13), (1.02, -0.06), (1.05, 0.0)])
    droite = _st(o, d, [(0.62, 0.0), (1.05, 0.0), (1.02, 0.06), (0.92, 0.13), (0.74, 0.14), (0.62, 0.07)])
    ic.piece(ic.poly(gauche), c, M_METAL, rayon=0.02, inclinaison=(-0.25, -0.25))
    ic.piece(ic.poly(droite), c, M_METAL, rayon=0.02, inclinaison=(0.25, 0.25), contact=False)
    ic.piece(ic.trait([axe(o, d, 0.58), axe(o, d, 0.68)], 0.10), c[:5], M_METAL, profil="bombe")
    rivet(ic, *axe(o, d, 0.63), 0.02, "or")
    return ic.pixel()


def houe(metal):
    ic = Icone_()
    o, d = (0.16, 0.88), DIAG
    manche(ic, o, d, 0.0, 0.86, 0.075)
    ligature(ic, o, d, 0.40, 0.52, 0.09)
    c = METAUX[metal]
    lame = _st(o, d, [(0.76, 0.03), (0.87, 0.03), (0.89, -0.08), (0.86, -0.31), (0.76, -0.33), (0.74, -0.20)])
    ic.piece(ic.poly(lame), c, M_METAL, rayon=0.025)
    fil = ic.trait(_st(o, d, [(0.87, -0.10), (0.85, -0.31), (0.77, -0.32)]), 0.02)
    ic.piece(fil, c[2:], M_METAL, profil="bombe", contact=False, liseré=False)
    rivet(ic, *axe(o, d, 0.83, 0.0), 0.022, "or")
    return ic.pixel()


# ---------------------------------------------------------------------------------------------- suite des armes

def epee_courte(metal):
    return epee(metal, longueur=0.66, largeur=0.095, garde="or")


def epee_longue(metal):
    return epee(metal, longueur=0.98, largeur=0.08, garde="or")


def masse(metal):
    ic = Icone_()
    o, d = (0.14, 0.90), DIAG
    manche(ic, o, d, 0.0, 0.70, 0.07)
    ligature(ic, o, d, 0.04, 0.24, 0.082)
    ic.piece(ic.trait([axe(o, d, 0.60), axe(o, d, 0.66)], 0.10), METAUX["or"], M_OR, profil="bombe")
    c = METAUX[metal]
    centre = axe(o, d, 0.80)
    # six ailettes autour de la tête (masse d'armes à ailettes)
    for k in range(6):
        a = math.radians(30 + k * 60)
        dx, dy = math.cos(a), math.sin(a)
        pointe = (centre[0] + dx * 0.19, centre[1] + dy * 0.19)
        cote1 = (centre[0] + dx * 0.05 - dy * 0.05, centre[1] + dy * 0.05 + dx * 0.05)
        cote2 = (centre[0] + dx * 0.05 + dy * 0.05, centre[1] + dy * 0.05 - dx * 0.05)
        ic.piece(ic.poly([cote1, pointe, cote2, centre]), c, M_METAL, rayon=0.012,
                 inclinaison=(dx * 0.4, dy * 0.4))
    ic.piece(ic.ellipse(centre[0], centre[1], 0.085, 0.085), c, M_METAL, profil="bombe")
    rivet(ic, centre[0], centre[1], 0.025, "or")
    return ic.pixel()


def lance(metal):
    ic = Icone_()
    o, d = (0.07, 0.93), DIAG
    manche(ic, o, d, 0.0, 0.92, 0.05)
    ligature(ic, o, d, 0.36, 0.52, 0.064)
    c = METAUX[metal]
    ic.piece(ic.trait([axe(o, d, 0.86), axe(o, d, 0.95)], 0.07), c[:5], M_METAL, profil="bombe")
    ic.piece(ic.trait([axe(o, d, 0.87), axe(o, d, 0.88)], 0.08), METAUX["or"], M_OR, profil="bombe")
    gauche = _st(o, d, [(0.94, 0.0), (0.98, -0.07), (1.10, -0.065), (1.26, 0.0)])
    droite = _st(o, d, [(0.94, 0.0), (1.26, 0.0), (1.10, 0.065), (0.98, 0.07)])
    ic.piece(ic.poly(gauche), c, M_METAL, rayon=0.008, inclinaison=(-0.3, -0.3))
    ic.piece(ic.poly(droite), c, M_METAL, rayon=0.008, inclinaison=(0.3, 0.3), contact=False)
    ic.eclats([axe(o, d, 1.12, -0.01)], taille=0.028)
    return ic.pixel()


# ---------------------------------------------------------------------------------------------- suite des armures

def plastron(metal, trim="or"):
    ic = Icone_()
    c = METAUX[metal]
    torse = [(0.29, 0.24), (0.42, 0.20), (0.50, 0.27), (0.58, 0.20), (0.71, 0.24), (0.73, 0.55),
             (0.66, 0.86), (0.34, 0.86), (0.27, 0.55)]
    ic.piece(ic.poly(torse), c, M_METAL, profil="bombe")
    # arête centrale
    ic.piece(ic.poly([(0.50, 0.30), (0.515, 0.32), (0.515, 0.80), (0.50, 0.82)]), c[2:], M_METAL, profil="plat",
             rayon=0.004, contact=False, liseré=False)
    for x in (0.24, 0.76):
        ic.piece(ic.ellipse(x, 0.30, 0.13, 0.10), c, M_METAL, profil="bombe")
        ic.piece(ic.trait([(x - 0.11, 0.36), (x + 0.11, 0.36)], 0.025), METAUX[trim], M_OR, profil="bombe")
    ic.piece(ic.trait([(0.42, 0.21), (0.50, 0.28), (0.58, 0.21)], 0.025), METAUX[trim], M_OR, profil="bombe")
    ic.piece(ic.rect_arrondi(0.33, 0.70, 0.67, 0.76, 0.02), CUIR, M_CUIR, profil="bombe")
    ic.piece(ic.rect_arrondi(0.46, 0.685, 0.54, 0.775, 0.015), METAUX[trim], M_OR, profil="bombe")
    for (x, y) in [(0.34, 0.30), (0.66, 0.30), (0.36, 0.62), (0.64, 0.62)]:
        rivet(ic, x, y, 0.017, trim)
    return ic.pixel()


def jambieres(metal, trim="or"):
    ic = Icone_()
    c = METAUX[metal]
    ic.piece(ic.rect_arrondi(0.27, 0.14, 0.73, 0.26, 0.03), CUIR, M_CUIR, profil="bombe")
    ic.piece(ic.rect_arrondi(0.45, 0.13, 0.55, 0.27, 0.02), METAUX[trim], M_OR, profil="bombe")
    for x0, x1 in ((0.28, 0.48), (0.52, 0.72)):
        ic.piece(ic.rect_arrondi(x0, 0.24, x1, 0.88, 0.06), c, M_METAL, profil="bombe")
        cx = (x0 + x1) / 2
        ic.piece(ic.ellipse(cx, 0.56, 0.085, 0.07), c, M_METAL, profil="bombe")
        rivet(ic, cx, 0.56, 0.018, trim)
        ic.piece(ic.trait([(x0 + 0.02, 0.85), (x1 - 0.02, 0.85)], 0.025), METAUX[trim], M_OR, profil="bombe")
    return ic.pixel()


def bottes(metal, trim="or"):
    ic = Icone_()
    c = METAUX[metal]
    for x0, sens in ((0.20, -1), (0.54, 1)):
        tige = ic.rect_arrondi(x0 + 0.04, 0.28, x0 + 0.22, 0.70, 0.04)
        pied = ic.rect_arrondi(x0 + (0.0 if sens < 0 else 0.04), 0.60, x0 + (0.22 if sens < 0 else 0.26), 0.80, 0.06)
        ic.piece(tige | pied, c, M_METAL, profil="bombe")
        for y in (0.40, 0.52):
            ic.piece(ic.trait([(x0 + 0.05, y), (x0 + 0.21, y)], 0.018), c[1:5], M_METAL, profil="bombe", contact=False)
        ic.piece(ic.trait([(x0 + 0.04, 0.29), (x0 + 0.22, 0.29)], 0.03), METAUX[trim], M_OR, profil="bombe")
    return ic.pixel()


def soufre():
    """Soufre : gros cristaux trapus et ternes, jaune vif."""
    ic = Icone_()
    c = CRISTAUX["soufre"]
    for (x, y, r, inc) in [(0.40, 0.58, 0.20, (-0.2, -0.15)), (0.63, 0.50, 0.16, (0.3, -0.1)),
                           (0.56, 0.72, 0.15, (0.1, 0.3)), (0.30, 0.40, 0.10, (-0.3, -0.3))]:
        pts = [(x + r * math.cos(math.radians(a)), y + r * 0.9 * math.sin(math.radians(a))) for a in range(15, 375, 60)]
        ic.piece(ic.poly(pts), c, M_MAT | {"speculaire": 0.25, "brillance": 30}, rayon=0.03, inclinaison=inc,
                 grain=bruit(ic.T, ic.T / 30, int(x * 100)) * 6 * ic.ss)
    return ic.pixel()


# ---------------------------------------------------------------------------------------------- catalogue

def catalogue():
    """Identifiant d'objet → fonction qui le dessine (doit couvrir tous les objets non-blocs du mod)."""
    c = {}
    for m in ("etain", "argent", "bronze", "acier", "fer_gele", "nocturnite", "fer_volcanique"):
        c[f"lingot_{m}"] = (lingot, m)
    for m, nom in (("etain", "etain_brut"), ("argent", "argent_brut"), ("fer_gele", "fer_gele_brut"),
                   ("nocturnite", "nocturnite_brut"), ("fer_volcanique", "fer_volcanique_brut")):
        c[nom] = (brut, m)
    c["cristal_de_givre"] = (cristaux, "givre")
    c["eclat_d_ether"] = (cristaux, "ether")
    c["soufre"] = (soufre,)
    for m in ("bronze", "acier"):
        for nom, f in (("pioche", pioche), ("hache", hache), ("pelle", pelle), ("houe", houe),
                       ("epee_courte", epee_courte), ("epee_longue", epee_longue), ("masse", masse), ("lance", lance),
                       ("casque", casque), ("plastron", plastron), ("jambieres", jambieres), ("bottes", bottes)):
            c[f"{nom}_{m}"] = (f, m)
    return c
