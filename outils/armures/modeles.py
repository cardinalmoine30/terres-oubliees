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


# ---------------------------------------------------------------------------------------------- vocabulaire

class Plan:
    """Construit les cubes d'un set. Les pièces des bras et des jambes sont dessinées côté droit,
    puis recopiées en miroir (sauf avec gauche=True / seul_droit=True pour les sets asymétriques)."""

    def __init__(self, s):
        self.s = s
        self.C = []
        self.droits = []

    def ajouter(self, os_, o, t, m, g=0.0, **deco):
        c = Cube(os_, o, t, m, g, deco)
        if os_ in ("brasDroit", "jambeDroite", "botteDroite") and not deco.get("seul"):
            self.droits.append(c)
        else:
            self.C.append(c)
        return c

    def finir(self):
        noms = {"brasDroit": "brasGauche", "jambeDroite": "jambeGauche", "botteDroite": "botteGauche"}
        return self.C + self.droits + [c.miroir(noms[c.os]) for c in self.droits]

    # -- tête
    def heaume(self, m="metal", visage="croix", g=1.0):
        self.ajouter("casque", (-4, 24, -4), (8, 8, 8), m, g, partie="heaume", visage=visage)

    def bandeau(self, m="accent", y=24.5):
        self.ajouter("casque", (-4.5, y, -4.5), (9, 1.0, 9), m, 0.25)

    def capuche(self, m="tissu", visage="ouvert"):
        self.ajouter("casque", (-4, 24, -4), (8, 8, 8), m, 1.5, partie="capuche", visage=visage)
        self.ajouter("casque", (-4.2, 21.0, 1.8), (8.4, 3.5, 3.0), m, 0.3, partie="drape")

    def panache(self, m="plume", haut=True):
        self.ajouter("casque", (-0.9, 33.0, -3.6), (1.8, 1.2, 7.2), "accent")
        self.ajouter("casque", (-0.75, 34.0, -3.0), (1.5, 2.6, 4.0), m, partie="plume")
        self.ajouter("casque", (-0.75, 34.6, 0.6), (1.5, 2.8 if haut else 1.8, 3.0), m, partie="plume")
        self.ajouter("casque", (-0.6, 33.4, 3.2), (1.2, 2.4, 2.6), m, partie="plume")

    def cornes(self, m="corne", grandes=False):
        k = 1.4 if grandes else 1.0
        for sens in (-1, 1):
            xa = -5.0 - 2.2 * k if sens < 0 else 5.0
            self.ajouter("casque", (xa, 28.5, -1.0), (2.2 * k, 2.0, 2.0), m)
            xb = xa - 0.6 * k if sens < 0 else xa + 1.6 * k
            self.ajouter("casque", (xb, 30.5, -0.8), (1.6, 2.8 * k, 1.6), m)
            xc = xb - 0.2 if sens < 0 else xb + 0.4
            self.ajouter("casque", (xc, 30.5 + 2.8 * k, -0.6), (1.2, 2.0 * k, 1.2), m)

    def bois_de_cerf(self, m="ecorce"):
        for sens in (-1, 1):
            x0 = -3.5 if sens < 0 else 2.5
            self.ajouter("casque", (x0, 33.5, -0.5), (1, 3, 1), m)
            xb = x0 - 2 if sens < 0 else x0 + 1
            self.ajouter("casque", (xb, 35.5, -0.5), (2, 1, 1), m)
            self.ajouter("casque", (xb - (0 if sens > 0 else 0) + (0 if sens < 0 else 1), 36.5, -0.5), (1, 2.5, 1), m)
            self.ajouter("casque", (x0, 36.5, -0.5), (1, 3.5, 1), m)
            self.ajouter("casque", (x0 + (-1 if sens < 0 else 1), 39.0, -0.5), (1, 1.5, 1), m)

    def couronne(self, m="accent"):
        self.ajouter("casque", (-5.2, 33.0, -5.2), (10.4, 1.4, 10.4), m)
        for x, z in ((-4.6, -4.6), (-0.6, -4.9), (3.4, -4.6), (-4.9, -0.6), (3.7, -0.6), (-4.6, 3.4), (3.4, 3.4)):
            self.ajouter("casque", (x, 34.4, z), (1.2, 2.2, 1.2), m)
        self.ajouter("casque", (-0.5, 34.4, -5.4), (1.0, 1.0, 0.6), "lueur")

    def aureole(self):
        for (o, t) in (((-4, 36.2, -4.8), (8, 0.6, 1)), ((-4, 36.2, 3.8), (8, 0.6, 1)),
                       ((-4.8, 36.2, -4), (1, 0.6, 8)), ((3.8, 36.2, -4), (1, 0.6, 8))):
            self.ajouter("casque", o, t, "lueur")

    def ailes_casque(self, m="accent"):
        for sens in (-1, 1):
            x = -6.2 if sens < 0 else 5.2
            self.ajouter("casque", (x, 28.0, -1.0), (1.0, 3.0, 4.0), m)
            self.ajouter("casque", (x + (-0.4 if sens < 0 else 0.4), 31.0, 0.0), (1.0, 3.0, 4.0), m)
            self.ajouter("casque", (x + (-0.8 if sens < 0 else 0.8), 34.0, 1.0), (1.0, 2.0, 3.0), m)

    def turban(self, m="tissu"):
        self.ajouter("casque", (-4, 24, -4), (8, 8, 8), m, 1.4, partie="turban", visage="voile")
        self.ajouter("casque", (-4.6, 30.5, -4.6), (9.2, 2.6, 9.2), m, 0.6, partie="enroule")
        self.ajouter("casque", (-1.5, 30.0, -5.6), (3.0, 3.0, 0.8), "accent")

    def eclair(self, m="lueur"):
        for (y, x) in ((33.0, 0.0), (34.5, -1.0), (36.0, 0.0), (37.5, -1.0)):
            self.ajouter("casque", (x - 0.5, y, -1.0), (2.0, 1.6, 2.0), m)

    def aileron(self, m="accent"):
        self.ajouter("casque", (-0.5, 33.0, -3.0), (1.0, 2.5, 6.0), m)
        self.ajouter("casque", (-0.5, 35.5, 0.0), (1.0, 1.8, 3.5), m)

    def oreilles(self, m="corne"):
        for sens in (-1, 1):
            x = -7.5 if sens < 0 else 5.0
            self.ajouter("casque", (x, 29.0, -0.5), (2.5, 4.0, 1.0), m)
            self.ajouter("casque", (x + (-1.0 if sens < 0 else 1.0), 32.0, -0.5), (2.5, 3.5, 1.0), "lueur" if self.s.get("lueur") else m)

    def chapeau(self, m="tissu"):
        self.ajouter("casque", (-6.5, 33.2, -6.5), (13, 0.8, 13), m, partie="bord")
        self.ajouter("casque", (-3.6, 34.0, -3.6), (7.2, 3.0, 7.2), m)
        self.ajouter("casque", (-3.7, 34.0, -3.7), (7.4, 0.9, 7.4), "accent")
        self.ajouter("casque", (-2.5, 37.0, -2.0), (5.0, 2.6, 5.0), m)
        self.ajouter("casque", (-1.5, 39.6, -0.4), (3.0, 2.4, 3.0), m)
        self.ajouter("casque", (-0.8, 42.0, 1.2), (1.6, 1.8, 1.6), m)

    def champignons(self):
        for (x, z, r) in ((-3.5, -1.5, 3.0), (1.5, 1.0, 2.2)):
            self.ajouter("casque", (x + r / 2 - 0.4, 33.0, z + r / 2 - 0.4), (0.8, 1.2, 0.8), "os")
            self.ajouter("casque", (x, 34.2, z), (r, 1.0, r), "champignon")

    # -- corps
    def torse(self, m="metal", g=1.05, partie="torse"):
        self.ajouter("corps", (-4, 12, -2), (8, 12, 4), m, g, partie=partie)

    def poitrine(self, m="metal"):
        self.ajouter("corps", (-3.5, 17.0, -3.5), (7.0, 6.0, 0.6), m, partie="poitrine")

    def ceinture(self, sacoche=True, fioles=False):
        self.ajouter("corps", (-4.2, 12.2, -2.2), (8.4, 1.2, 4.4), "cuir", 0.9, partie="ceinture")
        if sacoche:
            self.ajouter("corps", (-5.3, 10.6, -1.2), (1.6, 2.4, 2.4), "cuir", partie="sacoche")
        if fioles:
            for i, x in enumerate((-2.8, 0.2, 2.6)):
                self.ajouter("corps", (x, 10.8, -3.6), (1.0, 1.8, 1.0), "fiole" if i != 1 else "lueur")

    def gorgerin(self, m="accent"):
        self.ajouter("corps", (-4.4, 23.0, -2.4), (8.8, 1.2, 4.8), m, 0.6)

    def col_fourrure(self, gros=False):
        if gros:
            self.ajouter("corps", (-6.0, 21.5, -3.8), (12, 4.0, 7.6), "fourrure", 0.3, partie="col")
        else:
            self.ajouter("corps", (-5.0, 22.2, -3.0), (10, 2.6, 6), "fourrure", 0.5, partie="col")

    def cape(self, m="cape", longue=True, fourrure=False):
        bas = 2.0 if longue else 8.0
        self.ajouter("corps", (-4.6, bas, 3.3), (9.2, 24.0 - bas, 0.6), m, partie="cape")
        if fourrure:
            self.ajouter("corps", (-5.2, 21.0, 2.6), (10.4, 3.4, 1.6), "fourrure", 0.2)

    def tabard(self, m="tissu"):
        self.ajouter("corps", (-2.6, 5.0, -3.6), (5.2, 17.0, 0.5), m, partie="tabard")

    def sac_a_dos(self):
        self.ajouter("corps", (-3.5, 13.0, 3.1), (7.0, 9.0, 3.5), "cuir", partie="sac")
        self.ajouter("corps", (-3.8, 21.5, 3.0), (7.6, 2.4, 3.2), "tissu", partie="rouleau")
        self.ajouter("corps", (-2.0, 15.0, 6.4), (4.0, 4.0, 0.8), "cuir", partie="poche")

    def carapace(self, m="ecailles"):
        self.ajouter("corps", (-4.4, 12.5, 3.0), (8.8, 11.0, 1.6), m, partie="carapace")

    def pointes_dos(self, m="corne", n=3):
        for i in range(n):
            self.ajouter("corps", (-0.7, 15.5 + i * 3.0, 3.0), (1.4, 1.4, 2.2 - 0.4 * i), m)

    def manteau_rocheux(self):
        for (o, t) in (((-5.4, 18.0, -3.6), (4.0, 5.5, 2.0)), ((1.6, 19.0, -3.5), (3.6, 4.5, 1.8)),
                       ((-2.0, 13.5, -3.4), (4.4, 3.6, 1.4)), ((-4.8, 14.0, 2.6), (9.6, 9.0, 1.8))):
            self.ajouter("corps", o, t, "roche")

    # -- bras
    def bras(self, m="metal", g=1.0):
        self.ajouter("brasDroit", (-8, 12, -2), (4, 12, 4), m, g, partie="bras")

    def brassard(self, m="accent"):
        self.ajouter("brasDroit", (-8.5, 12.5, -2.5), (5, 3, 5), m, 0.35)

    def manche_large(self, m="tissu"):
        self.ajouter("brasDroit", (-9.0, 10.0, -3.0), (6.0, 5.0, 6.0), m, 0.2, partie="manche")

    def epauliere(self, forme="rondes", m="metal"):
        if forme == "aucune":
            return
        if forme == "fourrure":
            self.ajouter("brasDroit", (-9.8, 20.0, -3.3), (6.2, 4.2, 6.6), "fourrure", 0.2)
            return
        if forme in ("feuilles", "mousse"):
            self.ajouter("brasDroit", (-9.6, 20.4, -3.2), (5.8, 3.8, 6.4), "feuillage", 0.2)
            self.ajouter("brasDroit", (-10.2, 19.0, -2.0), (1.6, 2.2, 4.0), "feuillage", 0.0)
            return
        if forme == "massives":
            self.ajouter("brasDroit", (-11.0, 19.5, -4.0), (7.5, 5.5, 8.0), m, 0.0, partie="epauliere")
            self.ajouter("brasDroit", (-11.4, 18.8, -4.4), (8.3, 1.0, 8.8), "accent")
            self.ajouter("brasDroit", (-10.0, 25.0, -1.0), (2.0, 3.5, 2.0), "corne")
            return
        if forme == "rochers":
            self.ajouter("brasDroit", (-10.5, 20.0, -3.5), (6.5, 5.0, 7.0), "roche", 0.0)
            self.ajouter("brasDroit", (-9.5, 25.0, -2.0), (3.5, 2.0, 3.0), "roche", 0.0)
            return
        if forme == "cristaux":
            self.ajouter("brasDroit", (-9.6, 20.5, -3.2), (5.8, 3.6, 6.4), m, 0.2, partie="epauliere")
            for (x, z, h) in ((-9.2, -2.0, 3.5), (-8.0, 0.5, 4.5), (-6.5, -1.5, 2.8)):
                self.ajouter("brasDroit", (x, 24.2, z), (1.4, h, 1.4), "cristal")
            return
        if forme == "champignons":
            self.ajouter("brasDroit", (-9.6, 20.4, -3.2), (5.8, 3.8, 6.4), "mousse", 0.2)
            self.ajouter("brasDroit", (-9.0, 24.2, -2.0), (3.6, 1.0, 3.6), "champignon")
            return
        if forme == "etagees":
            for i in range(3):
                self.ajouter("brasDroit", (-9.8 + i * 0.3, 21.6 - i * 1.6, -3.4 + i * 0.2), (6.0 - i * 0.4, 2.2, 6.8 - i * 0.4), m,
                             0.1, partie="epauliere")
            self.ajouter("brasDroit", (-10.1, 23.6, -3.7), (6.6, 0.7, 7.4), "accent")
            return
        self.ajouter("brasDroit", (-9.6, 20.5, -3.2), (5.8, 3.6, 6.4), m, 0.2, partie="epauliere")
        self.ajouter("brasDroit", (-9.9, 20.3, -3.5), (6.4, 0.8, 7.0), "accent", 0.1)
        if forme == "pointues":
            self.ajouter("brasDroit", (-9.0, 24.2, -0.8), (1.6, 2.6, 1.6), "corne" if self.s.get("cornes") else "metal")
        if forme == "ailes":
            self.ajouter("brasDroit", (-10.6, 21.5, -1.0), (1.0, 5.0, 4.0), "accent")
            self.ajouter("brasDroit", (-11.2, 24.0, 0.0), (1.0, 4.0, 3.5), "accent")
        if forme == "coquilles":
            self.ajouter("brasDroit", (-9.4, 24.0, -2.6), (5.0, 1.6, 5.2), "coquille")

    # -- jambes
    def jambe(self, m="metal", g=0.6):
        self.ajouter("jambeDroite", (-3.9, 4, -2), (4, 8, 4), m, g, partie="jambe")

    def genou(self, m="accent"):
        self.ajouter("jambeDroite", (-3.5, 5.2, -3.0), (3.2, 2.6, 0.8), m, 0.1)

    def tassettes(self, m="metal"):
        self.ajouter("jambeDroite", (-4.3, 8.0, -2.6), (4.8, 4.2, 5.2), m, 0.15, partie="tassette")

    def robe(self, m="tissu"):
        self.ajouter("jambeDroite", (-4.2, 1.0, -2.5), (4.6, 11.0, 5.0), m, 0.2, partie="robe")

    def bandes(self, m="tissu"):
        for y in (5.0, 8.5):
            self.ajouter("jambeDroite", (-4.1, y, -2.2), (4.4, 1.4, 4.4), m, 0.7)

    # -- pieds
    def botte(self, m="metal", g=1.0):
        self.ajouter("botteDroite", (-3.9, 0, -2), (4, 5, 4), m, g, partie="botte")
        self.ajouter("botteDroite", (-3.6, 0, -3.9), (3.4, 1.8, 1.2), m, 0.2)

    def revers(self, m="accent"):
        if m == "fourrure":
            self.ajouter("botteDroite", (-4.5, 4.6, -2.6), (5.2, 1.8, 5.2), "fourrure", 0.4)
        else:
            self.ajouter("botteDroite", (-4.3, 4.6, -2.4), (4.8, 1.0, 4.8), m, 0.3)

    def eperon(self, m="corne"):
        self.ajouter("botteDroite", (-2.4, 0.5, 2.6), (1.0, 1.0, 2.0), m)


# ---------------------------------------------------------------------------------------------- les 17 sets

def _mithril(P):
    P.heaume(visage="bassinet"); P.bandeau(); P.panache()
    P.ajouter("casque", (-1.0, 25.5, -6.6), (2.0, 4.5, 1.6), "metal")  # visière en pointe
    P.torse(); P.poitrine(); P.gorgerin(); P.ceinture(sacoche=False); P.cape("cape", longue=False)
    P.bras(); P.brassard(); P.epauliere("etagees")
    P.jambe(); P.genou(); P.tassettes()
    P.botte(); P.revers()


def _adamantite(P):
    P.heaume(visage="y", g=1.3); P.cornes(grandes=True)
    P.ajouter("casque", (-4.6, 23.0, -5.6), (9.2, 3.0, 1.2), "metal")  # mentonnière
    P.torse(g=1.3); P.poitrine(); P.gorgerin("metal"); P.ceinture(); P.pointes_dos()
    P.bras(g=1.25); P.brassard(); P.epauliere("massives")
    P.ajouter("brasDroit", (-8.6, 12.0, -3.4), (1.2, 1.2, 1.2), "corne")
    P.jambe(g=0.8); P.genou(); P.tassettes()
    P.botte(g=1.2); P.revers("metal"); P.eperon()


def _glaciaire(P):
    P.heaume(visage="nasal"); P.ajouter("casque", (-5.2, 23.0, -5.2), (10.4, 1.8, 10.4), "fourrure", 0.2)
    for x in (-3.5, -0.5, 2.5):
        P.ajouter("casque", (x, 33.0, -2.0), (1.2, 2.0 + (x == -0.5) * 1.5, 1.2), "cristal")
    P.torse("ecailles"); P.col_fourrure(gros=True); P.cape("fourrure_cape", fourrure=True); P.ceinture()
    P.bras("cuir"); P.brassard("metal"); P.epauliere("cristaux")
    P.jambe("cuir"); P.bandes("cuir"); P.genou("metal")
    P.botte("cuir"); P.revers("fourrure")


def _volcanique(P):
    P.heaume("roche", visage="fentes", g=1.2); P.cornes("roche")
    P.torse("roche", g=1.2); P.manteau_rocheux(); P.pointes_dos("roche", 4)
    P.bras("roche", g=1.1); P.epauliere("rochers")
    P.jambe("roche", g=0.8); P.ajouter("jambeDroite", (-4.2, 6.0, -3.0), (4.4, 3.0, 1.4), "roche")
    P.botte("roche", g=1.15)


def _forestiere(P):
    P.capuche("feuillage_tissu", visage="ouvert"); P.bois_de_cerf()
    P.torse("ecorce"); P.cape("feuillage_tissu", longue=True); P.ceinture()
    P.ajouter("corps", (-4.6, 19.0, -3.3), (9.2, 3.5, 0.8), "feuillage")
    P.bras("ecorce"); P.brassard("cuir"); P.epauliere("feuilles")
    P.jambe("ecorce"); P.bandes("cuir")
    P.botte("cuir"); P.revers("feuillage")


def _marecageuse(P):
    P.heaume("os", visage="crane", g=1.1); P.champignons()
    P.ajouter("casque", (-5.0, 26.0, -5.2), (10.0, 1.0, 10.4), "mousse", partie="pendant")
    P.torse("cuir"); P.carapace("carapace"); P.ceinture(fioles=True)
    P.ajouter("corps", (-4.8, 16.0, -3.4), (9.6, 1.0, 1.0), "mousse", partie="pendant")
    P.bras("cuir"); P.brassard("os"); P.epauliere("champignons")
    P.jambe("cuir"); P.bandes("mousse")
    P.botte("cuir"); P.revers("mousse")


def _desertique(P):
    P.turban()
    P.torse("tissu"); P.poitrine("accent"); P.ceinture()
    P.ajouter("corps", (-4.6, 14.5, -3.2), (9.2, 2.5, 6.4), "tissu2", 0.2)  # écharpe nouée
    P.cape("tissu", longue=True)
    P.bras("tissu"); P.brassard("cuir"); P.manche_large("tissu")
    P.epauliere("rondes", "accent")
    P.jambe("tissu"); P.bandes("tissu2")
    P.botte("cuir"); P.revers("tissu2")


def _cotiere(P):
    P.heaume(visage="grille"); P.aileron("coquille")
    P.torse("ecailles"); P.poitrine("coquille"); P.ceinture(); P.cape("cape", longue=False)
    P.bras("ecailles"); P.brassard(); P.epauliere("coquilles")
    P.jambe("ecailles"); P.genou("coquille")
    P.botte(); P.revers("coquille")


def _corrompue(P):
    P.heaume(visage="yeux", g=1.1)
    P.ajouter("casque", (-6.0, 28.0, -1.0), (2.0, 1.6, 1.6), "corne")
    P.ajouter("casque", (-7.0, 29.4, -0.8), (1.4, 3.4, 1.2), "corne")
    P.ajouter("casque", (4.2, 30.0, -2.0), (1.2, 2.4, 1.2), "corne")
    P.torse("chitine"); P.pointes_dos("corne", 3); P.ceinture(sacoche=False)
    P.ajouter("corps", (-4.6, 2.0, 3.2), (9.2, 22.0, 0.5), "cape_dechiree", partie="cape")
    P.bras("chitine")
    # épaulière droite énorme et hérissée, gauche petite (asymétrie)
    P.ajouter("brasDroit", (-11.0, 19.5, -4.0), (7.0, 5.5, 8.0), "chitine", seul=True)
    for (x, z, h) in ((-10.6, -2.6, 4.5), (-8.6, 0.8, 3.0), (-10.0, 1.6, 2.2)):
        P.ajouter("brasDroit", (x, 25.0, z), (1.4, h, 1.4), "corne", seul=True)
    P.ajouter("brasGauche", (3.6, 21.0, -3.0), (5.0, 2.8, 6.0), "chitine", seul=True)
    P.jambe("chitine"); P.genou("corne")
    P.botte("chitine"); P.eperon()


def _runique(P):
    P.capuche("tissu", visage="masque")
    P.torse(); P.poitrine(); P.ceinture(sacoche=False)
    for (x, y) in ((-6.8, 26.0), (6.0, 27.5), (-1.0, 37.0)):  # pierres runiques en orbite
        P.ajouter("casque", (x, y, -0.6), (1.2, 1.6, 1.2), "lueur")
    P.cape("cape", longue=True)
    P.bras(); P.brassard(); P.epauliere("rondes")
    P.jambe(); P.tassettes(); P.genou()
    P.botte(); P.revers()


def _sacree(P):
    P.heaume(visage="croix"); P.bandeau(); P.ailes_casque(); P.aureole()
    P.torse(); P.poitrine(); P.gorgerin(); P.tabard(); P.ceinture(sacoche=False); P.cape("cape", longue=True)
    P.bras(); P.brassard(); P.epauliere("ailes")
    P.jambe(); P.genou(); P.tassettes()
    P.botte(); P.revers()


def _ancienne(P):
    P.heaume(visage="masque", g=1.1); P.oreilles()
    P.torse("ardoise"); P.poitrine("cotes"); P.ceinture(sacoche=False)
    P.bras("ardoise"); P.brassard("corne"); P.epauliere("pointues", "ardoise")
    P.jambe("ardoise"); P.genou("corne")
    P.botte("ardoise"); P.revers("corne")


def _ultime(P):
    P.heaume(visage="y", g=1.2); P.couronne(); P.cornes()
    P.torse(g=1.2); P.poitrine(); P.gorgerin(); P.ceinture(sacoche=False); P.pointes_dos("accent", 3)
    P.cape("cape", longue=True, fourrure=True)
    P.bras(g=1.15); P.brassard(); P.epauliere("massives")
    P.jambe(g=0.8); P.tassettes(); P.genou()
    P.botte(g=1.1); P.revers(); P.eperon("accent")


def _garde_royale(P):
    P.heaume(visage="croix"); P.bandeau(); P.panache()
    P.torse(); P.poitrine(); P.gorgerin(); P.tabard(); P.ceinture(sacoche=False); P.cape("cape", longue=True)
    P.bras(); P.brassard(); P.epauliere("etagees")
    P.jambe(); P.genou()
    P.botte(); P.revers()


def _explorateur(P):
    P.capuche("tissu", visage="ouvert")
    P.torse("cuir"); P.sac_a_dos(); P.ceinture()
    P.ajouter("corps", (-4.4, 12.4, -3.3), (2.0, 11.0, 0.5), "cuir", partie="sangle")
    P.bras("tissu"); P.brassard("cuir")
    P.jambe("tissu"); P.bandes("cuir")
    P.botte("cuir"); P.revers("cuir")


def _sorcier(P):
    P.capuche("tissu", visage="ombre"); P.chapeau()
    P.torse("tissu"); P.ceinture(sacoche=False, fioles=True)
    P.ajouter("corps", (-4.4, 11.0, -2.4), (8.8, 2.0, 4.8), "accent", 0.7)
    P.bras("tissu"); P.manche_large("tissu")
    P.jambe("tissu"); P.robe()
    P.botte("tissu")
    P.ajouter("botteDroite", (-3.4, 0.0, -5.0), (2.6, 1.4, 1.4), "tissu")  # souliers pointus


def _tempete(P):
    P.heaume(visage="fentes"); P.eclair()
    P.ajouter("casque", (-5.2, 23.0, -5.2), (10.4, 1.8, 10.4), "fourrure", 0.2)
    P.torse(); P.poitrine(); P.col_fourrure(); P.ceinture(); P.cape("cape", longue=True)
    P.bras(); P.brassard(); P.epauliere("fourrure")
    P.ajouter("brasDroit", (-9.4, 13.0, -2.6), (1.0, 2.6, 5.2), "lueur")
    P.jambe(); P.genou()
    P.botte(); P.revers("fourrure")


FORMES = {"mithril": _mithril, "adamantite": _adamantite, "glaciaire": _glaciaire, "volcanique": _volcanique,
          "forestiere": _forestiere, "marecageuse": _marecageuse, "desertique": _desertique, "cotiere": _cotiere,
          "corrompue": _corrompue, "runique": _runique, "sacree": _sacree, "ancienne": _ancienne, "ultime": _ultime,
          "garde_royale": _garde_royale, "explorateur": _explorateur, "sorcier": _sorcier, "tempete": _tempete}


def cubes(s, ident=None):
    P = Plan(s)
    FORMES[ident](P)
    return P.finir()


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
    COULEURS = {"cuir": "#5a3a24", "corne": "#d8ccb0", "roche": "#3a302c", "ecorce": "#5a4430", "cristal": "#a9d8f0",
                "os": "#d6cbb2", "mousse": "#4e6a2a", "champignon": "#7a3e34", "coquille": "#e6dccc",
                "carapace": "#4e5a36", "fiole": "#4aa860", "feuillage": "#4e7a2e"}

    def couleur(self, m):
        s = self.s
        if m in ("metal", "chitine", "ardoise", "ecailles"):
            return s["metal"]
        if m == "accent":
            return s.get("accent", s["metal"])
        if m in ("tissu", "feuillage_tissu"):
            return s.get("tissu", s["metal"])
        if m == "tissu2":
            return s.get("tissu2", s.get("accent", s["metal"]))
        if m in ("cape", "cape_dechiree"):
            return s.get("cape") or s.get("tissu") or s["metal"]
        if m in ("fourrure", "fourrure_cape"):
            return s.get("fourrure", "#e8e8e8")
        if m == "plume":
            return s.get("cape") or s.get("tissu") or s.get("accent")
        if m == "lueur" or m == "cotes":
            return s.get("lueur") or s.get("accent")
        if m == "corne" and s.get("lueur"):
            return "#2a2226"
        if m in s:
            return s[m]
        return self.COULEURS.get(m, s["metal"])

    def matiere(self, c, face, W, H):
        s = self.s
        m = c.m
        g = int(self.rng.integers(0, 10000))
        yy, xx = np.mgrid[0:H, 0:W].astype(float)
        bord = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
        a = np.ones((H, W))
        cote = face in ("avant", "arriere", "cote_e", "cote_o")
        base = self.couleur(m)
        r = rampe(base)
        B = lambda beta, k, aniso=(1.0, 1.0): self.bruit(W, H, beta, g + k, aniso=aniso)  # noqa: E731
        haut = 0.10 * (0.5 - yy / max(H, 1))
        if m in ("metal", "accent", "ardoise", "chitine"):
            t = 0.56 + 0.035 * B(2.4, 0) + 0.02 * B(1.0, 1) + haut
            if m in ("metal", "ardoise", "chitine") and cote and H >= 5 * PX:
                pas = (3 if H >= 9 * PX else 2) * PX
                if m == "chitine":
                    pas = int(2.5 * PX)
                loc = (yy % pas) / pas
                t = t + 0.22 * (0.5 - loc) - 0.35 * (loc > 0.9) + 0.12 * (loc < 0.12)
            t = t + 0.22 * np.clip(1 - bord / (1.0 * PX), 0, 1) * np.where(yy < H / 2, 1, -0.6)
            t = t - 0.18 * np.clip(yy / H - 0.7, 0, 1)
            if m == "metal" and cote and W >= 4 * PX and H >= 4 * PX:
                for (x, y) in ((1.2, 1.2), (W / PX - 1.2, 1.2), (1.2, H / PX - 1.2), (W / PX - 1.2, H / PX - 1.2)):
                    d = np.hypot(xx - x * PX, yy - y * PX)
                    t = t + 0.35 * np.clip(1 - d / (0.55 * PX), 0, 1)
            if m == "chitine":
                t = t + 0.18 * np.clip(1 - np.abs(xx - W / 2) / (W * 0.18), 0, 1) * (yy % (2.5 * PX) < PX)
            rgb = self.ton(r, t)
            if m == "metal" and cote and W >= 4 * PX and H >= 4 * PX and s.get("accent"):
                lis = (yy >= H - 0.9 * PX) | ((bord < 0.55 * PX) & (yy < 0.55 * PX))
                rgb = np.where(lis[..., None], self.ton(rampe(s["accent"]), 0.62 + 0.1 * B(1.0, 5)), rgb)
        elif m == "ecailles":
            ligne = (yy // (1.5 * PX)).astype(int)
            xo = (xx + (ligne % 2) * 0.75 * PX) % (1.5 * PX) - 0.75 * PX
            yo = yy % (1.5 * PX)
            arc = np.hypot(xo, yo * 0.9) / (0.85 * PX)
            t = 0.62 - 0.30 * np.clip(arc - 0.55, 0, 1) - 0.18 * (arc > 0.95) + 0.03 * B(1.6, 0) + haut
            rgb = self.ton(r, t)
        elif m == "roche":
            from scipy.spatial import cKDTree  # facettes de lave refroidie
            pts = self.rng.random((max(3, W * H // (PX * PX * 14)), 2)) * [W, H]
            d, i = cKDTree(pts).query(np.dstack([xx, yy]).reshape(-1, 2), k=2)
            d = d.reshape(H, W, 2)
            fente = (d[..., 1] - d[..., 0]) < 0.28 * PX
            t = 0.45 + 0.15 * (self.rng.random(len(pts))[i[:, 0]].reshape(H, W) - 0.5) + 0.05 * B(1.2, 1) + haut
            rgb = self.ton(r, t)
            if s.get("lueur"):
                rgb = self.lueur(rgb, fente.astype(float) * (B(2.4, 2) > 0.3), s["lueur"], 0.6)
            else:
                rgb = np.where(fente[..., None], rgb * 0.5, rgb)
        elif m == "ecorce":
            fibres = B(1.3, 0, aniso=(1.0, 10.0))
            sillon = np.abs(B(2.0, 1, aniso=(1.0, 6.0))) < 0.25
            t = 0.55 + 0.10 * fibres + haut - 0.25 * sillon
            rgb = self.ton(r, t)
            lich = B(1.6, 3) > 1.1
            rgb = np.where(lich[..., None], rgb * 0.6 + hexa("#8a9a6a") * 0.4, rgb)
        elif m == "cristal":
            t = 0.62 + 0.18 * np.clip(1 - bord / (0.8 * PX), 0, 1) + 0.10 * np.sin((xx + yy) / PX * 1.3) + haut
            rgb = self.ton(r, t) + 0.10
        elif m == "os":
            t = 0.62 + 0.05 * B(2.0, 0) + haut - 0.2 * (np.abs(B(2.2, 1)) < 0.03)
            rgb = self.ton(r, t)
        elif m in ("mousse", "feuillage"):
            t = 0.5 + 0.2 * B(1.0, 0) + 0.1 * B(2.0, 1)
            rgb = self.ton(r, t)
            if cote:
                frange = H - (0.6 * PX + 1.6 * PX * (0.5 + 0.5 * self.bruit(W, 1, 0.8, g + 3)[0]))
                if c.deco.get("partie") == "pendant":
                    frange = H * (0.4 + 0.6 * (0.5 + 0.5 * self.bruit(W, 1, 0.6, g + 4)[0]))
                a = (yy < frange[None, :]).astype(float)
        elif m == "champignon":
            t = 0.55 + 0.05 * B(1.6, 0) + 0.25 * (yy < H * 0.3)
            rgb = self.ton(r, t)
            taches = B(1.2, 2) > 1.0
            rgb = np.where(taches[..., None], hexa("#e8dcc4"), rgb)
        elif m == "coquille":
            stries = np.abs(np.sin(xx / (0.7 * PX))) < 0.25
            t = 0.66 - 0.18 * stries + 0.05 * B(1.4, 0) + haut
            rgb = self.ton(r, t) * np.array([1.0, 0.97, 0.98])
        elif m == "carapace":
            from scipy.spatial import cKDTree
            pts = self.rng.random((max(4, W * H // (PX * PX * 9)), 2)) * [W, H]
            d, i = cKDTree(pts).query(np.dstack([xx, yy]).reshape(-1, 2), k=2)
            d = d.reshape(H, W, 2)
            t = 0.58 + 0.15 * np.clip(1 - d[..., 0] / (2 * PX), 0, 1) - 0.3 * ((d[..., 1] - d[..., 0]) < 0.4 * PX)
            rgb = self.ton(r, t)
        elif m == "fiole":
            t = 0.55 + 0.25 * (xx < W * 0.35)
            rgb = self.ton(r, t)
            rgb = np.where((yy < H * 0.25)[..., None], hexa("#8a6a4a"), rgb)
        elif m in ("lueur", "cotes"):
            coeur = np.clip(1 - bord / (0.8 * PX), 0, 1)
            rgb = np.clip(hexa(base) * (1.15 - 0.3 * coeur[..., None]) + 0.12, 0, 1)
        elif m in ("fourrure", "fourrure_cape"):
            meches = B(1.2, 0, aniso=(1.0, 6.0))
            t = 0.62 + 0.18 * meches + 0.08 * B(0.8, 1) - 0.25 * (yy / H)
            rgb = self.ton(r, t)
            if cote:
                frange = H - (0.6 * PX + 0.9 * PX * (0.5 + 0.5 * self.bruit(W, 1, 1.0, g + 3)[0]))
                a = (yy < frange[None, :]).astype(float)
        elif m in ("tissu", "tissu2", "cape", "cape_dechiree", "feuillage_tissu", "plume"):
            if m == "plume":
                t = 0.58 + np.sin(xx * 1.4 + yy * 0.9) * 0.08 + 0.10 * B(1.0, 0, aniso=(6.0, 1.0)) + haut
                return self.ton(r, t), a
            plis = B(2.2, 0, aniso=(1.0, 8.0))
            trame = np.sin(xx * 2.2) * np.sin(yy * 2.2) * 0.04
            t = 0.55 + 0.15 * plis + trame + 0.03 * B(0.7, 1)
            rgb = self.ton(r, t)
            partie = c.deco.get("partie")
            ourlet = (yy >= H - 0.8 * PX) | (xx < 0.5 * PX) | (xx >= W - 0.5 * PX)
            if partie in ("capuche", "drape", "bord", "turban", "enroule", "manche"):
                ourlet = (yy >= H - 0.8 * PX) & ~((face == "avant") & (partie in ("capuche", "turban")))
            if partie == "enroule":  # tours de tissu du turban
                t = t + 0.15 * np.sin(yy / (0.9 * PX) * math.pi + xx / W) - 0.05
                rgb = self.ton(r, t)
                ourlet = np.zeros_like(ourlet)
            if face in ("dessus", "dessous"):
                ourlet = np.zeros_like(ourlet)
            if s.get("accent") and m != "tissu2":
                rgb = np.where(ourlet[..., None], self.ton(rampe(s["accent"]), 0.6 + 0 * t), rgb)
            if m == "feuillage_tissu":
                tache = (B(1.6, 6) > 0.6)
                rgb = np.where(tache[..., None], self.ton(rampe(s.get("feuillage", "#4e7a2e")), 0.5 + 0.2 * B(0.8, 7)), rgb)
            if face == "avant" and partie in ("capuche", "turban"):
                rgb, a = self.visage(c.deco.get("visage", "ouvert"), rgb, a, W, H, xx, yy)
            if m in ("cape", "cape_dechiree") and cote:
                frange = H - 0.8 * PX * (0.5 + 0.5 * self.bruit(W, 1, 1.0, g + 4)[0])
                if m == "cape_dechiree":
                    frange = H - PX * (0.5 + 3.5 * np.abs(self.bruit(W, 1, 0.9, g + 4)[0]))
                    a = a * (B(1.0, 8) < 1.5)
                a = a * (yy < frange[None, :])
        elif m == "cuir":
            t = 0.48 + 0.06 * B(1.8, 0) + 0.03 * B(0.8, 1)
            t = t + 0.12 * (yy < 0.5 * PX) - 0.12 * (yy >= H - 0.5 * PX)
            rgb = self.ton(r, t)
            couture = (np.abs(yy - H * 0.5) < 0.18 * PX) & ((xx // PX) % 2 == 0) & (bord > PX)
            rgb = np.where(couture[..., None], rgb * 1.35, rgb)
            if face == "avant" and c.deco.get("partie") == "ceinture":
                bo = (np.abs(xx - W / 2) < 1.1 * PX) & (yy > H * 0.08) & (yy < H * 0.92)
                creux = (np.abs(xx - W / 2) < 0.5 * PX) & (yy > H * 0.3) & (yy < H * 0.7)
                rgb = np.where((bo & ~creux)[..., None], self.ton(rampe(s.get("accent", "#c9a144")), 0.7 + 0.1 * (yy < H / 2)), rgb)
            if c.deco.get("partie") in ("sac", "poche") and face in ("arriere", "avant"):
                rabat = yy < H * 0.35
                rgb = np.where(rabat[..., None], rgb * 0.85, rgb)
                bo = (np.abs(xx - W / 2) < 0.6 * PX) & (np.abs(yy - H * 0.35) < 0.6 * PX)
                rgb = np.where(bo[..., None], hexa("#b08a3a"), rgb)
        else:
            rgb = np.full((H, W, 3), 0.5)
        if c.deco.get("partie") == "heaume" and face == "avant":
            rgb, a = self.visage(c.deco.get("visage", "croix"), rgb, a, W, H, xx, yy)
        if c.deco.get("partie") == "poitrine" and m == "cotes":
            pass
        if m == "cotes" or (c.deco.get("partie") == "poitrine" and self.couleur(m) and m == "cotes"):
            pass
        rgb = self.motif(c, face, rgb, W, H, xx, yy, g)
        return np.clip(rgb, 0, 1), a

    def visage(self, style, rgb, a, W, H, xx, yy):
        """Ouvertures et décors de la face avant d'un heaume ou d'une capuche."""
        s = self.s
        l = s.get("lueur")
        sombre = np.zeros((H, W), bool)
        yeux = np.zeros((H, W), bool)
        cx = W / 2
        if style == "croix":
            sombre = ((np.abs(yy - H * 0.42) < 0.45 * PX) & (np.abs(xx - cx) < W * 0.36)) | \
                     ((np.abs(xx - cx) < 0.45 * PX) & (yy > H * 0.42) & (yy < H * 0.75))
        elif style == "y":
            sombre = (np.abs(np.abs(xx - cx) - (H * 0.62 - yy) * 0.9) < 0.5 * PX) & (yy > H * 0.3) & (yy < H * 0.62) | \
                     ((np.abs(xx - cx) < 0.5 * PX) & (yy >= H * 0.58) & (yy < H * 0.82))
            yeux = sombre & (yy < H * 0.48) & (np.abs(xx - cx) > W * 0.12)
        elif style == "fentes":
            sombre = (np.abs(yy - H * 0.42) < 0.4 * PX) & (np.abs(xx - cx) > 0.8 * PX) & (np.abs(xx - cx) < W * 0.38)
            yeux = sombre
        elif style == "grille":
            sombre = (yy > H * 0.35) & (yy < H * 0.75) & (np.abs(xx - cx) < W * 0.32) & \
                     ((xx // PX) % 2 == 0) & ((yy // PX) % 2 == 0)
        elif style == "bassinet":
            sombre = (np.abs(yy - H * 0.40) < 0.4 * PX) & (np.abs(xx - cx) < W * 0.34) | \
                     ((yy > H * 0.55) & (yy < H * 0.8) & (np.abs(xx - cx) < W * 0.25) & (((xx // PX) + (yy // PX)) % 3 == 0)
                      & ((yy // PX) % 2 == 0))
        elif style == "yeux":
            yeux = (np.abs(yy - H * 0.42) < 0.5 * PX) & (np.abs(np.abs(xx - cx) - W * 0.18) < 0.9 * PX)
            sombre = yeux
        elif style == "masque":
            rgb = rgb * 0.9 + 0.05
            yeux = (np.abs(yy - H * 0.42) < 0.45 * PX) & (np.abs(np.abs(xx - cx) - W * 0.2) < 0.8 * PX)
            bouche = (np.abs(yy - H * 0.7) < 0.3 * PX) & (np.abs(xx - cx) < W * 0.15)
            sombre = yeux | bouche
        elif style == "crane":
            orbites = np.hypot(np.abs(xx - cx) - W * 0.2, (yy - H * 0.45) * 1.1) < 1.1 * PX
            nez = (np.abs(xx - cx) < 0.5 * PX) & (np.abs(yy - H * 0.6) < 0.6 * PX)
            dents = (yy > H * 0.74) & (yy < H * 0.84) & (np.abs(xx - cx) < W * 0.22) & ((xx // (0.5 * PX)) % 2 == 0)
            sombre = orbites | nez | dents
        elif style == "nasal":  # casque ouvert : le bas du visage est vide, une barre protège le nez
            vide = (yy > H * 0.36) & (np.abs(xx - cx) < W * 0.34) & ~((np.abs(xx - cx) < 0.6 * PX) & (yy < H * 0.72))
            a = np.where(vide, 0.0, a)
        elif style == "voile":  # turban : fente pour les yeux, voile en dessous
            yeux_b = (np.abs(yy - H * 0.45) < 0.6 * PX) & (np.abs(xx - cx) < W * 0.32)
            sombre = yeux_b
            voile = yy > H * 0.52
            rgb = np.where(voile[..., None], self.ton(rampe(s.get("tissu2", s.get("accent"))), 0.5 + 0.08 * np.sin(xx / PX)), rgb)
        elif style == "ombre":  # capuche profonde : intérieur noir et yeux qui brillent
            ouvert = (xx > W * 0.2) & (xx < W * 0.8) & (yy > H * 0.3) & (yy < H * 0.98)
            rgb = np.where(ouvert[..., None], hexa("#0c0a10"), rgb)
            yeux = ouvert & (np.abs(yy - H * 0.55) < 0.4 * PX) & (np.abs(np.abs(xx - cx) - W * 0.12) < 0.6 * PX)
        elif style == "ouvert":
            ouvert = (xx > W * 0.18) & (xx < W * 0.82) & (yy > H * 0.28) & (yy < H * 0.98)
            a = np.where(ouvert, 0.0, a)
            ombre = ndimage.gaussian_filter(ouvert.astype(float), PX * 0.8)
            rgb = rgb * (1 - 0.5 * ombre[..., None])
        rgb = np.where(sombre[..., None], hexa("#0e0c10"), rgb)
        if l and yeux.any():
            rgb = self.lueur(rgb, yeux.astype(float), l, 0.5)
        return rgb, a

    def ton(self, r, t):
        t = np.clip(t, 0, 0.999) * (len(r) - 1)
        i = np.floor(t).astype(int)
        f = (t - i)[..., None]
        return r[i] * (1 - f) + r[np.minimum(i + 1, len(r) - 1)] * f

    def lueur(self, rgb, masque, couleur, rayon=0.8):
        halo = ndimage.gaussian_filter(masque.astype(float), PX * rayon * 0.45) * 1.2
        c = hexa(couleur)
        coeur = np.clip(c * 1.25 + 0.1, 0, 1)
        rgb = rgb * (1 - masque[..., None]) + coeur * masque[..., None]
        return rgb + np.clip(halo, 0, 1)[..., None] * c * 0.18 * (1 - masque[..., None])

    def motif(self, c, face, rgb, W, H, xx, yy, g):
        """Décors propres au set, sur les grandes faces de métal (et le visage du heaume)."""
        s = self.s
        partie = c.deco.get("partie", "")
        grande = c.m in ("metal", "chitine", "ardoise") and face in ("avant", "arriere", "cote_e", "cote_o") and \
            W >= 3 * PX and H >= 3 * PX
        if c.m == "cotes" and face == "avant":  # cage thoracique lumineuse (armure ancienne)
            fond = self.ton(rampe(s["metal"]), 0.45 + 0 * xx)
            cotes = ((yy // PX) % 2 == 0) & (np.abs(xx - W / 2) > 0.6 * PX) & (np.abs(xx - W / 2) < W * 0.42)
            sternum = np.abs(xx - W / 2) < 0.5 * PX
            return self.lueur(fond, (cotes | sternum).astype(float), s.get("lueur", "#38e0d0"), 0.4)
        if False and partie in ("heaume",) and face == "avant":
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
                b = self.bruit(W, H, 2.7, g + 7)
                lignes = (np.abs(b) < (0.06 if mot == "lave" else 0.05)) & (self.bruit(W, H, 2.4, g + 9) > -0.2)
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
            rgb = self.lueur(rgb, m.astype(float), l or "#c070ff", 0.6)
        elif mot == "filigrane":
            b = self.bruit(W, H, 2.2, g + 7)
            lignes = (np.abs(np.sin(b * 6)) < 0.18) & (np.clip(1 - np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / (2.5 * PX), 0, 1) > 0)
            rgb = np.where(lignes[..., None], self.ton(rampe(s["accent"]), 0.7 + 0 * xx), rgb)
        elif mot == "givre":
            bas = np.clip(1 - (H - 1 - yy) / (1.4 * PX), 0, 1)
            pointes = (H - 1 - yy) < PX * (0.6 + 1.6 * (0.5 + 0.5 * np.sin(xx * 0.9 + g)) ** 3)
            cristal = (bas > 0.5) | pointes
            rgb = np.where(cristal[..., None], rgb * 0.35 + hexa("#eef6fb") * 0.65, rgb)
            cristal = np.zeros_like(cristal)
            rgb = np.where(cristal[..., None], rgb * 0.4 + hexa("#eef6fb") * 0.6, rgb)
        elif mot in ("feuilles", "mousse"):
            tache = self.bruit(W, H, 2.0, g + 7) + (1.0 * (yy / H) - 0.5 if mot == "mousse" else 0) > 1.2
            r = rampe(s.get("feuillage", "#4e7a2e"))
            rgb = np.where(tache[..., None], self.ton(r, 0.5 + 0.2 * self.bruit(W, H, 0.8, g + 8)), rgb)
        elif mot == "sable":
            bandes = ((yy // (PX * 2)) % 3 == 0)
            rgb = np.where(bandes[..., None], self.ton(rampe(s.get("tissu", "#e2d2a8")), 0.55 + 0.1 * self.bruit(W, H, 1.0, g + 8)), rgb)
        elif mot == "vagues":
            onde = np.abs(np.sin(xx / (PX * 1.2)) * PX * 0.9 + (yy % (PX * 3)) - PX * 1.5) < PX * 0.25
            rgb = np.where(onde[..., None], hexa(s["accent"]) * 0.9, rgb)
        elif mot in ("croix", "blason") and face == "avant" and partie in ("poitrine",) or \
                (mot in ("croix", "blason") and face == "avant" and partie == "torse" and s.get("robe")):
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
    C = cubes(s, ident)
    placer_uv(C)
    p = Peintre(s, sum(map(ord, ident)))
    for c in C:
        p.peindre(c)
    return geo(C, ident), p.image(), C


ANIMATION_VIDE = {"format_version": "1.8.0", "animations": {}}
