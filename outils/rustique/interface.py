"""Interfaces peintes (4 pixels d'image par pixel d'interface) : fonderie, flamme, flèche, carnet de parchemin."""
import numpy as np
from PIL import Image

import matieres as M
from base import hexa, flou, lisse, bruit, N, ombrage

S = 4


def _tuiler(tex, w, h):
    reps = (int(np.ceil(h / tex.shape[0])), int(np.ceil(w / tex.shape[1])), 1)
    return np.tile(tex, reps)[:h, :w]


def _bruit_grand(w, h, graine, beta=1.8):
    b = bruit(graine, beta)
    return _tuiler(b[..., None], w, h)[..., 0]


def fonderie():
    W, H = 176 * S, 166 * S
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    pierre = _tuiler(M.mur_moellons(1200, tons=["#5a4e44", "#4e443c", "#665a4e", "#463e38"]), W, H)
    bois_c, _ = M.bois_fil(1201, M.BOIS["chene_sombre"], usure=0.2)
    bois = _tuiler(M.planches(1202, "chene_sombre", nb=4), W, H)
    c = np.where((yy < 78 * S)[..., None], pierre * 0.62, bois * 0.7)
    # lueur de la forge autour du creuset
    lueur = np.exp(-(((xx - 60 * S) / (70 * S)) ** 2 + ((yy - 48 * S) / (40 * S)) ** 2))
    c = c + hexa("#ff7a2a") * 0.22 * (lueur * (yy < 78 * S))[..., None]
    # bande de fer entre la forge et l'inventaire
    fer = (np.abs(yy - 78.5 * S) < 1.5 * S)
    c = np.where(fer[..., None], hexa("#3a3836") * (1 + 0.15 * _bruit_grand(W, H, 1203))[..., None], c)
    # cadre de bois, coins de fer rivetés
    bord = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    cadre = bord < 4 * S
    cb = _tuiler(bois_c, W, H)
    biseau = np.where(bord < 1 * S, 1.25, np.where(bord > 3 * S, 0.7, 1.0))
    c = np.where(cadre[..., None], cb * biseau[..., None], c)
    for cx in (0, W - 12 * S):
        for cy in (0, H - 12 * S):
            m = (xx >= cx) & (xx < cx + 12 * S) & (yy >= cy) & (yy < cy + 12 * S)
            c = np.where(m[..., None], hexa("#3c3a38") * (1 + 0.12 * _bruit_grand(W, H, 1204))[..., None], c)
            for rx, ry in ((cx + 3 * S, cy + 3 * S), (cx + 9 * S, cy + 9 * S)):
                d = np.hypot(xx - rx, yy - ry)
                c = np.where((d < 1.2 * S)[..., None], hexa("#7a7672"), c)
    # emplacements creusés
    def case(x, y, taille=18):
        x0, y0 = (x - 1) * S, (y - 1) * S
        x1, y1 = x0 + taille * S, y0 + taille * S
        m = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
        fond = hexa("#17120f") * (1 + 0.08 * _bruit_grand(W, H, 1205))[..., None]
        out = np.where(m[..., None], fond, c)
        haut = m & ((yy < y0 + S) | (xx < x0 + S))
        basd = m & ((yy >= y1 - S) | (xx >= x1 - S))
        out = np.where(haut[..., None], hexa("#0a0807"), out)
        out = np.where(basd[..., None], hexa("#7a6656") * 0.9, out)
        return out
    for x, y in ((38, 17), (62, 17), (50, 53)):
        c = case(x, y)
    for ligne in range(3):
        for col in range(9):
            c = case(8 + col * 18, 84 + ligne * 18)
    for col in range(9):
        c = case(8 + col * 18, 142)
    # emplacement du résultat dans un cadre de fer
    rx0, ry0, rx1, ry1 = 111 * S, 30 * S, 137 * S, 56 * S
    m = (xx >= rx0) & (xx < rx1) & (yy >= ry0) & (yy < ry1)
    c = np.where(m[..., None], hexa("#3a3836") * (1 + 0.15 * _bruit_grand(W, H, 1206))[..., None], c)
    for rx, ry in ((rx0 + 2 * S, ry0 + 2 * S), (rx1 - 2 * S, ry0 + 2 * S), (rx0 + 2 * S, ry1 - 2 * S), (rx1 - 2 * S, ry1 - 2 * S)):
        d = np.hypot(xx - rx, yy - ry)
        c = np.where((d < 1.1 * S)[..., None], hexa("#7a7672"), c)
    c = case(116, 35)
    # rainure du creuset, flamme éteinte, flèche vide
    rainure = (xx >= 37 * S) & (xx < 81 * S) & (yy >= 34 * S) & (yy < 38 * S)
    c = np.where(rainure[..., None], hexa("#120e0c"), c)
    fl, fa = flamme(eteinte=True)
    c = coller(c, fl, fa, 51 * S, 38 * S)
    fl, fa = fleche(vide=True)
    c = coller(c, fl, fa, 86 * S, 36 * S)
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")


def coller(c, rgb, a, x, y):
    h, w = a.shape
    zone = c[y:y + h, x:x + w]
    c[y:y + h, x:x + w] = zone * (1 - a[..., None]) + rgb * a[..., None]
    return c


def flamme(eteinte=False):
    w = h = 14 * S
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u = (xx - w / 2) / (w / 2)
    v = yy / h
    forme = np.abs(u) < (0.95 * np.sin(np.clip(v, 0, 1) * np.pi * 0.95) ** 0.7) * (0.55 + 0.45 * v)
    langues = bruit(1210, 2.0, aniso=(1.0, 4.0), n=128)[:h, :w]
    forme &= (v + 0.18 * langues) > 0.08
    a = flou(forme.astype(float), 0.8)
    if eteinte:
        return np.broadcast_to(hexa("#2a1410"), (h, w, 3)) * 1.0, a * 0.9
    coeur = np.clip(1 - np.abs(u) / (0.5 * (0.3 + v)), 0, 1) * v
    rgb = hexa("#c8300c") * (1 - coeur[..., None]) + hexa("#ffd24a") * coeur[..., None]
    rgb = rgb * (0.85 + 0.25 * v)[..., None]
    return np.clip(rgb, 0, 1), a


def fleche(vide=False):
    w, h = 24 * S, 14 * S
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    tige = (xx < 16 * S) & (np.abs(yy - h / 2) < 2.6 * S)
    pointe = (xx >= 15 * S) & (np.abs(yy - h / 2) < (w - xx) * 0.78)
    forme = tige | pointe
    a = flou(forme.astype(float), 0.7)
    if vide:
        return np.broadcast_to(hexa("#140f0c"), (h, w, 3)) * 1.0, a
    t = xx / w
    rgb = hexa("#ff7a1a") * (1 - t[..., None]) + hexa("#ffe08a") * t[..., None]
    reflet = np.clip(1 - np.abs(yy - h / 2 + 1.2 * S) / (1.2 * S), 0, 1) * 0.3
    return np.clip(rgb + reflet[..., None], 0, 1), a


def image_rgba(rgb, a):
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)]) * 255).astype(np.uint8), "RGBA")


def parchemin():
    W, H = 120 * S, 200 * S
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    base = hexa("#d9c49a") * (1 + 0.07 * _bruit_grand(W, H, 1220, 2.0))[..., None]
    fibres = _bruit_grand(W, H, 1221, 0.9)
    base = base * (1 + 0.04 * fibres)[..., None]
    taches = lisse(1.0, 2.2, _bruit_grand(W, H, 1222, 1.6))
    base = base * (1 - 0.12 * taches[..., None]) + hexa("#a07a4a") * 0.12 * taches[..., None]
    bord = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    brule = np.clip(1 - (bord + 6 * S * (0.5 + 0.5 * _bruit_grand(W, H, 1223, 1.4))) / (10 * S), 0, 1)
    base = base * (1 - 0.55 * brule[..., None]) + hexa("#4a2e18") * 0.3 * brule[..., None]
    a = (bord + 3 * S * _bruit_grand(W, H, 1224, 1.2) > 0.6 * S).astype(float)
    trait = (np.abs(yy - 16 * S) < 0.35 * S) & (xx > 6 * S) & (xx < W - 6 * S)
    base = np.where(trait[..., None], hexa("#5a3e24"), base)
    return image_rgba(base, a)


def catalogue():
    return {"fonderie": fonderie, "fonderie_flamme": lambda: image_rgba(*flamme()),
            "fonderie_fleche": lambda: image_rgba(*fleche()), "carnet": parchemin}
