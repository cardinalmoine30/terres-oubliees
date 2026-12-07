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


def capuche(ident):
    """Capuche de tissu : ouverture sombre pour le visage, pan qui tombe sur les épaules."""
    ic = O.Icone_()
    c = O.METAUX[f"tissu_{ident}"]
    t = O.METAUX[f"trim_{ident}"]
    drape = ic.poly([(0.18, 0.62), (0.82, 0.62), (0.90, 0.88), (0.10, 0.88)])
    ic.piece(drape, c, O.M_CUIR, profil="bombe", grain=O.grain_long(ic, (0.5, 0.6), (0, 1), 0.8, 40, 3))
    tete = ic.ellipse(0.5, 0.42, 0.30, 0.30) | ic.poly([(0.20, 0.44), (0.80, 0.44), (0.78, 0.70), (0.22, 0.70)])
    pointe = ic.poly([(0.42, 0.16), (0.50, 0.06), (0.60, 0.15)])
    ic.piece(tete | pointe, c, O.M_CUIR, profil="bombe")
    visage = ic.ellipse(0.5, 0.50, 0.17, 0.19)
    ic.piece(visage, O.PIERRE_NOIRE, O.M_MAT, profil="plat", rayon=0.01, contact=False)
    bord = ic.ellipse(0.5, 0.50, 0.195, 0.215) & ~ic.ellipse(0.5, 0.50, 0.17, 0.19)
    ic.piece(bord, t, O.M_OR, profil="bombe", contact=False)
    s = SETS[ident]
    if s.get("lueur"):
        for x in (0.44, 0.56):
            oeil = ic.ellipse(x, 0.50, 0.022, 0.014)
            ic.piece(oeil, ["#000000", "#ffffff"], O.M_MAT, profil="plat", contact=False, liseré=False)
            ic.lueur(oeil, s["lueur"], 0.03, 1.2)
    return ic.pixel()


def _avec_lueur(fn, ident, *args):
    im = fn(*args)
    return im


def catalogue():
    c = {}
    for m in ("mithril", "adamantite"):
        c[f"lingot_{m}"] = (O.lingot, m)
        c[f"{m}_brut"] = (O.brut, m)
    for ident, s in SETS.items():
        mat = f"tissu_{ident}" if ident in ("sorcier",) else f"set_{ident}"
        trim = f"trim_{ident}"
        c[f"casque_{ident}"] = (capuche, ident) if s.get("capuche") else (O.casque, mat, trim)
        c[f"plastron_{ident}"] = (O.plastron, mat, trim)
        c[f"jambieres_{ident}"] = (O.jambieres, mat, trim)
        c[f"bottes_{ident}"] = (O.bottes, mat, trim)
    return c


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
