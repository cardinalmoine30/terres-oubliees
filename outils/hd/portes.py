"""Textures portées en pixel art HD : armures sur le corps (64×32 ×4) et habitant (64×64 ×4)."""
import numpy as np
from PIL import Image
from scipy import ndimage

from blocs import BlocPixel
from moteur import DEMI, LUMIERE, bruit_periodique, hexa, normales
from objets import CUIR, METAUX

K = 4  # facteur d'agrandissement par rapport à la disposition de Minecraft


class Patron:
    """Feuille de texture (disposition « box UV ») peinte face par face, éclairée et réduite à des palettes."""

    def __init__(self, w, h):
        self.w, self.h = w * K, h * K
        self.alpha = np.zeros((self.h, self.w), bool)
        self.haut = np.zeros((self.h, self.w))
        self.ton = np.full((self.h, self.w), 0.5)
        self.mat = np.zeros((self.h, self.w), int)
        self.metal = np.zeros((self.h, self.w))
        self.palettes = []

    def pal(self, c):
        if c not in self.palettes:
            self.palettes.append(c)
        return self.palettes.index(c)

    def face(self, x, y, w, h, couleurs, lignes=None, metal=1.0, garniture=None, rivets=True, ton=0.5,
             trous=None):
        """Plaque : biseau sur le pourtour, liseré de garniture en haut et en bas, rivets aux angles."""
        X, Y, W, H = x * K, y * K, w * K, h * K
        yy, xx = np.mgrid[0:H, 0:W]
        garde = np.ones((H, W), bool)
        if lignes is not None:
            garde = (yy >= lignes[0] * K) & (yy < lignes[1] * K)
        if trous is not None:
            garde &= ~trous(xx / K, yy / K)
        bord = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)).astype(float)
        brosse = bruit_periodique(max(W, H), 1.3, x * 7 + y, (0.2, 2.0))[:H, :W]
        zone = (slice(Y, Y + H), slice(X, X + W))
        self.alpha[zone] |= garde
        self.haut[zone] = np.where(garde, np.minimum(bord, 3) * 2 + brosse * 1.5, self.haut[zone])
        self.ton[zone] = np.where(garde, ton + brosse * 0.15, self.ton[zone])
        self.mat[zone] = np.where(garde, self.pal(couleurs), self.mat[zone])
        self.metal[zone] = np.where(garde, metal, self.metal[zone])
        if garniture and H >= 3 * K:
            lo = (lignes[0] * K) if lignes else 0
            hi = (lignes[1] * K) if lignes else H
            band = garde & (((yy >= lo) & (yy < lo + K)) | ((yy >= hi - K) & (yy < hi)))
            self.mat[zone] = np.where(band, self.pal(garniture), self.mat[zone])
            self.ton[zone] = np.where(band, 0.6, self.ton[zone])
            self.haut[zone] = np.where(band, 7, self.haut[zone])
        if rivets and W >= 6 * K and H >= 6 * K:
            for cx in (K + 1, W - K - 2):
                lo = (lignes[0] * K) if lignes else 0
                hi = (lignes[1] * K) if lignes else H
                for cy in (lo + K + 2, hi - K - 3):
                    r = (xx - cx) ** 2 + (yy - cy) ** 2 <= 2.5
                    r &= garde
                    self.mat[zone] = np.where(r, self.pal(garniture or couleurs), self.mat[zone])
                    self.ton[zone] = np.where(r, 0.85, self.ton[zone])
                    self.haut[zone] = np.where(r, 9, self.haut[zone])

    def boite(self, u, v, w, h, d, couleurs, **kw):
        """Les six faces d'une boîte du modèle humanoïde ; kw['avant'] remplace les options de la face avant."""
        avant = kw.pop("avant", {})
        for (x, y, fw, fh) in ((u + d, v, w, d), (u + d + w, v, w, d)):
            self.face(x, y, fw, fh, couleurs, lignes=None, rivets=False, metal=kw.get("metal", 1.0))
        self.face(u, v + d, d, h, couleurs, **kw)
        self.face(u + d + w, v + d, d, h, couleurs, **kw)
        self.face(u + 2 * d + w, v + d, w, h, couleurs, **kw)
        self.face(u + d, v + d, w, h, couleurs, **dict(kw, **avant))

    def image(self):
        n = normales(self.haut)
        diff = np.clip(np.einsum("ijk,k->ij", n, LUMIERE), 0, 1)
        ry = -n[..., 1] * 2 * n[..., 2]
        env = np.clip(0.5 + 0.9 * ry, 0, 1)
        lum = (0.55 + 0.55 * diff) * (1 - self.metal) + (0.35 + 0.35 * diff + 0.5 * env) * self.metal
        spec = np.clip(np.einsum("ijk,k->ij", n, DEMI), 0, 1) ** 30 * 0.5 * self.metal
        t = self.ton + (lum - 0.85) * 0.9 + spec
        out = np.zeros((self.h, self.w, 4))
        for i, pal in enumerate(self.palettes):
            sel = (self.mat == i) & self.alpha
            cols = np.array([hexa(c) for c in pal])
            idx = np.clip(np.round(np.clip(t[sel], 0, 1) * (len(pal) - 1)), 0, len(pal) - 1).astype(int)
            out[sel, :3] = cols[idx]
            out[sel, 3] = 1
        return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


def armure(metal):
    c, g = METAUX[metal], METAUX["or"]
    corps = Patron(64, 32)
    visage = lambda x, y: ((y >= 3) & (y < 4.5) & (x >= 1) & (x < 7)) | ((y >= 3) & (y < 7) & (x >= 3.3) & (x < 4.7))
    corps.boite(0, 0, 8, 8, 8, c, garniture=g, avant={"trous": visage})
    corps.boite(16, 16, 8, 12, 4, c, garniture=g)
    corps.boite(40, 16, 4, 12, 4, c, garniture=g, lignes=(0, 6))
    corps.boite(0, 16, 4, 12, 4, c, garniture=g, lignes=(8, 12))
    jambes = Patron(64, 32)
    jambes.boite(16, 16, 8, 12, 4, CUIR, lignes=(8, 12), metal=0.0, garniture=g)
    jambes.boite(0, 16, 4, 12, 4, c, lignes=(0, 9), garniture=g)
    return corps.image(), jambes.image()


# ---------------------------------------------------------------------------------------------- habitant

PEAU = ["#4a2418", "#6e3a26", "#93553a", "#b47252", "#cf9270", "#e6b392"]
CHEVEUX = ["#140a08", "#24140e", "#382016", "#4e2e1e", "#664028"]
TUNIQUE = ["#101a10", "#1c2c18", "#2a4222", "#3a5a2c", "#4e7438", "#668e48"]
CHAUSSES = ["#18120e", "#2a2018", "#3e3024", "#544232", "#6a5640"]
BOTTES = ["#0c0806", "#1a120c", "#2a1c12", "#3c2a1c"]
BLANC_YEUX = ["#b8b4ac", "#e8e4dc"]
IRIS = ["#1a2a4a", "#2e4a7a"]


def habitant():
    p = Patron(64, 64)
    def boite(u, v, w, h, d, pal, ton=0.5, **kw):
        p.boite(u, v, w, h, d, pal, metal=0.0, rivets=False, ton=ton, **kw)
    boite(0, 0, 8, 8, 8, PEAU, 0.55)
    boite(16, 16, 8, 12, 4, TUNIQUE)
    boite(40, 16, 4, 12, 4, TUNIQUE)
    boite(32, 48, 4, 12, 4, TUNIQUE)
    boite(0, 16, 4, 12, 4, CHAUSSES)
    boite(16, 48, 4, 12, 4, CHAUSSES)
    a = np.zeros_like(p.ton)

    def peindre(x0, y0, x1, y1, pal, ton, haut=None):
        sl = (slice(int(y0 * K), int(y1 * K)), slice(int(x0 * K), int(x1 * K)))
        p.mat[sl] = p.pal(pal)
        p.ton[sl] = ton
        if haut is not None:
            p.haut[sl] = haut
    # cheveux : dessus, arrière, haut des côtés et frange
    for (x0, y0, x1, y1) in ((8, 0, 16, 8), (24, 8, 32, 16), (0, 8, 8, 11), (16, 8, 24, 11), (8, 8, 16, 9.5)):
        peindre(x0, y0, x1, y1, CHEVEUX, 0.55, 5)
    meches = bruit_periodique(256, 1.2, 77, (3.0, 0.2))
    zone_cheveux = p.mat == p.pal(CHEVEUX)
    p.ton[zone_cheveux] = 0.35 + meches[zone_cheveux] * 0.55
    # visage : yeux (blanc + iris), sourcils, nez, bouche
    peindre(9, 11, 11, 12, BLANC_YEUX, 0.9, 0)
    peindre(13, 11, 15, 12, BLANC_YEUX, 0.9, 0)
    peindre(10, 11, 11, 12, IRIS, 0.8, 0)
    peindre(13, 11, 14, 12, IRIS, 0.8, 0)
    peindre(9, 10.25, 11.2, 10.75, CHEVEUX, 0.3, 2)
    peindre(12.8, 10.25, 15, 10.75, CHEVEUX, 0.3, 2)
    peindre(11.5, 12, 12.5, 13.5, PEAU, 0.75, 4)
    peindre(11, 14.25, 13, 14.75, PEAU, 0.2, 0)
    # tunique : col brodé, ceinture et boucle
    peindre(20, 20, 28, 21, CUIR, 0.55, 3)
    peindre(16, 28, 40, 29, CUIR, 0.35, 5)
    peindre(23, 27.75, 25, 29.25, METAUX["or"], 0.7, 7)
    # mains et bottes
    for (u, v) in ((40, 16), (32, 48)):
        peindre(u, v + 4 + 9, u + 16, v + 4 + 12, PEAU, 0.55)
    for (u, v) in ((0, 16), (16, 48)):
        peindre(u, v + 4 + 8, u + 16, v + 4 + 12, BOTTES, 0.5)
        peindre(u + 4, v + 4, u + 8, v + 4 + 12, CHAUSSES, 0.5)
    plis = bruit_periodique(256, 1.4, 5, (0.3, 2.0))
    tissu = (p.mat == p.pal(TUNIQUE))
    p.haut = np.where(tissu, p.haut + plis * 6, p.haut)
    return p.image()
