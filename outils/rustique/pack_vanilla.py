"""Pack « Terres Oubliées — Rustique » : textures 128×128 des blocs de Minecraft.

Chaque entrée du catalogue renvoie un tableau RGB (N,N,3) ou un couple (RGB, alpha).
Les textures teintées par le jeu (herbe, feuillage) sont en niveaux de gris légèrement chauds."""
from functools import lru_cache

import numpy as np

import matieres as M
from base import N, hexa, flou, lisse, bruit, grille


@lru_cache(None)
def roche():
    return M.roche(41)


@lru_cache(None)
def ardoise():
    return M.ardoise(201)


@lru_cache(None)
def terre():
    return M.terre(51)


def calibrer(rgb, alpha=None, moyenne=0.58):
    """Ramène une texture teintée à la luminosité moyenne attendue par les couleurs de biome."""
    m = rgb.mean(axis=2)
    sel = m if alpha is None else m[alpha > 0.5]
    return np.clip(rgb * (moyenne / (sel.mean() + 1e-9)), 0, 1)


def sous_transparent(rgb, alpha, sombre=0.22):
    """Couleur sous les trous (graphismes « rapides » qui ignorent la transparence)."""
    fond = flou(rgb.mean(axis=2), 3)[..., None] * 0 + sombre
    return np.where(alpha[..., None] > 0.5, rgb, fond * np.ones(3))


def herbe_dessus():
    """Herbe en petites touffes bombées : relief lisible sans motif qui se répète."""
    from base import ombrage
    d = M.domes(71, 30, (7, 11))
    s = ombrage(4.0 * d, 1.0, (3.0, 0.08), 0.0) * (0.55 + 0.45 * (0.55 + 0.6 * d))
    return calibrer(M.herbe_dessus(61) * s[..., None], moyenne=0.60)


def herbe_cote_parts():
    t, g, mk = M.herbe_cote(71, terre())
    g = calibrer(g, mk, 0.60)
    return t, g, mk


def herbe_cote():
    t, g, mk = herbe_cote_parts()
    vert = g * hexa("#8fae5a") * 1.0
    return t * (1 - mk[..., None]) + vert * mk[..., None]


def herbe_cote_surcouche():
    t, g, mk = herbe_cote_parts()
    return g, mk


def herbe_neige():
    t = terre()
    xx, yy = grille()
    prof = 18 + 5 * M.bande(81, 2, 12)[0] + 3 * np.sin(xx[0] * 0.3)
    m = lisse(prof[None, :] + 1.5, prof[None, :] - 1.5, yy)
    n = M.neige(262)
    ombre = 1 - 0.4 * lisse(0, 3, yy - prof[None, :]) * (1 - lisse(3, 10, yy - prof[None, :]))
    return n * m[..., None] + t * ombre[..., None] * (1 - m[..., None])


def chemin_cote():
    t = terre()
    xx, yy = grille()
    haut = lisse(14, 10, yy)
    c = M.chemin(81)
    return c * haut[..., None] + t * (1 - haut[..., None])


def feuilles(graine, moyenne=0.55, **reglages):
    """Feuillage en touffes bombées (voir matieres.feuillage_touffes)."""
    c, a = M.feuillage_touffes(graine, **reglages)
    c = calibrer(c, a, moyenne)
    return sous_transparent(c, a), a


def aiguilles():
    c, a = M.aiguilles_touffes(341)
    return sous_transparent(calibrer(c, a, 0.55), a), a


def touffe(graine, nb, hauteur, haut=False):
    c, a = M.touffe(graine, nb, hauteur, haut)
    return calibrer(c, a, 0.62), a


def dalle_cote():
    a = M.pierre_lisse(241)
    xx, yy = grille()
    joint = lisse(2.5, 0, np.abs(yy - N / 2 + 0.5))
    return a * (1 - 0.35 * joint[..., None])


def porte(haut):
    p = M.porte(161)
    if not haut:
        return p
    xx, yy = grille()
    fen = (xx > 30) & (xx < 98) & (yy > 30) & (yy < 86)
    barre = fen & ((np.abs((xx - 30) % 17 - 8.5) < 1.6) | (np.abs((yy - 30) % 28 - 14) < 1.6))
    alpha = np.where(fen & ~barre, 0.0, 1.0)
    fer = np.broadcast_to(hexa("#3b3a38"), (N, N, 3))
    rgb = np.where(barre[..., None], fer, p)
    cadre = flou((fen).astype(float), 1.2) * (~fen)
    rgb = rgb * (1 - 0.35 * cadre[..., None])
    return rgb, alpha


def gres(graine=421, teinte="#d4bf92", dessus=False):
    xx, yy = grille()
    c = np.broadcast_to(hexa(teinte), (N, N, 3)).copy()
    couches = M.bande(graine, 4, 16, aniso=(10.0, 1.0))
    c = M.valeur(c, couches, 0.06 if not dessus else 0.0)
    c = M.valeur(c, bruit(graine + 1, 0.4), 0.05)
    h = (0.8 * couches if not dessus else 0) + 0.6 * bruit(graine + 2, 2.2) + 0.2 * bruit(graine + 3, 1.0)
    return M.finir(c, h, contraste=0.8, ao=(3, 0.06), cavite=0.1)


def poli(base_fn, *args):
    """Version polie : surface adoucie, liseré biseauté."""
    c = base_fn(*args)
    xx, yy = grille()
    bord = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy))
    lisse_c = flou(c, (1.2, 1.2, 0))
    h = 2 * lisse(0, 5, bord)
    s = M.ombrage(h, 0.9, (2, 0.1), 0.1)
    return np.clip(lisse_c * s[..., None] * 1.04, 0, 1)


def catalogue():
    c = {}
    # pierres
    c["stone"] = roche
    c["cobblestone"] = lambda: M.paves_ronds(31)
    c["mossy_cobblestone"] = lambda: M.paves_ronds(31, moussu=0.55)
    c["stone_bricks"] = lambda: M.pierre_taillee(21)
    c["mossy_stone_bricks"] = lambda: M.pierre_taillee(21, moussu=0.55)
    c["cracked_stone_bricks"] = lambda: M.pierre_taillee(21, fissures=1.3)
    c["chiseled_stone_bricks"] = lambda: M.pierre_sculptee(251)
    c["smooth_stone"] = lambda: M.pierre_lisse(241)
    c["smooth_stone_slab_side"] = dalle_cote
    c["deepslate"] = ardoise
    c["deepslate_top"] = lambda: M.ardoise(201, dessus=True)
    c["cobbled_deepslate"] = lambda: M.paves_ronds(32, tons=["#4a4a50", "#55555b", "#3f3f45", "#5d5d62", "#47474c"])
    ARDOISE = ["#4c4c54", "#43434a", "#56565e", "#3b3b42", "#505058"]
    c["deepslate_bricks"] = lambda: M.pierre_taillee(26, tons=ARDOISE)
    c["cracked_deepslate_bricks"] = lambda: M.pierre_taillee(26, tons=ARDOISE, fissures=1.3)
    c["deepslate_tiles"] = lambda: M.pierre_taillee(27, tons=["#3e3e45", "#47474e", "#36363c", "#4b4b52"])
    c["polished_deepslate"] = lambda: poli(M.roche_grenue, 404, "#4a4a51", ["#3a3a40", "#5a5a61"], 0.3, 0.6)
    c["chiseled_deepslate"] = lambda: np.clip(M.pierre_sculptee(252) * np.array([0.52, 0.52, 0.58]), 0, 1)
    c["granite"] = lambda: M.roche_grenue(401, "#a77560", ["#c99582", "#4a3530", "#d8c2b6", "#8a5a4a"], 0.45, 0.8)
    c["diorite"] = lambda: M.roche_grenue(402, "#d6d3cd", ["#4c4a48", "#efede9", "#9a9792"], 0.3, 0.8)
    c["andesite"] = lambda: M.roche_grenue(403, "#87857f", ["#6d6b66", "#a3a19b", "#5e5c58"], 0.3, 0.6, 0.7)
    c["polished_granite"] = lambda: poli(M.roche_grenue, 401, "#a77560", ["#c99582", "#4a3530", "#d8c2b6"], 0.45, 0.8)
    c["polished_diorite"] = lambda: poli(M.roche_grenue, 402, "#d6d3cd", ["#4c4a48", "#efede9"], 0.3, 0.8)
    c["polished_andesite"] = lambda: poli(M.roche_grenue, 403, "#87857f", ["#6d6b66", "#a3a19b"], 0.3, 0.6)
    c["gravel"] = lambda: M.gravier(211)
    c["sand"] = lambda: M.sable(221)
    c["red_sand"] = lambda: M.sable(222, "#b8693a")
    c["sandstone"] = lambda: gres(421)
    c["sandstone_top"] = lambda: gres(422, dessus=True)
    c["sandstone_bottom"] = lambda: gres(423, dessus=True)
    c["bricks"] = lambda: M.briques(231)
    c["snow"] = lambda: M.neige(261)
    c["packed_ice"] = lambda: M.glace_tassee(271)
    c["basalt_side"] = lambda: M.basalte(281)
    c["basalt_top"] = lambda: M.basalte(282, dessus=True)
    # sols
    c["dirt"] = terre
    c["coarse_dirt"] = lambda: M.terre(52, "#64492f", 90)
    c["farmland"] = lambda: M.terre_labouree(291)
    c["farmland_moist"] = lambda: M.terre_labouree(291, humide=True)
    c["dirt_path_top"] = lambda: M.chemin(81)
    c["dirt_path_side"] = chemin_cote
    c["grass_block_top"] = herbe_dessus
    c["grass_block_side"] = herbe_cote
    c["grass_block_side_overlay"] = herbe_cote_surcouche
    c["grass_block_snow"] = herbe_neige
    c["short_grass"] = lambda: touffe(351, 110, (40, 118))
    c["tall_grass_bottom"] = lambda: touffe(352, 130, (110, 128))
    c["tall_grass_top"] = lambda: touffe(353, 100, (30, 120), haut=True)
    # minerais
    for nom, style in (("coal", "charbon"), ("iron", "fer"), ("copper", "cuivre"), ("gold", "or"),
                       ("redstone", "redstone"), ("lapis", "lapis"), ("diamond", "diamant"), ("emerald", "emeraude")):
        g = 300 + len(nom) * 7
        c[f"{nom}_ore"] = (lambda s=style, g=g: M.minerai(s, roche(), g))
        c[f"deepslate_{nom}_ore"] = (lambda s=style, g=g: M.minerai(s, ardoise(), g + 1))
    # bois
    for ess, planche in (("oak", "chene"), ("spruce", "sapin"), ("dark_oak", "chene_sombre"),
                         ("jungle", "jungle"), ("acacia", "acacia")):
        c[f"{ess}_log"] = (lambda e=ess: M.ecorce_essence(e))
        c[f"{ess}_log_top"] = (lambda e=ess: M.cernes_essence(e, M.ecorce_essence(e)))
        c[f"{ess}_planks"] = (lambda p=planche, e=ess: M.planches(91 + len(e), p))
        c[f"stripped_{ess}_log"] = (lambda e=ess: M.bois_ecorce(e))
        c[f"stripped_{ess}_log_top"] = (lambda e=ess: M.cernes_essence(e, None, ecorce_bord=False))
    c["birch_log"] = lambda: M.ecorce_bouleau(311)
    c["birch_log_top"] = lambda: M.cernes(321, M.ecorce_bouleau(311), ("#d2b98a", "#e0caa0"))
    c["birch_planks"] = lambda: M.planches(97, "bouleau")
    c["oak_leaves"] = lambda: feuilles(121, touffes=14, rayon=(17, 26), nb=1500, trous=0.12)
    c["birch_leaves"] = lambda: feuilles(131, 0.6, touffes=20, rayon=(12, 18), taille=(2.5, 4.5), nb=2300,
                                         trous=0.16)
    c["dark_oak_leaves"] = lambda: feuilles(141, 0.5, touffes=11, rayon=(20, 30), taille=(4.0, 7.5), nb=1400,
                                            trous=0.08)
    c["jungle_leaves"] = lambda: feuilles(151, touffes=10, rayon=(20, 30), taille=(6.0, 11.0), nb=520, trous=0.12)
    c["acacia_leaves"] = lambda: feuilles(161, touffes=18, rayon=(11, 17), taille=(2.5, 4.5), nb=2100, trous=0.2)
    c["spruce_leaves"] = aiguilles
    c["oak_door_bottom"] = lambda: porte(False)
    c["oak_door_top"] = lambda: porte(True)
    import ateliers
    c.update(ateliers.catalogue())
    return c
