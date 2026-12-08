"""Créatures des Terres Oubliées : modèles GeckoLib détaillés, textures peintes et animations.

- Loup des neiges (Marches du Givre) : grand loup à collerette, mâchoire mobile, queue en panache.
- Sanglier (Hautes Terres, Sylve) : garrot haut, crinière, groin et défenses recourbées.
- Cerf (Hautes Terres, Sylve) : long cou, ramure à andouillers, miroir blanc, robe tachetée.

Format : géométrie Bedrock (celle de GeckoLib et de Blockbench), 1 unité = 1/16 de bloc, l'avant vers −z.
Rotations des os en degrés (convention Blockbench : X positif = museau vers le bas, queue vers le haut).
Texture peinte directement en pixel art, 2 pixels par texel (densité des blocs 32×32)."""
import json
import math

import numpy as np
from PIL import Image

PX = 2


def hexa(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def rampe(h, n=6, ombre=0.55, lumiere=1.22, chaleur=0.05):
    """Teintes d'une couleur, de l'ombre (plus froide) à la lumière (plus chaude)."""
    c = hexa(h)
    out = []
    for i in range(n):
        t = i / (n - 1)
        k = ombre + (lumiere - ombre) * t
        dec = np.array([chaleur, 0.0, -chaleur]) * (t - 0.5)
        out.append(np.clip(c * k + dec, 0, 1))
    return np.array(out)


# ============================================================================================ modèle

class Cube:
    def __init__(self, os_, origine, taille, peau, gonfle=0.0, rot=None, pivot=None):
        self.os = os_
        self.o = [float(v) for v in origine]
        self.t = [int(v) for v in taille]
        self.peau = peau
        self.gonfle = gonfle
        self.rot = rot
        self.pivot = pivot
        self.uv = None

    def faces(self):
        w, h, d = self.t
        u, v = self.uv
        return {"dessus": (u + d, v, w, d), "dessous": (u + d + w, v, w, d), "est": (u, v + d, d, h),
                "avant": (u + d, v + d, w, h), "ouest": (u + d + w, v + d, d, h), "arriere": (u + 2 * d + w, v + d, w, h)}


class Modele:
    def __init__(self, ident, tex=(128, 128)):
        self.ident = ident
        self.os = {}
        self.C = []
        self.tex = tex

    def os_(self, nom, pivot, parent=None, rot=None):
        b = {"name": nom, "pivot": [round(v, 3) for v in pivot], "cubes": []}
        if parent:
            b["parent"] = parent
        if rot:
            b["rotation"] = list(rot)
        self.os[nom] = b

    def cube(self, os_, o, t, peau, **k):
        c = Cube(os_, o, t, peau, **k)
        self.C.append(c)
        return c

    def placer_uv(self):
        W, H = self.tex
        x = y = rang = 0
        for c in sorted(self.C, key=lambda c: (-(c.t[1] + c.t[2]), -(2 * c.t[0] + 2 * c.t[2]))):
            w, h, d = c.t
            L, Ht = 2 * (w + d), d + h
            if x + L > W:
                x, y, rang = 0, y + rang, 0
            if y + Ht > H:
                raise ValueError(f"texture de {self.ident} trop petite")
            c.uv = (x, y)
            x += L
            rang = max(rang, Ht)

    def geo(self):
        for b in self.os.values():
            b["cubes"] = []
        for c in self.C:
            cube = {"origin": [round(v, 3) for v in c.o], "size": c.t, "uv": list(c.uv)}
            if c.gonfle:
                cube["inflate"] = c.gonfle
            if c.rot:
                cube["rotation"] = list(c.rot)
                cube["pivot"] = [round(v, 3) for v in c.pivot]
            self.os[c.os]["cubes"].append(cube)
        W, H = self.tex
        return {"format_version": "1.12.0", "minecraft:geometry": [{
            "description": {"identifier": f"geometry.terresoubliees.{self.ident}", "texture_width": W,
                            "texture_height": H, "visible_bounds_width": 4, "visible_bounds_height": 3.5,
                            "visible_bounds_offset": [0, 1.25, 0]},
            "bones": list(self.os.values())}]}


# ============================================================================================ peinture

class Fourrure:
    """Matière : dégradé (dessus clair, dessous sombre) et mèches (traits courts plus clairs ou plus sombres),
    sur une rampe de 6 teintes (pixels nets, pas de dégradé lisse)."""

    def __init__(self, couleur, meches=0.22, sens="v", contraste=1.0):
        self.r = rampe(couleur)
        self.meches = meches
        self.sens = sens
        self.contraste = contraste

    def __call__(self, face, W, H, rng):
        yy = np.mgrid[0:H, 0:W][0].astype(float)
        if face == "dessus":
            val = np.full((H, W), 3.8)
        elif face == "dessous":
            val = np.full((H, W), 1.5)
        else:
            val = 3.9 - 2.2 * self.contraste * (yy / max(H - 1, 1)) ** 1.3
        val = val + rng.normal(0, 0.18, (H, W))
        for _ in range(int(W * H * self.meches / 6)):
            x, y = rng.integers(0, W), rng.integers(0, H)
            long = rng.integers(2, 5)
            d = rng.choice([-1.1, 0.9])
            if self.sens == "v" or face in ("dessus", "dessous"):
                val[y:y + long, x] += d
            else:
                val[y, x:x + long] += d
        return self.r[np.clip(np.round(val), 0, 5).astype(int)]


class Uni(Fourrure):
    """Matière lisse (corne, ivoire, sabot) : dégradé doux de haut en bas, presque sans mèches."""

    def __init__(self, couleur):
        super().__init__(couleur, meches=0.02, contraste=0.7)


def peindre(modele, graine):
    W, H = modele.tex
    rgb = np.zeros((H * PX, W * PX, 3))
    a = np.zeros((H * PX, W * PX))
    rng = np.random.default_rng(graine)
    for c in modele.C:
        for face, (u, v, w, h) in c.faces().items():
            if w <= 0 or h <= 0:
                continue
            rgb[v * PX:(v + h) * PX, u * PX:(u + w) * PX] = c.peau(face, w * PX, h * PX, rng)
            a[v * PX:(v + h) * PX, u * PX:(u + w) * PX] = 1
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a]) * 255).astype(np.uint8), "RGBA")


def avec(base, **decor):
    """Matière de base + décorations par face (« cotes » = les quatre côtés, « toutes » = toutes les faces)."""
    def peau(face, W, H, rng):
        img = base(face, W, H, rng)
        liste = list(decor.get(face, [])) + list(decor.get("toutes", []))
        if face in ("est", "ouest", "avant", "arriere"):
            liste += list(decor.get("cotes", []))
        for f in liste:
            img = f(img, face, W, H, rng)
        return img
    return peau


# ---- décorations

def bande_dessus(couleur, part=0.4, irregulier=1):
    """Dos d'une autre couleur : la face du dessus et le haut des côtés, bord déchiqueté."""
    r = rampe(couleur)

    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "dessus":
            return r[np.clip(np.round(3.4 + rng.normal(0, 0.35, (H, W))), 0, 5).astype(int)]
        if face in ("est", "ouest", "avant", "arriere"):
            for x in range(W):
                lim = max(0, int(H * part) + int(rng.integers(-irregulier, irregulier + 1)) * PX // 2)
                col = 3.2 - 1.2 * np.arange(lim) / max(H, 1) + rng.normal(0, 0.3, lim)
                img[:lim, x] = r[np.clip(np.round(col), 0, 5).astype(int)]
        return img
    return f


def bas_clair(couleur, part=0.3):
    """Ventre, gorge, bas des flancs plus clairs."""
    r = rampe(couleur)

    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "dessous":
            return r[np.clip(np.round(3.2 + rng.normal(0, 0.3, (H, W))), 0, 5).astype(int)]
        if face in ("est", "ouest", "avant", "arriere"):
            for x in range(W):
                lim = int(H * (1 - part)) + int(rng.integers(-1, 2)) * PX // 2
                n = H - lim
                if n > 0:
                    img[lim:, x] = r[np.clip(np.round(3.4 + rng.normal(0, 0.3, n)), 0, 5).astype(int)]
        return img
    return f


def bout_sombre(couleur, part=0.25, cote="bas"):
    """Pattes ou oreilles à bout sombre (sabots, chaussettes, pointes)."""
    r = rampe(couleur)

    def f(img, face, W, H, rng):
        img = img.copy()
        if face in ("est", "ouest", "avant", "arriere"):
            n = max(1, int(round(H * part)))
            zone = slice(H - n, H) if cote == "bas" else slice(0, n)
            img[zone] = r[np.clip(np.round(2.2 + rng.normal(0, 0.3, (n, W))), 0, 5).astype(int)]
        elif (face == "dessous" and cote == "bas") or (face == "dessus" and cote == "haut"):
            img[:] = r[2]
        return img
    return f


def yeux(iris, hauteur=0.35, ecart=1.0, sourcil=None, cerne=None):
    """Deux yeux sur la face avant : contour sombre, iris, reflet blanc, sourcil ou cerne éventuels."""
    def f(img, face, W, H, rng):
        img = img.copy()
        y = int(H * hauteur)
        for x in (int(ecart * PX), W - int(ecart * PX) - 2 * PX):
            if cerne is not None:
                img[max(y - 1, 0):y + PX + 1, max(x - 1, 0):x + 2 * PX + 1] = hexa(cerne)
            img[y:y + PX, x:x + 2 * PX] = hexa("#16121a")
            img[y:y + PX, x + (PX if x < W / 2 else 0):x + (2 * PX if x < W / 2 else PX)] = hexa(iris)
            img[y:y + 1, x + (PX if x < W / 2 else 0):x + (PX if x < W / 2 else 0) + 1] = np.array([1.0, 1.0, 0.96])
            if sourcil is not None:
                img[max(y - 1, 0):y, x:x + 2 * PX] = hexa(sourcil)
        return img
    return f


def truffe(couleur, hauteur=0.0, largeur=0.5, epaisseur=1):
    def f(img, face, W, H, rng):
        img = img.copy()
        l = max(PX, int(W * largeur) // PX * PX)
        x0 = (W - l) // 2
        y0 = int(H * hauteur)
        e = epaisseur * PX
        img[y0:y0 + e, x0:x0 + l] = hexa(couleur)
        img[y0:y0 + 1, x0 + 1:x0 + l - 1] = hexa(couleur) * 0.5 + 0.35
        if l >= 2 * PX:
            img[y0 + e - 1:y0 + e, x0:x0 + 1] = hexa(couleur) * 0.4
            img[y0 + e - 1:y0 + e, x0 + l - 1:x0 + l] = hexa(couleur) * 0.4
        return img
    return f


def narines(couleur):
    def f(img, face, W, H, rng):
        img = img.copy()
        for x in (PX, W - 2 * PX):
            img[H // 2 - PX // 2:H // 2 + PX // 2, x:x + PX] = hexa(couleur)
        return img
    return f


def bouche(couleur="#2a1e1e", dents=None):
    def f(img, face, W, H, rng):
        img = img.copy()
        img[0:1, :] = hexa(couleur)
        if dents:
            for x in (PX // 2, W - PX // 2 - 1):
                img[0:PX, x:x + 1] = hexa(dents)
        return img
    return f


def taches(couleur, densite=0.02, zone=(0.0, 0.55)):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "dessous":
            return img
        for _ in range(max(1, int(W * H * densite / (PX * PX)))):
            x = int(rng.integers(0, max(1, W - PX)))
            y = int(rng.integers(int(H * zone[0]), max(int(H * zone[0]) + 1, int(H * zone[1]))))
            img[y:y + PX, x:x + PX] = hexa(couleur)
        return img
    return f


def miroir(couleur):
    """Arrière-train blanc (miroir du cerf), bordé de sombre."""
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "arriere":
            r = rampe(couleur)
            img[:, :] = r[np.clip(np.round(3.6 + rng.normal(0, 0.3, (H, W))), 0, 5).astype(int)]
            img[:, :PX // 2] = r[1] * 0.4
            img[:, W - PX // 2:] = r[1] * 0.4
        return img
    return f


def interieur_oreille(couleur):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "avant" and W > PX and H > PX:
            img[PX // 2:H - PX // 2, PX // 2:W - PX // 2] = hexa(couleur)
        return img
    return f


def griffes(couleur="#d8d2c4"):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "avant":
            for x in range(1, W, max(2, W // 3)):
                img[H - 2:H, x:x + 1] = hexa(couleur)
        return img
    return f


# ============================================================================================ créatures

def _patte(M, nom, pivot, cubes, rot=None):
    M.os_(nom, pivot, "corps_racine", rot)
    for o, t, peau in cubes:
        M.cube(nom, o, t, peau)


def loup_des_neiges():
    M = Modele("loup_des_neiges", (128, 128))
    blanc, dos, ombre = "#e9eef2", "#8696ab", "#5d6a7c"
    corps = avec(Fourrure(blanc, meches=0.25), cotes=[bande_dessus(dos, 0.42), bas_clair("#f7f8f6", 0.25)],
                 dessus=[bande_dessus(dos)])
    collerette = avec(Fourrure(blanc, meches=0.35), cotes=[bande_dessus(dos, 0.25)], dessus=[bande_dessus(dos)])
    tete = avec(Fourrure(blanc, meches=0.15), dessus=[bande_dessus(dos)], cotes=[bande_dessus(dos, 0.3)],
                avant=[yeux("#86d0ff", 0.42, ecart=1.0, sourcil="#4d5868")])
    museau = avec(Fourrure("#f2f4f2", meches=0.08), avant=[truffe("#1a1a20", 0.0, 0.6)], dessus=[bande_dessus("#9aa8b8")])
    machoire = avec(Fourrure("#f4f4f0", meches=0.05), avant=[bouche("#3a2a2e", "#f4efe2")])
    oreille = avec(Fourrure(dos, meches=0.1), avant=[interieur_oreille("#c9b4b4")], cotes=[bout_sombre(ombre, 0.3, "haut")])
    patte = avec(Fourrure(blanc, meches=0.18), cotes=[bout_sombre("#cfd6dc", 0.2)], avant=[griffes()])
    queue = avec(Fourrure(blanc, meches=0.3), cotes=[bande_dessus(dos, 0.55)], dessus=[bande_dessus(dos)])
    M.os_("corps_racine", (0, 0, 0))
    M.os_("body", (0, 13, 0), "corps_racine")
    M.cube("body", (-5, 9, -9), (10, 10, 9), corps)
    M.cube("body", (-4, 9.5, -1), (8, 8, 10), corps)
    M.cube("body", (-6, 10.5, -11), (12, 10, 5), collerette)
    M.cube("body", (-2, 18.5, -7), (4, 2, 8), collerette)
    M.os_("head", (0, 16, -10), "body", (6, 0, 0))
    M.cube("head", (-4, 13, -17), (8, 7, 7), tete)
    M.cube("head", (-5, 12, -14), (10, 5, 3), collerette)
    M.cube("head", (-2, 14, -22), (4, 3, 5), museau)
    M.os_("jaw", (0, 14, -16), "head")
    M.cube("jaw", (-2, 12, -21), (4, 2, 5), machoire)
    for s, nom in ((-1, "ear_left"), (1, "ear_right")):
        M.os_(nom, (s * 2.5, 20, -14), "head", (0, 0, s * 12))
        M.cube(nom, (s * 2.5 - 1.5, 20, -15), (3, 4, 2), oreille)
        M.cube(nom, (s * 2.5 - 1, 24, -14.5), (2, 2, 1), oreille)
    for s, nom in ((-1, "leg_front_left"), (1, "leg_front_right")):
        x = s * 2.75
        _patte(M, nom, (x, 11, -5), [((x - 2, 5, -7), (4, 7, 4), patte), ((x - 1.5, 1, -6.5), (3, 5, 3), patte),
                                     ((x - 2, 0, -7.5), (4, 2, 4), patte)])
    for s, nom in ((-1, "leg_back_left"), (1, "leg_back_right")):
        x = s * 2.5
        _patte(M, nom, (x, 12, 6), [((x - 2.5, 6, 3), (5, 7, 6), corps), ((x - 1.5, 1, 6), (3, 6, 3), patte),
                                    ((x - 2, 0, 5), (4, 2, 4), patte)])
    M.os_("tail", (0, 16, 9), "body", (-35, 0, 0))
    M.cube("tail", (-2, 14, 9), (4, 4, 6), queue)
    M.os_("tail_tip", (0, 16, 15), "tail", (-15, 0, 0))
    M.cube("tail_tip", (-1.5, 14.5, 15), (3, 3, 5), avec(Fourrure("#f4f6f8", meches=0.2), dessus=[bande_dessus(ombre)]))
    return M, 501


def sanglier():
    M = Modele("sanglier", (128, 128))
    poil, sombre, gris, groin = "#4d3d31", "#261e18", "#7a6656", "#b88d84"
    corps = avec(Fourrure(poil, meches=0.4, contraste=1.1), cotes=[taches(gris, 0.03, (0.0, 0.6))],
                 dessus=[bande_dessus(sombre)])
    tete = avec(Fourrure(poil, meches=0.3), avant=[yeux("#3a2410", 0.25, ecart=1.0, sourcil=sombre)],
                dessus=[bande_dessus(sombre)])
    museau = avec(Fourrure(gris, meches=0.15), dessus=[bande_dessus(poil)])
    disque = avec(Uni(groin), avant=[narines("#3a2226")])
    ivoire = avec(Uni("#efe6cf"), cotes=[bout_sombre("#a89a7c", 0.3, "bas")])
    crete = Fourrure(sombre, meches=0.5)
    patte = avec(Fourrure(poil, meches=0.25), cotes=[bout_sombre("#1c1714", 0.3)])
    oreille = avec(Fourrure(poil, meches=0.2), avant=[interieur_oreille("#7a5048")])
    M.os_("corps_racine", (0, 0, 0))
    M.os_("body", (0, 10, 0), "corps_racine")
    M.cube("body", (-5, 5, -8), (10, 11, 9), corps)
    M.cube("body", (-4.5, 5, 0), (9, 9, 9), corps)
    M.cube("body", (-1.5, 15, -8), (3, 3, 9), crete)
    M.cube("body", (-1, 13, 1), (2, 2, 6), crete)
    M.os_("head", (0, 11, -8), "body", (16, 0, 0))
    M.cube("head", (-4, 5, -15), (8, 8, 7), tete)
    M.cube("head", (-4.5, 4, -12), (9, 2, 4), crete)
    M.cube("head", (-2.5, 5, -20), (5, 5, 5), museau)
    M.cube("head", (-3, 5.5, -21), (6, 4, 1), disque)
    for s in (-1, 1):
        x = s * 3.5
        M.cube("head", (x - 0.5, 6, -19.5), (1, 5, 1), ivoire)
        M.cube("head", (x - 0.5 + s * 0.5, 10, -18.5), (1, 2, 1), ivoire)
    for s, nom in ((-1, "ear_left"), (1, "ear_right")):
        M.os_(nom, (s * 3.5, 13, -11), "head", (-10, 0, s * 25))
        M.cube(nom, (s * 3.5 - 1, 13, -11.5), (2, 3, 1), oreille)
    for s, nom in ((-1, "leg_front_left"), (1, "leg_front_right")):
        x = s * 3
        _patte(M, nom, (x, 6, -4), [((x - 1.5, 0, -5.5), (3, 6, 3), patte)])
    for s, nom in ((-1, "leg_back_left"), (1, "leg_back_right")):
        x = s * 2.75
        _patte(M, nom, (x, 7, 5.5), [((x - 2, 3, 3.5), (4, 5, 5), corps), ((x - 1.5, 0, 5), (3, 4, 3), patte)])
    M.os_("tail", (0, 13, 9), "body", (25, 0, 0))
    M.cube("tail", (-0.5, 8, 9), (1, 5, 1), crete)
    M.cube("tail", (-1, 6, 9), (2, 2, 1), crete)
    return M, 502


def cerf():
    M = Modele("cerf", (128, 128))
    robe, sombre, blanc, bois = "#9c6a42", "#5b3c26", "#f1e8d8", "#dacca8"
    corps = avec(Fourrure(robe, meches=0.18), cotes=[taches(blanc, 0.012, (0.1, 0.45)), bas_clair(blanc, 0.22)],
                 dessus=[bande_dessus(sombre)], arriere=[miroir(blanc)])
    cou = avec(Fourrure(robe, meches=0.15), avant=[bas_clair(blanc, 0.9)], cotes=[bande_dessus(sombre, 0.15)])
    tete = avec(Fourrure(robe, meches=0.1), avant=[yeux("#24180f", 0.3, ecart=0.5, cerne="#efe6d6")],
                dessus=[bande_dessus(sombre)])
    museau = avec(Fourrure("#8c5e3a", meches=0.08), avant=[truffe("#16100c", 0.0, 0.7)])
    oreille = avec(Fourrure(robe, meches=0.08), avant=[interieur_oreille("#e6d2bc")])
    ramure = avec(Uni(bois), cotes=[bout_sombre("#8a7a5a", 0.25, "bas")])
    patte = avec(Fourrure(robe, meches=0.12), cotes=[bout_sombre("#1c1612", 0.18)])
    cuisse = avec(Fourrure(robe, meches=0.15), dessus=[bande_dessus(sombre)], arriere=[miroir(blanc)])
    M.os_("corps_racine", (0, 0, 0))
    M.os_("body", (0, 15, 0), "corps_racine")
    M.cube("body", (-4, 13, -8), (8, 8, 16), corps)
    M.cube("body", (-3.5, 12.5, -9), (7, 8, 3), corps)
    M.os_("tail", (0, 20, 8), "body", (-20, 0, 0))
    M.cube("tail", (-1, 17, 8), (2, 3, 1), avec(Fourrure(robe), arriere=[miroir(blanc)]))
    M.os_("neck", (0, 18, -7), "body", (28, 0, 0))
    M.cube("neck", (-2, 16, -10), (4, 10, 4), cou)
    M.os_("head", (0, 26, -9), "neck", (-28, 0, 0))
    M.cube("head", (-2.5, 25, -14), (5, 5, 6), tete)
    M.cube("head", (-1.5, 25, -18), (3, 3, 4), museau)
    for s, nom in ((-1, "ear_left"), (1, "ear_right")):
        M.os_(nom, (s * 2.5, 29, -11), "head", (0, 0, -s * 30))
        M.cube(nom, (s * 2.5 + (0 if s > 0 else -3), 28.5, -11.5), (3, 2, 1), oreille)
    for s, nom in ((-1, "antler_left"), (1, "antler_right")):
        M.os_(nom, (s * 1.5, 30, -11), "head", (-12, 0, s * 22))
        x = s * 1.5 - 0.5
        M.cube(nom, (x, 30, -11.5), (1, 6, 1), ramure)
        M.cube(nom, (x, 32, -13.5), (1, 1, 2), ramure)
        M.cube(nom, (x, 36, -11.5), (1, 4, 1), ramure)
        M.cube(nom, (x + s * 1, 35, -11.5), (1, 1, 1), ramure)
        M.cube(nom, (x + s * 2, 35, -11.5), (1, 3, 1), ramure)
        M.cube(nom, (x, 38, -13.5), (1, 1, 2), ramure)
        M.cube(nom, (x, 40, -11.5), (1, 2, 1), ramure)
    for s, nom in ((-1, "leg_front_left"), (1, "leg_front_right")):
        x = s * 2.2
        _patte(M, nom, (x, 13, -6), [((x - 1.5, 7, -7.5), (3, 6, 3), cuisse), ((x - 1, 0, -7), (2, 8, 2), patte)])
    for s, nom in ((-1, "leg_back_left"), (1, "leg_back_right")):
        x = s * 2.2
        _patte(M, nom, (x, 15, 6), [((x - 2, 7, 3.5), (4, 8, 5), cuisse), ((x - 1, 0, 6), (2, 8, 2), patte)])
    return M, 503


CREATURES = {"loup_des_neiges": loup_des_neiges, "sanglier": sanglier, "cerf": cerf}


# ============================================================================================ animations

def _cle(temps, valeurs):
    return {(f"{t:.3f}".rstrip("0").rstrip(".") if t else "0.0"): [round(v, 2) for v in val] for t, val in zip(temps, valeurs)}


def _onde(ampl, duree, phase=0.0, axe=0, n=12):
    temps = [duree * i / n for i in range(n + 1)]
    vals = []
    for t in temps:
        v = [0.0, 0.0, 0.0]
        v[axe] = ampl * math.sin(2 * math.pi * t / duree + phase)
        vals.append(v)
    return _cle(temps, vals)


def animations(ident):
    pattes = {"leg_front_left": 0.0, "leg_back_right": 0.0, "leg_front_right": math.pi, "leg_back_left": math.pi}
    repos, marche, course = {}, {}, {}
    if ident == "cerf":
        repos["neck"] = {"rotation": _onde(2.5, 5.0)}
        repos["tail"] = {"rotation": _onde(8, 1.5)}
        marche["neck"] = {"rotation": _onde(4, 0.6)}
    else:
        repos["head"] = {"rotation": _onde(3, 4.0, 0, 1)}
        repos["tail"] = {"rotation": _onde(6, 2.4, 0, 1)}
        marche["head"] = {"rotation": _onde(3, 0.5)}
        marche["tail"] = {"rotation": _onde(10, 1.0, 0, 1)}
        course["tail"] = {"rotation": _onde(18, 0.5, 0, 1)}
    repos["ear_left"] = {"rotation": _onde(6, 3.0, 0, 2)}
    repos["ear_right"] = {"rotation": _onde(6, 3.0, 2.0, 2)}
    repos["body"] = {"position": _onde(0.25, 4.0, 0, 1)}
    duree = 1.2 if ident == "cerf" else 1.0
    for p, ph in pattes.items():
        marche[p] = {"rotation": _onde(26, duree, ph)}
        course[p] = {"rotation": _onde(44, duree / 2, ph)}
    marche["body"] = {"position": _onde(0.4, duree / 2, 0, 1)}
    course["body"] = {"rotation": _onde(4, duree / 2, 0.6)}
    anims = {
        "misc.idle": {"loop": True, "animation_length": 5.0 if ident == "cerf" else 4.0, "bones": repos},
        "move.walk": {"loop": True, "animation_length": duree, "bones": marche},
        "move.run": {"loop": True, "animation_length": duree / 2, "bones": course},
    }
    if ident == "loup_des_neiges":
        anims["attack.bite"] = {"loop": False, "animation_length": 0.45, "bones": {
            "head": {"rotation": _cle([0, 0.12, 0.25, 0.45], [[0, 0, 0], [-22, 0, 0], [14, 0, 0], [0, 0, 0]]),
                     "position": _cle([0, 0.12, 0.25, 0.45], [[0, 0, 0], [0, 1, -1], [0, -1, -3], [0, 0, 0]])},
            "jaw": {"rotation": _cle([0, 0.12, 0.22, 0.45], [[0, 0, 0], [32, 0, 0], [0, 0, 0], [0, 0, 0]])}}}
    if ident == "sanglier":
        anims["attack.strike"] = {"loop": False, "animation_length": 0.5, "bones": {
            "head": {"rotation": _cle([0, 0.15, 0.3, 0.5], [[0, 0, 0], [22, 0, 0], [-32, 0, 0], [0, 0, 0]])},
            "body": {"position": _cle([0, 0.15, 0.3, 0.5], [[0, 0, 0], [0, 0, 1], [0, 0, -2], [0, 0, 0]])}}}
    if ident == "cerf":
        anims["misc.eat"] = {"loop": False, "animation_length": 3.0, "bones": {
            "neck": {"rotation": _cle([0, 0.5, 2.5, 3.0], [[0, 0, 0], [70, 0, 0], [70, 0, 0], [0, 0, 0]])},
            "head": {"rotation": _cle([0, 0.5, 2.5, 3.0], [[0, 0, 0], [-15, 0, 0], [-15, 0, 0], [0, 0, 0]])}}}
    return {"format_version": "1.8.0", "animations": anims}


def construire(ident):
    M, graine = CREATURES[ident]()
    M.placer_uv()
    tex = peindre(M, graine)
    return M.geo(), tex, animations(ident), M


# ============================================================================================ aperçus

def _mat(rx, ry, rz):
    """Rotation dans le repère « Java » de Blockbench (x inversé par rapport au Bedrock) : R = Rz·Ry·Rx."""
    ax, ay, az = math.radians(-rx), math.radians(-ry), math.radians(rz)
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def transformations(M, pose=None):
    """Matrice et translation de chaque os (repère Java : x = −x du Bedrock), avec une pose éventuelle
    (os → rotation supplémentaire en degrés, comme une image clé d'animation)."""
    pose = pose or {}
    T = {}

    def calc(nom):
        if nom in T:
            return T[nom]
        b = M.os[nom]
        p = np.array([-b["pivot"][0], b["pivot"][1], b["pivot"][2]])
        r = np.array(b.get("rotation", [0, 0, 0]), float) + np.array(pose.get(nom, [0, 0, 0]), float)
        R = _mat(*r)
        local = (R, p - R @ p)
        if "parent" in b:
            Rp, tp = calc(b["parent"])
            T[nom] = (Rp @ local[0], Rp @ local[1] + tp)
        else:
            T[nom] = local
        return T[nom]
    for n in M.os:
        calc(n)
    return T


def dessiner(r, ident, pose=None, decalage=(0, 0, 0), lacet=0.0):
    """Dessine la créature dans une scène rendu3d (unités : blocs ; lacet en degrés autour de la verticale)."""
    geo, tex, _, M = construire(ident)
    t = np.asarray(tex).astype(float) / 255
    W, H = tex.size
    T = transformations(M, pose)
    k = 1 / 16
    ca, sa = math.cos(math.radians(lacet)), math.sin(math.radians(lacet))
    Ry = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    dx = np.array(decalage, float)

    def uv(rect):
        u, v, ww, hh = rect
        return (u * PX / W, v * PX / H, (u + ww) * PX / W, (v + hh) * PX / H)
    for c in M.C:
        R, tr = T[c.os]
        x0, x1 = -(c.o[0] + c.t[0]), -c.o[0]
        y0, y1 = c.o[1], c.o[1] + c.t[1]
        z0, z1 = c.o[2], c.o[2] + c.t[2]

        def P(x, y, z):
            return Ry @ ((R @ np.array([x, y, z]) + tr) * k) + dx
        f = c.faces()
        quads = {
            "avant": (P(x1, y1, z0), P(x0, y1, z0), P(x1, y0, z0)),
            "arriere": (P(x0, y1, z1), P(x1, y1, z1), P(x0, y0, z1)),
            "est": (P(x1, y1, z1), P(x1, y1, z0), P(x1, y0, z1)),
            "ouest": (P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z0)),
            "dessus": (P(x1, y1, z1), P(x0, y1, z1), P(x1, y1, z0)),
            "dessous": (P(x1, y0, z0), P(x0, y0, z0), P(x1, y0, z1)),
        }
        for nom, (p0, p1, p2) in quads.items():
            r.quad(p0, p1 - p0, p2 - p0, t, uv(f[nom]))


# ============================================================================================ œufs

def oeuf(fond, taches_, graine):
    """Œuf d'apparition 32×32 dessiné en pixel art (forme, ombrage, taches, contour sombre)."""
    from scipy import ndimage
    rng = np.random.default_rng(graine)
    N = 32
    yy, xx = np.mgrid[0:N, 0:N].astype(float) + 0.5
    cx, cy = 16, 17.5
    ry = 12.5
    rx = 9.5 + 1.2 * (yy - cy) / ry
    dedans = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    lum = 0.55 + 0.6 * np.clip(1 - np.hypot((xx - cx + 3.5) / 9, (yy - cy + 5) / 12), 0, 1)
    r = rampe(fond, 5)
    rgb = r[np.clip(np.round(lum * 4 - 0.6), 0, 4).astype(int)]
    rt = rampe(taches_, 3)
    for _ in range(9):
        x, y = rng.integers(9, 23), rng.integers(8, 28)
        t = rng.integers(1, 3)
        rgb[y:y + t + 1, x:x + t + 1] = rt[1]
        rgb[y:y + 1, x:x + 1] = rt[2]
    a = dedans.astype(float)
    bord = ndimage.binary_dilation(dedans) & ~dedans
    rgb[bord] = rampe(fond, 5)[0] * 0.45
    a[bord] = 1
    return Image.fromarray((np.dstack([rgb, a]) * 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    for ident in CREATURES:
        g, t, a, M = construire(ident)
        t.save(f"/tmp/{ident}.png")
        print(ident, t.size, len(M.C), "cubes")
    print(json.dumps(animations("loup_des_neiges"))[:120])
