"""Objets, armures portées et habitant en style réaliste (128×128), dans l'esprit des blocs rustiques.

Reprend les formes de outils/hd/objets.py et portes.py, mais :
- couleurs désaturées et plage resserrée (pas de blanc pur ni de noir bleuté) ;
- matières : métal martelé et rayé, crasse dans les creux, bois et cuir patinés ;
- rendu lissé (sans réduction à une palette) avec un contour fin et doux."""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hd"))
import moteur  # noqa: E402
import objets as O  # noqa: E402
import portes as P  # noqa: E402
from moteur import hexa  # noqa: E402

_cache = {}


def reel(pal, sat=0.62, resserre=0.12):
    """Palette « réelle » : saturation réduite, extrêmes rapprochés du milieu."""
    cle = (tuple(pal), sat, resserre)
    if cle in _cache:
        return _cache[cle]
    out = []
    for c in pal:
        r, g, b = hexa(c)
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        l = 0.08 + l * 0.84
        l = l + (0.5 - l) * resserre
        r, g, b = colorsys.hls_to_rgb(h, l, s * sat)
        out.append("#%02x%02x%02x" % tuple(int(np.clip(v, 0, 1) * 255) for v in (r, g, b)))
    _cache[cle] = out
    return out


class IconeReelle(moteur.Icone):
    compteur = 0

    def piece(self, masque, couleurs, mat=None, profil="biseau", rayon=0.03, hauteur=1.0, inclinaison=None,
              grain=None, contact=True, liseré=True):
        mat = dict(mat or {})
        if not masque.any():
            return
        IconeReelle.compteur += 1
        g = IconeReelle.compteur
        T, ss = self.T, self.ss
        metal = bool(mat.get("metal"))
        cristal = mat.get("brillance", 0) >= 70
        extra = np.zeros((T, T))
        if metal:  # martelage + fines rayures
            extra += moteur.bruit(T, T / 18, g) * 0.45 * ss
            mat["speculaire"] = mat.get("speculaire", 0.6) * 0.55
            mat["brillance"] = mat.get("brillance", 40) * 0.6
        elif not cristal and tuple(couleurs) != tuple(O.PIERRE_NOIRE):
            extra += moteur.bruit(T, T / 40, g) * 0.8 * ss
        grain = extra if grain is None else grain + extra
        pal = reel(couleurs, 0.62 if metal else (0.85 if cristal else 0.7))
        super().piece(masque, pal, mat, profil, rayon, hauteur, inclinaison, grain, contact, liseré)
        rng = np.random.default_rng(g)
        if metal:
            rayures = Image.new("L", (T, T), 0)
            d = ImageDraw.Draw(rayures)
            ys, xs = np.nonzero(masque)
            for _ in range(18):
                i = rng.integers(0, len(xs))
                x, y = xs[i], ys[i]
                a = rng.uniform(0, np.pi)
                L = rng.uniform(0.03, 0.12) * T
                d.line([(x, y), (x + np.cos(a) * L, y + np.sin(a) * L)], fill=int(rng.uniform(90, 200)), width=2)
            r = (np.asarray(rayures) / 255.0) * masque
            self.rgb = self.rgb * (1 - 0.35 * r[..., None]) + 0.35 * r[..., None] * np.clip(self.rgb * 1.6 + 0.08, 0, 1)
        if not cristal:  # crasse dans les creux et par plaques
            dist = ndimage.distance_transform_edt(masque)
            creux = np.clip(1 - dist / (6 * ss), 0, 1) * 0.10
            plaques = np.clip(moteur.bruit(T, T / 6, g + 7) - 0.6, 0, 1) * 0.3
            sale = (creux + plaques) * masque
            self.rgb = self.rgb * (1 - sale[..., None]) + sale[..., None] * hexa("#3a2e24") * 0.5

    def eclats(self, points, couleur="#ffffff", taille=0.018):
        """Pas d'étoiles de reflet dans le style réaliste."""

    def pixel(self, contour_force=None):
        return self.image(contour="#1c160f", epaisseur=1.0)


class PatronReel(P.Patron):
    """Feuille portée (armure, habitant) : ombrage continu, matières bruitées, couleurs désaturées."""

    def image(self):
        n = moteur.normales(self.haut)
        diff = np.clip(np.einsum("ijk,k->ij", n, moteur.LUMIERE), 0, 1)
        ry = -n[..., 1] * 2 * n[..., 2]
        env = np.clip(0.5 + 0.9 * ry, 0, 1)
        lum = (0.55 + 0.55 * diff) * (1 - self.metal) + (0.35 + 0.35 * diff + 0.5 * env) * self.metal
        spec = np.clip(np.einsum("ijk,k->ij", n, moteur.DEMI), 0, 1) ** 24 * 0.3 * self.metal
        grain = moteur.bruit_periodique(max(self.w, self.h), 0.9, 3)[:self.h, :self.w] - 0.5
        t = np.clip(self.ton + (lum - 0.85) * 0.8 + spec + grain * 0.10, 0, 1)
        out = np.zeros((self.h, self.w, 4))
        for i, pal in enumerate(self.palettes):
            sel = (self.mat == i) & self.alpha
            if not sel.any():
                continue
            cols = np.array([hexa(c) for c in reel(pal, 0.6 if pal in (O.METAUX.values()) else 0.72)])
            x = t[sel] * (len(cols) - 1)
            i0 = np.clip(np.floor(x).astype(int), 0, len(cols) - 2)
            f = (x - i0)[:, None]
            out[sel, :3] = cols[i0] * (1 - f) + cols[i0 + 1] * f
            out[sel, 3] = 1
        return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


O.Icone_ = lambda: IconeReelle(taille=O.TAILLE, ss=4)
P.Patron = PatronReel


def catalogue():
    return O.catalogue()


def habitant():
    return P.habitant()


def armure(metal):
    return P.armure(metal)
