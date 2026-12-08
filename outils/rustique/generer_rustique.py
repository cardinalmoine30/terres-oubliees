#!/usr/bin/env python3
"""Textures « rustiques » 128×128 : blocs du mod, et pack intégré pour les blocs de Minecraft.

Usage :  python3 outils/rustique/generer_rustique.py <racine du dépôt>
À lancer après outils/generer_ressources.py et outils/generer_monde.py.
- assets/terresoubliees/textures/block : tous les blocs du mod (erreur si un bloc n'a pas de recette) ;
- assets/terresoubliees/textures/item, entity : objets et armures portées ;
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
sys.path.insert(0, str(ICI.parent / "armures"))

import mod_blocs  # noqa: E402
import pack_vanilla  # noqa: E402
from base import image, N  # noqa: E402
import pixel  # noqa: E402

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
        sauver(pixel.bloc(vers_image(fn())), dossier / f"{nom}.png")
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
        sauver(pixel.bloc(vers_image(r)), dossier / f"{nom}.png")
    mcmeta = {"pack": {"description": "Les Terres Oubliées : blocs de Minecraft en style rustique (32×32)",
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
    """Objets (style réaliste), armures en volume (modèles GeckoLib) et armures portées."""
    import objets_reels as O
    import icones
    import donnees
    import modeles
    assets = racine / "src/main/resources/assets/terresoubliees"
    tex = assets / "textures"
    cat = dict(O.catalogue())
    cat.update(icones.catalogue())
    for nom, (fn, *args) in cat.items():
        r = fn(*args)
        sauver(pixel.objet(r if isinstance(r, Image.Image) else vers_image(r)), tex / "item" / f"{nom}.png")
    manquants = []
    for m in (assets / "models/item").glob("*.json"):
        for v in json.loads(m.read_text()).get("textures", {}).values():
            if v.startswith("terresoubliees:item/") and not (tex / f"{v.split(':', 1)[1]}.png").exists():
                manquants.append(v)
    if manquants:
        sys.exit("Objets sans texture : " + ", ".join(sorted(manquants)))
    # armures en volume : un modèle et une texture par set
    for ident, s in donnees.SETS.items():
        g, im, _ = modeles.construire(ident, s)
        chemin = assets / "geckolib/models/item/armure" / f"{ident}.geo.json"
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(json.dumps(g, indent=1) + "\n", encoding="utf-8")
        sauver(pixel.moitie(im), tex / "item/armure" / f"{ident}.png")
    import interface
    for nom, fn in interface.catalogue().items():
        sauver(pixel.moitie(fn(), 48), tex / "gui" / f"{nom}.png")
    # La texture de l'habitant (une par métier et par apparence) est produite par outils/habitants.py.
    for m in ("bronze", "acier"):
        corps, jambes = O.armure(m)
        sauver(pixel.moitie(corps), tex / "entity/equipment/humanoid" / f"{m}.png")
        sauver(pixel.moitie(jambes), tex / "entity/equipment/humanoid_leggings" / f"{m}.png")
    return len(cat)


def armures_minecraft(racine: Path):
    """Armures de Minecraft repeintes dans le pack (icônes et textures portées)."""
    import icones
    pack = racine / "src/main/resources/resourcepacks/rustique/assets/minecraft/textures"
    noms = set((ICI / "noms_vanilla_objets.txt").read_text().split())
    n = 0
    for rel, im in icones.pack_vanilla().items():
        if rel.startswith("item/") and rel[5:-4] not in noms:
            sys.exit(f"Objet absent de Minecraft 26.3 : {rel}")
        sauver(pixel.objet(im) if rel.startswith("item/") else pixel.moitie(im), pack / rel)
        n += 1
    return n


def main(racine: Path):
    a = blocs_du_mod(racine)
    b = pack_minecraft(racine)
    c = objets_et_entites(racine)
    d = armures_minecraft(racine)
    print(f"{a} textures de blocs du mod, {b} + {d} textures du pack Minecraft, {c} objets, 17 armures en volume")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
