#!/usr/bin/env python3
"""Textures « rustiques » 128×128 : blocs du mod, et pack intégré pour les blocs de Minecraft.

Usage :  python3 outils/rustique/generer_rustique.py <racine du dépôt>
À lancer après outils/generer_ressources.py et outils/generer_monde.py.
- assets/terresoubliees/textures/block : tous les blocs du mod (erreur si un bloc n'a pas de recette) ;
- assets/terresoubliees/textures/item, entity : objets, armures portées et habitant ;
- resourcepacks/rustique : pack intégré (activé au premier lancement) qui habille les blocs de Minecraft.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parent / "hd"))

import mod_blocs  # noqa: E402
import pack_vanilla  # noqa: E402
from base import image, N  # noqa: E402

FORMAT_PACK = 97  # format des packs de ressources de Minecraft 26.3 (version.json : resource_major)


def vers_image(r):
    if isinstance(r, tuple):
        return image(*r)
    return image(r)


def sauver(img: Image.Image, chemin: Path):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.save(chemin, optimize=True)


def blocs_du_mod(racine: Path):
    assets = racine / "src/main/resources/assets/terresoubliees"
    dossier = assets / "textures/block"
    cat = mod_blocs.catalogue()
    for nom, fn in cat.items():
        sauver(vers_image(fn()), dossier / f"{nom}.png")
    inconnues = sorted(f.stem for f in dossier.glob("*.png") if f.stem not in cat)
    if inconnues:
        sys.exit("Textures de blocs sans recette rustique : " + ", ".join(inconnues))
    manquantes = set()
    for m in (assets / "models/block").glob("*.json"):
        for v in json.loads(m.read_text()).get("textures", {}).values():
            if v.startswith("terresoubliees:block/") and not (dossier / f"{v.split('/', 1)[1]}.png").exists():
                manquantes.add(v)
    if manquantes:
        sys.exit("Textures utilisées par les modèles mais absentes : " + ", ".join(sorted(manquantes)))
    return len(cat)


def pack_minecraft(racine: Path):
    pack = racine / "src/main/resources/resourcepacks/rustique"
    noms = set((ICI / "noms_vanilla.txt").read_text().split())
    cat = pack_vanilla.catalogue()
    inconnus = sorted(n for n in cat if n not in noms)
    if inconnus:
        sys.exit("Textures absentes de Minecraft 26.3 : " + ", ".join(inconnus))
    dossier = pack / "assets/minecraft/textures/block"
    for f in dossier.glob("*.png"):
        if f.stem not in cat:
            f.unlink()
    rendus = {}
    for nom, fn in cat.items():
        r = fn()
        rendus[nom] = r
        sauver(vers_image(r), dossier / f"{nom}.png")
    mcmeta = {"pack": {"description": "Les Terres Oubliées : blocs de Minecraft en style rustique (128×128)",
                       "min_format": FORMAT_PACK, "max_format": FORMAT_PACK + 50}}
    (pack / "pack.mcmeta").write_text(json.dumps(mcmeta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # icône : quatre matières du pack
    icone = Image.new("RGBA", (N, N))
    quarts = [mod_blocs.CONSTRUCTION["colombage_croix"](), rendus["cobblestone"],
              mod_blocs.CONSTRUCTION["bardeaux"](), rendus["oak_planks"]]
    for i, q in enumerate(quarts):
        icone.paste(image(q).resize((N // 2, N // 2), Image.LANCZOS), ((i % 2) * N // 2, (i // 2) * N // 2))
    sauver(icone, pack / "pack.png")
    return len(cat)


def objets_et_entites(racine: Path):
    """Objets, armures portées et habitant (module objets réaliste si présent, sinon pixel art HD)."""
    tex = racine / "src/main/resources/assets/terresoubliees/textures"
    try:
        import objets_reels as O  # noqa: E402
        cat = O.catalogue()
        portes = O
    except ImportError:
        import objets as O  # noqa: E402
        import portes  # noqa: E402
        cat = O.catalogue()
    manquants = []
    for f in sorted((tex / "item").glob("*.png")):
        if f.stem in cat:
            fn, *args = cat[f.stem]
            r = fn(*args)
            sauver(r if isinstance(r, Image.Image) else vers_image(r), f)
        else:
            manquants.append(f.stem)
    if manquants:
        sys.exit("Objets sans texture : " + ", ".join(manquants))
    portes.habitant().save(tex / "entity/habitant.png")
    for m in ("bronze", "acier"):
        corps, jambes = portes.armure(m)
        corps.save(tex / "entity/equipment/humanoid" / f"{m}.png")
        jambes.save(tex / "entity/equipment/humanoid_leggings" / f"{m}.png")
    return len(cat)


def main(racine: Path):
    a = blocs_du_mod(racine)
    b = pack_minecraft(racine)
    c = objets_et_entites(racine)
    print(f"{a} textures de blocs du mod, {b} textures du pack Minecraft, {c} objets")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
