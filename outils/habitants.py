"""Habitants des villages : un modèle GeckoLib par métier (couvre-chefs, tabliers, casque…) et une texture par
métier et par apparence (teint, cheveux, barbe), peintes en pixel art à 2 pixels par texel.

Os communs (mêmes animations pour tous) : root, body, head, right_arm, left_arm, right_leg, left_leg ;
les accessoires sont dans l'os « coiffe » (enfant de la tête)."""
import numpy as np

import creatures as C
from creatures import PX, Fourrure, Modele, Uni, avec, hexa, rampe

METIERS = ["sans_metier", "bucheron", "fermier", "garde", "macon", "boulanger", "scieur", "marchand",
           "mineur", "forgeron", "chasseur"]

# Apparences : (peau, cheveux, barbe)
APPARENCES = [
    ("#e4b896", "#5a3a22", False),
    ("#c99a74", "#2a1e18", True),
    ("#f0cfb2", "#c9a25a", False),
    ("#9a6a4a", "#1a1412", True),
]

# Tenues : tunique, chausses, ceinture, détail (tablier, tabard, carreaux…)
TENUES = {
    "sans_metier": {"tunique": "#b9a27a", "chausses": "#6b5236", "col": "#e8dcc0"},
    "bucheron": {"tunique": "#8e3a2c", "chausses": "#4a3a2a", "carreaux": "#4a1c16", "col": "#6a2a20"},
    "fermier": {"tunique": "#6f7a3a", "chausses": "#9c8460", "tablier": "#d8ccae", "col": "#e8dcc0"},
    "garde": {"tunique": "#8a8f96", "chausses": "#3a3a44", "tabard": "#2f4f8a", "embleme": "#e0b84a", "col": "#6a6f78"},
    "macon": {"tunique": "#58697a", "chausses": "#5a4a3a", "tablier": "#7a5232", "col": "#3e4a56"},
    "boulanger": {"tunique": "#d8d0bc", "chausses": "#6a5a48", "tablier": "#f4f0e6", "col": "#efe8d8", "farine": True},
    "scieur": {"tunique": "#5e6a44", "chausses": "#4a4234", "tablier": "#6a4a2c", "col": "#c8b890", "sciure": True,
               "bretelles": "#3a2a1c"},
    "marchand": {"tunique": "#6e2440", "chausses": "#2a2a3a", "col": "#e8d8b0", "galon": "#d8b04a"},
    "mineur": {"tunique": "#5a5048", "chausses": "#3a342e", "col": "#4a4038", "bretelles": "#2a2018", "suie": True},
    "forgeron": {"tunique": "#7a4a2a", "chausses": "#2e2a26", "tablier": "#3a2c22", "col": "#5a3a22", "suie": True},
    "chasseur": {"tunique": "#4a5a32", "chausses": "#5a4630", "col": "#3a4a28", "carreaux": "#3e4c2a"},
}


# ============================================================================================ décors

def visage(peau, cheveux, barbe):
    def f(img, face, W, H, rng):
        img = img.copy()
        P = PX
        # cheveux : haut du front
        img[0:2 * P, :] = rampe(cheveux)[3]
        img[2 * P:2 * P + 1, P:W - P] = rampe(cheveux)[2]
        # sourcils, yeux (blanc + iris), reflet
        y = int(H * 0.45)
        for x in (P, W - 3 * P):
            img[y - P:y - P + 1, x:x + 2 * P] = rampe(cheveux)[1]
            img[y:y + P, x:x + 2 * P] = hexa("#f2eee6")
            ix = x + P if x < W / 2 else x
            img[y:y + P, ix:ix + P] = hexa("#3a4a6a")
            img[y:y + 1, ix:ix + 1] = hexa("#ffffff")
        # joues
        for x in (P // 2, W - 2 * P + P // 2):
            img[y + P + 1:y + 2 * P, x:x + P] = rampe(peau)[3] * np.array([1.06, 0.9, 0.88])
        # bouche
        ym = int(H * 0.78)
        img[ym:ym + 1, 3 * P:W - 3 * P] = rampe(peau)[0] * 0.8
        if barbe:
            r = rampe(cheveux)
            y0 = int(H * 0.72)
            v = 3.4 + rng.normal(0, 0.45, (H - y0, W - P))
            img[y0:, P // 2:W - P // 2] = r[np.clip(np.round(v), 0, 5).astype(int)]
            img[ym:ym + 1, 3 * P:W - 3 * P] = rampe(peau)[1]  # lèvres visibles dans la barbe
            img[y0:y0 + 1, P // 2:P] = rampe(peau)[3]
            img[y0:y0 + 1, W - P:W - P // 2] = rampe(peau)[3]
        return img
    return f


def chevelure(cheveux, part=0.45):
    """Cheveux sur le dessus, l'arrière (plus long) et le haut des côtés de la tête."""
    r = rampe(cheveux)

    def f(img, face, W, H, rng):
        img = img.copy()
        def meches(h, w, base=3.2):
            v = base + rng.normal(0, 0.35, (h, w))
            for _ in range(w):
                x = rng.integers(0, w)
                v[:, x] -= 0.6
            return r[np.clip(np.round(v), 0, 5).astype(int)]
        if face == "dessus":
            return meches(H, W, 3.6)
        if face == "arriere":
            n = int(H * 0.85)
            img[:n] = meches(n, W, 3.0)
        elif face in ("est", "ouest"):
            n = int(H * part)
            img[:n] = meches(n, W, 3.0)
            # favoris : mèche plus longue vers l'arrière de la tête
            dos = slice(0, W // 3) if face == "est" else slice(W - W // 3, W)
            img[n:int(H * 0.7), dos] = meches(int(H * 0.7) - n, W // 3, 2.8)
        return img
    return f


def carreaux(couleur, pas=4):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "dessous":
            return img
        c = hexa(couleur)
        for x in range(0, W, pas * PX):
            img[:, x:x + PX] = img[:, x:x + PX] * 0.55 + c * 0.45
        for y in range(0, H, pas * PX):
            img[y:y + PX, :] = img[y:y + PX, :] * 0.55 + c * 0.45
        return img
    return f


def ceinture(y_rel, couleur="#4a3020", boucle="#c8a85a"):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face in ("avant", "arriere", "est", "ouest"):
            y = int(H * y_rel)
            img[y:y + PX, :] = rampe(couleur)[2]
            img[y + PX - 1:y + PX, :] = rampe(couleur)[0]
            if face == "avant":
                img[y:y + PX, W // 2 - PX // 2 - 1:W // 2 + PX // 2 + 1] = hexa(boucle)
        return img
    return f


def encolure(peau, col):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "avant":
            img[0:PX, W // 2 - 2 * PX:W // 2 + 2 * PX] = hexa(col)
            for i in range(3):
                img[i * PX // 2:(i + 1) * PX // 2 + 1, W // 2 - PX + i // 2:W // 2 + PX - i // 2] = rampe(peau)[3]
        return img
    return f


def tablier(couleur, haut=0.35):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "avant":
            y = int(H * haut)
            r = rampe(couleur)
            img[y:, PX:W - PX] = r[np.clip(np.round(3.2 + rng.normal(0, 0.3, (H - y, W - 2 * PX))), 0, 5).astype(int)]
            img[y:y + 1, PX:W - PX] = r[1]
            img[y:, PX:PX + 1] = r[1]
            img[y:, W - PX - 1:W - PX] = r[1]
        return img
    return f


def tabard(couleur, embleme=None):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face in ("avant", "arriere"):
            r = rampe(couleur)
            img[:, PX:W - PX] = r[np.clip(np.round(3.1 + rng.normal(0, 0.25, (H, W - 2 * PX))), 0, 5).astype(int)]
            img[:, PX:PX + 1] = r[1]
            img[:, W - PX - 1:W - PX] = r[1]
            if face == "avant" and embleme:
                cx, cy = W // 2, int(H * 0.35)
                e = hexa(embleme)
                img[cy - 2 * PX:cy + 2 * PX, cx - PX // 2:cx + PX // 2] = e
                img[cy - PX // 2:cy + PX // 2, cx - 2 * PX:cx + 2 * PX] = e
        return img
    return f


def mailles(couleur="#9aa0a8"):
    def f(img, face, W, H, rng):
        img = img.copy()
        r = rampe(couleur)
        yy, xx = np.mgrid[0:H, 0:W]
        anneaux = ((xx + (yy // 2) % 2) % 2 == 0)
        v = 3.0 + 0.8 * anneaux - 1.2 * (yy % 2 == 1) + rng.normal(0, 0.2, (H, W))
        return r[np.clip(np.round(v), 0, 5).astype(int)]
    return f


def main(peau):
    """Mains de la couleur de la peau au bout des manches."""
    def f(img, face, W, H, rng):
        img = img.copy()
        if face in ("avant", "arriere", "est", "ouest"):
            n = 3 * PX
            img[H - n:] = rampe(peau)[np.clip(np.round(3.2 + rng.normal(0, 0.2, (n, W))), 0, 5).astype(int)]
            img[H - n:H - n + 1] = rampe(peau)[1]
        elif face == "dessous":
            img[:] = rampe(peau)[2]
        return img
    return f


def bottes(couleur="#3a2a20", haut=0.35):
    def f(img, face, W, H, rng):
        img = img.copy()
        r = rampe(couleur)
        if face in ("avant", "arriere", "est", "ouest"):
            n = int(H * haut)
            img[H - n:] = r[np.clip(np.round(2.6 + rng.normal(0, 0.3, (n, W))), 0, 5).astype(int)]
            img[H - n:H - n + 1] = r[4]
            img[H - 1:H] = r[0]
        elif face == "dessous":
            img[:] = r[1]
        return img
    return f


def poudre(couleur, densite, graine):
    """Farine ou sciure semée sur le vêtement, plus dense en bas."""
    def f(img, face, W, H, rng):
        img = img.copy()
        if face == "dessous":
            return img
        r = np.random.default_rng(graine + {"avant": 0, "arriere": 1, "est": 2, "ouest": 3, "dessus": 4}.get(face, 5))
        yy = np.mgrid[0:H, 0:W][0]
        m = r.random((H, W)) < densite * (0.4 + yy / max(H, 1))
        img[m] = img[m] * 0.45 + hexa(couleur) * 0.55
        return img
    return f


def galon(couleur):
    """Galon doré : bande verticale au milieu du pourpoint, boutons, ourlet."""
    def f(img, face, W, H, rng):
        img = img.copy()
        r = rampe(couleur)
        if face == "avant":
            cx = W // 2
            img[:, cx - PX // 2 - 1:cx + PX // 2 + 1] = r[3]
            for y in range(PX, H - PX, 2 * PX):
                img[y:y + PX // 2 + 1, cx - PX // 2:cx + PX // 2] = r[5]
        if face in ("avant", "arriere", "est", "ouest"):
            img[H - PX // 2 - 1:H, :] = r[2]
        return img
    return f


def bretelles(couleur):
    def f(img, face, W, H, rng):
        img = img.copy()
        if face in ("avant", "arriere"):
            for x in (W // 4, 3 * W // 4 - PX):
                img[:int(H * 0.62), x:x + PX] = rampe(couleur)[2]
        return img
    return f


# ============================================================================================ modèle

def modele(metier, apparence):
    peau, cheveux, barbe = APPARENCES[apparence]
    t = TENUES[metier]
    M = Modele(f"habitant_{metier}", (64, 128))
    Peau = Uni(peau)
    tete = avec(Peau, avant=[visage(peau, cheveux, barbe)], toutes=[chevelure(cheveux)])
    nez = avec(Uni(peau))
    tunique = Fourrure(t["tunique"], meches=0.05, sens="h", contraste=0.6)
    deco_corps = [encolure(peau, t["col"]), ceinture(0.62)]
    if "carreaux" in t:
        deco_corps.insert(0, carreaux(t["carreaux"]))
    if "bretelles" in t:
        deco_corps.append(bretelles(t["bretelles"]))
    if "tablier" in t:
        deco_corps.append(tablier(t["tablier"], {"macon": 0.2, "boulanger": 0.3, "scieur": 0.45, "forgeron": 0.15}.get(metier, 0.5)))
    if "galon" in t:
        deco_corps.append(galon(t["galon"]))
    if t.get("farine"):
        deco_corps.append(poudre("#fbf8f0", 0.10, 41))
    if t.get("sciure"):
        deco_corps.append(poudre("#d8b878", 0.12, 43))
    if t.get("suie"):
        deco_corps.append(poudre("#2a2622", 0.09, 49))
    if "tabard" in t:
        tunique = Fourrure(t["tunique"], meches=0.02, contraste=0.4)
        deco_corps = [mailles(t["tunique"]), tabard(t["tabard"], t["embleme"]), ceinture(0.62)]
    corps = avec(tunique, toutes=deco_corps)
    jupe_deco = [carreaux(t["carreaux"])] if "carreaux" in t else []
    if "tablier" in t:
        jupe_deco.append(tablier(t["tablier"], 0.0))
    if "tabard" in t:
        jupe_deco = [mailles(t["tunique"]), tabard(t["tabard"])]
    if "galon" in t:
        jupe_deco.append(galon(t["galon"]))
    if t.get("farine"):
        jupe_deco.append(poudre("#fbf8f0", 0.14, 45))
    if t.get("sciure"):
        jupe_deco.append(poudre("#d8b878", 0.16, 47))
    if t.get("suie"):
        jupe_deco.append(poudre("#2a2622", 0.12, 51))
    jupe = avec(tunique, toutes=jupe_deco)
    manche = avec(tunique, toutes=([carreaux(t["carreaux"])] if "carreaux" in t else [])
                  + ([mailles(t["tunique"])] if metier == "garde" else []) + [main(peau)])
    jambe = avec(Fourrure(t["chausses"], meches=0.04, contraste=0.5), toutes=[bottes()])

    M.os_("root", (0, 0, 0))
    M.os_("body", (0, 24, 0), "root")
    M.cube("body", (-4, 12, -2), (8, 12, 4), corps)
    M.cube("body", (-4, 8, -2), (8, 5, 4), jupe, gonfle=0.35)
    M.os_("head", (0, 24, 0), "body")
    M.cube("head", (-4, 24, -4), (8, 8, 8), tete)
    M.cube("head", (-1, 25, -5), (2, 3, 1), nez)
    M.os_("right_arm", (-5, 22, 0), "body")
    M.cube("right_arm", (-8, 12, -2), (3, 12, 4), manche)
    M.os_("left_arm", (5, 22, 0), "body")
    M.cube("left_arm", (5, 12, -2), (3, 12, 4), manche)
    M.os_("right_leg", (-2, 12, 0), "root")
    M.cube("right_leg", (-4, 0, -2), (4, 12, 4), jambe)
    M.os_("left_leg", (2, 12, 0), "root")
    M.cube("left_leg", (0, 0, -2), (4, 12, 4), jambe)
    M.os_("coiffe", (0, 32, 0), "head")
    if metier == "fermier":
        paille = avec(Fourrure("#d8be72", meches=0.3, sens="h", contraste=0.4))
        M.cube("coiffe", (-6.5, 31, -6.5), (13, 1, 13), paille)
        M.cube("coiffe", (-4.5, 31.5, -4.5), (9, 3, 9), avec(Fourrure("#d0b468", meches=0.3, sens="h", contraste=0.4),
                                                               cotes=[ceinture(0.6, "#8a3a2a", "#8a3a2a")]))
    elif metier == "garde":
        fer = avec(Uni("#a7adb5"))
        M.cube("coiffe", (-6, 29, -6), (12, 1, 12), fer)                 # bord du chapel de fer
        M.cube("coiffe", (-4.5, 29.5, -4.5), (9, 4, 9), fer)
        M.cube("coiffe", (-0.5, 26, -5.5), (1, 4, 1), fer)             # nasal
        M.cube("body", (-5.5, 21, -2.5), (3, 3, 5), fer)                 # spalières
        M.cube("body", (2.5, 21, -2.5), (3, 3, 5), fer)
    elif metier == "bucheron":
        laine = avec(Fourrure("#3e5a3a", meches=0.25, sens="h", contraste=0.4))
        M.cube("coiffe", (-4.5, 29.5, -4.5), (9, 3, 9), laine)
        M.cube("coiffe", (-1, 32.5, -1), (2, 2, 2), avec(Fourrure("#c8b890", meches=0.3)))
    elif metier == "macon":
        lin = avec(Fourrure("#c9b994", meches=0.1, sens="h", contraste=0.4))
        M.cube("coiffe", (-4.5, 30, -4.5), (9, 2, 9), lin)
        M.cube("coiffe", (-4.5, 30, -6.5), (9, 1, 2), lin)
    elif metier == "boulanger":
        toile = avec(Fourrure("#f6f2ea", meches=0.08, sens="h", contraste=0.3))
        M.cube("coiffe", (-4.5, 29.5, -4.5), (9, 2, 9), toile)            # bandeau de la toque
        M.cube("coiffe", (-5, 31.5, -5), (10, 3, 10), avec(Fourrure("#fbf8f2", meches=0.1, contraste=0.35)))
    elif metier == "scieur":
        feutre = avec(Fourrure("#5a4632", meches=0.12, sens="h", contraste=0.4))
        M.cube("coiffe", (-6, 29.5, -6), (12, 1, 12), feutre)             # bord du chapeau de feutre
        M.cube("coiffe", (-4.5, 30, -4.5), (9, 3, 9), avec(Fourrure("#5a4632", meches=0.12, sens="h", contraste=0.4),
                                                             cotes=[ceinture(0.55, "#2e2418", "#2e2418")]))
        M.cube("coiffe", (4.5, 27, -1), (1, 1, 3), avec(Uni("#c8a060")))  # crayon de charpentier sur l'oreille
    elif metier == "marchand":
        velours = avec(Fourrure("#2a3a6a", meches=0.1, contraste=0.4))
        M.cube("coiffe", (-5.5, 30, -5), (11, 2, 11), velours)             # béret de velours
        M.cube("coiffe", (3.5, 31, -1), (1, 5, 2), avec(Fourrure("#b83a2a", meches=0.4, sens="v", contraste=0.5)))
        M.cube("body", (1.5, 10.5, -2.9), (2, 2, 1), avec(Uni("#7a5230")))   # bourse à la ceinture
    elif metier == "mineur":
        cuir = avec(Fourrure("#4a3a2a", meches=0.1, sens="h", contraste=0.4))
        M.cube("coiffe", (-4.5, 29.5, -4.5), (9, 3, 9), cuir)             # calotte de cuir
        M.cube("coiffe", (-1.5, 30, -5.5), (3, 2, 1), avec(Uni("#3a3430")))  # lampe à huile
        M.cube("coiffe", (-1, 30.5, -6), (2, 1, 1), avec(Uni("#ffd060")))    # sa flamme
    elif metier == "forgeron":
        M.cube("coiffe", (-4.5, 30.5, -4.5), (9, 1, 9), avec(Fourrure("#3a2c22", meches=0.1, sens="h", contraste=0.4)))
        M.cube("right_arm", (-8.4, 16, -2.4), (3.8, 3, 4.8), avec(Uni("#4a3626")))   # brassards de cuir
        M.cube("left_arm", (4.6, 16, -2.4), (3.8, 3, 4.8), avec(Uni("#4a3626")))
    elif metier == "chasseur":
        feutre = avec(Fourrure("#3a4a28", meches=0.12, sens="h", contraste=0.4))
        M.cube("coiffe", (-5, 29.5, -5), (10, 2, 10), feutre)              # chapeau pointu de forestier
        M.cube("coiffe", (-3.5, 31.5, -3.5), (7, 2, 7), feutre)
        M.cube("coiffe", (-1.5, 33.5, -1.5), (3, 1, 3), feutre)
        M.cube("coiffe", (3.5, 31, 0), (1, 5, 1), avec(Fourrure("#c8402a", meches=0.4, sens="v", contraste=0.5)))  # plume
        M.cube("body", (-3, 13, 2.2), (3, 10, 1.5), avec(Uni("#6a4a2a")))   # carquois dans le dos
        M.cube("body", (-2.5, 23, 2.4), (2, 2, 1), avec(Uni("#d8d0c0")))    # empennes
    else:
        capuche = avec(Fourrure("#8a7a5a", meches=0.1, contraste=0.5))
        M.cube("body", (-4.5, 21, 2), (9, 4, 1), capuche)               # capuche rabattue dans le dos
    return M


def construire(metier, apparence):
    M = modele(metier, apparence)
    M.placer_uv()
    tex = C.peindre(M, 700 + METIERS.index(metier) * 10 + apparence)
    return M.geo(), tex, M


def animations():
    """Repos (respiration, regard), marche (bras et jambes opposés), coup (bras droit), travail (geste répété)."""
    def onde(ampl, duree, phase=0.0, axe=0):
        return C._onde(ampl, duree, phase, axe)
    import math
    return {"format_version": "1.8.0", "animations": {
        "misc.idle": {"loop": True, "animation_length": 4.0, "bones": {
            "right_arm": {"rotation": onde(2.5, 4.0, 0, 2)}, "left_arm": {"rotation": onde(-2.5, 4.0, 0, 2)},
            "head": {"rotation": onde(6, 4.0, 1.0, 1)}, "body": {"position": onde(0.15, 4.0, 0, 1)}}},
        "move.walk": {"loop": True, "animation_length": 1.0, "bones": {
            "right_leg": {"rotation": onde(30, 1.0, 0)}, "left_leg": {"rotation": onde(30, 1.0, math.pi)},
            "right_arm": {"rotation": onde(24, 1.0, math.pi)}, "left_arm": {"rotation": onde(24, 1.0, 0)},
            "body": {"position": onde(0.3, 0.5, 0, 1)}, "head": {"rotation": onde(2, 0.5)}}},
        "attack.swing": {"loop": False, "animation_length": 0.5, "bones": {
            "right_arm": {"rotation": C._cle([0, 0.15, 0.3, 0.5], [[0, 0, 0], [-120, 10, 0], [-20, -10, 0], [0, 0, 0]])},
            "body": {"rotation": C._cle([0, 0.15, 0.3, 0.5], [[0, 0, 0], [0, 12, 0], [0, -10, 0], [0, 0, 0]])}}},
    }}


if __name__ == "__main__":
    for m in METIERS:
        g, t, M = construire(m, 0)
        t.save(f"/tmp/habitant_{m}.png")
        print(m, t.size, len(M.C))
