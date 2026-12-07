"""Moteur de textures « rustiques » : matières naturelles (pierre, mortier, bois, mousse, herbe)
peintes en relief, raccordables, éclairage doux venant d'en haut à gauche.

Toutes les cartes sont des tableaux numpy N×N périodiques (la texture se raccorde sur ses bords)."""
import numpy as np
from PIL import Image
from scipy import ndimage

N = 128
LUMIERE = np.array([-0.50, -0.62, 0.60])
LUMIERE = LUMIERE / np.linalg.norm(LUMIERE)


def hexa(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.0


# ---------------------------------------------------------------------------------------------- bruits

def bruit(graine, beta=1.8, aniso=(1.0, 1.0), n=N, fmin=0.0):
    """Bruit fractal raccordable, centré réduit (moyenne 0, écart-type 1).
    beta grand = formes douces ; aniso (x, y) > 1 resserre les motifs dans cette direction."""
    rng = np.random.default_rng(graine)
    k = np.fft.fftfreq(n) * n
    kx, ky = np.meshgrid(k * aniso[0], k * aniso[1])
    f = np.sqrt(kx ** 2 + ky ** 2)
    f[0, 0] = 1.0
    spectre = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) / f ** beta
    spectre[0, 0] = 0
    if fmin > 0:  # sans les très grandes taches : pas de motif qui se répète bloc après bloc
        spectre[np.sqrt((kx / aniso[0]) ** 2 + (ky / aniso[1]) ** 2) < fmin] = 0
    b = np.real(np.fft.ifft2(spectre))
    return (b - b.mean()) / (b.std() + 1e-9)


def bande(graine, f_min, f_max, aniso=(1.0, 1.0), n=N):
    """Bruit ne gardant que les fréquences f_min..f_max (en cycles par texture)."""
    rng = np.random.default_rng(graine)
    k = np.fft.fftfreq(n) * n
    kx, ky = np.meshgrid(k * aniso[0], k * aniso[1])
    f = np.sqrt(kx ** 2 + ky ** 2)
    masque = (f >= f_min) & (f <= f_max)
    spectre = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) * masque
    b = np.real(np.fft.ifft2(spectre))
    return (b - b.mean()) / (b.std() + 1e-9)


def flou(a, s):
    return ndimage.gaussian_filter(a, s, mode="wrap")


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grille(n=N):
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    return xx, yy


def deformer(xx, yy, amp, graine, beta=2.2, n=N):
    """Déforme des coordonnées par un bruit doux raccordable (bords irréguliers)."""
    return (xx + amp * bruit(graine, beta, n=n)) % n, (yy + amp * bruit(graine + 1, beta, n=n)) % n


def voronoi(pts, xx, yy, n=N, metrique=(1.0, 1.0)):
    """Voronoï raccordable. Renvoie (indice, d1, d2, dx, dy) : dx, dy = décalage jusqu'au germe le plus proche."""
    d1 = np.full(xx.shape, 1e9)
    d2 = np.full(xx.shape, 1e9)
    idx = np.zeros(xx.shape, int)
    ddx = np.zeros(xx.shape)
    ddy = np.zeros(xx.shape)
    for i, (px, py) in enumerate(pts):
        dx = xx - px
        dx = (dx + n / 2) % n - n / 2
        dy = yy - py
        dy = (dy + n / 2) % n - n / 2
        d = np.sqrt((dx * metrique[0]) ** 2 + (dy * metrique[1]) ** 2)
        pp = d < d1
        d2 = np.where(pp, d1, np.minimum(d2, d))
        idx = np.where(pp, i, idx)
        ddx = np.where(pp, dx, ddx)
        ddy = np.where(pp, dy, ddy)
        d1 = np.where(pp, d, d1)
    return idx, d1, d2, ddx, ddy


def germes(nb, graine, n=N, ecart=None):
    """Germes répartis (tirage avec distance minimale) pour des cellules de tailles régulières."""
    rng = np.random.default_rng(graine)
    ecart = ecart or n / np.sqrt(nb) * 0.62
    pts = []
    essais = 0
    while len(pts) < nb and essais < nb * 400:
        essais += 1
        p = rng.random(2) * n
        ok = True
        for q in pts:
            d = np.abs(p - q)
            d = np.minimum(d, n - d)
            if np.hypot(*d) < ecart:
                ok = False
                break
        if ok:
            pts.append(p)
    return np.array(pts)


# ---------------------------------------------------------------------------------------------- éclairage

def normales(h):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def ombrage(h, contraste=1.0, ao=(3.0, 0.0), cavite=0.0):
    """Facteur d'éclairage (≈1 sur le plat) d'une carte de hauteur en pixels."""
    n = normales(h)
    d = np.clip(np.einsum("ijk,k->ij", n, LUMIERE), 0, 1)
    s = 1.0 + (d - LUMIERE[2]) * 0.95 * contraste
    if ao[1] > 0:  # occlusion : plus bas que le voisinage = plus sombre
        creux = np.clip(flou(h, ao[0]) - h, 0, None)
        s *= 1.0 - np.clip(creux * ao[1], 0, 0.75)
    if cavite > 0:  # finesse : creux d'un ou deux pixels
        c = np.clip(flou(h, 1.0) - h, 0, None)
        s *= 1.0 - np.clip(c * cavite, 0, 0.5)
    return s


def ombre_portee(h, longueur=6, force=0.05):
    """Ombre douce portée par le relief dans la direction opposée à la lumière."""
    v = np.array([-LUMIERE[0], -LUMIERE[1]])
    v = v / np.linalg.norm(v)
    ombre = np.zeros_like(h)
    for k in range(1, longueur + 1):
        dec = np.roll(np.roll(h, int(round(v[1] * k)), 0), int(round(v[0] * k)), 1)
        ombre = np.maximum(ombre, dec - h - k * 0.6)
    return 1.0 - np.clip(flou(ombre, 0.8) * force, 0, 0.55)


# ---------------------------------------------------------------------------------------------- couleurs

def teinter(base, *variations):
    """base : couleur RGB ou carte (N,N,3) ; variations : (carte, couleur cible, force) mélangées tour à tour."""
    c = np.broadcast_to(base, (N, N, 3)).astype(float).copy() if np.ndim(base) == 1 else base.astype(float).copy()
    for carte, cible, force in variations:
        t = np.clip(carte * force, 0, 1)[..., None]
        c = c * (1 - t) + np.asarray(cible, float) * t
    return c


def valeur(c, carte, force):
    """Module la luminosité (carte centrée) : grain, marbrures."""
    return c * (1.0 + force * carte)[..., None]


def image(rgb, alpha=None):
    a = np.clip(rgb, 0, 1)
    out = (a * 255 + 0.5).astype(np.uint8)
    if alpha is None:
        return Image.fromarray(out, "RGB").convert("RGBA")
    al = (np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)
    return Image.fromarray(np.dstack([out, al]), "RGBA")


def gris(rgb):
    """Version en niveaux de gris (pour les textures teintées par le biome : herbe, feuillage)."""
    return rgb @ np.array([0.299, 0.587, 0.114])
