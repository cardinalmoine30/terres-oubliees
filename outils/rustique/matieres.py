"""Recettes de matières : chaque recette rend (albedo RGB, hauteur) puis finir() applique la lumière."""
import numpy as np

from base import (N, bande, bruit, flou, grille, hexa, image, lisse, ombrage, ombre_portee, valeur, germes,
                  voronoi, deformer, gris)
from maconnerie import appareil, paves, facettes

PIERRE_GRISE = ["#8b8579", "#7f7a71", "#958f84", "#736e66", "#9b958a", "#868073", "#7b7873", "#8e877a"]
PIERRE_BRUNE = ["#8d806d", "#7d725f", "#988b75", "#6f665a", "#a09480", "#84796a", "#776d61", "#908472"]
MORTIER = "#6e675c"
MOUSSES = ["#4e5a26", "#5c6a2c", "#6b7635", "#45502a", "#77803e"]


def finir(albedo, h, contraste=1.0, ao=(3.0, 0.10), cavite=0.15, portee=(6, 0.06)):
    h = flou(h, 0.65)  # pas de crénelage sur les arêtes vives
    s = ombrage(h, contraste, ao, cavite)
    if portee:
        s = s * ombre_portee(h, *portee)
    return np.clip(albedo * s[..., None], 0, 1)


def couleurs_par_pierre(graine, nb, tons, ecart=0.10):
    rng = np.random.default_rng(graine)
    base = np.array([hexa(tons[i]) for i in rng.integers(0, len(tons), nb)])
    return base * rng.uniform(1 - ecart, 1 + ecart, (nb, 1))


def surface_pierre(c, graine, taches=0.22, grain=0.07, marbre=0.10):
    c = valeur(c, bruit(graine + 1, 1.7), marbre)
    c = valeur(c, bruit(graine + 2, 0.75), grain)
    t = lisse(1.5, 2.6, bruit(graine + 3, 1.15))
    c = c * (1 - taches * t[..., None])
    clair = lisse(2.0, 3.0, bruit(graine + 13, 1.4))
    return c * (1 + 0.06 * clair[..., None])


def lichen(c, graine, quantite, teinte="#a8a585"):
    m = lisse(1.1, 2.0, bruit(graine, 1.45) + 0.5 * bruit(graine + 1, 0.9)) * quantite
    return c * (1 - m[..., None]) + hexa(teinte) * m[..., None] * (0.9 + 0.2 * bruit(graine + 2, 0.7))[..., None]


def mortier(graine, teinte=MORTIER):
    c = np.broadcast_to(hexa(teinte), (N, N, 3)).copy()
    c = valeur(c, bruit(graine, 0.6), 0.10)
    c = valeur(c, bruit(graine + 1, 1.6), 0.08)
    grains = lisse(1.8, 2.4, bruit(graine + 2, 0.4))
    return c * (1 - 0.3 * grains[..., None])


def mousse(c, h, graine, quantite, zones):
    """Ajoute de la mousse là où zones est grand (joints, dessus des pierres) : renvoie (c, h)."""
    rng = np.random.default_rng(graine)
    m = lisse(0.15, 0.55, 0.55 * zones + 0.35 * bruit(graine, 1.7) + 0.15 * bruit(graine + 1, 1.1) - (1 - quantite))
    fibres = bruit(graine + 2, 0.5)
    tons = np.array([hexa(t) for t in MOUSSES])
    v = (bruit(graine + 3, 1.4) * 0.5 + 0.5).clip(0, 0.999)
    base = tons[(v * len(tons)).astype(int)]
    cm = valeur(base, fibres, 0.22)
    cm = valeur(cm, bruit(graine + 4, 1.0), 0.10)
    c = c * (1 - m[..., None]) + cm * m[..., None]
    h = h + m * (1.6 + 0.9 * fibres)
    return c, h


# ---------------------------------------------------------------------------------------------- pierre

def mur_moellons(graine=11, tons=PIERRE_BRUNE, moussu=0.0):
    m = appareil(graine, (14, 30), (14, 50), joint=3.6, joint_var=1.1, arrondi=(1.5, 6), biseau=(2.0, 4.0),
                 deform=3.0, bombe=(3.0, 5.5))
    c = couleurs_par_pierre(graine, m["nb"], tons + ["#6a655e", "#5f5b55", "#a39a8a"], 0.15)[m["id"]]
    c = surface_pierre(c, graine)
    c = c * (1 - 0.18 * lisse(5, 0, m["bord"]))[..., None]  # salissure contre les joints
    c = lichen(c, graine + 20, 0.35)
    c = c * m["pierre"][..., None] + mortier(graine + 30) * (1 - m["pierre"])[..., None]
    h = m["h"]
    if moussu:
        zones = lisse(2, -2, m["bord"]) * 0.8 + 0.6 * lisse(0.45, 0.0, m["yloc"]) * m["pierre"]
        c, h = mousse(c, h, graine + 40, moussu, zones)
    return finir(c, h, ao=(3.5, 0.16), cavite=0.2)


def pierre_taillee(graine=21, tons=PIERRE_GRISE, moussu=0.0, fissures=0.0):
    m = appareil(graine, (32, 32), (64, 64), joint=2.4, joint_var=0.5, arrondi=(1.0, 2.5), biseau=(1.5, 3.0),
                 deform=0.9, bombe=(2.0, 3.2))
    c = couleurs_par_pierre(graine, m["nb"], tons, 0.07)[m["id"]]
    c = surface_pierre(c, graine, taches=0.16, grain=0.06, marbre=0.08)
    c = c * (1 - 0.14 * lisse(4, 0, m["bord"]))[..., None]
    c = lichen(c, graine + 20, 0.2)
    c = c * m["pierre"][..., None] + mortier(graine + 30, "#857e72") * (1 - m["pierre"])[..., None]
    h = m["h"]
    if fissures:
        f = fissure(graine + 50) * fissures
        h = h - 3 * f
        c = c * (1 - 0.35 * f[..., None])
    if moussu:
        zones = lisse(2, -2, m["bord"]) * 0.9 + 0.5 * lisse(0.4, 0.0, m["yloc"]) * m["pierre"]
        c, h = mousse(c, h, graine + 40, moussu, zones)
    return finir(c, h, ao=(3.0, 0.12), cavite=0.18)


def fissure(graine):
    xx, yy = grille()
    wx, wy = deformer(xx, yy, 5, graine)
    pts = germes(7, graine + 1)
    idx, d1, d2, dx, dy = voronoi(pts, wx, wy)
    ligne = lisse(1.4, 0.0, d2 - d1)
    garde = lisse(0.2, 0.9, bruit(graine + 2, 2.0))
    return ligne * garde


def paves_ronds(graine=31, tons=PIERRE_GRISE, moussu=0.0):
    m = paves(graine, nb=19, joint=3.6, bombe=7.0)
    c = couleurs_par_pierre(graine, m["nb"], tons + ["#8c8478", "#6e6a64"], 0.14)[m["id"]]
    c = surface_pierre(c, graine, taches=0.2)
    c = c * (1 - 0.2 * lisse(5, 0, m["bord"]))[..., None]
    gravillons = mortier(graine + 30, "#6f695f")
    c = c * m["pierre"][..., None] + gravillons * (1 - m["pierre"])[..., None]
    h = m["h"]
    if moussu:
        zones = lisse(2, -3, m["bord"]) + 0.3
        c, h = mousse(c, h, graine + 40, moussu, zones)
    return finir(c, h, ao=(4.0, 0.14), cavite=0.2)


def roche(graine=41, tons=("#7f7b74", "#8a857c", "#76726c")):
    """Pierre naturelle (le bloc « stone ») : masse de roche avec strates et fêlures."""
    xx, yy = grille()
    base = np.broadcast_to(hexa(tons[0]), (N, N, 3)).copy()
    for i, t in enumerate(tons[1:]):
        base = base * 0 + base  # garder la forme
        m = lisse(0.2, 0.9, bruit(graine + i, 2.2))[..., None]
        base = base * (1 - m) + hexa(t) * m
    c = surface_pierre(base, graine + 5, taches=0.18, grain=0.07, marbre=0.12)
    strates = bande(graine + 6, 2, 6, aniso=(1.0, 0.3))
    h = 5.0 * bruit(graine + 7, 2.4) + 0.25 * strates + 0.9 * facettes(graine + 8, 26, 0.16, 1.6) \
        + 0.35 * bruit(graine + 9, 1.5)
    f = fissure(graine + 10) * lisse(0.0, 1.0, bruit(graine + 12, 2.0))
    h = h - 2.5 * f
    c = c * (1 - 0.22 * f[..., None])
    veine = lisse(0.75, 1.0, 1 - np.abs(bande(graine + 14, 2, 5)))
    c = c * (1 - 0.10 * veine[..., None])
    c = lichen(c, graine + 11, 0.15)
    return finir(c, h, contraste=0.9, ao=(4, 0.08), cavite=0.2)


# ---------------------------------------------------------------------------------------------- sols

def terre(graine=51, teinte="#6b5038", cailloux=26):
    rng = np.random.default_rng(graine)
    c = np.broadcast_to(hexa(teinte), (N, N, 3)).copy()
    c = valeur(c, bruit(graine, 1.8, fmin=2.5), 0.10)
    c = valeur(c, bruit(graine + 1, 0.7), 0.10)
    sombre = lisse(0.8, 1.8, bruit(graine + 2, 1.3, fmin=2.5))
    c = c * (1 - 0.25 * sombre[..., None])
    h = 1.6 * bruit(graine + 3, 1.6) + 0.7 * bruit(graine + 4, 0.8)
    xx, yy = grille()
    for _ in range(cailloux):  # petits cailloux à moitié enterrés
        px, py = rng.random(2) * N
        r = rng.uniform(1.8, 4.2)
        dx = (xx - px + N / 2) % N - N / 2
        dy = (yy - py + N / 2) % N - N / 2
        d = np.sqrt((dx / r) ** 2 + (dy / (r * rng.uniform(0.6, 1.0))) ** 2)
        k = np.clip(1 - d, 0, 1)
        h = h + 3.5 * np.sqrt(k)
        teinte_c = hexa(["#8a8174", "#6f685e", "#9a8f7e", "#5e574f"][rng.integers(0, 4)])
        c = np.where((k > 0)[..., None], teinte_c * (0.9 + 0.2 * k[..., None]), c)
    return finir(c, h, contraste=1.0, ao=(2.5, 0.15), cavite=0.25, portee=(4, 0.08))


def brins(graine, nb, longueur, carte, flux=None, vertical=False, largeur=(0.6, 1.6), z0=0.0, n=N, y_max=None):
    """Brins d'herbe effilés, z-buffer : renvoie (valeur 0..1, hauteur, masque)."""
    rng = np.random.default_rng(graine)
    val = np.zeros((n, n))
    h = np.full((n, n), -1e9)
    for _ in range(nb):
        x, y = rng.random(2) * n
        if vertical:
            y = rng.uniform(-4, y_max if y_max else 20)
            ang = np.pi / 2 + rng.normal(0, 0.18)
        else:
            ang = (flux[int(y) % n, int(x) % n] if flux is not None else 0) + rng.normal(0, 0.6)
        L = rng.uniform(*longueur)
        w0 = rng.uniform(*largeur)
        teinte = np.clip(carte[int(y) % n, int(x) % n] + rng.normal(0, 0.10), 0.05, 1)
        pas = int(L * 1.5) + 2
        for k in np.linspace(0, 1, pas):
            cx = x + np.cos(ang) * L * k
            cy = y + np.sin(ang) * L * k
            w = w0 * (1 - k) + 0.35
            z = z0 + 3.5 * k + rng.normal(0, 0.03)
            v = teinte * (0.45 + 0.6 * k)
            r = int(np.ceil(w))
            for ox in range(-r, r + 1):
                for oy in range(-r, r + 1):
                    if ox * ox + oy * oy > w * w + 0.25:
                        continue
                    px = int(round(cx + ox)) % n
                    py = int(round(cy + oy))
                    if vertical:
                        if py < 0 or py >= n:
                            continue
                    else:
                        py %= n
                    if z > h[py, px]:
                        h[py, px] = z
                        val[py, px] = v
    return val, h, h > -1e8


def herbe_valeurs(graine=61):
    """Dessus d'herbe en niveaux de gris légèrement chauds/froids (le jeu le teinte selon le biome)."""
    carte = 0.62 + 0.13 * bruit(graine, 1.7, fmin=3)
    flux = 2.0 * bruit(graine + 9, 2.6)
    v, h, m = brins(graine + 1, 2300, (6, 13), carte, flux)
    sol = 0.16 + 0.04 * bruit(graine + 3, 0.8)
    val = np.where(m, v, sol)
    hh = np.where(m, h, -1.0)
    return val, hh


def herbe_dessus(graine=61):
    val, h = herbe_valeurs(graine)
    s = ombrage(h, 0.6, (2.0, 0.22), 0.3)
    g = val * s
    chaud = lisse(-0.5, 1.2, bruit(graine + 20, 2.0, fmin=2.5))  # plaques plus sèches : un peu plus jaunes
    rgb = np.dstack([g * (1 + 0.10 * chaud), g * (1 + 0.03 * chaud), g * (1 - 0.10 * chaud)])
    return np.clip(rgb, 0, 1)


def herbe_cote(graine=71, terre_rgb=None):
    """Côté du bloc d'herbe : (terre ombrée, herbe en gris, masque de l'herbe)."""
    terre_rgb = terre(graine + 1) if terre_rgb is None else terre_rgb
    carte = 0.62 + 0.15 * bruit(graine + 2, 1.5, fmin=3)
    xx, yy = grille()
    prof = 12 + 5 * bande(graine + 3, 2, 12)[0]
    dense = yy < prof[None, :]
    vb, hb, mb = brins(graine + 4, 900, (7, 20), carte, vertical=True, largeur=(0.7, 1.5), y_max=14)
    vb2, hb2, mb2 = brins(graine + 5, 400, (4, 9), carte, vertical=True, largeur=(0.5, 1.0), y_max=10, z0=-2)
    fond = (0.30 + 0.08 * bruit(graine + 6, 0.8)) * dense
    val = np.where(mb, vb, np.where(mb2, vb2, fond))
    masque = (mb | mb2 | dense).astype(float)
    ombre = 1 - 0.45 * lisse(0, 3, yy - prof[None, :] + 4) * (1 - lisse(3, 14, yy - prof[None, :] - 4))
    return terre_rgb * ombre[..., None], np.dstack([val] * 3), masque


def chemin(graine=81):
    """Chemin de terre battue avec cailloux et pierres enfoncées."""
    rng = np.random.default_rng(graine)
    m = paves(graine, nb=34, joint=5.0, bombe=3.5)
    garder = rng.random(m["nb"]) < 0.45
    pierre = m["pierre"] * garder[m["id"]]
    c = couleurs_par_pierre(graine, m["nb"], ["#857864", "#76695a", "#91826c", "#6c6052"], 0.12)[m["id"]]
    c = surface_pierre(c, graine, taches=0.15)
    t = terre(graine + 5, "#6a5440", 40)
    tasse = 1 + 0.06 * bande(graine + 6, 2, 6, aniso=(1.0, 0.3))
    t = t * tasse[..., None]
    c = c * pierre[..., None] + t * (1 - pierre)[..., None]
    h = m["h"] * 0.8 * pierre + 0.4 * bruit(graine + 7, 1.6)
    return finir(c, h, ao=(2.5, 0.10), cavite=0.15)


BOIS = {
    "chene": ["#a37c4d", "#b08758", "#966f43", "#bb9363"],
    "chene_sombre": ["#4a3524", "#57402b", "#3f2d1f", "#5f4630"],
    "sapin": ["#7c5636", "#87603d", "#6f4c2f", "#936a44"],
    "bouleau": ["#c4ad86", "#b49c76", "#cdb892", "#a98f6a"],
}


def bois_fil(graine, tons, n=N, ecart=3.4, usure=0.35):
    """Bois au fil horizontal : (couleur, hauteur)."""
    rng = np.random.default_rng(graine)
    xx, yy = grille(n)
    w = 7 * bruit(graine, 2.6, aniso=(1.0, 0.10), n=n) + 2 * bruit(graine + 1, 2.0, aniso=(1.0, 0.25), n=n)
    phase = (yy + w) * 2 * np.pi / ecart
    ligne = 0.5 + 0.5 * np.sin(phase)
    tardif = lisse(0.72, 1.0, ligne)
    trainees = bruit(graine + 2, 1.6, aniso=(1.0, 0.06), n=n)
    fibres = bruit(graine + 3, 1.0, aniso=(1.0, 0.04), n=n)
    base = hexa(tons[rng.integers(0, len(tons))]) * rng.uniform(0.94, 1.06)
    c = np.broadcast_to(base, (n, n, 3)).copy()
    c = c * (1 - 0.20 * tardif[..., None])
    c = valeur(c, trainees, 0.09)
    c = valeur(c, fibres, 0.05)
    gris_ = hexa("#80776b")
    use = np.clip(usure * (0.7 + 0.5 * lisse(-1, 1.5, bruit(graine + 4, 2.0, n=n))), 0, 1)[..., None]
    c = c * (1 - use) + (gris_ * (c.mean(axis=2, keepdims=True) / gris_.mean())) * use
    h = 0.7 * tardif + 0.35 * fibres + 0.3 * trainees
    return c, h


def planches(graine=91, essence="chene", nb=4, usure=0.18):
    rng = np.random.default_rng(graine)
    tons = BOIS[essence]
    xx, yy = grille()
    lh = N // nb
    rang = (yy // lh).astype(int)
    yloc = (yy % lh) / lh
    dec = rng.uniform(0, N, nb)[rang]
    bout = rng.uniform(0.3, 0.8, nb)
    xr = ((xx + dec) % N) / N
    coupe = np.minimum(np.abs(xr - bout[rang]), 1 - np.abs(xr - bout[rang])) * N
    planche = rang * 2 + (xr > bout[rang])
    c = np.zeros((N, N, 3))
    h = np.zeros((N, N))
    for i in range(nb * 2):
        ci, hi = bois_fil(graine + 10 + i, tons, usure=usure)
        ci = ci * rng.uniform(0.9, 1.1)
        m = planche == i
        c[m] = ci[m]
        h[m] = hi[m]
    noeud = np.zeros((N, N))
    for _ in range(2):
        px, py = rng.random(2) * N
        dx = (xx - px + N / 2) % N - N / 2
        dy = (yy - py + N / 2) % N - N / 2
        d = np.sqrt((dx / 4.0) ** 2 + (dy / 2.4) ** 2)
        noeud = np.maximum(noeud, np.clip(1 - d, 0, 1))
    c = c * (1 - 0.5 * noeud[..., None])
    joint = np.clip(lisse(0.05, 0.0, yloc) + lisse(0.95, 1.0, yloc) + lisse(1.4, 0.0, coupe), 0, 1)
    h = h - 4 * joint
    c = c * (1 - 0.55 * joint)[..., None]
    for r in range(nb):  # clous aux extrémités des planches
        for xc in (bout[r] * N - 5, bout[r] * N + 5):
            px = (xc - rng.uniform(0, 0) - (dec[r * lh] if False else 0))
            px = ((bout[r] * N - dec[r * lh]) % N + (5 if xc > bout[r] * N else -5)) % N
            py = r * lh + lh / 2 + rng.uniform(-3, 3)
            d = np.hypot((xx - px + N / 2) % N - N / 2, yy - py)
            k = lisse(2.0, 0.8, d)
            c = c * (1 - k[..., None]) + hexa("#3b3835") * k[..., None]
            h = h + 0.8 * k
    return finir(c, h, contraste=0.9, ao=(2.0, 0.15), cavite=0.2, portee=(3, 0.08))


def ecorce(graine=101, tons=("#5d4a38", "#6e5a45", "#4c3c2e"), plaques=46):
    """Écorce fissurée : plaques allongées séparées de crevasses."""
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    wx, wy = deformer(xx, yy, 3.0, graine)
    pts = germes(plaques, graine + 1, ecart=7)
    idx, d1, d2, dx, dy = voronoi(pts, wx, wy, metrique=(1.0, 0.28))
    bord = (d2 - d1) / 2
    plaque = lisse(0.4, 3.5, bord)
    fibres = bruit(graine + 2, 1.3, aniso=(0.08, 1.0))
    h = 5.0 * np.sqrt(np.clip(bord / 5, 0, 1)) + 0.6 * fibres + 0.5 * bruit(graine + 3, 1.8) \
        + rng.uniform(-1, 1, len(pts))[idx]
    base = np.array([hexa(tons[i]) for i in rng.integers(0, len(tons), len(pts))])[idx]
    c = base * (0.55 + 0.45 * plaque[..., None])
    c = valeur(c, fibres, 0.10)
    c = valeur(c, bruit(graine + 4, 1.6), 0.08)
    c = lichen(c, graine + 6, 0.35, "#8c8c70")
    return finir(c, h, contraste=1.0, ao=(2.5, 0.22), cavite=0.3, portee=(4, 0.10))


def cernes(graine=111, ecorce_rgb=None, tons=("#a88a63", "#94764f")):
    xx, yy = grille()
    cx = cy = N / 2 - 0.5
    ang = np.arctan2(yy - cy, xx - cx)
    r = np.hypot(xx - cx, yy - cy) * (1 + 0.05 * np.sin(ang * 2 + 1) + 0.03 * np.sin(ang * 5))
    r2 = r + 2.0 * bruit(graine, 2.4)
    larg = 4.6 + 1.6 * np.sin(r2 * 0.11)  # cernes plus ou moins larges selon les années
    ligne = lisse(0.55, 1.0, 0.5 + 0.5 * np.sin(2 * np.pi * r2 / larg))
    c = hexa(tons[0]) * (1 - 0.22 * ligne[..., None]) * (0.9 + 0.12 * lisse(55, 5, r)[..., None])
    coeur = lisse(10, 2, r)
    c = c * (1 - 0.15 * coeur[..., None])
    c = valeur(c, bruit(graine + 2, 1.0), 0.04)
    scie = 0.5 + 0.5 * np.sin((xx * 0.8 + yy * 0.3) * 0.9 + 2 * bruit(graine + 5, 2.0))
    c = valeur(c, scie - 0.5, 0.05)
    fente = np.zeros((N, N))
    for a0 in (0.7,):
        da = np.abs(((ang - a0 + np.pi) % (2 * np.pi)) - np.pi) * r
        fente = np.maximum(fente, lisse(1.2, 0, da) * lisse(14, 22, r) * lisse(52, 40, r))
    c = c * (1 - 0.5 * fente[..., None])
    h = -0.4 * ligne - 2 * fente + 0.3 * scie
    eco = ecorce_rgb if ecorce_rgb is not None else ecorce(graine + 3)
    bord = np.maximum(np.abs(xx - cx), np.abs(yy - cy))
    m = lisse(N / 2 - 9, N / 2 - 6.5, bord + 1.5 * bruit(graine + 6, 1.5))[..., None]
    aubier = lisse(N / 2 - 16, N / 2 - 9, bord)[..., None] * (1 - m)
    c = c * (1 - 0.12 * aubier) + hexa("#c2a57a") * 0.12 * aubier
    c = c * (1 - m) + eco * m
    h = h + 2.5 * m[..., 0]
    return finir(c, h, contraste=0.8, ao=(2, 0.12), cavite=0.2, portee=(3, 0.06))


def feuillage(graine=121, nb=520, taille=(4.0, 8.0), carte=None, couleurs=None):
    """Feuilles en ovales orientés, ajourées. couleurs=None : niveaux de gris (teinte du biome)."""
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    alpha = np.zeros((N, N))
    val = np.zeros((N, N, 3))
    hh = np.full((N, N), -1e9)
    for i in range(nb):
        px, py = rng.random(2) * N
        L = rng.uniform(*taille)
        W = L * rng.uniform(0.38, 0.55)
        a = rng.uniform(0, np.pi)
        x0, x1 = int(px - L - 1), int(px + L + 2)
        y0, y1 = int(py - L - 1), int(py + L + 2)
        ys = np.arange(y0, y1) % N
        xs = np.arange(x0, x1) % N
        gx, gy = np.meshgrid(np.arange(x0, x1) - px, np.arange(y0, y1) - py)
        u = gx * np.cos(a) + gy * np.sin(a)
        v = -gx * np.sin(a) + gy * np.cos(a)
        d = (u / L) ** 2 + (v / W) ** 2
        dedans = (np.abs(u) < L) & (np.abs(v) / W < np.clip(1 - (u / L) ** 2, 0, 1) ** 0.8)
        z = i / nb * 3 + (1 - d) * 1.2
        sub = hh[np.ix_(ys, xs)]
        maj = dedans & (z > sub)
        if couleurs is None:
            t = np.clip(0.55 + rng.normal(0, 0.12) + 0.12 * carte[int(py) % N, int(px) % N] if carte is not None
                        else 0.55 + rng.normal(0, 0.12), 0.2, 0.95)
            col = np.array([t, t, t])
        else:
            col = hexa(couleurs[rng.integers(0, len(couleurs))]) * rng.uniform(0.85, 1.12)
        nerv = lisse(0.12, 0.0, np.abs(v / W))
        shade = (0.8 + 0.3 * (u / L) * -np.sign(np.cos(a) + 1e-3) * 0.3 + 0.2 * (1 - d))[..., None] * (1 - 0.12 * nerv[..., None])
        bloc = val[np.ix_(ys, xs)]
        bloc[maj] = (col * shade)[maj]
        val[np.ix_(ys, xs)] = bloc
        sub[maj] = z[maj]
        hh[np.ix_(ys, xs)] = sub
        al = alpha[np.ix_(ys, xs)]
        al[dedans] = 1
        alpha[np.ix_(ys, xs)] = al
    hh = np.where(alpha > 0, hh, hh[alpha > 0].min() - 1)
    prof = (hh - hh.min()) / (hh.max() - hh.min() + 1e-9)
    val = val * (0.38 + 0.7 * prof[..., None])
    return np.clip(val, 0, 1), alpha


def domes(graine, touffes, rayon):
    """Champ de dômes raccordables (hauteur 0..~1) : la forme des touffes de feuillage."""
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    dome = np.zeros((N, N))
    for _ in range(touffes):
        cx, cy = rng.random(2) * N
        r = rng.uniform(*rayon)
        dx = (xx - cx + N / 2) % N - N / 2
        dy = (yy - cy + N / 2) % N - N / 2
        dome = np.maximum(dome, np.sqrt(np.clip(1 - (dx ** 2 + dy ** 2) / r ** 2, 0, 1)) * rng.uniform(0.85, 1.15))
    return dome


def aiguilles_touffes(graine=341, nb=420, touffes=13, rayon=(16.0, 24.0), trous=0.14):
    """Rameaux d'épicéa regroupés en touffes éclairées, creux sombres et quelques trous."""
    c, a = aiguilles(graine, nb)
    dome = domes(graine + 50, touffes, rayon)
    v = np.where(a > 0, c[..., 0], 0.30 + 0.06 * bruit(graine + 51, 1.0))
    s = ombrage(5.0 * dome + 0.8 * a, 1.1, (3.0, 0.10), 0.3)
    v = v * s * (0.42 + 0.66 * dome)
    creux = 1 - lisse(0.0, 0.35, dome)
    alpha = np.where((creux > 1 - trous) & (a == 0), 0.0, 1.0)
    return np.clip(np.dstack([v] * 3), 0, 1), alpha


def feuillage_touffes(graine=121, touffes=12, rayon=(16.0, 24.0), taille=(3.5, 6.5), nb=900, trous=0.22,
                      couleurs=None):
    """Feuillage en touffes : des bouquets bombés éclairés en haut à gauche, faits de petites feuilles ovales,
    séparés par des creux sombres où s'ouvrent quelques trous. Plus lisible que des feuilles semées au hasard."""
    dome = domes(graine, touffes, rayon)
    rng = np.random.default_rng(graine + 1)
    # feuilles posées sur les dômes (z-buffer), les plus hautes devant
    val = np.zeros((N, N))
    hh = np.full((N, N), -1e9)
    pose = 0
    essais = 0
    while pose < nb and essais < nb * 20:
        essais += 1
        px, py = rng.random(2) * N
        d0 = dome[int(py) % N, int(px) % N]
        if d0 < 0.12 and rng.random() > 0.15:
            continue
        pose += 1
        L = rng.uniform(*taille)
        W = L * rng.uniform(0.42, 0.6)
        a = rng.uniform(0, np.pi)
        x0, x1 = int(px - L - 1), int(px + L + 2)
        y0, y1 = int(py - L - 1), int(py + L + 2)
        ys = np.arange(y0, y1) % N
        xs = np.arange(x0, x1) % N
        gx, gy = np.meshgrid(np.arange(x0, x1) - px, np.arange(y0, y1) - py)
        u = gx * np.cos(a) + gy * np.sin(a)
        v = -gx * np.sin(a) + gy * np.cos(a)
        dedans = (np.abs(u) < L) & (np.abs(v) / W < np.clip(1 - (u / L) ** 2, 0, 1) ** 0.7)
        bombe = np.sqrt(np.clip(1 - (u / L) ** 2 - (v / W) ** 2, 0, 1))
        z = 6.0 * d0 + 1.2 * bombe + rng.normal(0, 0.15)
        sub = hh[np.ix_(ys, xs)]
        maj = dedans & (z > sub)
        ton = np.clip(0.62 + rng.normal(0, 0.07), 0.4, 0.85)
        nerv = lisse(0.16, 0.0, np.abs(v / W)) * (np.abs(u) < 0.8 * L)
        bloc = val[np.ix_(ys, xs)]
        bloc[maj] = (ton * (1 - 0.10 * nerv))[maj]
        val[np.ix_(ys, xs)] = bloc
        sub[maj] = z[maj]
        hh[np.ix_(ys, xs)] = sub
    couvert = hh > -1e8
    fond = 6.0 * dome - 1.5
    h = np.where(couvert, hh, fond)
    s = ombrage(h, 1.25, (3.0, 0.10), 0.35)
    prof = np.clip(dome, 0, 1)
    v = np.where(couvert, val, 0.34 + 0.08 * bruit(graine + 5, 1.0)) * s * (0.40 + 0.70 * prof)
    # trous : dans les creux les plus profonds entre les touffes
    creux = (1 - lisse(0.0, 0.35, dome)) * (0.6 + 0.4 * (bruit(graine + 3, 1.2) > 0))
    alpha = np.where(creux > 1 - trous, 0.0, 1.0)
    if couleurs is None:
        rgb = np.dstack([v, v, v])
    else:
        teinte = hexa(couleurs[0])
        rgb = v[..., None] * teinte[None, None, :] / max(teinte.mean(), 1e-6)
    return np.clip(rgb, 0, 1), alpha


# ---------------------------------------------------------------------------------------------- construction

def torchis(graine=131, teinte="#d9cfb8"):
    c = np.broadcast_to(hexa(teinte), (N, N, 3)).copy()
    c = valeur(c, bruit(graine, 1.9), 0.05)
    c = valeur(c, bruit(graine + 1, 0.8), 0.03)
    sal = lisse(1.0, 2.4, bruit(graine + 2, 1.6) + 0.6 * bruit(graine + 3, 2.4))
    c = c * (1 - 0.10 * sal[..., None]) + hexa("#a89878") * 0.08 * sal[..., None]
    h = 1.0 * bruit(graine + 4, 1.7) + 0.4 * bruit(graine + 5, 1.0)
    f = fissure(graine + 6) * 0.6
    h = h - 1.5 * f
    c = c * (1 - 0.18 * f[..., None])
    ecaille = lisse(2.0, 2.5, bruit(graine + 7, 1.3))  # enduit tombé : on voit la pierre dessous
    c = c * (1 - ecaille[..., None]) + mur_moellons(graine + 8) * ecaille[..., None] * 0.9
    h = h - 2.5 * ecaille
    return finir(c, h, contraste=0.7, ao=(2.5, 0.12), cavite=0.2, portee=(4, 0.07))


def poutre(graine, axe="h"):
    c, h = bois_fil(graine, BOIS["chene_sombre"], usure=0.25)
    if axe == "v":
        c, h = np.transpose(c, (1, 0, 2)), h.T
    elif axe == "d":
        from scipy import ndimage
        xx, yy = grille()
        u, v = (xx + yy) / np.sqrt(2), (yy - xx) / np.sqrt(2)
        c = np.dstack([ndimage.map_coordinates(c[..., k], [v % N, u % N], order=1, mode="wrap") for k in range(3)])
        h = ndimage.map_coordinates(h, [v % N, u % N], order=1, mode="wrap")
    elif axe == "a":
        from scipy import ndimage
        xx, yy = grille()
        u, v = (xx - yy) / np.sqrt(2), (yy + xx) / np.sqrt(2)
        c = np.dstack([ndimage.map_coordinates(c[..., k], [v % N, u % N], order=1, mode="wrap") for k in range(3)])
        h = ndimage.map_coordinates(h, [v % N, u % N], order=1, mode="wrap")
    return c, h


def colombage(graine=141, motif="cadre"):
    """Torchis encadré de poutres de chêne sombre (pans de bois)."""
    xx, yy = grille()
    fond = torchis(graine)
    e = 13
    zones = []
    if motif in ("croix", "diagonale"):
        zones.append(((np.abs(xx - yy) < e * 0.72), "d"))
    if motif == "croix":
        zones.append(((np.abs(xx + yy - (N - 1)) < e * 0.72), "a"))
    zones.append((((xx < e) | (xx >= N - e)), "v"))
    zones.append((((yy < e) | (yy >= N - e)), "h"))
    c = fond.copy()
    bois = np.zeros((N, N), bool)
    hb = np.zeros((N, N))
    cb = np.zeros((N, N, 3))
    for i, (m, axe) in enumerate(zones):
        ci, hi = poutre(graine + 10 + i, axe)
        cb[m] = ci[m]
        hb[m] = hi[m] + 3
        bois |= m
    lb = finir(cb, hb, contraste=0.9, ao=(2.0, 0.12), cavite=0.2, portee=None)
    ombre = flou(bois.astype(float), 2.2)
    c = np.where(bois[..., None], lb, c * (1 - 0.4 * ombre[..., None]))
    return c


def bardeaux(graine=151, tons=("#6a4b35", "#5e4230", "#76563d", "#553b2b")):
    """Toit de bardeaux de bois (rangs qui se chevauchent, bas des rangs dans l'ombre)."""
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    rangs = _rangs(rng, N, 14, 18)
    cum = np.concatenate([[0], np.cumsum(rangs)])
    r = np.clip(np.searchsorted(cum, yy, side="right") - 1, 0, len(rangs) - 1)
    yloc = (yy - cum[r]) / np.array(rangs)[r]
    c = np.zeros((N, N, 3))
    h = np.zeros((N, N))
    fente = np.zeros((N, N))
    ident = np.zeros((N, N), int)
    compte = 0
    for i in range(len(rangs)):
        m = r == i
        lg = _rangs(rng, N, 10, 24)
        cl = np.concatenate([[0], np.cumsum(lg)])
        dec = rng.uniform(0, N)
        xl = (xx[m] - dec) % N
        s = np.clip(np.searchsorted(cl, xl, side="right") - 1, 0, len(lg) - 1)
        xr = (xl - cl[s]) / np.array(lg)[s]
        fente[m] = np.maximum(lisse(0.9 / np.array(lg)[s] * 1.5, 0, xr), lisse(1 - 1.5 / np.array(lg)[s], 1, xr))
        ident[m] = compte + s
        decal = rng.uniform(-1.5, 1.5, len(lg))[s]
        yloc[m] = np.clip(yloc[m] + decal / rangs[i], 0, 1)
        compte += len(lg)
    base = np.array([hexa(tons[i]) for i in rng.integers(0, len(tons), compte)]) * rng.uniform(0.9, 1.1, (compte, 1))
    c = base[ident]
    fil = bruit(graine + 1, 1.3, aniso=(0.07, 1.0))
    c = valeur(c, fil, 0.14)
    c = valeur(c, bruit(graine + 2, 1.7), 0.08)
    h = 3.2 * yloc + 0.5 * fil - 2.5 * fente
    haut = lisse(0.35, 0.0, yloc)  # haut du rang caché sous le rang du dessus : ombre
    c = c * (1 - 0.55 * haut[..., None]) * (1 - 0.5 * fente[..., None])
    c = lichen(c, graine + 3, 0.3, "#707052")
    c, h = mousse(c, h, graine + 4, 0.12, lisse(0.5, 0.0, yloc))
    return finir(c, h, contraste=0.9, ao=(2.0, 0.15), cavite=0.2, portee=(5, 0.12))


def _rangs(rng, total, mini, maxi):
    from maconnerie import _partage
    return _partage(rng, total, mini, maxi)


def porte(graine=161):
    """Porte de planches verticales à pentures de fer."""
    c, h = bois_fil(graine, BOIS["chene_sombre"], usure=0.3)
    c, h = np.transpose(c, (1, 0, 2)).copy(), h.T.copy()
    xx, yy = grille()
    lame = (xx // 21.34).astype(int)
    xr = (xx % 21.34) / 21.34
    joint = lisse(0.06, 0, xr) + lisse(0.94, 1, xr)
    c = c * (1 - 0.5 * joint[..., None]) * (1 + 0.06 * ((lame * 37) % 5 - 2) / 2)[..., None]
    h = h - 3 * joint
    fer = np.zeros((N, N))
    for y0 in (22, 98):
        fer = np.maximum(fer, ((yy > y0) & (yy < y0 + 9) & (xx > 4) & (xx < 112)).astype(float))
    fer = flou(fer, 0.5)
    cf = np.broadcast_to(hexa("#3b3a38"), (N, N, 3)) * (1 + 0.15 * bruit(graine + 3, 1.2))[..., None]
    rouille = lisse(0.8, 1.8, bruit(graine + 4, 1.6))
    cf = cf * (1 - 0.4 * rouille[..., None]) + hexa("#6b4026") * 0.4 * rouille[..., None]
    c = c * (1 - fer[..., None]) + cf * fer[..., None]
    h = h + 2.5 * fer
    for y0 in (26.5, 102.5):
        for x0 in (14, 40, 66, 92):
            d = np.hypot(xx - x0, yy - y0)
            k = lisse(2.4, 1.0, d)
            h = h + 1.5 * k
    poignee = lisse(4, 2.5, np.hypot(xx - 100, yy - 64))
    c = c * (1 - poignee[..., None]) + hexa("#2e2d2b") * poignee[..., None]
    h = h + 2 * poignee
    return finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2, portee=(4, 0.12))


def fenetre(graine=171):
    """Fenêtre à petits carreaux dans un pan de bois."""
    xx, yy = grille()
    fond = colombage(graine, "cadre")
    cadre = (xx > 30) & (xx < 98) & (yy > 26) & (yy < 104)
    vitre = (xx > 38) & (xx < 90) & (yy > 34) & (yy < 96)
    croisillon = ((np.abs((xx - 38) % 17.33 - 8.66) > 7.6) | (np.abs((yy - 34) % 15.5 - 7.75) > 6.8)) & vitre
    ci, hi = poutre(graine + 5, "h")
    lb = finir(ci, hi + 3, 0.9, (2, 0.12), 0.2, None)
    verre = np.broadcast_to(hexa("#2c3a40"), (N, N, 3)) * (1 + 0.25 * bruit(graine + 6, 2.2))[..., None]
    reflet = lisse(0.4, 1.0, bruit(graine + 7, 2.6, aniso=(1.0, 1.0))) * 0.25
    verre = verre + reflet[..., None] * hexa("#9fb4bb")
    plomb = np.broadcast_to(hexa("#2a2a2a"), (N, N, 3))
    c = fond.copy()
    c[cadre] = lb[cadre]
    c[vitre] = verre[vitre]
    c[croisillon] = plomb[croisillon]
    ombre = flou((cadre & ~vitre).astype(float), 1.5)
    c[vitre & ~croisillon] = (c * (1 - 0.4 * ombre[..., None]))[vitre & ~croisillon]
    return c


# ================================================================================ roches et sols supplémentaires

def brillance(h, masque, force=0.6, puissance=18):
    """Reflets spéculaires (métaux, cristaux) : renvoie un ajout de lumière 0..1."""
    from base import normales, LUMIERE
    n = normales(flou(h, 0.6))
    demi = LUMIERE + np.array([0, 0, 1.0])
    demi = demi / np.linalg.norm(demi)
    s = np.clip(np.einsum("ijk,k->ij", n, demi), 0, 1) ** puissance
    return s * masque * force


def ardoise(graine=201, tons=("#4b4b52", "#55555c", "#414147"), dessus=False):
    """Ardoise des profondeurs (deepslate) : roche sombre feuilletée."""
    c = np.broadcast_to(hexa(tons[0]), (N, N, 3)).copy()
    m = lisse(-0.3, 0.9, bruit(graine, 2.0, aniso=(4.0, 1.0) if not dessus else (1, 1), fmin=1.5))[..., None]
    c = c * (1 - m) + hexa(tons[1]) * m
    if dessus:
        f = facettes(graine + 1, 50, 0.2, 1.0)
        h = 2.0 * bruit(graine + 2, 2.2) + 1.2 * f + 0.3 * bruit(graine + 3, 1.2)
    else:
        feuillets = bande(graine + 1, 5, 18, aniso=(9.0, 1.0))
        h = 1.6 * feuillets + 1.8 * bruit(graine + 2, 2.2, aniso=(3.0, 1.0)) + 0.25 * bruit(graine + 3, 1.4)
        c = valeur(c, feuillets, 0.06)
    c = valeur(c, bruit(graine + 4, 0.8), 0.05)
    f = fissure(graine + 5) * lisse(0.3, 1.0, bruit(graine + 6, 2.0))
    h = h - 2 * f
    c = c * (1 - 0.25 * f[..., None])
    return finir(c, h, contraste=0.9, ao=(3, 0.1), cavite=0.2)


def roche_grenue(graine, fond, grains, densite=0.35, taille=1.0, relief=1.0, nb=420):
    """Granite, diorite, andésite : mosaïque de cristaux. grains = minéraux (couleurs) mêlés au fond."""
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    wx, wy = deformer(xx, yy, 1.2, graine + 1)
    pts = rng.random((int(nb / taille), 2)) * N
    idx, d1, d2, dx, dy = voronoi(pts, wx, wy)
    tons = [fond] * max(1, int(len(grains) * (1 - densite) / max(densite, 0.05))) + list(grains)
    cols = np.array([hexa(tons[i]) for i in rng.integers(0, len(tons), len(pts))]) * rng.uniform(0.9, 1.1, (len(pts), 1))
    c = cols[idx]
    c = valeur(c, bruit(graine, 1.9, fmin=2), 0.06)
    c = valeur(c, bruit(graine + 2, 0.8), 0.04)
    joint = lisse(0.8, 0.0, d2 - d1)
    c = c * (1 - 0.12 * joint[..., None])
    h = relief * (2.2 * bruit(graine + 3, 2.4) + 0.8 * facettes(graine + 4, 30, 0.14, 1.5) + 0.4 * rng.uniform(-1, 1, len(pts))[idx]
                  - 0.4 * joint)
    return finir(c, h, contraste=0.9, ao=(3, 0.08), cavite=0.15)


def gravier(graine=211):
    m = paves(graine, nb=110, joint=1.6, bombe=3.2)
    tons = ["#8a8379", "#6f6a64", "#9b9386", "#5d5852", "#857b6e", "#a39b8e", "#76706a", "#6b6258"]
    c = couleurs_par_pierre(graine, m["nb"], tons, 0.12)[m["id"]]
    c = surface_pierre(c, graine, taches=0.15, grain=0.05, marbre=0.06)
    fond = np.broadcast_to(hexa("#4f4a44"), (N, N, 3)) * (1 + 0.2 * bruit(graine + 3, 0.6))[..., None]
    c = c * m["pierre"][..., None] + fond * (1 - m["pierre"])[..., None]
    return finir(c, m["h"] * 0.8, contraste=1.0, ao=(2, 0.2), cavite=0.3, portee=(3, 0.1))


def sable(graine=221, teinte="#d6c39a", rides=0.3):
    c = np.broadcast_to(hexa(teinte), (N, N, 3)).copy()
    c = valeur(c, bruit(graine, 1.9, fmin=2), 0.05)
    grains = bruit(graine + 1, 0.3)
    c = valeur(c, grains, 0.07)
    sombre = lisse(1.6, 2.3, bruit(graine + 2, 0.5))
    c = c * (1 - 0.25 * sombre[..., None])
    xx, yy = grille()
    w = 9 * bruit(graine + 3, 2.6, aniso=(3.0, 1.0))
    r = np.sin((yy + w) * 2 * np.pi / 32) * rides
    h = r + 0.4 * bruit(graine + 4, 1.4) + 0.25 * grains
    return finir(c, h, contraste=0.8, ao=(2, 0.05), cavite=0.1, portee=None)


def briques(graine=231, tons=("#8e4a36", "#9c5640", "#7d3f2f", "#a35f45", "#86473a", "#734034"), mortier_t="#a79f92"):
    m = appareil(graine, (16, 16), (32, 32), joint=3.0, joint_var=0.5, arrondi=(1.0, 2.0), biseau=(1.5, 2.5),
                 deform=0.8, bombe=(1.5, 2.5))
    c = couleurs_par_pierre(graine, m["nb"], list(tons), 0.10)[m["id"]]
    c = valeur(c, bruit(graine + 1, 1.5), 0.08)
    c = valeur(c, bruit(graine + 2, 0.7), 0.07)
    brule = lisse(1.2, 2.2, bruit(graine + 3, 1.6))
    c = c * (1 - 0.35 * brule[..., None])
    c = c * (1 - 0.12 * lisse(3, 0, m["bord"]))[..., None]
    c = c * m["pierre"][..., None] + mortier(graine + 4, mortier_t) * (1 - m["pierre"])[..., None]
    return finir(c, m["h"], contraste=0.9, ao=(2.5, 0.14), cavite=0.2)


def pierre_lisse(graine=241):
    """Dalle de pierre polie (smooth_stone) : grandes surfaces planes, liseré."""
    c = np.broadcast_to(hexa("#9a958d"), (N, N, 3)).copy()
    c = valeur(c, bruit(graine, 2.0, fmin=2), 0.05)
    c = valeur(c, bruit(graine + 1, 0.8), 0.03)
    xx, yy = grille()
    bord = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy))
    h = 2 * lisse(0, 5, bord) + 0.25 * bruit(graine + 2, 1.6)
    return finir(c, h, contraste=0.8, ao=(2, 0.1), cavite=0.1, portee=None)


def pierre_sculptee(graine=251):
    """Pierre taillée sculptée (chiseled_stone_bricks) : cadre mouluré et rosace."""
    xx, yy = grille()
    cx = cy = N / 2 - 0.5
    bord = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy))
    r = np.hypot(xx - cx, yy - cy)
    ang = np.arctan2(yy - cy, xx - cx)
    h = 3 * lisse(2, 6, bord) - 2.5 * lisse(14, 16, bord) * lisse(22, 20, bord) \
        + 3 * lisse(38, 30, r) * (0.6 + 0.4 * np.cos(ang * 8)) * lisse(6, 10, r) + 2 * lisse(7, 4, r)
    h = h + 0.8 * bruit(graine, 2.0) + 0.2 * bruit(graine + 1, 1.2)
    c = np.broadcast_to(hexa("#8c877e"), (N, N, 3)).copy()
    c = surface_pierre(c, graine + 2, taches=0.15, grain=0.06, marbre=0.08)
    c = lichen(c, graine + 3, 0.2)
    return finir(c, h, contraste=1.0, ao=(3, 0.18), cavite=0.25)


def neige(graine=261):
    c = np.broadcast_to(hexa("#eef2f6"), (N, N, 3)).copy()
    h = 1.4 * bruit(graine, 2.5, fmin=1.5) + 0.15 * bruit(graine + 1, 1.0)
    c = valeur(c, bruit(graine + 2, 1.2), 0.015)
    s = finir(c, h, contraste=0.45, ao=(4, 0.04), cavite=0.0, portee=None)
    eclat = lisse(2.8, 3.4, bruit(graine + 3, 0.2))
    s = s * (1 - 0.06 * lisse(0, 1, -h)[..., None]) + np.array([0.0, 0.02, 0.05]) * lisse(0, 2, -h)[..., None]
    return np.clip(s + eclat[..., None] * 0.15, 0, 1)


def glace_tassee(graine=271):
    xx, yy = grille()
    pts = germes(14, graine)
    idx, d1, d2, dx, dy = voronoi(pts, *deformer(xx, yy, 4, graine + 1))
    rng = np.random.default_rng(graine)
    c = np.array([hexa(t) for t in ("#9cc0e6", "#a9c9ea", "#8db4de", "#b6d2ee")])[rng.integers(0, 4, len(pts))][idx]
    c = valeur(c, bruit(graine + 2, 1.8), 0.06)
    fente = lisse(1.2, 0, d2 - d1)
    bulle = lisse(2.4, 3.0, bruit(graine + 3, 0.5))
    c = c * (1 - 0.18 * fente[..., None]) + bulle[..., None] * 0.12
    h = 1.2 * bruit(graine + 4, 2.2) - 1.5 * fente
    s = finir(c, h, contraste=0.8, ao=(3, 0.05), cavite=0.1, portee=None)
    return np.clip(s + brillance(h, 1.0, 0.25, 30)[..., None], 0, 1)


def basalte(graine=281, dessus=False):
    xx, yy = grille()
    if dessus:
        pts = germes(9, graine, ecart=34)
        idx, d1, d2, dx, dy = voronoi(pts, xx, yy)
        bord = (d2 - d1) / 2
        h = 3 * lisse(0, 4, bord) + 0.8 * bruit(graine + 1, 1.8) + 0.3 * bruit(graine + 2, 1.0)
        c = np.broadcast_to(hexa("#4a4846"), (N, N, 3)) * (1 - 0.4 * lisse(2, 0, bord))[..., None]
    else:
        colonnes = bande(graine, 3, 10, aniso=(1.0, 14.0))
        stries = bruit(graine + 1, 1.2, aniso=(1.0, 14.0))
        h = 2.5 * colonnes + 0.6 * stries + 0.4 * bruit(graine + 2, 1.6)
        c = np.broadcast_to(hexa("#4f4d4b"), (N, N, 3)).copy()
        c = valeur(c, stries, 0.08)
    c = valeur(c, bruit(graine + 3, 0.8), 0.06)
    return finir(c, h, contraste=1.0, ao=(2.5, 0.12), cavite=0.25)


def terre_labouree(graine=291, humide=False):
    xx, yy = grille()
    t = terre(graine, "#4a3627" if humide else "#6a4e37", 10)
    sillon = 0.5 + 0.5 * np.cos((yy + 2 * bruit(graine + 1, 2.2, aniso=(0.3, 1.0))) * 2 * np.pi / 32)
    h = 4 * sillon + 0.8 * bruit(graine + 2, 1.4)
    c = t * (0.78 + 0.3 * sillon[..., None])
    if humide:
        c = c * 0.85
    return finir(c, h, contraste=1.0, ao=(3, 0.12), cavite=0.2, portee=(5, 0.08))


# ================================================================================ minerais

STYLES_MINERAI = {
    # nom : (couleurs, éclat, facettes, nombre de grains, halo)
    "charbon": (["#1e1d1c", "#2a2826", "#141312", "#33302c"], 0.55, 0.35, 70, None),
    "fer": (["#c79a7a", "#b58466", "#d8ae8f", "#a06d50"], 0.25, 0.20, 55, "#8a5a3a"),
    "cuivre": (["#c4774f", "#a65f3e", "#5fa48c", "#7ab89c", "#d48a5c"], 0.4, 0.2, 55, "#4f8a74"),
    "or": (["#e8c24a", "#d4a83a", "#f2d66a", "#b98d2c"], 0.9, 0.3, 45, None),
    "redstone": (["#b81d17", "#d62a1f", "#8f1612", "#e8453a"], 0.6, 0.35, 60, "#6e1d18"),
    "lapis": (["#2a4fa8", "#1f3d8c", "#3a63c4", "#163070"], 0.35, 0.3, 50, None),
    "diamant": (["#7ae2dc", "#5bcfc8", "#a6f0ea", "#3fb3ad"], 1.0, 0.6, 35, None),
    "emeraude": (["#2fbf5a", "#1f9a45", "#52d97a", "#157a35"], 1.0, 0.6, 25, None),
    "etain": (["#3b322c", "#4a3f37", "#5c4f44", "#2d2622"], 0.6, 0.35, 55, None),
    "argent": (["#c9cdd2", "#aeb3ba", "#e2e5e8", "#8f949b"], 1.0, 0.25, 45, None),
    "fer_gele": (["#a9c8e0", "#8fb3d1", "#d0e3f1", "#7097b8"], 0.9, 0.3, 50, "#9cbad6"),
    "nocturnite": (["#2a2140", "#3d2f5e", "#5b4590", "#1b1528"], 0.9, 0.35, 50, "#2b2340"),
    "fer_volcanique": (["#5a1e14", "#8e2c17", "#c4471d", "#2c1410"], 0.5, 0.3, 55, "#3a1a12"),
    "givre": (["#bfe6f7", "#9fd6f0", "#e3f5fc", "#7cc3e6"], 1.0, 0.6, 30, None),
    "ether": (["#a77be8", "#8a5bd6", "#c9a6f5", "#6b3fb8"], 1.0, 0.6, 30, None),
    "soufre": (["#e8d43a", "#d4be2a", "#f2e46a", "#b8a020"], 0.35, 0.45, 60, "#9c8a2a"),
    "mithril": (["#c2d0e2", "#a6b8d0", "#e2ecf6", "#8498b4"], 1.0, 0.35, 40, "#9ab0cc"),
    "adamantite": (["#8e2a2a", "#6a1c1c", "#b4463a", "#4a1212"], 0.75, 0.4, 35, "#5a1a1a"),
}


def minerai(style, base_rgb, graine=301, amas=4):
    """Gisement sur une roche : grains groupés en amas, en relief, avec reflets."""
    couleurs, eclat, facette, nb, halo = STYLES_MINERAI[style]
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    champ = np.zeros((N, N))
    for _ in range(amas):
        px, py = rng.random(2) * N
        r = rng.uniform(10, 18)
        dx = (xx - px + N / 2) % N - N / 2
        dy = (yy - py + N / 2) % N - N / 2
        champ = np.maximum(champ, np.exp(-(dx ** 2 + dy ** 2) / (2 * r * r)))
    champ = champ + 0.12 * bruit(graine + 1, 1.8)
    pts = []
    while len(pts) < nb:
        p = rng.random(2) * N
        if champ[int(p[1]) % N, int(p[0]) % N] > rng.uniform(0.25, 0.9):
            pts.append(p)
    pts = np.array(pts)
    wx, wy = deformer(xx, yy, 1.5, graine + 2)
    idx, d1, d2, dx, dy = voronoi(pts, wx, wy)
    taille = rng.uniform(2.5, 5.5, len(pts))
    dans = d1 < taille[idx] * (1 + 0.25 * bruit(graine + 3, 1.6))
    bord = (d2 - d1) / 2
    grain = (dans & (bord > 0.6)).astype(float)
    grain = flou(grain, 0.5)
    col = np.array([hexa(couleurs[i]) for i in rng.integers(0, len(couleurs), len(pts))])[idx]
    col = valeur(col, bruit(graine + 4, 0.9), 0.10)
    h_g = 2.5 * np.sqrt(np.clip(1 - d1 / taille[idx], 0, 1)) + facette * 6 * facettes(graine + 5, 160, 0.3, 0.6)
    base = base_rgb.copy()
    if halo:
        k = lisse(0.15, 0.6, champ)[..., None] * 0.35
        base = base * (1 - k) + hexa(halo) * k * (base.mean(axis=2, keepdims=True) / hexa(halo).mean())
    creux = lisse(0.3, 0.7, champ) * (1 - grain)  # la roche est un peu creusée autour du gisement
    c = base * (1 - 0.15 * creux[..., None])
    c = c * (1 - grain[..., None]) + col * grain[..., None]
    h = grain * h_g - 1.0 * creux
    s = ombrage(flou(h, 0.5), 1.0, (2, 0.15), 0.2)
    out = c * np.where(grain[..., None] > 0.01, s[..., None], (0.6 + 0.4 * s[..., None]))
    out = out + brillance(h, grain, eclat * 0.8, 14)[..., None]
    return np.clip(out, 0, 1)


# ================================================================================ essences de bois

ESSENCES = {
    # écorce (tons, plaques, métrique), planches, cernes (cœur, aubier)
    "oak": (("#5d4a38", "#6e5a45", "#4c3c2e"), 46, 0.28, "chene", ("#a88a63", "#c2a57a")),
    "spruce": (("#4a3628", "#5a4232", "#3d2c21"), 70, 0.55, "sapin", ("#9c7a52", "#b8956a")),
    "dark_oak": (("#3a2d22", "#45362a", "#30251c"), 40, 0.25, "chene_sombre", ("#6e5238", "#8a6a4a")),
    "jungle": (("#5a4a34", "#6a5a3e", "#4a3c2a"), 50, 0.3, "jungle", ("#b08055", "#c99a6a")),
    "acacia": (("#6a645a", "#78716a", "#5a554d"), 44, 0.3, "acacia", ("#b8643a", "#d07c4c")),
}
BOIS.update({"jungle": ["#9a6a48", "#a8774f", "#8a5d3e", "#b38257"],
             "acacia": ["#a65a34", "#b8653c", "#954f2d", "#c27248"]})


def ecorce_essence(essence, graine=None):
    tons, plaques, metr, _, _ = ESSENCES[essence]
    g = graine or (sum(map(ord, essence)) * 7 + 1)
    return ecorce_v(g, tons, plaques, metr)


def ecorce_v(graine, tons, plaques, metr):
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    wx, wy = deformer(xx, yy, 3.0, graine)
    pts = germes(plaques, graine + 1, ecart=6)
    idx, d1, d2, dx, dy = voronoi(pts, wx, wy, metrique=(1.0, metr))
    bord = (d2 - d1) / 2
    plaque = lisse(0.4, 3.5, bord)
    fibres = bruit(graine + 2, 1.3, aniso=(0.08, 1.0))
    h = 5.0 * np.sqrt(np.clip(bord / 5, 0, 1)) + 0.6 * fibres + 0.5 * bruit(graine + 3, 1.8) \
        + rng.uniform(-1, 1, len(pts))[idx]
    base = np.array([hexa(tons[i]) for i in rng.integers(0, len(tons), len(pts))])[idx]
    c = base * (0.55 + 0.45 * plaque[..., None])
    c = valeur(c, fibres, 0.10)
    c = valeur(c, bruit(graine + 4, 1.6), 0.08)
    c = lichen(c, graine + 6, 0.3, "#8c8c70")
    return finir(c, h, contraste=1.0, ao=(2.5, 0.22), cavite=0.3, portee=(4, 0.10))


def ecorce_bouleau(graine=311):
    xx, yy = grille()
    c = np.broadcast_to(hexa("#ddd6c8"), (N, N, 3)).copy()
    c = valeur(c, bruit(graine, 1.8, aniso=(0.4, 1.0)), 0.05)
    rng = np.random.default_rng(graine)
    h = 0.6 * bruit(graine + 1, 1.6, aniso=(0.3, 1.0))
    for _ in range(70):  # lenticelles : petits traits horizontaux sombres
        px, py = rng.random(2) * N
        L = rng.uniform(4, 14)
        dx = (xx - px + N / 2) % N - N / 2
        dy = (yy - py + N / 2) % N - N / 2
        m = lisse(1.0, 0.2, np.abs(dy)) * lisse(L, L * 0.6, np.abs(dx))
        c = c * (1 - 0.6 * m[..., None]) + hexa("#3c3633") * 0.6 * m[..., None]
        h = h - 1.0 * m
    for _ in range(5):  # grandes marques noires
        px, py = rng.random(2) * N
        dx = (xx - px + N / 2) % N - N / 2
        dy = (yy - py + N / 2) % N - N / 2
        d = np.abs(dx) / rng.uniform(10, 22) + np.abs(dy) / rng.uniform(3, 7) + 0.3 * bruit(graine + 3, 1.8)
        m = lisse(1.0, 0.7, d)
        c = c * (1 - 0.85 * m[..., None]) + hexa("#2b2725") * 0.85 * m[..., None]
        h = h - 1.5 * m
    pele = lisse(1.6, 2.2, bruit(graine + 4, 1.6, aniso=(0.5, 1.0)))
    c = c * (1 - 0.2 * pele[..., None]) + hexa("#c9a98a") * 0.2 * pele[..., None]
    return finir(c, h, contraste=0.8, ao=(2, 0.12), cavite=0.2, portee=(3, 0.08))


def cernes_essence(essence, ecorce_rgb, graine=321, ecorce_bord=True):
    coeur, aubier = ESSENCES[essence][4] if essence in ESSENCES else ("#d2b98a", "#e0caa0")
    return cernes(graine, ecorce_rgb if ecorce_bord else None, (coeur, aubier)) if ecorce_bord else \
        cernes(graine, np.broadcast_to(hexa(aubier), (N, N, 3)) * 0.92, (coeur, aubier))


def bois_ecorce(essence, graine=331):
    """Bûche écorcée (stripped) : bois au fil vertical, lisse."""
    tons = BOIS[ESSENCES[essence][3]] if essence in ESSENCES else BOIS["bouleau"]
    c, h = bois_fil(graine, [ESSENCES[essence][4][1] if essence in ESSENCES else "#d9c49a"], ecart=4.0, usure=0.1)
    c, h = np.transpose(c, (1, 0, 2)).copy(), h.T.copy()
    return finir(c, h, contraste=0.8, ao=(2, 0.08), cavite=0.1, portee=None)


# ================================================================================ végétation

def aiguilles(graine=341, nb=260):
    """Rameaux d'épicéa : aiguilles fines groupées (niveaux de gris, teintées par le jeu)."""
    rng = np.random.default_rng(graine)
    val = np.zeros((N, N))
    hh = np.full((N, N), -1e9)
    alpha = np.zeros((N, N))
    for i in range(nb):
        x0, y0 = rng.random(2) * N
        a = rng.uniform(0, 2 * np.pi)
        L = rng.uniform(10, 22)
        base_v = rng.uniform(0.45, 0.75)
        z0 = i / nb * 3
        for k in np.linspace(0, 1, int(L)):  # tige
            px, py = int(x0 + np.cos(a) * L * k) % N, int(y0 + np.sin(a) * L * k) % N
            if z0 > hh[py, px]:
                hh[py, px], val[py, px], alpha[py, px] = z0, base_v * 0.5, 1
        for j in range(int(L * 1.2)):  # aiguilles de part et d'autre
            t = rng.random()
            side = rng.choice([-1, 1])
            b = a + side * rng.uniform(0.7, 1.1)
            l = rng.uniform(3, 6)
            sx, sy = x0 + np.cos(a) * L * t, y0 + np.sin(a) * L * t
            for k in np.linspace(0, 1, int(l * 1.5) + 1):
                px, py = int(sx + np.cos(b) * l * k) % N, int(sy + np.sin(b) * l * k) % N
                z = z0 + 0.3 + k * 0.3
                if z > hh[py, px]:
                    hh[py, px], val[py, px], alpha[py, px] = z, base_v * (0.7 + 0.4 * k), 1
    prof = (hh - hh[alpha > 0].min()) / (hh.max() - hh[alpha > 0].min() + 1e-9)
    val = val * (0.55 + 0.55 * prof)
    return np.clip(np.dstack([val] * 3), 0, 1), alpha


def touffe(graine=351, nb=110, hauteur=(40, 118), haut=False):
    """Herbe haute vue de côté (short_grass, tall_grass) : brins dressés, ajourés, en gris."""
    rng = np.random.default_rng(graine)
    val = np.zeros((N, N))
    alpha = np.zeros((N, N))
    for i in range(nb):
        x0 = rng.uniform(6, N - 6)
        H = rng.uniform(*hauteur)
        pench = rng.normal(0, 0.25) + (x0 - N / 2) / N * 0.6
        w0 = rng.uniform(1.0, 2.4)
        v0 = rng.uniform(0.45, 0.85)
        y_bas = N - 1 + (0 if not haut else rng.uniform(-10, 30))
        for k in np.linspace(0, 1, int(H * 1.3)):
            y = y_bas - H * k
            x = x0 + pench * H * k * k * 0.8
            w = w0 * (1 - k) + 0.3
            if y < 0 or y >= N:
                continue
            for ox in range(-int(np.ceil(w)), int(np.ceil(w)) + 1):
                if abs(ox) > w + 0.3:
                    continue
                px = int(round(x + ox))
                if 0 <= px < N:
                    val[int(y), px] = v0 * (0.55 + 0.55 * k) * (1 - 0.15 * (ox > 0))
                    alpha[int(y), px] = 1
    return np.clip(np.dstack([val] * 3), 0, 1), alpha
