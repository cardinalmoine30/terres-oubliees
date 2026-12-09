"""Outils de construction en Python : une grille de blocs qu'on remplit (murs, toits, colombages…),
puis qu'on écrit soit en **plan de construction** (JSON lu par le maçon du village), soit en **gabarit de structure**
(fichier NBT de Minecraft, placé par la génération du monde).

Coordonnées : x vers l'est, y vers le haut, z vers le sud. Une façade « avant » regarde le sud (+z)."""
import gzip
import io
import json
import random
import struct
from pathlib import Path

VERSION_DONNEES = 5023  # world_version de Minecraft 26.3 (version.json)


def etat(nom: str, **proprietes) -> str:
    """Écrit un état de bloc au format des commandes : « minecraft:oak_stairs[facing=east,half=bottom] »."""
    if ":" not in nom:
        nom = "minecraft:" + nom
    if not proprietes:
        return nom
    return nom + "[" + ",".join(f"{k}={v}" for k, v in sorted(proprietes.items())) + "]"


def decouper(e: str):
    """« ns:nom[a=b,c=d] » → (« ns:nom », {a: b, c: d})."""
    if "[" not in e:
        return e, {}
    nom, reste = e.split("[", 1)
    props = dict(p.split("=") for p in reste.rstrip("]").split(",") if p)
    return nom, props


# Blocs posés en dernier dans chaque couche (ils s'accrochent à un mur ou à un sol déjà posé)
FRAGILES = ("door", "torch", "lantern", "ladder", "trapdoor", "pane", "carpet", "button", "sign", "banner", "flower_pot",
            "bars", "chain")


def fragile(e: str) -> bool:
    nom = decouper(e)[0]
    return any(f in nom for f in FRAGILES)


class Grille:
    VIDE = "minecraft:air"

    def __init__(self, nom):
        self.nom = nom
        self.b = {}            # (x, y, z) → état
        self.nbt = {}          # (x, y, z) → données de l'entité de bloc (coffres)
        self.entites = []      # (x, y, z, id) : créatures placées avec la structure (persistantes)

    # -------------------------------------------------------------- pose
    def pose(self, x, y, z, e):
        self.b[(x, y, z)] = e

    def boite(self, x0, y0, z0, x1, y1, z1, e, creuse=False):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    bord = x in (x0, x1) or z in (z0, z1) or y in (y0, y1)
                    if not creuse or bord:
                        self.pose(x, y, z, e)

    def vider(self, x0, y0, z0, x1, y1, z1):
        self.boite(x0, y0, z0, x1, y1, z1, self.VIDE)

    def murs(self, x0, z0, x1, z1, y0, y1, e):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.pose(x, y, z0, e)
                self.pose(x, y, z1, e)
            for z in range(z0, z1 + 1):
                self.pose(x0, y, z, e)
                self.pose(x1, y, z, e)

    def coffre(self, x, y, z, butin, facing="south"):
        self.pose(x, y, z, etat("chest", facing=facing, type="single", waterlogged="false"))
        self.nbt[(x, y, z)] = {"LootTable": butin}

    def piege(self, x, y, z, butin, facing):
        """Distributeur caché dans un mur (rempli par une table de butin : des flèches)."""
        self.pose(x, y, z, etat("dispenser", facing=facing, triggered="false"))
        self.nbt[(x, y, z)] = {"LootTable": butin}

    def entite(self, x, y, z, ident):
        """Créature placée avec la structure, sur le bloc (x, y, z) ; elle ne disparaît pas."""
        self.entites.append((x, y, z, ident))

    # -------------------------------------------------------------- transformations
    def ruiner(self, graine, proportion, epargner=lambda x, y, z, e: False, mousse=None):
        """Retire une partie des blocs (davantage en haut) et moussit les pierres : une ruine."""
        rng = random.Random(graine)
        ys = [p[1] for p in self.b] or [0]
        y0, y1 = min(ys), max(ys)
        for p, e in list(self.b.items()):
            if e == self.VIDE or epargner(*p, e):
                continue
            hauteur = (p[1] - y0) / max(1, y1 - y0)
            if rng.random() < proportion * (0.25 + 1.5 * hauteur ** 1.5):
                self.b[p] = self.VIDE
            elif mousse and rng.random() < 0.35:
                nom, props = decouper(e)
                if nom in mousse:
                    self.b[p] = etat(mousse[nom], **props)

    def retirer_flottants(self, sol=1):
        """Retire les blocs qui ne tiennent plus à rien (non reliés au sol par d'autres blocs) : pas de morceaux de
        toit suspendus dans le vide après une ruine."""
        from collections import deque
        pleins = {p for p, e in self.b.items() if e != self.VIDE}
        vus = {p for p in pleins if p[1] <= sol}
        file = deque(vus)
        while file:
            x, y, z = file.popleft()
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (x + d[0], y + d[1], z + d[2])
                if q in pleins and q not in vus:
                    vus.add(q)
                    file.append(q)
        for p in pleins - vus:
            self.b[p] = self.VIDE

    def bornes(self):
        xs, ys, zs = zip(*self.b)
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    # -------------------------------------------------------------- sorties
    def plan(self, ancre, titre_fr, titre_en, effets=None):
        """Plan de construction du maçon : liste ordonnée des blocs (couche par couche, vides d'abord, fragiles
        en dernier), relative à l'ancre (case du bas de la porte)."""
        ax, ay, az = ancre
        palette = []
        index = {}
        def couche(kv):
            (x, y, z), e = kv
            # une lanterne suspendue attend le bloc qui la porte (couche du dessus)
            return y + 1 if "lantern" in e and "hanging=true" in e else y
        ordre = sorted(self.b.items(), key=lambda kv: (couche(kv), kv[1] != self.VIDE, fragile(kv[1]), kv[0][2], kv[0][0]))
        blocs = []
        for (x, y, z), e in ordre:
            if e not in index:
                index[e] = len(palette)
                palette.append(e)
            blocs.append([x - ax, y - ay, z - az, index[e]])
        (x0, y0, z0), (x1, y1, z1) = self.bornes()
        return {"nom": self.nom, "titre": {"fr": titre_fr, "en": titre_en},
                "taille": [x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1], "palette": palette, "blocs": blocs,
                "effets": effets or {}}

    def gabarit(self):
        """Gabarit de structure de Minecraft (NBT compressé), coin minimal ramené en (0, 0, 0)."""
        (x0, y0, z0), (x1, y1, z1) = self.bornes()
        palette, index, blocs = [], {}, []
        for (x, y, z), e in sorted(self.b.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
            if e not in index:
                index[e] = len(palette)
                nom, props = decouper(e)
                # Format 26.3 (relevé sur igloo/top.nbt) : « id » et « properties » (plus « Name » / « Properties »)
                entree = {"id": Chaine(nom)}
                if props:
                    entree["properties"] = {k: Chaine(v) for k, v in props.items()}
                palette.append(entree)
            bloc = {"pos": ListeEntiers([x - x0, y - y0, z - z0]), "state": Entier(index[e])}
            if (x, y, z) in self.nbt:
                donnees = {"id": Chaine(decouper(e)[0])}
                donnees.update({k: Chaine(v) for k, v in self.nbt[(x, y, z)].items()})
                bloc["nbt"] = donnees
            blocs.append(bloc)
        entites = []
        for (x, y, z, ident) in self.entites:
            entites.append({"pos": ListeDoubles([x - x0 + 0.5, y - y0 + 0.0, z - z0 + 0.5]),
                            "blockPos": ListeEntiers([x - x0, y - y0, z - z0]),
                            "nbt": {"id": Chaine(ident), "PersistenceRequired": Octet(1)}})
        racine = {"DataVersion": Entier(VERSION_DONNEES),
                  "size": ListeEntiers([x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1]),
                  "palette": Liste(palette), "blocks": Liste(blocs), "entities": Liste(entites)}
        return nbt_compresse(racine)


# ------------------------------------------------------------------------------------------------- NBT minimal

class Entier(int):
    pass


class Chaine(str):
    pass


class Octet(int):
    pass


class ListeDoubles(list):
    pass


class ListeEntiers(list):
    pass


class Liste(list):
    pass


def _nom(f, nom):
    b = nom.encode("utf-8")
    f.write(struct.pack(">H", len(b)))
    f.write(b)


def _type(v):
    if isinstance(v, Octet):
        return 1
    if isinstance(v, Entier):
        return 3
    if isinstance(v, float):
        return 6
    if isinstance(v, str):
        return 8
    if isinstance(v, (ListeEntiers, ListeDoubles, Liste)):
        return 9
    if isinstance(v, dict):
        return 10
    raise TypeError(type(v))


def _charge(f, v):
    t = _type(v)
    if t == 1:
        f.write(struct.pack(">b", v))
    elif t == 3:
        f.write(struct.pack(">i", v))
    elif t == 6:
        f.write(struct.pack(">d", v))
    elif t == 8:
        _nom(f, v)
    elif t == 9:
        if isinstance(v, ListeEntiers):
            f.write(struct.pack(">bi", 3, len(v)))
            for x in v:
                f.write(struct.pack(">i", x))
        elif isinstance(v, ListeDoubles):
            f.write(struct.pack(">bi", 6, len(v)))
            for x in v:
                f.write(struct.pack(">d", float(x)))
        else:
            tt = _type(v[0]) if v else 0
            f.write(struct.pack(">bi", tt, len(v)))
            for x in v:
                _charge(f, x)
    elif t == 10:
        for k, x in v.items():
            f.write(struct.pack(">b", _type(x)))
            _nom(f, k)
            _charge(f, x)
        f.write(b"\x00")


def nbt_compresse(racine: dict) -> bytes:
    f = io.BytesIO()
    f.write(b"\x0a")
    _nom(f, "")
    _charge(f, racine)
    return gzip.compress(f.getvalue(), mtime=0)


def lire_nbt(donnees: bytes):
    """Relecture (pour les vérifications) : renvoie l'arbre en types Python simples."""
    f = io.BytesIO(gzip.decompress(donnees))

    def nom():
        n = struct.unpack(">H", f.read(2))[0]
        return f.read(n).decode("utf-8")

    def charge(t):
        if t == 1:
            return struct.unpack(">b", f.read(1))[0]
        if t == 3:
            return struct.unpack(">i", f.read(4))[0]
        if t == 6:
            return struct.unpack(">d", f.read(8))[0]
        if t == 4:
            return struct.unpack(">q", f.read(8))[0]
        if t == 5:
            return struct.unpack(">f", f.read(4))[0]
        if t == 2:
            return struct.unpack(">h", f.read(2))[0]
        if t == 11:
            n = struct.unpack(">i", f.read(4))[0]
            return list(struct.unpack(f">{n}i", f.read(4 * n)))
        if t == 8:
            return nom()
        if t == 9:
            tt, n = struct.unpack(">bi", f.read(5))
            return [charge(tt) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = struct.unpack(">b", f.read(1))[0]
                if tt == 0:
                    return d
                k = nom()
                d[k] = charge(tt)
        raise ValueError(t)

    assert f.read(1) == b"\x0a"
    nom()
    return charge(10)


def ecrire(chemin: Path, contenu):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(contenu, bytes):
        chemin.write_bytes(contenu)
    else:
        chemin.write_text(json.dumps(contenu, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
