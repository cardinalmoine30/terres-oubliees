"""Ateliers et objets de village (pack « Rustique ») : établi, four, fumoir, haut fourneau, tonneau,
bibliothèque, botte de foin, tables de métiers, métier à tisser, verre au plomb, échelle, trappe, portes."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

import matieres as M
from base import N, hexa, flou, lisse, bruit, bande, grille, ombrage
from maconnerie import appareil, paves

XX, YY = grille()


def masque_poly(pts):
    im = Image.new("L", (N, N), 0)
    ImageDraw.Draw(im).polygon([(x, y) for x, y in pts], fill=255)
    return np.asarray(im) / 255.0


def masque_rect(x0, y0, x1, y1):
    return ((XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)).astype(float)


def masque_trait(pts, ep):
    im = Image.new("L", (N, N), 0)
    ImageDraw.Draw(im).line([(x, y) for x, y in pts], fill=255, width=int(ep), joint="curve")
    return np.asarray(im) / 255.0


def poser(c, h, m, couleur, hauteur, bruit_c=0.06, graine=0):
    """Pose une pièce (masque m) de couleur donnée, en relief."""
    col = np.broadcast_to(hexa(couleur) if isinstance(couleur, str) else couleur, (N, N, 3))
    col = col * (1 + bruit_c * bruit(graine, 1.2))[..., None]
    k = m[..., None]
    c = c * (1 - k) + col * k
    h = h * (1 - m) + (hauteur + 0.6 * flou(m, 1.2)) * m
    return c, h


@lru_cache(None)
def bois(essence="chene", axe="h", graine=900):
    c, h = M.bois_fil(graine, M.BOIS[essence], usure=0.3)
    if axe == "v":
        c, h = np.transpose(c, (1, 0, 2)).copy(), h.T.copy()
    return c, h


def cadre_bois(essence="chene", epaisseur=14, graine=901):
    """Montants verticaux et traverses (côtés de meubles)."""
    ch, hh = bois(essence, "h", graine)
    cv, hv = bois(essence, "v", graine + 1)
    mv = ((XX < epaisseur) | (XX >= N - epaisseur)).astype(float)
    mh = ((YY < epaisseur) | (YY >= N - epaisseur)).astype(float) * (1 - mv)
    return ch, hh, cv, hv, mv, mh


def meuble(fond_c, fond_h, essence="chene", epaisseur=14, graine=901):
    ch, hh, cv, hv, mv, mh = cadre_bois(essence, epaisseur, graine)
    c = fond_c * (1 - mv - mh)[..., None] + cv * mv[..., None] + ch * mh[..., None]
    h = fond_h * (1 - mv - mh) + (hv + 3) * mv + (hh + 3) * mh
    return c, h


# ---------------------------------------------------------------------------------------------- outils dessinés

def scie(c, h, x, y, L=64, g=0):
    lame = masque_poly([(x, y), (x + L, y + 4), (x + L, y + 16), (x, y + 22)])
    dents = np.zeros((N, N))
    for k in range(0, L, 4):
        dents += masque_poly([(x + k, y + 22 - k * 0.1), (x + k + 2, y + 25 - k * 0.1), (x + k + 4, y + 22 - k * 0.1)])
    c, h = poser(c, h, np.clip(lame + dents, 0, 1), "#8e9296", 4, 0.05, g)
    poignee = masque_poly([(x + L - 2, y + 2), (x + L + 16, y), (x + L + 18, y + 20), (x + L - 2, y + 18)])
    trou = masque_rect(x + L + 4, y + 6, x + L + 12, y + 12)
    c, h = poser(c, h, poignee * (1 - trou), "#7a5032", 5, 0.08, g + 1)
    return c, h


def marteau(c, h, x, y, g=0):
    c, h = poser(c, h, masque_rect(x + 9, y + 10, x + 15, y + 52), "#8a5e3a", 4, 0.08, g)
    c, h = poser(c, h, masque_rect(x, y, x + 24, y + 12), "#5c5e62", 6, 0.05, g + 1)
    return c, h


def tenailles(c, h, x, y, g=0):
    m = masque_trait([(x, y + 50), (x + 10, y + 14), (x + 6, y)], 4) + masque_trait([(x + 18, y + 50), (x + 8, y + 14), (x + 14, y)], 4)
    return poser(c, h, np.clip(m, 0, 1), "#4a4c50", 4, 0.05, g)


def hache(c, h, x, y, g=0):
    c, h = poser(c, h, masque_rect(x + 10, y + 6, x + 15, y + 56), "#8a5e3a", 4, 0.08, g)
    tete = masque_poly([(x + 13, y + 4), (x + 30, y), (x + 34, y + 20), (x + 13, y + 16)])
    return poser(c, h, tete, "#7c8084", 6, 0.05, g + 1)


# ---------------------------------------------------------------------------------------------- établi

def etabli(face):
    if face == "top":
        c, h = M.bois_fil(910, M.BOIS["chene"], usure=0.25)
        c = c.copy(); h = h.copy()
        bord = np.minimum(np.minimum(XX, N - 1 - XX), np.minimum(YY, N - 1 - YY))
        cad = bord < 10
        cv, hv = bois("chene_sombre", "v", 911)
        c = np.where(cad[..., None], cv * 0.9, c)
        h = np.where(cad, hv + 2, h)
        entailles = np.zeros((N, N))
        rng = np.random.default_rng(912)
        for _ in range(14):
            x, y = rng.uniform(16, 112, 2)
            a = rng.uniform(0, math.pi)
            L = rng.uniform(6, 18)
            entailles += masque_trait([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 1)
        c = c * (1 - 0.35 * np.clip(entailles, 0, 1))[..., None]
        sciure = lisse(1.3, 2.2, bruit(913, 0.8)) * (1 - cad)
        c = c * (1 - 0.3 * sciure[..., None]) + hexa("#d8c098") * 0.3 * sciure[..., None]
        # étau de fer dans un coin
        c, h = poser(c, h, masque_rect(86, 14, 114, 30), "#4c4e52", 6, 0.06, 914)
        c, h = poser(c, h, masque_rect(98, 30, 102, 44), "#4c4e52", 5, 0.06, 915)
        return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    # côtés : plateau épais en haut, panneau du fond, outils accrochés
    fond_c, fond_h = bois("chene_sombre", "v", 916)
    fond_c = fond_c * 0.72
    c, h = meuble(fond_c, fond_h - 2, "chene", 14, 917)
    plat_c, plat_h = bois("chene", "h", 918)
    plateau = (YY < 22).astype(float)
    c = c * (1 - plateau[..., None]) + plat_c * 1.05 * plateau[..., None]
    h = h * (1 - plateau) + (plat_h + 5) * plateau
    if face == "front":
        c, h = scie(c, h, 20, 34, 56, 920)
        c, h = marteau(c, h, 30, 66, 921)
        c, h = tenailles(c, h, 70, 64, 922)
        tiroir = masque_rect(18, 104, 110, 114)
        c, h = poser(c, h, tiroir, "#6a4a30", 4, 0.08, 923)
        c, h = poser(c, h, masque_rect(60, 107, 68, 111), "#3c3a38", 6, 0.04, 924)
    else:
        c, h = hache(c, h, 24, 32, 925)
        c, h = poser(c, h, masque_rect(56, 40, 106, 46), "#5a5c60", 4, 0.05, 926)  # règle de fer
        for k, x in enumerate((60, 76, 92)):
            c, h = poser(c, h, masque_rect(x, 60, x + 10, 92), ["#8a3a2a", "#3a5a8a", "#6a7a3a"][k], 3, 0.1, 927 + k)
    return M.finir(c, h, contraste=0.9, ao=(2.5, 0.18), cavite=0.2, portee=(5, 0.12))


# ---------------------------------------------------------------------------------------------- fours

@lru_cache(None)
def moellons_gris():
    return M.mur_moellons(930, tons=["#8a8780", "#7c7a74", "#96928a", "#6e6c68", "#858078"])


@lru_cache(None)
def briques_arc():
    return M.briques(931)


def arche(face_on, opening_color="#120e0c", r=30, y_c=78, briques=True, grille_fer=False):
    """Ouverture en arc avec claveaux de brique ; braises si allumé."""
    r_ = np.hypot(XX - 63.5, YY - y_c)
    ouverture = ((np.abs(XX - 63.5) < r) & (YY > y_c) & (YY < 116)) | ((r_ < r) & (YY <= y_c))
    claveaux = ((r_ < r + 9) & (r_ >= r) & (YY <= y_c)) | ((np.abs(np.abs(XX - 63.5) - r - 4.5) < 4.5) & (YY > y_c) & (YY < 118))
    if face_on:
        t = np.clip(1 - (YY - 60) / 56, 0, 1)
        feu = np.dstack([0.95 + 0 * t, 0.32 + 0.48 * t, 0.06 + 0.2 * t ** 2])
        flamme = lisse(0.0, 1.0, 0.8 * bruit(932, 1.7, aniso=(1.0, 5.0)) + 2.2 * (1 - t) - 1.2)
        inter = np.ones((N, N, 3)) * hexa("#1a0e0a") * (1 - flamme[..., None]) + feu * flamme[..., None]
        braises = lisse(0.5, 1.3, bruit(933, 0.9)) * lisse(100, 112, YY)
        inter = inter * (1 - braises[..., None]) + hexa("#ffb347") * braises[..., None]
    else:
        inter = np.broadcast_to(hexa(opening_color), (N, N, 3)) * (1 + 0.3 * bruit(934, 1.4))[..., None]
        cendres = lisse(104, 114, YY) * lisse(0.0, 1.0, bruit(935, 1.0))
        inter = inter * (1 - cendres[..., None]) + hexa("#4a4440") * cendres[..., None]
    if grille_fer:
        barreaux = ouverture & ((np.abs((XX - 34) % 12 - 6) < 1.6) | (np.abs(YY - 96) < 1.6))
        inter = np.where(barreaux[..., None], hexa("#2e2c2a"), inter)
    return ouverture, claveaux, inter


def four(face, allume=False):
    """Four de village : pierre grise et arche de brique, voûte noircie de suie."""
    if face == "top":
        c = M.pierre_lisse(936)
        r = np.hypot(XX - 63.5, YY - 63.5)
        trou = r < 18
        c = np.where(trou[..., None], hexa("#151110") * (1 + 0.3 * bruit(937, 1.2))[..., None], c)
        anneau = (r >= 18) & (r < 26)
        c = np.where(anneau[..., None], briques_arc() * 0.8, c)
        return c
    base = moellons_gris()
    suie = lisse(0.0, 1.0, (1 - YY / N) * 0.8 + 0.3 * bruit(938, 1.6)) * 0.35
    c = base * (1 - suie[..., None])
    if face == "side":
        return c
    ouverture, claveaux, inter = arche(allume)
    c = np.where(claveaux[..., None], briques_arc(), c)
    c = np.where(ouverture[..., None], inter, c)
    ombre = flou(ouverture.astype(float), 2.0) * (~ouverture)
    noir = flou(ouverture.astype(float), 6.0) * (~ouverture) * (~claveaux)
    return c * (1 - 0.4 * ombre[..., None]) * (1 - 0.5 * noir[..., None])


def fumoir(face, allume=False):
    """Fumoir : soubassement de pierre, rondins empilés, trappe de fer."""
    if face in ("top", "bottom"):
        c = M.cernes(940, M.ecorce_essence("spruce"), ("#8a6a48", "#a6845a")) if face == "top" else M.planches(941, "sapin")
        if face == "top":
            grille_m = (np.abs(XX - 63.5) < 26) & (np.abs(YY - 63.5) < 26)
            barreau = grille_m & ((np.abs((XX - 38) % 10 - 5) < 1.5) | (np.abs(YY - 63.5) > 23) | (np.abs(XX - 63.5) > 23))
            c = np.where(grille_m[..., None], hexa("#151210"), c)
            c = np.where(barreau[..., None], hexa("#3a3836"), c)
        return c
    # rondins horizontaux en haut, pierre en bas
    rondins = np.zeros((N, N, 3))
    for k in range(3):
        e, _ = M.bois_fil(942 + k, M.BOIS["sapin"], usure=0.2)
        y0 = k * 20
        m = (YY >= y0) & (YY < y0 + 20)
        rond = 1 - 0.45 * ((np.abs(YY - y0 - 10) / 10) ** 2)
        rondins = np.where(m[..., None], e * rond[..., None], rondins)
    pierre = M.paves_ronds(943, tons=["#6e6a64", "#7c776f", "#5e5a55"])
    c = np.where((YY < 60)[..., None], rondins, pierre)
    c = c * (1 - 0.35 * lisse(52, 62, YY) * lisse(68, 60, YY))[..., None]
    if face == "side":
        return c
    trappe = (np.abs(XX - 63.5) < 26) & (YY > 70) & (YY < 116)
    if allume:
        t = np.clip((YY - 70) / 46, 0, 1)
        inter = np.dstack([0.95 + 0 * t, 0.3 + 0.4 * t, 0.05 + 0 * t]) * (0.6 + 0.4 * lisse(0.2, 1.0, bruit(944, 1.4)))[..., None]
    else:
        inter = np.broadcast_to(hexa("#3a3836"), (N, N, 3)) * (1 + 0.15 * bruit(945, 1.3))[..., None]
    c = np.where(trappe[..., None], inter, c)
    cadre = trappe & ((np.abs(XX - 63.5) > 22) | (YY < 74) | (YY > 112))
    c = np.where(cadre[..., None], hexa("#2c2a28"), c)
    fente = (np.abs(XX - 63.5) < 18) & (np.abs(YY - 84) < 2) & ~allume
    c = np.where(fente[..., None], hexa("#0e0c0a"), c)
    return c


def haut_fourneau(face, allume=False):
    """Haut fourneau : briques sombres cerclées de fer, plaques rivetées, grille ardente."""
    from mod_blocs import bande_fer
    briq = M.briques(950, tons=("#3e3c3e", "#4a4648", "#353334", "#524c4c"), mortier_t="#2a2828")
    if face == "top":
        c = M.pierre_taillee(951, tons=["#4a484a", "#545052"])
        r = np.maximum(np.abs(XX - 63.5), np.abs(YY - 63.5))
        c = np.where((r < 22)[..., None], hexa("#1a1614"), c)
        c = np.where(((r >= 22) & (r < 28))[..., None], hexa("#3a3836"), c)
        return c
    c = bande_fer(bande_fer(briq, 8, 20, 952), 108, 120, 953)
    if face == "side":
        return c
    ouverture, claveaux, inter = arche(allume, r=26, y_c=74, grille_fer=True)
    plaque = (np.abs(XX - 63.5) < 40) & (YY > 34) & (YY < 106)
    fer = np.broadcast_to(hexa("#3c3a3a"), (N, N, 3)) * (1 + 0.12 * bruit(954, 1.3))[..., None]
    c = np.where((plaque & ~ouverture)[..., None], fer, c)
    for x0 in (28, 100):
        for y0 in (40, 100):
            d = np.hypot(XX - x0, YY - y0)
            c = np.where((d < 2.6)[..., None], hexa("#6a6866"), c)
    c = np.where(ouverture[..., None], inter, c)
    return c


# ---------------------------------------------------------------------------------------------- tonneau, bibliothèque, foin

def tonneau(face):
    if face == "side":
        c, h = bois("chene", "v", 960)
        c, h = c.copy(), h.copy()
        douve = (XX % 21.3) / 21.3
        joint = lisse(0.06, 0.0, douve) + lisse(0.94, 1.0, douve)
        bombe = 1 - 0.25 * ((YY - 63.5) / 64) ** 2
        c = c * bombe[..., None] * (1 - 0.5 * joint)[..., None] * (1 + 0.05 * ((XX // 21.3) % 3 - 1))[..., None]
        h = h - 3 * joint
        for y0 in (14, 104):
            m = ((YY >= y0) & (YY < y0 + 10)).astype(float)
            c, h = poser(c, h, m, "#3e3c3a", 4, 0.08, 961 + y0)
            for x0 in range(10, N, 21):
                d = np.hypot(XX - x0, YY - y0 - 5)
                h = h + 1.2 * lisse(2.4, 1, d) * m
        return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    r = np.hypot(XX - 63.5, YY - 63.5)
    if face == "top_open":
        c = np.broadcast_to(hexa("#1a120c"), (N, N, 3)) * (0.6 + 0.4 * lisse(60, 30, r))[..., None]
        bord = r >= 52
        cb, hb = bois("chene", "h", 962)
        return np.where(bord[..., None], cb, c)
    c, h = M.bois_fil(963, M.BOIS["chene"], usure=0.2)
    c, h = c.copy(), h.copy()
    planche = (YY // 32).astype(int)
    c = c * (1 + 0.06 * (planche % 2))[..., None]
    joint = lisse(1.4, 0, np.abs((YY % 32) - 0.5))
    c = c * (1 - 0.5 * joint)[..., None]
    h = h - 2 * joint
    anneau = ((r >= 52) & (r < 62)).astype(float)
    c, h = poser(c, h, anneau, "#3e3c3a", 4, 0.08, 964)
    exterieur = r >= 62
    cb, hb = bois("chene", "v", 965)
    c = np.where(exterieur[..., None], cb * 0.8, c)
    if face == "top":
        c, h = poser(c, h, ((np.abs(XX - 63.5) < 9) & (np.abs(YY - 63.5) < 4)).astype(float), "#5a5856", 5, 0.05, 966)
    return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))


LIVRES = ["#6e2a22", "#2e4a6a", "#3e5a2e", "#6a5228", "#4a2e52", "#7a5a3a", "#2a2a2a", "#8a6a3a", "#5a2a2a", "#2a4a4a"]


def bibliotheque():
    rng = np.random.default_rng(970)
    fond_c, fond_h = bois("chene_sombre", "h", 971)
    c, h = fond_c * 0.35, fond_h - 6
    for y0, y1 in ((10, 58), (70, 118)):
        x = 12
        while x < 116:
            w = int(rng.integers(6, 11))
            if x + w > 116:
                break
            haut = int(rng.integers(0, 12))
            couleur = hexa(LIVRES[rng.integers(0, len(LIVRES))]) * rng.uniform(0.8, 1.1)
            penche = rng.random() < 0.1
            if penche:
                m = masque_poly([(x, y1), (x + w, y1), (x + w + 8, y0 + haut + 6), (x + 8, y0 + haut)])
            else:
                m = masque_rect(x, y0 + haut, x + w, y1)
            cyl = 1 - 0.35 * ((XX - x - w / 2) / (w / 2 + 0.01)) ** 2
            col = np.clip(couleur * cyl[..., None], 0, 1)
            c, h = poser(c, h, m, col, 2, 0.06, int(rng.integers(0, 9999)))
            for yb in (y0 + haut + 5, y1 - 7):  # nervures dorées
                c = np.where((m * masque_rect(x, yb, x + w, yb + 2))[..., None] > 0.5, hexa("#b8963e"), c)
            x += w + (8 if penche else 0) + int(rng.integers(0, 2))
    c, h = meuble(c, h, "chene", 10, 972)
    etag = (np.abs(YY - 64) < 6).astype(float)
    cb, hb = bois("chene", "h", 973)
    c = c * (1 - etag[..., None]) + cb * etag[..., None]
    h = h * (1 - etag) + (hb + 3) * etag
    return M.finir(c, h, contraste=0.9, ao=(2.5, 0.2), cavite=0.2, portee=(4, 0.12))


def foin(face):
    rng = np.random.default_rng(980)
    if face == "top":
        c = np.broadcast_to(hexa("#c4a14a"), (N, N, 3)).copy()
        h = np.zeros((N, N))
        for _ in range(900):
            x, y = rng.random(2) * N
            r = rng.uniform(1.2, 2.4)
            d = np.hypot((XX - x + N / 2) % N - N / 2, (YY - y + N / 2) % N - N / 2)
            k = (d < r)
            c = np.where(k[..., None], hexa(["#d8b85a", "#b8923e", "#e2c86a", "#a6823a"][rng.integers(0, 4)]), c)
            anneau = (d < r) & (d > r * 0.45)
            h = np.where(anneau, 1.5, np.where(k, -0.8, h))
        return M.finir(c, h, contraste=0.9, ao=(2, 0.25), cavite=0.3, portee=None)
    tiges = bruit(981, 1.0, aniso=(1.0, 14.0))
    c = np.broadcast_to(hexa("#b89a56"), (N, N, 3)) * (1 + 0.12 * tiges)[..., None]
    sec = lisse(0.0, 1.5, bruit(985, 2.0, aniso=(1.0, 4.0), fmin=2))
    c = c * (1 - 0.25 * sec[..., None]) + hexa("#a89a6a") * 0.25 * sec[..., None]
    c = c * (1 + 0.10 * bruit(982, 2.0, fmin=2))[..., None]
    h = 1.5 * tiges + 0.5 * bruit(983, 1.4)
    for y0 in (26, 92):  # liens de ficelle
        m = ((YY >= y0) & (YY < y0 + 7)).astype(float)
        c, h = poser(c, h, m, "#8a6a3a", 3, 0.1, 984 + y0)
        torsade = np.sin((XX + YY) * 0.9) * m
        c = c * (1 - 0.15 * (torsade > 0.5))[..., None]
    return M.finir(c, h, contraste=0.9, ao=(2, 0.2), cavite=0.25, portee=(4, 0.12))


# ---------------------------------------------------------------------------------------------- tables de métiers

def parchemin(graine):
    c = np.broadcast_to(hexa("#d8c49a"), (N, N, 3)) * (1 + 0.08 * bruit(graine, 1.8))[..., None]
    tache = lisse(1.2, 2.2, bruit(graine + 1, 1.6))
    return c * (1 - 0.15 * tache[..., None])


def table_cartographie(face):
    if face == "top":
        c, h = bois("chene_sombre", "h", 990)
        c, h = c.copy(), h.copy()
        carte = masque_poly([(16, 20), (110, 14), (114, 104), (20, 112)])
        p = parchemin(991)
        cote_ = np.abs(bruit(992, 2.4)) < 0.06
        relief = (bruit(993, 2.2) > 0.9)
        p = np.where(cote_[..., None], hexa("#5a4630"), p)
        p = np.where(relief[..., None], p * 0.88, p)
        rose = np.hypot(XX - 88, YY - 84)
        etoile = (rose < 12) & ((np.abs(XX - 88) < 1.5) | (np.abs(YY - 84) < 1.5))
        p = np.where(etoile[..., None], hexa("#8a2a20"), p)
        k = carte[..., None]
        c = c * (1 - k) + p * k
        h = h * (1 - carte) + 2 * carte
        c, h = poser(c, h, ((np.hypot(XX - 30, YY - 30) < 9)).astype(float), "#b8963e", 4, 0.05, 994)  # boussole
        c, h = poser(c, h, masque_trait([(70, 40), (104, 30)], 3), "#2a2a2a", 3, 0.05, 995)  # plume
        return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    fond_c, fond_h = bois("chene", "v", 996)
    c, h = meuble(fond_c * 0.85, fond_h, "chene_sombre", 12, 997)
    if face == "side1":
        rou = masque_rect(24, 30, 104, 44)
        c, h = poser(c, h, rou, parchemin(998), 5, 0.0, 999)
        c, h = poser(c, h, masque_rect(20, 30, 26, 44) + masque_rect(102, 30, 108, 44), "#7a5a3a", 6, 0.05, 1000)
    elif face == "side2":
        feuille = masque_poly([(30, 30), (98, 26), (100, 96), (28, 100)])
        c, h = poser(c, h, feuille, parchemin(1001), 3, 0.0, 1002)
    return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))


def table_archerie(face):
    if face == "top":
        c, h = bois("bouleau", "h", 1010)
        c, h = c.copy(), h.copy()
        for k, y in enumerate((30, 54, 78)):
            c, h = poser(c, h, masque_trait([(14, y), (104, y + 8)], 3), "#8a6a48", 3, 0.05, 1011 + k)
            c, h = poser(c, h, masque_poly([(104, y + 6), (114, y + 9), (104, y + 12)]), "#6a6c70", 4, 0.05, 1014 + k)
            c, h = poser(c, h, masque_poly([(14, y - 4), (26, y), (14, y + 4), (8, y)]), "#e8e4dc", 3, 0.05, 1017 + k)
        return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    fond_c, fond_h = bois("bouleau", "v", 1020)
    c, h = meuble(fond_c * 0.9, fond_h, "chene", 12, 1021)
    if face == "front":  # cible
        r = np.hypot(XX - 63.5, YY - 66)
        cible = r < 34
        anneaux = (r // 8).astype(int) % 2 == 0
        col = np.where(anneaux[..., None], hexa("#d8cca8"), hexa("#8a2a20"))
        c, h = poser(c, h, cible.astype(float), col, 3, 0.05, 1022)
        c, h = poser(c, h, masque_trait([(70, 60), (96, 40)], 2), "#6a4a30", 5, 0.05, 1023)
    else:
        for k, x in enumerate((36, 60, 84)):
            plume = masque_poly([(x, 30), (x + 8, 44), (x + 4, 90), (x - 4, 44)])
            c, h = poser(c, h, plume, ["#e8e4dc", "#7a8a9a", "#c8a46a"][k], 2, 0.08, 1024 + k)
    return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))


def table_forge(face):
    if face == "top":
        c = np.broadcast_to(hexa("#3a3a3c"), (N, N, 3)) * (1 + 0.1 * bruit(1030, 1.6))[..., None]
        h = 0.5 * bruit(1031, 1.6)
        bord = np.minimum(np.minimum(XX, N - 1 - XX), np.minimum(YY, N - 1 - YY))
        cb, hb = bois("chene_sombre", "h", 1032)
        c = np.where((bord < 12)[..., None], cb, c)
        h = np.where(bord < 12, hb + 2, h)
        rayures = lisse(1.6, 2.2, bruit(1033, 0.6, aniso=(1.0, 10.0)))
        c = c * (1 + 0.25 * rayures[..., None])
        c, h = marteau(c, h, 50, 30, 1034)
        return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    if face == "bottom":
        return M.planches(1035, "chene_sombre")
    fond_c, fond_h = bois("chene_sombre", "v", 1036)
    c, h = meuble(fond_c, fond_h, "chene_sombre", 12, 1037)
    plaque = (YY < 26).astype(float)
    c, h = poser(c, h, plaque, "#3c3c3e", 5, 0.08, 1038)
    if face == "front":
        c, h = tenailles(c, h, 30, 40, 1039)
        c, h = marteau(c, h, 70, 40, 1040)
    for x0 in (20, 108):
        d = np.hypot(XX - x0, YY - 13)
        h = h + 1.6 * lisse(2.6, 1.0, d)
    return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))


FILS = ["#8a2a2a", "#2a4a8a", "#c8a040", "#3a6a3a", "#e0d8c8"]


def metier_a_tisser(face):
    if face == "bottom":
        return M.planches(1050, "chene")
    if face == "top":
        c, h = bois("chene", "h", 1051)
        c, h = c.copy(), h.copy()
        tissu = (np.abs(XX - 63.5) < 44) & (YY > 30) & (YY < 98)
        col = np.array([hexa(FILS[int(x // 6) % len(FILS)]) for x in range(N)])[None, :, :] * np.ones((N, 1, 1))
        trame = 1 - 0.2 * ((YY % 4) < 2)
        c = np.where(tissu[..., None], col * trame[..., None], c)
        h = np.where(tissu, 1 + 0.5 * ((YY % 4) < 2), h)
        return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    fond_c, fond_h = bois("chene", "v", 1052)
    c, h = meuble(fond_c * 0.5, fond_h - 4, "chene", 12, 1053)
    if face == "front":
        for x in range(18, 110, 4):  # fils de chaîne
            col = FILS[(x // 12) % len(FILS)]
            c, h = poser(c, h, masque_rect(x, 16, x + 2, 112), col, 1, 0.05, 1054 + x)
        c, h = poser(c, h, masque_rect(14, 56, 114, 64), "#8a6a48", 4, 0.06, 1100)  # ensouple
        tissu = masque_rect(18, 64, 110, 108)
        col = np.array([hexa(FILS[int(x // 6) % len(FILS)]) for x in range(N)])[None, :, :] * np.ones((N, 1, 1))
        c, h = poser(c, h, tissu, col * (1 - 0.18 * ((YY % 4) < 2))[..., None], 2, 0.0, 1101)
    else:
        c, h = poser(c, h, masque_rect(20, 40, 108, 48), "#8a6a48", 4, 0.06, 1102)
        r = np.hypot(XX - 63.5, YY - 84)
        c, h = poser(c, h, (r < 16).astype(float), "#b8a07a", 3, 0.08, 1103)  # pelote
    return M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))


# ---------------------------------------------------------------------------------------------- verre, échelle, trappe, portes

def verre_au_plomb():
    """Vitrail en losanges : plomb opaque, verre transparent (rendu « découpé » de Minecraft)."""
    u, v = (XX + YY) / 2, (XX - YY) / 2
    plomb = (np.abs((u % 32) - 16) > 14.5) | (np.abs((v % 32) - 16) > 14.5)
    cadre = (XX < 5) | (XX > N - 6) | (YY < 5) | (YY > N - 6)
    m = plomb | cadre
    c = np.broadcast_to(hexa("#4a4a4e"), (N, N, 3)) * (1 + 0.15 * bruit(1110, 1.2))[..., None]
    h = 2.0 * flou(m.astype(float), 1.0)
    s = ombrage(h, 1.0, (2, 0.1), 0.0)
    c = c * s[..., None]
    alpha = m.astype(float)
    return np.clip(c, 0, 1), alpha


def verre_bord():
    c = np.broadcast_to(hexa("#4a4a4e"), (N, N, 3)) * (1 + 0.15 * bruit(1111, 1.2))[..., None]
    return np.clip(c, 0, 1)


def echelle():
    alpha = np.zeros((N, N))
    c = np.zeros((N, N, 3))
    h = np.zeros((N, N))
    cv, hv = bois("chene", "v", 1120)
    ch, hh = bois("chene", "h", 1121)
    for x0 in (12, 100):
        m = (XX >= x0) & (XX < x0 + 16)
        c = np.where(m[..., None], cv, c)
        h = np.where(m, hv + 3, h)
        alpha = np.maximum(alpha, m)
    for y0 in (12, 44, 76, 108):
        m = (YY >= y0) & (YY < y0 + 10) & (XX >= 12) & (XX < 116)
        c = np.where(m[..., None], ch, c)
        h = np.where(m, hh + 1, h)
        alpha = np.maximum(alpha, m)
    c = M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=None)
    return c, alpha


def trappe():
    c, h = M.bois_fil(1130, M.BOIS["chene"], usure=0.3)
    c, h = np.transpose(c, (1, 0, 2)).copy(), h.T.copy()
    lame = (XX % 32) / 32
    joint = lisse(0.05, 0, lame) + lisse(0.95, 1, lame)
    c = c * (1 - 0.5 * joint)[..., None]
    h = h - 3 * joint
    for y0 in (18, 100):
        m = ((YY >= y0) & (YY < y0 + 9)).astype(float)
        c, h = poser(c, h, m, "#3e3c3a", 4, 0.08, 1131 + y0)
    fen = ((np.abs(XX - 40) < 10) | (np.abs(XX - 88) < 10)) & (YY > 44) & (YY < 80)
    alpha = np.where(fen, 0.0, 1.0)
    out = M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    return out, alpha


def porte_essence(essence, haut, graine):
    """Portes d'épicéa (clous de fer), de bouleau (petits carreaux) et de chêne noir (planches en chevrons)."""
    pal = {"spruce": "sapin", "birch": "bouleau", "dark_oak": "chene_sombre"}[essence]
    c, h = M.bois_fil(graine, M.BOIS[pal], usure=0.3)
    c, h = np.transpose(c, (1, 0, 2)).copy(), h.T.copy()
    lame = (XX % 25.6) / 25.6
    joint = lisse(0.05, 0, lame) + lisse(0.95, 1, lame)
    alpha = np.ones((N, N))
    if essence == "dark_oak":
        cd, hd = M.bois_fil(graine + 1, M.BOIS[pal], usure=0.3)
        diag = ((XX + YY) % 48) < 24
        c = np.where(diag[..., None], cd, c)
        joint = lisse(1.4, 0, np.abs(((XX + YY) % 24) - 0.5))
    c = c * (1 - 0.5 * joint)[..., None]
    h = h - 3 * joint
    cadre = (XX < 10) | (XX > N - 11) | (YY < (10 if haut else 0)) | (YY > N - 11 if not haut else False)
    cb, hb = bois(pal, "v", graine + 2)
    c = np.where(cadre[..., None], cb * 0.9, c)
    h = np.where(cadre, hb + 3, h)
    if essence == "spruce":
        for y0 in range(20, N, 34):
            for x0 in range(22, 110, 20):
                d = np.hypot(XX - x0, YY - y0)
                h = h + 1.6 * lisse(2.6, 1.0, d)
                c = np.where((d < 2.4)[..., None], hexa("#3a3836"), c)
    if essence == "birch" and haut:
        fen = (XX > 22) & (XX < 106) & (YY > 22) & (YY < 96)
        croisillon = fen & ((np.abs(XX - 64) < 3) | (np.abs(YY - 59) < 3))
        alpha = np.where(fen & ~croisillon, 0.0, 1.0)
    if haut and essence != "birch":
        fen = (np.abs(XX - 64) < 20) & (YY > 30) & (YY < 70)
        barreau = fen & (np.abs((XX - 44) % 13 - 6.5) < 1.6)
        alpha = np.where(fen & ~barreau, 0.0, 1.0)
        c = np.where(barreau[..., None], hexa("#2e2c2a"), c)
    if not haut:
        d = np.hypot(XX - 104, YY - 30)
        c = np.where((d < 5)[..., None], hexa("#2e2c2a"), c)
        h = h + 2 * lisse(5, 3, d)
    out = M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.1))
    return (out, alpha) if alpha.min() < 1 else out


def catalogue():
    c = {
        "crafting_table_top": lambda: etabli("top"),
        "crafting_table_front": lambda: etabli("front"),
        "crafting_table_side": lambda: etabli("side"),
        "furnace_front": lambda: four("front"),
        "furnace_front_on": lambda: four("front", True),
        "furnace_side": lambda: four("side"),
        "furnace_top": lambda: four("top"),
        "smoker_front": lambda: fumoir("front"),
        "smoker_front_on": lambda: fumoir("front", True),
        "smoker_side": lambda: fumoir("side"),
        "smoker_top": lambda: fumoir("top"),
        "smoker_bottom": lambda: fumoir("bottom"),
        "blast_furnace_front": lambda: haut_fourneau("front"),
        "blast_furnace_front_on": lambda: haut_fourneau("front", True),
        "blast_furnace_side": lambda: haut_fourneau("side"),
        "blast_furnace_top": lambda: haut_fourneau("top"),
        "barrel_side": lambda: tonneau("side"),
        "barrel_top": lambda: tonneau("top"),
        "barrel_top_open": lambda: tonneau("top_open"),
        "barrel_bottom": lambda: tonneau("bottom"),
        "bookshelf": bibliotheque,
        "hay_block_side": lambda: foin("side"),
        "hay_block_top": lambda: foin("top"),
        "cartography_table_top": lambda: table_cartographie("top"),
        "cartography_table_side1": lambda: table_cartographie("side1"),
        "cartography_table_side2": lambda: table_cartographie("side2"),
        "cartography_table_side3": lambda: table_cartographie("side3"),
        "fletching_table_top": lambda: table_archerie("top"),
        "fletching_table_front": lambda: table_archerie("front"),
        "fletching_table_side": lambda: table_archerie("side"),
        "smithing_table_top": lambda: table_forge("top"),
        "smithing_table_front": lambda: table_forge("front"),
        "smithing_table_side": lambda: table_forge("side"),
        "smithing_table_bottom": lambda: table_forge("bottom"),
        "loom_top": lambda: metier_a_tisser("top"),
        "loom_front": lambda: metier_a_tisser("front"),
        "loom_side": lambda: metier_a_tisser("side"),
        "loom_bottom": lambda: metier_a_tisser("bottom"),
        "glass": verre_au_plomb,
        "glass_pane_top": verre_bord,
        "ladder": echelle,
        "oak_trapdoor": trappe,
    }
    for ess, g in (("spruce", 1140), ("birch", 1150), ("dark_oak", 1160)):
        c[f"{ess}_door_bottom"] = (lambda e=ess, g=g: porte_essence(e, False, g))
        c[f"{ess}_door_top"] = (lambda e=ess, g=g: porte_essence(e, True, g))
    c.update(catalogue_marche())
    return c


# ---------------------------------------------------------------------------------------------- marché

def laine(teinte, graine):
    """Laine : mailles tricotées en petits chevrons, fibres douces."""
    c = np.broadcast_to(hexa(teinte), (N, N, 3)).copy()
    maille = np.abs(((XX % 16) - 8)) * 0.5 + (YY % 10)
    rang = (YY // 10) % 2
    chevron = np.sin((YY + np.abs((XX % 16) - 8)) * np.pi / 5.0)
    h = 1.2 * chevron + 0.5 * bruit(graine, 1.2) + 0.3 * rang
    c = M.valeur(c, bruit(graine + 1, 0.9), 0.06)
    c = M.valeur(c, bruit(graine + 2, 2.0, fmin=2), 0.05)
    return M.finir(c, h, contraste=0.7, ao=(2, 0.12), cavite=0.15, portee=None)


def citrouille(face):
    """Citrouille : côtes bombées orange, sillons sombres ; dessus avec le pédoncule."""
    if face == "top":
        dx, dy = XX - 64, YY - 64
        ang = np.arctan2(dy, dx)
        r = np.hypot(dx, dy)
        cote = np.cos(ang * 10)
        c = np.broadcast_to(hexa("#d0761e"), (N, N, 3)).copy()
        c = M.valeur(c, bruit(990, 1.5), 0.06)
        h = 2.0 * np.clip(cote, -0.4, 1) - 0.02 * r
        tige = r < 14
        c = np.where(tige[..., None], hexa("#6b5a2a") * (1 + 0.15 * bruit(991, 1.0))[..., None], c)
        h = np.where(tige, 4.0 - 0.15 * r, h)
        return M.finir(c, h, contraste=1.0, ao=(3, 0.15), cavite=0.3, portee=(4, 0.1))
    phase = (XX + 3.0 * np.sin(YY / N * np.pi)) / N * 3 * 2 * np.pi
    cote = np.cos(phase)
    c = np.broadcast_to(hexa("#d27a20"), (N, N, 3)).copy()
    c = c * (0.80 + 0.22 * cote)[..., None]
    c = M.valeur(c, bruit(992, 1.6), 0.05)
    c = M.valeur(c, bruit(993, 0.8), 0.04)
    sillon = lisse(-0.80, -0.99, cote)
    c = c * (1 - 0.40 * sillon[..., None])
    h = 2.2 * cote + 0.4 * bruit(994, 1.4)
    return M.finir(c, h, contraste=1.0, ao=(3, 0.12), cavite=0.25, portee=None)


def melon(face):
    """Melon : vert sombre zébré de bandes claires sinueuses."""
    if face == "top":
        dx, dy = XX - 64, YY - 64
        ang = np.arctan2(dy, dx)
        r = np.hypot(dx, dy)
        bande_ = np.cos(ang * 8 + 0.04 * r) > 0.55
        c = np.where(bande_[..., None], hexa("#8bb448"), hexa("#3f6b22"))
        c = M.valeur(c, bruit(995, 1.5), 0.08)
        tache = r < 9
        c = np.where(tache[..., None], hexa("#8a8a4a"), c)
        h = 0.6 * bruit(996, 1.6) - 0.01 * r
        return M.finir(c, h, contraste=0.8, ao=(2, 0.1), cavite=0.2, portee=None)
    onde = XX + 3.0 * np.sin(YY / 14.0 * np.pi / 2) + 1.5 * bruit(997, 2.2)
    bande_ = (onde % 32) < 14 + 2.0 * np.sin(YY / 5.0)
    c = np.where(bande_[..., None], hexa("#8bb448"), hexa("#3d6a21"))
    c = M.valeur(c, bruit(998, 1.4), 0.08)
    c = M.valeur(c, bruit(999, 0.8), 0.05)
    h = 0.8 * bruit(1000, 1.6) + 0.5 * bande_
    return M.finir(c, h, contraste=0.8, ao=(2, 0.1), cavite=0.2, portee=None)


def gateau(face):
    """Gâteau : glaçage crème et cerises dessus, génoise dorée sur les côtés."""
    rng = np.random.default_rng(1010)
    if face in ("top", "inner"):
        c = np.broadcast_to(hexa("#f2ead8"), (N, N, 3)).copy()
        c = M.valeur(c, bruit(1011, 1.4), 0.04)
        h = 0.8 * bruit(1012, 1.8)
        if face == "top":
            for _ in range(7):
                x, y = rng.uniform(16, 112, 2)
                d = np.hypot(XX - x, YY - y)
                k = d < 7
                c = np.where(k[..., None], hexa("#b8242a") * (1.15 - 0.03 * d)[..., None], c)
                h = np.where(k, 3 - 0.3 * d, h)
        else:
            mie = YY > 56
            c = np.where(mie[..., None], hexa("#d8a860") * (1 + 0.12 * bruit(1013, 0.7))[..., None], c)
        return M.finir(c, h, contraste=0.8, ao=(2, 0.12), cavite=0.2, portee=None)
    if face == "bottom":
        c = np.broadcast_to(hexa("#c89048"), (N, N, 3)) * (1 + 0.1 * bruit(1014, 1.0))[..., None]
        return np.clip(c, 0, 1)
    # côté : glaçage qui coule sur le haut, génoise dessous
    coule = 70 + 10 * np.sin(XX / 7.0) + 6 * bruit(1015, 2.0)[0][None, :]
    glacage = YY < coule
    c = np.where(glacage[..., None], hexa("#f2ead8"), hexa("#d09a52"))
    c = M.valeur(c, bruit(1016, 0.8), 0.08)
    trous = (bruit(1017, 0.5) > 1.6) & ~glacage
    c = c * (1 - 0.25 * trous[..., None])
    h = 1.5 * glacage + 0.5 * bruit(1018, 1.2)
    return M.finir(c, h, contraste=0.8, ao=(2, 0.15), cavite=0.25, portee=None)


def catalogue_marche():
    c = {
        "pumpkin_side": lambda: citrouille("side"),
        "pumpkin_top": lambda: citrouille("top"),
        "melon_side": lambda: melon("side"),
        "melon_top": lambda: melon("top"),
        "cake_top": lambda: gateau("top"),
        "cake_side": lambda: gateau("side"),
        "cake_inner": lambda: gateau("inner"),
        "cake_bottom": lambda: gateau("bottom"),
    }
    couleurs = {"white": "#e8e4dc", "red": "#a8302c", "light_gray": "#9a9890", "gray": "#55534e",
                "black": "#26252a", "brown": "#6e4a2e", "orange": "#d8742a", "yellow": "#e0c040",
                "lime": "#78b438", "green": "#4e6a26", "cyan": "#2e8a90", "light_blue": "#5a9ad0",
                "blue": "#34448e", "purple": "#7a3aa0", "magenta": "#b04ab0", "pink": "#e090a8"}
    for i, (nom, teinte) in enumerate(couleurs.items()):
        c[f"{nom}_wool"] = (lambda t=teinte, g=1020 + 7 * i: laine(t, g))
    return c
