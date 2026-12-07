"""Maçonneries : appareils de pierres taillées ou de moellons, pavés arrondis."""
import numpy as np

from base import N, bruit, bande, deformer, grille, lisse, voronoi, germes


def _partage(rng, total, mini, maxi):
    """Découpe total en morceaux de mini..maxi (somme exacte)."""
    tailles = []
    reste = total
    while reste > 0:
        if reste <= maxi:
            if reste < mini and tailles:
                tailles[-1] += reste
            else:
                tailles.append(reste)
            break
        t = int(rng.integers(mini, maxi + 1))
        if reste - t < mini:
            t = reste - mini
        tailles.append(t)
        reste -= t
    return tailles


def facettes(graine, nb=70, force=0.22, adoucir=1.2):
    """Petites faces planes de taille (éclats du ciseau, cassures), arêtes adoucies."""
    from base import flou
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    pts = rng.random((nb, 2)) * N
    idx, d1, d2, dx, dy = voronoi(pts, xx, yy)
    pentes = rng.uniform(-force, force, (nb, 2))
    f = pentes[idx, 0] * dx + pentes[idx, 1] * dy
    f = f - flou(f, 6)  # garder les facettes, pas les marches
    return flou(f, adoucir)


def appareil(graine, hauteurs, largeurs, joint=2.6, joint_var=0.9, arrondi=(2.0, 7.0), biseau=(2.0, 5.0),
             deform=2.0, bombe=(4.0, 7.0)):
    """Mur de pierres en assises. hauteurs = (min, max) des assises, largeurs = (min, max) des pierres.
    Renvoie un dict : pierre (masque 0..1), id (n° de pierre), h (hauteur), bord (distance au joint),
    yloc (0 en haut de la pierre .. 1 en bas), nb (nombre de pierres)."""
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    wx, wy = deformer(xx, yy, deform, graine + 7)
    rangs = _partage(rng, N, *hauteurs)
    cum_r = np.concatenate([[0], np.cumsum(rangs)])
    r = np.clip(np.searchsorted(cum_r, wy, side="right") - 1, 0, len(rangs) - 1)

    sdf = np.zeros((N, N))
    ident = np.zeros((N, N), int)
    rayon = np.zeros((N, N))
    bis = np.zeros((N, N))
    bom = np.zeros((N, N))
    yloc = np.zeros((N, N))
    incl = np.zeros((N, N))
    compte = 0
    for i, hr in enumerate(rangs):
        m = r == i
        dec = rng.uniform(0, N)
        lg = _partage(rng, N, *largeurs)
        cum_l = np.concatenate([[0], np.cumsum(lg)])
        xl = (wx[m] - dec) % N
        s = np.clip(np.searchsorted(cum_l, xl, side="right") - 1, 0, len(lg) - 1)
        x0, x1 = cum_l[s], cum_l[s + 1]
        y0, y1 = cum_r[i], cum_r[i + 1]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
        rr = rng.uniform(*arrondi, len(lg))[s]
        qx = np.abs(xl - cx) - (hx - rr)
        qy = np.abs(wy[m] - cy) - (hy - rr)
        d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rr
        sdf[m] = d
        ident[m] = compte + s
        rayon[m] = rr
        bis[m] = rng.uniform(*biseau, len(lg))[s]
        bom[m] = rng.uniform(*bombe, len(lg))[s]
        yloc[m] = (wy[m] - y0) / (y1 - y0)
        p = rng.uniform(-0.11, 0.11, (len(lg), 2))
        incl[m] = p[s, 0] * (xl - cx) + p[s, 1] * (wy[m] - cy)
        compte += len(lg)

    jw = joint / 2 + joint_var * bande(graine + 3, 3, 12)
    interieur = -sdf - jw  # > 0 dans la pierre
    pierre = lisse(-0.6, 0.6, interieur)
    epaufrure = 1.5 * np.clip(bruit(graine + 4, 2.0), 0, None)  # arêtes ébréchées
    profil = lisse(0, bis + epaufrure, interieur)
    h_pierre = bom * (0.75 * profil + 0.25 * lisse(0, 22, interieur)) \
        + 1.3 * facettes(graine + 5, 90, 0.26, 1.0) + incl \
        + 1.1 * bruit(graine + 6, 2.2) + 0.22 * bruit(graine + 8, 1.4) + 0.06 * bruit(graine + 10, 0.8)
    h_joint = -2.5 + 0.5 * bruit(graine + 9, 1.0)
    h = np.where(interieur > 0, h_pierre, h_joint)
    return {"pierre": pierre, "id": ident, "h": h, "bord": interieur, "yloc": yloc, "nb": compte}


def paves(graine, nb=18, joint=3.0, bombe=6.0, aplatir=(1.0, 1.0)):
    """Pierres arrondies serrées (galets, pavés de rue)."""
    rng = np.random.default_rng(graine)
    xx, yy = grille()
    wx, wy = deformer(xx, yy, 2.5, graine + 1)
    pts = germes(nb, graine + 2)
    idx, d1, d2, dx, dy = voronoi(pts, wx, wy, metrique=aplatir)
    bord = (d2 - d1) / 2 - joint / 2 - 0.8 * bande(graine + 3, 3, 12)
    pierre = lisse(-0.6, 0.6, bord)
    taille = np.sqrt(N * N / nb) / 2
    dome = np.sqrt(np.clip(bord / (taille * 0.8), 0, 1))
    b = rng.uniform(0.7, 1.2, len(pts))[idx]
    h = np.where(bord > 0, bombe * b * dome + 0.7 * facettes(graine + 4, 90, 0.18) + 0.6 * bruit(graine + 5, 1.8)
                 + 0.1 * bruit(graine + 7, 0.9),
                 -2.5 + 0.6 * bruit(graine + 6, 0.8))
    return {"pierre": pierre, "id": idx, "h": h, "bord": bord, "nb": len(pts)}
