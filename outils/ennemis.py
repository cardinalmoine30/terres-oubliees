"""Ennemis humanoïdes de la 0.3 « Aventure » : pillard (épéiste), pillard archer, revenant, Roi Revenant (boss).

Même squelette que les habitants (root, body, head, right_arm, left_arm, right_leg, left_leg) pour partager leurs
animations ; les armes sont modelées en volume dans la main (os « arme_droite », « arme_gauche »), les accessoires dans
l'os « coiffe ». Textures peintes en pixel art à 2 pixels par texel, comme les habitants."""
import numpy as np

import creatures as C
import habitants as H
from creatures import PX, Fourrure, Modele, Uni, avec, hexa, rampe

ENNEMIS = ["pillard", "pillard_archer", "revenant", "roi_revenant"]
AUTRES_FACES = ("est", "ouest", "arriere", "dessus", "dessous")


# ============================================================================================ visages

def visage_masque(peau, cheveux, foulard):
    """Visage de pillard : yeux durs, cicatrice, foulard sur le bas du visage."""
    base = H.visage(peau, cheveux, False)

    def f(img, face, W, Hh, rng):
        img = base(img, face, W, Hh, rng)
        y = int(Hh * 0.45)
        img[y - PX:y - PX + 1, :] = img[y - PX:y - PX + 1, :] * 0.6      # sourcils froncés
        cx = W - 2 * PX
        for k in range(3):                                                  # cicatrice sur la joue
            img[y + k * PX // 2:y + (k + 1) * PX // 2, cx - k:cx - k + 1] = rampe(peau)[1]
        y0 = int(Hh * 0.62)
        r = rampe(foulard)
        img[y0:, :] = r[np.clip(np.round(3.0 + rng.normal(0, 0.35, (Hh - y0, W))), 0, 5).astype(int)]
        img[y0:y0 + 1, :] = r[1]
        for x in range(PX, W, 3 * PX):                                      # plis du foulard
            img[y0 + PX:, x:x + 1] = r[1]
        return img
    return f


def visage_mort(os_, yeux, couronne=False):
    """Crâne : orbites sombres avec une lueur, trou du nez, rangée de dents."""
    def f(img, face, W, Hh, rng):
        r = rampe(os_)
        img = r[np.clip(np.round(3.2 + rng.normal(0, 0.45, (Hh, W))), 0, 5).astype(int)]
        y = int(Hh * 0.40)
        for x in (PX, W - 3 * PX):
            img[y - PX // 2:y + int(1.5 * PX), x - PX // 2:x + 2 * PX + PX // 2] = hexa("#1a1412")
            ix = x + PX // 2 if x < W / 2 else x + PX // 2
            img[y + PX // 2:y + PX, ix:ix + PX] = hexa(yeux)
            img[y + PX // 2:y + PX // 2 + 1, ix:ix + 1] = np.minimum(hexa(yeux) * 1.4, 1)
        cx = W // 2
        img[int(Hh * 0.58):int(Hh * 0.66), cx - PX // 2:cx + PX // 2] = hexa("#2a201c")
        ym = int(Hh * 0.76)
        img[ym - 1:ym + PX + 1, 2 * PX:W - 2 * PX] = hexa("#2a201c")
        for x in range(2 * PX, W - 2 * PX, PX):
            img[ym:ym + PX, x:x + PX - 1] = r[4]
        img[int(Hh * 0.9):, :] = r[2]
        for _ in range(5):                                                  # fêlures
            x0, y0 = rng.integers(0, W), rng.integers(0, int(Hh * 0.35))
            for k in range(rng.integers(3, 7)):
                xx = np.clip(x0 + k * rng.choice([-1, 0, 1]), 0, W - 1)
                img[np.clip(y0 + k, 0, Hh - 1), xx] = r[1]
        if couronne:
            img[0:PX, :] = rampe("#d8a83a")[3]
        return img
    return f


def crane(os_):
    """Arrière et côtés du crâne, sans cheveux."""
    def f(img, face, W, Hh, rng):
        r = rampe(os_)
        img = r[np.clip(np.round(3.0 + rng.normal(0, 0.45, (Hh, W))), 0, 5).astype(int)]
        if face == "dessus":
            img[Hh // 2:Hh // 2 + 1, PX:W - PX] = r[1]                    # suture
        return img
    return f


def rouille(couleur="#7a6656", taux=0.35, graine=0):
    """Taches de rouille et d'usure sur le métal."""
    def f(img, face, W, Hh, rng):
        img = img.copy()
        r = np.random.default_rng(graine + {"avant": 0, "arriere": 1, "est": 2, "ouest": 3, "dessus": 4}.get(face, 5))
        champ = r.random((max(Hh // PX, 1), max(W // PX, 1)))
        champ = np.kron(champ, np.ones((PX, PX)))[:Hh, :W]
        m = champ < taux
        img[m] = img[m] * 0.4 + hexa(couleur) * 0.6
        return img
    return f


def lambeaux(couleur):
    """Tissu déchiré : bas effiloché, trous."""
    def f(img, face, W, Hh, rng):
        img = img.copy()
        r = rampe(couleur)
        img[:] = r[np.clip(np.round(2.8 + rng.normal(0, 0.4, (Hh, W))), 0, 5).astype(int)]
        for x in range(0, W, PX):
            n = rng.integers(0, 3 * PX)
            if n:
                img[Hh - n:, x:x + PX] = r[0] * 0.45                        # bord effiloché, sombre
        return img
    return f


def sangles(couleur):
    """Baudrier en diagonale sur la poitrine (pillards)."""
    def f(img, face, W, Hh, rng):
        img = img.copy()
        if face in ("avant", "arriere"):
            for y in range(Hh):
                x = int(y * W / Hh)
                img[y, max(x - PX // 2, 0):min(x + PX // 2 + 1, W)] = rampe(couleur)[2]
        return img
    return f


# ============================================================================================ armes

def epee(M, os_, x, y, lame="#b8bcc4", garde="#6a5a3a", longueur=10, large=1):
    """Épée tenue dans la main : lame vers l'avant (z négatif), garde, poignée, pommeau."""
    acier = avec(Uni(lame))
    bois = avec(Uni(garde))
    M.cube(os_, (x - large / 2, y - 1, -3 - longueur), (large, 2, longueur), acier)
    M.cube(os_, (x - 0.5, y - 2, -3), (1, 4, 1), bois)                       # garde
    M.cube(os_, (x - 0.5, y - 0.5, -2), (1, 1, 3), bois)                     # poignée
    M.cube(os_, (x - 1, y - 1, 1), (2, 2, 1), avec(Uni("#c8a85a")))          # pommeau


def arc(M, os_, x, y):
    """Arc tenu à la verticale dans la main gauche."""
    bois = avec(Fourrure("#6a4a2a", meches=0.2, sens="v", contraste=0.4))
    M.cube(os_, (x - 0.5, y - 2, -3), (1, 4, 1), avec(Uni("#3a2a1a")))       # poignée gainée
    M.cube(os_, (x - 0.5, y + 2, -3.5), (1, 6, 1), bois, rot=(-18, 0, 0), pivot=(x, y + 2, -3))
    M.cube(os_, (x - 0.5, y - 8, -3.5), (1, 6, 1), bois, rot=(18, 0, 0), pivot=(x, y - 2, -3))


# ============================================================================================ modèles

def corps_humain(M, tete, corps, jupe, manche, jambe, gonfle_jupe=0.35):
    M.os_("root", (0, 0, 0))
    M.os_("body", (0, 24, 0), "root")
    M.cube("body", (-4, 12, -2), (8, 12, 4), corps)
    M.cube("body", (-4, 8, -2), (8, 5, 4), jupe, gonfle=gonfle_jupe)
    M.os_("head", (0, 24, 0), "body")
    M.cube("head", (-4, 24, -4), (8, 8, 8), tete)
    M.os_("right_arm", (-5, 22, 0), "body")
    M.cube("right_arm", (-8, 12, -2), (3, 12, 4), manche)
    M.os_("left_arm", (5, 22, 0), "body")
    M.cube("left_arm", (5, 12, -2), (3, 12, 4), manche)
    M.os_("right_leg", (-2, 12, 0), "root")
    M.cube("right_leg", (-4, 0, -2), (4, 12, 4), jambe)
    M.os_("left_leg", (2, 12, 0), "root")
    M.cube("left_leg", (0, 0, -2), (4, 12, 4), jambe)
    M.os_("coiffe", (0, 32, 0), "head")
    M.os_("arme_droite", (-6.5, 13, 0), "right_arm")
    M.os_("arme_gauche", (6.5, 13, 0), "left_arm")


def capuche(M, couleur):
    """Capuche en volume : dessus, côtés et arrière autour de la tête, pointe dans le dos."""
    drap = avec(Fourrure(couleur, meches=0.12, sens="v", contraste=0.45))
    M.cube("coiffe", (-4.5, 32, -4.5), (9, 1, 9), drap)
    M.cube("coiffe", (-5, 25, -4.5), (1, 8, 9), drap)
    M.cube("coiffe", (4, 25, -4.5), (1, 8, 9), drap)
    M.cube("coiffe", (-4.5, 24, 4), (9, 9, 1), drap)
    M.cube("body", (-3, 18, 2.2), (6, 6, 1), drap)                           # pointe dans le dos


def modele(nom, variante=0):
    M = Modele(nom, (64, 128))
    if nom in ("pillard", "pillard_archer"):
        peau, cheveux, _ = H.APPARENCES[variante % len(H.APPARENCES)]
        foulard = ["#6a2a22", "#3a3a32", "#4a3a5a", "#5a4a2a"][variante % 4]
        cuir = "#5a4030" if nom == "pillard" else "#4a4a34"
        tete = avec(Uni(peau), avant=[visage_masque(peau, cheveux, foulard)], toutes=[H.chevelure(cheveux)])
        tunique = Fourrure(cuir, meches=0.08, sens="h", contraste=0.6)
        corps = avec(tunique, toutes=[H.encolure(peau, foulard), sangles("#2e2018"), H.ceinture(0.62, "#2a1a12", "#8a8a8a")])
        jupe = avec(tunique, toutes=[rouille("#3a2a1e", 0.25, 5)])
        manche = avec(Fourrure("#3e3428", meches=0.05, contraste=0.5), toutes=[H.main(peau)])
        jambe = avec(Fourrure("#3a3428", meches=0.04, contraste=0.5), toutes=[H.bottes("#2a1e16", 0.45)])
        corps_humain(M, tete, corps, jupe, manche, jambe)
        capuche(M, "#3a3a2e" if nom == "pillard" else "#2e3a26")
        if nom == "pillard":
            epee(M, "arme_droite", -6.5, 13, lame="#a8acb2", garde="#4a3a2a", longueur=10)
            M.cube("body", (-5.5, 21, -2.5), (3, 3, 5), avec(Uni("#6a5a48"), toutes=[rouille("#4a3a2a", 0.4, 7)]))
        else:
            arc(M, "arme_gauche", 6.5, 13)
            carquois = avec(Fourrure("#6a4a2e", meches=0.1, sens="v", contraste=0.5))
            M.cube("body", (0.5, 13, 2.2), (3, 10, 2), carquois, rot=(0, 0, -20), pivot=(2, 18, 3))
            M.cube("body", (1.5, 22, 2.6), (1, 3, 1), avec(Uni("#e8e0d0")), rot=(0, 0, -20), pivot=(2, 18, 3))
            M.cube("body", (3, 22, 2.6), (1, 3, 1), avec(Uni("#c83a2a")), rot=(0, 0, -20), pivot=(2, 18, 3))
    elif nom == "revenant":
        os_ = "#c8c0a8"
        tete = avec(Uni(os_), avant=[visage_mort(os_, "#7ad8ff")], **{f: [crane(os_)] for f in AUTRES_FACES})
        maille = Uni("#7a7c80")
        corps = avec(maille, toutes=[H.mailles("#6a6c70"), rouille("#7a5a42", 0.35, 11),
                                     H.tabard("#4a1e1e", None), H.ceinture(0.62, "#2a1a12", "#6a5a3a")])
        jupe = avec(maille, toutes=[H.mailles("#6a6c70"), rouille("#7a5a42", 0.4, 13)])
        manche = avec(Uni(os_), toutes=[crane(os_), rouille("#5a5048", 0.2, 17)])
        jambe = avec(Uni("#6a6c70"), toutes=[H.mailles("#5a5c60"), rouille("#7a5a42", 0.45, 19),
                                             H.bottes("#3a2e26", 0.3)])
        corps_humain(M, tete, corps, jupe, manche, jambe)
        fer = avec(Uni("#8a8c90"), toutes=[rouille("#7a5a42", 0.45, 23)])
        M.cube("coiffe", (-4.5, 29.5, -4.5), (9, 3, 9), fer)                 # casque cabossé
        M.cube("coiffe", (-0.5, 26.5, -5), (1, 3, 1), fer)                   # nasal
        M.cube("body", (-5.5, 21, -2.5), (3, 3, 5), fer)                     # épaulières
        M.cube("body", (2.5, 21, -2.5), (3, 3, 5), fer)
        epee(M, "arme_droite", -6.5, 13, lame="#8a8478", garde="#3a2e26", longueur=9)
    elif nom == "roi_revenant":
        os_ = "#d4ccb4"
        tete = avec(Uni(os_), avant=[visage_mort(os_, "#9ae8ff")], **{f: [crane(os_)] for f in AUTRES_FACES})
        plaque = Uni("#4a4c54")
        corps = avec(plaque, toutes=[rouille("#2a2a32", 0.3, 29), H.tabard("#3a1a4a", "#d8a83a"),
                                     H.ceinture(0.62, "#1a1418", "#d8a83a")])
        jupe = avec(plaque, toutes=[H.tabard("#3a1a4a", None)])
        manche = avec(Uni("#4a4c54"), toutes=[rouille("#2a2a32", 0.25, 31), H.main(os_)])
        jambe = avec(Uni("#3e4048"), toutes=[rouille("#2a2a32", 0.3, 37), H.bottes("#1e1e24", 0.35)])
        corps_humain(M, tete, corps, jupe, manche, jambe)
        or_ = avec(Uni("#d8a83a"))
        M.cube("coiffe", (-4.5, 31.5, -4.5), (9, 2, 9), or_)                 # couronne
        for x, z in ((-4.5, -4.5), (-0.5, -4.5), (3.5, -4.5), (-4.5, 3.5), (3.5, 3.5), (-0.5, 3.5)):
            M.cube("coiffe", (x, 33.5, z), (1, 2, 1), or_)
        M.cube("coiffe", (-0.5, 32, -5), (1, 1, 1), avec(Uni("#3a9ae8")))   # saphir
        armure = avec(Uni("#5a5c64"), toutes=[rouille("#2a2a32", 0.25, 41)])
        M.cube("body", (-6.5, 20.5, -3), (4, 4, 6), armure)                  # grandes épaulières
        M.cube("body", (2.5, 20.5, -3), (4, 4, 6), armure)
        cape = avec(Uni("#3a1a4a"), toutes=[lambeaux("#3a1a4a")])
        M.cube("body", (-5, 3, 2.3), (10, 21, 1), cape, rot=(8, 0, 0), pivot=(0, 24, 2.5))
        epee(M, "arme_droite", -6.5, 13, lame="#9aa4b4", garde="#2a2030", longueur=16, large=2)
    else:
        raise ValueError(nom)
    return M


def construire(nom, variante=0):
    M = modele(nom, variante)
    M.placer_uv()
    tex = C.peindre(M, 900 + ENNEMIS.index(nom) * 10 + variante)
    return M.geo(), tex, M


def animations():
    """Animations des ennemis : celles des habitants + tir à l'arc, coup lourd du roi, invocation."""
    a = H.animations()
    import math
    onde = C._onde
    a["animations"]["attack.shoot"] = {"loop": False, "animation_length": 0.8, "bones": {
        "left_arm": {"rotation": C._cle([0, 0.2, 0.6, 0.8], [[0, 0, 0], [-85, 8, 0], [-85, 8, 0], [0, 0, 0]])},
        "right_arm": {"rotation": C._cle([0, 0.2, 0.55, 0.6, 0.8], [[0, 0, 0], [-85, -30, 0], [-80, -45, 0],
                                                                      [-85, -10, 0], [0, 0, 0]])},
        "head": {"rotation": C._cle([0, 0.2, 0.8], [[0, 0, 0], [0, 10, 0], [0, 0, 0]])}}}
    a["animations"]["attack.heavy"] = {"loop": False, "animation_length": 0.9, "bones": {
        "right_arm": {"rotation": C._cle([0, 0.35, 0.5, 0.9], [[0, 0, 0], [-160, 0, 10], [-30, 0, 0], [0, 0, 0]])},
        "body": {"rotation": C._cle([0, 0.35, 0.5, 0.9], [[0, 0, 0], [-8, 10, 0], [12, -10, 0], [0, 0, 0]])}}}
    a["animations"]["misc.summon"] = {"loop": False, "animation_length": 1.5, "bones": {
        "right_arm": {"rotation": C._cle([0, 0.4, 1.1, 1.5], [[0, 0, 0], [-170, 0, 0], [-170, 0, 0], [0, 0, 0]])},
        "left_arm": {"rotation": C._cle([0, 0.4, 1.1, 1.5], [[0, 0, 0], [-170, 0, 0], [-170, 0, 0], [0, 0, 0]])},
        "head": {"rotation": C._cle([0, 0.4, 1.1, 1.5], [[0, 0, 0], [-25, 0, 0], [-25, 0, 0], [0, 0, 0]])}}}
    return a


if __name__ == "__main__":
    for n in ENNEMIS:
        g, t, M = construire(n, 0)
        t.save(f"/tmp/ennemi_{n}.png")
        print(n, t.size, len(M.C))
