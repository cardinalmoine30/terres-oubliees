"""Créatures des Terres Oubliées : modèles GeckoLib (cubes), textures en pixel art et animations.

- Loup des neiges (Marches du Givre) : prédateur en meute, fourrure blanche, dos gris-bleu.
- Sanglier (Hautes Terres, Sylve) : neutre, charge quand on l'attaque, défenses d'ivoire.
- Cerf (Hautes Terres, Sylve) : craintif, ramure de bois clair.

Coordonnées Bedrock (1 unité = 1/16 de bloc), l'avant vers −z. La texture est peinte directement en pixel art,
à 2 pixels par texel (même densité que les blocs 32×32)."""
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


class Cube:
    def __init__(self, os_, origine, taille, matiere, **deco):
        self.os = os_
        self.o = [float(v) for v in origine]
        self.t = [int(v) for v in taille]
        self.m = matiere
        self.deco = deco
        self.uv = None

    def faces(self):
        w, h, d = self.t
        u, v = self.uv
        return {"dessus": (u + d, v, w, d), "dessous": (u + d + w, v, w, d), "cote_e": (u, v + d, d, h),
                "avant": (u + d, v + d, w, h), "cote_o": (u + d + w, v + d, d, h), "arriere": (u + 2 * d + w, v + d, w, h)}


class Modele:
    def __init__(self, ident, tex=(64, 64)):
        self.ident = ident
        self.os = {}
        self.C = []
        self.tex = tex

    def os_(self, nom, pivot, parent=None):
        self.os[nom] = {"name": nom, "pivot": list(pivot), "cubes": []}
        if parent:
            self.os[nom]["parent"] = parent

    def cube(self, os_, o, t, m, **deco):
        c = Cube(os_, o, t, m, **deco)
        self.C.append(c)
        return c

    def placer_uv(self):
        W, H = self.tex
        x = y = rang = 0
        for c in sorted(self.C, key=lambda c: -(c.t[1] + c.t[2]) * 100 - (2 * c.t[0] + 2 * c.t[2])):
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
        for c in self.C:
            cube = {"origin": [round(v, 3) for v in c.o], "size": c.t, "uv": list(c.uv)}
            self.os[c.os]["cubes"].append(cube)
        W, H = self.tex
        return {"format_version": "1.12.0", "minecraft:geometry": [{
            "description": {"identifier": f"geometry.terresoubliees.{self.ident}", "texture_width": W,
                            "texture_height": H, "visible_bounds_width": 3, "visible_bounds_height": 3,
                            "visible_bounds_offset": [0, 1, 0]},
            "bones": list(self.os.values())}]}


# ============================================================================================ peinture

class Peintre:
    def __init__(self, modele, couleurs, graine):
        self.M = modele
        self.k = couleurs
        W, H = modele.tex
        self.rgb = np.zeros((H * PX, W * PX, 3))
        self.a = np.zeros((H * PX, W * PX))
        self.rng = np.random.default_rng(graine)

    def peindre(self):
        for c in self.M.C:
            for face, (u, v, w, h) in c.faces().items():
                if w <= 0 or h <= 0:
                    continue
                rgb = self.face(c, face, w * PX, h * PX)
                self.rgb[v * PX:(v + h) * PX, u * PX:(u + w) * PX] = rgb
                self.a[v * PX:(v + h) * PX, u * PX:(u + w) * PX] = 1
        return Image.fromarray((np.dstack([np.clip(self.rgb, 0, 1), self.a]) * 255).astype(np.uint8), "RGBA")

    def poil(self, W, H, verticaux=True):
        """Mèches de fourrure : bruit allongé, quantifié sur la rampe (pas de dégradé lisse)."""
        r = self.rng
        n = r.normal(0, 1, (H, W))
        if verticaux:
            n = (n + np.roll(n, 1, 0) + np.roll(n, 2, 0)) / 1.7
        else:
            n = (n + np.roll(n, 1, 1) + np.roll(n, 2, 1)) / 1.7
        return n

    def ton(self, m, valeur):
        ramp = rampe(self.k[m])
        i = np.clip(np.round(valeur), 0, len(ramp) - 1).astype(int)
        return ramp[i]

    def face(self, c, face, W, H):
        m = c.m
        yy, xx = np.mgrid[0:H, 0:W].astype(float)
        cote = face in ("avant", "arriere", "cote_e", "cote_o")
        base = 3.0
        if face == "dessus":
            base = 3.8
        elif face == "dessous":
            base = 1.6
        elif cote:
            base = 3.6 - 1.6 * (yy / max(H - 1, 1))
        val = base + 0.75 * self.poil(W, H, verticaux=cote)
        rgb = self.ton(m, val)
        d = c.deco
        # Dos d'une autre couleur (selle du loup, dos du cerf)
        if "dos" in d and (face == "dessus" or (cote and face in ("cote_e", "cote_o"))):
            limite = H * d.get("dos_part", 0.45) if cote else H + 1
            sel = (yy < limite + self.rng.integers(-1, 2, (H, W))) if cote else np.ones((H, W), bool)
            rgb2 = self.ton(d["dos"], val + 0.3)
            rgb[sel] = rgb2[sel]
        if "ventre" in d and (face == "dessous" or (cote and face in ("cote_e", "cote_o"))):
            sel = np.ones((H, W), bool) if face == "dessous" else (yy > H * 0.72 + self.rng.integers(-1, 2, (H, W)))
            rgb[sel] = self.ton(d["ventre"], val + 0.6)[sel]
        if d.get("taches") and face in ("dessus", "cote_e", "cote_o"):
            for _ in range(max(1, W * H // 90)):
                x, y = self.rng.integers(0, W), self.rng.integers(0, max(1, int(H * 0.6)))
                rgb[y:y + PX, x:x + PX] = self.ton(d["taches"], 4.6)
        # Pieds : sabots ou pattes sombres
        if "pied" in d and cote:
            hp = d.get("pied_h", 2) * PX
            rgb[H - hp:] = self.ton(d["pied"], 2.0 + 0.5 * self.poil(W, hp)[:hp])
        if "pied" in d and face == "dessous":
            rgb[:] = self.ton(d["pied"], 1.5)
        # Visage
        if face == "avant" and "yeux" in d:
            self.visage(rgb, W, H, d)
        if face == "avant" and "nez" in d:
            couleur, forme = d["nez"]
            cx = W // 2
            if forme == "truffe":
                rgb[0:PX, cx - PX:cx + PX] = hexa(couleur)
                rgb[0:1, cx - PX:cx - PX + 1] = hexa(couleur) * 0.6 + 0.4
                rgb[H - PX:H, PX:W - PX] = self.ton("dos", 1.2)  # babines sombres
            elif forme == "groin":
                rgb[:, :] = self.ton("groin", 3.2 + 0.4 * self.poil(W, H))
                rgb[H // 2 - PX // 2:H // 2 + PX // 2 + 1, PX:PX * 2] = hexa(couleur)
                rgb[H // 2 - PX // 2:H // 2 + PX // 2 + 1, W - PX * 2:W - PX] = hexa(couleur)
            elif forme == "museau":
                rgb[0:PX, cx - PX:cx + PX] = hexa(couleur)
        if face == "avant" and d.get("crocs"):
            rgb[H - PX:H, PX:PX * 2] = hexa("#f0ece0")
            rgb[H - PX:H, W - PX * 2:W - PX] = hexa("#f0ece0")
        if d.get("oreille_int") and face == "avant":
            rgb[PX:H, PX // 2:W - PX // 2] = self.ton(d["oreille_int"], 2.5)
        if m in ("ivoire", "bois_cerf"):
            rgb[:] = self.ton(m, 3.2 + 0.9 * (1 - yy / max(H - 1, 1)) + 0.3 * self.poil(W, H))
        return rgb

    def visage(self, rgb, W, H, d):
        couleur, hauteur = d["yeux"]
        y = int(H * hauteur)
        ecart = d.get("ecart", 1)
        for x in (ecart * PX, W - (ecart + 1) * PX):
            rgb[y:y + PX, x:x + PX] = hexa(couleur)
            rgb[y:y + 1, x:x + 1] = np.array([1.0, 1.0, 0.95])
            if d.get("sourcils"):
                rgb[max(y - 1, 0):y, max(x - 1, 0):x + PX + 1] = self.ton(d["sourcils"], 1.0)


# ============================================================================================ créatures

def _pattes(M, positions, taille, mat, **deco):
    for nom, (x, y, z) in positions.items():
        M.os_(nom, (x, y, z), "root")
        w, h, d = taille
        M.cube(nom, (x - w / 2, y - h, z - d / 2), taille, mat, **deco)


def loup_des_neiges():
    M = Modele("loup_des_neiges", (64, 64))
    M.os_("root", (0, 0, 0))
    M.os_("body", (0, 11, 0), "root")
    M.cube("body", (-4, 8, -6), (8, 7, 14), "fourrure", dos="dos", dos_part=0.4, ventre="ventre")
    M.cube("body", (-5, 7, -10), (10, 10, 6), "fourrure", dos="dos", dos_part=0.3)
    M.os_("head", (0, 14, -10), "body")
    M.cube("head", (-3.5, 11, -16), (7, 7, 6), "fourrure", yeux=("#2a3c58", 0.38), sourcils="dos", dos="dos",
           dos_part=0.25)
    M.cube("head", (-2, 11, -20), (4, 4, 4), "fourrure", nez=("#1c1a1e", "truffe"), crocs=True)
    M.cube("head", (-3.5, 18, -13), (2, 3, 2), "dos", oreille_int="ventre")
    M.cube("head", (1.5, 18, -13), (2, 3, 2), "dos", oreille_int="ventre")
    M.cube("head", (-4.5, 10.5, -12), (9, 4, 2), "fourrure")
    M.os_("tail", (0, 14, 8), "body")
    M.cube("tail", (-1.5, 11, 8), (3, 3, 4), "fourrure", dos="dos")
    M.cube("tail", (-1.5, 8, 11), (3, 4, 3), "fourrure", dos="dos")
    _pattes(M, {"leg_front_left": (-2.5, 9, -6), "leg_front_right": (2.5, 9, -6), "leg_back_left": (-2.5, 9, 5.5),
                "leg_back_right": (2.5, 9, 5.5)}, (3, 9, 3), "fourrure", pied="dos", pied_h=1)
    return M, {"fourrure": "#e6ecef", "dos": "#8a98a8", "ventre": "#f6f6f2", "groin": "#000000"}


def sanglier():
    M = Modele("sanglier", (64, 64))
    M.os_("root", (0, 0, 0))
    M.os_("body", (0, 10, 0), "root")
    M.cube("body", (-5, 6, -7), (10, 9, 15), "soies", ventre="ventre", taches="soies_claires")
    M.cube("body", (-1.5, 15, -7), (3, 2, 11), "crete")
    M.os_("head", (0, 12, -7), "body")
    M.cube("head", (-4, 6, -14), (8, 8, 7), "soies", yeux=("#1a1210", 0.32), sourcils="crete", ecart=1)
    M.cube("head", (-2.5, 6, -17), (5, 4, 3), "soies", nez=("#3a1e1e", "groin"))
    M.cube("head", (-3.5, 9, -17), (1, 3, 1), "ivoire")
    M.cube("head", (2.5, 9, -17), (1, 3, 1), "ivoire")
    M.cube("head", (-4.5, 13, -10), (2, 3, 1), "crete")
    M.cube("head", (2.5, 13, -10), (2, 3, 1), "crete")
    M.os_("tail", (0, 13, 8), "body")
    M.cube("tail", (-0.5, 9, 8), (1, 4, 1), "crete")
    _pattes(M, {"leg_front_left": (-3, 6, -4.5), "leg_front_right": (3, 6, -4.5), "leg_back_left": (-3, 6, 5),
                "leg_back_right": (3, 6, 5)}, (3, 6, 3), "soies", pied="sabot", pied_h=1)
    return M, {"soies": "#5a4030", "soies_claires": "#7a5a40", "crete": "#2c221c", "ventre": "#6e5644",
               "groin": "#b58a80", "ivoire": "#ece2c8", "sabot": "#2a2420"}


def cerf():
    M = Modele("cerf", (64, 64))
    M.os_("root", (0, 0, 0))
    M.os_("body", (0, 14, 0), "root")
    M.cube("body", (-3.5, 12, -7), (7, 7, 14), "pelage", ventre="gorge", taches="gorge")
    M.cube("body", (-1, 16, 7), (2, 3, 1), "gorge")
    M.os_("head", (0, 18, -6), "body")
    M.cube("head", (-2, 16, -9), (4, 9, 4), "pelage", ventre="gorge")
    M.cube("head", (-2.5, 23, -14), (5, 5, 6), "pelage", yeux=("#16100c", 0.3), ecart=0)
    M.cube("head", (-1.5, 23, -17), (3, 3, 3), "pelage", nez=("#1a1412", "museau"))
    M.cube("head", (-5, 26, -11), (3, 1, 1), "pelage", oreille_int="gorge")
    M.cube("head", (2, 26, -11), (3, 1, 1), "pelage", oreille_int="gorge")
    for s in (-1, 1):
        x = -2 if s < 0 else 1
        M.cube("head", (x, 28, -11), (1, 4, 1), "bois_cerf")
        M.cube("head", (x - 2 if s < 0 else x, 31, -11), (3, 1, 1), "bois_cerf")
        M.cube("head", (x - 3 if s < 0 else x + 3, 31, -11), (1, 4, 1), "bois_cerf")
        M.cube("head", (x - 1 if s < 0 else x + 1, 33, -12), (1, 3, 1), "bois_cerf")
        M.cube("head", (x, 31, -13), (1, 1, 2), "bois_cerf")
    _pattes(M, {"leg_front_left": (-2, 12, -5), "leg_front_right": (2, 12, -5), "leg_back_left": (-2, 12, 5),
                "leg_back_right": (2, 12, 5)}, (2, 12, 2), "pelage", pied="sabot", pied_h=1)
    return M, {"pelage": "#9a6a40", "gorge": "#ecdcc0", "bois_cerf": "#d8c8a4", "sabot": "#2a2420",
               "groin": "#000000"}


CREATURES = {"loup_des_neiges": (loup_des_neiges, 501), "sanglier": (sanglier, 502), "cerf": (cerf, 503)}


# ============================================================================================ animations

def _cle(temps, valeurs):
    return {f"{t:.2f}".rstrip("0").rstrip(".") if t else "0.0": list(v) for t, v in zip(temps, valeurs)}


def _balancement(ampl, duree, phase=0.0, axe=0, n=8):
    temps = [duree * i / n for i in range(n + 1)]
    vals = []
    for t in temps:
        a = ampl * math.sin(2 * math.pi * (t / duree) + phase)
        v = [0.0, 0.0, 0.0]
        v[axe] = round(a, 2)
        vals.append(v)
    return _cle(temps, vals)


def animations(ident):
    pattes = ["leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right"]
    phases = {"leg_front_left": 0.0, "leg_back_right": 0.0, "leg_front_right": math.pi, "leg_back_left": math.pi}
    marche, course = {}, {}
    for p in pattes:
        marche[p] = {"rotation": _balancement(28, 1.0, phases[p])}
        course[p] = {"rotation": _balancement(42, 0.5, phases[p])}
    marche["head"] = {"rotation": _balancement(3, 0.5)}
    course["head"] = {"rotation": _balancement(5, 0.25)}
    course["body"] = {"rotation": _balancement(3, 0.5, 0.5)}
    if ident != "cerf":
        marche["tail"] = {"rotation": _balancement(12, 1.0, axe=1)}
        course["tail"] = {"rotation": _balancement(20, 0.5, axe=1)}
    repos = {"head": {"rotation": _balancement(4, 4.0, axe=1)}, "body": {"rotation": _balancement(1.2, 4.0)}}
    if ident != "cerf":
        repos["tail"] = {"rotation": _balancement(6, 2.0, axe=1)}
    anims = {
        "misc.idle": {"loop": True, "animation_length": 4.0, "bones": repos},
        "move.walk": {"loop": True, "animation_length": 1.0, "bones": marche},
        "move.run": {"loop": True, "animation_length": 0.5, "bones": course},
    }
    if ident == "loup_des_neiges":
        anims["attack.bite"] = {"loop": False, "animation_length": 0.4, "bones": {
            "head": {"rotation": _cle([0, 0.1, 0.2, 0.4], [[0, 0, 0], [-25, 0, 0], [12, 0, 0], [0, 0, 0]]),
                     "position": _cle([0, 0.1, 0.2, 0.4], [[0, 0, 0], [0, 0, -2], [0, -1, -3], [0, 0, 0]])}}}
    if ident == "sanglier":
        anims["attack.strike"] = {"loop": False, "animation_length": 0.5, "bones": {
            "head": {"rotation": _cle([0, 0.15, 0.3, 0.5], [[0, 0, 0], [22, 0, 0], [-30, 0, 0], [0, 0, 0]])}}}
    if ident == "cerf":
        anims["misc.graze"] = {"loop": False, "animation_length": 3.0, "bones": {
            "head": {"rotation": _cle([0, 0.5, 2.5, 3.0], [[0, 0, 0], [60, 0, 0], [60, 0, 0], [0, 0, 0]])}}}
    return {"format_version": "1.8.0", "animations": anims}


def construire(ident):
    fn, graine = CREATURES[ident]
    M, couleurs = fn()
    M.placer_uv()
    tex = Peintre(M, couleurs, graine).peindre()
    return M.geo(), tex, animations(ident), M


# ============================================================================================ œufs

def oeuf(fond, taches, graine):
    """Œuf d'apparition 32×32 dessiné en pixel art (forme, ombrage, taches, contour sombre)."""
    rng = np.random.default_rng(graine)
    N = 32
    yy, xx = np.mgrid[0:N, 0:N].astype(float) + 0.5
    cx, cy = 16, 17.5
    ry = 12.5
    rx = 9.5 + 1.2 * (yy - cy) / ry
    dedans = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    lum = 0.55 + 0.6 * np.clip(1 - np.hypot((xx - cx + 3.5) / 9, (yy - cy + 5) / 12), 0, 1)
    r = rampe(fond, 5)
    i = np.clip(np.round(lum * 4 - 0.6), 0, 4).astype(int)
    rgb = r[i]
    rt = rampe(taches, 3)
    for _ in range(9):
        x, y = rng.integers(9, 23), rng.integers(8, 28)
        t = rng.integers(1, 3)
        rgb[y:y + t + 1, x:x + t + 1] = rt[1]
        rgb[y:y + 1, x:x + 1] = rt[2]
    a = dedans.astype(float)
    # contour : pixel transparent voisin d'un pixel plein
    from scipy import ndimage
    bord = ndimage.binary_dilation(dedans) & ~dedans
    rgb[bord] = rampe(fond, 5)[0] * 0.45
    a[bord] = 1
    return Image.fromarray((np.dstack([rgb, a]) * 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    for ident in CREATURES:
        g, t, a, _ = construire(ident)
        t.save(f"/tmp/{ident}.png")
        print(ident, t.size, sum(len(b["cubes"]) for b in g["minecraft:geometry"][0]["bones"]))
    print(json.dumps(animations("loup_des_neiges"))[:200])
