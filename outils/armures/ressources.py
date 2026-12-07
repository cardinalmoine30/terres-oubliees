"""Données de jeu des armures en volume : objets, recettes, tags, apparences, langues, animations GeckoLib."""
import json
from pathlib import Path

from donnees import BONUS, MOTIFS, MOTIFS_SIMPLES, NOMS_PIECES, PIECES, SETS

MODID = "terresoubliees"

# Accord des adjectifs : (masculin singulier, féminin singulier, masculin pluriel, féminin pluriel)
ADJECTIFS = {
    "glaciaire": ("glaciaire", "glaciaire", "glaciaires", "glaciaires"),
    "volcanique": ("volcanique", "volcanique", "volcaniques", "volcaniques"),
    "forestiere": ("forestier", "forestière", "forestiers", "forestières"),
    "marecageuse": ("marécageux", "marécageuse", "marécageux", "marécageuses"),
    "desertique": ("désertique", "désertique", "désertiques", "désertiques"),
    "cotiere": ("côtier", "côtière", "côtiers", "côtières"),
    "corrompue": ("corrompu", "corrompue", "corrompus", "corrompues"),
    "runique": ("runique", "runique", "runiques", "runiques"),
    "sacree": ("sacré", "sacrée", "sacrés", "sacrées"),
    "ancienne": ("ancien", "ancienne", "anciens", "anciennes"),
    "ultime": ("ultime", "ultime", "ultimes", "ultimes"),
}
# Genre et nombre des noms de pièces : 0 = m. sg., 1 = f. sg., 2 = m. pl., 3 = f. pl.
GENRES = {"Casque": 0, "Plastron": 0, "Jambières": 3, "Bottes": 3, "Capuche": 1, "Veste": 1, "Pantalon": 0,
          "Chapeau": 0, "Robe": 1, "Chausses": 3, "Souliers": 2}
TAGS = {"casque": "head_armor", "plastron": "chest_armor", "jambieres": "leg_armor", "bottes": "foot_armor"}


def ecrire(chemin: Path, donnees):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(donnees, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def nom_fr(ident, piece):
    s = SETS[ident]
    mot = NOMS_PIECES.get(ident, NOMS_PIECES["defaut"])[piece][0]
    if ident in ADJECTIFS:
        return f"{mot} {ADJECTIFS[ident][GENRES[mot]]}"
    return f"{mot} {s['de']}"


def nom_en(ident, piece):
    mot = NOMS_PIECES.get(ident, NOMS_PIECES["defaut"])[piece][1]
    return f"{SETS[ident]['en']} {mot}"


def generer(assets: Path, data: Path, rec: Path, lang_fr: dict, lang_en: dict, tags_mc_objet: dict, tags_mod_objet: dict):
    q = lambda x: f"{MODID}:{x}"  # noqa: E731
    for ident, s in SETS.items():
        m, e = s["recette"]
        for piece, _ in PIECES:
            o = f"{piece}_{ident}"
            ecrire(assets / "models/item" / f"{o}.json", {"parent": "minecraft:item/generated",
                                                           "textures": {"layer0": q(f"item/{o}")}})
            ecrire(assets / "items" / f"{o}.json", {"model": {"type": "minecraft:model", "model": q(f"item/{o}")}})
            cle = {"M": m}
            motif = MOTIFS_SIMPLES[piece]
            if e:
                cle["E"] = e
                motif = MOTIFS[piece]
            ecrire(rec / f"{o}.json", {"type": "minecraft:crafting_shaped", "category": "equipment",
                                       "pattern": motif, "key": cle, "result": {"id": q(o), "count": 1}})
            tags_mc_objet.setdefault(TAGS[piece], []).append(q(o))
            lang_fr[f"item.{MODID}.{o}"] = nom_fr(ident, piece)
            lang_en[f"item.{MODID}.{o}"] = nom_en(ident, piece)
        tags_mod_objet.setdefault(f"reparation_armure_{ident}", []).append(m)
        # l'armure portée est dessinée par GeckoLib : pas de couche plate de Minecraft
        ecrire(assets / "equipment" / f"{ident}.json", {"layers": {}})
        ecrire(assets / "geckolib/animations/item/armure" / f"{ident}.animation.json",
               {"format_version": "1.8.0", "animations": {}})
        lang_fr[f"armure.{MODID}.{ident}.bonus"] = "Set complet : " + BONUS[ident][0]
        lang_en[f"armure.{MODID}.{ident}.bonus"] = "Full set: " + BONUS[ident][1]
