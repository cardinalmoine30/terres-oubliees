"""Passage en pixel art net : réduction par moyenne de zones, netteté, palette limitée sans tramage.

Toutes les textures sont peintes en grand (128 px par bloc, 4 px par texel…) puis réduites ici :
c'est ce qui donne l'aspect « Minecraft » en 32×32 (pixels nets, couleurs franches)."""
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from scipy import ndimage


def _remplir_transparent(rgb, a):
    """Donne aux pixels transparents la couleur du pixel opaque le plus proche (palette non polluée)."""
    if a.all() or not a.any():
        return rgb
    idx = ndimage.distance_transform_edt(~a, return_distances=False, return_indices=True)
    return rgb[idx[0], idx[1]]


def reduire(img: Image.Image, largeur: int, hauteur: int = None, couleurs: int = 20, contraste: float = 1.12,
            nettete: bool = True) -> Image.Image:
    hauteur = hauteur or round(img.height * largeur / img.width)
    img = img.convert("RGBA")
    if nettete:
        img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=2))
    petit = img.resize((largeur, hauteur), Image.BOX)
    arr = np.asarray(petit).astype(np.uint8)
    opaque = arr[..., 3] >= 128
    rgb = _remplir_transparent(arr[..., :3], opaque)
    im = Image.fromarray(rgb, "RGB")
    if contraste != 1.0:
        im = ImageEnhance.Contrast(im).enhance(contraste)
    pal = im.quantize(colors=couleurs, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    out = np.dstack([np.asarray(pal), np.where(opaque, 255, 0).astype(np.uint8)])
    return Image.fromarray(out, "RGBA")


def bloc(img):
    return reduire(img, 32, 32, couleurs=22)


def objet(img):
    return reduire(img, 32, 32, couleurs=16, contraste=1.15)


def moitie(img, couleurs=32):
    return reduire(img, img.width // 2, img.height // 2, couleurs=couleurs, contraste=1.08)
