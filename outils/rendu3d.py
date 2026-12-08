"""Rendu d'aperçu proche du jeu : perspective, ombrage directionnel de Minecraft (dessus 100 %, nord/sud 80 %,
est/ouest 60 %, dessous 50 %), occlusion ambiante aux coins des blocs, ciel et brume.

Sert à montrer les bâtiments et les créatures tels qu'on les verra en jeu (sans les ombres portées des shaders).
Les quadrilatères sont rastérisés par lancer de rayon par pixel (textures correctes en perspective) dans un tampon
de profondeur ; l'image est calculée en double résolution puis réduite (bords lissés, texels nets)."""
import math

import numpy as np
from PIL import Image

CIEL_HAUT = np.array([0.47, 0.65, 1.0])
CIEL_BAS = np.array([0.75, 0.85, 1.0])


def normaliser(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def ombrage_mc(n):
    """Ombrage directionnel de Minecraft, étendu aux normales obliques."""
    n = normaliser(n)
    haut = 1.0 if n[1] >= 0 else 0.5
    return 0.6 * n[0] ** 2 + 0.8 * n[2] ** 2 + haut * n[1] ** 2


class Rendu:
    def __init__(self, w, h, oeil, cible, fov=40.0, sur=2, brume=(60.0, 160.0), fond=True):
        self.W, self.H, self.s = w * sur, h * sur, sur
        self.oeil = np.array(oeil, float)
        avant = normaliser(np.array(cible, float) - self.oeil)
        droite = normaliser(np.cross(avant, [0, 1, 0]))
        haut = np.cross(droite, avant)
        self.av, self.dr, self.ht = avant, droite, haut
        self.f = 1.0 / math.tan(math.radians(fov) / 2)
        self.rgb = np.zeros((self.H, self.W, 3))
        if fond:
            g = np.linspace(0, 1, self.H)[:, None, None]
            self.rgb[:] = CIEL_HAUT * (1 - g) + CIEL_BAS * g
        self.a = np.zeros((self.H, self.W))
        self.z = np.full((self.H, self.W), np.inf)
        self.brume = brume
        # Rayons de chaque pixel (repère monde)
        ys, xs = np.mgrid[0:self.H, 0:self.W].astype(float) + 0.5
        asp = self.W / self.H
        px = (xs / self.W * 2 - 1) * asp / self.f
        py = (1 - ys / self.H * 2) / self.f
        self.ray = (avant[None, None] + px[..., None] * droite[None, None] + py[..., None] * haut[None, None])

    def proj(self, p):
        d = np.asarray(p, float) - self.oeil
        z = d @ self.av
        if z <= 0.05:
            return None
        x = (d @ self.dr) / z * self.f
        y = (d @ self.ht) / z * self.f
        asp = self.W / self.H
        return np.array([(x / asp + 1) / 2 * self.W, (1 - y) / 2 * self.H])

    def quad(self, p0, e1, e2, tex, uv=(0, 0, 1, 1), lum=1.0, double=False, coins=None, teinte=None):
        """Parallélogramme p0 + a·e1 + b·e2 (a, b dans [0, 1]) texturé par tex (tableau H×L×4 en 0..1).
        uv : rectangle de texture (u0, v0, u1, v1) parcouru par (a, b). coins : luminosité aux 4 coins
        (a,b) = (0,0), (1,0), (0,1), (1,1) pour l'occlusion ambiante."""
        p0, e1, e2 = (np.asarray(v, float) for v in (p0, e1, e2))
        n = np.cross(e2, e1)  # normale extérieure (a vers la droite, b vers le bas, vu de l'extérieur)
        centre = p0 + (e1 + e2) / 2
        if not double and (centre - self.oeil) @ n >= 0:
            return
        pts = [self.proj(p) for p in (p0, p0 + e1, p0 + e2, p0 + e1 + e2)]
        if any(p is None for p in pts):
            return
        pts = np.array(pts)
        x0, y0 = np.floor(pts.min(0)).astype(int)
        x1, y1 = np.ceil(pts.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.W - 1), min(y1, self.H - 1)
        if x1 < x0 or y1 < y0:
            return
        D = self.ray[y0:y1 + 1, x0:x1 + 1]
        dn = D @ n
        with np.errstate(divide="ignore", invalid="ignore"):
            t = ((p0 - self.oeil) @ n) / dn
        hit = self.oeil + t[..., None] * D - p0
        c2 = np.cross(e2, n)
        c1 = np.cross(n, e1)
        a = hit @ c2 / (e1 @ c2)
        b = hit @ c1 / (e2 @ c1)
        ok = (a >= 0) & (a < 1) & (b >= 0) & (b < 1) & (t > 0) & np.isfinite(t)
        if not ok.any():
            return
        th, tw = tex.shape[:2]
        u0, v0, u1, v1 = uv
        eu = 1e-7 if u1 < u0 else 0.0
        ev = 1e-7 if v1 < v0 else 0.0
        uu = np.mod(np.floor((u0 + (u1 - u0) * a) * tw - eu * tw).astype(int), tw)
        vv = np.mod(np.floor((v0 + (v1 - v0) * b) * th - ev * th).astype(int), th)
        texel = tex[vv, uu]
        ok &= texel[..., 3] > 0.5
        zone = self.z[y0:y1 + 1, x0:x1 + 1]
        ok &= t < zone
        if not ok.any():
            return
        couleur = texel[..., :3].copy()
        if teinte is not None:
            couleur = couleur * np.asarray(teinte)
        l = lum * ombrage_mc(n if (centre - self.oeil) @ n < 0 else -n)
        if coins is not None:
            c00, c10, c01, c11 = coins
            ao = (c00 * (1 - a) * (1 - b) + c10 * a * (1 - b) + c01 * (1 - a) * b + c11 * a * b)
            couleur = couleur * (l * ao)[..., None]
        else:
            couleur = couleur * l
        if self.brume:
            f = np.clip((t - self.brume[0]) / (self.brume[1] - self.brume[0]), 0, 0.85)[..., None]
            couleur = couleur * (1 - f) + CIEL_BAS * f
        self.rgb[y0:y1 + 1, x0:x1 + 1][ok] = couleur[ok]
        self.a[y0:y1 + 1, x0:x1 + 1][ok] = 1
        zone[ok] = t[ok]

    def boite(self, o, t, textures, uvs=None, lum=1.0, coins=None, teinte=None):
        """Pavé aligné sur les axes. textures : dict nord/sud/est/ouest/dessus/dessous → tableau (ou absent)."""
        x0, y0, z0 = o
        x1, y1, z1 = (o[i] + t[i] for i in range(3))
        F = {
            "nord": ((x1, y1, z0), (x0 - x1, 0, 0), (0, y0 - y1, 0)),
            "sud": ((x0, y1, z1), (x1 - x0, 0, 0), (0, y0 - y1, 0)),
            "est": ((x1, y1, z1), (0, 0, z0 - z1), (0, y0 - y1, 0)),
            "ouest": ((x0, y1, z0), (0, 0, z1 - z0), (0, y0 - y1, 0)),
            "dessus": ((x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0)),
            "dessous": ((x0, y0, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1)),
        }
        for nom, (p0, e1, e2) in F.items():
            tex = textures.get(nom)
            if tex is None:
                continue
            uv = (uvs or {}).get(nom, (0, 0, 1, 1))
            self.quad(p0, e1, e2, tex, uv, lum, coins=(coins or {}).get(nom), teinte=(teinte or {}).get(nom))

    def image(self, taille=None):
        im = Image.fromarray((np.clip(self.rgb, 0, 1) * 255).astype(np.uint8), "RGB")
        im = im.resize((self.W // self.s, self.H // self.s), Image.LANCZOS)
        if taille:
            im = im.resize(taille, Image.LANCZOS)
        return im


def charger(chemin):
    return np.asarray(Image.open(chemin).convert("RGBA")).astype(float) / 255
