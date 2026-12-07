"""Moteur de rendu des textures HD (256×256) des Terres Oubliées.

Principe : une image est une pile de « pièces ». Chaque pièce a une forme (polygone, ellipse, trait…), un relief
(biseau, bombé, facette, tube) et une matière (métal, bois, cuir, cristal, pierre…). Le moteur calcule la hauteur
de chaque pièce, ses normales, puis l'éclaire (lumière en haut à gauche, reflets spéculaires, reflet d'environnement
pour les métaux) et pose des ombres de contact entre les pièces. Tout est calculé en 4× (1024 px) puis réduit,
pour des bords lisses. Pour les blocs, des bruits périodiques donnent des textures qui se raccordent.

Aucune texture de Minecraft n'est utilisée : tout est généré.
"""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

LUMIERE = np.array([-0.55, -0.68, 0.48])
LUMIERE = LUMIERE / np.linalg.norm(LUMIERE)
DEMI = LUMIERE + np.array([0.0, 0.0, 1.0])
DEMI = DEMI / np.linalg.norm(DEMI)


def hexa(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


def rampe(couleurs, t):
    """Couleur le long d'un dégradé (liste de couleurs hex, du plus sombre au plus clair) ; t entre 0 et 1."""
    pts = np.array([hexa(c) for c in couleurs])
    t = np.clip(t, 0.0, 1.0) * (len(pts) - 1)
    i = np.clip(np.floor(t).astype(int), 0, len(pts) - 2)
    f = (t - i)[..., None]
    return pts[i] * (1 - f) + pts[i + 1] * f


def lisser(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------------------------- bruits

def bruit_periodique(n, beta=1.6, graine=0, anisotropie=(1.0, 1.0)):
    """Bruit fractal raccordable (n×n), valeurs 0..1. beta grand = doux ; anisotropie (x, y) étire les motifs."""
    rng = np.random.default_rng(graine)
    k = np.fft.fftfreq(n)
    kx, ky = np.meshgrid(k * anisotropie[0], k * anisotropie[1])
    f = np.sqrt(kx ** 2 + ky ** 2)
    f[0, 0] = 1.0
    spectre = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) / f ** beta
    spectre[0, 0] = 0
    b = np.real(np.fft.ifft2(spectre))
    return (b - b.min()) / (b.max() - b.min() + 1e-9)


def bruit(n, echelle=8.0, graine=0):
    """Bruit doux non périodique (pour les objets)."""
    rng = np.random.default_rng(graine)
    petit = rng.random((int(n / echelle) + 3, int(n / echelle) + 3))
    b = ndimage.zoom(petit, echelle, order=3)[:n, :n]
    return (b - b.min()) / (b.max() - b.min() + 1e-9)


def voronoi_periodique(n, nb, graine=0):
    """Cellules de Voronoï raccordables : (indice de cellule, distance au bord) pour n×n."""
    rng = np.random.default_rng(graine)
    pts = rng.random((nb, 2)) * n
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    d1 = np.full((n, n), 1e9)
    d2 = np.full((n, n), 1e9)
    idx = np.zeros((n, n), int)
    for i, (px, py) in enumerate(pts):
        dx = np.abs(xx - px)
        dx = np.minimum(dx, n - dx)
        dy = np.abs(yy - py)
        dy = np.minimum(dy, n - dy)
        d = np.sqrt(dx * dx + dy * dy)
        plus_pres = d < d1
        d2 = np.where(plus_pres, d1, np.minimum(d2, d))
        idx = np.where(plus_pres, i, idx)
        d1 = np.where(plus_pres, d, d1)
    return idx, (d2 - d1) / 2.0


# ---------------------------------------------------------------------------------------------- éclairage

def normales(h, periodique=False):
    if periodique:
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
        gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    else:
        gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def eclairer(n, couleurs, mat, ombre_portee=None):
    """Couleur d'une surface de normales n avec la matière mat (dict). Renvoie RGB 0..1."""
    diff = np.clip(np.einsum("ijk,k->ij", n, LUMIERE), 0, 1)
    spec = np.clip(np.einsum("ijk,k->ij", n, DEMI), 0, 1) ** mat.get("brillance", 20) * mat.get("speculaire", 0.3)
    if mat.get("metal"):
        # reflet d'environnement : ciel clair en haut, sol sombre en bas, horizon net (aspect métal poli)
        ry = -n[..., 1] * 2 * n[..., 2]
        env = lisser(0.5 + 0.9 * ry)
        t = 0.18 + 0.42 * diff + 0.45 * env
    else:
        t = mat.get("ambiant", 0.32) + mat.get("diffus", 0.75) * diff
    if ombre_portee is not None:
        t = t * (1 - 0.55 * ombre_portee)
        spec = spec * (1 - ombre_portee)
    rgb = rampe(couleurs, t)
    teinte_spec = hexa(mat.get("couleur_spec", "#ffffff"))
    return np.clip(rgb + spec[..., None] * teinte_spec, 0, 1)


# ---------------------------------------------------------------------------------------------- objets (icônes)

class Icone:
    """Toile d'objet : pièces empilées, rendues en 4× puis réduites à la taille finale."""

    def __init__(self, taille=256, ss=4):
        self.taille = taille
        self.ss = ss
        self.T = taille * ss
        self.rgb = np.zeros((self.T, self.T, 3))
        self.a = np.zeros((self.T, self.T))
        self.silhouette = np.zeros((self.T, self.T), bool)
        self.matiere = np.full((self.T, self.T), -1, int)  # indice de palette de chaque pixel
        self.palettes = []

    # -- formes (coordonnées de 0 à 1)
    def _masque(self, dessiner):
        im = Image.new("L", (self.T, self.T), 0)
        dessiner(ImageDraw.Draw(im), self.T)
        return np.array(im) > 127

    def poly(self, pts):
        return self._masque(lambda d, T: d.polygon([(x * T, y * T) for x, y in pts], fill=255))

    def ellipse(self, cx, cy, rx, ry):
        return self._masque(lambda d, T: d.ellipse(((cx - rx) * T, (cy - ry) * T, (cx + rx) * T, (cy + ry) * T), fill=255))

    def trait(self, pts, epaisseur):
        def f(d, T):
            p = [(x * T, y * T) for x, y in pts]
            w = epaisseur * T
            d.line(p, fill=255, width=int(w), joint="curve")
            for x, y in p:
                d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
        return self._masque(f)

    def rect_arrondi(self, x0, y0, x1, y1, r):
        return self._masque(lambda d, T: d.rounded_rectangle((x0 * T, y0 * T, x1 * T, y1 * T), radius=r * T, fill=255))

    # -- reliefs
    def relief(self, masque, profil="biseau", rayon=0.03, hauteur=1.0):
        d = ndimage.distance_transform_edt(masque)
        r = max(1.0, rayon * self.T)
        if profil == "biseau":
            h = lisser(d / r) * r * hauteur
        elif profil == "bombe":
            m = max(1.0, d.max())
            h = np.sqrt(np.clip(1 - (1 - d / m) ** 2, 0, 1)) * m * 0.9 * hauteur
        elif profil == "plat":
            h = np.minimum(d, r) * hauteur
        else:
            raise ValueError(profil)
        return h

    # -- pose d'une pièce
    def piece(self, masque, couleurs, mat=None, profil="biseau", rayon=0.03, hauteur=1.0, inclinaison=None,
              grain=None, contact=True, liseré=True):
        """Pose une pièce. inclinaison=(nx, ny) donne une facette plane penchée ; grain = hauteur ajoutée (tableau)."""
        mat = mat or {}
        if not masque.any():
            return
        h = self.relief(masque, profil, rayon, hauteur)
        if inclinaison is not None:
            yy, xx = np.mgrid[0:self.T, 0:self.T].astype(float)
            h = h + (-inclinaison[0] * xx - inclinaison[1] * yy) * 1.0
        if grain is not None:
            h = h + grain
        n = normales(h)
        rgb = eclairer(n, couleurs, mat)
        if liseré:
            # fin trait sombre sur le pourtour de la pièce : lisibilité en petit
            d = ndimage.distance_transform_edt(masque)
            bord = np.clip(1.6 * self.ss - d, 0, self.ss) / self.ss
            rgb = rgb * (1 - 0.5 * bord[..., None])
        if contact and self.silhouette.any():
            # ombre de contact : la pièce assombrit ce qui est dessous, autour d'elle, en bas à droite
            ombre = ndimage.gaussian_filter(ndimage.shift(masque.astype(float), (self.ss * 3, self.ss * 3), order=0),
                                            self.ss * 3)
            sous = self.silhouette & ~masque
            self.rgb[sous] *= (1 - 0.55 * ombre[sous])[..., None]
        self.rgb[masque] = rgb[masque]
        self.a[masque] = 1.0
        self.silhouette |= masque
        cle = tuple(couleurs)
        if cle not in [tuple(p) for p in self.palettes]:
            self.palettes.append(list(couleurs))
        self.matiere[masque] = [tuple(p) for p in self.palettes].index(cle)

    def lueur(self, masque, couleur, rayon=0.05, force=0.8):
        """Halo lumineux (cristaux, braises) ajouté par-dessus."""
        g = ndimage.gaussian_filter(masque.astype(float), rayon * self.T) * force
        c = hexa(couleur)
        self.rgb = np.clip(self.rgb + g[..., None] * c * self.a[..., None], 0, 1)

    def eclats(self, points, couleur="#ffffff", taille=0.018):
        """Petites étoiles de reflet."""
        for (x, y) in points:
            for ang in (0, math.pi / 2):
                m = self.trait([(x - taille * math.cos(ang), y - taille * math.sin(ang)),
                                (x + taille * math.cos(ang), y + taille * math.sin(ang))], taille * 0.28)
                self.rgb[m] = self.rgb[m] * 0.2 + hexa(couleur) * 0.8
            c = self.ellipse(x, y, taille * 0.35, taille * 0.35)
            self.rgb[c] = hexa(couleur)

    def pixel(self, contour_force=0.55):
        """Rendu pixel art : chaque pixel prend une couleur exacte de la palette de sa matière (pas de flou),
        alpha net, et un contour d'un pixel teinté par la matière qu'il borde."""
        t, ss = self.taille, self.ss
        bloc = lambda x: x.reshape(t, ss, t, ss, *x.shape[2:]).swapaxes(1, 2).reshape(t, t, ss * ss, *x.shape[2:])
        a = bloc(self.a)
        couvert = a.mean(axis=2) >= 0.5
        poids = a[..., None]
        rgb = (bloc(self.rgb) * poids).sum(axis=2) / np.maximum(poids.sum(axis=2), 1e-6)
        mats = bloc(self.matiere)
        comptes = np.stack([(mats == i).sum(axis=2) for i in range(len(self.palettes))], axis=-1)
        mat = comptes.argmax(axis=-1)
        sortie = np.zeros((t, t, 4))
        for i, pal in enumerate(self.palettes):
            couleurs = np.array([hexa(c) for c in pal])
            sel = couvert & (mat == i)
            if not sel.any():
                continue
            d = ((rgb[sel][:, None, :] - couleurs[None, :, :]) ** 2 * np.array([0.30, 0.59, 0.11])).sum(axis=2)
            sortie[sel, :3] = couleurs[d.argmin(axis=1)]
            sortie[sel, 3] = 1.0
        # contour d'un pixel (voisins en croix), couleur = teinte la plus sombre de la matière voisine, assombrie
        voisin_mat = np.full((t, t), -1)
        def decaler(x, dy, dx, vide):
            p = np.pad(x, 1, constant_values=vide)
            return p[1 - dy:1 - dy + t, 1 - dx:1 - dx + t]
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            dec_c = decaler(couvert, dy, dx, False)
            dec_m = decaler(np.where(couvert, mat, -1), dy, dx, -1)
            voisin_mat = np.where((voisin_mat < 0) & dec_c, dec_m, voisin_mat)
        anneau = ~couvert & (voisin_mat >= 0)
        for i, pal in enumerate(self.palettes):
            sel = anneau & (voisin_mat == i)
            sortie[sel, :3] = hexa(pal[0]) * contour_force
            sortie[sel, 3] = 1.0
        return Image.fromarray((np.clip(sortie, 0, 1) * 255).astype(np.uint8), "RGBA")

    def image(self, contour="#1a120c", epaisseur=1.6):
        """Contour sombre autour de la silhouette, réduction à la taille finale, alpha propre."""
        rgb = self.rgb.copy()
        a = self.a.copy()
        if contour:
            gros = ndimage.binary_dilation(self.silhouette, iterations=int(epaisseur * self.ss))
            anneau = gros & ~self.silhouette
            rgb[anneau] = hexa(contour)
            a[anneau] = 1.0
        rgba = np.dstack([rgb * a[..., None], a])
        im = Image.fromarray((rgba * 255).astype(np.uint8), "RGBA").resize((self.taille, self.taille), Image.LANCZOS)
        arr = np.array(im).astype(float)
        al = arr[..., 3:4] / 255.0
        arr[..., :3] = np.where(al > 0.01, arr[..., :3] / np.maximum(al, 1e-3), 0)
        arr[..., 3] = np.where(arr[..., 3] < 24, 0, arr[..., 3])
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


# ---------------------------------------------------------------------------------------------- blocs (raccordables)

class Bloc:
    """Texture de bloc raccordable : une hauteur et une couleur de base par pixel, puis l'éclairage."""

    def __init__(self, taille=256):
        self.n = taille
        self.h = np.zeros((taille, taille))
        self.couleur = np.zeros((taille, taille, 3))
        self.spec = np.zeros((taille, taille))       # force des reflets
        self.brillance = np.full((taille, taille), 12.0)
        self.metal = np.zeros((taille, taille))       # 1 = métal (reflet d'environnement)
        self.emission = np.zeros((taille, taille, 3))  # lumière propre (braises, cristaux)

    def peindre(self, masque, couleurs, t, spec=0.15, brillance=12, metal=0.0):
        rgb = rampe(couleurs, t)
        self.couleur[masque] = rgb[masque]
        self.spec[masque] = spec
        self.brillance[masque] = brillance
        self.metal[masque] = metal

    def image(self, relief=1.0, ambiant=0.58, diffus=0.5):
        n = normales(self.h * relief, periodique=True)
        diff = np.clip(np.einsum("ijk,k->ij", n, LUMIERE), 0, 1)
        lum = ambiant + diffus * diff
        ry = -n[..., 1] * 2 * n[..., 2]
        env = 0.55 + 0.6 * lisser(0.5 + 0.9 * ry)
        lum = lum * (1 - self.metal) + (0.25 + 0.35 * diff + 0.5 * env) * self.metal
        # occlusion ambiante : les creux sont plus sombres
        creux = np.clip((ndimage.uniform_filter(self.h, 9, mode="wrap") - self.h) * 0.08, 0, 0.35)
        spec = np.clip(np.einsum("ijk,k->ij", n, DEMI), 0, 1) ** self.brillance * self.spec
        rgb = self.couleur * (lum - creux)[..., None] + spec[..., None] + self.emission
        return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
