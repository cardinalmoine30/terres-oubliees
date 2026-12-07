"""Modèles 3D GeckoLib des armures (os : casque, corps, brasDroit, brasGauche, jambeDroite, jambeGauche,
botteDroite, botteGauche) et leur texture peinte (UV « boîte », 4 pixels par texel).

Coordonnées Bedrock : y vers le haut, l'avant du personnage vers −z. Les pivots reprennent ceux du modèle
humanoïde de Minecraft (tête et corps à y = 24, bras à ±5 / 22, jambes à ±1,9 / 12)."""
import json
import math

import numpy as np
from PIL import Image
from scipy import ndimage

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rustique"))
from base import hexa, bruit as bruit_p  # noqa: E402

TEX = 128   # taille de la texture en texels
PX = 4      # pixels par texel
PIVOTS = {"casque": (0, 24, 0), "corps": (0, 24, 0), "brasDroit": (-5, 22, 0), "brasGauche": (5, 22, 0),
          "jambeDroite": (-1.9, 12, 0), "jambeGauche": (1.9, 12, 0), "botteDroite": (-1.9, 12, 0),
          "botteGauche": (1.9, 12, 0)}


class Cube:
    def __init__(self, os_, origine, taille, matiere, gonfle=0.0, deco=None):
        self.os = os_
        self.o = list(origine)
        self.t = list(taille)
        self.m = matiere
        self.g = gonfle
        self.deco = deco or {}
        self.uv = None

    def miroir(self, os_):
        o = [-(self.o[0] + self.t[0]), self.o[1], self.o[2]]
        c = Cube(os_, o, self.t, self.m, self.g, dict(self.deco, miroir=True))
        return c


def _cubes_droits(s):
    """Cubes du côté droit (bras et jambe), recopiés en miroir pour le côté gauche."""
    C = []
    ep = s.get("epaulieres", "rondes")
    # bras : canon d'avant-bras et brassard
    C.append(Cube("brasDroit", (-8, 12, -2), (4, 12, 4), "metal", 1.0, {"partie": "bras"}))
    C.append(Cube("brasDroit", (-8.5, 12.5, -2.5), (5, 3, 5), "accent", 0.35))
    if ep in ("rondes", "pointues", "coquilles", "ailes"):
        C.append(Cube("brasDroit", (-9.6, 20.5, -3.2), (5.8, 3.6, 6.4), "metal", 0.2, {"partie": "epauliere"}))
        C.append(Cube("brasDroit", (-9.9, 20.3, -3.5), (6.4, 0.8, 7.0), "accent", 0.1))
        if ep == "pointues":
            C.append(Cube("brasDroit", (-9.0, 24.2, -0.8), (1.6, 2.6, 1.6), "accent" if s.get("cornes") else "metal", 0.0))
        if ep == "ailes":
            C.append(Cube("brasDroit", (-10.6, 21.5, -1.0), (1.0, 5.0, 4.0), "accent", 0.0, {"partie": "aile"}))
        if ep == "coquilles":
            C.append(Cube("brasDroit", (-9.2, 24.0, -2.2), (4.6, 1.2, 4.4), "accent", 0.0))
    elif ep == "fourrure":
        C.append(Cube("brasDroit", (-9.8, 20.0, -3.3), (6.2, 4.2, 6.6), "fourrure", 0.2))
    elif ep in ("feuilles", "mousse"):
        C.append(Cube("brasDroit", (-9.6, 20.4, -3.2), (5.8, 3.8, 6.4), "feuillage", 0.2))
    # jambière : cuissard + genouillère
    C.append(Cube("jambeDroite", (-3.9, 4, -2), (4, 8, 4), "metal", 0.6, {"partie": "jambe"}))
    C.append(Cube("jambeDroite", (-3.5, 5.2, -3.0), (3.2, 2.6, 0.8), "accent", 0.1))
    if s.get("jupe"):
        C.append(Cube("jambeDroite", (-4.3, 8.0, -2.6), (4.8, 4.2, 5.2), "metal", 0.15, {"partie": "tassette"}))
    if s.get("robe"):
        C.append(Cube("jambeDroite", (-4.2, 1.0, -2.5), (4.6, 11.0, 5.0), "tissu", 0.2, {"partie": "robe"}))
    # botte : tige, pointe, revers
    C.append(Cube("botteDroite", (-3.9, 0, -2), (4, 5, 4), "metal", 1.0, {"partie": "botte"}))
    C.append(Cube("botteDroite", (-3.6, 0, -3.9), (3.4, 1.8, 1.2), "metal", 0.2))
    if s.get("fourrure"):
        C.append(Cube("botteDroite", (-4.5, 4.6, -2.6), (5.2, 1.8, 5.2), "fourrure", 0.4))
    else:
        C.append(Cube("botteDroite", (-4.3, 4.6, -2.4), (4.8, 1.0, 4.8), "accent", 0.3))
    return C


def cubes(s):
    C = []
    # casque
    if s.get("capuche"):
        C.append(Cube("casque", (-4, 24, -4), (8, 8, 8), "tissu", 1.5, {"partie": "capuche"}))
        C.append(Cube("casque", (-4.2, 21.0, 1.8), (8.4, 3.5, 3.0), "tissu", 0.3, {"partie": "drape"}))
        if s.get("groupe") in ("metal", "regionale") and s.get("metal"):
            C.append(Cube("casque", (-4, 24, -4), (8, 8, 8), "metal", 1.05, {"partie": "heaume_sous"}))
    else:
        C.append(Cube("casque", (-4, 24, -4), (8, 8, 8), "metal", 1.0, {"partie": "heaume"}))
        C.append(Cube("casque", (-4.5, 24.5, -4.5), (9, 1.0, 9), "accent", 0.25))
    if s.get("cimier"):
        C.append(Cube("casque", (-0.75, 33.0, -4.6), (1.5, 2.2, 9.2), "accent", 0.0, {"partie": "cimier"}))
    if s.get("cornes"):
        for sens in (-1, 1):
            x0 = -7.2 if sens < 0 else 5.2
            C.append(Cube("casque", (x0, 29.0, -1.0), (2.0, 2.0, 2.0), "corne", 0.0))
            x1 = -7.6 if sens < 0 else 6.1
            C.append(Cube("casque", (x1, 31.0, -0.75), (1.5, 3.0, 1.5), "corne", 0.0))
            C.append(Cube("casque", (x1 + (0.0 if sens < 0 else 0.3), 34.0, -0.5), (1.2, 2.0, 1.0), "corne", 0.0))
    if s.get("sorcier_chapeau"):
        pass
    # corps
    C.append(Cube("corps", (-4, 12, -2), (8, 12, 4), "metal", 1.05, {"partie": "torse"}))
    C.append(Cube("corps", (-4.2, 12.2, -2.2), (8.4, 1.2, 4.4), "cuir", 0.9, {"partie": "ceinture"}))
    if s.get("col") or s.get("fourrure") and s.get("epaulieres") == "fourrure":
        C.append(Cube("corps", (-5.0, 22.2, -3.0), (10, 2.6, 6), "fourrure", 0.5, {"partie": "col"}))
    else:
        C.append(Cube("corps", (-4.4, 23.0, -2.4), (8.8, 1.2, 4.8), "accent", 0.6))
    if s.get("cape"):
        C.append(Cube("corps", (-4.6, 6.0, 3.3), (9.2, 18.0, 0.6), "cape", 0.0, {"partie": "cape"}))
    if s.get("tabard"):
        C.append(Cube("corps", (-2.6, 5.0, -3.6), (5.2, 17.0, 0.5), "tissu", 0.0, {"partie": "tabard"}))
    if s.get("robe"):
        C.append(Cube("corps", (-4.4, 11.0, -2.4), (8.8, 2.0, 4.8), "accent", 0.7))
    if s.get("groupe") == "regionale" and s.get("feuillage") and s.get("epaulieres") in ("feuilles", "mousse"):
        C.append(Cube("corps", (-4.6, 19.0, -3.2), (9.2, 3.5, 0.8), "feuillage", 0.0))
    droits = _cubes_droits(s)
    C += droits
    noms = {"brasDroit": "brasGauche", "jambeDroite": "jambeGauche", "botteDroite": "botteGauche"}
    C += [c.miroir(noms[c.os]) for c in droits]
    return C


# ---------------------------------------------------------------------------------------------- UV

def _taille_uv(c):
    w, h, d = (math.ceil(v - 1e-6) for v in c.t)
    w, h, d = max(w, 1), max(h, 1), max(d, 1)
    return w, h, d, 2 * (w + d), d + h


def placer_uv(C):
    """Rangement en étagères des patrons de boîte dans la texture TEX×TEX."""
    ordre = sorted(C, key=lambda c: -_taille_uv(c)[4])
    x = y = rang = 0
    for c in ordre:
        w, h, d, L, H = _taille_uv(c)
        if x + L > TEX:
            x, y, rang = 0, y + rang, 0
        if y + H > TEX:
            raise ValueError("texture d'armure trop petite")
        c.uv = (x, y)
        x += L
        rang = max(rang, H)


def geo(C, ident):
    os_ = {}
    for nom, piv in PIVOTS.items():
        os_[nom] = {"name": nom, "pivot": list(piv), "cubes": []}
    for c in C:
        cube = {"origin": [round(v, 3) for v in c.o], "size": [round(v, 3) for v in c.t], "uv": list(c.uv)}
        if c.g:
            cube["inflate"] = round(c.g, 3)
        if c.deco.get("miroir"):
            cube["mirror"] = True
        os_[c.os]["cubes"].append(cube)
    return {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": f"geometry.terresoubliees.armure_{ident}", "texture_width": TEX,
                        "texture_height": TEX, "visible_bounds_width": 4, "visible_bounds_height": 4,
                        "visible_bounds_offset": [0, 1.5, 0]},
        "bones": list(os_.values())}]}


# ---------------------------------------------------------------------------------------------- peinture

def rampe(hexcol, n=6):
    """Teintes d'une matière, de l'ombre à la lumière (léger décalage de teinte)."""
    c = hexa(hexcol)
    out = []
    for i in range(n):
        t = i / (n - 1)
        f = 0.45 + 0.9 * t
        col = np.clip(c * f, 0, 1)
        col = col * (1 - 0.12 * (1 - t)) + np.array([0.05, 0.05, 0.12]) * 0.12 * (1 - t)  # ombres un peu froides
        col = col + (np.array([1.0, 0.95, 0.82]) - col) * 0.12 * t * t                    # lumières un peu chaudes
        out.append(col)
    return np.array(out)


def faces_boite(c):
    """Rectangles (u, v, largeur, hauteur) de chaque face, en texels : top, bottom, droite(est), avant, gauche, arriere."""
    w, h, d, _, _ = _taille_uv(c)
    u, v = c.uv
    return {"dessus": (u + d, v, w, d), "dessous": (u + d + w, v, w, d), "cote_e": (u, v + d, d, h),
            "avant": (u + d, v + d, w, h), "cote_o": (u + d + w, v + d, d, h), "arriere": (u + 2 * d + w, v + d, w, h)}


class Peintre:
    def __init__(self, s, graine):
        self.s = s
        self.n = TEX * PX
        self.rgb = np.zeros((self.n, self.n, 3))
        self.a = np.zeros((self.n, self.n))
        self.rng = np.random.default_rng(graine)
        self.g = graine

    def bruit(self, w, h, beta=1.6, graine=0, aniso=(1.0, 1.0)):
        n = max(w, h)
        n2 = 1 << int(math.ceil(math.log2(max(n, 8))))
        b = bruit_p(self.g * 13 + graine, beta, aniso=aniso, n=n2)
        return b[:h, :w]

    def zone(self, r):
        u, v, w, h = r
        return slice(v * PX, (v + h) * PX), slice(u * PX, (u + w) * PX), w * PX, h * PX

    def peindre(self, c):
        for nom, r in faces_boite(c).items():
            sy, sx, W, H = self.zone(r)
            if W <= 0 or H <= 0:
                continue
            rgb, a = self.matiere(c, nom, W, H)
            self.rgb[sy, sx] = rgb
            self.a[sy, sx] = a

    # -- matières
    def matiere(self, c, face, W, H):
        s = self.s
        m = c.m
        g = self.rng.integers(0, 10000)
        yy, xx = np.mgrid[0:H, 0:W].astype(float)
        bord = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
        a = np.ones((H, W))
        if m in ("metal", "accent", "corne"):
            base = {"metal": s["metal"], "accent": s.get("accent", s["metal"]),
                    "corne": "#d8ccb0" if s.get("lueur") is None else "#2a2226"}[m]
            r = rampe(base)
            t = 0.55 + 0.08 * self.bruit(W, H, 1.8, g) + 0.03 * self.bruit(W, H, 0.9, g + 1)
            cote = face in ("avant", "arriere", "cote_e", "cote_o")
            if m == "metal" and cote and H >= 5 * PX:
                # lames superposées : chaque lame est éclairée en haut et s'assombrit vers le bas, joint sombre
                pas = 3 * PX if H >= 9 * PX else 2 * PX
                loc = (yy % pas) / pas
                t = t + 0.22 * (0.5 - loc) - 0.35 * (loc > 0.9)
                t = t + 0.12 * (loc < 0.12)
            t = t + 0.22 * np.clip(1 - bord / (1.0 * PX), 0, 1) * np.where(yy < H / 2, 1, -0.6)  # arêtes
            t = t - 0.18 * np.clip(yy / H - 0.7, 0, 1)
            if m == "metal" and W >= 4 * PX and H >= 4 * PX and face in ("avant", "arriere", "cote_e", "cote_o"):
                for (x, y) in ((1.2, 1.2), (W / PX - 1.2, 1.2), (1.2, H / PX - 1.2), (W / PX - 1.2, H / PX - 1.2)):
                    d = np.hypot(xx - x * PX, yy - y * PX)
                    t = t + 0.35 * np.clip(1 - d / (0.55 * PX), 0, 1)
                rayures = np.clip(self.bruit(W, H, 0.6, g + 2, aniso=(1.0, 8.0)) - 1.6, 0, 1)
                t = t + 0.2 * rayures
            rgb = self.ton(r, t)
            if m == "metal" and cote and W >= 4 * PX and H >= 4 * PX and s.get("accent"):
                # liseré de garniture sur le pourtour (bas surtout)
                lis = (yy >= H - 0.9 * PX) | ((bord < 0.55 * PX) & (yy < 0.55 * PX))
                rgb = np.where(lis[..., None], self.ton(rampe(s["accent"]), 0.62 + 0.1 * self.bruit(W, H, 1.0, g + 5)), rgb)
            if m == "corne":
                rgb = rgb * (0.75 + 0.35 * (yy / H))[..., None]
        elif m == "fourrure":
            r = rampe(s.get("fourrure", "#e8e8e8"))
            meches = self.bruit(W, H, 1.2, g, aniso=(1.0, 6.0))
            t = 0.62 + 0.18 * meches + 0.08 * self.bruit(W, H, 0.8, g + 1)
            t = t - 0.25 * (yy / H)
            rgb = self.ton(r, t)
            if face in ("avant", "arriere", "cote_e", "cote_o"):  # bas effiloché
                frange = H - (0.6 * PX + 0.9 * PX * (0.5 + 0.5 * self.bruit(W, 1, 1.0, g + 3)[0]))
                a = (yy < frange[None, :]).astype(float)
        elif m in ("tissu", "cape"):
            col = s.get("cape") if m == "cape" else s.get("tissu", s["metal"])
            r = rampe(col)
            plis = self.bruit(W, H, 2.2, g, aniso=(1.0, 8.0))
            trame = np.sin(xx * 2.2) * np.sin(yy * 2.2) * 0.04
            t = 0.55 + 0.15 * plis + trame + 0.03 * self.bruit(W, H, 0.7, g + 1)
            rgb = self.ton(r, t)
            ourlet = (yy >= H - 0.8 * PX) | (xx < 0.5 * PX) | (xx >= W - 0.5 * PX)
            if face in ("dessus", "dessous"):
                ourlet = np.zeros_like(ourlet)
            if s.get("accent"):
                rgb = np.where(ourlet[..., None], self.ton(rampe(s["accent"]), 0.6 + 0 * t), rgb)
            if face == "avant" and c.deco.get("partie") == "capuche":  # ouverture du visage
                ouvert = (xx > W * 0.18) & (xx < W * 0.82) & (yy > H * 0.28) & (yy < H * 0.98)
                a = np.where(ouvert, 0.0, 1.0)
                ombre = ndimage.gaussian_filter(ouvert.astype(float), PX * 0.8)
                rgb = rgb * (1 - 0.5 * ombre[..., None])
            if m == "cape" and face in ("avant", "arriere"):
                frange = H - 0.8 * PX * (0.5 + 0.5 * self.bruit(W, 1, 1.0, g + 4)[0])
                a = a * (yy < frange[None, :])
        elif m == "cuir":
            r = rampe("#5a3a24")
            t = 0.5 + 0.1 * self.bruit(W, H, 1.5, g) + 0.05 * self.bruit(W, H, 0.7, g + 1)
            rgb = self.ton(r, t)
            couture = (np.abs(yy - H * 0.5) < 0.25 * PX) & ((xx // (PX * 0.75)) % 2 == 0)
            rgb = np.where(couture[..., None], self.ton(rampe("#c8a878"), 0.5 + 0 * t), rgb)
            if face == "avant":  # boucle
                b = (np.abs(xx - W / 2) < 0.9 * PX) & (yy > H * 0.1) & (yy < H * 0.9)
                rgb = np.where(b[..., None], self.ton(rampe(s.get("accent", "#c9a144")), 0.75 + 0 * t), rgb)
        elif m == "feuillage":
            from matieres import feuillage
            r = rampe(s.get("feuillage", "#4e7a2e"))
            t = 0.5 + 0.2 * self.bruit(W, H, 1.0, g) + 0.1 * self.bruit(W, H, 2.0, g + 1)
            rgb = self.ton(r, t)
            if face in ("avant", "arriere", "cote_e", "cote_o"):
                frange = H - (0.8 * PX + 1.2 * PX * (0.5 + 0.5 * self.bruit(W, 1, 0.8, g + 3)[0]))
                a = (yy < frange[None, :]).astype(float)
        else:
            rgb, a = np.full((H, W, 3), 0.5), a
        rgb = self.motif(c, face, rgb, W, H, xx, yy, g)
        return np.clip(rgb, 0, 1), a

    def ton(self, r, t):
        t = np.clip(t, 0, 0.999) * (len(r) - 1)
        i = np.floor(t).astype(int)
        f = (t - i)[..., None]
        return r[i] * (1 - f) + r[np.minimum(i + 1, len(r) - 1)] * f

    def lueur(self, rgb, masque, couleur, rayon=0.8):
        halo = ndimage.gaussian_filter(masque.astype(float), PX * rayon) * 1.6
        c = hexa(couleur)
        rgb = rgb * (1 - masque[..., None]) + c * masque[..., None]
        return rgb + np.clip(halo, 0, 1)[..., None] * c * 0.35 * (1 - masque[..., None])

    def motif(self, c, face, rgb, W, H, xx, yy, g):
        """Décors propres au set, sur les grandes faces de métal (et le visage du heaume)."""
        s = self.s
        partie = c.deco.get("partie", "")
        grande = c.m == "metal" and face in ("avant", "arriere", "cote_e", "cote_o") and W >= 3 * PX and H >= 3 * PX
        if partie in ("heaume",) and face == "avant":
            fente = ((np.abs(yy - H * 0.42) < 0.45 * PX) & (np.abs(xx - W / 2) < W * 0.36)) | \
                    ((np.abs(xx - W / 2) < 0.45 * PX) & (yy > H * 0.42) & (yy < H * 0.75))
            rgb = rgb * np.where(fente[..., None], 0.12, 1.0)
            if s.get("lueur"):
                yeux = fente & (np.abs(yy - H * 0.42) < 0.45 * PX) & (np.abs(np.abs(xx - W / 2) - W * 0.18) < W * 0.08)
                rgb = self.lueur(rgb, yeux, s["lueur"], 0.6)
        if not grande:
            return rgb
        mot = s.get("motif", "")
        l = s.get("lueur")
        if mot == "lave" or mot == "veines" or mot == "circuits" or mot == "eclairs":
            if mot == "circuits":
                lignes = ((xx // PX) % 5 == 2) & (self.bruit(W, H, 2.0, g + 7) > 0.3) | \
                         ((yy // PX) % 4 == 1) & (self.bruit(W, H, 2.0, g + 8) > 0.5)
            elif mot == "eclairs":
                b = self.bruit(W, H, 1.8, g + 7, aniso=(1.0, 0.3))
                lignes = np.abs(b) < 0.08
            else:
                b = self.bruit(W, H, 2.0 if mot == "lave" else 1.6, g + 7)
                lignes = np.abs(b) < (0.12 if mot == "lave" else 0.07)
            rgb = self.lueur(rgb, lignes.astype(float) * 0.95, l or "#ff6a1a", 0.7)
        elif mot == "runes" and face in ("avant", "cote_e", "cote_o"):
            m = np.zeros((H, W), bool)
            for _ in range(int(W * H / (PX * PX * 10)) + 1):
                x0, y0 = self.rng.integers(PX, max(PX + 1, W - 2 * PX)), self.rng.integers(PX, max(PX + 1, H - 2 * PX))
                for _k in range(3):
                    dx, dy = self.rng.integers(-1, 2, 2) * PX
                    x1, y1 = np.clip(x0 + dx, 0, W - 1), np.clip(y0 + dy, 0, H - 1)
                    for t in np.linspace(0, 1, 2 * PX):
                        m[int(y0 + (y1 - y0) * t), int(x0 + (x1 - x0) * t)] = True
                    x0, y0 = x1, y1
            m = ndimage.binary_dilation(m, iterations=1)
            rgb = self.lueur(rgb, m.astype(float), l or "#c070ff", 0.6)
        elif mot == "filigrane":
            b = self.bruit(W, H, 2.2, g + 7)
            lignes = (np.abs(np.sin(b * 6)) < 0.18) & (np.clip(1 - np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / (2.5 * PX), 0, 1) > 0)
            rgb = np.where(lignes[..., None], self.ton(rampe(s["accent"]), 0.7 + 0 * xx), rgb)
        elif mot == "givre":
            f = np.clip(1 - yy / (H * 0.45), 0, 1) * 0 + np.clip((yy - H * 0.6) / (H * 0.4), 0, 1)
            cristal = (self.bruit(W, H, 0.9, g + 7) + 1.6 * f) > 1.4
            rgb = np.where(cristal[..., None], rgb * 0.4 + hexa("#eef6fb") * 0.6, rgb)
        elif mot in ("feuilles", "mousse"):
            tache = self.bruit(W, H, 1.6, g + 7) + (1.2 * (yy / H) if mot == "mousse" else 0) > 0.9
            r = rampe(s.get("feuillage", "#4e7a2e"))
            rgb = np.where(tache[..., None], self.ton(r, 0.5 + 0.2 * self.bruit(W, H, 0.8, g + 8)), rgb)
        elif mot == "sable":
            bandes = ((yy // (PX * 2)) % 2 == 0) & (self.bruit(W, H, 2.0, g + 7) > -0.3)
            rgb = np.where(bandes[..., None], self.ton(rampe(s.get("tissu", "#e2d2a8")), 0.55 + 0.1 * self.bruit(W, H, 1.0, g + 8)), rgb)
        elif mot == "vagues":
            onde = np.abs(np.sin(xx / (PX * 1.2)) * PX * 0.9 + (yy % (PX * 3)) - PX * 1.5) < PX * 0.25
            rgb = np.where(onde[..., None], hexa(s["accent"]) * 0.9, rgb)
        elif mot in ("croix", "blason") and face == "avant" and partie == "torse":
            cx, cy = W / 2, H * 0.38
            if mot == "croix":
                m = ((np.abs(xx - cx) < 0.7 * PX) & (np.abs(yy - cy) < H * 0.22)) | \
                    ((np.abs(yy - (cy - H * 0.05)) < 0.7 * PX) & (np.abs(xx - cx) < W * 0.25))
                rgb = self.lueur(rgb, m.astype(float), s["accent"], 0.5)
            else:
                ecu = (np.abs(xx - cx) < W * 0.22) & (yy > H * 0.18) & (yy < H * 0.55) & \
                      (np.abs(xx - cx) < W * 0.22 * np.clip((H * 0.62 - yy) / (H * 0.18), 0, 1) + 0.01)
                rgb = np.where(ecu[..., None], hexa(s["accent"]) * 0.85, rgb)
                tour = ecu & (np.abs(xx - cx) < W * 0.08) & (yy > H * 0.26) & (yy < H * 0.48)
                rgb = np.where(tour[..., None], hexa(s["tissu"]) * 0.8, rgb)
        elif mot == "aretes":
            ar = np.abs(((xx + yy * 0.6) % (PX * 6)) - PX * 3) < PX * 0.35
            rgb = np.where(ar[..., None], rgb * 1.35, rgb)
            if l:
                rgb = self.lueur(rgb, (ar & (self.bruit(W, H, 2.0, g + 9) > 0.8)).astype(float), l, 0.5)
        elif mot == "sangles" and partie == "torse" and face in ("avant", "arriere"):
            sangle = np.abs((xx - W * 0.2) - (yy * 0.55)) < PX * 0.9
            rgb = np.where(sangle[..., None], self.ton(rampe("#4a3020"), 0.5 + 0 * xx), rgb)
        elif mot == "etoiles":
            et = np.zeros((H, W))
            for _ in range(max(2, int(W * H / (PX * PX * 18)))):
                x0, y0 = self.rng.integers(0, W), self.rng.integers(0, H)
                et[max(0, y0 - 1):y0 + 2, x0] = 1
                et[y0, max(0, x0 - 1):x0 + 2] = 1
            rgb = self.lueur(rgb, et, l or "#e8d8ff", 0.5)
        return rgb

    def image(self):
        rgba = np.dstack([self.rgb, self.a])
        return Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA")


def construire(ident, s):
    C = cubes(dict(s, groupe=s.get("groupe")))
    placer_uv(C)
    p = Peintre(s, sum(map(ord, ident)))
    for c in C:
        p.peindre(c)
    return geo(C, ident), p.image(), C


ANIMATION_VIDE = {"format_version": "1.8.0", "animations": {}}
