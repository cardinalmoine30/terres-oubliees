"""Blocs du mod en style rustique (128×128) : minerais, métaux, gemmes, blocs des biomes, ateliers, construction."""
from functools import lru_cache

import numpy as np

import matieres as M
from base import N, hexa, flou, lisse, bruit, bande, grille, voronoi, germes, deformer, ombrage
from maconnerie import appareil, paves, facettes
from pack_vanilla import roche, ardoise

METAUX = {
    # base, sombre, clair, patine, force de la patine, éclat
    "etain": ("#a4a6a2", "#6e706c", "#c9cbc6", "#5c5f5b", 0.25, 0.45),
    "argent": ("#cfd3d7", "#8d9399", "#f1f3f5", "#6b5a3f", 0.20, 0.9),
    "bronze": ("#b07a42", "#7a4f28", "#d9a466", "#4f9a82", 0.35, 0.7),
    "acier": ("#8b929a", "#575d64", "#bfc5cb", "#7a4a2c", 0.15, 0.75),
    "fer_gele": ("#b5cbdc", "#7d97ad", "#e3eef6", "#f4f9fc", 0.35, 0.8),
    "nocturnite": ("#3d3356", "#221c33", "#6b5a96", "#8a6ad6", 0.25, 0.85),
    "fer_volcanique": ("#4e2e26", "#2a1713", "#7a463a", "#e0561c", 0.3, 0.5),
    "mithril": ("#b4c2d6", "#6e7d92", "#e8f0fa", "#8ea8cc", 0.2, 0.9),
    "adamantite": ("#7a2626", "#3e1212", "#b04838", "#241414", 0.25, 0.6),
}


def bloc_metal(nom, graine=501):
    """Bloc de métal forgé : 4 plaques martelées, rivets, patine dans les joints."""
    base, sombre, clair, patine, fp, eclat = METAUX[nom]
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    u, v = xx % 64, yy % 64
    bord = np.minimum(np.minimum(u, 63 - u), np.minimum(v, 63 - v))
    plaque = lisse(1.0, 2.5, bord)
    # martelage : petites cuvettes
    pts = rng.random((260, 2)) * N
    idx, d1, d2, dx, dy = voronoi(pts, xx, yy)
    cuvette = -(1 - np.clip(d1 / 6.5, 0, 1)) ** 2
    h = 3.0 * lisse(1.0, 5.0, bord) + 0.9 * cuvette + 0.25 * bruit(graine + 1, 1.6)
    for cx in (8, 56):  # rivets aux coins de chaque plaque
        for cy in (8, 56):
            d = np.hypot(u - cx, v - cy)
            k = lisse(4.0, 2.0, d)
            h = h + 2.5 * np.sqrt(np.clip(1 - d / 4.0, 0, 1)) * (d < 4)
    c = np.broadcast_to(hexa(base), (N, N, 3)).copy()
    c = M.valeur(c, bruit(graine + 2, 1.9, fmin=2), 0.08)
    stries = bruit(graine + 3, 1.0, aniso=(1.0, 12.0))
    c = M.valeur(c, stries, 0.05)
    c = c * (1 - 0.35 * (1 - plaque)[..., None])
    p = lisse(0.4, 1.0, (1 - lisse(1, 7, bord)) * 0.8 + 0.5 * bruit(graine + 4, 1.7)) * fp
    c = c * (1 - p[..., None]) + hexa(patine) * p[..., None]
    crasse = lisse(0.0, -0.6, cuvette) * 0.25 + (1 - lisse(1, 9, bord)) * 0.3
    c = c * (1 - crasse[..., None]) * 0.88
    s = ombrage(flou(h, 0.6), 1.1, (2.5, 0.22), 0.25)
    out = c * s[..., None]
    out = out + M.brillance(h, plaque * (1 - p), eclat * 0.28, 14)[..., None] * hexa(clair)
    if nom == "fer_volcanique":  # braises dans les joints
        braise = (1 - plaque) * lisse(0.2, 1.0, bruit(graine + 5, 1.4)) * 0.9
        out = out * (1 - braise[..., None]) + hexa("#ff7a2a") * braise[..., None]
    if nom == "nocturnite":
        reflet = lisse(0.5, 1.5, bruit(graine + 6, 2.2)) * 0.25 * plaque
        out = out + reflet[..., None] * hexa("#9a7ae6")
    return np.clip(out, 0, 1)


STYLE_BRUT = {"etain": "etain", "argent": "argent", "fer_gele": "fer_gele", "nocturnite": "nocturnite",
              "fer_volcanique": "fer_volcanique", "mithril": "mithril", "adamantite": "adamantite"}


def bloc_brut(nom, graine=511):
    couleurs, eclat, facette, _, _ = M.STYLES_MINERAI[STYLE_BRUT[nom]]
    m = paves(graine, nb=26, joint=2.2, bombe=6.0)
    c = M.couleurs_par_pierre(graine, m["nb"], couleurs, 0.12)[m["id"]]
    c = M.valeur(c, bruit(graine + 1, 1.4), 0.12)
    gangue = lisse(0.6, 1.4, bruit(graine + 2, 1.5))
    c = c * (1 - 0.5 * gangue[..., None]) + roche() * 0.5 * gangue[..., None]
    fond = np.broadcast_to(hexa("#2e2a26"), (N, N, 3))
    c = c * m["pierre"][..., None] + fond * (1 - m["pierre"])[..., None]
    h = m["h"] + 2.0 * facette * facettes(graine + 3, 140, 0.3, 0.7)
    out = M.finir(c, h, contraste=1.0, ao=(2.5, 0.2), cavite=0.25)
    out = out * 0.85 + M.brillance(h, m["pierre"] * (1 - gangue), eclat * 0.25, 14)[..., None]
    return np.clip(out, 0, 1)


CRISTAUX = {"givre": ("#a9dcf2", "#e6f7fd", "#5aa9d6"), "ether": ("#9a6ee0", "#d7bff7", "#5a2fae"),
            "soufre": ("#e4cf38", "#f7ec8a", "#a8901c")}


def bloc_cristal(nom, graine=521):
    base, clair, sombre = CRISTAUX[nom]
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    wx, wy = deformer(xx, yy, 2.0, graine)
    pts = germes(16, graine + 1)
    idx, d1, d2, dx, dy = voronoi(pts, wx, wy)
    bord = (d2 - d1) / 2
    f = facettes(graine + 2, 60, 0.45, 0.6)
    h = 3.5 * lisse(0, 6, bord) + 2.5 * f
    t = rng.uniform(0, 1, len(pts))[idx]
    c = hexa(sombre) * (1 - t[..., None]) * 0.4 + hexa(base) * (0.6 + 0.4 * t[..., None])
    coeur = lisse(14, 0, d1)  # lumière intérieure
    c = c * (1 - 0.35 * coeur[..., None]) + hexa(clair) * 0.35 * coeur[..., None]
    c = c * (1 - 0.45 * lisse(1.5, 0, bord)[..., None])
    if nom == "soufre":
        poudre = lisse(0.6, 1.6, bruit(graine + 3, 1.0))
        c = c * (1 - 0.3 * poudre[..., None]) + hexa("#f2e8a0") * 0.3 * poudre[..., None]
    s = ombrage(flou(h, 0.5), 1.0, (2, 0.1), 0.15)
    out = c * s[..., None] + M.brillance(h, 1.0, 0.8 if nom != "soufre" else 0.35, 16)[..., None] * hexa(clair)
    return np.clip(out, 0, 1)


def minerai(nom, profond, graine):
    style = nom
    return M.minerai(style, ardoise() if profond else roche(), graine + (7 if profond else 0))


def pierre_de_givre(graine=531):
    c = M.roche(graine)
    teinte = np.array([0.86, 0.95, 1.08])
    c = np.clip(c * teinte, 0, 1)
    xx, yy = grille()
    f = M.fissure(graine + 1)
    givre = lisse(0.3, 0.9, flou(f, 1.5) * 2.5 + 0.5 * bruit(graine + 2, 1.6) - 0.2) * 0.8
    cristaux = lisse(2.0, 2.6, bruit(graine + 3, 0.5)) * givre
    c = c * (1 - 0.6 * givre[..., None]) + hexa("#e4f1f9") * 0.6 * givre[..., None]
    c = c + cristaux[..., None] * 0.25
    return np.clip(c, 0, 1)


def mycelium_luminescent(graine=541):
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    c = np.broadcast_to(hexa("#3a2f3a"), (N, N, 3)).copy()
    c = M.valeur(c, bruit(graine, 1.7, fmin=2), 0.12)
    c = M.valeur(c, bruit(graine + 1, 0.7), 0.10)
    h = 1.5 * bruit(graine + 2, 1.8) + 0.5 * bruit(graine + 3, 1.0)
    fil = np.zeros((N, N))
    for _ in range(16):  # filaments lumineux
        x, y = rng.random(2) * N
        a = rng.uniform(0, 2 * np.pi)
        for _k in range(rng.integers(20, 60)):
            a += rng.normal(0, 0.35)
            x, y = (x + np.cos(a)) % N, (y + np.sin(a)) % N
            fil[int(y), int(x)] = 1
    fil = np.clip(flou(fil, 0.5) * 1.6, 0, 0.8)
    halo = np.clip(flou(fil, 3.0) * 2, 0, 1)
    out = M.finir(c, h, contraste=0.9, ao=(2, 0.15), cavite=0.2)
    out = out * (1 - fil[..., None]) + hexa("#7fe6f5") * fil[..., None] + hexa("#2f8aa6") * 0.22 * halo[..., None]
    for _ in range(9):  # petits chapeaux
        px, py = rng.random(2) * N
        d = np.hypot((xx - px + N / 2) % N - N / 2, (yy - py + N / 2) % N - N / 2)
        r = rng.uniform(2.5, 4.5)
        k = lisse(r, r - 1.2, d)
        cap = hexa("#b8f6ff") * (0.7 + 0.3 * lisse(r, 0, d))[..., None]
        out = out * (1 - k[..., None]) + cap * k[..., None]
    return np.clip(out, 0, 1)


def roche_calcinee(graine=551):
    c = M.roche(graine, tons=("#3b3533", "#46403c", "#2f2a28"))
    c = np.clip(c * np.array([1.08, 0.95, 0.9]), 0, 1)
    cendre = lisse(1.0, 2.0, bruit(graine + 1, 1.6) + 0.4 * bruit(graine + 2, 0.8))
    c = c * (1 - 0.5 * cendre[..., None]) + hexa("#8d8680") * 0.5 * cendre[..., None]
    f = M.fissure(graine + 3)
    braise = flou(f, 0.8) * lisse(0.2, 1.0, bruit(graine + 4, 2.0))
    braise = np.clip(braise * 1.8, 0, 1)
    c = c * (1 - braise[..., None]) + hexa("#ff6a1a") * braise[..., None]
    c = c + hexa("#ff4a0a") * 0.25 * np.clip(flou(braise, 2.5) * 2, 0, 1)[..., None]
    return np.clip(c, 0, 1)


# ---------------------------------------------------------------------------------------------- ateliers

@lru_cache(None)
def maconnerie_suie():
    m = M.mur_moellons(561, tons=["#6d665d", "#5e5850", "#7a7166", "#55504a", "#686056"])
    suie = lisse(0.0, 1.0, 1 - grille()[1] / N) * 0.25
    return m * (1 - suie[..., None])


def bande_fer(c, y0, y1, graine):
    xx, yy = grille()
    m = flou(((yy >= y0) & (yy < y1)).astype(float), 0.6)
    fer = np.broadcast_to(hexa("#3c3b39"), (N, N, 3)) * (1 + 0.12 * bruit(graine, 1.3))[..., None]
    rouille = lisse(0.8, 1.8, bruit(graine + 1, 1.6))
    fer = fer * (1 - 0.4 * rouille[..., None]) + hexa("#6b4026") * 0.4 * rouille[..., None]
    h = m * 2.5
    for x0 in range(8, N, 24):
        d = np.hypot(xx - x0, yy - (y0 + y1) / 2)
        h = h + 1.6 * lisse(2.6, 1.0, d) * m
    s = ombrage(h, 1.0, (2, 0.2), 0.2)
    fer = fer * s[..., None]
    ombre = flou(m, 2.0) * (1 - m)
    return c * (1 - m[..., None]) * (1 - 0.4 * ombre[..., None]) + fer * m[..., None]


def fonderie(face):
    xx, yy = grille()
    if face == "cote":
        return bande_fer(maconnerie_suie(), 56, 70, 571)
    if face == "dessus":
        c = M.pierre_taillee(572, tons=["#6d675e", "#625c54", "#776f64"])
        grille_m = (np.abs(xx - 63.5) < 34) & (np.abs(yy - 63.5) < 34)
        barreau = grille_m & ((np.abs((xx - 30) % 12 - 6) < 2.0) | (np.abs((yy - 30) % 12 - 6) < 2.0) |
                              (np.abs(xx - 63.5) > 31) | (np.abs(yy - 63.5) > 31))
        braise = grille_m & ~barreau
        fond = np.broadcast_to(hexa("#1a1412"), (N, N, 3)) * (1 + 0.4 * bruit(573, 1.0))[..., None]
        c = np.where(braise[..., None], fond, c)
        fer = np.broadcast_to(hexa("#3a3836"), (N, N, 3)) * (1 + 0.15 * bruit(574, 1.2))[..., None]
        c = np.where(barreau[..., None], fer, c)
        return c
    c = bande_fer(maconnerie_suie(), 10, 22, 575)
    r = np.hypot(xx - 63.5, (yy - 80) * 1.0)
    arche = ((np.abs(xx - 63.5) < 30) & (yy > 52) & (yy < 114)) | ((r < 30) & (yy <= 80))
    arche = arche & (yy > 50)
    clavaux = ((r < 38) & (r >= 30) & (yy <= 80)) | ((np.abs(np.abs(xx - 63.5) - 34) < 4) & (yy > 80) & (yy < 118))
    pierre_cl = M.pierre_taillee(576, tons=["#8a8378", "#7f786e"])
    c = np.where(clavaux[..., None], pierre_cl * 0.95, c)
    if face == "face_allumee":
        t = np.clip(1 - (yy - 60) / 54, 0, 1)
        feu = np.dstack([0.95 + 0 * t, 0.35 + 0.45 * t, 0.08 + 0.15 * t ** 2])
        flamme = lisse(0.0, 1.0, 0.8 * bruit(577, 1.7, aniso=(1.0, 5.0)) + 2.2 * (1 - t) - 1.2)
        interieur = np.ones((N, N, 3)) * np.array([0.12, 0.06, 0.04]) * (1 - flamme[..., None]) + feu * flamme[..., None]
        braises = lisse(0.5, 1.3, bruit(578, 0.9)) * lisse(100, 112, yy)
        interieur = interieur * (1 - braises[..., None]) + hexa("#ffb347") * braises[..., None]
    else:
        interieur = np.broadcast_to(hexa("#141110"), (N, N, 3)) * (1 + 0.3 * bruit(579, 1.4))[..., None]
        porte_fer = (np.abs(xx - 63.5) < 26) & (yy > 58) & (yy < 112)
        tole = np.broadcast_to(hexa("#454240"), (N, N, 3)) * (1 + 0.12 * bruit(580, 1.4))[..., None]
        interieur = np.where(porte_fer[..., None], tole, interieur)
        fente = porte_fer & (np.abs(yy - 70) < 2.5) & (np.abs(xx - 63.5) < 16)
        interieur = np.where(fente[..., None], hexa("#0c0a09"), interieur)
    c = np.where(arche[..., None], interieur, c)
    ombre = flou(arche.astype(float), 2.0) * (~arche)
    return c * (1 - 0.45 * ombre[..., None])


def pierre_de_fondation(face):
    xx, yy = grille()
    c = M.pierre_sculptee(591)
    if face == "dessus":
        r = np.hypot(xx - 63.5, yy - 63.5)
        ang = np.arctan2(yy - 63.5, xx - 63.5)
        rose = (np.abs(np.cos(ang * 4)) ** 8) * lisse(34, 10, r) + lisse(6, 3, r)
        h = -2.0 * rose
        s = ombrage(h, 1.0, (2, 0.2), 0.2)
        dore = rose > 0.35
        c = c * s[..., None]
        c = np.where(dore[..., None], hexa("#c49a3c") * (0.8 + 0.3 * s[..., None]), c)
        return c
    # côté : blason gravé (écu bleu, tour dorée)
    u, v = (xx - 63.5) / 26, (yy - 40) / 46
    ecu = (np.abs(u) < 1) & (v > 0) & (v < 1) & ((v < 0.55) | (np.abs(u) < np.clip(1 - (v - 0.55) / 0.45, 0, 1) ** 0.7))
    tour = ((np.abs(xx - 63.5) < 9) & (yy > 52) & (yy < 80)) | \
           ((np.abs(xx - 63.5) < 12) & (yy > 46) & (yy < 54) & (((xx - 51) // 6) % 2 == 0))
    c = np.where(ecu[..., None], hexa("#2e4a7a") * (0.85 + 0.25 * bruit(592, 1.4))[..., None], c)
    c = np.where((ecu & tour)[..., None], hexa("#c9a144") * (0.9 + 0.2 * bruit(593, 1.2))[..., None], c)
    bord = flou(ecu.astype(float), 1.2)
    liseré = (bord > 0.1) & (bord < 0.6)
    c = np.where(liseré[..., None], hexa("#b08a3a"), c)
    return c


# ---------------------------------------------------------------------------------------------- construction

CONSTRUCTION = {
    "moellons": lambda: M.mur_moellons(11),
    "moellons_moussus": lambda: M.mur_moellons(11, moussu=0.6),
    "torchis": lambda: M.torchis(131),
    "colombage": lambda: M.colombage(143, "cadre"),
    "colombage_croix": lambda: M.colombage(141, "croix"),
    "colombage_diagonale": lambda: M.colombage(142, "diagonale"),
    "bardeaux": lambda: M.bardeaux(151),
    "poutre": lambda: M.finir(*M.poutre(161, "v"), contraste=0.9, ao=(2.0, 0.1), cavite=0.2, portee=None),
    "poutre_bout": lambda: M.cernes(171, ecorce_rgb=M.hexa("#3a2d22"), tons=("#6e5238", "#5d4530")),
}


def catalogue():
    c = {}
    graines = {"etain": 11, "argent": 12, "fer_gele": 13, "nocturnite": 14, "fer_volcanique": 15, "mithril": 16,
               "adamantite": 17}
    for m, g in graines.items():
        c[f"minerai_{m}"] = (lambda m=m, g=g: minerai(m, False, 600 + g))
        c[f"minerai_{m}_profond"] = (lambda m=m, g=g: minerai(m, True, 600 + g))
        c[f"bloc_{m}_brut"] = (lambda m=m, g=g: bloc_brut(m, 511 + g))
    for m in METAUX:
        c[f"bloc_{m}"] = (lambda m=m: bloc_metal(m))
    for nom, g in (("givre", 21), ("ether", 22), ("soufre", 23)):
        c[f"minerai_{nom}"] = (lambda n=nom, g=g: minerai(n, False, 600 + g))
        c[f"minerai_{nom}_profond"] = (lambda n=nom, g=g: minerai(n, True, 600 + g))
        c[f"bloc_{nom}"] = (lambda n=nom, g=g: bloc_cristal(n, 521 + g))
    c["pierre_de_givre"] = pierre_de_givre
    c["mycelium_luminescent"] = mycelium_luminescent
    c["roche_calcinee"] = roche_calcinee
    for f in ("cote", "dessus", "face", "face_allumee"):
        c[f"fonderie_{f}"] = (lambda f=f: fonderie(f))
    c["pierre_de_fondation"] = lambda: pierre_de_fondation("cote")
    c["pierre_de_fondation_dessus"] = lambda: pierre_de_fondation("dessus")
    c.update(CONSTRUCTION)
    return c
