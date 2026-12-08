"""Icônes 128×128 (style réaliste) des pièces d'armure, des nouveaux métaux, et des armures de Minecraft
repeintes pour le pack « Rustique » (icônes et textures portées)."""
import colorsys
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "rustique"))
sys.path.insert(0, str(ICI.parent / "hd"))
import objets_reels  # noqa: E402,F401  (remplace les rendus par la version réaliste)
import objets as O  # noqa: E402
import portes as P  # noqa: E402
from donnees import SETS  # noqa: E402
from moteur import hexa  # noqa: E402


def rampe7(hexcol):
    """Sept teintes de l'ombre à la lumière, ombres froides et lumières chaudes (format des palettes d'objets)."""
    r, g, b = hexa(hexcol)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    out = []
    for i in range(7):
        t = i / 6
        li = np.clip(0.07 + (l * 1.25) * (0.25 + 0.95 * t) * 0.95, 0, 0.97)
        hi = (h + (0.03 * (0.5 - t))) % 1.0
        si = np.clip(s * (1.05 - 0.25 * t), 0, 1)
        rr, gg, bb = colorsys.hls_to_rgb(hi, li, si)
        out.append("#%02x%02x%02x" % tuple(int(np.clip(v, 0, 1) * 255) for v in (rr, gg, bb)))
    return out


def enregistrer_palettes():
    O.METAUX["mithril"] = rampe7("#aebdd2")
    O.METAUX["adamantite"] = rampe7("#8a2a28")
    O.MINERAIS_BRUTS["mithril"] = O.METAUX["mithril"]
    O.MINERAIS_BRUTS["adamantite"] = O.METAUX["adamantite"]
    for ident, s in SETS.items():
        O.METAUX[f"set_{ident}"] = rampe7(s["metal"])
        O.METAUX[f"trim_{ident}"] = rampe7(s.get("accent", s["metal"]))
        O.METAUX[f"tissu_{ident}"] = rampe7(s.get("tissu", s["metal"]))
    O.METAUX["diamant"] = rampe7("#46c8c0")
    O.METAUX["netherite"] = rampe7("#4a4446")
    O.METAUX["cotte"] = rampe7("#9a9a9a")
    O.METAUX["cuir_gris"] = rampe7("#b0b0b0")


enregistrer_palettes()


# ---------------------------------------------------------------------------------------------- accessoires

FOURRURES = {}


def _pal(nom, hexcol):
    if nom not in O.METAUX:
        O.METAUX[nom] = rampe7(hexcol)
    return O.METAUX[nom]


def fourrure(ic, cx, cy, rx, ry, couleur, graine=0, n=14):
    """Touffe de fourrure : petites boules qui se chevauchent, mèches fines."""
    pal = _pal("fourrure_" + couleur, couleur)
    rng = np.random.default_rng(graine)
    m = np.zeros((ic.T, ic.T), bool)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 1) ** 0.5
        x, y = cx + math.cos(a) * rx * r * 0.85, cy + math.sin(a) * ry * r * 0.85
        m |= ic.ellipse(x, y, rx * rng.uniform(0.35, 0.55), ry * rng.uniform(0.35, 0.6))
    ic.piece(m, pal, O.M_CUIR, profil="bombe", grain=O.grain_long(ic, (cx, cy - ry), (0, 1), 1.0, 70, graine))
    return m


def bande_fourrure(ic, x0, x1, y, epaisseur, couleur, graine=0):
    n = max(3, int((x1 - x0) / (epaisseur * 0.9)))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        fourrure(ic, x, y, epaisseur * 0.75, epaisseur * 0.62, couleur, graine + i, n=6)


def feuilles(ic, cx, cy, r, couleur, graine=0, n=9):
    pal = _pal("feuille_" + couleur, couleur)
    rng = np.random.default_rng(graine)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, r * 0.7)
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        b = rng.uniform(0, math.pi)
        L, W = r * rng.uniform(0.45, 0.7), r * rng.uniform(0.18, 0.26)
        pts = [(x + math.cos(b) * L, y + math.sin(b) * L), (x - math.sin(b) * W, y + math.cos(b) * W),
               (x - math.cos(b) * L, y - math.sin(b) * L), (x + math.sin(b) * W, y - math.cos(b) * W)]
        ic.piece(ic.poly(pts), pal, O.M_CUIR, profil="bombe", rayon=0.01)


def corne(ic, x, y, sens, couleur, longueur=0.26, lueur=None):
    """Corne recourbée vers le haut et l'extérieur (sens = −1 à gauche, +1 à droite)."""
    pal = _pal("corne_" + couleur, couleur)
    pts_g, pts_d = [], []
    for i in range(9):
        t = i / 8
        a = math.radians(-10 + 95 * t)
        px = x + sens * (math.sin(a) * longueur * 0.55 + t * 0.03)
        py = y - (1 - math.cos(a)) * longueur * 0.3 - t * longueur * 0.85
        w = 0.085 * (1 - t) ** 0.8 + 0.008
        pts_g.append((px - w * 0.7, py))
        pts_d.append((px + w * 0.7, py))
    pts = pts_g + pts_d[::-1]
    m = ic.poly(pts)
    ic.piece(m, pal, O.M_OR, profil="bombe", grain=O.grain_long(ic, (x, y), (0, -1), 0.6, 40, 5))
    if lueur:
        bout = ic.ellipse(pts_g[-1][0], pts_g[-1][1], 0.02, 0.02)
        ic.lueur(bout | (m & ic.ellipse(pts_g[-1][0], pts_g[-1][1], 0.05, 0.05)), lueur, 0.025, 1.2)
    return m


def plume(ic, x, y0, y1, couleur, largeur=0.10):
    pal = _pal("plume_" + couleur, couleur)
    pts = [(x, y1)]
    for i in range(9):
        t = i / 8
        pts.append((x + largeur * math.sin(t * math.pi) * (0.6 + 0.4 * t), y1 - (y1 - y0) * t))
    pts.append((x - 0.02, y0 + 0.02))
    ic.piece(ic.poly(pts), pal, O.M_CUIR, profil="bombe",
             grain=O.grain_long(ic, (x, y1), (0.3, -1), 1.1, 90, 7))


def aile(ic, x, y, sens, couleur, taille=0.18):
    pal = _pal("aile_" + couleur, couleur)
    for k in range(4):
        L = taille * (1 - 0.18 * k)
        a = math.radians(-60 + 25 * k)
        bx, by = x + sens * math.cos(a) * L, y + math.sin(a) * L
        pts = [(x, y + 0.012 * k), (bx, by), (x + sens * math.cos(a) * L * 0.55, by + 0.045)]
        ic.piece(ic.poly(pts), pal, O.M_OR, profil="bombe", rayon=0.006)


def lignes_lumineuses(ic, zone, couleur, style, graine=0, n=6):
    """Veines, runes, fissures de lave, circuits ou éclairs dessinés dans une zone, avec un halo."""
    rng = np.random.default_rng(graine)
    ys, xs = np.nonzero(zone)
    if len(xs) == 0:
        return
    T = ic.T
    m = np.zeros((T, T), bool)
    for _ in range(n):
        i = rng.integers(0, len(xs))
        x, y = xs[i] / T, ys[i] / T
        pts = [(x, y)]
        a = rng.uniform(0, 2 * math.pi)
        for _k in range(rng.integers(3, 7)):
            if style == "circuits":
                a = rng.choice([0, math.pi / 2, math.pi, 3 * math.pi / 2])
                L = rng.uniform(0.03, 0.08)
            elif style == "eclairs":
                a = math.pi / 2 + rng.uniform(-0.9, 0.9)
                L = rng.uniform(0.03, 0.07)
            elif style == "runes":
                a = rng.choice([0, math.pi / 4, math.pi / 2, 3 * math.pi / 4]) + math.pi * rng.integers(0, 2)
                L = 0.025
            else:
                a += rng.normal(0, 0.8)
                L = rng.uniform(0.025, 0.06)
            x, y = x + math.cos(a) * L, y + math.sin(a) * L
            pts.append((x, y))
        m |= ic.trait(pts, 0.010 if style != "lave" else 0.014)
    m &= zone
    c = _pal("lueur_" + couleur, couleur)
    clair = [c[4], c[5], c[6], "#ffffff"]
    ic.piece(m, clair, O.M_MAT, profil="plat", rayon=0.002, contact=False, liseré=False)
    ic.lueur(m, couleur, 0.02, 1.1)


def motif_lumineux(ic, s, zone, graine):
    styles = {"lave": "lave", "veines": "veines", "runes": "runes", "circuits": "circuits", "eclairs": "eclairs",
              "etoiles": "runes"}
    st = styles.get(s.get("motif"))
    if st and s.get("lueur"):
        lignes_lumineuses(ic, zone, s["lueur"], st, graine, n=7 if st != "runes" else 9)


def _feuillage(s):
    return s.get("feuillage", "#4e7a2e")


# ---------------------------------------------------------------------------------------------- pièces

def capuche(ident):
    """Capuche de tissu : ouverture sombre pour le visage, pan qui tombe sur les épaules."""
    ic = O.Icone_()
    s = SETS[ident]
    c = O.METAUX[f"tissu_{ident}"]
    t = O.METAUX[f"trim_{ident}"]
    drape = ic.poly([(0.16, 0.64), (0.84, 0.64), (0.92, 0.90), (0.08, 0.90)])
    ic.piece(drape, c, O.M_CUIR, profil="bombe", grain=O.grain_long(ic, (0.5, 0.6), (0, 1), 0.8, 40, 3))
    tete = ic.ellipse(0.5, 0.44, 0.30, 0.30) | ic.poly([(0.20, 0.46), (0.80, 0.46), (0.79, 0.72), (0.21, 0.72)])
    if ident == "sorcier":  # chapeau pointu à large bord
        cone = ic.poly([(0.30, 0.30), (0.53, 0.02), (0.62, 0.06), (0.70, 0.30)])
        ic.piece(cone, c, O.M_CUIR, profil="bombe")
        ic.piece(ic.ellipse(0.5, 0.31, 0.40, 0.07), c, O.M_CUIR, profil="bombe")
        ic.piece(ic.rect_arrondi(0.31, 0.24, 0.69, 0.29, 0.02), t, O.M_OR, profil="bombe")
    else:
        pointe = ic.poly([(0.40, 0.18), (0.50, 0.08), (0.62, 0.17)])
        ic.piece(tete | pointe, c, O.M_CUIR, profil="bombe")
    if ident == "sorcier":
        ic.piece(tete & ~ic.ellipse(0.5, 0.20, 0.5, 0.12), c, O.M_CUIR, profil="bombe")
    visage = ic.ellipse(0.5, 0.53, 0.16, 0.17)
    ic.piece(visage, O.PIERRE_NOIRE, O.M_MAT, profil="plat", rayon=0.01, contact=False)
    bord = ic.ellipse(0.5, 0.53, 0.19, 0.20) & ~visage
    if s.get("fourrure"):
        for k in range(12):
            a = k / 12 * 2 * math.pi
            fourrure(ic, 0.5 + math.cos(a) * 0.18, 0.53 + math.sin(a) * 0.19, 0.035, 0.035, s["fourrure"], k, n=4)
    else:
        ic.piece(bord, t, O.M_OR, profil="bombe", contact=False)
    if s.get("feuillage"):
        feuilles(ic, 0.30, 0.30, 0.09, _feuillage(s), 3)
        feuilles(ic, 0.68, 0.26, 0.08, _feuillage(s), 4)
    if s.get("lueur"):
        for x in (0.44, 0.56):
            oeil = ic.ellipse(x, 0.53, 0.022, 0.014)
            ic.piece(oeil, [s["lueur"]] * 2 + ["#ffffff"] * 2, O.M_MAT, profil="plat", contact=False, liseré=False)
            ic.lueur(oeil, s["lueur"], 0.03, 1.4)
    if ident == "explorateur":  # sangle et boussole sur le pan
        ic.piece(ic.trait([(0.22, 0.70), (0.78, 0.86)], 0.04), O.CUIR, O.M_CUIR, profil="bombe")
        ic.piece(ic.ellipse(0.62, 0.81, 0.05, 0.05), O.METAUX["or"], O.M_OR, profil="bombe")
    return ic.pixel()


def casque_set(ident):
    s = SETS[ident]
    if s.get("capuche"):
        return capuche(ident)
    ic = O.Icone_()
    c = O.METAUX[f"set_{ident}"]
    t = O.METAUX[f"trim_{ident}"]
    g = sum(map(ord, ident))
    corne_c = "#d8ccb0" if not s.get("lueur") else "#2a2226"
    if s.get("cornes"):
        corne(ic, 0.25, 0.40, -1, corne_c, 0.30, s.get("lueur"))
        corne(ic, 0.75, 0.40, 1, corne_c, 0.30, s.get("lueur"))
    if s.get("cimier"):
        plume(ic, 0.50, 0.01, 0.34, s.get("cape") or s.get("tissu") or s.get("accent"), 0.22)
    coque = ic.ellipse(0.5, 0.42, 0.29, 0.24) | ic.rect_arrondi(0.21, 0.42, 0.79, 0.84, 0.06)
    ic.piece(coque, c, O.M_METAL, profil="biseau", rayon=0.09)
    # visière selon le set
    if s.get("motif") in ("aretes", "veines", "lave") or ident in ("ancienne", "ultime"):
        fente = ic.poly([(0.27, 0.46), (0.47, 0.52), (0.50, 0.66), (0.53, 0.52), (0.73, 0.46), (0.70, 0.52),
                         (0.53, 0.57), (0.50, 0.72), (0.47, 0.57), (0.30, 0.52)])
    else:
        fente = ic.rect_arrondi(0.27, 0.46, 0.73, 0.52, 0.02) | ic.rect_arrondi(0.47, 0.46, 0.53, 0.68, 0.02)
    ic.piece(fente, O.PIERRE_NOIRE, O.M_MAT, profil="plat", rayon=0.004, contact=False)
    if s.get("lueur"):
        for x in (0.38, 0.62):
            oeil = ic.ellipse(x, 0.49, 0.03, 0.012) & fente
            ic.piece(oeil, [s["lueur"]] * 2 + ["#ffffff"] * 2, O.M_MAT, profil="plat", contact=False, liseré=False)
            ic.lueur(oeil, s["lueur"], 0.03, 1.5)
    ic.piece(ic.rect_arrondi(0.21, 0.39, 0.79, 0.445, 0.02), t, O.M_OR, profil="bombe")
    if not s.get("cimier"):
        ic.piece(ic.rect_arrondi(0.47, 0.16, 0.53, 0.44, 0.03), t, O.M_OR, profil="bombe")
    if s.get("epaulieres") == "ailes":
        aile(ic, 0.22, 0.42, -1, s["accent"], 0.20)
        aile(ic, 0.78, 0.42, 1, s["accent"], 0.20)
    if s.get("col") or s.get("epaulieres") == "fourrure":
        bande_fourrure(ic, 0.20, 0.80, 0.84, 0.07, s.get("fourrure", "#e8e8e8"), g)
    if s.get("epaulieres") in ("feuilles", "mousse"):
        feuilles(ic, 0.30, 0.22, 0.10, _feuillage(s), g)
        feuilles(ic, 0.72, 0.30, 0.09, _feuillage(s), g + 1)
    if s.get("motif") == "vagues":
        ic.piece(ic.poly([(0.42, 0.20), (0.50, 0.05), (0.58, 0.20), (0.54, 0.40), (0.46, 0.40)]), t, O.M_OR, profil="bombe")
    motif_lumineux(ic, s, coque & ~fente & ~ic.rect_arrondi(0.21, 0.38, 0.79, 0.45, 0.02), g)
    if s.get("motif") == "givre":
        ic.eclats([(0.30, 0.70), (0.70, 0.62)], "#f4fbff", 0.03)
    for (x, y) in [(0.25, 0.78), (0.75, 0.78)]:
        O.rivet(ic, x, y, 0.02, f"trim_{ident}")
    return ic.pixel()


def epauliere(ic, s, ident, x, sens, c, t, g):
    ep = s.get("epaulieres", "rondes")
    if ep == "aucune":
        return
    if ep == "fourrure":
        fourrure(ic, x, 0.30, 0.15, 0.12, s.get("fourrure", "#e8e8e8"), g, n=16)
        return
    if ep in ("feuilles", "mousse"):
        ic.piece(ic.ellipse(x, 0.30, 0.13, 0.10), c, O.M_METAL, profil="bombe")
        feuilles(ic, x, 0.27, 0.15, _feuillage(s), g, n=11)
        return
    ic.piece(ic.ellipse(x, 0.30, 0.14, 0.11), c, O.M_METAL, profil="bombe")
    ic.piece(ic.ellipse(x, 0.34, 0.13, 0.07) & ~ic.ellipse(x, 0.30, 0.14, 0.11), c, O.M_METAL, profil="bombe")
    ic.piece(ic.trait([(x - 0.12, 0.37), (x + 0.12, 0.37)], 0.025), t, O.M_OR, profil="bombe")
    if ep == "pointues":
        pal = O.METAUX[f"trim_{ident}"] if s.get("cornes") else c
        ic.piece(ic.poly([(x - 0.04, 0.24), (x + sens * 0.10, 0.07), (x + 0.04, 0.24)]), pal, O.M_METAL, profil="bombe",
                 rayon=0.01)
    elif ep == "ailes":
        aile(ic, x + sens * 0.06, 0.26, sens, s["accent"], 0.18)
    elif ep == "coquilles":
        for k in range(4):
            a = math.radians(200 + k * 35) if sens < 0 else math.radians(-20 - k * 35 + 180)
            ic.piece(ic.trait([(x, 0.33), (x + math.cos(a) * 0.12, 0.33 + math.sin(a) * 0.10)], 0.012), t, O.M_OR,
                     profil="bombe", contact=False)


def plastron_set(ident):
    s = SETS[ident]
    ic = O.Icone_()
    mat = f"tissu_{ident}" if s.get("robe") else f"set_{ident}"
    c = O.METAUX[mat]
    t = O.METAUX[f"trim_{ident}"]
    g = sum(map(ord, ident)) + 11
    if s.get("cape"):
        cape = ic.poly([(0.24, 0.26), (0.76, 0.26), (0.86, 0.94), (0.68, 0.90), (0.50, 0.95), (0.32, 0.90), (0.14, 0.94)])
        ic.piece(cape, _pal("cape_" + s["cape"], s["cape"]), O.M_CUIR, profil="bombe",
                 grain=O.grain_long(ic, (0.5, 0.3), (0, 1), 1.0, 30, g))
    if s.get("robe"):
        torse = [(0.30, 0.22), (0.42, 0.19), (0.50, 0.26), (0.58, 0.19), (0.70, 0.22), (0.74, 0.55),
                 (0.82, 0.94), (0.18, 0.94), (0.26, 0.55)]
        ic.piece(ic.poly(torse), c, O.M_CUIR, profil="bombe", grain=O.grain_long(ic, (0.5, 0.3), (0, 1), 1.1, 40, g))
        ic.piece(ic.trait([(0.20, 0.92), (0.80, 0.92)], 0.03), t, O.M_OR, profil="bombe")
        ic.piece(ic.trait([(0.50, 0.28), (0.50, 0.92)], 0.03), t, O.M_OR, profil="bombe")
    else:
        torse = [(0.29, 0.24), (0.42, 0.20), (0.50, 0.27), (0.58, 0.20), (0.71, 0.24), (0.73, 0.55),
                 (0.66, 0.86), (0.34, 0.86), (0.27, 0.55)]
        matiere = O.M_CUIR if ident == "explorateur" else O.M_METAL
        ic.piece(ic.poly(torse), c, matiere, profil="bombe")
        if ident != "explorateur":
            for y in (0.52, 0.62):  # lames du bas du plastron
                ic.piece(ic.trait([(0.31, y), (0.69, y)], 0.012), c[1:5], O.M_METAL, profil="bombe", contact=False,
                         liseré=False)
            ic.piece(ic.poly([(0.50, 0.30), (0.515, 0.32), (0.515, 0.46), (0.50, 0.48)]), c[2:], O.M_METAL,
                     profil="plat", rayon=0.004, contact=False, liseré=False)
    zone = ic.poly(torse)
    if s.get("tabard"):
        tab = ic.poly([(0.40, 0.30), (0.60, 0.30), (0.62, 0.92), (0.50, 0.97), (0.38, 0.92)])
        ic.piece(tab, O.METAUX[f"tissu_{ident}"], O.M_CUIR, profil="bombe")
        ic.piece(ic.trait([(0.40, 0.31), (0.38, 0.92), (0.50, 0.97), (0.62, 0.92), (0.60, 0.31)], 0.018), t, O.M_OR,
                 profil="bombe", contact=False)
        ecu = ic.poly([(0.44, 0.44), (0.56, 0.44), (0.56, 0.54), (0.50, 0.60), (0.44, 0.54)])
        ic.piece(ecu, t, O.M_OR, profil="bombe")
        ic.piece(ic.rect_arrondi(0.485, 0.46, 0.515, 0.56, 0.005), O.METAUX[f"tissu_{ident}"], O.M_MAT, profil="plat",
                 contact=False)
        zone = zone & ~tab
    if s.get("motif") == "croix":
        croix = ic.rect_arrondi(0.475, 0.32, 0.525, 0.62, 0.01) | ic.rect_arrondi(0.40, 0.40, 0.60, 0.45, 0.01)
        ic.piece(croix, t, O.M_OR, profil="bombe")
        ic.lueur(croix, s.get("lueur", "#fff0b0"), 0.03, 0.6)
    if s.get("motif") == "sangles" or ident == "explorateur":
        ic.piece(ic.trait([(0.32, 0.26), (0.66, 0.80)], 0.035), O.CUIR, O.M_CUIR, profil="bombe")
        ic.piece(ic.rect_arrondi(0.56, 0.58, 0.64, 0.66, 0.01), O.METAUX["or"], O.M_OR, profil="bombe")
        ic.piece(ic.rect_arrondi(0.36, 0.64, 0.48, 0.76, 0.02), O.CUIR, O.M_CUIR, profil="bombe")  # sacoche
    if s.get("motif") == "givre":
        ic.eclats([(0.38, 0.50), (0.62, 0.66)], "#f4fbff", 0.03)
    for x, sens in ((0.24, -1), (0.76, 1)):
        epauliere(ic, s, ident, x, sens, c if not s.get("robe") else O.METAUX[f"trim_{ident}"], t, g + int(x * 10))
    if s.get("col"):
        bande_fourrure(ic, 0.32, 0.68, 0.22, 0.07, s.get("fourrure", "#e8e8e8"), g)
    else:
        ic.piece(ic.trait([(0.42, 0.21), (0.50, 0.28), (0.58, 0.21)], 0.025), t, O.M_OR, profil="bombe")
    if not s.get("robe"):
        ic.piece(ic.rect_arrondi(0.33, 0.70, 0.67, 0.76, 0.02), O.CUIR, O.M_CUIR, profil="bombe")
        ic.piece(ic.rect_arrondi(0.46, 0.685, 0.54, 0.775, 0.015), t, O.M_OR, profil="bombe")
    motif_lumineux(ic, s, zone & ~ic.rect_arrondi(0.33, 0.68, 0.67, 0.78, 0.02), g)
    if s.get("motif") in ("feuilles", "mousse"):
        feuilles(ic, 0.38, 0.80, 0.08, _feuillage(s), g + 5, n=6)
    return ic.pixel()


def jambieres_set(ident):
    s = SETS[ident]
    ic = O.Icone_()
    mat = f"tissu_{ident}" if s.get("robe") else f"set_{ident}"
    c = O.METAUX[mat]
    t = O.METAUX[f"trim_{ident}"]
    g = sum(map(ord, ident)) + 23
    matiere = O.M_CUIR if s.get("robe") or ident == "explorateur" else O.M_METAL
    ic.piece(ic.rect_arrondi(0.27, 0.14, 0.73, 0.26, 0.03), O.CUIR, O.M_CUIR, profil="bombe")
    ic.piece(ic.rect_arrondi(0.45, 0.13, 0.55, 0.27, 0.02), t, O.M_OR, profil="bombe")
    zone = np.zeros((ic.T, ic.T), bool)
    for x0, x1 in ((0.28, 0.48), (0.52, 0.72)):
        jambe = ic.rect_arrondi(x0, 0.24, x1, 0.88, 0.06)
        ic.piece(jambe, c, matiere, profil="bombe")
        zone |= jambe
        cx = (x0 + x1) / 2
        if matiere is O.M_METAL:
            ic.piece(ic.ellipse(cx, 0.56, 0.085, 0.07), c, O.M_METAL, profil="bombe")
            if s.get("epaulieres") == "pointues":
                ic.piece(ic.poly([(cx - 0.03, 0.56), (cx, 0.46), (cx + 0.03, 0.56)]), t, O.M_OR, profil="bombe", rayon=0.006)
            O.rivet(ic, cx, 0.56, 0.018, f"trim_{ident}")
        ic.piece(ic.trait([(x0 + 0.02, 0.85), (x1 - 0.02, 0.85)], 0.025), t, O.M_OR, profil="bombe")
    if s.get("jupe"):
        for k, x in enumerate((0.31, 0.43, 0.57, 0.69)):
            ic.piece(ic.rect_arrondi(x - 0.065, 0.22, x + 0.065, 0.42, 0.03), c, O.M_METAL, profil="bombe")
            ic.piece(ic.trait([(x - 0.05, 0.40), (x + 0.05, 0.40)], 0.015), t, O.M_OR, profil="bombe", contact=False)
    if s.get("motif") in ("feuilles", "mousse"):
        feuilles(ic, 0.36, 0.30, 0.08, _feuillage(s), g, n=6)
        feuilles(ic, 0.64, 0.70, 0.07, _feuillage(s), g + 1, n=5)
    if s.get("motif") == "sable":
        for y in (0.36, 0.66):
            ic.piece(ic.trait([(0.27, y), (0.73, y + 0.03)], 0.03), O.METAUX[f"tissu_{ident}"], O.M_CUIR, profil="bombe")
    motif_lumineux(ic, s, zone, g)
    return ic.pixel()


def bottes_set(ident):
    s = SETS[ident]
    ic = O.Icone_()
    mat = f"tissu_{ident}" if s.get("robe") else f"set_{ident}"
    c = O.METAUX[mat]
    t = O.METAUX[f"trim_{ident}"]
    g = sum(map(ord, ident)) + 37
    matiere = O.M_CUIR if s.get("robe") or ident == "explorateur" else O.M_METAL
    zone = np.zeros((ic.T, ic.T), bool)
    for x0, sens in ((0.20, -1), (0.54, 1)):
        tige = ic.rect_arrondi(x0 + 0.04, 0.28, x0 + 0.22, 0.70, 0.04)
        pied = ic.rect_arrondi(x0 + (0.0 if sens < 0 else 0.04), 0.60, x0 + (0.22 if sens < 0 else 0.26), 0.80, 0.06)
        if s.get("robe"):  # souliers pointus
            pied = pied | ic.poly([(x0 + (0.0 if sens < 0 else 0.22), 0.66), (x0 + (-0.07 if sens < 0 else 0.33), 0.62),
                                   (x0 + (0.0 if sens < 0 else 0.22), 0.78)])
        ic.piece(tige | pied, c, matiere, profil="bombe")
        zone |= tige | pied
        if matiere is O.M_METAL:
            for y in (0.40, 0.52):
                ic.piece(ic.trait([(x0 + 0.05, y), (x0 + 0.21, y)], 0.018), c[1:5], O.M_METAL, profil="bombe", contact=False)
        if s.get("fourrure"):
            fourrure(ic, x0 + 0.13, 0.30, 0.13, 0.06, s["fourrure"], g + int(x0 * 10), n=10)
        else:
            ic.piece(ic.trait([(x0 + 0.04, 0.29), (x0 + 0.22, 0.29)], 0.03), t, O.M_OR, profil="bombe")
        if s.get("epaulieres") == "pointues":
            ic.piece(ic.poly([(x0 + 0.10, 0.78), (x0 + 0.13 + sens * 0.02, 0.88), (x0 + 0.16, 0.78)]), t, O.M_OR,
                     profil="bombe", rayon=0.004)
        if s.get("motif") in ("feuilles", "mousse"):
            feuilles(ic, x0 + 0.12, 0.30, 0.07, _feuillage(s), g + int(x0 * 10), n=5)
    motif_lumineux(ic, s, zone, g)
    return ic.pixel()


def catalogue():
    c = {}
    for m in ("mithril", "adamantite"):
        c[f"lingot_{m}"] = (O.lingot, m)
        c[f"{m}_brut"] = (O.brut, m)
    for ident in SETS:
        for piece in ("casque", "plastron", "jambieres", "bottes"):
            c[f"{piece}_{ident}"] = (icone_3d, ident, piece)
    return c


_MODELES = {}


def icone_3d(ident, piece):
    """Icône rendue depuis le modèle 3D du set : l'objet ressemble exactement à l'armure portée."""
    import apercu3d
    import modeles
    if ident not in _MODELES:
        g, tex, C = modeles.construire(ident, SETS[ident])
        _MODELES[ident] = (tex, C)
    tex, C = _MODELES[ident]
    return apercu3d.icone(C, tex, piece)


# ---------------------------------------------------------------------------------------------- Minecraft

VANILLA = {  # nom des textures de Minecraft : (palette, garniture)
    "iron": ("fer", "fer"), "golden": ("or", "or"), "diamond": ("diamant", "diamant"),
    "netherite": ("netherite", "or"), "chainmail": ("cotte", "cotte"), "copper": ("cuivre", "cuivre"),
    "leather": ("cuir_gris", "cuir_gris"),
}
PORTEES = {"iron": "iron", "golden": "gold", "diamond": "diamond", "netherite": "netherite", "chainmail": "chainmail",
           "copper": "copper", "leather": "leather"}


def armure_portee(metal, trim):
    c, g = O.METAUX[metal], O.METAUX[trim]
    corps = P.Patron(64, 32)
    visage = lambda x, y: ((y >= 3) & (y < 4.5) & (x >= 1) & (x < 7)) | ((y >= 3) & (y < 7) & (x >= 3.3) & (x < 4.7))  # noqa: E731
    corps.boite(0, 0, 8, 8, 8, c, garniture=g, avant={"trous": visage})
    corps.boite(16, 16, 8, 12, 4, c, garniture=g)
    corps.boite(40, 16, 4, 12, 4, c, garniture=g, lignes=(0, 6))
    corps.boite(0, 16, 4, 12, 4, c, garniture=g, lignes=(8, 12))
    jambes = P.Patron(64, 32)
    jambes.boite(16, 16, 8, 12, 4, c, lignes=(8, 12), garniture=g)
    jambes.boite(0, 16, 4, 12, 4, c, lignes=(0, 9), garniture=g)
    return corps.image(), jambes.image()


def pack_vanilla():
    """{chemin relatif dans assets/minecraft/textures : image}"""
    out = {}
    for nom, (pal, trim) in VANILLA.items():
        for piece, f in (("helmet", O.casque), ("chestplate", O.plastron), ("leggings", O.leggings if hasattr(O, "leggings") else O.jambieres),
                         ("boots", O.bottes)):
            out[f"item/{nom}_{piece}.png"] = f(pal, trim)
        if nom == "leather":
            vide = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
            for piece in ("helmet", "chestplate", "leggings", "boots"):
                out[f"item/leather_{piece}_overlay.png"] = vide
        corps, jambes = armure_portee(pal, trim)
        p = PORTEES[nom]
        out[f"entity/equipment/humanoid/{p}.png"] = corps
        out[f"entity/equipment/humanoid_leggings/{p}.png"] = jambes
        if nom == "leather":
            vide = Image.new("RGBA", corps.size, (0, 0, 0, 0))
            out["entity/equipment/humanoid/leather_overlay.png"] = vide
            out["entity/equipment/humanoid_leggings/leather_overlay.png"] = vide
    return out
