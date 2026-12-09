#!/usr/bin/env python3
"""Contenu de la version 0.2 : plans de construction du village, structures d'Eldoria, créatures (loup des neiges,
sanglier, cerf), nouveaux objets (fourrure, défense, venaison, plans), butins, apparitions et traductions.

À lancer après generer_ressources.py et generer_monde.py (il complète leurs traductions et leurs biomes) :
    python3 outils/generer_contenu.py <racine du dépôt>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batiments as B  # noqa: E402
import creatures as C  # noqa: E402
from batisseur import ecrire, lire_nbt  # noqa: E402

MODID = "terresoubliees"


def q(x):
    return f"{MODID}:{x}"


# ============================================================================================ icônes 32×32

def rampe(h, n=5):
    return C.rampe(h, n, ombre=0.5, lumiere=1.25)


def icone(masque, couleur, relief=None, graine=1, grain=0.35, contour=0.42):
    """Remplit un masque 32×32 : ombrage selon la lumière (haut gauche), grain, contour sombre."""
    rng = np.random.default_rng(graine)
    N = masque.shape[0]
    dist = ndimage.distance_transform_edt(masque)
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    h = np.clip(dist / 3.0, 0, 1) if relief is None else relief
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 0.8))
    lum = 2.0 + 3.0 * (-gx - gy) + 1.2 * h + grain * rng.normal(0, 1, (N, N))
    r = rampe(couleur)
    rgb = r[np.clip(np.round(lum), 0, 4).astype(int)]
    a = masque.astype(float)
    bord = ndimage.binary_dilation(masque) & ~masque
    rgb[bord] = r[0] * contour
    a[bord] = 1
    return rgb, a


def image(rgb, a):
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a]) * 255).astype(np.uint8), "RGBA")


def superposer(fond, haut):
    rgb, a = fond
    r2, a2 = haut
    sel = a2 > 0
    rgb = rgb.copy()
    rgb[sel] = r2[sel]
    return rgb, np.maximum(a, a2)


def ellipse(cx, cy, rx, ry, N=32):
    yy, xx = np.mgrid[0:N, 0:N].astype(float) + 0.5
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def fourrure_de_loup():
    m = ellipse(16, 16, 9, 11)
    for cx, cy in ((7, 8), (25, 8), (7, 24), (25, 24)):
        m |= ellipse(cx, cy, 3.2, 2.4)
    m |= ellipse(16, 4, 3, 2.6)
    rgb, a = icone(m, "#e4eaee", graine=3)
    dos = ellipse(16, 15, 4, 9) & m
    rgb[dos] = rampe("#8a98a8")[np.clip(2 + np.random.default_rng(4).integers(-1, 2, dos.sum()), 0, 4)]
    return image(rgb, a)


def defense_de_sanglier():
    N = 32
    yy, xx = np.mgrid[0:N, 0:N].astype(float) + 0.5
    r = np.hypot(xx - 6, yy - 6)
    ang = np.arctan2(yy - 6, xx - 6)
    m = (r > 16 - 3.4 * (ang / 1.6)) & (r < 21) & (ang > 0.05) & (ang < 1.5)
    m &= r < 21 - 0.5 * (1.5 - ang) * 0
    rgb, a = icone(m, "#ece2c8", graine=5)
    base = m & (ang > 1.15)
    rgb[base] = rampe("#8a6a4a")[2]
    return image(rgb, a)


def venaison(cuite):
    m = ellipse(14, 17, 10, 8)
    os_ = ellipse(25, 9, 2.2, 2.2) | ellipse(27, 11, 2.2, 2.2)
    tige = np.zeros((32, 32), bool)
    for i in range(7):
        tige[11 - i:13 - i, 19 + i:21 + i] = True
    rgb, a = icone(m, "#7a3e2c" if cuite else "#c04a44", graine=7 if cuite else 8)
    gras = ellipse(10, 14, 3, 1.4) | ellipse(17, 20, 3.5, 1.2)
    rgb[gras & m] = rampe("#c8a07a" if cuite else "#f0d8cc")[3]
    rgb2, a2 = icone(os_ | tige, "#ece4d0", graine=9)
    rgb, a = superposer((rgb, a), (rgb2, a2 * (~m)))
    return image(rgb, a)


def _masque(dessiner):
    """Masque 32×32 tracé avec PIL (polygones, traits)."""
    from PIL import ImageDraw
    im = Image.new("L", (32, 32), 0)
    dessiner(ImageDraw.Draw(im))
    return np.asarray(im) > 0


def pelle_a_pain():
    """Pelle à enfourner : long manche de bois, large pelle plate arrondie."""
    from PIL import ImageDraw
    manche = _masque(lambda d: d.line([(3, 29), (19, 13)], fill=1, width=3))
    im = Image.new("L", (32, 32), 0)
    ImageDraw.Draw(im).rounded_rectangle([(15, 2), (28, 13)], radius=3, fill=255)
    pelle = np.asarray(im.rotate(45, resample=Image.NEAREST, center=(21, 8))) > 0
    rgb, a = icone(manche, "#8a6238", graine=31)
    r2, a2 = icone(pelle, "#d2aa70", relief=np.full((32, 32), 0.5), graine=32, grain=0.4)
    farine = pelle & ndimage.binary_erosion(pelle) & (np.random.default_rng(33).random((32, 32)) < 0.10)
    r2[farine] = np.array([0.95, 0.93, 0.88])
    return image(*superposer((rgb, a), (r2, a2)))


def scie():
    """Scie égoïne : lame d'acier dentée en diagonale, poignée de bois ajourée."""
    lame = _masque(lambda d: d.polygon([(3, 9), (6, 4), (21, 17), (16, 23)], fill=1))
    poignee = _masque(lambda d: d.polygon([(17, 17), (22, 13), (29, 21), (25, 28), (18, 24)], fill=1))
    trou = _masque(lambda d: d.ellipse([(21, 18), (24, 22)], fill=1))
    rgb, a = icone(lame, "#b8bcc2", graine=34, grain=0.2)
    # dents le long du bord inférieur gauche (de (3, 9) à (16, 23)) : petits crans clairs et sombres
    for k in range(0, 14, 2):
        x, y = 3 + k, 10 + k
        if 0 <= x < 32 and 0 <= y < 32:
            rgb[y, x] = rampe("#b8bcc2")[0] * 0.55
            a[y, x] = 1
            if x - 1 >= 0 and y + 1 < 32:
                rgb[y + 1, x - 1] = rampe("#b8bcc2")[0] * 0.4
                a[y + 1, x - 1] = 1
    r2, a2 = icone(poignee & ~trou, "#7a4a2a", graine=35)
    return image(*superposer((rgb, a), (r2, a2)))


def balance():
    """Balance du marchand : fléau de laiton sur un pied, deux plateaux suspendus."""
    pied = _masque(lambda d: (d.rectangle([(15, 7), (16, 26)], fill=1), d.rectangle([(10, 26), (21, 28)], fill=1)))
    fleau = _masque(lambda d: d.rectangle([(4, 7), (27, 8)], fill=1))
    fils = _masque(lambda d: (d.line([(5, 9), (3, 17)], fill=1), d.line([(5, 9), (9, 17)], fill=1),
                              d.line([(26, 9), (22, 17)], fill=1), d.line([(26, 9), (28, 17)], fill=1)))
    plateaux = _masque(lambda d: (d.chord([(1, 14), (11, 22)], 0, 180, fill=1), d.chord([(20, 14), (30, 22)], 0, 180, fill=1)))
    rgb, a = icone(pied | fleau, "#c8a040", graine=36, grain=0.25)
    r2, a2 = icone(plateaux, "#d8b450", graine=37, grain=0.2)
    rgb, a = superposer((rgb, a), (r2, a2))
    fil = fils & ~(pied | fleau | plateaux)
    rgb[fil] = np.array([0.35, 0.3, 0.22])
    a = np.where(fil, 1.0, a)
    pomme = ellipse(16, 6, 1.6, 1.6)
    rgb[pomme] = rampe("#e0c060")[4]
    a = np.where(pomme, 1.0, a)
    return image(rgb, a)


def parchemin_rumeur():
    """Parchemin roulé, ruban et sceau de cire rouge."""
    rouleau = _masque(lambda d: d.polygon([(5, 22), (20, 7), (26, 13), (11, 28)], fill=1))
    bouts = _masque(lambda d: (d.ellipse([(17, 4), (24, 11)], fill=1), d.ellipse([(3, 20), (10, 27)], fill=1)))
    rgb, a = icone(rouleau, "#e2cfa0", graine=51, grain=0.25)
    r2, a2 = icone(bouts, "#c8b07a", graine=52, grain=0.2)
    rgb, a = superposer((rgb, a), (r2, a2))
    ruban = _masque(lambda d: d.line([(9, 14), (19, 24)], fill=1, width=2))
    rgb[ruban & (a > 0)] = rampe("#7a2a20")[2]
    sceau = ellipse(17, 19, 2.6, 2.6)
    r3, a3 = icone(sceau, "#b02a24", graine=53, grain=0.15)
    return image(*superposer((rgb, a), (r3, a3)))


def lame_du_roi():
    """Lame du Roi Oublié : longue lame bleutée gravée de runes, garde et pommeau dorés, poignée violette."""
    lame = _masque(lambda d: d.polygon([(27, 2), (29, 4), (12, 21), (10, 19)], fill=1))
    garde = _masque(lambda d: d.polygon([(6, 17), (8, 15), (16, 23), (14, 25)], fill=1))
    poignee = _masque(lambda d: d.line([(9, 22), (4, 27)], fill=1, width=2))
    pommeau = ellipse(28, 3, 1.8, 1.8)
    rgb, a = icone(lame, "#a8b8cc", graine=61, grain=0.15)
    for k in range(4):  # runes lumineuses le long de la lame
        x, y = 25 - 4 * k, 6 + 4 * k
        rgb[y, x] = np.array([0.55, 0.9, 1.0])
    r2, a2 = icone(garde, "#d8a83a", graine=62, grain=0.2)
    rgb, a = superposer((rgb, a), (r2, a2))
    r3, a3 = icone(poignee, "#4a2a5a", graine=63, grain=0.2)
    rgb, a = superposer((rgb, a), (r3, a3))
    r4, a4 = icone(pommeau, "#e0b84a", graine=64, grain=0.1)
    return image(*superposer((rgb, a), (r4, a4)))


def marteau():
    """Marteau de forgeron : tête de fer trapue, manche de frêne bagué de cuir."""
    manche = _masque(lambda d: d.line([(5, 28), (19, 14)], fill=1, width=3))
    tete = _masque(lambda d: d.polygon([(13, 8), (20, 1), (30, 11), (23, 18)], fill=1))
    rgb, a = icone(manche, "#8a6238", graine=71)
    cuir = _masque(lambda d: d.line([(6, 27), (10, 23)], fill=1, width=3))
    rgb[cuir & (a > 0)] = rampe("#4a2e1c")[2]
    r2, a2 = icone(tete, "#8e939a", relief=np.full((32, 32), 0.6), graine=72, grain=0.25)
    face = _masque(lambda d: d.line([(20, 1), (30, 11)], fill=1, width=2))
    r2[face & (a2 > 0)] = rampe("#c8ccd2")[4]
    return image(*superposer((rgb, a), (r2, a2)))


OUTILS_METIERS = {"pelle_a_pain": (pelle_a_pain, "Pelle à enfourner", "Baker's Peel", "boulanger"),
                  "scie": (scie, "Scie de charpentier", "Carpenter's Saw", "scieur"),
                  "balance": (balance, "Balance de marchand", "Merchant's Scales", "marchand"),
                  "marteau": (marteau, "Marteau de forgeron", "Blacksmith's Hammer", "forgeron")}


def plan(dessin_):
    N = 32
    papier = np.zeros((N, N), bool)
    papier[6:26, 5:27] = True
    rgb, a = icone(papier, "#e6d6a8", relief=np.ones((N, N)) * 0.6, graine=11, grain=0.5)
    for x0 in (3, 26):
        rouleau = np.zeros((N, N), bool)
        rouleau[5:27, x0:x0 + 3] = True
        r2, a2 = icone(rouleau, "#d0b888", graine=12)
        rgb, a = superposer((rgb, a), (r2, a2))
    encre = rampe("#5a3a24")[0]
    for (y, x) in dessin_:
        rgb[y, x] = encre
    return image(rgb, a)


def _ligne(pts):
    out = []
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        n = max(abs(y1 - y0), abs(x1 - x0))
        for i in range(n + 1):
            out.append((round(y0 + (y1 - y0) * i / max(n, 1)), round(x0 + (x1 - x0) * i / max(n, 1))))
    return out


DESSINS_PLANS = {
    "chaumiere": _ligne([(22, 9), (14, 9), (9, 16), (14, 23), (22, 23), (22, 9)]) + _ligne([(22, 15), (17, 15), (17, 17), (22, 17)])
    + _ligne([(15, 11), (15, 13)]) + _ligne([(15, 19), (15, 21)]),
    "grenier": _ligne([(22, 8), (13, 8), (8, 16), (13, 24), (22, 24), (22, 8)]) + _ligne([(22, 13), (16, 13), (16, 19), (22, 19)])
    + _ligne([(16, 13), (22, 19)]) + _ligne([(16, 19), (22, 13)]),
    "tour_de_guet": _ligne([(23, 12), (11, 12), (11, 20), (23, 20)]) + _ligne([(11, 11), (8, 11), (8, 13), (9, 13), (9, 15), (8, 15),
                                                                              (8, 17), (9, 17), (9, 19), (8, 19), (8, 21), (11, 21)])
    + _ligne([(23, 15), (20, 15), (20, 17), (23, 17)]) + _ligne([(14, 16), (15, 16)]),
    "puits": _ligne([(22, 10), (17, 10), (17, 22), (22, 22), (22, 10)]) + _ligne([(17, 12), (11, 12)]) + _ligne([(17, 20), (11, 20)])
    + _ligne([(11, 9), (8, 16), (11, 23), (11, 9)]) + _ligne([(13, 16), (16, 16)]),
    "forge": _ligne([(23, 8), (14, 8), (9, 15), (14, 22), (23, 22), (23, 8)]) + _ligne([(23, 11), (17, 11), (17, 19), (23, 19)])
    + _ligne([(13, 19), (6, 19), (6, 21), (12, 21)]) + _ligne([(21, 13), (20, 14), (20, 16), (21, 17)]),
    # maison + four bombé et sa cheminée à gauche
    "boulangerie": _ligne([(23, 12), (15, 12), (10, 18), (15, 24), (23, 24), (23, 12)]) + _ligne([(23, 16), (19, 16), (19, 18), (23, 18)])
    + _ligne([(23, 6), (19, 6), (17, 8), (17, 10), (19, 11), (23, 11)]) + _ligne([(17, 8), (11, 8), (11, 9), (17, 9)])
    + _ligne([(21, 8), (21, 9)]),
    # hangar ouvert + lame de scie circulaire
    "scierie": _ligne([(23, 8), (14, 8), (8, 16), (14, 24), (23, 24)]) + _ligne([(14, 8), (14, 24)]) + _ligne([(23, 8), (23, 24)])
    + _ligne([(14, 12), (23, 12)]) + _ligne([(14, 20), (23, 20)])
    + _ligne([(17, 16), (18, 14), (20, 14), (21, 16), (20, 18), (18, 18), (17, 16)]) + _ligne([(19, 16), (19, 16)]),
    # étal : auvent rayé, poteaux, comptoir
    # chevalement de mine : deux jambes, chapeau, poulie et chaîne, puits
    "mine": _ligne([(24, 9), (10, 12)]) + _ligne([(24, 23), (10, 20)]) + _ligne([(9, 10), (9, 22)])
    + _ligne([(10, 16), (21, 16)]) + _ligne([(11, 15), (12, 14), (13, 15), (12, 16)]) + _ligne([(21, 13), (24, 13), (24, 19), (21, 19), (21, 13)]),
    # cabane de rondins et son toit, cible ronde à côté
    "cabane_chasseur": _ligne([(23, 9), (15, 9), (10, 15), (15, 21), (23, 21), (23, 9)]) + _ligne([(17, 9), (17, 21)])
    + _ligne([(19, 9), (19, 21)]) + _ligne([(21, 9), (21, 21)]) + _ligne([(23, 14), (19, 14), (19, 16), (23, 16)])
    + _ligne([(15, 24), (13, 26), (15, 28), (17, 26), (15, 24)]) + _ligne([(15, 26), (15, 26)]),
    "etal": _ligne([(12, 8), (9, 11), (9, 21), (12, 24), (12, 8)]) + _ligne([(9, 13), (12, 13)]) + _ligne([(9, 17), (12, 17)])
    + _ligne([(9, 21), (12, 21)]) + _ligne([(12, 10), (23, 10)]) + _ligne([(12, 22), (23, 22)])
    + _ligne([(18, 10), (18, 22)]) + _ligne([(16, 13), (17, 14)]) + _ligne([(16, 18), (17, 19)]),
}


# ============================================================================================ génération

def lire_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def objet_simple(assets, nom, img):
    img.save(assets / "textures/item" / f"{nom}.png")
    ecrire(assets / "models/item" / f"{nom}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": q(f"item/{nom}")}})
    ecrire(assets / "items" / f"{nom}.json", {"model": {"type": "minecraft:model", "model": q(f"item/{nom}")}})


def butin_entite(entrees):
    """Format 26.3 : « modifier » (liste) et « type » pour chaque fonction (comme butin_minerai)."""
    pools = []
    for nom, mini, maxi in entrees:
        mod = [{"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": mini, "max": maxi}},
               {"type": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
                "count": {"type": "minecraft:uniform", "min": 0, "max": 1}}]
        pools.append({"rolls": 1, "entries": [{"type": "minecraft:item", "name": nom, "modifier": mod}]})
    return {"type": "minecraft:entity", "pools": pools}


def butin_coffre(pools):
    out = []
    for rolls, entrees in pools:
        e = []
        for nom, poids, mini, maxi in entrees:
            if nom == "minecraft:air":
                e.append({"type": "minecraft:empty", "weight": poids})
                continue
            ent = {"type": "minecraft:item", "name": nom, "weight": poids}
            if maxi > 1:
                ent["modifier"] = [{"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": mini, "max": maxi}}]
            e.append(ent)
        r = rolls if isinstance(rolls, int) else {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]}
        out.append({"rolls": r, "entries": e})
    return {"type": "minecraft:chest", "pools": out}


def generer(racine: Path):
    res = racine / "src/main/resources"
    assets = res / "assets" / MODID
    data = res / "data" / MODID
    lang_fr = lire_json(assets / "lang/fr_fr.json")
    lang_en = lire_json(assets / "lang/en_us.json")

    # ---------------------------------------------------------------- plans du village
    for nom, fn in B.PLANS.items():
        p = fn()
        ecrire(data / "plans" / f"{nom}.json", p)
        objet = f"plan_{nom}"
        objet_simple(assets, objet, plan(DESSINS_PLANS[nom]))
        lang_fr[f"item.{MODID}.{objet}"] = f"Plan : {p['titre']['fr'].lower()}"
        lang_en[f"item.{MODID}.{objet}"] = f"Plan: {p['titre']['en']}"
        lang_fr[f"plan.{MODID}.{nom}"] = p["titre"]["fr"]
        lang_en[f"plan.{MODID}.{nom}"] = p["titre"]["en"]
    cles = {"chaumiere": q("torchis"), "grenier": "minecraft:wheat", "tour_de_guet": q("moellons"),
            "puits": "minecraft:bucket", "forge": "minecraft:iron_ingot", "boulangerie": "minecraft:brick",
            "scierie": "minecraft:iron_axe", "etal": "minecraft:emerald", "mine": "minecraft:iron_pickaxe",
            "cabane_chasseur": "minecraft:bow"}
    for nom, cle in cles.items():
        ecrire(data / "recipe" / f"plan_{nom}.json", {
            "type": "minecraft:crafting_shapeless", "category": "misc",
            "ingredients": ["minecraft:paper", "minecraft:paper", "#minecraft:coals", cle],
            "result": {"id": q(f"plan_{nom}"), "count": 1}})

    # ---------------------------------------------------------------- outils des métiers d'atelier
    recettes_outils = {
        "pelle_a_pain": {"type": "minecraft:crafting_shaped", "category": "equipment",
                         "pattern": ["  P", " S ", "S  "], "key": {"P": "#minecraft:planks", "S": "minecraft:stick"}},
        "scie": {"type": "minecraft:crafting_shaped", "category": "equipment",
                 "pattern": ["II ", " IS", "  S"], "key": {"I": "minecraft:iron_ingot", "S": "minecraft:stick"}},
        "balance": {"type": "minecraft:crafting_shaped", "category": "equipment",
                    "pattern": [" G ", "III", " S "], "key": {"G": "minecraft:gold_ingot", "I": "minecraft:iron_ingot",
                                                             "S": "minecraft:stick"}},
        "marteau": {"type": "minecraft:crafting_shaped", "category": "equipment",
                    "pattern": ["II ", "IS ", "  S"], "key": {"I": "minecraft:iron_ingot", "S": "minecraft:stick"}},
    }
    for nom, (dessin, fr, en, _) in OUTILS_METIERS.items():
        objet_simple(assets, nom, dessin())
        lang_fr[f"item.{MODID}.{nom}"] = fr
        lang_en[f"item.{MODID}.{nom}"] = en
        r = dict(recettes_outils[nom])
        r["result"] = {"id": q(nom), "count": 1}
        ecrire(data / "recipe" / f"{nom}.json", r)
    for metier, fr, en in (("boulanger", "Boulanger", "Baker"), ("scieur", "Scieur", "Sawyer"),
                           ("marchand", "Marchand", "Merchant"), ("mineur", "Mineur", "Miner"),
                           ("forgeron", "Forgeron", "Blacksmith"), ("chasseur", "Chasseur", "Hunter")):
        lang_fr[f"metier.{MODID}.{metier}"] = fr
        lang_en[f"metier.{MODID}.{metier}"] = en
    lang_fr[f"message.{MODID}.marchand.occupe"] = "%s est déjà en affaires avec quelqu'un."
    lang_en[f"message.{MODID}.marchand.occupe"] = "%s is already trading with someone."

    # ---------------------------------------------------------------- habitants (un modèle par métier, 4 apparences)
    import habitants as Hb
    (assets / "textures/entity/habitant").mkdir(parents=True, exist_ok=True)
    for metier in Hb.METIERS:
        for app in range(len(Hb.APPARENCES)):
            geo, texture, _ = Hb.construire(metier, app)
            texture.save(assets / "textures/entity/habitant" / f"{metier}_{app}.png")
            if app == 0:
                ecrire(assets / "geckolib/models/entity" / f"habitant_{metier}.geo.json", geo)
                if metier == "sans_metier":
                    ecrire(assets / "geckolib/models/entity/habitant.geo.json", geo)
                    texture.save(assets / "textures/entity/habitant.png")
    ecrire(assets / "geckolib/animations/entity/habitant.animation.json", Hb.animations())

    # ---------------------------------------------------------------- structures
    biomes = {"tour_ruinee": [q("hautes_terres"), q("marches_du_givre")],
              "cercle_de_pierres": [q("sylve_des_anciens")],
              "campement_abandonne": [q("hautes_terres")],
              "crypte_du_roi": [q("hautes_terres"), q("sylve_des_anciens")]}
    espacement = {"tour_ruinee": (28, 10, 61107), "cercle_de_pierres": (24, 8, 61108),
                  "campement_abandonne": (34, 12, 61109), "crypte_du_roi": (36, 12, 61110)}
    # La crypte est enterrée : la couche du sol du gabarit est à y = SURFACE_CRYPTE, pas d'adaptation du terrain.
    reglages = {"crypte_du_roi": {"start_height": {"absolute": -(B.SURFACE_CRYPTE + 1)}, "step": "underground_structures",
                                  "terrain_adaptation": "none", "max_distance_from_center": 80}}
    for nom, fn in B.STRUCTURES.items():
        g = fn()
        nbt = g.gabarit()
        lire_nbt(nbt)  # vérifie que le fichier se relit
        ecrire(data / "structure" / f"{nom}.nbt", nbt)
        ecrire(data / "tags/worldgen/biome/a_structure" / f"{nom}.json", {"values": biomes[nom]})
        ecrire(data / "worldgen/template_pool" / f"{nom}.json", {
            "elements": [{"element": {"element_type": "minecraft:single_pool_element", "location": q(nom),
                                      "processors": {"processors": []}, "projection": "rigid"}, "weight": 1}],
            "fallback": "minecraft:empty"})
        structure = {
            "type": "minecraft:jigsaw", "biomes": f"#{MODID}:a_structure/{nom}", "max_distance_from_center": 32,
            "project_start_to_heightmap": "WORLD_SURFACE_WG", "size": 1, "spawn_overrides": {},
            "start_height": {"absolute": -1}, "start_pool": q(nom), "step": "surface_structures",
            "terrain_adaptation": "beard_thin", "use_expansion_hack": False}
        structure.update(reglages.get(nom, {}))
        ecrire(data / "worldgen/structure" / f"{nom}.json", structure)
        sp, se, sel = espacement[nom]
        ecrire(data / "worldgen/structure_set" / f"{nom}.json", {
            "placement": {"type": "minecraft:random_spread", "salt": sel, "separation": se, "spacing": sp},
            "structures": [{"structure": q(nom), "weight": 1}]})
    ecrire(data / "loot_table/chests/tour_ruinee.json", butin_coffre([
        ((2, 5), [("minecraft:bread", 10, 1, 3), ("minecraft:arrow", 8, 4, 12), ("minecraft:iron_ingot", 6, 1, 3),
                  (q("lingot_bronze"), 6, 1, 3), (q("lingot_etain"), 6, 1, 4), ("minecraft:torch", 6, 2, 8),
                  (q("plan_tour_de_guet"), 3, 1, 1), (q("fourrure_de_loup"), 4, 1, 2)]),
        (1, [("minecraft:iron_sword", 3, 1, 1), ("minecraft:shield", 3, 1, 1), (q("mithril_brut"), 1, 1, 2),
             ("minecraft:air", 6, 1, 1)])]))
    ecrire(data / "loot_table/chests/cercle_de_pierres.json", butin_coffre([
        ((2, 4), [("minecraft:honey_bottle", 6, 1, 2), ("minecraft:glow_berries", 8, 2, 6), ("minecraft:amethyst_shard", 5, 1, 4),
                  ("minecraft:golden_apple", 1, 1, 1), (q("lingot_argent"), 4, 1, 2), ("minecraft:experience_bottle", 4, 1, 3),
                  ("minecraft:moss_block", 6, 2, 6)])]))
    ecrire(data / "loot_table/chests/campement_abandonne.json", butin_coffre([
        ((3, 6), [("minecraft:bread", 12, 2, 6), ("minecraft:wheat_seeds", 10, 2, 8), ("minecraft:oak_sapling", 6, 1, 4),
                  (q("torchis"), 8, 4, 12), (q("moellons"), 8, 4, 16), (q("plan_chaumiere"), 6, 1, 1),
                  (q("plan_grenier"), 4, 1, 1), ("minecraft:iron_axe", 2, 1, 1), ("minecraft:iron_hoe", 2, 1, 1)])]))

    # ---------------------------------------------------------------- créatures
    for ident in C.CREATURES:
        geo, tex, anim, _ = C.construire(ident)
        ecrire(assets / "geckolib/models/entity" / f"{ident}.geo.json", geo)
        ecrire(assets / "geckolib/animations/entity" / f"{ident}.animation.json", anim)
        (assets / "textures/entity").mkdir(parents=True, exist_ok=True)
        tex.save(assets / "textures/entity" / f"{ident}.png")
    oeufs = {"loup_des_neiges": ("#e6ecef", "#7a8aa0"), "sanglier": ("#5a4030", "#ece2c8"), "cerf": ("#9a6a40", "#f0e4cc")}
    for i, (ident, (f, t)) in enumerate(oeufs.items()):
        objet_simple(assets, f"oeuf_{ident}", C.oeuf(f, t, 900 + i))
    objet_simple(assets, "fourrure_de_loup", fourrure_de_loup())
    objet_simple(assets, "defense_de_sanglier", defense_de_sanglier())
    objet_simple(assets, "venaison_crue", venaison(False))
    objet_simple(assets, "venaison_cuite", venaison(True))
    ecrire(data / "loot_table/entities/loup_des_neiges.json", butin_entite([
        (q("fourrure_de_loup"), 0, 2), ("minecraft:bone", 0, 2)]))
    ecrire(data / "loot_table/entities/sanglier.json", butin_entite([
        ("minecraft:porkchop", 1, 3), ("minecraft:leather", 0, 2), (q("defense_de_sanglier"), 0, 1)]))
    ecrire(data / "loot_table/entities/cerf.json", butin_entite([
        (q("venaison_crue"), 1, 3), ("minecraft:leather", 0, 2)]))
    for mode, t, xp in (("smelting", 200, 0.35), ("smoking", 100, 0.35), ("campfire_cooking", 600, 0.35)):
        ecrire(data / "recipe" / f"venaison_cuite_{mode}.json", {
            "type": f"minecraft:{mode}", "category": "food", "cookingtime": t, "experience": xp,
            "ingredient": q("venaison_crue"), "result": {"id": q("venaison_cuite")}})
    ecrire(data / "recipe/cuir_de_fourrure.json", {
        "type": "minecraft:crafting_shapeless", "category": "misc", "ingredients": [q("fourrure_de_loup")],
        "result": {"id": "minecraft:leather", "count": 1}})
    ecrire(data / "recipe/laine_de_fourrure.json", {
        "type": "minecraft:crafting_shapeless", "category": "misc",
        "ingredients": [q("fourrure_de_loup"), q("fourrure_de_loup")], "result": {"id": "minecraft:white_wool", "count": 1}})
    ecrire(data / "recipe/poudre_de_defense.json", {
        "type": "minecraft:crafting_shapeless", "category": "misc", "ingredients": [q("defense_de_sanglier")],
        "result": {"id": "minecraft:bone_meal", "count": 4}})

    # ---------------------------------------------------------------- ennemis de la 0.3 « Aventure »
    import ennemis as En
    for ident in En.ENNEMIS:
        geo, tex, _ = En.construire(ident, {"pillard": 1, "pillard_archer": 2}.get(ident, 0))
        ecrire(assets / "geckolib/models/entity" / f"{ident}.geo.json", geo)
        ecrire(assets / "geckolib/animations/entity" / f"{ident}.animation.json", En.animations())
        tex.save(assets / "textures/entity" / f"{ident}.png")
    oeufs_ennemis = {"pillard": ("#5a4030", "#3a3a2e"), "pillard_archer": ("#4a4a34", "#2e3a26"),
                     "revenant": ("#c8c0a8", "#4a1e1e"), "roi_revenant": ("#3a1a4a", "#d8a83a")}
    for i, (ident, (f, tt)) in enumerate(oeufs_ennemis.items()):
        objet_simple(assets, f"oeuf_{ident}", C.oeuf(f, tt, 920 + i))
    objet_simple(assets, "parchemin_rumeur", parchemin_rumeur())
    objet_simple(assets, "lame_du_roi", lame_du_roi())
    lame = assets / "models/item/lame_du_roi.json"
    ecrire(lame, {"parent": "minecraft:item/handheld", "textures": {"layer0": q("item/lame_du_roi")}})
    ecrire(data / "loot_table/entities/pillard.json", butin_entite([
        ("minecraft:leather", 0, 2), ("minecraft:bread", 0, 2), ("minecraft:iron_nugget", 0, 3)]))
    ecrire(data / "loot_table/entities/pillard_archer.json", butin_entite([
        ("minecraft:arrow", 1, 4), ("minecraft:leather", 0, 1), ("minecraft:iron_nugget", 0, 2)]))
    ecrire(data / "loot_table/entities/revenant.json", butin_entite([
        ("minecraft:bone", 0, 3), ("minecraft:iron_nugget", 1, 4), ("minecraft:rotten_flesh", 0, 2)]))
    roi = butin_entite([(q("lingot_mithril"), 2, 4), ("minecraft:emerald", 4, 8), ("minecraft:bone", 2, 5)])
    roi["pools"].insert(0, {"rolls": 1, "entries": [{"type": "minecraft:item", "name": q("lame_du_roi")}]})
    ecrire(data / "loot_table/entities/roi_revenant.json", roi)
    ecrire(res / "data/minecraft/tags/entity_type/undead.json",
           {"replace": False, "values": [q("revenant"), q("roi_revenant")]})
    ecrire(data / "tags/worldgen/structure/crypte.json", {"values": [q("crypte_du_roi")]})
    ecrire(data / "loot_table/chests/piege_fleches.json", butin_coffre([(1, [("minecraft:arrow", 1, 6, 12)])]))
    ecrire(data / "loot_table/chests/crypte.json", butin_coffre([
        ((3, 6), [("minecraft:bone", 10, 2, 6), ("minecraft:iron_nugget", 8, 3, 9), (q("lingot_argent"), 6, 1, 3),
                  ("minecraft:candle", 6, 1, 3), ("minecraft:emerald", 5, 1, 3), (q("lingot_bronze"), 5, 1, 3),
                  (q("parchemin_rumeur"), 2, 1, 1), ("minecraft:golden_apple", 1, 1, 1)]),
        (1, [(q("mithril_brut"), 3, 1, 2), ("minecraft:iron_sword", 3, 1, 1), ("minecraft:air", 5, 1, 1)])]))
    ecrire(data / "loot_table/chests/crypte_tresor.json", butin_coffre([
        ((4, 7), [("minecraft:gold_ingot", 10, 2, 6), ("minecraft:emerald", 10, 3, 8), (q("lingot_mithril"), 6, 1, 3),
                  ("minecraft:diamond", 3, 1, 2), (q("lingot_argent"), 8, 2, 5), ("minecraft:golden_apple", 3, 1, 2),
                  (q("plan_tour_de_guet"), 3, 1, 1), (q("plan_forge"), 3, 1, 1), ("minecraft:experience_bottle", 6, 2, 5)]),
        (1, [(q("adamantite_brut"), 1, 1, 1), ("minecraft:enchanted_golden_apple", 1, 1, 1), ("minecraft:air", 6, 1, 1)])]))

    # Apparitions dans les biomes d'Eldoria
    apparitions = {
        "marches_du_givre": [("monster", "loup_des_neiges", 60, 2, 4)],
        "hautes_terres": [("creature", "sanglier", 7, 2, 4), ("creature", "cerf", 6, 2, 3),
                          ("monster", "pillard", 10, 1, 3), ("monster", "pillard_archer", 5, 1, 2)],
        "sylve_des_anciens": [("creature", "sanglier", 8, 2, 4), ("creature", "cerf", 9, 2, 4),
                              ("monster", "pillard", 8, 1, 3), ("monster", "pillard_archer", 5, 1, 2)],
    }
    for biome, liste in apparitions.items():
        p = data / "worldgen/biome" / f"{biome}.json"
        b = lire_json(p)
        cats = b["attributes"]["minecraft:gameplay/natural_mob_spawns"]["argument"]["spawns_by_category"]
        for cat, ident, poids, mini, maxi in liste:
            cats.setdefault(cat, [])
            cats[cat] = [e for e in cats[cat] if e["type"] != q(ident)]
            cats[cat].append({"type": q(ident), "count": {"type": "minecraft:uniform", "min_inclusive": mini,
                                                          "max_inclusive": maxi}, "weight": poids})
        p.write_text(json.dumps(b, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ---------------------------------------------------------------- traductions
    T = TRADUCTIONS
    for k, (fr, en) in T.items():
        lang_fr[k.replace("%m", MODID)] = fr
        lang_en[k.replace("%m", MODID)] = en
    ecrire(assets / "lang/fr_fr.json", dict(sorted(lang_fr.items())))
    ecrire(assets / "lang/en_us.json", dict(sorted(lang_en.items())))
    print(f"Contenu 0.2 : {len(B.PLANS)} plans, {len(B.STRUCTURES)} structures, {len(C.CREATURES)} créatures")


TRADUCTIONS = {
    # 0.3 « Aventure » : ennemis, raids, crypte, parchemin
    "entity.%m.pillard": ("Pillard", "Brigand"),
    "entity.%m.pillard_archer": ("Pillard archer", "Brigand Archer"),
    "entity.%m.revenant": ("Revenant", "Revenant"),
    "entity.%m.roi_revenant": ("Le Roi Revenant", "The Revenant King"),
    "item.%m.oeuf_pillard": ("Œuf d'apparition de pillard", "Brigand Spawn Egg"),
    "item.%m.oeuf_pillard_archer": ("Œuf d'apparition de pillard archer", "Brigand Archer Spawn Egg"),
    "item.%m.oeuf_revenant": ("Œuf d'apparition de revenant", "Revenant Spawn Egg"),
    "item.%m.oeuf_roi_revenant": ("Œuf d'apparition du Roi Revenant", "Revenant King Spawn Egg"),
    "item.%m.parchemin_rumeur": ("Parchemin de rumeur", "Scroll of Rumours"),
    "item.%m.lame_du_roi": ("Lame du Roi Oublié", "Blade of the Forgotten King"),
    "message.%m.rumeur.crypte": ("Un vieux récit parle d'une crypte à environ %s blocs vers %s.",
                                 "An old tale speaks of a crypt about %s blocks to the %s."),
    "message.%m.rumeur.rien": ("Le parchemin ne parle d'aucune crypte à moins de 1 600 blocs.",
                               "The scroll tells of no crypt within 1,600 blocks."),
    "direction.%m.nord": ("le nord", "north"), "direction.%m.nord_est": ("le nord-est", "north-east"),
    "direction.%m.est": ("l'est", "east"), "direction.%m.sud_est": ("le sud-est", "south-east"),
    "direction.%m.sud": ("le sud", "south"), "direction.%m.sud_ouest": ("le sud-ouest", "south-west"),
    "direction.%m.ouest": ("l'ouest", "west"), "direction.%m.nord_ouest": ("le nord-ouest", "north-west"),
    "message.%m.roi_revenant.garde": ("Le Roi Oublié se relève et appelle sa garde !",
                                      "The Forgotten King rises and calls his guard!"),
    "raid.%m.titre": ("Raid de pillards sur %s", "Brigand raid on %s"),
    "raid.%m.debut": ("Des pillards attaquent %s ! (%s)", "Brigands are attacking %s! (%s)"),
    "raid.%m.tour": ("La tour de guet a repéré les pillards : les gardes sont prêts.",
                     "The watchtower spotted the brigands: the guards are ready."),
    "raid.%m.victoire": ("%s a repoussé les pillards ! %s émeraudes ont été rangées au coffre du village.",
                         "%s drove off the brigands! %s emeralds were put in the village chest."),
    "raid.%m.fuite": ("Les pillards fuient %s en emportant %s provisions.", "The brigands flee %s, taking %s provisions."),
    # créatures et objets
    "entity.%m.loup_des_neiges": ("Loup des neiges", "Snow Wolf"),
    "entity.%m.sanglier": ("Sanglier", "Wild Boar"),
    "entity.%m.cerf": ("Cerf", "Deer"),
    "item.%m.oeuf_loup_des_neiges": ("Œuf d'apparition de loup des neiges", "Snow Wolf Spawn Egg"),
    "item.%m.oeuf_sanglier": ("Œuf d'apparition de sanglier", "Wild Boar Spawn Egg"),
    "item.%m.oeuf_cerf": ("Œuf d'apparition de cerf", "Deer Spawn Egg"),
    "item.%m.fourrure_de_loup": ("Fourrure de loup des neiges", "Snow Wolf Pelt"),
    "item.%m.defense_de_sanglier": ("Défense de sanglier", "Boar Tusk"),
    "item.%m.venaison_crue": ("Venaison crue", "Raw Venison"),
    "item.%m.venaison_cuite": ("Venaison rôtie", "Roasted Venison"),
    "itemGroup.%m.village": ("Terres Oubliées — Village et nature", "Forgotten Lands — Village and Wilds"),
    # métiers
    "metier.%m.fermier": ("Fermier", "Farmer"),
    "metier.%m.garde": ("Garde", "Guard"),
    "metier.%m.macon": ("Maçon", "Mason"),
    # habitants
    "message.%m.habitant.fiche": ("%s, %s — %s — %s", "%s, %s — %s — %s"),
    "message.%m.habitant.faim": ("affamé", "hungry"),
    "message.%m.habitant.rassasie": ("rassasié", "well fed"),
    "message.%m.habitant.metier": ("%s devient %s.", "%s becomes a %s."),
    "message.%m.habitant.outils": ("Donnez-lui une hache (bûcheron), une houe (fermier), une épée (garde), une pelle (maçon), "
                                   "une pelle à enfourner (boulanger), une scie (scieur), une balance (marchand), une pioche "
                                   "(mineur), un marteau de forgeron (forgeron) ou un arc (chasseur).",
                                   "Give them an axe (woodcutter), hoe (farmer), sword (guard), shovel (mason), baker's peel "
                                   "(baker), saw (sawyer), scales (merchant), pickaxe (miner), blacksmith's hammer (blacksmith) "
                                   "or bow (hunter)."),
    "message.%m.habitant.etranger": ("%s appartient à un autre village.", "%s belongs to another village."),
    # village
    "message.%m.village.aide": ("Posez un coffre contre la pierre (stockage) ; clic droit avec %s pains pour recruter un habitant.",
                                "Place a chest against the stone (storage); right-click with %s bread to recruit a villager."),
    "message.%m.village.stock": ("Stock : %s bûches, %s nourriture", "Storage: %s logs, %s food"),
    "message.%m.village.batiments": ("Bâtiments : %s", "Buildings: %s"),
    "message.%m.village.aucun_batiment": ("Bâtiments : aucun (utilisez un plan près du village)",
                                         "Buildings: none (use a plan near the village)"),
    "message.%m.village.chantier": ("Chantier : %s — %s %%", "Construction: %s — %s%%"),
    "message.%m.village.manque": ("Il manque au stockage : %s", "Missing from storage: %s"),
    "message.%m.village.sans_macon": ("Personne ne construit : donnez une pelle à un habitant pour en faire un maçon.",
                                     "Nobody is building: give a shovel to a villager to make them a mason."),
    "message.%m.village.niveau_up": ("⚑ %s devient : %s !", "⚑ %s is now a %s!"),
    "message.%m.village.faim": ("%s habitant(s) ont faim : mettez de la nourriture dans le stockage.",
                               "%s villager(s) are hungry: put food in the storage."),
    "message.%m.village.prochain": ("Prochain niveau : %s bâtiments et %s habitants.", "Next level: %s buildings and %s villagers."),
    "message.%m.plan.pose": ("Chantier ouvert : %s pour %s. Matériaux :", "Construction site opened: %s for %s. Materials:"),
    "message.%m.plan.materiau": ("  • %s × %s", "  • %s × %s"),
    "message.%m.plan.sans_village": ("Aucune pierre de fondation à moins de %s blocs.", "No foundation stone within %s blocks."),
    "message.%m.plan.occupe": ("%s a déjà un chantier en cours (%s).", "%s already has a construction in progress (%s)."),
    "message.%m.plan.termine": ("⚒ %s : %s est terminé !", "⚒ %s: the %s is finished!"),
    "message.%m.plan.annule": ("Chantier annulé.", "Construction cancelled."),
    "item.%m.plan.aide": ("Clic droit sur le sol, là où sera la porte (la maison s'étend devant vous).",
                         "Right-click the ground where the door will be (the building extends away from you)."),
    # compétences
    "competence.%m.combat": ("Combat", "Combat"),
    "competence.%m.artisanat": ("Artisanat", "Craftsmanship"),
    "competence.%m.exploration": ("Exploration", "Exploration"),
    "competence.%m.commandement": ("Commandement", "Leadership"),
    "competence.%m.commerce": ("Commerce", "Trade"),
    "competence.%m.bonus.combat": ("+%s dégâts au corps à corps", "+%s melee damage"),
    "competence.%m.bonus.artisanat": ("+%s %% vitesse de minage", "+%s%% mining speed"),
    "competence.%m.bonus.exploration": ("+%s %% vitesse de déplacement", "+%s%% movement speed"),
    "competence.%m.bonus.commandement": ("recrutement à %s pain(s), +%s habitants", "recruiting costs %s bread, +%s villagers"),
    "competence.%m.bonus.commerce": ("+%s chance", "+%s luck"),
    "message.%m.competences.titre": ("✦ Compétences de %s", "✦ Skills of %s"),
    "message.%m.competences.ligne": ("%s — niveau %s (%s / %s) : %s", "%s — level %s (%s / %s): %s"),
    "message.%m.competences.max": ("%s — niveau %s (maximum) : %s", "%s — level %s (max): %s"),
    "message.%m.competences.niveau": ("✦ %s passe au niveau %s !", "✦ %s reaches level %s!"),
    # recherches, conseil du village (0.4)
    "recherche.%m.recensement": ('Recensement', 'Census'),
    "recherche.%m.recensement.effet": ('Compter les habitants et les biens. Exigé pour devenir un village (niveau 3).', 'Count people and goods. Required to become a village (level 3).'),
    "recherche.%m.organisation": ('Organisation des métiers', 'Guild Organisation'),
    "recherche.%m.organisation.effet": ('Les bâtiments peuvent passer au niveau 2 (effet doublé).', 'Buildings can be upgraded to level 2 (double effect).'),
    "recherche.%m.gestion": ('Gestion du territoire', 'Land Management'),
    "recherche.%m.gestion.effet": ('Les bâtiments peuvent passer au niveau 3. Exigée pour devenir une cité.', 'Buildings can be upgraded to level 3. Required to become a city.'),
    "recherche.%m.rotation": ('Rotation des cultures', 'Crop Rotation'),
    "recherche.%m.rotation.effet": ('Le fermier récolte une part de plus par plant.', 'The farmer harvests one extra crop per plant.'),
    "recherche.%m.conservation": ('Conservation des vivres', 'Food Preservation'),
    "recherche.%m.conservation.effet": ('Les habitants mangent moitié moins souvent.', 'Villagers eat half as often.'),
    "recherche.%m.extraction": ('Extraction profonde', 'Deep Mining'),
    "recherche.%m.extraction.effet": ('Le mineur rapporte deux fois plus de charbon et de minerai.', 'The miner brings back twice as much coal and ore.'),
    "recherche.%m.metallurgie": ('Métallurgie', 'Metallurgy'),
    "recherche.%m.metallurgie.effet": ('Le forgeron fond 8 minerais par charbon au lieu de 4.', 'The blacksmith smelts 8 ores per coal instead of 4.'),
    "recherche.%m.forge_specialisee": ('Forge spécialisée', 'Specialised Smithing'),
    "recherche.%m.forge_specialisee.effet": ("Le forgeron équipe les gardes d'une cotte de mailles et d'un casque de fer (10 lingots de fer chacun).", 'The blacksmith equips guards with chainmail and an iron helmet (10 iron ingots each).'),
    "recherche.%m.palissades": ('Palissades', 'Palisades'),
    "recherche.%m.palissades.effet": ("Les gardes gagnent 4 points d'armure. Exigées pour devenir un bourg fortifié.", 'Guards gain 4 armour points. Required to become a fortified town.'),
    "recherche.%m.entrainement": ('Entraînement militaire', 'Military Training'),
    "recherche.%m.entrainement.effet": ('Les gardes frappent plus fort (+3) et ont 10 points de vie de plus.', 'Guards hit harder (+3) and have 10 more health.'),
    "recherche.%m.tours": ('Tours renforcées', 'Reinforced Towers'),
    "recherche.%m.tours.effet": ('Pendant un raid, la tour de guet donne Force II et Résistance II aux gardes.', 'During a raid, the watchtower gives guards Strength II and Resistance II.'),
    "recherche.%m.logements": ('Logements améliorés', 'Better Housing'),
    "recherche.%m.logements.effet": ("Trois places d'habitants de plus.", 'Room for three more villagers.'),
    "recherche.%m.medecine": ('Médecine', 'Medicine'),
    "recherche.%m.medecine.effet": ('Les habitants blessés se soignent peu à peu, même sans puits.', 'Wounded villagers slowly heal, even without a well.'),
    "recherche.%m.moral": ('Moral', 'Morale'),
    "recherche.%m.moral.effet": ('Les artisans font leur tournée deux fois plus souvent.', 'Craftsmen do their rounds twice as often.'),
    "recherche.%m.marches": ('Marchés', 'Markets'),
    "recherche.%m.marches.effet": ('Le marchand achète minerai et charbon, vend pioches et arcs ; recruter coûte un pain de moins.', 'The merchant buys ore and coal, sells pickaxes and bows; recruiting costs one less bread.'),
    "recherche.%m.comptoirs": ('Comptoirs', 'Trading Posts'),
    "recherche.%m.comptoirs.effet": ("Le marchand rachète les lingots d'étain, d'argent, de bronze et de mithril.", 'The merchant buys tin, silver, bronze and mithril ingots.'),
    "branche.%m.agriculture": ('Agriculture', 'Agriculture'),
    "branche.%m.agriculture.court": ('Agric.', 'Farming'),
    "branche.%m.industrie": ('Industrie', 'Industry'),
    "branche.%m.industrie.court": ('Industrie', 'Industry'),
    "branche.%m.defense": ('Défense', 'Defence'),
    "branche.%m.defense.court": ('Défense', 'Defence'),
    "branche.%m.societe": ('Société', 'Society'),
    "branche.%m.societe.court": ('Société', 'Society'),
    "branche.%m.economie": ('Économie', 'Economy'),
    "branche.%m.economie.court": ('Économie', 'Economy'),
    "branche.%m.administration": ('Administration', 'Administration'),
    "branche.%m.administration.court": ('Admin.', 'Admin.'),
    'recherche.%m.minutes': ('%s min', '%s min'),
    'recherche.%m.secondes': ('%s s', '%s s'),
    'recherche.%m.planches': ('Planches (toutes)', 'Planks (any)'),
    'recherche.%m.charbon': ('Charbon (ou de bois)', 'Coal (or charcoal)'),
    'message.%m.recherche.lancee': ('📜 %s : recherche « %s » lancée (%s).', '📜 %s: research “%s” started (%s).'),
    'message.%m.recherche.terminee': ('📜 %s : recherche « %s » terminée !', '📜 %s: research “%s” complete!'),
    'message.%m.recherche.manque': ('Il manque au stockage : %s × %s', 'Missing from storage: %s × %s'),
    'message.%m.recherche.prerequis': ("Il faut d'abord la recherche « %s ».", 'Research “%s” is needed first.'),
    'message.%m.recherche.occupe': ('Une recherche est déjà en cours : %s.', 'A research is already in progress: %s.'),
    'message.%m.recherche.deja': ('« %s » est déjà connue.', '“%s” is already known.'),
    'message.%m.recherche.niveau': ("Le village doit d'abord devenir : %s.", 'The village must first become a %s.'),
    'message.%m.amelioration.faite': ('⚒ %s : %s passe au niveau %s !', '⚒ %s: the %s reaches level %s!'),
    'message.%m.amelioration.recherche': ('Il faut la recherche « %s ».', 'Research “%s” is required.'),
    'message.%m.amelioration.max': ('%s est déjà au niveau maximal.', 'The %s is already at maximum level.'),
    'message.%m.village.prochain_recherche': ('…et la recherche « %s » (%s recherches en tout).', '…and the “%s” research (%s researches in all).'),
    'message.%m.village.recherche': ('Recherche en cours : %s — %s %%', 'Research in progress: %s — %s%%'),
    'message.%m.village.conseil': ('Clic droit sur la pierre : conseil du village (recherches, bâtiments). Accroupi : cette fiche.', 'Right-click the stone: village council (research, buildings). Sneaking: this summary.'),
    'container.%m.conseil': ('Conseil de %s', 'Council of %s'),
    'conseil.%m.entete': ('%s · %s / %s habitants · %s bâtiments · %s recherches', '%s · %s / %s villagers · %s buildings · %s researches'),
    'conseil.%m.prochain': ('Pour devenir %s : %s bâtiments, %s habitants', 'To become a %s: %s buildings, %s villagers'),
    'conseil.%m.prochain_recherche': (', %s (%s recherches)', ', %s (%s researches)'),
    'conseil.%m.niveau_max': ('Le village est à son plus haut niveau.', 'The village has reached its highest level.'),
    'conseil.%m.recherches': ('Recherches', 'Research'),
    'conseil.%m.batiments': ('Bâtiments', 'Buildings'),
    'conseil.%m.aucune': ('Aucune recherche en cours : cliquez sur une recherche disponible.', 'No research in progress: click an available one.'),
    'conseil.%m.en_cours': ('En cours : %s — %s %%', 'In progress: %s — %s%%'),
    'conseil.%m.cout': ('Coût : %s', 'Cost: %s'),
    'conseil.%m.duree': ('Durée : %s', 'Duration: %s'),
    'conseil.%m.prerequis': ('Prérequis : %s', 'Requires: %s'),
    'conseil.%m.niveau_requis': ('Niveau du village : %s', 'Village level: %s'),
    'conseil.%m.terminee': ('Terminée', 'Complete'),
    'conseil.%m.en_cours_court': ('En cours : %s %%', 'In progress: %s%%'),
    'conseil.%m.cliquer': ('Cliquer pour lancer (le coût est pris dans le coffre du village)', 'Click to start (cost is taken from the village chest)'),
    'conseil.%m.sans_ressources': ("Le coffre du village n'a pas de quoi payer", 'The village chest cannot pay for it'),
    'conseil.%m.en_attente': ('Une autre recherche est en cours', 'Another research is in progress'),
    'conseil.%m.verrouillee': ('Verrouillée', 'Locked'),
    'conseil.%m.aucun_batiment': ('Aucun bâtiment terminé. Utilisez un plan près de la pierre ; le maçon le construira.', 'No finished building yet. Use a plan near the stone; the mason will build it.'),
    'conseil.%m.ameliorer': ('Améliorer : %s → niveau %s', 'Upgrade: %s → level %s'),
    'conseil.%m.effet_niveau': ("L'effet du bâtiment est multiplié par son niveau (logements, production de l'atelier…).", "The building's effect is multiplied by its level (housing, workshop output…)."),
    'conseil.%m.cliquer_ameliorer': ('Cliquer pour améliorer', 'Click to upgrade'),
    'conseil.%m.recherche_manquante': ('Recherche nécessaire', 'Research needed'),
    'conseil.%m.aide_batiments': ('Losanges : niveau du bâtiment. ▲ : améliorer (survol pour le coût).', 'Diamonds: building level. ▲: upgrade (hover for the cost).'),
}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage : python3 outils/generer_contenu.py <racine du dépôt>")
    generer(Path(sys.argv[1]).resolve())
