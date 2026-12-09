"""Bâtiments des Terres Oubliées, dessinés bloc par bloc avec batisseur.Grille.

- Plans de construction du village (bâtis par le maçon) : maison à colombages, grange, tour de guet.
- Structures d'Eldoria (génération du monde) : tour de guet en ruine, cercle de pierres, campement abandonné.

Style visé : celui des villages des mods populaires (MineColonies) — rez-de-chaussée de pierre, étage à colombages
en encorbellement, toits pentus de bardeaux, volets, lanternes, jardinières, cheminées qui fument."""
import math
import random

from batisseur import Grille, etat

M = "terresoubliees:"
MOELLONS = M + "moellons"
MOUSSUS = M + "moellons_moussus"
TORCHIS = M + "torchis"
COLOMBAGE = M + "colombage"
CROIX = M + "colombage_croix"
DIAGONALE = M + "colombage_diagonale"
PLANCHER = "minecraft:spruce_planks"
VIDE = Grille.VIDE


def poutre(axe="y"):
    """Poutre de charpente du mod (chêne sombre, comme les colombages), orientable comme une bûche."""
    return etat(M + "poutre", axis=axe)


def escalier(nom, facing, half="bottom"):
    if ":" not in nom:
        nom = "minecraft:" + nom
    return etat(nom, facing=facing, half=half, shape="straight", waterlogged="false")


def bardeau(facing, half="bottom"):
    return escalier(M + "bardeaux_escalier", facing, half)


def dalle(nom, type_="bottom"):
    if ":" not in nom:
        nom = "minecraft:" + nom
    return etat(nom, type=type_, waterlogged="false")


def vitre(axe):
    """Vitre posée dans un mur orienté selon l'axe (x : mur avant/arrière, z : mur de côté)."""
    if axe == "x":
        return etat("glass_pane", east="true", west="true", north="false", south="false", waterlogged="false")
    return etat("glass_pane", east="false", west="false", north="true", south="true", waterlogged="false")


def barreaux(axe):
    if axe == "x":
        return etat("iron_bars", east="true", west="true", north="false", south="false", waterlogged="false")
    return etat("iron_bars", east="false", west="false", north="true", south="true", waterlogged="false")


def trappe(facing, ouverte=True, half="bottom", bois="spruce"):
    return etat(f"{bois}_trapdoor", facing=facing, half=half, open="true" if ouverte else "false", powered="false",
                waterlogged="false")


def lanterne(suspendue=True):
    return etat("lantern", hanging="true" if suspendue else "false", waterlogged="false")


def torche_murale(facing):
    return etat("wall_torch", facing=facing)


def barriere(bois="spruce", **cotes):
    p = {d: "false" for d in ("north", "east", "south", "west")}
    p.update({k: "true" for k, v in cotes.items() if v})
    return etat(f"{bois}_fence", waterlogged="false", **p)


def porte(g, x, y, z, facing="north", bois="spruce", hinge="left"):
    for half, dy in (("lower", 0), ("upper", 1)):
        g.pose(x, y + dy, z, etat(f"{bois}_door", facing=facing, half=half, hinge=hinge, open="false", powered="false"))


def lit(g, x, y, z, facing="north", couleur="red"):
    """Lit dont la tête est en (x, y, z) et le pied derrière (du côté opposé à facing)."""
    dx, dz = {"north": (0, 1), "south": (0, -1), "east": (-1, 0), "west": (1, 0)}[facing]
    g.pose(x, y, z, etat(f"{couleur}_bed", facing=facing, part="head", occupied="false"))
    g.pose(x + dx, y, z + dz, etat(f"{couleur}_bed", facing=facing, part="foot", occupied="false"))


def toit_pignon(g, x0, x1, z0, z1, y, pignon=lambda x, e: TORCHIS, debord=1, vider=True):
    """Toit à deux pans à 45° (faîte selon z) au-dessus des murs x0..x1, pignons en z0 et z1, débord de rive
    souligné par des escaliers renversés."""
    etage = 0
    while True:
        gx, dx = x0 - debord + etage, x1 + debord - etage
        if gx > dx:
            break
        if gx == dx:
            for z in range(z0 - debord, z1 + debord + 1):
                g.pose(gx, y + etage, z, dalle(M + "bardeaux_dalle"))
            break
        for z in range(z0 - debord, z1 + debord + 1):
            g.pose(gx, y + etage, z, bardeau("east"))
            g.pose(dx, y + etage, z, bardeau("west"))
        if etage > 0:
            for z in (z0 - debord, z1 + debord):
                for x, f in ((gx, "west"), (dx, "east")):
                    if (x, y + etage - 1, z) not in g.b:
                        g.pose(x, y + etage - 1, z, bardeau(f, "top"))
        for x in range(gx + 1, dx):
            for z in (z0, z1):
                if x0 <= x <= x1:
                    g.pose(x, y + etage, z, pignon(x, etage))
            if vider and x0 < x < x1:
                for z in range(z0 + 1, z1):
                    g.pose(x, y + etage, z, VIDE)
        etage += 1
    return etage


def fleurs(g, xs, z, y, graine):
    rng = random.Random(graine)
    for x in xs:
        g.pose(x, y - 1, z, "minecraft:dirt")
        g.pose(x, y, z, rng.choice(["minecraft:poppy", "minecraft:dandelion", "minecraft:cornflower",
                                    "minecraft:oxeye_daisy", "minecraft:poppy"]))


# ============================================================================================ maison à colombages

def maison():
    """Maison à colombages pour deux familles : rez-de-chaussée de pierre, étage en encorbellement, cheminée qui
    fume, volets, lanternes et fleurs. 9 × 7 au sol, 9 × 9 à l'étage."""
    g = Grille("chaumiere")
    X0, X1, Z0, Z1 = 0, 8, 0, 6
    E0, E1 = Z0 - 1, Z1 + 1
    # Sol et rez-de-chaussée de pierre
    g.boite(X0, 0, Z0, X1, 0, Z1, MOELLONS)
    g.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, PLANCHER)
    g.vider(X0 + 1, 1, Z0 + 1, X1 - 1, 3, Z1 - 1)
    g.murs(X0, Z0, X1, Z1, 1, 3, MOELLONS)
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        for y in range(1, 4):
            g.pose(x, y, z, poutre())
    porte(g, 4, 1, Z1, "north")
    g.pose(4, 3, Z1, poutre("x"))
    for x in (2, 6):
        g.pose(x, 2, Z1, vitre("x"))
        g.pose(x - 1, 2, Z1 + 1, trappe("south"))
        g.pose(x + 1, 2, Z1 + 1, trappe("south"))
        g.pose(x, 2, Z0, vitre("x"))
    g.pose(X0, 2, 3, vitre("z"))
    g.pose(X1, 2, 3, vitre("z"))
    # Plancher de l'étage : solives apparentes en façade, corbeaux sous l'encorbellement
    for x in range(X0, X1 + 1):
        for z in range(E0, E1 + 1):
            if z in (E0, E1):
                g.pose(x, 4, z, poutre("z") if x % 2 == 0 else PLANCHER)
            elif x in (X0, X1):
                g.pose(x, 4, z, poutre("z"))
            else:
                g.pose(x, 4, z, PLANCHER)
    for x in (X0, X1):
        g.pose(x, 3, E1, escalier("dark_oak_stairs", "north", "top"))
        g.pose(x, 3, E0, escalier("dark_oak_stairs", "south", "top"))
    # Échelle vers l'étage
    for y in range(1, 5):
        g.pose(1, y, 1, etat("ladder", facing="south", waterlogged="false"))
    # Étage à colombages
    g.vider(X0 + 1, 5, E0 + 1, X1 - 1, 7, E1 - 1)
    for y in (5, 6, 7):
        for x in range(X0, X1 + 1):
            for z in (E0, E1):
                if x in (X0, X1, 4):
                    b = poutre()
                elif y == 6 and x in (2, 6):
                    b = vitre("x")
                elif y == 6:
                    b = TORCHIS
                elif x in (1, 7):
                    b = DIAGONALE if y == 5 else TORCHIS
                else:
                    b = CROIX if y == 5 else COLOMBAGE
                g.pose(x, y, z, b)
        for z in range(E0 + 1, E1):
            for x in (X0, X1):
                if y == 6 and z in (1, 5):
                    b = vitre("z")
                elif z == 3:
                    b = poutre()
                else:
                    b = CROIX if y == 5 and z in (2, 4) else TORCHIS
                g.pose(x, y, z, b)
    for x in (2, 6):  # appuis de fenêtre de l'étage
        g.pose(x, 5, E1 + 1, trappe("south", ouverte=False, half="top"))
    # Toit et pignons à colombages, petite fenêtre en haut du pignon avant

    def pignon(x, e):
        if e == 0:
            return poutre("x")
        if e == 2 and x == 4:
            return vitre("x")
        if x == 4:
            return poutre()
        return DIAGONALE if (e == 1 and x in (2, 6)) else TORCHIS
    toit_pignon(g, X0, X1, E0, E1, 8, pignon)
    # Lucarnes à colombages sur les deux pans du toit, au droit du mur
    for cote in (1, -1):
        mx = (lambda x: x) if cote == 1 else (lambda x: X1 - x)
        for y, (a, b, c) in ((8, (poutre(), vitre("z"), poutre())), (9, (CROIX, vitre("z"), CROIX))):
            g.pose(mx(9), y, 2, a)
            g.pose(mx(9), y, 3, b)
            g.pose(mx(9), y, 4, c)
            for x in (7, 8):
                g.pose(mx(x), y, 2, TORCHIS)
                g.pose(mx(x), y, 4, TORCHIS)
                g.pose(mx(x), y, 3, VIDE)
        for x in (7, 8, 9, 10):
            g.pose(mx(x), 10, 2, bardeau("south"))
            g.pose(mx(x), 10, 3, M + "bardeaux")
            g.pose(mx(x), 10, 4, bardeau("north"))
            g.pose(mx(x), 11, 3, dalle(M + "bardeaux_dalle"))
        g.pose(mx(10), 9, 2, bardeau("north", "top"))
        g.pose(mx(10), 9, 4, bardeau("south", "top"))
    # Cheminée de pierre contre le pignon arrière, feu de camp au sommet (la fumée monte)
    for y in range(0, 14):
        g.pose(6, y, E0 - 1, MOELLONS)
    g.pose(6, 14, E0 - 1, etat("campfire", facing="north", lit="true", signal_fire="false", waterlogged="false"))
    # Lanternes sous l'encorbellement, chemin et fleurs devant
    g.pose(3, 3, E1, lanterne())
    g.pose(5, 3, E1, lanterne())
    g.pose(4, 0, Z1 + 1, MOELLONS)
    g.pose(4, 0, Z1 + 2, MOELLONS)
    fleurs(g, (1, 2, 3, 5, 6, 7), Z1 + 1, 1, 11)
    # Mobilier
    g.pose(7, 1, 1, "minecraft:crafting_table")
    g.pose(7, 1, 2, etat("barrel", facing="up", open="false"))
    g.pose(6, 1, 1, etat("smoker", facing="south", lit="false"))
    g.pose(4, 2, 1, torche_murale("south"))
    lit(g, 3, 5, 1, "north")
    lit(g, 6, 5, 1, "north")
    g.pose(4, 6, 1, torche_murale("south"))
    return g.plan((4, 1, Z1), "Maison à colombages", "Timber-framed house", {"logement": 2})


# ============================================================================================ grange

def grange():
    """Grange de pierre et de bois (9 × 11) : grand portail, porte de fenil, poutre de levage, fenil et réserves ;
    les habitants y mangent deux fois moins vite."""
    g = Grille("grenier")
    X0, X1, Z0, Z1 = 0, 8, 0, 10
    g.boite(X0, 0, Z0, X1, 0, Z1, MOELLONS)
    g.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, "minecraft:coarse_dirt")
    g.vider(X0 + 1, 1, Z0 + 1, X1 - 1, 6, Z1 - 1)
    g.murs(X0, Z0, X1, Z1, 1, 2, MOELLONS)
    planche = etat("stripped_oak_log", axis="y")  # bardage de planches verticales, clair
    bardage = lambda i: poutre() if i % 4 == 0 else planche  # noqa: E731
    for y in (3, 4, 5):
        for x in range(X0, X1 + 1):
            for z in (Z0, Z1):
                g.pose(x, y, z, bardage(x))
        for z in range(Z0, Z1 + 1):
            for x in (X0, X1):
                g.pose(x, y, z, bardage(z + 1) if z not in (Z0, Z1) else poutre())
    for x in range(X0, X1 + 1):
        g.pose(x, 6, Z0, poutre("x"))
        g.pose(x, 6, Z1, poutre("x"))
    for z in range(Z0, Z1 + 1):
        g.pose(X0, 6, z, poutre("z"))
        g.pose(X1, 6, z, poutre("z"))
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1), (X0, 5), (X1, 5)):
        for y in range(1, 6):
            g.pose(x, y, z, poutre())
    # Grand portail (3 de large) encadré de poutres, vantaux ouverts, porte de fenil et poutre de levage
    for x in (3, 4, 5):
        for y in (1, 2, 3):
            g.pose(x, y, Z1, VIDE)
    for x in (2, 6):
        for y in (1, 2, 3, 4):
            g.pose(x, y, Z1, poutre())
    for x in (3, 4, 5):
        g.pose(x, 4, Z1, poutre("x"))
    for y in (1, 2, 3):
        g.pose(1, y, Z1 + 1, trappe("south"))
        g.pose(7, y, Z1 + 1, trappe("south"))
    g.pose(4, 5, Z1, trappe("north"))
    for z in (Z1 + 1, Z1 + 2):
        g.pose(4, 8, z, poutre("z"))
    g.pose(4, 7, Z1 + 2, lanterne())
    for z in (2, 8):
        g.pose(X0, 4, z, trappe("west"))
        g.pose(X1, 4, z, trappe("east"))
    toit_pignon(g, X0, X1, Z0, Z1, 7, lambda x, e: poutre("x") if e == 0 else (poutre() if x == 4 else planche))
    # Appentis à bois contre le flanc est : toit en pente, poteaux, bûches empilées
    for z in range(2, 9):
        g.pose(X1 + 1, 4, z, bardeau("west"))
        g.pose(X1 + 2, 3, z, bardeau("west"))
        g.pose(X1 + 3, 2, z, bardeau("west")) if False else None
    for z in (2, 8):
        for y in (1, 2):
            g.pose(X1 + 2, y, z, poutre())
    for z in range(3, 8):
        for y in (1, 2):
            if (z + y) % 5:
                g.pose(X1 + 1, y, z, etat("spruce_log", axis="z"))
    g.pose(X1 + 2, 1, 5, etat("barrel", facing="up", open="false"))
    # Fenil (demi-étage) et réserves
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, 4):
            g.pose(x, 4, z, dalle("spruce_slab", "top"))
    for x, z in ((1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (6, 1), (7, 1), (7, 2)):
        g.pose(x, 5, z, etat("hay_block", axis="y"))
    for x, z in ((1, 1), (2, 1), (1, 2), (7, 1), (7, 2), (6, 1)):
        g.pose(x, 1, z, etat("hay_block", axis="y"))
    for z in (5, 6, 7):
        g.pose(7, 1, z, etat("barrel", facing="up", open="false"))
    g.pose(1, 1, 6, etat("composter", level="0"))
    g.pose(2, 3, Z0 + 1, torche_murale("south"))
    for y in range(1, 5):
        g.pose(4, y, 1, etat("ladder", facing="south", waterlogged="false"))
    # Bottes de foin contre la façade
    for x, y in ((8, 1), (9, 1), (9, 2)):
        g.pose(x + 1, y, Z1 - 1, etat("hay_block", axis="z"))
    return g.plan((4, 1, Z1), "Grange", "Barn", {"grenier": 1})


# ============================================================================================ tour de guet

def tour():
    """Tour de guet de pierre (5 × 5) à base talutée, archères, hourd de bois en encorbellement, garde-corps et
    toit pointu de bardeaux."""
    g = Grille("tour_de_guet")
    X0, X1, Z0, Z1 = 0, 4, 0, 4
    H = 10
    g.boite(X0, 0, Z0, X1, 0, Z1, MOELLONS)
    g.vider(X0 + 1, 1, Z0 + 1, X1 - 1, H, Z1 - 1)
    for y in range(1, H + 1):
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                if x in (X0, X1) or z in (Z0, Z1):
                    g.pose(x, y, z, MOUSSUS if y <= 2 and (x + z + y) % 3 == 0 else MOELLONS)
    for x in range(X0, X1 + 1):  # talus
        g.pose(x, 1, Z0 - 1, escalier(M + "moellons_escalier", "south"))
        if x != 2:
            g.pose(x, 1, Z1 + 1, escalier(M + "moellons_escalier", "north"))
    for z in range(Z0, Z1 + 1):
        g.pose(X0 - 1, 1, z, escalier(M + "moellons_escalier", "east"))
        g.pose(X1 + 1, 1, z, escalier(M + "moellons_escalier", "west"))
    porte(g, 2, 1, Z1, "north")
    g.pose(2, 3, Z1, poutre("x"))
    for y in (4, 7):  # archères
        g.pose(2, y, Z0, barreaux("x"))
        g.pose(2, y, Z1, barreaux("x"))
        g.pose(X0, y, 2, barreaux("z"))
        g.pose(X1, y, 2, barreaux("z"))
    for y in range(1, H + 2):
        g.pose(2, y, 1, etat("ladder", facing="south", waterlogged="false"))
    g.pose(2, 3, 3, torche_murale("north"))
    g.pose(2, 7, 3, torche_murale("north"))
    # Hourd : plancher débordant de 1, corbeaux renversés en dessous
    Y = H + 1
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            bord_z = z in (Z0 - 1, Z1 + 1)
            bord_x = x in (X0 - 1, X1 + 1)
            g.pose(x, Y, z, poutre("x") if bord_z else (poutre("z") if bord_x else PLANCHER))
    g.pose(2, Y, 1, trappe("south", ouverte=False, half="top"))
    for x in range(X0, X1 + 1):
        g.pose(x, H, Z0 - 1, escalier("dark_oak_stairs", "south", "top"))
        g.pose(x, H, Z1 + 1, escalier("dark_oak_stairs", "north", "top"))
    for z in range(Z0, Z1 + 1):
        g.pose(X0 - 1, H, z, escalier("dark_oak_stairs", "east", "top"))
        g.pose(X1 + 1, H, z, escalier("dark_oak_stairs", "west", "top"))
    # Garde-corps, poteaux d'angle
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            bord_x = x in (X0 - 1, X1 + 1)
            bord_z = z in (Z0 - 1, Z1 + 1)
            if bord_x and bord_z:
                for y in range(Y + 1, Y + 4):
                    g.pose(x, y, z, poutre())
            elif bord_x:
                g.pose(x, Y + 1, z, barriere(north=True, south=True))
            elif bord_z:
                g.pose(x, Y + 1, z, barriere(east=True, west=True))
            else:
                for y in range(Y + 1, Y + 4):
                    g.pose(x, y, z, VIDE)
    for x in range(X0 - 1, X1 + 2):  # entrait sous le toit, qui porte la lanterne
        g.pose(x, Y + 4, 2, poutre("x"))
    g.pose(2, Y + 3, 2, lanterne())
    # Toit pointu (pyramide de bardeaux, débord de 1) et mât
    Yt = Y + 4
    for e in range(0, 6):
        a0, a1 = X0 - 2 + e, X1 + 2 - e
        if a0 > a1:
            break
        if a0 == a1:
            g.pose(a0, Yt + e, a0, M + "bardeaux")
            g.pose(a0, Yt + e + 1, a0, barriere())
            g.pose(a0, Yt + e + 2, a0, barriere())
            break
        for x in range(a0, a1 + 1):
            g.pose(x, Yt + e, a0, bardeau("south"))
            g.pose(x, Yt + e, a1, bardeau("north"))
        for z in range(a0 + 1, a1):
            g.pose(a0, Yt + e, z, bardeau("east"))
            g.pose(a1, Yt + e, z, bardeau("west"))
        for x in range(a0 + 1, a1):
            for z in range(a0 + 1, a1):
                g.pose(x, Yt + e, z, VIDE)
    for x in (X0 - 1, X1 + 1):
        for z in (Z0 - 1, Z1 + 1):
            g.pose(x, Yt - 1, z, poutre())
    g.pose(1, 1, Z1 + 2, lanterne(False)) if False else None
    return g.plan((2, 1, Z1), "Tour de guet", "Watchtower", {"defense": 1, "logement": 1})


# ============================================================================================ puits

def puits():
    """Puits couvert : margelle de pierre coiffée de dalles, deux poteaux, treuil en poutre qui dépasse, chaîne,
    toit de bardeaux à deux pans, lanterne, baquet et tonneau. Près du puits, les habitants blessés se soignent."""
    g = Grille("puits")
    for x in range(0, 5):
        for z in range(0, 5):
            g.pose(x, 0, z, MOELLONS if (x * 3 + z) % 4 else MOUSSUS)
    for y in (-2, -1, 0, 1):
        g.pose(2, y, 2, etat("water", level="0"))
    for x in range(1, 4):
        for z in range(1, 4):
            if (x, z) != (2, 2):
                g.pose(x, 1, z, MOELLONS if (x + z) % 2 else MOUSSUS)
                g.pose(x, 2, z, dalle(M + "moellons_dalle"))
    for x in (1, 3):
        for y in (2, 3, 4):
            g.pose(x, y, 2, poutre())
    for x in range(0, 5):
        g.pose(x, 5, 2, poutre("x"))
    g.pose(2, 4, 2, etat("iron_chain", axis="y", waterlogged="false"))
    g.pose(2, 3, 2, etat("iron_chain", axis="y", waterlogged="false"))
    for x in range(0, 5):
        g.pose(x, 4, 0, bardeau("south"))
        g.pose(x, 5, 1, bardeau("south"))
        g.pose(x, 4, 4, bardeau("north"))
        g.pose(x, 5, 3, bardeau("north"))
        g.pose(x, 6, 2, dalle(M + "bardeaux_dalle"))
    g.pose(0, 4, 2, lanterne())
    g.pose(4, 1, 4, etat("barrel", facing="up", open="false"))
    g.pose(0, 1, 4, etat("water_cauldron", level="3"))
    return g.plan((2, 1, 4), "Puits", "Well", {"puits": 1})


# ============================================================================================ forge

def forge():
    """Forge ouverte sur la rue : fonderie du mod et cheminée, enclume, table de forgeron, baquet d'eau, râtelier ;
    murs de pierre, pignon à colombages, toit de bardeaux."""
    g = Grille("forge")
    X0, X1, Z0, Z1 = 0, 6, 0, 5
    g.boite(X0, 0, Z0, X1, 0, Z1, MOELLONS)
    for x, z in ((2, 2), (3, 3), (4, 2), (3, 1)):
        g.pose(x, 0, z, "minecraft:gravel")
    g.vider(X0 + 1, 1, Z0 + 1, X1 - 1, 4, Z1)
    g.murs(X0, Z0, X1, Z1, 1, 4, MOELLONS)
    for x in range(X0 + 1, X1):  # façade ouverte
        for y in range(1, 4):
            g.pose(x, y, Z1, VIDE)
    for x, z in ((X0, Z1), (X1, Z1), (X0, Z0), (X1, Z0)):
        for y in range(1, 5):
            g.pose(x, y, z, poutre())
    for x in range(X0, X1 + 1):
        g.pose(x, 4, Z1, poutre("x"))
    for z in range(Z0 + 1, Z1):
        g.pose(X0, 3, z, TORCHIS)
        g.pose(X1, 3, z, TORCHIS)
        g.pose(X0, 4, z, poutre("z"))
        g.pose(X1, 4, z, poutre("z"))
    g.pose(X0, 2, 2, vitre("z"))
    g.pose(X1, 2, 3, vitre("z"))

    def pignon(x, e):
        if e == 0:
            return poutre("x")
        return poutre() if x == 3 else (CROIX if e == 1 else TORCHIS)
    toit_pignon(g, X0, X1, Z0, Z1, 5, pignon)
    # Cheminée de la fonderie, au fond
    for y in range(1, 12):
        g.pose(1, y, Z0, MOELLONS)
        g.pose(2, y, Z0, MOELLONS)
    g.pose(1, 12, Z0, dalle(M + "moellons_dalle"))
    g.pose(2, 12, Z0, etat("campfire", facing="north", lit="true", signal_fire="false", waterlogged="false"))
    g.pose(1, 1, 1, etat(M + "fonderie", facing="south", lit="false"))
    g.pose(2, 1, 1, etat(M + "moellons_escalier", facing="north", half="bottom", shape="straight", waterlogged="false"))
    g.pose(3, 1, 3, etat("anvil", facing="east"))
    g.pose(5, 1, 1, "minecraft:smithing_table")
    g.pose(5, 1, 2, etat("barrel", facing="up", open="false"))
    g.pose(5, 1, 4, etat("water_cauldron", level="3"))
    g.pose(4, 1, 1, etat("grindstone", face="floor", facing="south"))
    g.pose(3, 3, 3, lanterne())
    g.pose(5, 3, Z1, lanterne())  # lanterne sous le linteau de la façade
    # Auvent de bardeaux au-dessus de la façade ouverte
    for x in range(X0, X1 + 1):
        g.pose(x, 4, Z1 + 1, bardeau("south"))
    # Appentis à combustible contre le mur est : poteaux, toit en dalles, charbon et bûches
    for z in (1, 4):
        for y in (1, 2):
            g.pose(X1 + 2, y, z, barriere())
    for z in range(1, 5):
        g.pose(X1 + 1, 3, z, dalle(M + "bardeaux_dalle"))
        g.pose(X1 + 2, 3, z, dalle(M + "bardeaux_dalle"))
        g.pose(X1 + 1, 0, z, MOELLONS)
        g.pose(X1 + 2, 0, z, MOELLONS)
    g.pose(X1 + 1, 1, 1, "minecraft:coal_block")
    g.pose(X1 + 1, 1, 2, "minecraft:coal_block")
    g.pose(X1 + 1, 2, 1, dalle("smooth_stone_slab"))
    g.pose(X1 + 1, 1, 3, etat("spruce_log", axis="z"))
    g.pose(X1 + 1, 1, 4, etat("spruce_log", axis="z"))
    g.pose(X1 + 2, 1, 3, etat("spruce_log", axis="z"))
    return g.plan((3, 1, Z1), "Forge", "Smithy", {"atelier": 1})


# ============================================================================================ boulangerie

BRIQUES = "minecraft:bricks"


def boulangerie():
    """Boulangerie : rez-de-chaussée de pierre, pignon à colombages sur la rue, comptoir ouvert sous un auvent avec
    un gâteau en vitrine, et le grand four à pain en briques bombé contre le mur ouest, avec sa cheminée."""
    g = Grille("boulangerie")
    X0, X1, Z0, Z1 = 0, 6, 0, 6
    g.boite(X0, 0, Z0, X1, 0, Z1, MOELLONS)
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1):
            g.pose(x, 0, z, PLANCHER)
    g.vider(X0 + 1, 1, Z0 + 1, X1 - 1, 4, Z1 - 1)
    g.murs(X0, Z0, X1, Z1, 1, 3, MOELLONS)
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        for y in range(1, 5):
            g.pose(x, y, z, poutre())
    # Sablière : poutres qui ceinturent le haut des murs
    for x in range(X0 + 1, X1):
        g.pose(x, 4, Z0, poutre("x"))
        g.pose(x, 4, Z1, poutre("x"))
    for z in range(Z0 + 1, Z1):
        g.pose(X0, 4, z, poutre("z"))
        g.pose(X1, 4, z, poutre("z"))
    # Façade : fenêtre, porte, comptoir ouvert
    g.pose(1, 2, Z1, vitre("x"))
    porte(g, 2, 1, Z1, "south")
    for x in (4, 5):
        g.pose(x, 1, Z1, dalle("spruce_slab", "top"))
        g.pose(x, 2, Z1, VIDE)
    g.pose(4, 2, Z1, etat("cake", bites="0"))
    for x in range(2, X1 + 2):
        g.pose(x, 3, Z1 + 1, bardeau("south"))
    g.pose(X1 + 1, 1, Z1 + 1, "minecraft:hay_block")
    g.pose(X1 + 1, 2, Z1 + 1, etat("barrel", facing="up", open="false"))
    g.pose(X1, 2, 3, vitre("z"))
    g.pose(3, 2, Z0, vitre("x"))

    def pignon(x, e):
        if x == 3:
            return poutre()
        if e == 0:
            return TORCHIS if x in (1, 5) else CROIX
        return CROIX if e == 1 else TORCHIS
    toit_pignon(g, X0, X1, Z0, Z1, 5, pignon)
    # Four à pain bombé contre le mur ouest (gueule = fumoir tourné vers l'intérieur)
    for z in range(1, 6):
        for x in (-3, -2, -1):
            g.pose(x, 0, z, MOELLONS)
    for z in range(2, 5):
        for x in (-3, -2, -1):
            g.pose(x, 1, z, BRIQUES)
            g.pose(x, 2, z, BRIQUES)
    for z in range(2, 5):
        g.pose(-3, 3, z, escalier("brick_stairs", "east"))
        g.pose(-1, 3, z, escalier("brick_stairs", "west"))
    g.pose(-2, 3, 2, escalier("brick_stairs", "south"))
    g.pose(-2, 3, 4, escalier("brick_stairs", "north"))
    for y in range(3, 8):
        g.pose(-2, y, 3, BRIQUES)
    g.pose(-2, 8, 3, etat("campfire", facing="north", lit="true", signal_fire="false", waterlogged="false"))
    for z in (1, 5):  # bûches de fournil rangées de part et d'autre du four
        g.pose(-2, 1, z, etat("oak_log", axis="x"))
        g.pose(-1, 1, z, etat("oak_log", axis="x"))
    g.pose(X0, 1, 3, etat("smoker", facing="east", lit="true"))
    g.pose(X0, 2, 3, MOELLONS)
    # Intérieur : pétrin, sacs de farine (bottes de foin), tonneaux, lanterne
    g.pose(1, 1, 1, "minecraft:crafting_table")
    g.pose(2, 1, 1, etat("barrel", facing="up", open="false"))
    g.pose(5, 1, 1, "minecraft:hay_block")
    g.pose(5, 2, 1, "minecraft:hay_block")
    g.pose(4, 1, 1, "minecraft:hay_block")
    g.pose(5, 1, 3, etat("composter", level="0"))
    g.pose(1, 1, 5, etat("barrel", facing="up", open="false"))
    g.pose(3, 3, 3, lanterne())
    fleurs(g, [0], Z1 + 1, 1, 61)
    return g.plan((2, 1, Z1), "Boulangerie", "Bakery", {"four": 1})


# ============================================================================================ scierie

def scierie():
    """Scierie : grand hangar de charpente ouvert sur trois côtés, banc de sciage (tailleur de pierre entre deux
    bûches écorcées), piles de grumes, planches empilées, mur du fond en planches, toit de bardeaux."""
    g = Grille("scierie")
    X0, X1, Z0, Z1 = 0, 6, 0, 8
    g.boite(X0, 0, Z0, X1, 0, Z1, "minecraft:coarse_dirt")
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if (x + z) % 3 == 0:
                g.pose(x, 0, z, "minecraft:gravel")
    for z in range(Z0, Z1 + 1):
        g.pose(X0, 0, z, MOELLONS)
        g.pose(X1, 0, z, MOELLONS)
    g.vider(X0, 1, Z0, X1, 6, Z1)
    # Poteaux et sablières
    for x in (X0, X1):
        for z in (Z0, 4, Z1):
            for y in range(1, 4):
                g.pose(x, y, z, poutre())
        for z in range(Z0, Z1 + 1):
            g.pose(x, 4, z, poutre("z"))
    for x in range(X0 + 1, X1):
        g.pose(x, 4, Z0, poutre("x"))
        g.pose(x, 4, Z1, poutre("x"))
    # Liens d'angle (escaliers renversés sous les sablières)
    for z in (1, 3, 5, 7):
        g.pose(X0, 3, z, escalier("spruce_stairs", "north" if z in (1, 5) else "south", "top"))
        g.pose(X1, 3, z, escalier("spruce_stairs", "north" if z in (1, 5) else "south", "top"))
    # Mur du fond en planches
    for x in range(X0 + 1, X1):
        for y in range(1, 4):
            g.pose(x, y, Z0, "minecraft:spruce_planks" if y < 3 else etat("spruce_log", axis="x"))

    def pignon(x, e):
        if e == 0:
            return poutre("x")
        return "minecraft:spruce_planks" if x != 3 else poutre()
    toit_pignon(g, X0, X1, Z0, Z1, 5, pignon)
    for x in range(X0 + 1, X1):  # pignon avant ouvert : on garde la charpente, pas de planches
        for y in range(5, 8):
            if g.b.get((x, y, Z1), "").startswith("minecraft:spruce_planks"):
                g.pose(x, y, Z1, VIDE)
    # Banc de sciage au centre : bûche écorcée — scie — bûche écorcée
    g.pose(3, 1, 2, etat("stripped_spruce_log", axis="z"))
    g.pose(3, 1, 3, etat("stripped_spruce_log", axis="z"))
    g.pose(3, 1, 4, etat("stonecutter", facing="south"))
    g.pose(3, 1, 5, etat("stripped_spruce_log", axis="z"))
    g.pose(3, 1, 6, etat("stripped_spruce_log", axis="z"))
    g.pose(3, 3, 4, lanterne())
    # Grumes empilées contre le côté ouest, planches côté est
    for z in range(1, 4):
        g.pose(1, 1, z, etat("spruce_log", axis="z"))
        g.pose(1, 2, z, etat("spruce_log", axis="z"))
    for z in range(5, 8):
        g.pose(1, 1, z, etat("oak_log", axis="z"))
    g.pose(1, 2, 6, etat("oak_log", axis="z"))
    for z in (5, 6):
        g.pose(5, 1, z, "minecraft:spruce_planks")
        g.pose(5, 2, z, dalle("spruce_slab"))
    g.pose(5, 1, 7, "minecraft:oak_planks")
    g.pose(5, 1, 1, etat("barrel", facing="up", open="false"))
    g.pose(5, 1, 2, "minecraft:crafting_table")
    # Billot dehors
    g.pose(X1 + 1, 0, Z1 + 1, "minecraft:coarse_dirt")
    g.pose(X1 + 1, 1, Z1 + 1, etat("oak_log", axis="y"))
    for z in range(Z1 - 2, Z1 + 1):
        g.pose(X0 - 1, 1, z, etat("spruce_log", axis="z"))
        g.pose(X0 - 1, 0, z, "minecraft:coarse_dirt")
    return g.plan((3, 1, Z1), "Scierie", "Sawmill", {"scierie": 1})


# ============================================================================================ étal de marché

def etal():
    """Étal de marché : quatre poteaux, auvent de toile rayée rouge et blanche, comptoir, caisses de citrouilles
    et de melons, tonneaux, lanterne."""
    g = Grille("etal")
    X0, X1, Z0, Z1 = 0, 4, 0, 3
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 2):
            g.pose(x, 0, z, PLANCHER if z <= Z1 else "minecraft:dirt_path")
    for x in (X0, X1):
        for y in range(1, 4):
            g.pose(x, y, Z0, poutre())
        for y in range(1, 3):
            g.pose(x, y, Z1, poutre())
    toile = lambda x: "minecraft:red_wool" if x % 2 == 0 else "minecraft:white_wool"
    for x in range(X0 - 1, X1 + 2):
        g.pose(x, 4, Z0, toile(x))
        g.pose(x, 4, Z0 + 1, toile(x))
        g.pose(x, 3, Z0 + 2, toile(x))
        g.pose(x, 3, Z1, toile(x))
    # Comptoir et marchandises
    for x in range(X0 + 1, X1):
        g.pose(x, 1, Z1, dalle("spruce_slab", "top"))
    g.pose(1, 2, Z1, "minecraft:melon")
    g.pose(3, 2, Z1, "minecraft:pumpkin")
    g.pose(1, 1, Z0, etat("barrel", facing="up", open="false"))
    g.pose(2, 1, Z0, "minecraft:hay_block")
    g.pose(3, 1, Z0, etat("barrel", facing="up", open="false"))
    g.pose(3, 2, Z0, "minecraft:pumpkin")
    g.pose(1, 1, 1, "minecraft:melon")
    g.pose(2, 3, 1, lanterne())
    g.pose(X1 + 1, 1, Z0, etat("barrel", facing="up", open="false"))
    g.pose(X1 + 1, 1, Z0 + 1, "minecraft:pumpkin")
    return g.plan((2, 1, Z1 + 1), "Étal de marché", "Market Stall", {"marche": 1})


# ============================================================================================ puits de mine

def mine():
    """Puits de mine : chevalement de charpente au-dessus d'un puits de 2 × 2 cuvelé de moellons (échelle jusqu'à
    6 blocs sous terre, filons de charbon et de fer visibles), poulie et chaîne, rails et wagonnet de minerai,
    tas de déblais, tonneaux et lanternes."""
    g = Grille("mine")
    X0, X1, Z0, Z1 = 0, 6, 0, 6
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            g.pose(x, 0, z, "minecraft:gravel" if (x * 3 + z) % 4 == 0 else "minecraft:coarse_dirt")
    # Cuvelage du puits (x 1..4, z 1..4) et puits vide au centre (x 2..3, z 2..3)
    FOND = -6
    for y in range(FOND, 1):
        for x in range(1, 5):
            for z in range(1, 5):
                bord = x in (1, 4) or z in (1, 4)
                if bord:
                    g.pose(x, y, z, MOELLONS if y < 0 else "minecraft:stone_bricks")
                else:
                    g.pose(x, y, z, VIDE)
    for x in range(2, 4):
        for z in range(2, 4):
            g.pose(x, FOND - 1, z, "minecraft:cobblestone")
    # Filons visibles dans la paroi
    g.pose(4, -4, 2, "minecraft:coal_ore")
    g.pose(1, -5, 3, "minecraft:iron_ore")
    g.pose(4, -2, 3, "minecraft:coal_ore")
    # Échelle contre la paroi nord
    for y in range(FOND, 1):
        g.pose(2, y, 2, etat("ladder", facing="south", waterlogged="false"))
    g.pose(3, FOND, 3, lanterne(False))
    # Chevalement : quatre poteaux de rondin en jambes de force, chapeau et petit toit de bardeaux, poulie
    for x, z in ((1, 1), (4, 1), (1, 4), (4, 4)):
        for y in range(1, 5):
            g.pose(x, y, z, etat("spruce_fence", north="false", south="false", east="false", west="false",
                                 waterlogged="false"))
    for x in range(1, 5):
        g.pose(x, 5, 1, poutre("x"))
        g.pose(x, 5, 4, poutre("x"))
    for z in range(2, 4):
        g.pose(1, 5, z, poutre("z"))
        g.pose(4, 5, z, poutre("z"))
    g.pose(2, 5, 3, poutre("x"))
    g.pose(3, 5, 3, poutre("x"))
    for x in range(1, 5):
        g.pose(x, 6, 1, bardeau("north"))
        g.pose(x, 6, 4, bardeau("south"))
        g.pose(x, 6, 2, dalle(M + "bardeaux_dalle"))
        g.pose(x, 6, 3, dalle(M + "bardeaux_dalle"))
    for y in range(2, 5):
        g.pose(3, y, 3, etat("iron_chain", axis="y", waterlogged="false"))
    g.pose(3, 1, 3, etat("barrel", facing="up", open="false"))
    # Garde-corps autour de l'ouverture (côté sud ouvert pour le wagonnet)
    for x in (2, 3):
        g.pose(x, 1, 1, barriere(east="true", west="true"))
    g.pose(1, 1, 2, barriere(north="true", south="true"))
    g.pose(1, 1, 3, barriere(north="true", south="true"))
    g.pose(4, 1, 2, barriere(north="true", south="true"))
    g.pose(4, 1, 3, barriere(north="true", south="true"))
    # Rails vers le tas de minerai
    for z in (5, 6):
        g.pose(3, 1, z, etat("rail", shape="north_south", waterlogged="false"))
    g.pose(5, 1, 5, "minecraft:coal_block")
    g.pose(5, 1, 6, "minecraft:cobblestone")
    g.pose(6, 1, 6, "minecraft:cobblestone")
    g.pose(6, 1, 5, "minecraft:iron_ore")
    g.pose(5, 2, 6, dalle("cobblestone_slab"))
    g.pose(0, 1, 5, etat("barrel", facing="up", open="false"))
    g.pose(0, 1, 6, etat("barrel", facing="up", open="false"))
    g.pose(0, 2, 5, "minecraft:crafting_table")
    g.pose(4, 2, 4, torche_murale("south"))
    g.pose(1, 2, 4, torche_murale("south"))
    return g.plan((3, 1, Z1), "Puits de mine", "Mine Shaft", {"mine": 1})


# ============================================================================================ cabane de chasseur

def cabane_chasseur():
    """Cabane de chasseur : rondins de sapin, toit de bardeaux, porte et fenêtres à volets ; dehors, séchoir à
    peaux (barrières et tapis bruns), cible d'entraînement sur une botte de paille, feu de camp et billot."""
    g = Grille("cabane_chasseur")
    X0, X1, Z0, Z1 = 0, 5, 0, 5
    g.boite(X0, 0, Z0, X1, 0, Z1, PLANCHER)
    g.vider(X0 + 1, 1, Z0 + 1, X1 - 1, 4, Z1 - 1)
    for y in range(1, 4):
        for x in range(X0, X1 + 1):
            g.pose(x, y, Z0, etat("spruce_log", axis="x"))
            g.pose(x, y, Z1, etat("spruce_log", axis="x"))
        for z in range(Z0 + 1, Z1):
            g.pose(X0, y, z, etat("spruce_log", axis="z"))
            g.pose(X1, y, z, etat("spruce_log", axis="z"))
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        for y in range(1, 4):
            g.pose(x, y, z, poutre())
    porte(g, 2, 1, Z1, "south")
    g.pose(4, 2, Z1, vitre("x"))
    g.pose(X0, 2, 2, vitre("z"))
    g.pose(X1, 2, 3, vitre("z"))
    g.pose(4, 2, Z1 + 1, trappe("south", True, "top"))

    def pignon(x, e):
        return etat("spruce_log", axis="x") if e == 0 else "minecraft:spruce_planks"
    toit_pignon(g, X0, X1, Z0, Z1, 4, pignon)
    # Intérieur : lit, table, tonneaux, râtelier
    lit(g, 1, 1, 1, "west", "brown")
    g.pose(4, 1, 1, "minecraft:crafting_table")
    g.pose(4, 1, 2, etat("barrel", facing="up", open="false"))
    g.pose(1, 1, 4, etat("smoker", facing="east", lit="false"))
    g.pose(3, 3, 2, lanterne())
    # Séchoir à peaux sur le côté est
    for z in (1, 4):
        for y in (1, 2):
            g.pose(X1 + 2, y, z, barriere(north="true", south="true") if y == 2 else barriere())
    for z in (2, 3):
        g.pose(X1 + 2, 2, z, barriere(north="true", south="true"))
    for z in range(1, 5):
        g.pose(X1 + 2, 3, z, "minecraft:brown_carpet")
        g.pose(X1 + 2, 0, z, "minecraft:coarse_dirt")
    # Cible d'entraînement et feu de camp à l'ouest
    g.pose(X0 - 2, 0, 3, "minecraft:coarse_dirt")
    g.pose(X0 - 2, 1, 3, "minecraft:hay_block")
    g.pose(X0 - 2, 2, 3, "minecraft:target")
    g.pose(X0 - 2, 0, Z1 + 2, "minecraft:coarse_dirt")
    g.pose(X0 - 2, 1, Z1 + 2, etat("campfire", facing="north", lit="true", signal_fire="false", waterlogged="false"))
    g.pose(X0 - 1, 1, Z1 + 2, etat("oak_log", axis="y"))
    return g.plan((2, 1, Z1), "Cabane de chasseur", "Hunter's Lodge", {"chasse": 1})


PLANS = {"chaumiere": maison, "grenier": grange, "tour_de_guet": tour, "puits": puits, "forge": forge,
         "boulangerie": boulangerie, "scierie": scierie, "etal": etal,
         "mine": mine, "cabane_chasseur": cabane_chasseur}


# ============================================================================================ structures

MOUSSE = {MOELLONS: MOUSSUS, "minecraft:stone_bricks": "minecraft:mossy_stone_bricks",
          "minecraft:cobblestone": "minecraft:mossy_cobblestone"}
_PLEINS_EXCLUS = ("stairs", "escalier", "slab", "dalle", "pane", "door", "trapdoor", "fence", "lantern", "torch", "bars",
                  "ladder", "vine", "cobweb", "bed", "campfire", "candle", "poppy", "dandelion", "cornflower", "daisy",
                  "chest", "barrel", "air")


def _grille_depuis(plan, decalage):
    g = Grille(plan["nom"])
    ox, oy, oz = decalage
    for dx, dy, dz, i in plan["blocs"]:
        g.pose(dx + ox, dy + oy, dz + oz, plan["palette"][i])
    return g


def _envahir(g, graine, lierre=0.22, toiles=6):
    """Lierre sur les murs, toiles d'araignée dans les coins : une ruine reprise par la nature."""
    rng = random.Random(graine)
    pleins = [p for p, e in g.b.items() if not any(k in e for k in _PLEINS_EXCLUS)]
    for (x, y, z) in pleins:
        for (dx, dz, cote) in ((0, 1, "north"), (0, -1, "south"), (1, 0, "west"), (-1, 0, "east")):
            q = (x + dx, y, z + dz)
            if q not in g.b and rng.random() < lierre * (1.0 if y > 2 else 0.35):
                props = {d: "false" for d in ("north", "south", "east", "west")}
                props[cote] = "true"
                g.pose(*q, etat("vine", up="false", **props))
    def appuis(p):
        return sum(1 for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))
                   if g.b.get((p[0] + d[0], p[1] + d[1], p[2] + d[2]), VIDE) not in (VIDE,) and
                   "vine" not in g.b.get((p[0] + d[0], p[1] + d[1], p[2] + d[2]), ""))
    coins = [p for p, e in g.b.items() if e == VIDE and p[1] > 1 and appuis(p) >= 3]
    for _ in range(toiles):
        if coins:
            g.pose(*coins.pop(rng.randrange(len(coins))), "minecraft:cobweb")


def _decroche(e):
    """Blocs qui ne tiennent plus seuls dans une ruine (ils tomberaient ou flotteraient) : on les retire."""
    return any(k in e for k in ("lantern", "torch", "ladder", "trapdoor", "pane", "bars", "door", "bed", "campfire",
                                "poppy", "dandelion", "cornflower", "daisy", "fence"))


def tour_ruinee():
    """Tour de guet effondrée : hourd et toit tombés, murs rongés et couverts de lierre, éboulis et poutres au sol ;
    un coffre attend au pied de l'échelle."""
    g = _grille_depuis(tour(), (2, 1, -4))
    rng = random.Random(9)
    for p, e in list(g.b.items()):
        if p[1] >= 12 and rng.random() < 0.85:
            g.b[p] = VIDE
        elif _decroche(e) and "ladder" not in e and rng.random() < 0.7:
            g.b[p] = VIDE
    g.ruiner(1201, 0.28, epargner=lambda x, y, z, e: y <= 3 or "ladder" in e, mousse=MOUSSE)
    g.retirer_flottants()
    g.coffre(3, 2, -2, "terresoubliees:chests/tour_ruinee", facing="east")
    g.pose(5, 2, -2, etat("barrel", facing="up", open="false"))
    for _ in range(30):
        x, z = rng.randint(-3, 9), rng.randint(-4, 9)
        if 0 <= x <= 6 and -1 <= z <= 5:
            continue
        g.pose(x, 1, z, rng.choice([MOELLONS, MOUSSUS, "minecraft:mossy_cobblestone", dalle(M + "moellons_dalle"),
                                     dalle(M + "moellons_moussus_dalle"),
                                     escalier(M + "moellons_escalier", rng.choice(["north", "east", "south", "west"]))]))
    for x in range(7, 11):
        g.pose(x, 1, 6, poutre("x"))
    for z in range(-3, 0):
        g.pose(8, 1, z, poutre("z"))
    _envahir(g, 3)
    return g


def cercle_de_pierres():
    """Cercle de trilithes moussus (deux menhirs et un linteau) autour d'un autel d'offrandes."""
    g = Grille("cercle_de_pierres")
    rng = random.Random(31)
    r = 8
    for dx in range(-r - 2, r + 3):
        for dz in range(-r - 2, r + 3):
            d = math.hypot(dx, dz)
            if d <= r + 1.5 and rng.random() < 0.45:
                g.pose(dx, 0, dz, rng.choice(["minecraft:moss_block", "minecraft:mossy_cobblestone", MOUSSUS,
                                               "minecraft:coarse_dirt"]))
    for i in range(6):
        a = i * 2 * math.pi / 6 + 0.3
        cx, cz = r * math.cos(a), r * math.sin(a)
        tx, tz = -math.sin(a), math.cos(a)
        haut = 4 + (i % 2)
        pieds = []
        for s in (-1, 1):
            x, z = round(cx + s * 1.3 * tx), round(cz + s * 1.3 * tz)
            pieds.append((x, z))
            for y in range(1, haut + 1):
                g.pose(x, y, z, MOUSSUS if rng.random() < 0.55 else MOELLONS)
        if i != 4:  # un linteau est tombé
            (x1, z1), (x2, z2) = pieds
            for k in range(0, 5):
                x = round(x1 + (x2 - x1) * k / 4)
                z = round(z1 + (z2 - z1) * k / 4)
                g.pose(x, haut + 1, z, MOUSSUS)
        else:
            (x1, z1), _ = pieds
            g.pose(x1 + 1, 1, z1 + 1, MOUSSUS)
            g.pose(x1 + 2, 1, z1 + 1, MOUSSUS)
    g.boite(-1, 0, -1, 1, 0, 1, "minecraft:chiseled_stone_bricks")
    g.pose(0, 1, 0, "minecraft:lodestone")
    g.coffre(0, 1, -1, "terresoubliees:chests/cercle_de_pierres", facing="south")
    g.pose(0, 1, 1, etat("candle", candles="3", lit="false", waterlogged="false"))
    g.pose(-1, 1, 0, etat("candle", candles="2", lit="false", waterlogged="false"))
    g.pose(1, 1, 0, etat("candle", candles="4", lit="false", waterlogged="false"))
    for dx in range(-r - 2, r + 3):
        for dz in range(-r - 2, r + 3):
            if (dx, 1, dz) not in g.b and (dx, 0, dz) in g.b and rng.random() < 0.18:
                g.pose(dx, 1, dz, rng.choice(["minecraft:fern", "minecraft:short_grass"]))
    return g


def campement_abandonne():
    """Hameau abandonné : la maison à colombages en ruine (toit crevé, lierre), une pierre de fondation à relever,
    un feu éteint, une clôture et un coffre de provisions."""
    g = Grille("campement_abandonne")
    plan = maison()
    rng = random.Random(4242)
    for dx, dy, dz, i in plan["blocs"]:
        e = plan["palette"][i]
        if _decroche(e) and "door" not in e and rng.random() < 0.8:
            continue
        g.pose(dx + 4, dy + 1, dz + 8, e)
    for p, e in list(g.b.items()):
        if p[1] >= 10 and rng.random() < 0.6:
            g.b[p] = VIDE
    g.ruiner(4242, 0.2, epargner=lambda x, y, z, e: y <= 2, mousse=MOUSSE)
    g.retirer_flottants()
    _envahir(g, 5, lierre=0.16)
    g.pose(4, 1, 13, M + "pierre_de_fondation")
    g.coffre(5, 1, 13, "terresoubliees:chests/campement_abandonne", facing="south")
    g.pose(1, 1, 13, etat("campfire", facing="north", lit="false", signal_fire="false", waterlogged="false"))
    for x in range(-1, 10):
        for z in range(9, 16):
            if (x, 0, z) not in g.b and (x == 4 or rng.random() < 0.3):
                g.pose(x, 0, z, "minecraft:dirt_path" if x == 4 else "minecraft:coarse_dirt")
    for x in (-1, 9):
        for z in range(10, 16):
            if rng.random() < 0.75:
                g.pose(x, 1, z, barriere(north=True, south=True))
    return g


# ============================================================================================ crypte du Roi Oublié

SURFACE_CRYPTE = 13  # couche du sol (y du gabarit) ; la crypte est 13 blocs plus bas


def crypte_du_roi():
    """Crypte du Roi Oublié (premier donjon) : mausolée en surface, escalier qui descend de 13 blocs, galerie des
    gisants (sarcophages, deux pièges à flèches), salle des gardes (4 revenants, 2 coffres), salle du trône (le Roi
    Revenant, son trésor). Les créatures sont placées avec la structure et ne disparaissent pas."""
    g = Grille("crypte_du_roi")
    S = SURFACE_CRYPTE
    rng = random.Random(4207)
    PIERRES = ["minecraft:stone_bricks"] * 6 + ["minecraft:mossy_stone_bricks"] * 2 + ["minecraft:cracked_stone_bricks"] * 2

    def pierre():
        return rng.choice(PIERRES)

    def salle(x0, x1, y0, y1, z0, z1, sol=None):
        """Pièce creusée : murs, sol et plafond de pierre (1 bloc d'épaisseur), intérieur vide."""
        for x in range(x0 - 1, x1 + 2):
            for y in range(y0 - 1, y1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    dedans = x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1
                    if dedans:
                        g.pose(x, y, z, VIDE)
                    elif y == y0 - 1 and sol:
                        g.pose(x, y, z, sol(x, z))
                    else:
                        g.pose(x, y, z, pierre())

    def bougie(x, y, z, n=None):
        g.pose(x, y, z, etat("candle", candles=str(n or rng.randint(1, 4)), lit="true", waterlogged="false"))

    def lanterne_ame(x, y, z, pendue=True):
        g.pose(x, y, z, etat("soul_lantern", hanging="true" if pendue else "false", waterlogged="false"))

    # ---- mausolée en surface
    for x in range(10, 23):
        for z in range(-2, 10):
            g.pose(x, S, z, "minecraft:stone_bricks" if (x + z) % 5 else "minecraft:chiseled_stone_bricks")
    for x in range(11, 22):
        for z in range(0, 9):
            bord = x in (11, 21) or z in (0, 8)
            for y in range(S + 1, S + 5):
                if bord and not (z == 0 and 15 <= x <= 17 and y <= S + 3):
                    coin = x in (11, 21) and z in (0, 8)
                    g.pose(x, y, z, "minecraft:chiseled_stone_bricks" if coin else pierre())
                elif not bord:
                    g.pose(x, y, z, VIDE)
    for x in (14, 18):  # piliers de l'entrée
        for y in range(S + 1, S + 5):
            g.pose(x, y, -1, "minecraft:chiseled_stone_bricks" if y in (S + 1, S + 4) else "minecraft:stone_bricks")
        g.pose(x, S + 5, -1, etat("soul_lantern", hanging="false", waterlogged="false"))
    for x in range(14, 19):
        g.pose(x, S + 4, 0, "minecraft:chiseled_stone_bricks")
    for k, (a, b) in enumerate(((10, 22), (11, 21), (12, 20), (13, 19), (14, 18))):  # toit en pyramide
        y = S + 5 + k
        for x in range(a, b + 1):
            for z in range(-1 + k, 10 - k):
                g.pose(x, y, z, etat("stone_brick_slab", type="bottom", waterlogged="false")
                       if (x in (a, b) or z in (-1 + k, 9 - k)) else "minecraft:stone_bricks")
    g.pose(16, S + 10, 4, "minecraft:chiseled_stone_bricks")
    g.pose(16, S + 11, 4, etat("soul_lantern", hanging="false", waterlogged="false"))
    for z in (2, 6):
        bougie(12, S + 1, z, 3)
        bougie(20, S + 1, z, 3)
    g.pose(16, S + 4, 1, etat("iron_chain", axis="y", waterlogged="false"))
    lanterne_ame(16, S + 3, 1)
    # ---- escalier qui descend vers le sud
    for k in range(0, S - 1):
        y = S - 1 - k
        z = 3 + k
        for x in range(14, 19):
            for yy in range(y - 1, y + 5):
                if 15 <= x <= 17 and y <= yy <= y + 3:
                    g.pose(x, yy, z, etat("stone_brick_stairs", facing="north", half="bottom", shape="straight",
                                          waterlogged="false") if yy == y else VIDE)
                elif yy == y - 1 or x in (14, 18) or yy == y + 4:
                    if yy < S or x in (14, 18):
                        if (x, yy, z) not in g.b or g.b[(x, yy, z)] != VIDE:
                            g.pose(x, yy, z, pierre())
        if k % 4 == 2:
            g.pose(14, y + 2, z, etat("soul_lantern", hanging="false", waterlogged="false"))
    for x in range(15, 18):  # ouverture dans le sol du mausolée
        for z in range(3, 7):
            g.pose(x, S, z, VIDE)
    # ---- galerie des gisants
    def sol_galerie(x, z):
        return "minecraft:cobblestone" if rng.random() < 0.25 else "minecraft:stone_bricks"
    salle(15, 17, 1, 4, 15, 26, sol_galerie)
    for zc in (17, 20, 23):
        for cote, xs in (("ouest", range(11, 14)), ("est", range(19, 22))):
            for x in xs:
                for z in (zc - 1, zc, zc + 1):
                    for y in range(1, 4):
                        g.pose(x, y, z, VIDE)
                    g.pose(x, 0, z, "minecraft:stone_bricks")
                    g.pose(x, 4, z, pierre())
            for x in (xs.start - 1, xs.stop):
                for z in range(zc - 2, zc + 3):
                    for y in range(0, 5):
                        if (x, y, z) not in g.b or g.b[(x, y, z)] != VIDE:
                            g.pose(x, y, z, pierre())
            for x in xs:
                for z in (zc - 2, zc + 2):
                    for y in range(0, 5):
                        g.pose(x, y, z, pierre())
            # sarcophage : socle, gisant (dalle), bougies
            for x in xs:
                g.pose(x, 1, zc, "minecraft:chiseled_stone_bricks" if x in (11, 21) else "minecraft:stone_bricks")
                g.pose(x, 2, zc, etat("smooth_stone_slab", type="bottom", waterlogged="false"))
            bougie(xs.start + 1, 1, zc - 1)
            if rng.random() < 0.6:
                g.pose(xs.start + 1, 3, zc + 1, "minecraft:cobweb")
    # pièges : plaque de pression contre le mur, distributeur caché qui tire en travers
    g.pose(15, 1, 21, etat("stone_pressure_plate", powered="false"))
    g.piege(14, 1, 21, "terresoubliees:chests/piege_fleches", "east")
    g.pose(17, 1, 25, etat("stone_pressure_plate", powered="false"))
    g.piege(18, 1, 25, "terresoubliees:chests/piege_fleches", "west")
    for z in (16, 22):
        bougie(16, 1, z, 2)
    g.pose(15, 4, 18, "minecraft:cobweb")
    g.pose(17, 4, 24, "minecraft:cobweb")
    # ---- salle des gardes
    salle(10, 22, 1, 5, 28, 36, lambda x, z: "minecraft:polished_andesite" if (x + z) % 2 else "minecraft:stone_bricks")
    for x in range(15, 18):  # passage depuis la galerie
        for y in range(1, 4):
            g.pose(x, y, 27, VIDE)
    for (x, z) in ((12, 30), (20, 30), (12, 34), (20, 34)):
        for y in range(1, 6):
            g.pose(x, y, z, "minecraft:chiseled_stone_bricks" if y in (1, 5) else "minecraft:stone_bricks")
    for (x, z) in ((16, 31), (16, 34)):
        g.pose(x, 5, z, etat("iron_chain", axis="y", waterlogged="false"))
        lanterne_ame(x, 4, z)
    g.coffre(10, 1, 28, "terresoubliees:chests/crypte", facing="east")
    g.coffre(22, 1, 36, "terresoubliees:chests/crypte", facing="west")
    for (x, z) in ((10, 33), (22, 31), (11, 36), (21, 28)):
        g.pose(x, 1, z, "minecraft:bone_block" if rng.random() < 0.5 else etat("bone_block", axis="x"))
    for (x, z) in ((10, 36), (22, 28), (10, 30)):
        g.pose(x, 5, z, "minecraft:cobweb")
    for (x, z) in ((13, 29), (19, 35), (11, 32), (21, 32)):
        bougie(x, 1, z)
    for (x, z) in ((13, 32), (19, 32), (16, 29), (16, 35)):
        g.entite(x, 1, z, "terresoubliees:revenant")
    # ---- salle du trône
    def sol_trone(x, z):
        if 15 <= x <= 17 and z <= 47:
            return "minecraft:deepslate_tiles"
        return "minecraft:polished_deepslate" if (x + z) % 2 else "minecraft:deepslate_bricks"
    salle(8, 24, 1, 7, 39, 51, sol_trone)
    for x in range(14, 19):  # grande arche depuis la salle des gardes
        for y in range(1, 5):
            g.pose(x, y, 37, VIDE)
            g.pose(x, y, 38, VIDE)
    for x in (13, 19):
        for y in range(1, 6):
            g.pose(x, y, 38, "minecraft:chiseled_stone_bricks")
    for x in range(14, 19):
        g.pose(x, 5, 38, "minecraft:chiseled_stone_bricks")
    for x in (11, 21):
        for z in (41, 44, 47, 50):
            for y in range(1, 8):
                g.pose(x, y, z, "minecraft:polished_deepslate" if y in (1, 7) else "minecraft:deepslate_bricks")
            g.pose(x + (1 if x == 11 else -1), 4, z, etat("soul_lantern", hanging="false", waterlogged="false"))
    for (x, z) in ((9, 45), (23, 45), (9, 40), (23, 40)):
        g.pose(x, 1, z, etat("soul_campfire", facing="north", lit="true", signal_fire="false", waterlogged="false"))
    for x in range(12, 21):  # estrade
        for z in range(47, 52):
            g.pose(x, 1, z, etat("deepslate_brick_slab", type="bottom", waterlogged="false"))
    for x in range(13, 20):
        for z in range(49, 52):
            g.pose(x, 1, z, "minecraft:polished_deepslate")
    g.pose(16, 2, 50, etat("deepslate_brick_stairs", facing="south", half="bottom", shape="straight", waterlogged="false"))
    for x in (15, 17):
        g.pose(x, 2, 50, "minecraft:chiseled_deepslate")
        g.pose(x, 3, 50, etat("soul_lantern", hanging="false", waterlogged="false"))
    for y in range(2, 5):
        g.pose(16, y, 51, "minecraft:chiseled_deepslate" if y < 4 else "minecraft:gold_block")
    g.coffre(18, 2, 51, "terresoubliees:chests/crypte_tresor", facing="north")
    g.coffre(14, 2, 51, "terresoubliees:chests/crypte_tresor", facing="north")
    for x in (13, 19):
        bougie(x, 2, 49, 4)
    g.pose(16, 7, 42, etat("iron_chain", axis="y", waterlogged="false"))
    g.pose(16, 6, 42, etat("iron_chain", axis="y", waterlogged="false"))
    lanterne_ame(16, 5, 42)
    for (x, z) in ((8, 39), (24, 39), (8, 51), (24, 51), (12, 39), (20, 39)):
        g.pose(x, 7, z, "minecraft:cobweb")
    g.entite(16, 2, 47, "terresoubliees:roi_revenant")
    return g


STRUCTURES = {"tour_ruinee": tour_ruinee, "cercle_de_pierres": cercle_de_pierres,
              "campement_abandonne": campement_abandonne, "crypte_du_roi": crypte_du_roi}
