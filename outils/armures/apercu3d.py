"""Petit moteur de rendu (projection orthographique + tampon de profondeur) pour prévisualiser les modèles
d'armure sur un mannequin, sans dépendre de l'ordre de dessin. Sert aux aperçus, pas au jeu."""
import math

import numpy as np
from PIL import Image

from modeles import PX, faces_boite


def _rot(yaw, pitch):
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return rx @ ry


class Rendu:
    def __init__(self, w, h, echelle, yaw=math.radians(205), pitch=math.radians(-14), centre=(0, 16, 0)):
        self.w, self.h, self.k = w, h, echelle
        self.R = _rot(yaw, pitch)
        self.c = np.array(centre, float)
        self.rgb = np.zeros((h, w, 3))
        self.a = np.zeros((h, w))
        self.z = np.full((h, w), 1e9)
        self.lum = np.array([0.45, 0.75, -0.5])
        self.lum /= np.linalg.norm(self.lum)

    def proj(self, p):
        q = self.R @ (np.asarray(p, float) - self.c)
        return np.array([self.w / 2 + q[0] * self.k, self.h / 2 - q[1] * self.k, q[2]])

    def face(self, p00, p10, p01, tex, normale):
        n = self.R @ np.asarray(normale, float)
        if n[2] > 0.02:  # face tournée vers l'arrière
            return
        s00, s10, s01 = self.proj(p00), self.proj(p10), self.proj(p01)
        e1, e2 = s10[:2] - s00[:2], s01[:2] - s00[:2]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-6:
            return
        pts = np.array([s00[:2], s10[:2], s01[:2], s10[:2] + e2])
        x0, y0 = np.floor(pts.min(0)).astype(int)
        x1, y1 = np.ceil(pts.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.w - 1), min(y1, self.h - 1)
        if x1 < x0 or y1 < y0:
            return
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1].astype(float) + 0.5
        dx, dy = xx - s00[0], yy - s00[1]
        a = (dx * e2[1] - dy * e2[0]) / det
        b = (e1[0] * dy - e1[1] * dx) / det
        dedans = (a >= 0) & (a < 1) & (b >= 0) & (b < 1)
        if not dedans.any():
            return
        prof = s00[2] + a * (s10[2] - s00[2]) + b * (s01[2] - s00[2])
        t = np.asarray(tex).astype(float) / 255
        th, tw = t.shape[:2]
        u = np.clip((a * tw).astype(int), 0, tw - 1)
        v = np.clip((b * th).astype(int), 0, th - 1)
        texel = t[v, u]
        al = texel[..., 3] if t.shape[2] == 4 else np.ones(a.shape)
        sel = dedans & (al > 0.5)
        zone = self.z[y0:y1 + 1, x0:x1 + 1]
        sel &= prof < zone
        if not sel.any():
            return
        eclair = 0.58 + 0.5 * max(0.0, float(-(self.R @ self.lum) @ n * -1)) if False else \
            0.55 + 0.55 * max(0.0, float(np.dot(np.asarray(normale, float), self.lum)))
        couleur = texel[..., :3] * eclair
        self.rgb[y0:y1 + 1, x0:x1 + 1][sel] = couleur[sel]
        self.a[y0:y1 + 1, x0:x1 + 1][sel] = 1
        zone[sel] = prof[sel]

    def cube(self, o, t, g, textures):
        """textures : dict avant, arriere, est (+x), ouest (−x), dessus, dessous → images (ou None)."""
        x0, y0, z0 = (o[i] - g for i in range(3))
        x1, y1, z1 = (o[i] + t[i] + g for i in range(3))
        F = {
            "avant": ((x1, y1, z0), (x0, y1, z0), (x1, y0, z0), (0, 0, -1)),
            "arriere": ((x0, y1, z1), (x1, y1, z1), (x0, y0, z1), (0, 0, 1)),
            "est": ((x1, y1, z1), (x1, y1, z0), (x1, y0, z1), (1, 0, 0)),
            "ouest": ((x0, y1, z0), (x0, y1, z1), (x0, y0, z0), (-1, 0, 0)),
            "dessus": ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1), (0, 1, 0)),
            "dessous": ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0), (0, -1, 0)),
        }
        for nom, (p00, p10, p01, n) in F.items():
            tex = textures.get(nom)
            if tex is not None:
                self.face(p00, p10, p01, tex, n)

    def image(self):
        return Image.fromarray((np.dstack([np.clip(self.rgb, 0, 1), self.a]) * 255).astype(np.uint8), "RGBA")


def textures_cube(tex, c):
    f = faces_boite(c)
    cr = lambda r: tex.crop((r[0] * PX, r[1] * PX, (r[0] + r[2]) * PX, (r[1] + r[3]) * PX))  # noqa: E731
    return {"avant": cr(f["avant"]), "arriere": cr(f["arriere"]), "ouest": cr(f["cote_e"]), "est": cr(f["cote_o"]),
            "dessus": cr(f["dessus"]), "dessous": cr(f["dessous"])}


def mannequin(r):
    peau = Image.new("RGBA", (8, 8), (64, 58, 54, 255))
    bois = Image.new("RGBA", (8, 8), (122, 98, 68, 255))
    unie = lambda im: {k: im for k in ("avant", "arriere", "est", "ouest", "dessus", "dessous")}  # noqa: E731
    for o, t in (((-4, 24, -4), (8, 8, 8)), ((-4, 12, -2), (8, 12, 4)), ((-8, 12, -2), (4, 12, 4)), ((4, 12, -2), (4, 12, 4)),
                 ((-3.9, 0, -2), (4, 12, 4)), ((-0.1, 0, -2), (4, 12, 4))):
        r.cube(o, t, 0, unie(peau))
    r.cube((-7, -2, -7), (14, 2, 14), 0, unie(bois))


def rendre(C, tex, w=360, h=460, echelle=11.5, yaw=28, pitch=-14):
    r = Rendu(w, h, echelle, math.radians(yaw), math.radians(pitch), centre=(0, 17, 0))
    mannequin(r)
    for c in C:
        r.cube(c.o, c.t, c.g, textures_cube(tex, c))
    return r.image()


OS_PIECES = {"casque": ["casque"], "plastron": ["corps", "brasDroit", "brasGauche"],
             "jambieres": ["jambeDroite", "jambeGauche"], "bottes": ["botteDroite", "botteGauche"]}
VUES = {"casque": (30, -16), "plastron": (22, -10), "jambieres": (12, -6), "bottes": (16, -10)}
ECART = {"brasDroit": -1.0, "brasGauche": 1.0, "jambeDroite": -2.2, "jambeGauche": 2.2, "botteDroite": -2.6,
         "botteGauche": 2.6}


def icone(C, tex, piece, taille=128, marge=0.08):
    """Icône d'une pièce rendue en 3D depuis son modèle, à quatre fois la taille puis réduite (anticrénelage)."""
    from PIL import ImageFilter
    import copy
    sel = []
    for c in C:
        if c.os in OS_PIECES[piece]:
            c2 = copy.copy(c)
            c2.o = [c.o[0] + ECART.get(c.os, 0.0), c.o[1], c.o[2]]
            sel.append(c2)
    yaw, pitch = VUES[piece]
    R = _rot(math.radians(yaw), math.radians(pitch))
    coins = []
    for c in sel:
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    coins.append([c.o[0] - c.g + dx * (c.t[0] + 2 * c.g), c.o[1] - c.g + dy * (c.t[1] + 2 * c.g),
                                  c.o[2] - c.g + dz * (c.t[2] + 2 * c.g)])
    coins = np.array(coins)
    q = (R @ coins.T).T
    centre_v = (q.min(0) + q.max(0)) / 2
    etendue = max(np.ptp(q[:, 0]), np.ptp(q[:, 1]))
    T = taille * 4
    k = T * (1 - 2 * marge) / etendue
    centre = np.linalg.inv(R) @ centre_v
    r = Rendu(T, T, k, math.radians(yaw), math.radians(pitch), centre=centre)
    for c in sel:
        r.cube(c.o, c.t, c.g, textures_cube(tex, c))
    im = r.image()
    petit = im.resize((taille, taille), Image.LANCZOS)
    # contour sombre et doux pour la lisibilité dans l'inventaire
    a = petit.getchannel("A")
    bord = a.filter(ImageFilter.MaxFilter(3))
    contour = Image.new("RGBA", petit.size, (22, 17, 12, 0))
    contour.putalpha(bord.point(lambda v: int(v * 0.85)))
    contour.alpha_composite(petit)
    return contour
