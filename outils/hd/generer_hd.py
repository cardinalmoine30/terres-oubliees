#!/usr/bin/env python3
"""Remplace les textures du mod par leurs versions HD en pixel art (objets et blocs 128×128, entités ×4).

Usage :  python3 outils/hd/generer_hd.py <racine du dépôt>
À lancer après outils/generer_ressources.py (qui crée les modèles et les textures de base 16×16).
S'arrête en erreur si une texture du mod n'a pas de version HD.
"""
import sys
from pathlib import Path

import blocs
import objets
import portes


def main(racine: Path):
    tex = racine / "src/main/resources/assets/terresoubliees/textures"
    faits, manquants = 0, []
    cat_o = objets.catalogue()
    for f in sorted((tex / "item").glob("*.png")):
        if f.stem in cat_o:
            fn, *args = cat_o[f.stem]
            fn(*args).save(f)
            faits += 1
        else:
            manquants.append(f"item/{f.stem}")
    cat_b = blocs.catalogue()
    for f in sorted((tex / "block").glob("*.png")):
        if f.stem in cat_b:
            fn, *args = cat_b[f.stem]
            fn(*args).save(f)
            faits += 1
        else:
            manquants.append(f"block/{f.stem}")
    portes.habitant().save(tex / "entity/habitant.png")
    for m in ("bronze", "acier"):
        corps, jambes = portes.armure(m)
        corps.save(tex / "entity/equipment/humanoid" / f"{m}.png")
        jambes.save(tex / "entity/equipment/humanoid_leggings" / f"{m}.png")
    print(f"{faits} textures HD écrites, plus l'habitant et 2 armures portées")
    if manquants:
        sys.exit("Sans version HD : " + ", ".join(manquants))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
