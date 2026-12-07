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
    "chene": ["#7a5a3a", "#8a6845", "#6c4f33", "#94744e"],
    "chene_sombre": ["#4a3524", "#57402b", "#3f2d1f", "#5f4630"],
    "sapin": ["#6a4c31", "#77583a", "#5e432c", "#80613f"],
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


def planches(graine=91, essence="chene", nb=4, usure=0.35):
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


def bardeaux(graine=151, tons=("#4a382b", "#433328", "#4f3d2f", "#3d2f25")):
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
