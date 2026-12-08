"""Bâtiments des Terres Oubliées, dessinés bloc par bloc avec batisseur.Grille.

- Plans de construction du village (bâtis par le maçon) : chaumière, grenier, tour de guet.
- Structures d'Eldoria (génération du monde) : tour de guet en ruine, cercle de pierres, campement abandonné."""
from batisseur import Grille, etat

M = "terresoubliees:"
MOELLONS = M + "moellons"
MOUSSUS = M + "moellons_moussus"
TORCHIS = M + "torchis"
COLOMBAGE = M + "colombage"
CROIX = M + "colombage_croix"
DIAGONALE = M + "colombage_diagonale"
POUTRE = etat("spruce_log", axis="y")
PLANCHER = "minecraft:spruce_planks"


def escalier(nom, facing, half="bottom"):
    return etat(nom, facing=facing, half=half, shape="straight", waterlogged="false")


def toit_bardeaux(facing, half="bottom"):
    return escalier(M + "bardeaux_escalier", facing, half)


def dalle(nom, type_="bottom"):
    return etat(nom, type=type_, waterlogged="false")


def vitre(axe):
    """Vitre posée dans un mur orienté selon l'axe (x : mur avant/arrière, z : mur de côté)."""
    if axe == "x":
        return etat("glass_pane", east="true", west="true", north="false", south="false", waterlogged="false")
    return etat("glass_pane", east="false", west="false", north="true", south="true", waterlogged="false")


def porte(g, x, y, z, facing="north", bois="spruce", hinge="left"):
    for half, dy in (("lower", 0), ("upper", 1)):
        g.pose(x, y + dy, z, etat(f"{bois}_door", facing=facing, half=half, hinge=hinge, open="false", powered="false"))


def toit_pignon(g, x0, x1, z0, z1, y, interieur=PLANCHER, pignon=TORCHIS, pignon_motif=None, debord=1):
    """Toit à deux pans (faîte selon z) au-dessus des murs x0..x1, pignons pleins à l'avant et à l'arrière."""
    largeur = x1 - x0
    etage = 0
    while True:
        gx, dx = x0 - debord + etage, x1 + debord - etage
        if gx > dx:
            break
        if gx == dx:  # faîtage
            for z in range(z0 - debord, z1 + debord + 1):
                g.pose(gx, y + etage, z, dalle(M + "bardeaux_dalle"))
            break
        for z in range(z0 - debord, z1 + debord + 1):
            g.pose(gx, y + etage, z, toit_bardeaux("east"))
            g.pose(dx, y + etage, z, toit_bardeaux("west"))
        for x in range(gx + 1, dx):
            for z in (z0, z1):
                motif = pignon_motif(x, etage) if pignon_motif else pignon
                g.pose(x, y + etage, z, motif)
            if x0 < x < x1:
                for z in range(z0 + 1, z1):
                    g.pose(x, y + etage, z, Grille.VIDE)
        etage += 1
    return largeur


# ============================================================================================ plans du village

def chaumiere():
    """Maison à colombages pour deux habitants (7 × 7, toit de bardeaux, cheminée de pierre)."""
    g = Grille("chaumiere")
    x0, x1, z0, z1 = 0, 6, 0, 6
    g.boite(x0, 0, z0, x1, 0, z1, MOELLONS)
    g.boite(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, PLANCHER)
    g.vider(x0 + 1, 1, z0 + 1, x1 - 1, 4, z1 - 1)
    g.murs(x0, z0, x1, z1, 1, 1, MOELLONS)
    for y in (2, 3):
        for x in range(x0 + 1, x1):
            for z in (z0, z1):
                g.pose(x, y, z, CROIX if x in (1, 5) and y == 3 else TORCHIS)
        for z in range(z0 + 1, z1):
            for x in (x0, x1):
                g.pose(x, y, z, DIAGONALE if z in (1, 5) and y == 3 else TORCHIS)
    g.murs(x0, z0, x1, z1, 4, 4, COLOMBAGE)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(1, 5):
            g.pose(x, y, z, POUTRE)
    # Ouvertures
    porte(g, 3, 1, z1, facing="north")
    g.pose(3, 3, z1, COLOMBAGE)
    for x in (1, 5):
        g.pose(x, 2, z1, vitre("x"))
    g.pose(3, 2, z0, vitre("x"))
    for z in (3,):
        g.pose(x0, 2, z, vitre("z"))
        g.pose(x1, 2, z, vitre("z"))
    toit_pignon(g, x0, x1, z0, z1, 4, pignon_motif=lambda x, e: CROIX if (x + e) % 2 == 0 else TORCHIS)
    # Cheminée contre le pignon arrière
    for y in range(0, 10):
        g.pose(4, y, z0 - 1, MOELLONS)
    g.pose(4, 10, z0 - 1, dalle(M + "moellons_dalle"))
    # Mobilier
    g.pose(1, 1, 1, "minecraft:crafting_table")
    g.pose(1, 1, 2, etat("barrel", facing="up", open="false"))
    g.pose(5, 1, 2, etat("red_bed", facing="north", part="head", occupied="false"))
    g.pose(5, 1, 3, etat("red_bed", facing="north", part="foot", occupied="false"))
    g.pose(3, 3, 1, etat("wall_torch", facing="south"))
    g.pose(1, 3, 5, etat("wall_torch", facing="north"))
    return g.plan((3, 1, z1), "Chaumière", "Cottage", {"logement": 2})


def grenier():
    """Grenier à grains de pierre et de bois (7 × 9) : les habitants y mangent deux fois moins vite."""
    g = Grille("grenier")
    x0, x1, z0, z1 = 0, 6, 0, 8
    g.boite(x0, 0, z0, x1, 0, z1, MOELLONS)
    g.boite(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, "minecraft:coarse_dirt")
    g.vider(x0 + 1, 1, z0 + 1, x1 - 1, 5, z1 - 1)
    g.murs(x0, z0, x1, z1, 1, 2, MOELLONS)
    g.murs(x0, z0, x1, z1, 3, 4, PLANCHER)
    g.murs(x0, z0, x1, z1, 5, 5, etat("stripped_spruce_log", axis="y"))
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        for y in range(1, 6):
            g.pose(x, y, z, POUTRE)
    for z in (3, 5):
        for x in (x0, x1):
            g.pose(x, 3, z, etat("spruce_trapdoor", facing="west" if x == x0 else "east", half="bottom", open="true",
                                 powered="false", waterlogged="false"))
    # Grande porte double
    porte(g, 2, 1, z1, facing="north", hinge="left")
    porte(g, 4, 1, z1, facing="north", hinge="right")
    g.pose(3, 1, z1, Grille.VIDE)
    g.pose(3, 2, z1, Grille.VIDE)
    g.pose(3, 3, z1, etat("spruce_log", axis="x"))
    toit_pignon(g, x0, x1, z0, z1, 6, pignon=PLANCHER)
    # Réserves
    for x, z in ((1, 1), (2, 1), (1, 2), (5, 1), (5, 2), (4, 1)):
        g.pose(x, 1, z, etat("hay_block", axis="y"))
    g.pose(1, 2, 1, etat("hay_block", axis="y"))
    for z in (4, 5, 6):
        g.pose(5, 1, z, etat("barrel", facing="up", open="false"))
    g.pose(3, 4, 1, etat("wall_torch", facing="south"))
    return g.plan((2, 1, z1), "Grenier", "Granary", {"grenier": 1})


def tour_de_guet():
    """Tour de guet de pierre (5 × 5, 11 de haut) avec échelle, plateforme et créneaux."""
    g = Grille("tour_de_guet")
    x0, x1, z0, z1 = 0, 4, 0, 4
    g.boite(x0, 0, z0, x1, 0, z1, MOELLONS)
    g.vider(x0 + 1, 1, z0 + 1, x1 - 1, 8, z1 - 1)
    for y in range(1, 9):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    coin = x in (x0, x1) and z in (z0, z1)
                    g.pose(x, y, z, MOUSSUS if (y == 1 and not coin) else MOELLONS)
    porte(g, 2, 1, z1, facing="north")
    for y in (4, 7):
        g.pose(2, y, z0, vitre("x"))
        g.pose(x0, y, 2, vitre("z"))
        g.pose(x1, y, 2, vitre("z"))
    # Plancher du sommet, avec trappe au-dessus de l'échelle
    g.boite(x0 - 1, 9, z0 - 1, x1 + 1, 9, z1 + 1, PLANCHER)
    g.pose(2, 9, 1, etat("spruce_trapdoor", facing="south", half="bottom", open="false", powered="false",
                         waterlogged="false"))
    for y in range(1, 9):
        g.pose(2, y, 1, etat("ladder", facing="south", waterlogged="false"))
    # Créneaux
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                g.pose(x, 10, z, MOELLONS if (x + z) % 2 == 0 else Grille.VIDE)
            else:
                g.pose(x, 10, z, Grille.VIDE)
                g.pose(x, 11, z, Grille.VIDE)
    for x, z in ((x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x0 - 1, z1 + 1), (x1 + 1, z1 + 1)):
        g.pose(x, 11, z, etat("lantern", hanging="false", waterlogged="false"))
    g.pose(2, 3, 3, etat("wall_torch", facing="north"))
    g.pose(2, 6, 3, etat("wall_torch", facing="north"))
    return g.plan((2, 1, z1), "Tour de guet", "Watchtower", {"defense": 1, "logement": 1})


PLANS = {"chaumiere": chaumiere, "grenier": grenier, "tour_de_guet": tour_de_guet}


# ============================================================================================ structures

MOUSSE = {MOELLONS: MOUSSUS, "minecraft:stone_bricks": "minecraft:mossy_stone_bricks",
          "minecraft:cobblestone": "minecraft:mossy_cobblestone"}


def _sol(g, x0, z0, x1, z1, bloc="minecraft:cobblestone", y=0):
    g.boite(x0, y, z0, x1, y, z1, bloc)


def tour_ruinee():
    """Tour de guet effondrée des Hautes Terres : base solide, sommet écroulé, coffre au rez-de-chaussée."""
    g = Grille("tour_ruinee")
    x0, x1, z0, z1 = 0, 6, 0, 6
    _sol(g, x0 - 1, z0 - 1, x1 + 1, z1 + 1, MOELLONS)
    g.vider(x0 + 1, 1, z0 + 1, x1 - 1, 14, z1 - 1)
    for y in range(1, 15):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or z in (z0, z1)) and not (x in (x0, x1) and z in (z0, z1) and y > 12):
                    g.pose(x, y, z, "minecraft:stone_bricks" if y % 4 == 0 else MOELLONS)
    for y in (5, 10):
        g.boite(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, PLANCHER)
        g.vider(x0 + 1, y, z0 + 1, x0 + 2, y, z0 + 2)
    g.pose(3, 1, z1, Grille.VIDE)
    g.pose(3, 2, z1, Grille.VIDE)
    for y in (3, 7, 12):
        g.pose(3, y, z0, Grille.VIDE)
        g.pose(x0, y, 3, Grille.VIDE)
        g.pose(x1, y, 3, Grille.VIDE)
    for y in range(1, 11):
        g.pose(x0 + 1, y, z0 + 1, etat("ladder", facing="south", waterlogged="false"))
    g.coffre(x1 - 1, 1, z0 + 1, "terresoubliees:chests/tour_ruinee", facing="west")
    g.pose(x1 - 1, 1, z1 - 1, etat("barrel", facing="up", open="false"))
    g.pose(x1 - 1, 6, z0 + 1, "minecraft:cobweb")
    g.pose(x0 + 1, 11, z1 - 1, "minecraft:cobweb")
    garder = lambda x, y, z, e: y <= 2 or "chest" in e or "ladder" in e  # noqa: E731
    g.ruiner(1201, 0.22, epargner=garder, mousse=MOUSSE)
    # Éboulis au pied de la tour
    import random
    rng = random.Random(77)
    for _ in range(22):
        x, z = rng.randint(x0 - 3, x1 + 3), rng.randint(z0 - 3, z1 + 3)
        if x0 - 1 <= x <= x1 + 1 and z0 - 1 <= z <= z1 + 1:
            continue
        g.pose(x, 1, z, rng.choice([MOELLONS, MOUSSUS, "minecraft:cobblestone", "minecraft:mossy_cobblestone",
                                     dalle(M + "moellons_dalle")]))
    return g


def cercle_de_pierres():
    """Cercle de pierres dressées de la Sylve des Anciens, autel moussu et offrandes au centre."""
    import math
    import random
    g = Grille("cercle_de_pierres")
    rng = random.Random(31)
    r = 7
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            d = math.hypot(dx, dz)
            if d <= r + 0.6 and rng.random() < 0.55:
                g.pose(dx, 0, dz, rng.choice(["minecraft:moss_block", "minecraft:mossy_cobblestone", MOUSSUS,
                                               "minecraft:coarse_dirt"]))
    for i in range(10):
        a = i * 2 * math.pi / 10
        x, z = round(r * math.cos(a)), round(r * math.sin(a))
        h = 3 + (i * 7) % 3
        for y in range(0, h + 1):
            g.pose(x, y, z, MOUSSUS if rng.random() < 0.5 else MOELLONS)
        if i % 2 == 0:
            g.pose(x, h + 1, z, dalle(M + "moellons_moussus_dalle"))
    # Autel
    g.boite(-1, 0, -1, 1, 0, 1, "minecraft:chiseled_stone_bricks")
    g.pose(0, 1, 0, "minecraft:lodestone")
    g.coffre(0, 1, 1, "terresoubliees:chests/cercle_de_pierres", facing="south")
    for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.pose(x, 1, z, etat("candle", candles="3", lit="false", waterlogged="false"))
    return g


def campement_abandonne():
    """Campement abandonné des Hautes Terres : une chaumière en ruine et une pierre de fondation à relever."""
    import json
    g = Grille("campement_abandonne")
    plan = chaumiere()
    for (dx, dy, dz, i) in plan["blocs"]:
        e = plan["palette"][i]
        if "bed" in e:
            continue
        g.pose(dx + 3, dy + 1, dz + 6, e)
    g.ruiner(4242, 0.30, epargner=lambda x, y, z, e: y <= 1, mousse=MOUSSE)
    # Pierre de fondation, tonneau de provisions et feu de camp éteint devant la porte
    g.pose(3, 1, 10, M + "pierre_de_fondation")
    g.coffre(4, 1, 10, "terresoubliees:chests/campement_abandonne", facing="south")
    g.pose(1, 1, 9, etat("campfire", facing="north", lit="false", signal_fire="false", waterlogged="false"))
    for x in range(-1, 8):
        for z in range(7, 13):
            if (x, 1, z) not in g.b:
                g.pose(x, 0, z, "minecraft:dirt_path" if x == 3 else "minecraft:coarse_dirt")
    del json
    return g


STRUCTURES = {"tour_ruinee": tour_ruinee, "cercle_de_pierres": cercle_de_pierres,
              "campement_abandonne": campement_abandonne}
